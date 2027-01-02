/* ============================================================
 * audio.js — Web Audio 합성 (타구음 · 네트 · 관중 · UI)
 *  외부 파일 없이 그 자리에서 합성합니다.
 *  v1.28.33 — 음량 상향: 마스터 0.85 → 1.4, -16dB/3.5:1 컴프레서가 피크를 0.25 까지
 *  깎아 소리가 작았던 문제를 -3dB 리미터(피크만 막는 컴프레서)로 교체.
 *  잡음(buffer) 필터 대역폭을 보상해 gain 값이 실제 크기에 가깝게 들리도록 정규화.
 *  v1.29.24 — 소프트클리퍼(2x 오버샘플) 뒤에 출력 상한 게인(0.85 · ceiling)을 추가.
 *  겹침 최악 조합에서 오버샘플 링잉으로 0.98까지 솟던 피크를 1.0 아래(≈0.84)로 단단히 잡습니다.
 *  (DynamicsCompressor 리미터를 먼저 실측했지만 짧은 타구음 피크를 0.90→0.32로 깎는 v1.28.33 재발이라 폐기)
 * ============================================================ */
const MASTER_GAIN = 1.4;
const NOISE_MAKEUP = 1.55;   // 필터 대역 보상 후 잡음·타구음 전체 +3.8dB

export class Sfx {
  constructor() {
    this.ctx = null;
    this.master = null;
    this.muted = false;
    this.noiseBuf = null;
    // v1.13 — 합성 카운터 (음소거 상태에서 노드가 하나도 생기지 않는지 검증용)
    this.stat = { tone: 0, noise: 0, squeak: 0, clap: 0, ref: 0 };
    /* v1.28.78 — @zun_it_ 타구음 피치 랜덤(0.93~1.07배): 같은 소리 연속 재생이 기계적으로 반복되지 않게 */
    this._pm = 1; this._lastHitKind = null; this._lastPitch = 0;
    this.lastHitPitch = null; this.hitPitchLog = [];
  }

  unlock() {
    if (this.ctx) {
      if (this.ctx.state === 'suspended') this.ctx.resume();
      return;
    }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    try {
      this.ctx = new AC();
    } catch (e) { return; }
    const c = this.ctx;
    this.master = c.createGain();
    this.master.gain.value = this.muted ? 0 : MASTER_GAIN;
    /* v1.28.33 — 예전 컴프레서(threshold -16dB · ratio 3.5 · attack 3ms)는 짧은 타구음의
     *  첫 몇 밀리초를 통째로 깎아 피크를 0.25(−12dB)까지 누르는 소리의 주원인이었습니다.
     *  (DynamicsCompressor 는 설정을 바꿔도 짧은 소리의 어택 구간을 늦게 열어 줌 — 실측)
     *  그래서 컴프레서를 빼고, 소프트 클리퍼(WaveShaper · tanh)로 0dB 부근만 완만하게 눌러
     *  찢김 없이 피크를 막습니다. 0.5 이상부터 천천히 누르고 1.0 이하로 막힘. */
    const pre = c.createGain();
    pre.gain.value = 1 / 3;
    const shaper = c.createWaveShaper();
    const n = 8192;
    const curve = new Float32Array(n);
    const norm = Math.tanh(3);
    for (let i = 0; i < n; i++) {
      const x = (i / (n - 1)) * 2 - 1;
      curve[i] = 0.88 * Math.tanh(3 * x) / norm;
    }
    shaper.curve = curve;
    shaper.oversample = '2x';
    /* v1.29.24 — 출력 상한 게인(ceiling 0.85 → 0.80): v1.29.24 전수 실측에서 스매시(최대 파워·진화 3)가
     *  0.846, 최악 겹침(타구 2 + 득점 + 환호 + 상자 버스트 + 팡파르 + 보스 스팅어 동시)이 1.036으로
     *  간헐 1.0 초과(노이즈 버퍼 랜덤) → 상한을 0.80으로 낮춰 최악 겹침도 1.0 아래로 고정합니다.
     *  (단일 타구 최대 -0.5dB 수준 — 체감 변화 없음 · 어택을 깎는 DynamicsCompressor 는 실측 후 폐기 유지) */
    const ceiling = c.createGain();
    ceiling.gain.value = 0.80;
    this.master.connect(pre);
    pre.connect(shaper);
    shaper.connect(ceiling);
    ceiling.connect(c.destination);
    this.ceiling = ceiling;
    // white noise buffer
    const len = Math.floor(c.sampleRate * 1.2);
    const buf = c.createBuffer(1, len, c.sampleRate);
    const d = buf.getChannelData(0);
    for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
    this.noiseBuf = buf;
  }

  setMuted(m) {
    this.muted = !!m;
    if (this.master) this.master.gain.setTargetAtTime(this.muted ? 0 : MASTER_GAIN, this.ctx.currentTime, 0.02);
  }

  get t() { return this.ctx ? this.ctx.currentTime : 0; }

  /* v1.28.33 — 흰 잡음(전 대역)을 좁은 필터로 거르면 gain 이 같아도 실제 음량이 몇 배씩
   *  줄어듭니다(저음 로우패스·좁은 밴드패스일수록 심함). 통과 대역폭만큼 gain 을 보상해
   *  gain 파라미터가 어느 필터에서든 비슷한 크기로 들리게 합니다. */
  noiseNorm(type, freq, q) {
    const nyq = (this.ctx && this.ctx.sampleRate ? this.ctx.sampleRate : 44100) / 2;
    const f = Math.max(40, freq || 1800);
    let bw;
    if (type === 'lowpass') bw = f * 1.2;
    else if (type === 'highpass') bw = Math.max(nyq * 0.04, nyq - f);
    else bw = (f / Math.max(0.3, q || 1)) * 1.6 + 120;
    return NOISE_MAKEUP / Math.sqrt(Math.max(0.02, Math.min(1, bw / nyq)));
  }

  noise(dur, filterType, freq, q, gain, when, sweepTo) {
    const c = this.ctx;
    if (!c || !this.noiseBuf) return null;
    this.stat.noise += 1;
    /* v1.28.78 — 타구음 피치 배율을 노이즈 필터에도 똑같이 적용 */
    const pmN = this._pm || 1;
    if (pmN !== 1) { freq = (freq || 1800) * pmN; if (sweepTo) sweepTo = sweepTo * pmN; }
    gain = Math.max(0.0002, (gain || 0.2) * this.noiseNorm(filterType || 'bandpass', freq || 1800, q || 1));
    const src = c.createBufferSource();
    src.buffer = this.noiseBuf;
    src.loop = true;
    const f = c.createBiquadFilter();
    f.type = filterType || 'bandpass';
    f.frequency.value = freq || 1800;
    f.Q.value = q || 1;
    if (sweepTo) {
      f.frequency.setValueAtTime(freq, when);
      f.frequency.exponentialRampToValueAtTime(sweepTo, when + dur);
    }
    const g = c.createGain();
    g.gain.setValueAtTime(0.0001, when);
    g.gain.exponentialRampToValueAtTime(Math.max(0.0002, gain), when + Math.min(0.012, dur * 0.3));
    g.gain.exponentialRampToValueAtTime(0.0001, when + dur);
    src.connect(f); f.connect(g); g.connect(this.master);
    src.start(when);
    src.stop(when + dur + 0.02);
    return { src, f, g };
  }

  tone(type, f0, f1, dur, gain, when, curve) {
    const c = this.ctx;
    if (!c) return;
    this.stat.tone += 1;
    /* v1.28.78 — 타구음 피치 배율 */
    const pmT = this._pm || 1;
    if (pmT !== 1) { f0 = f0 * pmT; if (f1) f1 = f1 * pmT; }
    gain = Math.max(0.0002, (gain || 0.1) * 1.35);   // v1.28.33 — 배음·타구 톤 +2.6dB
    const o = c.createOscillator();
    o.type = type || 'sine';
    o.frequency.setValueAtTime(f0, when);
    if (f1 && f1 !== f0) o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), when + dur);
    const g = c.createGain();
    g.gain.setValueAtTime(0.0001, when);
    g.gain.exponentialRampToValueAtTime(Math.max(0.0002, gain), when + (curve || 0.008));
    g.gain.exponentialRampToValueAtTime(0.0001, when + dur);
    o.connect(g); g.connect(this.master);
    o.start(when);
    o.stop(when + dur + 0.03);
  }

  /* 타구음 — evo(라켓 진화 0~3)가 오르면 단계별 배음·잔향이 얹힙니다 */
  /* v1.28.78 — @zun_it_ 타구음 높낮이 랜덤: 매 타구음마다 0.93~1.07배(직전과 같은 값은 회피) */
  _nextHitPitch(kind) {
    let pf;
    for (let i = 0; i < 4; i++) {
      pf = 0.93 + Math.random() * 0.14;
      if (Math.abs(pf - (this._lastPitch || 0)) > 0.006) break;
    }
    this._lastHitKind = kind; this._lastPitch = pf;
    this.lastHitPitch = +pf.toFixed(4);
    this.hitPitchLog.push({ kind, pitch: +pf.toFixed(4), same: this._prevHitKind === kind });
    if (this.hitPitchLog.length > 60) this.hitPitchLog.shift();
    this._prevHitKind = kind;
    return pf;
  }

  hit(kind, power, evo) {
    if (!this.ctx || this.muted) return;
    this._pm = this._nextHitPitch(kind);
    const t = this.t + 0.001;
    const p = Math.max(0.25, Math.min(1.4, power || 1));
    const ev = Math.max(0, Math.min(3, evo | 0));
    if (kind === 'smash') {
      this.noise(0.075, 'bandpass', 2600, 0.9, 1.15 * p, t, 900);
      this.tone('sine', 150, 46, 0.17, 1.2 * p, t, 0.004);
      this.tone('triangle', 1350, 520, 0.045, 0.66 * p, t, 0.002);
      this.noise(0.03, 'highpass', 5200, 0.7, 0.5 * p, t);
      /* v1.28.37 — 스매시 라켓 '팟' 과도: 아주 짧은 고음 펄스로 타구 순간을 또렷하게(음색 구분 ↑) */
      this.noise(0.018, 'bandpass', 3900, 1.6, 0.72 * p, t, 2200);
      if (ev >= 1) this.tone('sine', 1480 + ev * 180, 820 + ev * 120, 0.14, 0.13 + ev * 0.04, t + 0.006, 0.004);
      if (ev >= 2) this.tone('triangle', 2140 + ev * 140, 1560, 0.2, 0.09 + ev * 0.02, t + 0.012, 0.006);
      if (ev >= 3) this.tone('sine', 78, 40, 0.24, 0.65, t, 0.006);
    } else if (kind === 'jumpSmash') {
      /* v1.28.69 — 점프 스매시: 스매시 + 상승 휘두름 + 더 높은 채찍 스냅·타점 */
      this.noise(0.11, 'bandpass', 1900, 0.9, 0.55 * p, t, 5200);
      this.noise(0.07, 'bandpass', 2900, 0.85, 1.2 * p, t + 0.02, 800);
      this.tone('sine', 172, 48, 0.19, 1.25 * p, t, 0.004);
      this.tone('triangle', 1760, 620, 0.055, 0.72 * p, t, 0.002);
      this.noise(0.026, 'highpass', 5900, 0.7, 0.55 * p, t);
      this.tone('sine', 170 + ev * 60, 70, 0.28, 0.55, t, 0.008);
      if (ev >= 1) this.tone('sine', 1620 + ev * 200, 900, 0.15, 0.16, t + 0.006, 0.004);
      if (ev >= 2) this.tone('triangle', 2320 + ev * 140, 1700, 0.21, 0.1, t + 0.012, 0.006);
    } else if (kind === 'kill') {
      /* v1.28.69 — 킬(결정구): 스매시보다 더 묵직하고 단단하게 내려꽂는 소리 */
      this.noise(0.065, 'bandpass', 2300, 0.9, 1.25 * p, t, 700);
      this.tone('sine', 128, 38, 0.2, 1.45 * p, t, 0.004);
      this.tone('triangle', 1160, 420, 0.05, 0.68 * p, t, 0.002);
      this.noise(0.03, 'highpass', 4600, 0.8, 0.55 * p, t);
      if (ev >= 1) this.tone('sine', 1320 + ev * 170, 720, 0.15, 0.15, t + 0.006, 0.004);
    } else if (kind === 'push') {
      /* v1.28.69 — 푸시(네트 앞 속공): 짧고 통통 튀는 중저역 '툭' */
      this.noise(0.045, 'bandpass', 1350, 1.5, 0.85 * p, t, 800);
      this.tone('triangle', 330, 170, 0.06, 0.55 * p, t, 0.003);
      this.tone('sine', 640, 380, 0.035, 0.3 * p, t, 0.002);
      if (ev >= 1) this.tone('sine', 990 + ev * 90, 620, 0.08, 0.08, t + 0.006, 0.003);
    } else if (kind === 'lift' || kind === 'under') {
      /* v1.28.69 — 리프트·언더: 클리어보다 부드럽고 둥근 수비 타구 */
      this.tone('triangle', 300, 190, 0.14, 0.66 * p, t, 0.006);
      this.noise(0.06, 'bandpass', 1200, 1.0, 0.5 * p, t, 560);
      if (ev >= 1) this.tone('sine', 820 + ev * 100, 600, 0.1, 0.07, t + 0.008, 0.004);
    } else if (kind === 'crossDrop') {
      /* v1.28.69 — 크로스 드롭: 드롭보다 약간 낮고 살짝 꺾이는 소리 */
      this.noise(0.05, 'bandpass', 2200, 1.7, 0.48 * p, t, 1050);
      this.tone('sine', 620, 400, 0.06, 0.32 * p, t, 0.004);
      this.tone('triangle', 410, 300, 0.04, 0.16 * p, t + 0.01, 0.003);
    } else if (kind === 'jumpDrop') {
      /* v1.28.69 — 점프 드롭: 위에서 살짝 내려긋는 가벼운 드롭 */
      this.noise(0.045, 'bandpass', 2700, 1.8, 0.44 * p, t, 1700);
      this.tone('sine', 800, 560, 0.045, 0.28 * p, t, 0.003);
      this.noise(0.03, 'highpass', 4200, 0.8, 0.18 * p, t + 0.006);
    } else if (kind === 'clear') {
      /* v1.29.24 — 클리어: 낮고 둥근 중저역 '톡' — 스매시(1000Hz)·드라이브(1450Hz)와 음역을 뚜렷이 가랐습니다 */
      this.tone('triangle', 300, 150, 0.13, 0.8 * p, t, 0.004);
      this.noise(0.05, 'bandpass', 1200, 1.1, 0.65 * p, t, 560);
      if (ev >= 1) this.tone('sine', 920 + ev * 120, 640, 0.11, 0.08 + ev * 0.025, t + 0.008, 0.004);
    } else if (kind === 'cut') {
      /* v1.28.37 — 수비 커트: 표면을 '스윽' 깎는 슥-하는 바람 소리(고역대 → 중역대 하강) + 가벼운 톡 */
      this.noise(0.085, 'bandpass', 3400, 0.85, 0.62 * p, t, 1350);
      this.noise(0.028, 'highpass', 4800, 0.7, 0.30 * p, t + 0.004);
      this.tone('sine', 520, 300, 0.055, 0.30 * p, t + 0.004, 0.004);
      if (ev >= 2) this.tone('sine', 1180, 820, 0.08, 0.06, t + 0.012, 0.006);
    } else if (kind === 'hairpin') {
      /* v1.28.37 — 헤어핀: 네트 앞에서 떠받치는 얕고 섬세한 '톡' (드롭보다 높고 짧다)
       * v1.29.24 — 모바일 체감 음량 상향 + 음역 상향(잡음 3600→4200Hz · 톤 1080→1350Hz)으로 드롭·서브와 음역 분리 */
      this.noise(0.03, 'bandpass', 4600, 2.4, 0.56 * p, t, 2800);
      this.tone('sine', 1700, 1250, 0.042, 0.42 * p, t, 0.002);
      this.tone('triangle', 3200, 2600, 0.03, 0.12 * p, t + 0.003, 0.002);
      if (ev >= 2) this.tone('sine', 2600, 1900, 0.07, 0.055, t + 0.01, 0.004);
    } else if (kind === 'drop' || kind === 'net') {
      /* v1.29.24 — 드롭: 고역 '톡' — 음역을 살짝 올리고 모바일 체감 음량 상향(0.50→0.62 · 0.33→0.40) */
      this.noise(0.035, 'bandpass', 3000, 1.6, 0.78 * p, t, 1700);
      this.tone('sine', 800, 560, 0.05, 0.48 * p, t, 0.003);
      if (ev >= 2) this.tone('sine', 1320, 980, 0.09, 0.09, t + 0.006, 0.003);
    } else if (kind === 'drive') {
      /* v1.29.24 — 드라이브: 낮고 단단한 중역 '팟' — 드롭(2450Hz)·서브(1730Hz)와 음역을 뚜렷이 가랐습니다 */
      this.noise(0.04, 'bandpass', 1200, 1.3, 0.72 * p, t, 640);
      this.tone('triangle', 340, 200, 0.07, 0.52 * p, t, 0.003);
      if (ev >= 1) this.tone('sine', 1040 + ev * 100, 700, 0.1, 0.07 + ev * 0.02, t + 0.006, 0.003);
    } else if (kind === 'serve') {
      /* v1.29.24 — 서브: 밝고 또렷한 '퐉' (드라이브보다 높은 음역 · 짧은 여운) */
      this.noise(0.03, 'bandpass', 2350, 1.4, 1.0 * p, t, 1400);
      this.tone('sine', 640, 420, 0.05, 0.65 * p, t, 0.003);
    } else {
      this.noise(0.04, 'bandpass', 1800, 1.2, 0.6 * p, t, 900);
    }
    this._pm = 1;
  }

  whiff() {
    if (!this.ctx || this.muted) return;
    const t = this.t + 0.001;
    this.noise(0.19, 'bandpass', 500, 0.7, 0.35, t, 1800);
  }

  net() {
    if (!this.ctx || this.muted) return;
    const t = this.t + 0.001;
    this.noise(0.22, 'lowpass', 1100, 0.8, 0.65, t, 300);
    this.tone('sine', 120, 70, 0.18, 0.33, t, 0.004);
  }

  tape() {
    if (!this.ctx || this.muted) return;
    const t = this.t + 0.001;
    this.noise(0.09, 'bandpass', 3000, 2.2, 0.6, t, 1200);
    this.tone('sine', 240, 150, 0.12, 0.28, t, 0.004);
  }

  land() {
    if (!this.ctx || this.muted) return;
    const t = this.t + 0.001;
    this.noise(0.07, 'lowpass', 900, 1, 0.22, t, 400);
  }

  footstep(v) {
    if (!this.ctx || this.muted) return;
    const t = this.t + 0.001;
    /* v1.29.24 — 풋워크: 폰 스피커에서도 들리게 로우패스 컷오프를 520→780Hz 로 올리고 게인 상향(0.11→0.24) */
    this.noise(0.055, 'lowpass', 780, 1.0, 0.24 * (v || 1), t, 320);
    this.tone('sine', 180, 110, 0.05, 0.05 * (v || 1), t, 0.004);
  }

  /* 점프 — 발이 코트를 떠는 낮은 쿵 + 살짝 스치는 바람 */
  jump() {
    if (!this.ctx || this.muted) return;
    const t = this.t + 0.001;
    this.noise(0.1, 'lowpass', 700, 0.9, 0.3, t, 1700);
    this.tone('sine', 190, 300, 0.09, 0.15, t, 0.006);
  }

  /* 슬라이딩 — 바닥을 긁으며 미끄러지는 마찰음 (dur 초) */
  skid(dur) {
    if (!this.ctx || this.muted) return;
    const t = this.t + 0.001;
    const d = Math.max(0.14, Math.min(0.6, dur || 0.3));
    this.noise(d, 'bandpass', 1900, 0.55, 0.24, t, 520);
    this.tone('sine', 240, 130, d * 0.8, 0.11, t, 0.02);
  }

  /* 착지 — 점프 후 바닥에 닿는 소리 */
  landHeavy() {
    if (!this.ctx || this.muted) return;
    const t = this.t + 0.001;
    this.noise(0.1, 'lowpass', 620, 0.9, 0.35, t, 200);
    this.tone('sine', 130, 62, 0.12, 0.28, t, 0.004);
  }

  /* v1.28.43 — 상황별 관중 연출 ①: 스매시·강타가 꽃힐 때 짧게 숨을 들이켜는 '오–' 탄성.
   *  천천히 불어나며(0.10s) 잦아드는 포락선 — 기본 noise() 의 플락(0.012s) 포락선을 덮어씁니다. */
  ooh(strength) {
    if (!this.ctx || this.muted) return;
    this.stat.crowd = (this.stat.crowd || 0) + 1;
    const t = this.t + 0.001;
    const s = Math.max(0.2, Math.min(1, strength == null ? 0.6 : strength));
    const fa = 520 + 180 * s, qa = 0.9, ga = 0.42 * s;
    const a = this.noise(0.46, 'bandpass', fa, qa, ga, t, 760 + 220 * s);
    if (a) {
      const g = a.g.gain;
      g.cancelScheduledValues(t);
      g.setValueAtTime(0.0001, t);
      g.exponentialRampToValueAtTime(Math.max(0.0002, ga * this.noiseNorm('bandpass', fa, qa)), t + 0.10);
      g.exponentialRampToValueAtTime(0.0001, t + 0.46);
    }
    this.noise(0.34, 'bandpass', 1050 + 250 * s, 1.3, 0.14 * s, t + 0.04, 1300);
    this.tone('sine', 220 + 40 * s, 170, 0.32, 0.13 * s, t + 0.03, 0.05);
  }

  /* v1.28.43 — 상황별 관중 연출 ②: 득점 환호. strength 가 클수록 함성·박수가 커지고 길어집니다(랠리 길이 비례). */
  cheer(strength) {
    if (!this.ctx || this.muted) return;
    this.stat.crowd = (this.stat.crowd || 0) + 1;
    const t = this.t + 0.001;
    const s = Math.max(0.2, Math.min(1, strength == null ? 0.6 : strength));
    const dur = 0.85 + 0.6 * s, fc = 860, qc = 0.55, gc = 0.46 * s;
    const c = this.noise(dur, 'bandpass', fc, qc, gc, t);
    if (c) {
      const g = c.g.gain;
      g.cancelScheduledValues(t);
      g.setValueAtTime(0.0001, t);
      g.exponentialRampToValueAtTime(Math.max(0.0002, gc * this.noiseNorm('bandpass', fc, qc)), t + 0.09);
      g.exponentialRampToValueAtTime(Math.max(0.0002, gc * 0.45), t + 0.45);
      g.exponentialRampToValueAtTime(0.0001, t + dur);
    }
    this.noise(0.75 * dur, 'bandpass', 1500, 1.0, 0.18 * s, t + 0.05, 1100);
    this.clap(0.35 + 0.6 * s);
  }

  crowd(strength) {
    if (!this.ctx || this.muted) return;
    const t = this.t + 0.001;
    const dur = 0.9 + (strength || 0) * 0.6;
    const s = this.noise(dur, 'bandpass', 780, 0.55, 0.28 + 0.2 * (strength || 0), t);
    if (s) {
      // 관중 웅성거림 — 게인을 흔들어 사람 느낌
      const g = s.g.gain;
      for (let i = 1; i <= 6; i++) {
        const tt = t + (dur * i) / 7;
        g.exponentialRampToValueAtTime(0.09 + Math.random() * 0.22, tt);
      }
      g.exponentialRampToValueAtTime(0.0001, t + dur);
    }
  }

  point(win, strength) {
    if (!this.ctx || this.muted) return;
    const t = this.t + 0.001;
    if (win) {
      this.tone('sine', 660, 660, 0.1, 0.27, t, 0.004);
      this.tone('sine', 990, 990, 0.16, 0.22, t + 0.08, 0.004);
      this.crowd(strength != null ? strength : 0.5);
    } else {
      this.tone('sine', 300, 200, 0.22, 0.24, t, 0.01);
    }
  }

  /* v1.13 — 짧은 박수. 사람 여럿이 흩어져 치는 느낌만큼만(버스트 여러 개) 냅니다 */
  clap(strength) {
    if (!this.ctx || this.muted) return;
    this.stat.clap += 1;
    const t = this.t + 0.001;
    const s = Math.max(0.15, Math.min(1, strength == null ? 0.5 : strength));
    const n = 4 + Math.round(s * 5);
    let when = 0.02;
    for (let i = 0; i < n; i++) {
      when += 0.026 + Math.random() * 0.04;
      const g = Math.max(0.06, (0.15 + Math.random() * 0.22) * s * (1 - i / (n + 3)));
      this.noise(0.03 + Math.random() * 0.028, 'bandpass', 1500 + Math.random() * 1700, 0.9, g, t + when, 1000);
    }
  }

  /* v1.13 — 심판석 큐. 득점이 확정되는 순간의 짧은 '톡' — 목소리 대신
     스코어보드/심판 태블릿이 눌리는 느낌으로 절제했습니다. */
  refCue(win) {
    if (!this.ctx || this.muted) return;
    this.stat.ref += 1;
    const t = this.t + 0.001;
    this.noise(0.026, 'highpass', 3400, 0.8, 0.13, t);
    this.tone('triangle', 1240, 760, 0.05, 0.28, t, 0.002);
    if (win) {
      this.tone('triangle', 1500, 1140, 0.045, 0.2, t + 0.085, 0.002);
      this.tone('sine', 610, 920, 0.15, 0.13, t + 0.02, 0.02);
    } else {
      // 실점 — 관중이 짧게 숨을 죽이는 낮은 웅성거림
      const s = this.noise(0.4, 'bandpass', 420, 0.6, 0.19, t + 0.03, 240);
      if (s) s.g.gain.exponentialRampToValueAtTime(0.0001, t + 0.46);
      this.tone('sine', 300, 236, 0.22, 0.15, t + 0.03, 0.02);
    }
  }

  /* v1.13 — 코트 바닥 마찰음(피벗·급정지). 고무 밑창이 마룻바닥을 짧게 긁는
     '삐-' — 게인을 아주 낮춰 실제 경기장 잔향처럼만 들립니다. */
  squeak(power) {
    if (!this.ctx || this.muted) return;
    this.stat.squeak += 1;
    const t = this.t + 0.001;
    const p = Math.max(0.3, Math.min(1.2, power == null ? 0.6 : power));
    this.noise(0.095, 'bandpass', 1180, 7.5, 0.16 * p, t, 2150);
    this.tone('sine', 940, 1310, 0.07, 0.055 * p, t + 0.006, 0.012);
  }

  combo(n) {
    if (!this.ctx || this.muted) return;
    const t = this.t + 0.001;
    const f = 700 + Math.min(6, n) * 90;
    this.tone('sine', f, f * 1.5, 0.09, 0.28, t, 0.003);
  }

  /* v1.29.24 — 🎓 튜토리얼 한 구질 성공의 '경쾌한 차임': 짧은 3음 아르페지오(단계가 올라갈수록 살짝 높게) */
  chime(level) {
    if (!this.ctx || this.muted) return;
    this.stat.chime = (this.stat.chime || 0) + 1;
    const t = this.t + 0.001;
    const k = Math.max(0, Math.min(4, level == null ? 0 : level | 0));
    const base = 880 * Math.pow(1.06, k);
    this.tone('sine', base, base, 0.07, 0.26, t, 0.002);
    this.tone('sine', base * 1.5, base * 1.5, 0.08, 0.23, t + 0.055, 0.002);
    this.tone('triangle', base * 2, base * 2, 0.13, 0.17, t + 0.11, 0.003);
  }

  ui() {
    if (!this.ctx || this.muted) return;
    const t = this.t + 0.001;
    this.tone('sine', 880, 1200, 0.05, 0.24, t, 0.002);
  }

  buy() {
    if (!this.ctx || this.muted) return;
    const t = this.t + 0.001;
    this.tone('sine', 780, 780, 0.07, 0.34, t, 0.003);
    this.tone('sine', 1180, 1180, 0.12, 0.28, t + 0.06, 0.003);
  }

  lose() {
    if (!this.ctx || this.muted) return;
    const t = this.t + 0.001;
    this.tone('sine', 500, 300, 0.18, 0.34, t, 0.006);
    this.tone('sine', 380, 250, 0.3, 0.28, t + 0.12, 0.006);
  }

  /* ---------------- v1.28.66 상자 개봉 3단계 연출 사운드 ----------------
   * ① 두근거림 — 탭할수록 피치가 오르는 낮은 쿵 + 뚜껑 삐걱. ② 팡! — 플래시·파티클 폭발 + 팡파레.
   * ③ 카드 톡! — 보상 카드가 한 장씩 튀어나올 때마다 짧은 톡. 톤·노이즈 모두 기존 Web Audio 합성 그대로. */
  chestTap(n, total, tier, key) {
    if (!this.ctx || this.muted) return;
    this.stat.chest = (this.stat.chest || 0) + 1;
    const t = this.t + 0.001;
    const k = Math.max(1, Math.min(4, n || 1));
    /* v1.29.24 — 심장박동 두근(루브-더브): 탭이 쌓일수록 조금씩 커지고 높아집니다 */
    this.tone('sine', 118 + k * 16, 60 + k * 6, 0.15, 0.34 + k * 0.04, t, 0.006);
    this.tone('triangle', 240 + k * 36, 146 + k * 24, 0.09, 0.17, t + 0.01, 0.004);
    this.noise(0.06, 'lowpass', 500 + k * 80, 0.8, 0.10 + k * 0.02, t, 220);
    if (total) {
      /* v1.29.24 — 라이징 오디오(기대감 빌드업): 둘째 박동 + 상승 톤 + 숨 차오르는 노이즈 스웰.
       *  탭 진행(k/total)과 등급(tier)이 높을수록 상승 폭이 커집니다. */
      const tk = Math.max(0, Math.min(6, tier | 0));
      const f = Math.max(0.05, Math.min(1, k / Math.max(1, total)));
      this.tone('sine', 54 + k * 10, 56 + k * 10, 0.13, 0.22 + f * 0.05, t + 0.075, 0.008);
      this.tone('triangle', 300 + f * 160 + tk * 22, 520 + f * 520 + tk * 70, 0.2, 0.10 + f * 0.07 + tk * 0.008, t + 0.02, 0.03);
      this.noise(0.22, 'bandpass', 700 + f * 600 + tk * 60, 1.6, 0.085 + f * 0.045, t + 0.02, 1900 + f * 1500 + tk * 160);
      this.stat.chestTease = (this.stat.chestTease || 0) + 1;
    }
  }
  /* v1.29.24 — 승급 반전 ①약한 빛: 하위 등급 색의 짧고 여린 '톡' (한 박자 멈춤 직전) */
  chestFakeWeak(keyIdx) {
    if (!this.ctx || this.muted) return;
    this.stat.chestFake = (this.stat.chestFake || 0) + 1;
    const t = this.t + 0.001;
    const s = Math.max(0, Math.min(5, keyIdx | 0));
    this.tone('sine', 220 + s * 40, 330 + s * 55, 0.085, 0.15, t, 0.006);
    this.tone('triangle', 440 + s * 70, 440 + s * 70, 0.055, 0.075, t + 0.02, 0.004);
    this.noise(0.045, 'bandpass', 1500 + s * 180, 2.2, 0.05, t);
  }
  /* v1.29.24 — 승급 반전 ②팡!: 실제 등급으로 승급하는 밝은 상승 화음 (히든은 프리즘 피니시 추가) */
  chestUpgrade(rankIdx) {
    if (!this.ctx || this.muted) return;
    this.stat.chestUp = (this.stat.chestUp || 0) + 1;
    const t = this.t + 0.001;
    const k = Math.max(1, Math.min(5, rankIdx | 0));
    const roots = [392.0, 440.0, 523.25, 587.33, 659.25];
    const r = roots[Math.min(roots.length - 1, k - 1)];
    [1, 1.25, 1.5, 2].forEach((m, j) => {
      this.tone('triangle', r * m, r * m, 0.16, 0.16, t + j * 0.028, 0.003);
      this.tone('sine', r * m * 2, r * m * 2, 0.1, 0.06, t + j * 0.028 + 0.008, 0.003);
    });
    this.noise(0.22, 'highpass', 4800, 0.8, 0.09, t + 0.02);
    if (k >= 5) this.tone('sine', 2637, 3520, 0.4, 0.1, t + 0.12, 0.012);
  }
  /* v1.29.24 — 프리미엄 박스(챌린저/프로/그랜드마스터) 골든 윙 플래시: 날갯짝 펼쳐지는 스웰 + 금빛 배음 */
  chestWings(tier) {
    if (!this.ctx || this.muted) return;
    this.stat.chestWings = (this.stat.chestWings || 0) + 1;
    const t = this.t + 0.001;
    const k = Math.max(1, Math.min(3, tier | 0));
    this.noise(0.42, 'bandpass', 1100, 1.1, 0.15, t, 4200);
    [0, 0.045, 0.09].forEach((d, i) => this.tone('triangle', 1174.66 + i * 196 + k * 40, 1567.98 + i * 196, 0.3, 0.11, t + d, 0.02));
    this.tone('sine', 196 + k * 16, 330 + k * 22, 0.42, 0.17, t, 0.06);
  }
  chestBurst(tier) {
    if (!this.ctx || this.muted) return;
    this.stat.chest = (this.stat.chest || 0) + 1;
    const t = this.t + 0.001;
    const hi = tier >= 2;
    this.noise(hi ? 0.34 : 0.22, 'bandpass', hi ? 2400 : 1700, 0.7, hi ? 0.30 : 0.22, t, 420);
    this.tone('sine', hi ? 180 : 150, 46, 0.26, hi ? 0.5 : 0.4, t, 0.004);
    if (hi) {
      this.noise(0.5, 'highpass', 3200, 0.8, 0.16, t + 0.02);
      const notes = [523, 659, 784, 1047, 1319, 1568];
      notes.forEach((f, i) => this.tone('triangle', f, f, 0.22, 0.25, t + 0.04 + i * 0.065, 0.004));
      this.tone('sine', 2093, 2637, 0.42, 0.18, t + 0.42, 0.01);
    } else {
      const notes = [440, 554, 659, 880];
      notes.forEach((f, i) => this.tone('triangle', f, f, 0.17, 0.21, t + 0.04 + i * 0.07, 0.004));
    }
  }
  chestCard(i) {
    if (!this.ctx || this.muted) return;
    const t = this.t + 0.001;
    const k = Math.max(0, Math.min(6, i || 0));
    this.tone('sine', 640 + k * 90, 960 + k * 120, 0.085, 0.26, t, 0.003);
    this.noise(0.028, 'highpass', 4200, 0.8, 0.07, t);
  }
  /* v1.28.91 — 묵직한 타격(0.15초 정적 히트스톱 직후): 서브 썸 + 저역 노이즈 + 금속 울림 */
  chestImpact(tier) {
    if (!this.ctx || this.muted) return;
    this.stat.chest = (this.stat.chest || 0) + 1;
    const t = this.t + 0.001;
    const hi = tier >= 2;
    this.tone('sine', 96, 34, 0.34, hi ? 0.62 : 0.5, t, 0.004);
    this.tone('triangle', 180, 52, 0.22, 0.34, t + 0.004, 0.004);
    this.noise(0.16, 'lowpass', 420, 0.8, hi ? 0.34 : 0.26, t, 160);
    this.noise(0.05, 'highpass', 2600, 0.8, 0.1, t + 0.01);
  }
  /* v1.28.78 — 4단계 사운드 싱크: 동전이 골드 칸으로 빨려 들어갈 때 짤랑임(금속 배음 3줄) */
  chestCoin() {
    if (!this.ctx || this.muted) return;
    this.stat.chest = (this.stat.chest || 0) + 1;
    const t = this.t + 0.001;
    for (let i = 0; i < 4; i++) {
      const f = 1320 + i * 190;
      this.tone('triangle', f, f * 0.94, 0.16, 0.14, t + i * 0.055, 0.003);
      this.tone('sine', f * 2.02, f * 1.9, 0.1, 0.07, t + i * 0.055, 0.002);
    }
    this.noise(0.09, 'highpass', 5200, 0.8, 0.08, t);
  }
  /* v1.28.78 — 4단계 사운드 싱크: 전설/히든 팡파르(히든은 프리즘 상승 피니시 추가) */
  chestFanfare(prism) {
    if (!this.ctx || this.muted) return;
    this.stat.chest = (this.stat.chest || 0) + 1;
    const t = this.t + 0.001;
    const notes = [523, 659, 784, 1047, 1319, 1568, 2093];
    notes.forEach((f, i) => {
      this.tone('triangle', f, f, 0.26, 0.22, t + i * 0.07, 0.004);
      this.tone('sine', f * 2, f * 2, 0.18, 0.08, t + i * 0.07 + 0.01, 0.003);
    });
    if (prism) {
      this.tone('sine', 2637, 3520, 0.55, 0.16, t + 0.52, 0.012);
      this.noise(0.5, 'highpass', 6000, 0.7, 0.08, t + 0.05);
    }
    this.tone('sine', 196, 98, 0.5, 0.28, t, 0.006);
  }

  /* ---------------- v1.29.24 보스 등장 스팅어 ----------------
   * 승급 보스 인트로 배너(1.85초)에 맞춘 웅장한 금관 코드 팡파르 — 팀파니 쿵 + 상승 3음 픽업 +
   * 단호한 단조 코드(Dm: D-A-D-F-A, 최종 보스는 한 옥타브 더 두껍게) + 심벌 스웰. */
  bossIntro(final) {
    if (!this.ctx || this.muted) return;
    this.stat.boss = (this.stat.boss || 0) + 1;
    const t = this.t + 0.001;
    const fin = !!final;
    const g = fin ? 1 : 0.86;
    // 팀파니 쿵 + 저역 포효
    this.tone('sine', 96, 40, 0.5, 0.68 * g, t, 0.004);
    this.noise(0.24, 'lowpass', 340, 0.8, 0.42 * g, t, 130);
    // 상승 3음 픽업 (D3 → A3 → D4)
    this.tone('sawtooth', 146.83, 146.83, 0.16, 0.12 * g, t + 0.02, 0.012);
    this.tone('triangle', 146.83, 146.83, 0.16, 0.2 * g, t + 0.02, 0.012);
    this.tone('sawtooth', 220.0, 220.0, 0.16, 0.12 * g, t + 0.14, 0.012);
    this.tone('triangle', 220.0, 220.0, 0.16, 0.2 * g, t + 0.14, 0.012);
    this.tone('sawtooth', 293.66, 293.66, 0.18, 0.13 * g, t + 0.26, 0.012);
    this.tone('triangle', 293.66, 293.66, 0.18, 0.22 * g, t + 0.26, 0.012);
    // 메인 코드 (Dm): D3 A3 D4 F4 A4 — 금관(sawtooth) + 몸통(triangle)
    const chord = fin ? [146.83, 220.0, 293.66, 349.23, 440.0, 587.33] : [146.83, 220.0, 293.66, 349.23, 440.0];
    const t0 = t + 0.42;
    chord.forEach((f, i) => {
      const gg = (i < 2 ? 0.15 : 0.125) * g * (fin ? 1.08 : 1);
      this.tone('sawtooth', f, f, fin ? 1.15 : 0.95, gg, t0 + i * 0.008, 0.03);
      this.tone('triangle', f * 0.5, f * 0.5, fin ? 1.15 : 0.95, gg * 1.25, t0 + i * 0.008, 0.03);
    });
    // 코드와 함께 터지는 팀파니 + 심벌 스웰
    this.tone('sine', 84, 38, 0.55, 0.72 * g, t0, 0.004);
    this.noise(0.12, 'lowpass', 300, 0.8, 0.36 * g, t0, 120);
    this.noise(fin ? 0.9 : 0.65, 'highpass', 4800, 0.7, (fin ? 0.2 : 0.15) * g, t0 + 0.02, 6200);
    if (fin) {
      // 최종 보스: 한 옥타브 위 하이라이트 + 긴 꼬리
      this.tone('triangle', 880, 880, 0.5, 0.1, t0 + 0.5, 0.02);
      this.tone('sine', 1174.66, 1174.66, 0.55, 0.08, t0 + 0.54, 0.02);
      this.tone('sine', 73.42, 36.71, 0.8, 0.5, t0 + 0.75, 0.01);
    }
  }

  /* ---------------- v1.29.24 프리미엄 박스 개봉 팡파르 ----------------
   * tier 1 챌린저 · 2 프로 · 3 그랜드 마스터 — 등급이 오를수록 음이 늘고 화음이 두꺼워집니다(장조 팡파르). */
  premiumFanfare(tier) {
    if (!this.ctx || this.muted) return;
    this.stat.premiumFanfare = (this.stat.premiumFanfare || 0) + 1;
    const t = this.t + 0.001;
    const k = Math.max(1, Math.min(3, tier | 0));
    const g = k === 3 ? 1 : (k === 2 ? 0.9 : 0.8);
    const seq = k === 3 ? [523.25, 659.25, 783.99, 1046.5, 1318.51, 1567.98, 2093.0]
      : (k === 2 ? [440.0, 554.37, 659.25, 880.0, 1108.73, 1318.51] : [523.25, 659.25, 783.99, 1046.5]);
    const step = k === 3 ? 0.068 : (k === 2 ? 0.075 : 0.082);
    seq.forEach((f, i) => {
      this.tone('triangle', f, f, 0.26, 0.24 * g, t + i * step, 0.004);
      this.tone('sine', f * 2, f * 2, 0.18, 0.085 * g, t + i * step + 0.01, 0.003);
      this.tone('sawtooth', f * 0.5, f * 0.5, 0.2, 0.05 * g, t + i * step, 0.006);
    });
    // 저음 베이스 + 심벌 스웰 + (2·3등급) 코드 패드
    this.tone('sine', k === 3 ? 130.81 : 110.0, k === 3 ? 65.41 : 55.0, 0.7, 0.42 * g, t, 0.006);
    this.noise(k === 3 ? 0.7 : 0.5, 'highpass', 5200, 0.7, 0.13 * g, t + 0.03, 6500);
    if (k >= 2) {
      const pad = k === 3 ? [261.63, 329.63, 392.0, 523.25] : [220.0, 277.18, 329.63, 440.0];
      const tp = t + seq.length * step + 0.02;
      pad.forEach((f) => {
        this.tone('triangle', f, f, 0.55, 0.11 * g, tp, 0.02);
        this.tone('sawtooth', f, f, 0.55, 0.045 * g, tp, 0.02);
      });
      this.tone('sine', 96, 44, 0.5, 0.5 * g, tp, 0.004);
    }
    if (k === 3) {
      this.tone('sine', 2637, 3520, 0.55, 0.14, t + seq.length * step + 0.12, 0.012);
      this.tone('triangle', 1567.98, 2093.0, 0.5, 0.12, t + seq.length * step + 0.2, 0.02);
    }
  }

  /* ---------------- v1.28 액티브 스킬 효과음 ----------------
   * kind: cast(시전 차지) · castRemote(상대 시전) · active(발동) · activeRemote ·
   *       burst(불꽃 폭발) · block(철벽수비 자동 수비) */
  skill(id, kind) {
    if (!this.ctx || this.muted) return;
    const t = this.t + 0.001;
    if (kind === 'cast' || kind === 'castRemote') {
      const soft = kind === 'castRemote' ? 0.65 : 1;
      // 차오르는 상승음 + 숨 고르는 노이즈
      this.tone('sine', 240, 880, 0.42, 0.19 * soft, t, 0.16);
      this.tone('triangle', 360, 1320, 0.46, 0.105 * soft, t + 0.04, 0.2);
      this.noise(0.48, 'bandpass', 520, 1.4, 0.15 * soft, t, 2600);
      return;
    }
    if (kind === 'burst') {
      this.noise(0.32, 'lowpass', 1800, 0.7, 0.78, t, 180);
      this.tone('sine', 130, 42, 0.34, 0.82, t, 0.005);
      this.noise(0.16, 'highpass', 3200, 0.8, 0.48, t);
      return;
    }
    if (kind === 'block') {
      this.tone('triangle', 1480, 980, 0.12, 0.3, t, 0.003);
      this.tone('sine', 880, 1180, 0.1, 0.22, t + 0.02, 0.004);
      this.noise(0.08, 'bandpass', 2400, 1.4, 0.36, t);
      return;
    }
    const remote = kind === 'activeRemote';
    const g = remote ? 0.68 : 1;
    if (id === 'time_freeze') {
      // 유리처럼 내려앉는 시계 소리 + 낮은 웅웅거림
      this.tone('sine', 1560, 620, 0.5, 0.28 * g, t, 0.02);
      this.tone('triangle', 980, 420, 0.62, 0.22 * g, t + 0.05, 0.03);
      this.tone('sine', 72, 54, 0.85, 0.38 * g, t, 0.05);
      this.noise(0.6, 'bandpass', 2600, 2.2, 0.15 * g, t, 900);
    } else if (id === 'flame_smash') {
      this.noise(0.42, 'bandpass', 780, 0.6, 0.55 * g, t, 2200);
      this.tone('triangle', 260, 620, 0.3, 0.22 * g, t, 0.04);
      this.noise(0.2, 'highpass', 3600, 0.7, 0.26 * g, t + 0.08);
    } else if (id === 'iron_defense') {
      // 금속 방패가 울리는 소리
      this.tone('triangle', 740, 740, 0.34, 0.28 * g, t, 0.004);
      this.tone('sine', 1110, 1110, 0.42, 0.2 * g, t + 0.01, 0.004);
      this.tone('sine', 1480, 1320, 0.3, 0.15 * g, t + 0.04, 0.006);
      this.noise(0.12, 'bandpass', 3000, 1.2, 0.34 * g, t);
    } else if (id === 'gale_step') {
      // 바람이 휙 감기는 소리
      this.noise(0.46, 'bandpass', 620, 0.8, 0.48 * g, t, 2400);
      this.tone('sine', 520, 880, 0.26, 0.15 * g, t, 0.06);
    } else {
      this.tone('sine', 660, 990, 0.2, 0.25 * g, t, 0.01);
    }
  }
}

export const sfx = new Sfx();

/* v1.28.69 — 샷별 타구음 설계표(검증용) — 주파수/노이즈/배음이 구질마다 다릅니다 */
export const SHOT_SOUND_SPEC = {
  clear:      { noise: 1200, tone: 300, dur: 0.13, evoHz: 920 },
  lift:       { noise: 1200, tone: 300, dur: 0.14, evoHz: 820 },
  under:      { noise: 1200, tone: 300, dur: 0.14, evoHz: 820 },
  drop:       { noise: 3000, tone: 800, dur: 0.05, evoHz: 1320 },
  crossDrop:  { noise: 2200, tone: 620, dur: 0.06, evoHz: 0 },
  jumpDrop:   { noise: 2700, tone: 800, dur: 0.045, evoHz: 0 },
  hairpin:    { noise: 4600, tone: 1700, dur: 0.042, evoHz: 2600 },
  drive:      { noise: 1200, tone: 340, dur: 0.07, evoHz: 1040 },
  push:       { noise: 1350, tone: 330, dur: 0.06, evoHz: 990 },
  smash:      { noise: 2600, tone: 150, dur: 0.17, evoHz: 1480 },
  jumpSmash:  { noise: 2900, tone: 172, dur: 0.19, evoHz: 1620 },
  kill:       { noise: 2300, tone: 128, dur: 0.20, evoHz: 1320 },
  cut:        { noise: 3400, tone: 520, dur: 0.055, evoHz: 1180 },
  serve:      { noise: 2350, tone: 640, dur: 0.05, evoHz: 0 },
};
sfx.spec = SHOT_SOUND_SPEC;
