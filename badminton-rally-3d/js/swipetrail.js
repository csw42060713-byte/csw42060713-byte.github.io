/* ============================================================
 * swipetrail.js — 손가락 스와이프 잔상 선 + 방향 화살표 + 구질 배지 (v1.14.0)
 *
 *  왜 공이 저기로 갔는지 손으로 알 수 있게, 스와이프가 지나간 실제 점들을
 *  화면 위 2D 캔버스(#swipe-trail-canvas)에 빛 잔상으로 남깁니다.
 *   · 꼬리(처음) 쪽으로 갈수록 가늘고 흐려지는 테이퍼 글로우 라인
 *   · 구질 계열에 맞는 색 — 스매시 계열 라임-골드, 클리어/언더 시안-민트,
 *     드롭 계열 화이트-민트, 드라이브 아이스블루
 *   · 타구가 판정되는 순간 끝점에 진행 각도 화살표 + 구질 배지(0.55초 페이드)
 *
 *  input.js 가 넘기는 점(x, y, t)만 그립니다 — 조이스틱 터치는 점이 오지 않아
 *  선이 그려지지 않습니다. 캔버스는 pointer-events:none 이라 터치를 가로채지 않습니다.
 * ============================================================ */

/* 구질 계열별 색 — [본선, 글로우]
 *  v1.28.66 — 시작화면 톤 통일: 딥 에메랄드 코트 위에서 읽히는 라임·골드·민트 포인트로 정리
 *  (스매시 = 골드, 클리어 = 라임, 드라이브 = 딥 민트, 드롭 = 크림-골드, 푸시 = 소프트 라임) */
const FAMILY_RGB = {
  /* v1.28.91 — 구질별 포인트 컬러(한눈에 구분): 스매시=레드/골드 · 드롭/헤어핀=민트/시안 · 클리어/언더=스카이 블루 · 드라이브=퍼플 */
  smash: { core: [255, 222, 120], glow: [255, 86, 68] },
  clear: { core: [150, 220, 255], glow: [64, 150, 255] },
  drive: { core: [216, 190, 255], glow: [158, 104, 255] },
  drop: { core: [170, 255, 238], glow: [40, 216, 200] },
  push: { core: [190, 255, 220], glow: [72, 214, 150] },
};
const DEFAULT_FAMILY = 'clear';

const TRAIL_FADE = 430;      // 손을 뗀 뒤 잔상이 사라지는 시간(ms)
const BADGE_HOLD = 340;      // 배지가 그대로 머무는 시간(ms)
const BADGE_OUT = 230;       // 그 뒤 페이드아웃(ms)
const MAX_POINTS = 160;

const rgba = (c, a) => 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + Math.max(0, Math.min(1, a)).toFixed(3) + ')';

export class SwipeTrail {
  constructor(canvasEl, badgeEl) {
    this.cv = canvasEl;
    this.ctx = canvasEl ? canvasEl.getContext('2d') : null;
    this.badgeEl = badgeEl;
    this.textEl = badgeEl ? badgeEl.querySelector('.swb-text') : null;
    this.pts = [];              // { x, y, t } 화면 CSS px
    this.releaseAt = 0;         // 0 = 아직 손가락이 붙어 있음
    this.family = DEFAULT_FAMILY;
    this.hitState = null;       // { label, x, y, angle, at, family }
    this.raf = 0;
    this._timers = [];
    this.w = 0;
    this.h = 0;
    this.dpr = 1;
    this._loop = this._loop.bind(this);
    this._resize();
    window.addEventListener('resize', () => this._resize());
    window.addEventListener('orientationchange', () => setTimeout(() => this._resize(), 160));
  }

  /* ---------------- 공개 API ---------------- */

  /** 스와이프 시작 — 지나간 점 기록을 새로 엽니다 */
  begin(x, y, t) {
    this.pts = [{ x, y, t: t || performance.now() }];
    this.releaseAt = 0;
    if (this.hitState) {
      this.hitState = null;
      if (this.badgeEl) this.badgeEl.classList.remove('on', 'out');
    }
    this._kick();
  }

  /** 스와이프 중 — 실제 손가락 좌표를 기록합니다(1px 미만 움직임은 버릴) */
  add(x, y, t) {
    const last = this.pts[this.pts.length - 1];
    if (last && Math.hypot(x - last.x, y - last.y) < 1.2) return;
    this.pts.push({ x, y, t: t || performance.now() });
    if (this.pts.length > MAX_POINTS) this.pts.shift();
    // 배지는 손가락이 계속 움직이는 동안 끝점을 따라갑니다
    if (this.hitState && !this.releaseAt) this._follow();
    this._kick();
  }

  /** 스와이프 끝 — 잔상이 서서히 사라지기 시작합니다 */
  end(x, y, t) {
    if (x != null && y != null) this.add(x, y, t);
    if (this.hitState) this._follow();
    this.releaseAt = performance.now();
    this._kick();
  }

  /** 타구 판정 순간 — 끝점에 진행 방향 화살표와 구질 배지를 띄웁니다 */
  hit(label, family) {
    const last = this.pts[this.pts.length - 1];
    const x = last ? last.x : window.innerWidth / 2;
    const y = last ? last.y : window.innerHeight / 2;
    this.family = FAMILY_RGB[family] ? family : DEFAULT_FAMILY;
    this.hitState = {
      label: label || '',
      x, y,
      angle: this._angle(),
      at: performance.now(),
      family: this.family,
    };
    this.lastBadge = { label: this.hitState.label, at: this.hitState.at };
    this._paintBadge();
    this._kick();
  }

  /** 타점 높이 보정 등으로 실제 구질이 바뀌었을 때 배지 글자만 갱신 */
  relabel(label, family) {
    if (!this.hitState || !label || this.hitState.label === label) return;
    this.hitState.label = label;
    this.hitState.at = performance.now();
    if (family && FAMILY_RGB[family]) this.hitState.family = this.family = family;
    if (this.textEl) this.textEl.textContent = label;
    this._bwKey = null;
    this._paintBadge();
    this._kick();
  }

  clear() {
    this.pts = [];
    this.releaseAt = 0;
    this.hitState = null;
    this._timers.forEach((id) => clearTimeout(id));
    this._timers = [];
    if (this.badgeEl) this.badgeEl.classList.remove('on', 'out');
    if (this.ctx) this.ctx.clearRect(0, 0, this.w, this.h);
  }

  /** 검증용 상태 */
  debug() {
    const now = performance.now();
    const hs = this.hitState;
    return {
      points: this.pts.length,
      dragging: !!this.pts.length && !this.releaseAt,
      trailAlpha: this.pts.length && this.releaseAt ? Math.max(0, 1 - (now - this.releaseAt) / TRAIL_FADE) : (this.pts.length ? 1 : 0),
      family: this.family,
      badge: hs ? { label: hs.label, x: +hs.x.toFixed(1), y: +hs.y.toFixed(1), angle: +(hs.angle * 180 / Math.PI).toFixed(1), age: Math.round(now - hs.at) } : null,
      lastBadge: this.lastBadge ? { label: this.lastBadge.label, ago: Math.round(now - this.lastBadge.at) } : null,
      badgeDom: this.badgeEl ? { on: this.badgeEl.classList.contains('on'), out: this.badgeEl.classList.contains('out'), text: this.textEl ? this.textEl.textContent : '', opacity: getComputedStyle(this.badgeEl).opacity } : null,
      canvas: { w: this.w, h: this.h, px: this.cv ? this.cv.width : 0 },
    };
  }

  /* ---------------- 내부 ---------------- */

  _resize() {
    if (!this.cv || !this.ctx) return;
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    this.dpr = dpr;
    this.w = window.innerWidth;
    this.h = window.innerHeight;
    this.cv.width = Math.round(this.w * dpr);
    this.cv.height = Math.round(this.h * dpr);
    this.cv.style.width = this.w + 'px';
    this.cv.style.height = this.h + 'px';
    this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  _kick() {
    if (!this.raf && this.ctx) this.raf = requestAnimationFrame(this._loop);
  }

  /** 스와이프 진행 방향(라디안, 화면 좌표) — 마지막 12px 이상 구간에서 계산 */
  _angle() {
    const p = this.pts;
    if (p.length < 2) return -Math.PI / 2;         // 톡 치기는 위로 올린 것으로 봅니다
    const head = p[p.length - 1];
    let dx = 0, dy = 0;
    for (let i = p.length - 2; i >= 0; i--) {
      dx = head.x - p[i].x;
      dy = head.y - p[i].y;
      if (Math.hypot(dx, dy) >= 12) break;
    }
    if (Math.hypot(dx, dy) < 4) return -Math.PI / 2;
    return Math.atan2(dy, dx);
  }

  _speed() {
    const p = this.pts;
    if (p.length < 2) return 0;
    const a = p[Math.max(0, p.length - 6)];
    const b = p[p.length - 1];
    const dt = Math.max(1, b.t - a.t);
    return Math.hypot(b.x - a.x, b.y - a.y) / dt;   // px/ms
  }

  /** Catmull-Rom 으로 점 사이를 부드럽게 이어 촘촘한 점으로 만듭니다 */
  _smooth(p, per) {
    if (p.length < 3) return p.slice();
    const out = [p[0]];
    const get = (i) => p[Math.max(0, Math.min(p.length - 1, i))];
    for (let i = 0; i < p.length - 1; i++) {
      const p0 = get(i - 1), p1 = get(i), p2 = get(i + 1), p3 = get(i + 2);
      for (let s = 1; s <= per; s++) {
        const t = s / per, t2 = t * t, t3 = t2 * t;
        out.push({
          x: 0.5 * ((2 * p1.x) + (-p0.x + p2.x) * t + (2 * p0.x - 5 * p1.x + 4 * p2.x - p3.x) * t2 + (-p0.x + 3 * p1.x - 3 * p2.x + p3.x) * t3),
          y: 0.5 * ((2 * p1.y) + (-p0.y + p2.y) * t + (2 * p0.y - 5 * p1.y + 4 * p2.y - p3.y) * t2 + (-p0.y + 3 * p1.y - 3 * p2.y + p3.y) * t3),
        });
      }
    }
    return out;
  }

  _loop() {
    const now = performance.now();
    const alive = this._draw(now);
    this.raf = alive ? requestAnimationFrame(this._loop) : 0;
    if (!alive && this.ctx) this.ctx.clearRect(0, 0, this.w, this.h);
  }

  _draw(now) {
    const ctx = this.ctx;
    if (!ctx) return false;
    ctx.clearRect(0, 0, this.w, this.h);

    let alive = false;
    const hs = this.hitState;
    let badgeA = 0;
    if (hs) {
      const age = now - hs.at;
      badgeA = age <= BADGE_HOLD ? 1 : 1 - (age - BADGE_HOLD) / BADGE_OUT;
      if (badgeA > 0) alive = true;
      else { this.hitState = null; }
    }

    /* ---- 잔상 선 ---- */
    let fade = 1;
    if (this.releaseAt) fade = 1 - (now - this.releaseAt) / TRAIL_FADE;
    if (fade <= 0) { this.pts = []; this.releaseAt = 0; fade = 0; }
    const p = this.pts;
    if (fade > 0 && p.length >= 2) {
      alive = true;
      const fam = FAMILY_RGB[this.family] || FAMILY_RGB[DEFAULT_FAMILY];
      const dense = this._smooth(p, 5);
      const n = dense.length;
      const speed = this._speed();
      const baseW = 4.2 + Math.min(1, speed / 1.5) * 4.6;   // 빠를수록 굵게
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';
      ctx.globalCompositeOperation = 'lighter';

      /* 글로우 패스 */
      for (let i = 1; i < n; i++) {
        const u = i / (n - 1);
        ctx.strokeStyle = rgba(fam.glow, (0.03 + 0.07 * u) * fade);
        ctx.lineWidth = baseW * (0.25 + 0.75 * u) * 4.2;
        ctx.beginPath();
        ctx.moveTo(dense[i - 1].x, dense[i - 1].y);
        ctx.lineTo(dense[i].x, dense[i].y);
        ctx.stroke();
      }
      /* 중간 광 — 부드러운 번짐 */
      for (let i = 1; i < n; i++) {
        const u = i / (n - 1);
        ctx.strokeStyle = rgba(fam.glow, (0.07 + 0.12 * u) * fade);
        ctx.lineWidth = baseW * (0.25 + 0.75 * u) * 1.9;
        ctx.beginPath();
        ctx.moveTo(dense[i - 1].x, dense[i - 1].y);
        ctx.lineTo(dense[i].x, dense[i].y);
        ctx.stroke();
      }
      /* 본선 패스 — 꼬리로 갈수록 가늘고 투명하게 */
      for (let i = 1; i < n; i++) {
        const u = i / (n - 1);
        ctx.strokeStyle = rgba(fam.core, (0.08 + 0.62 * u * u) * fade);
        ctx.lineWidth = baseW * (0.18 + 0.82 * u);
        ctx.beginPath();
        ctx.moveTo(dense[i - 1].x, dense[i - 1].y);
        ctx.lineTo(dense[i].x, dense[i].y);
        ctx.stroke();
      }
      /* 손끝 빛 */
      const head = dense[n - 1];
      const hg = ctx.createRadialGradient(head.x, head.y, 0, head.x, head.y, 16);
      hg.addColorStop(0, rgba(fam.core, 0.38 * fade));
      hg.addColorStop(1, rgba(fam.core, 0));
      ctx.fillStyle = hg;
      ctx.beginPath();
      ctx.arc(head.x, head.y, 16, 0, Math.PI * 2);
      ctx.fill();
      ctx.globalCompositeOperation = 'source-over';
    }

    /* ---- 방향 화살표 (끝점) ---- */
    if (this.hitState && badgeA > 0) {
      const st = this.hitState;
      const fam = FAMILY_RGB[st.family] || FAMILY_RGB[DEFAULT_FAMILY];
      const c = Math.cos(st.angle), s = Math.sin(st.angle);
      const x1 = st.x + c * 6, y1 = st.y + s * 6;
      const x2 = st.x + c * 26, y2 = st.y + s * 26;
      ctx.globalCompositeOperation = 'lighter';
      ctx.lineCap = 'round';
      ctx.strokeStyle = rgba(fam.core, 0.85 * badgeA);
      ctx.lineWidth = 2.6;
      ctx.beginPath();
      ctx.moveTo(x1, y1);
      ctx.lineTo(x2, y2);
      ctx.stroke();
      const hd = 8.5;
      const a1 = st.angle + Math.PI * 0.76;
      const a2 = st.angle - Math.PI * 0.76;
      ctx.beginPath();
      ctx.moveTo(x2 + Math.cos(a1) * hd, y2 + Math.sin(a1) * hd);
      ctx.lineTo(x2, y2);
      ctx.lineTo(x2 + Math.cos(a2) * hd, y2 + Math.sin(a2) * hd);
      ctx.stroke();
      ctx.globalCompositeOperation = 'source-over';
    }
    return alive;
  }

  /** 배지·화살표 위치를 현재 손끝으로 이동(타이머는 그대로) */
  _follow() {
    const st = this.hitState;
    const p = this.pts;
    if (!st || !p.length) return;
    const head = p[p.length - 1];
    st.x = head.x;
    st.y = head.y;
    st.angle = this._angle();
    if (this.badgeEl && this.badgeEl.classList.contains('on')) this._place();
  }

  /** 배지 DOM — 끝점 반대(지나온) 쪽에 붙여 화면을 가리지 않습니다.
   *  v1.28.91 — 배지 크기는 글자가 바뀔 때만 한 번 측정(매 이동마다 offsetWidth 강제 레이아웃 제거 · 변경 없으면 쓰지 않음) */
  _place() {
    const el = this.badgeEl;
    const st = this.hitState;
    if (!el || !st) return;
    const bx = st.x - Math.cos(st.angle) * 46;
    const by = st.y - Math.sin(st.angle) * 46;
    /* 선 위에 겹치지 않게 진행 방향의 수직으로 살짝 비켜 배치 */
    const pa = st.angle + Math.PI / 2;
    const side = bx > this.w / 2 ? -1 : 1;
    const ox = bx + Math.cos(pa) * 26 * side;
    const oy = by + Math.sin(pa) * 26 * side;
    if (this._bwKey !== st.label || !this._bw) {
      el.style.visibility = 'hidden';
      this._bw = el.offsetWidth || 90;
      this._bh = el.offsetHeight || 30;
      this._bwKey = st.label;
      el.style.visibility = '';
    }
    const w = this._bw, h = this._bh;
    const cx = Math.max(10 + w / 2, Math.min(this.w - 10 - w / 2, ox));
    /* 상단 여백(네트 위쪽)을 넘지 않게 — 상단 HUD(점수판) 아래에서 시야를 가리지 않습니다 */
    const topBand = Math.max(10 + h / 2, Math.round(this.h * 0.20));
    const cy = Math.max(topBand, Math.min(this.h - 10 - h / 2, oy));
    const lx = cx.toFixed(1) + 'px', ly = cy.toFixed(1) + 'px';
    if (this._bx !== lx) { this._bx = lx; el.style.left = lx; }
    if (this._by !== ly) { this._by = ly; el.style.top = ly; }
  }

  _paintBadge() {
    const el = this.badgeEl;
    const st = this.hitState;
    if (!el || !st) return;
    const fam = FAMILY_RGB[st.family] || FAMILY_RGB[DEFAULT_FAMILY];
    el.style.setProperty('--swb', rgba(fam.core, 0.85));
    el.style.setProperty('--swb-soft', rgba(fam.glow, 0.35));
    if (this.textEl && this.textEl.textContent !== st.label) { this.textEl.textContent = st.label; this._bwKey = null; }
    el.classList.remove('out', 'on');
    void el.offsetWidth;   /* 팝 인 애니메이션 재시작(타격 순간 1회) */
    el.classList.add('on');
    this._place();

    this._timers.forEach((id) => clearTimeout(id));
    this._timers = [
      setTimeout(() => { if (this.hitState) el.classList.add('out'); }, BADGE_HOLD),
      setTimeout(() => { el.classList.remove('on', 'out'); }, BADGE_HOLD + BADGE_OUT),
    ];
  }
}
