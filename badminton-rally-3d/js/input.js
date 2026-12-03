/* ============================================================
 * input.js — 왼쪽 엄지 이동(조이스틱) · 오른쪽 스와이프 스윙
 *  손가락이 섞이지 않도록 포인터별로 역할을 고정합니다.
 *  스와이프는 '방향·세기'만 넘기고, 구질(헤어핀/언더/푸시…)은
 *  main 의 코트 구역 판정(shotmap.js)이 정합니다.
 * ============================================================ */
import { swipePower } from './shotmap.js?v=1.3b10';

export class Input {
  constructor(canvas, el) {
    this.canvas = canvas;
    this.el = el; // { stick, knob, zoneRight }
    this.move = { x: 0, y: 0 };
    this.active = false;
    this.stick = { id: null, sx: 0, sy: 0, cx: 0, cy: 0 };
    this.swipe = { id: null, sx: 0, sy: 0, st: 0, moved: 0, fired: false, lastX: 0, lastY: 0, vmax: 0 };
    this.onSwing = null;
    this.onServe = null;
    this.onFirstTouch = null;
    this.keys = {};
    this.pointerCount = 0;
    this.enabled = true;
    this.swipeTrail = [];   // 화면 스와이프 표시용
    this.onSwipeViz = null;

    this._bind();
  }

  setEnabled(v) { this.enabled = v; if (!v) { this.move.x = this.move.y = 0; } }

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
        if (this.onServe) this.onServe('short');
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
    window.addEventListener('blur', () => { this.keys = {}; this.move.x = this.move.y = 0; });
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
    const w = window.innerWidth;
    const x = e.clientX, y = e.clientY;
    if (x < w * 0.46) {
      if (this.stick.id !== null) return;
      this.stick.id = e.pointerId;
      this.stick.sx = x; this.stick.sy = y;
      this.stick.cx = x; this.stick.cy = y;
      this.active = true;
      this.move.x = 0; this.move.y = 0;
      this._showStick(x, y, true);
    } else {
      if (this.swipe.id !== null) return;
      this.swipe.id = e.pointerId;
      this.swipe.sx = x; this.swipe.sy = y;
      this.swipe.st = performance.now();
      this.swipe.moved = 0;
      this.swipe.fired = false;
      this.swipe.vmax = 0;
      this.swipe.lastX = x; this.swipe.lastY = y;
    }
  }

  _move(e) {
    if (!this.enabled) return;
    if (e.pointerId === this.stick.id) {
      e.preventDefault();
      const max = 46;
      let dx = e.clientX - this.stick.sx;
      let dy = e.clientY - this.stick.sy;
      const d = Math.hypot(dx, dy);
      if (d > max) { dx = (dx / d) * max; dy = (dy / d) * max; }
      this.stick.cx = this.stick.sx + dx;
      this.stick.cy = this.stick.sy + dy;
      const nx = dx / max, ny = dy / max;
      const dz = 0.14;
      const mag = Math.hypot(nx, ny);
      if (mag < dz) { this.move.x = 0; this.move.y = 0; }
      else {
        const k = Math.min(1, (mag - dz) / (1 - dz));
        this.move.x = (nx / mag) * k;
        this.move.y = (ny / mag) * k;
      }
      this._showStick(this.stick.sx, this.stick.sy, true, dx, dy);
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
      if (this.onSwipeViz) this.onSwipeViz(this.swipe.sx, this.swipe.sy, x, y);
      if (this.swipe.fired) return;
      // 위로 향하는 짧은 터치는 '드롭' — 살짝만 움직여도 드롭이 나가지 않게 최소 이동을 요구
      if (dist > 26 && speed > 0.28) {
        this.swipe.fired = true;
        const cls = this._classify(dx, dy, Math.max(speed, this.swipe.vmax), dist);
        this._fire(cls.type, cls.aim, cls.power, cls);
      }
    }
  }

  _up(e, cancelled) {
    if (e.pointerId === this.stick.id) {
      this.stick.id = null;
      this.active = false;
      this.move.x = 0; this.move.y = 0;
      this._showStick(0, 0, false);
    } else if (e.pointerId === this.swipe.id) {
      const dur = performance.now() - this.swipe.st;
      const dx = (e.clientX || this.swipe.lastX) - this.swipe.sx;
      const dy = (e.clientY || this.swipe.lastY) - this.swipe.sy;
      if (cancelled) {
        // 터치 취소(전화 수신·제스처 등)는 스윙으로 처리하지 않습니다
        this.swipe.fired = true;
      } else if (!this.swipe.fired && this.swipe.moved < 14 && dur < 240) {
        // 짧은 톡 — 헤어핀/드롭 계열 (구역에 따라 갈립니다)
        this.swipe.fired = true;
        this._fire('drop', 0, 0.32, { dir: 'up', power: 0.32, aim: 0, tap: true });
      } else if (!this.swipe.fired && this.swipe.moved >= 14) {
        this.swipe.fired = true;
        const cls = this._classify(dx, dy, Math.max(this.swipe.vmax, this.swipe.moved / Math.max(1, dur)), this.swipe.moved);
        this._fire(cls.type, cls.aim, cls.power, cls);
      }
      this.swipe.id = null;
      if (this.onSwipeViz) this.onSwipeViz(0, 0, 0, 0, true);
    }
  }

  _classify(dx, dy, speed, dist) {
    const ady = Math.abs(dy), adx = Math.abs(dx);
    const up = dy < 0;
    const power = swipePower(speed, dist);
    const aim = Math.max(-1, Math.min(1, dx / Math.max(64, ady)));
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

  _showStick(x, y, on, dx, dy) {
    const s = this.el.stick;
    const k = this.el.knob;
    if (!s) return;
    if (!on) { s.classList.remove('on'); return; }
    s.classList.add('on');
    // 화면 밖으로 삐져나가지 않게 고정
    const w = s.offsetWidth || 92, h = s.offsetHeight || 92;
    const lx = Math.max(4, Math.min(window.innerWidth - w - 4, x - w / 2));
    const ly = Math.max(4, Math.min(window.innerHeight - h - 4, y - h / 2));
    s.style.left = lx + 'px';
    s.style.top = ly + 'px';
    s.style.bottom = 'auto';
    if (k) k.style.transform = 'translate(' + (dx || 0) + 'px,' + (dy || 0) + 'px)';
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
