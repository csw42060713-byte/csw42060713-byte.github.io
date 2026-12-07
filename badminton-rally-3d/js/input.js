/* ============================================================
 * input.js — 왼쪽 엄지 이동(고정 조이스틱) · 화면 어디서나 스와이프 스윙
 *  손가락이 섞이지 않도록 포인터별로 역할을 고정합니다.
 *  스와이프는 '방향·세기·좌우 각도'만 넘기고, 구질(헤어핀/언더/푸시…,
 *  크로스 드롭/크로스 헤어핀)은 main 의 코트 구역 판정(shotmap.js)이 정합니다.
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
import { swipePower, detectDeception, pathLength } from './shotmap.js?v=1.16.0';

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
    };
    this.swipe = { id: null, sx: 0, sy: 0, st: 0, moved: 0, fired: false, lastX: 0, lastY: 0, vmax: 0 };
    this.lastStroke = null;   // 검증용 — 마지막 스트로크의 길이·속도·페이크
    this.onSwing = null;
    this.onServe = null;
    this.onJump = null;
    this.onFirstTouch = null;
    this.keys = {};
    this.pointerCount = 0;
    this.enabled = true;
    this.swipeTrail = [];   // 화면 스와이프 잔상용 실제 점 기록 { x, y, t }
    this.onSwipeViz = null;  // (ev) => {} — ev.phase 'start' | 'move' | 'end' + x, y, t

    this._bind();
    this._layout();
  }

  setEnabled(v) { this.enabled = v; if (!v) { this.move.x = this.move.y = 0; this._releaseStick(); } }

  _bind() {
    const c = this.canvas;
    c.addEventListener('pointerdown', (e) => this._down(e), { passive: false });
    c.addEventListener('pointermove', (e) => this._move(e), { passive: false });
    c.addEventListener('pointerup', (e) => this._up(e), { passive: false });
    c.addEventListener('pointercancel', (e) => this._up(e, true), { passive: false });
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
    window.addEventListener('blur', () => { this.keys = {}; this.move.x = this.move.y = 0; this._releaseStick(); });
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
    const x = e.clientX, y = e.clientY;
    const z = this._zone();
    // 이동은 오직 '조이스틱 링 안'에서만 — 베이스는 제자리 고정
    const onStick = Math.hypot(x - z.cx, y - z.cy) <= z.r;
    if (onStick) {
      if (this.stick.id !== null) return;   // 이동 터치는 잔상 선을 그리지 않습니다
      this.stick.id = e.pointerId;
      this.active = true;
      this.move.x = 0; this.move.y = 0;
      this.stick.bx = z.cx;
      this.stick.by = z.cy;
      this.stick.sx = this.stick.bx;
      this.stick.sy = this.stick.by;
      this._placeBase(0, 0);   // 고정 베이스 — 눌러도 위치가 움직이지 않습니다
      this._drag(x, y, true);
    } else {
      // 링 밖은 화면 왼쪽·오른쪽 구분 없이 전부 스와이프 타격
      if (this.swipe.id !== null) return;
      this.swipe.id = e.pointerId;
      this.swipe.sx = x; this.swipe.sy = y;
      this.swipe.st = performance.now();
      this.swipe.moved = 0;
      this.swipe.fired = false;
      this.swipe.vmax = 0;
      this.swipe.lastX = x; this.swipe.lastY = y;
      this._viz('start', x, y);
    }
  }

  /** 스와이프 궤적을 main(잔상 캔버스)으로 넘깁니다 — 실제 화면 좌표 그대로 */
  _viz(phase, x, y) {
    const t = performance.now();
    if (phase === 'start') this.swipeTrail = [];
    if (phase !== 'end') {
      const last = this.swipeTrail[this.swipeTrail.length - 1];
      if (!last || Math.hypot(x - last.x, y - last.y) >= 1.2) {
        this.swipeTrail.push({ x, y, t });
        if (this.swipeTrail.length > 160) this.swipeTrail.shift();
      }
    }
    if (this.onSwipeViz) this.onSwipeViz({ phase, x, y, t, path: this.swipeTrail });
  }

  _move(e) {
    if (!this.enabled) return;
    if (e.pointerId === this.stick.id) {
      e.preventDefault();
      this._drag(e.clientX, e.clientY);
    } else if (e.pointerId === this.swipe.id) {
      e.preventDefault();
      const x = e.clientX, y = e.clientY;
      const dx = x - this.swipe.sx, dy = y - this.swipe.sy;
      const dist = Math.hypot(dx, dy);
      this.swipe.moved = Math.max(this.swipe.moved, dist);
      const dt = Math.max(1, performance.now() - this.swipe.st);
      const speed = dist / dt;
      this.swipe.vmax = Math.max(this.swipe.vmax, speed);
      this.swipe.lastX = x; this.swipe.lastY = y;
      this._viz('move', x, y);
      // v1.14 — 스와이프 도중에는 쏘지 않습니다. 손을 떼는 순간 궤적 전체로 한 번만 판정
      //  (예전에는 18px에서 순간속도로 찍어, 같은 힘에도 드롭↔스매시가 튀었습니다)
    }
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
    const dur = Math.max(1, pts.length > 1 ? pts[pts.length - 1].t - pts[0].t : 0);
    return { len, dur, avg: len / dur, peak };
  }

  /** 풀 스트로크 판정 — 궤적 전체(또는 페이크면 꺾은 뒤 마지막 구간)로 구질을 정합니다 */
  _judgeStroke() {
    const pts = this.swipeTrail;
    if (!pts.length) return null;
    const st = this._strokeStats(pts);
    const first = pts[0], last = pts[pts.length - 1];
    let dx = last.x - first.x;
    let dy = last.y - first.y;
    let speed = st.avg;
    let dist = st.len;
    const dec = detectDeception(pts);
    if (dec) {
      // 페이크 성립 — 공의 실제 코스·세기는 '마지막 지점과 유효 구간'이 정합니다
      dx = dec.final.dx; dy = dec.final.dy;
      dist = Math.max(55, dec.final.len);
      speed = dec.final.speed;
    }
    const cls = this._classify(dx, dy, speed, dist);
    cls.fake = dec ? { kind: dec.kind, side: dec.side, angle: dec.angle } : null;
    cls.stroke = {
      len: +st.len.toFixed(1), dur: Math.round(st.dur),
      avg: +st.avg.toFixed(2), peak: +st.peak.toFixed(2),
      final: +dist.toFixed(1),
    };
    this.lastStroke = cls.stroke;
    return cls;
  }

  /** 조이스틱 노브·이동 벡터 갱신 (데드존 + 부드러운 감도 곡선) */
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
    const dz = fresh ? 0.035 : 0.09;   // 데드존 — 처음 닿을 땐 조금만 움직여도 반응
    if (mag < dz) { this.move.x = 0; this.move.y = 0; }
    else {
      const k = (mag - dz) / (1 - dz);
      const resp = k * (0.62 + 0.38 * k);   // 미세 조작은 부드럽게, 끝까지 밀면 최대 속도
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
    const k = this.el.knob;
    if (!k) return;
    k.style.transform = 'translate(' + dx.toFixed(1) + 'px,' + dy.toFixed(1) + 'px)';
  }

  _releaseStick() {
    this.stick.id = null;
    this.active = false;
    this.move.x = this.move.y = 0;
    this._knob(0, 0);
    const s = this.el.stick;
    if (!s) return;
    s.classList.remove('on', 'live');
    s.style.setProperty('--skx', '0px');
    s.style.setProperty('--sky', '0px');
  }

  _up(e, cancelled) {
    if (e.pointerId === this.stick.id) {
      this._releaseStick();
    } else if (e.pointerId === this.swipe.id) {
      const sw = this.swipe;
      const x = e.clientX != null ? e.clientX : sw.lastX;
      const y = e.clientY != null ? e.clientY : sw.lastY;
      const dur = performance.now() - sw.st;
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
        if (strokeLen < 20 && Math.max(sw.moved, strokeLen) < 20) {
          // 짧은 톡 — 헤어핀/드롭 계열 (구역에 따라 갈립니다)
          //  v1.11 — 프레임이 밀린 기기에서도 톡이 묻히지 않게 시간 여유를 둡니다
          sw.fired = true;
          this._fire('drop', 0, 0.32, { dir: 'up', power: 0.32, aim: 0, tap: true });
        } else {
          // 풀 스트로크 판정 — 같은 힘으로 내려치면 같은 공이 나갑니다
          sw.fired = true;
          const cls = this._judgeStroke();
          if (cls) this._fire(cls.type, cls.aim, cls.power, cls);
        }
      }
      sw.id = null;
      this._viz('end', x, y);
    }
  }

  _classify(dx, dy, speed, dist) {
    const ady = Math.abs(dy), adx = Math.abs(dx);
    const up = dy < 0;
    const power = swipePower(speed, dist);
    // 좌우 각도(연속) — 수직에서 기운 만큼(sin) 그대로 코스가 됩니다.
    //  작은 기울기 = 직선에 가깝게, 45° 이상 = 대각(크로스)
    const aim = Math.max(-1, Math.min(1, dx / Math.max(22, dist)));
    const flat = ady < adx * 0.85;
    const dir = flat ? 'flat' : (up ? 'up' : 'down');
    // 예전 구질 키 — 서브·PC 단축키·구버전 호환용 기본값
    let type = 'clear';
    if (dir === 'down') type = 'smash';
    else if (dir === 'flat') type = 'drive';
    else type = power >= 0.55 ? 'clear' : 'drop';
    return { dir, power, aim, speed, dist, type };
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
