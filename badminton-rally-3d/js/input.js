/* ============================================================
 * input.js — 왼쪽 엄지 이동(고정 조이스틱) · 화면 어디서나 스와이프 스윙
 *  손가락이 섞이지 않도록 포인터별로 역할을 고정합니다.
 *  스와이프는 '방향·세기·좌우 각도'만 넘기고, 구질(헤어핀/언더/푸시…,
 *  크로스 드롭/크로스 헤어핀)은 main 의 코트 구역 판정(shotmap.js)이 정합니다.
 *
 *  v1.20 — '자연스러운 조작' 집중 다듬기
 *   · 멀티터치: 조이스틱을 잡은 채 다른 손가락이 링 안쪽에서 시작해도,
 *     그 손가락이 14px 넘게 그으면 곧바로 스와이프 타격으로 승격합니다.
 *     (예전에는 링 안 두 번째 손가락이 통째로 무시되어 타격이 씹혔습니다)
 *     링 안에서 짧게 '톡' 친 것은 이동 중 실수이므로 스윙으로 만들지 않습니다.
 *   · 좌표 수집: getCoalescedEvents 로 프레임 사이 손가락 샘플까지 모아
 *     빠른 플릭에서도 궤적·속도가 뭉개지지 않습니다.
 *   · 시작 잡음 제거: 손가락이 닿는 순간의 3~6px 흔들림은 방향 판정에서 뺍니다
 *     (예전엔 그 흔들림이 첫 점으로 들어가 대각 판정이 흔들렸습니다).
 *   · 대기 후 플릭: 손가락을 대고 있다가 그은 경우(정지 구간)를 걷어내고
 *     실제로 그은 구간의 길이·속도로 판정합니다 — '멈칫 후 강타'가 약하게 나가지 않습니다.
 *   · 속도: 궤적 평균 속도에 마지막 110ms 가속분을 일부 반영해, 손끝에서 힘을
 *     싣는 자연스러운 플릭이 그대로 세기로 이어집니다(구간 공식 임계값은 그대로).
 *   · 놓을 때: 70ms 감속 램프 — 손을 떼도 몸이 뚝 멈추지 않고 한 걸음 마무리합니다.
 *   · 데드존 히스테리시스(들어갈 때 10% / 나올 때 5.5%)로 경계에서 떨림 없음.
 *
 *  v1.14 — 스와이프 판정은 '풀 스트로크'(손을 떼는 순간) 기준
 *   · 손가락이 18px 움직이는 순간 순간속도로 찍어 버리면 같은 힘으로 내려쳐도
 *     어떤 땐 드롭, 어떤 땐 스매시로 튀었습니다. 이제 궤적 전체(길이·평균/피크 속도·
 *     최종 지점)를 모아 손을 뗄 때 한 번 판정합니다(빠른 플릭도 손을 떼면 즉시).
 *   · 궤적이 중간에 꺾이면(오른쪽→왼쪽) 실전 페이크(크로스 전환·컷 드롭·홀드&플릭)로
 *     읽고, 공은 '꺾은 뒤 마지막 구간'의 방향·길이·속도로 날아갑니다.
 *
 *  v1.8.1 — 조작 규칙 정리(사용자 요청)
 *   · 이동은 '조이스틱 링 안'을 눌렀을 때만: 베이스는 화면 왼쪽 아래 고정,
 *     링 밖(왼쪽 위·가운데·오른쪽 전부)을 터치하면 곧바로 스와이프 타격입니다.
 *   · 조이스틱을 누른 채 다른 손가락으로 어디서든 스와이프(멀티터치) 가능.
 *   · 조이스틱 터치 판정은 링 반지름 × 1.15 (링 테두리를 살짝 두껍게 잡아
 *     손끝이 조금 빗나가도 '이동'으로 인식되게) — 베이스는 절대 따라오지 않습니다.
 * ============================================================ */
import { swipePower, detectDeception, pathLength } from './shotmap.js?v=1.29.27';

/* 스와이프 시작 잡음(손가락이 닿을 때의 흔들림)으로 보지 않을 최소 이동량 */
const NOISE_PX = 5;
/* 링 안에서 시작한 두 번째 손가락이 '타격'으로 승격되는 최소 이동량 */
const RING_SWIPE_PX = 14;
/* 손을 놓을 때 감속 램프 길이(ms) */
const RELEASE_MS = 70;

export class Input {
  constructor(canvas, el) {
    this.canvas = canvas;
    this.el = el; // { stick, knob }
    this.move = { x: 0, y: 0 };
    this.active = false;
    this.stick = {
      id: null, bx: 0, by: 0,            // 베이스 중심(화면 px)
      sx: 0, sy: 0, cx: 0, cy: 0,        // 호환용: 시작점/노브 중심
      size: 120, range: 40, home: { x: 0, y: 0 },
      out: false,                        // 데드존 히스테리시스 상태
      deadIn: 0.10, deadOut: 0.055,      // 들어갈 때 / 나올 때
      mag: 0,
    };
    this.swipe = {
      id: null, sx: 0, sy: 0, st: 0, moved: 0, fired: false,
      lastX: 0, lastY: 0, vmax: 0,
      ax: 0, ay: 0, at: 0, anchored: false,   // 잡음 제거 기준점
      ring: false,                            // 링 안에서 시작한 후보인가
    };
    this.lastStroke = null;   // 검증용 — 마지막 스트로크의 길이·속도·페이크
    this.smashAssist = false;   // v1.29.27 — 튜토리얼 5/5 스매시 단계에서만 켜지는 아래 스와이프 완화
    this.onSwing = null;
    this.onServe = null;
    this.onJump = null;
    this.onFirstTouch = null;
    this.keys = {};
    this.pointerCount = 0;
    this.enabled = true;
    this.swipeTrail = [];   // 화면 스와이프 잔상용 실제 점 기록 { x, y, t }
    this.onSwipeViz = null;  // (ev) => {} — ev.phase 'start' | 'move' | 'end' + x, y, t
    this._release = { x: 0, y: 0, t0: 0, raf: 0 };
    this.pointers = new Set();   // 지금 화면에 닿아 있는 포인터 id

    this._bind();
    this._layout();
  }

  setEnabled(v) {
    this.enabled = v;
    if (!v) { this.move.x = this.move.y = 0; this._releaseStick(); }
  }

  _bind() {
    const c = this.canvas;
    c.addEventListener('pointerdown', (e) => this._down(e), { passive: false });
    c.addEventListener('pointermove', (e) => this._move(e), { passive: false });
    c.addEventListener('pointerup', (e) => this._up(e), { passive: false });
    c.addEventListener('pointercancel', (e) => this._up(e, true), { passive: false });
    // 캡처가 풀리거나 포인터를 잃어도 이동이 붙잡힌 채 남지 않게
    c.addEventListener('lostpointercapture', (e) => {
      this.pointers.delete(e.pointerId);
      if (e.pointerId === this.stick.id) this._releaseStick();
      else if (e.pointerId === this.swipe.id) this._cancelSwipe();
    });
    c.addEventListener('contextmenu', (e) => e.preventDefault());

    window.addEventListener('keydown', (e) => {
      // 글자 입력창(스킨 코드 붙여넣기 등)에서는 단축키·스페이스·엔터를 가로채지 않습니다
      const t = e.target;
      if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.tagName === 'SELECT' || t.isContentEditable)) return;
      this.keys[e.key.toLowerCase()] = true;
      if (e.key === ' ' || e.key === 'Enter') {
        e.preventDefault();
        // Space 는 랠리 중에는 점프, 서브 차례에는 숏 서브
        const jumped = e.key === ' ' && this.onJump ? this.onJump() : false;
        if (!jumped && this.onServe) this.onServe('short');
      }
      if (!this.enabled) return;
      const k = e.key.toLowerCase();
      if (k === 'j') this._fire('smash', 0, 1);
      else if (k === 'k') this._fire('clear', 0, 0.85);
      else if (k === 'u') this._fire('drop', 0, 0.4);
      else if (k === 'i') this._fire('drive', 0, 0.7);
      else if (k === 'l') this.onServe && this.onServe('long');
    });
    window.addEventListener('keyup', (e) => { this.keys[e.key.toLowerCase()] = false; });
    window.addEventListener('blur', () => {
      this.keys = {}; this.move.x = this.move.y = 0; this.pointers.clear();
      this._releaseStick();
      this._cancelSwipe();
    });
    window.addEventListener('resize', () => this._layout());
    window.addEventListener('orientationchange', () => setTimeout(() => this._layout(), 140));
  }

  /** 조이스틱 크기·기본 위치(화면 왼쪽 아래)를 화면에 맞춰 잡습니다 — 베이스는 항상 고정 */
  _layout() {
    const s = this.el.stick;
    if (!s) return;
    const rect = s.getBoundingClientRect();
    const size = rect.width || s.offsetWidth || 120;
    this.stick.size = size;
    this.stick.range = Math.max(28, size * 0.33);
    if (size > 0) {
      this.stick.home.x = rect.left + size / 2;
      this.stick.home.y = rect.top + size / 2;
      this.stick.bx = this.stick.home.x;
      this.stick.by = this.stick.home.y;
    }
  }

  /** 조이스틱 터치 영역(고정 링) — 중심/반지름 */
  _zone() {
    const s = this.el.stick;
    const rect = s ? s.getBoundingClientRect() : null;
    const size = (rect && rect.width) || this.stick.size || 120;
    const r = size / 2;
    const cx = rect ? rect.left + r : this.stick.home.x;
    const cy = rect ? rect.top + r : this.stick.home.y;
    return { cx, cy, r: r * 1.15 };
  }

  _isUI(e) {
    const t = e.target;
    return t && t.closest && t.closest('button, .overlay, .shop, textarea, input, .serve-ui');
  }

  _down(e) {
    if (!this.enabled || this._isUI(e)) return;
    if (this.onFirstTouch) { this.onFirstTouch(); this.onFirstTouch = null; }
    e.preventDefault();
    // 손가락이 화면 밖으로 나가도 up/cancel 을 받도록 포인터를 붙잡습니다
    try { this.canvas.setPointerCapture(e.pointerId); } catch (err) { /* 미지원 무시 */ }
    this.pointers.add(e.pointerId);
    const x = e.clientX, y = e.clientY;
    const z = this._zone();
    // 이동은 오직 '조이스틱 링 안'에서만 — 베이스는 제자리 고정
    const onStick = Math.hypot(x - z.cx, y - z.cy) <= z.r;
    if (onStick && this.stick.id === null) {
      this._cancelRelease();
      this.stick.id = e.pointerId;
      this.active = true;
      this.stick.out = false;
      this.move.x = 0; this.move.y = 0;
      this.stick.bx = z.cx;
      this.stick.by = z.cy;
      this.stick.sx = this.stick.bx;
      this.stick.sy = this.stick.by;
      this._placeBase(0, 0);   // 고정 베이스 — 눌러도 위치가 움직이지 않습니다
      this._drag(x, y, true);
      return;
    }
    // 링 밖은 화면 왼쪽·오른쪽 구분 없이 전부 스와이프 타격.
    //  v1.20 — 링 안에 두 번째 손가락이 닿아도 '후보'로 받아 두고, 14px 넘게
    //   그으면 타격으로 승격합니다(예전엔 통째로 무시되어 타격이 씹혔습니다).
    if (this.swipe.id !== null) {
      // 취소 이벤트를 놓쳐 남아 있던 스와이프라면 정리하고 새로 시작합니다
      if (!this.pointers.has(this.swipe.id)) this._cancelSwipe();
      else return;
    }
    this._startSwipe(e.pointerId, x, y, onStick);
  }

  _startSwipe(id, x, y, fromRing) {
    const sw = this.swipe;
    const t = performance.now();
    sw.id = id;
    sw.sx = x; sw.sy = y;
    sw.st = t;
    sw.moved = 0;
    sw.fired = false;
    sw.vmax = 0;
    sw.lastX = x; sw.lastY = y;
    sw.ax = x; sw.ay = y; sw.at = t;
    sw.anchored = false;
    sw.ring = !!fromRing;
    this.swipeTrail = [];
    this._viz('start', x, y);
  }

  /** 스와이프 궤적을 main(잔상 캔버스)으로 넘깁니다 — 실제 화면 좌표 그대로 */
  _viz(phase, x, y) {
    const t = performance.now();
    if (phase !== 'end') {
      const last = this.swipeTrail[this.swipeTrail.length - 1];
      if (!last || Math.hypot(x - last.x, y - last.y) >= 1.2) {
        this.swipeTrail.push({ x, y, t });
        if (this.swipeTrail.length > 160) this.swipeTrail.shift();
      }
    }
    if (this.onSwipeViz) this.onSwipeViz({ phase, x, y, t, path: this.swipeTrail });
  }

  /** 손가락 한 점을 궤적에 넣고 시작 잡음 기준점을 잡습니다 */
  _swipePoint(x, y, t) {
    const sw = this.swipe;
    const dist = Math.hypot(x - sw.sx, y - sw.sy);
    if (dist > sw.moved) sw.moved = dist;
    // 시작 잡음 — 5px 넘게 실제로 움직인 첫 점을 '진짜 시작'으로 기록
    if (!sw.anchored && dist >= NOISE_PX) {
      sw.anchored = true;
      sw.ax = x; sw.ay = y; sw.at = t;
    }
    // 링 안 후보가 14px 넘게 그으면 타격으로 승격
    if (sw.ring && dist >= RING_SWIPE_PX) sw.ring = false;
    const last = this.swipeTrail[this.swipeTrail.length - 1];
    if (!last || Math.hypot(x - last.x, y - last.y) >= 0.8) {
      this.swipeTrail.push({ x, y, t });
      if (this.swipeTrail.length > 160) this.swipeTrail.shift();
    }
    sw.lastX = x; sw.lastY = y;
  }

  _move(e) {
    if (!this.enabled) return;
    if (e.pointerId === this.stick.id) {
      e.preventDefault();
      this._drag(e.clientX, e.clientY);
      return;
    }
    if (e.pointerId !== this.swipe.id) return;
    e.preventDefault();
    // v1.20 — 프레임 사이에 쌓인 손가락 샘플까지 받아 궤적·속도를 정확히
    const coalesced = e.getCoalescedEvents ? e.getCoalescedEvents() : null;
    const list = coalesced && coalesced.length ? coalesced : [e];
    let lx = e.clientX, ly = e.clientY;
    const now = performance.now();
    for (const ce of list) {
      const cx = ce.clientX != null ? ce.clientX : lx;
      const cy = ce.clientY != null ? ce.clientY : ly;
      lx = cx; ly = cy;
      // 이벤트 시각이 performance.now() 와 같은 시계가 아니면(브라우저 차이) 지금 시각으로
      let ct = ce.timeStamp && ce.timeStamp > 0 ? ce.timeStamp : now;
      if (Math.abs(ct - now) > 60000) ct = now;
      this._swipePoint(cx, cy, ct);
    }
    this._viz('move', lx, ly);
    // v1.14 — 스와이프 도중에는 쏘지 않습니다. 손을 떼는 순간 궤적 전체로 한 번만 판정
  }

  /** 궤적 전체의 길이·지속시간·평균/피크 속도 — 풀 스트로크 판정용 */
  _strokeStats(pts) {
    let len = 0, peak = 0;
    for (let i = 1; i < pts.length; i++) {
      const d = Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y);
      len += d;
      const dtm = Math.max(1, pts[i].t - pts[i - 1].t);
      if (d / dtm > peak) peak = d / dtm;
    }
    const dur = Math.max(16, pts.length > 1 ? pts[pts.length - 1].t - pts[0].t : 0);
    return { len, dur, avg: len / dur, peak };
  }

  /** 대기(정지) 구간을 걷어냅니다 — 대고 있다가 그은 플릭이 약해지지 않게 */
  _trimDwell(pts) {
    if (pts.length < 4) return pts;
    let i = 0, acc = 0;
    // 앞쪽: 실제로 6px 이상 그은 지점부터가 진짜 스트로크
    while (i < pts.length - 3 && acc < 6) {
      acc += Math.hypot(pts[i + 1].x - pts[i].x, pts[i + 1].y - pts[i].y);
      i++;
    }
    if (i > 0 && i < pts.length - 2) pts = pts.slice(i);
    return pts;
  }

  /** 마지막 windowMs 구간의 속도(px/ms) — 손끝에서 힘을 싣는 순간을 반영 */
  _recentSpeed(pts, windowMs) {
    if (pts.length < 3) return 0;
    const tEnd = pts[pts.length - 1].t;
    let i = pts.length - 1;
    let len = 0;
    while (i > 0 && tEnd - pts[i - 1].t <= windowMs) {
      len += Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y);
      i--;
    }
    const dur = Math.max(1, tEnd - pts[i].t);
    return len / dur;
  }

  /** 풀 스트로크 판정 — 궤적 전체(또는 페이크면 꺾은 뒤 마지막 구간)로 구질을 정합니다 */
  _judgeStroke() {
    let pts = this.swipeTrail;
    if (!pts.length) return null;
    // 시작 잡음 앞부분은 방향을 흐리므로 잘라 냅니다
    if (this.swipe.anchored) {
      const i = pts.findIndex((p) => p.t >= this.swipe.at - 0.5);
      if (i > 0 && i < pts.length - 2) pts = pts.slice(i);
    }
    pts = this._trimDwell(pts);
    if (!pts.length) return null;
    const st = this._strokeStats(pts);
    const first = pts[0], last = pts[pts.length - 1];
    let dx = last.x - first.x;
    let dy = last.y - first.y;
    // v1.20 — 평균 속도만 쓰면 '천천히 시작해 끝에서 치는' 자연스러운 플릭이 약해집니다.
    //  마지막 110ms 가속분을 45%만 반영해 세기를 손끝 감각에 맞춥니다.
    let speed = st.avg;
    const recent = this._recentSpeed(pts, 110);
    if (recent > speed * 1.15) speed += (recent - speed) * 0.45;
    // 가속분 반영은 최대 1.35배까지만 — 살짝 내리치는 드롭이 스매시로 튀지 않게
    speed = Math.min(speed, st.avg * 1.35 + 0.05);
    let dist = st.len;
    const dec = detectDeception(pts);
    if (dec) {
      // 페이크 성립 — 공의 실제 코스·세기는 '마지막 지점과 유효 구간'이 정합니다
      dx = dec.final.dx; dy = dec.final.dy;
      dist = Math.max(55, dec.final.len);
      speed = dec.final.speed;
    }
    const cls = this._classify(dx, dy, speed, dist);
    cls.dy = dy;                                   // v1.28.52 — 위로 향하는 성분(전위 대각 위 스와이프 판정용)
    cls.fake = dec ? { kind: dec.kind, side: dec.side, angle: dec.angle } : null;
    cls.stroke = {
      len: +st.len.toFixed(1), dur: Math.round(st.dur),
      avg: +st.avg.toFixed(2), peak: +st.peak.toFixed(2),
      recent: +recent.toFixed(2), used: +speed.toFixed(2),
      final: +dist.toFixed(1),
    };
    this.lastStroke = cls.stroke;
    return cls;
  }

  /** 조이스틱 노브·이동 벡터 갱신 (데드존 히스테리시스 + 부드러운 감도 곡선) */
  _drag(x, y, fresh) {
    const range = this.stick.range;
    let dx = x - this.stick.bx;
    let dy = y - this.stick.by;
    const d = Math.hypot(dx, dy);
    if (d > range) { dx = (dx / d) * range; dy = (dy / d) * range; }
    this.stick.cx = this.stick.bx + dx;
    this.stick.cy = this.stick.by + dy;
    const nx = dx / range, ny = dy / range;
    const mag = Math.min(1, Math.hypot(nx, ny));
    this.stick.mag = mag;
    /* v1.20 — 데드존에 히스테리시스: 들어갈 땐 10%, 나올 땐 5.5%.
     *  예전엔 한 값(3.5~9%)만 써서 경계에서 손가락 미세 떨림에 이동이 켜졌다 꺼졌다 했습니다. */
    const din = fresh ? 0.075 : this.stick.deadIn;
    if (!this.stick.out) {
      if (mag > din) this.stick.out = true;
    } else if (mag < this.stick.deadOut) {
      this.stick.out = false;
    }
    if (!this.stick.out) {
      this.move.x = 0; this.move.y = 0;
    } else {
      const dz = this.stick.deadOut;
      const k = Math.max(0, Math.min(1, (mag - dz) / (1 - dz)));
      const resp = k * (0.66 + 0.34 * k);   // 미세 조작은 부드럽게, 끝까지 밀면 최대 속도
      const inv = mag > 0 ? 1 / mag : 0;
      this.move.x = nx * inv * resp;
      this.move.y = ny * inv * resp;
    }
    this._knob(dx, dy);
  }

  _placeBase(ox, oy) {
    const s = this.el.stick;
    if (!s) return;
    s.classList.add('on', 'live');
    s.style.setProperty('--skx', (ox || 0).toFixed(1) + 'px');
    s.style.setProperty('--sky', (oy || 0).toFixed(1) + 'px');
  }

  /** 조이스틱을 화면에서 잠깐 강조 — 튜토리얼·서브 안내용 */
  flash() {
    const s = this.el.stick;
    if (!s) return;
    s.classList.add('flash');
    clearTimeout(this._flashT);
    this._flashT = setTimeout(() => s.classList.remove('flash'), 1200);
  }

  _knob(dx, dy) {
    /* v1.28.91 — pointermove 마다 style.transform 을 쓰지 않고 프레임당 1회 translate3d 로 GPU 합성
     *  (입력 이벤트가 여러 번 와도 레이아웃 계산 0 · 마지막 값만 rAF 에서 반영 → 입력 지연·끊김 최소화) */
    this._knobPendX = dx; this._knobPendY = dy;
    if (!this.el.knob) return;
    if (this._knobRaf) return;
    this._knobRaf = requestAnimationFrame(() => {
      this._knobRaf = 0;
      const k = this.el.knob;
      if (!k) return;
      const tr = 'translate3d(' + this._knobPendX.toFixed(1) + 'px,' + this._knobPendY.toFixed(1) + 'px,0)';
      if (this._knobTr !== tr) { this._knobTr = tr; k.style.transform = tr; }
    });
  }

  _cancelRelease() {
    if (this._release.raf) {
      cancelAnimationFrame(this._release.raf);
      this._release.raf = 0;
    }
  }

  /** v1.20 — 손을 떼도 70ms 감속: 뚝 끊기지 않고 마지막 걸음을 마무리합니다 */
  _releaseStick() {
    this.stick.id = null;
    this.active = false;
    this.stick.out = false;
    this.stick.mag = 0;
    this._knob(0, 0);
    const s = this.el.stick;
    if (s) {
      s.classList.remove('on', 'live');
      s.style.setProperty('--skx', '0px');
      s.style.setProperty('--sky', '0px');
    }
    const vx = this.move.x, vy = this.move.y;
    this._cancelRelease();
    if (Math.hypot(vx, vy) < 0.02) { this.move.x = 0; this.move.y = 0; return; }
    const t0 = performance.now();
    this._release.x = vx; this._release.y = vy; this._release.t0 = t0;
    const tick = () => {
      const t = Math.min(1, (performance.now() - t0) / RELEASE_MS);
      const e = (1 - t) * (1 - t);
      this.move.x = this._release.x * e;
      this.move.y = this._release.y * e;
      if (t < 1) this._release.raf = requestAnimationFrame(tick);
      else { this.move.x = 0; this.move.y = 0; this._release.raf = 0; }
    };
    this._release.raf = requestAnimationFrame(tick);
  }

  _cancelSwipe() {
    this.swipe.id = null;
    this.swipe.fired = true;
    this.swipe.ring = false;
    this.swipeTrail = [];
    if (this.onSwipeViz) this.onSwipeViz({ phase: 'end', x: 0, y: 0, t: performance.now(), path: [] });
  }

  _up(e, cancelled) {
    this.pointers.delete(e.pointerId);
    if (e.pointerId === this.stick.id) {
      this._releaseStick();
      return;
    }
    if (e.pointerId !== this.swipe.id) return;
    const sw = this.swipe;
    const x = e.clientX != null ? e.clientX : sw.lastX;
    const y = e.clientY != null ? e.clientY : sw.lastY;
    // 손을 떼는 지점까지 궤적에 넣어 마지막 지점을 정확히 반영합니다
    if (!cancelled) {
      const last = this.swipeTrail[this.swipeTrail.length - 1];
      if (!last || Math.hypot(x - last.x, y - last.y) >= 0.8) {
        this.swipeTrail.push({ x, y, t: performance.now() });
        if (this.swipeTrail.length > 160) this.swipeTrail.shift();
      }
    }
    const strokeLen = this.swipeTrail.length ? pathLength(this.swipeTrail) : 0;
    if (cancelled) {
      // 터치 취소(전화 수신·제스처 등)는 스윙으로 처리하지 않습니다
      sw.fired = true;
    } else if (!sw.fired) {
      if (sw.ring || (strokeLen < 20 && Math.max(sw.moved, strokeLen) < 20)) {
        // 링 안에서 짧게 톡 — 이동 중 실수이므로 스윙하지 않습니다
        //  (링 밖의 짧은 톡은 헤어핀/드롭 계열 — 구역에 따라 갈립니다)
        if (!sw.ring) {
          sw.fired = true;
          this._fire('drop', 0, 0.32, { dir: 'up', power: 0.32, aim: 0, tap: true });
        } else {
          sw.fired = true;
        }
      } else {
        // 풀 스트로크 판정 — 같은 힘으로 내려치면 같은 공이 나갑니다
        sw.fired = true;
        const cls = this._judgeStroke();
        if (cls) this._fire(cls.type, cls.aim, cls.power, cls);
      }
    }
    sw.id = null;
    sw.ring = false;
    this._viz('end', x, y);
  }

  _classify(dx, dy, speed, dist) {
    const ady = Math.abs(dy), adx = Math.abs(dx);
    const up = dy < 0;
    let power = swipePower(speed, dist);
    /* v1.28.36 — 위로 긋기(헤어핀·드롭 vs 언더·클리어)는 세기 곡선을 완만하게(초과분 ×0.84):
     *  손가락을 조금 빠르게 올려도 리프트·클리어로 덮이지 않고 헤어핀·드롭이 살아납니다. */
    /* v1.28.52 — 위로 기운 스와이프면 대각(완만한 각도, adx*0.55 이상)까지 모두 이 곡선을 씁니다 */
    if (dy < 0 && ady >= adx * 0.55) power = 0.20 + Math.max(0, power - 0.20) * 0.84;
    // 좌우 각도(연속) — 수직에서 기운 만큼(sin) 그대로 코스가 됩니다.
    //  작은 기울기 = 직선에 가깝게, 45° 이상 = 대각(크로스)
    const aim = Math.max(-1, Math.min(1, dx / Math.max(22, dist)));
    /* v1.29.27 — 🎓 튜토리얼 5/5 스매시 보조: 아래로 긋기만 하면(비스듬한 ↙↘·짧은 ↓ 포함)
     *  'flat(드라이브)'로 새지 않게 down 으로 보고, 세기도 최소 0.72로 올려 스매시가 한 번에 나가게 합니다.
     *  (기존: 수직에서 40° 이상 벌어지면 flat → 중위에서 drive / 짧은 스와이프는 세기 부족으로 drop) */
    if (this.smashAssist && dy > 0 && ady >= adx * 0.25) {
      return { dir: 'down', power: Math.max(power, 0.72), aim, speed, dist, type: 'smash', dy, assist: true };
    }
    const flat = ady < adx * 0.85;
    const dir = flat ? 'flat' : (up ? 'up' : 'down');
    // 예전 구질 키 — 서브·PC 단축키·구버전 호환용 기본값
    let type = 'clear';
    if (dir === 'down') type = 'smash';
    else if (dir === 'flat') type = 'drive';
    else type = power >= 0.55 ? 'clear' : 'drop';
    return { dir, power, aim, speed, dist, type, dy };   /* v1.28.36 — dist(px)도 classifier 로 전달해 위 스트로크 길이를 함께 봅니다 */
  }

  _fire(type, aim, power, gesture) {
    if (!this.enabled) return;
    this.lastGesture = gesture || { type, aim, power };
    if (this.onSwing) this.onSwing({ type, aim, power, gesture: gesture || null, at: performance.now() });
  }

  /** 키보드 이동 (WASD/화살표) */
  keyboardMove() {
    let x = 0, y = 0;
    const k = this.keys;
    if (k['a'] || k['arrowleft']) x -= 1;
    if (k['d'] || k['arrowright']) x += 1;
    if (k['w'] || k['arrowup']) y -= 1;
    if (k['s'] || k['arrowdown']) y += 1;
    const m = Math.hypot(x, y);
    if (m > 0) { x /= m; y /= m; }
    return { x, y };
  }
}
