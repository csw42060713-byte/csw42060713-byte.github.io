/* ============================================================
 * js/smashsound.js — v1.28.68 (셔틀릭스 smashsound.js Web Audio 합성 이식)
 *   🔊 스매시 소리 — 효과마다 다른 소리 (불 · 얼음 · 번개 · 물결 · 용암 · 셀레스티얼 · 바닥 강타)
 *   · 오디오 파일 0B — AudioContext 로 그 자리에서 합성(오프라인·CSP 안전).
 *   · 브라우저 자동재생 규칙: 사용자 손짓 안에서 unlock() 후 play().
 *   · 층(layer) 목록은 값만 든 데이터라서 검증에서 효과별 소리가 실제로 다른지 확인 가능.
 *   · 정타음은 임팩트 시각(HIT_AT = 0.346초 = WIND 0.250 + SWING 0.096)에 맞춰 예약합니다.
 * ============================================================ */
const VOLUME = 0.72;
const HIT_AT = 0.346;
let AC = null, MASTER = null, NOISE = null, MUTED = false;

function supported() { return typeof window !== 'undefined' && !!(window.AudioContext || window.webkitAudioContext); }

function noiseBuffer(ac) {
  const len = Math.floor(ac.sampleRate * 0.7);
  const buf = ac.createBuffer(1, len, ac.sampleRate);
  const d = buf.getChannelData(0);
  let seed = 12345;
  for (let i = 0; i < len; i++) {
    seed = (seed * 1664525 + 1013904223) & 0x7fffffff;
    d[i] = (seed / 0x7fffffff) * 2 - 1;
  }
  return buf;
}

function ctx() {
  if (!supported()) return null;
  if (AC) return AC;
  try {
    AC = new (window.AudioContext || window.webkitAudioContext)();
    MASTER = AC.createGain();
    MASTER.gain.value = MUTED ? 0 : VOLUME;
    MASTER.connect(AC.destination);
    NOISE = noiseBuffer(AC);
  } catch (e) { AC = null; MASTER = null; NOISE = null; }
  return AC;
}

function unlock() {
  const ac = ctx();
  if (!ac) return false;
  if (ac.state === 'suspended' && ac.resume) { try { ac.resume(); } catch (e) { /* 다음 손짓 */ } }
  return true;
}

function noise(at, dur, gain, freq, q, filter, freqTo) {
  return { kind: 'noise', at, dur, gain, freq, q: q == null ? 1 : q, filter: filter || 'bandpass', freqTo: freqTo == null ? 0 : freqTo };
}
function tone(at, dur, gain, freq, type, freqTo) {
  return { kind: 'tone', at, dur, gain, freq, type: type || 'sine', freqTo: freqTo == null ? 0 : freqTo };
}

const LABEL = {
  none: '기본 스매시', fire: '불꽃 스매시', ice: '얼음 스매시', thunder: '번개 셔틀', slam: '바닥 강타',
  riptide: '아쿠아 리플', ember: '용암 균열', celestial: '셀레스티얼 프리즘',
};
/* 게임 효과 id → 셔틀릭스 합성 소리 계열 */
const FAMILY = {
  blaze: 'fire', fire: 'fire', ember: 'ember', ice: 'ice', snow: 'ice', cloud: 'ice',
  thunder: 'thunder', goldbolt: 'thunder', void: 'thunder', spark: 'thunder',
  riptide: 'riptide', celestial: 'celestial', prism: 'celestial', aurora: 'celestial',
  wind: 'none', speed: 'none', blossom: 'none', none: 'none',
};
function familyOf(fx) { return FAMILY[String(fx || 'none')] || 'none'; }

function swingLayer(lo, hi, gain) { return noise(0.01, 0.30, gain == null ? 0.16 : gain, lo, 1.25, 'bandpass', hi); }
function hitCore(out) {
  out.push(tone(HIT_AT, 0.170, 0.62, 210, 'sine', 62));
  out.push(tone(HIT_AT + 0.004, 0.300, 0.34, 96, 'sine', 44));
  out.push(noise(HIT_AT, 0.060, 0.62, 1500, 1.1, 'bandpass'));
  out.push(noise(HIT_AT - 0.004, 0.022, 0.40, 3400, 0.8, 'highpass'));
  out.push(noise(HIT_AT + 0.012, 0.045, 0.26, 2600, 2.4, 'bandpass'));
  return out;
}

/* 효과별 소리 층 — 값만 든 데이터(검증·signature 공용) */
export function smashLayers(fx, kind) {
  const k = kind === 'slam' ? 'slam' : 'air';
  const id = familyOf(fx);
  const out = [];
  if (k === 'slam') {
    out.push(noise(0.01, 0.26, 0.18, 900, 1.2, 'bandpass', 2400));
    out.push(tone(HIT_AT, 0.560, 0.92, 132, 'sine', 34));
    out.push(noise(HIT_AT, 0.320, 0.46, 300, 0.8, 'lowpass'));
    out.push(noise(HIT_AT + 0.008, 0.620, 0.26, 1180, 9, 'bandpass'));
    out.push(noise(HIT_AT + 0.008, 0.520, 0.18, 2140, 12, 'bandpass'));
    out.push(noise(HIT_AT + 0.020, 0.090, 0.22, 5200, 1.2, 'highpass'));
    out.push(tone(HIT_AT + 0.676, 0.300, 0.11, 1568, 'triangle', 0));
    out.push(tone(HIT_AT + 0.696, 0.260, 0.085, 2093, 'sine', 0));
    out.push(tone(HIT_AT + 0.716, 0.230, 0.060, 1046, 'sine', 0));
    out.push(noise(HIT_AT + 0.650, 0.240, 0.095, 3200, 1.4, 'bandpass', 6800));
    return out;
  }
  if (id === 'fire') {
    out.push(swingLayer(600, 2100, 0.18));
    hitCore(out);
    out.push(noise(HIT_AT + 0.004, 0.480, 0.40, 520, 0.9, 'lowpass', 130));
    out.push(tone(HIT_AT + 0.010, 0.340, 0.15, 86, 'sawtooth', 48));
    for (let f = 0; f < 6; f++) out.push(noise(HIT_AT + 0.035 + f * 0.048, 0.038, 0.11 + (f % 3) * 0.02, 900 + (f % 4) * 340, 3.2, 'bandpass'));
    return out;
  }
  if (id === 'ice') {
    out.push(swingLayer(900, 3000, 0.15));
    hitCore(out);
    const CHIME = [2093, 2637, 3136, 4186, 5274];
    for (let c = 0; c < CHIME.length; c++) out.push(tone(HIT_AT + 0.004 + c * 0.014, 0.30 + c * 0.045, 0.13 - c * 0.014, CHIME[c], c % 2 ? 'triangle' : 'sine', 0));
    out.push(noise(HIT_AT + 0.006, 0.300, 0.20, 5200, 0.9, 'highpass'));
    out.push(tone(HIT_AT + 0.02, 0.180, 0.10, 784, 'sine', 0));
    out.push(noise(HIT_AT + 0.055, 0.040, 0.14, 6400, 1.0, 'highpass'));
    return out;
  }
  if (id === 'thunder') {
    out.push(swingLayer(1100, 3600, 0.16));
    hitCore(out);
    for (let t = 0; t < 5; t++) out.push(noise(HIT_AT + t * 0.024, 0.030, 0.34 - t * 0.03, 1800 + (t % 3) * 900, 4.2, 'bandpass'));
    out.push(tone(HIT_AT + 0.002, 0.260, 0.20, 2400, 'sawtooth', 90));
    out.push(noise(HIT_AT + 0.060, 0.420, 0.17, 120, 0.7, 'lowpass'));
    return out;
  }
  if (id === 'riptide') {
    out.push(swingLayer(800, 2600, 0.16));
    hitCore(out);
    out.push(noise(HIT_AT + 0.002, 0.300, 0.34, 900, 0.7, 'lowpass', 260));
    out.push(noise(HIT_AT + 0.010, 0.150, 0.26, 1600, 1.6, 'bandpass', 700));
    const DROP = [1174, 1568, 2093, 1760, 2637];
    for (let w = 0; w < DROP.length; w++) out.push(tone(HIT_AT + 0.030 + w * 0.036, 0.090 + w * 0.012, 0.085 - w * 0.008, DROP[w], 'sine', DROP[w] * 1.16));
    out.push(noise(HIT_AT + 0.120, 0.360, 0.10, 3400, 1.2, 'highpass'));
    return out;
  }
  if (id === 'ember') {
    out.push(swingLayer(560, 1900, 0.18));
    hitCore(out);
    out.push(tone(HIT_AT, 0.420, 0.50, 104, 'sine', 40));
    out.push(noise(HIT_AT + 0.004, 0.260, 0.40, 420, 0.8, 'lowpass', 120));
    out.push(noise(HIT_AT + 0.020, 0.120, 0.22, 2600, 3.0, 'bandpass'));
    for (let e = 0; e < 7; e++) out.push(noise(HIT_AT + 0.048 + e * 0.042, 0.032, 0.10 + (e % 3) * 0.02, 1100 + (e % 4) * 420, 3.4, 'bandpass'));
    out.push(tone(HIT_AT + 0.010, 0.300, 0.14, 74, 'sawtooth', 42));
    return out;
  }
  if (id === 'celestial') {
    out.push(swingLayer(900, 3200, 0.15));
    hitCore(out);
    const CEL = [1397, 1760, 2093, 2794, 3520];
    for (let q = 0; q < CEL.length; q++) out.push(tone(HIT_AT + 0.003 + q * 0.011, 0.42 + q * 0.075, 0.14 - q * 0.018, CEL[q], q % 2 ? 'triangle' : 'sine', 0));
    const CLINK = [0, 0.030, 0.062, 0.098];
    for (let qq = 0; qq < CLINK.length; qq++) out.push(tone(HIT_AT + CLINK[qq], 0.075, 0.10 - qq * 0.014, 2637 + (qq % 3) * 660, 'sine', 0));
    out.push(noise(HIT_AT + 0.010, 0.360, 0.16, 1200, 0.9, 'highpass', 6800));
    out.push(noise(HIT_AT + 0.090, 0.240, 0.10, 4800, 1.4, 'bandpass', 7200));
    out.push(tone(HIT_AT + 0.012, 0.320, 0.12, 523, 'sine', 392));
    return out;
  }
  out.push(swingLayer(700, 2800, 0.17));
  hitCore(out);
  out.push(noise(HIT_AT + 0.010, 0.180, 0.14, 900, 1.1, 'bandpass', 380));
  return out;
}

export function smashSoundSignature(fx, kind) {
  return (kind === 'slam' ? 'slam' : String(fx || 'none')) + '|' + smashLayers(fx, kind).map((l) => l.kind + Math.round(l.freq) + ':' + Math.round(l.dur * 1000) + ':' + Math.round(l.gain * 100)).join(',');
}

function playLayer(ac, l, t0) {
  const at = t0 + l.at;
  const end = at + Math.max(0.02, l.dur);
  const g = ac.createGain();
  g.gain.setValueAtTime(0, at);
  g.gain.linearRampToValueAtTime(Math.max(0.0001, l.gain), at + 0.008);
  g.gain.exponentialRampToValueAtTime(0.0001, end);
  g.connect(MASTER);
  let src;
  if (l.kind === 'noise') {
    if (!NOISE) return;
    src = ac.createBufferSource();
    src.buffer = NOISE; src.loop = true;
    const flt = ac.createBiquadFilter();
    flt.type = l.filter;
    flt.frequency.setValueAtTime(Math.max(40, l.freq), at);
    if (l.freqTo) flt.frequency.exponentialRampToValueAtTime(Math.max(40, l.freqTo), end);
    flt.Q.value = l.q;
    src.connect(flt); flt.connect(g);
  } else {
    src = ac.createOscillator();
    src.type = l.type;
    src.frequency.setValueAtTime(Math.max(20, l.freq), at);
    if (l.freqTo) src.frequency.exponentialRampToValueAtTime(Math.max(20, l.freqTo), end);
    src.connect(g);
  }
  src.start(at);
  src.stop(end + 0.03);
  src.onended = () => { try { g.disconnect(); } catch (e) { /* 정리 */ } };
}

function play(fx, kind) {
  if (MUTED) return false;
  const ac = ctx();
  if (!ac || !MASTER) return false;
  if (ac.state === 'suspended' && ac.resume) { try { ac.resume(); } catch (e) { /* 다음 손짓 */ } }
  const list = smashLayers(fx, kind);
  const t0 = ac.currentTime + 0.005;
  for (let i = 0; i < list.length; i++) { try { playLayer(ac, list[i], t0); } catch (e) { /* 한 층 실패해도 나머지 */ } }
  return true;
}

/* 라켓 돌리기(모션) 소리 — 회전 휘두름 + 마무리 착지음 */
const MOTION_LABEL = { twist: '손목 트위스트', showcase: '쇼케이스 스핀', flip: '공중 3연속 스핀', flare: '플레어 백스핀' };
export function motionLayers(kind, timing) {
  const out = [];
  const spins = (timing && timing.spins && timing.spins.length) ? timing.spins : [80];
  const land = (timing && timing.landAt != null) ? timing.landAt : 800;
  for (let i = 0; i < spins.length; i++) {
    const at = Math.max(0.02, spins[i] / 1000);
    const k = spins.length > 1 ? i / (spins.length - 1) : 0;
    out.push(noise(at, 0.17 + 0.04 * k, 0.11 + 0.05 * k, 700 + 520 * k, 1.2, 'bandpass', 2200 + 1400 * k));
  }
  const L = Math.max(0.05, land / 1000);
  out.push(tone(L, 0.28, 0.70, 158, 'sine', 46));
  out.push(noise(L, 0.22, 0.40, 320, 0.8, 'lowpass'));
  out.push(noise(L + 0.008, 0.38, 0.15, 1550, 9, 'bandpass'));
  out.push(noise(L + 0.020, 0.055, 0.20, 5200, 1.2, 'highpass'));
  if (kind === 'flip' || kind === 'flare') out.push(tone(L + 0.004, 0.34, 0.26, 92, 'sine', 38));
  return out;
}
function playMotion(kind, timing) {
  if (MUTED) return false;
  const ac = ctx();
  if (!ac || !MASTER) return false;
  if (ac.state === 'suspended' && ac.resume) { try { ac.resume(); } catch (e) { /* 다음 손짓 */ } }
  const list = motionLayers(kind, timing);
  const t0 = ac.currentTime + 0.005;
  for (let i = 0; i < list.length; i++) { try { playLayer(ac, list[i], t0); } catch (e) { /* 한 층 실패해도 나머지 */ } }
  return true;
}

export const smashSound = {
  supported, unlock, play, layers: smashLayers, signature: smashSoundSignature, familyOf,
  motion: playMotion, motionLayers,
  motionLabel: (kind) => MOTION_LABEL[String(kind || '')] || '라켓 모션',
  label: (fx, kind) => (kind === 'slam' ? LABEL.slam : (LABEL[familyOf(fx)] || LABEL.none)),
  muted: () => MUTED,
  HIT_AT, VOLUME,
};
export default smashSound;
