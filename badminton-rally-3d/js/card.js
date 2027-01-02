/* ============================================================
 * card.js — 라켓 아이콘 · 경기 결과 하이라이트 카드(Canvas)
 * ============================================================ */
import { BODIES, partColor, partColor2, partName, SLOT_LABEL } from './config.js?v=1.29.24';

/* v1.27 — 캔버스도 같은 고딕 한 벌(세리프 폴백 방지) */
const FONT = '"Pretendard", -apple-system, "Apple SD Gothic Neo", "Noto Sans KR", "Noto Sans CJK KR", "Malgun Gothic", Arial, "Liberation Sans", sans-serif';

/* v1.29.24 — 🌐 영문 모드에서는 캔버스 카드(결과·공유·DNA 히트맵) 글씨도 영어로 그립니다.
 *   DOM 은 i18n.js 가 번역하지만 캔버스는 직접 그려서, 여기서 window.I18N 을 경유합니다. */
function cardEn() {
  try { return !!(typeof window !== 'undefined' && window.I18N && window.I18N.getLang && window.I18N.getLang() === 'en'); } catch (e) { return false; }
}
function cardT(ko) {
  if (!cardEn() || ko == null) return ko;
  try { var r = window.I18N.translateText(String(ko)); return (r == null) ? ko : r; } catch (e) { return ko; }
}
function cardL(ko, en) { return cardEn() ? en : ko; }

/* 라켓을 2D 로 (상점 카드 · 결과 카드) */
export function drawRacket(canvas, cfg, opt) {
  opt = opt || {};
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  const w = opt.w || canvas.clientWidth || canvas.width || 160;
  const h = opt.h || canvas.clientHeight || canvas.height || 90;
  canvas.width = Math.round(w * dpr);
  canvas.height = Math.round(h * dpr);
  const g = canvas.getContext('2d');
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.clearRect(0, 0, w, h);
  /* v1.28.36 — 스킨창 프리뷰(opt.light): 밝은 스튜디오 배경 — 어두운 프레임·그립(#17684a·#4a3aa8 등)도 결이 보입니다 */
  if (opt.light) {
    const bg = g.createLinearGradient(0, 0, 0, h);
    bg.addColorStop(0, '#ffffff'); bg.addColorStop(0.6, '#f3f8f5'); bg.addColorStop(1, '#e4eee8');
    g.fillStyle = bg;
    if (g.roundRect) { g.beginPath(); g.roundRect(0, 0, w, h, 10); g.fill(); } else g.fillRect(0, 0, w, h);
  } else if (opt.studio) {
    /* v1.28.66 — 다크 스튜디오 배경(가방·라켓 랩 카드): 흰 네모 배경 제거 — 3D 뷰어 무대와 같은 딥 에메랄드 스포트라이트 */
    const bg = g.createRadialGradient(w * 0.5, h * 0.40, 2, w * 0.5, h * 0.52, Math.max(w, h) * 0.78);
    bg.addColorStop(0, '#1d5541'); bg.addColorStop(0.52, '#0c2b22'); bg.addColorStop(1, '#04130f');
    g.fillStyle = bg;
    if (g.roundRect) { g.beginPath(); g.roundRect(0, 0, w, h, 10); g.fill(); } else g.fillRect(0, 0, w, h);
  }

  const body = BODIES[cfg.body] || BODIES.power77;
  const icon = !!opt.icon;
  // icon = 라켓 헤드 클로즈업(프레임·거트·스텐실 미리보기), 그 외 = 라켓 전체
  const scale = icon ? (h * 0.86) / (2 * body.ry) : (h * 0.9) / 0.676;
  const cx = w / 2;
  const bottom = h * 0.95;
  const rx = body.rx * scale, ry = body.ry * scale;
  const headCy = icon ? h * 0.5 : bottom - 0.676 * scale + ry;
  const frameCol = partColor('frame', cfg.frame) || '#23272b';
  const stringCol = partColor('string', cfg.string) || '#c6f24e';
  const gripCol = partColor('grip', cfg.grip) || '#1d2124';
  const gripCol2 = partColor2('grip', cfg.grip);
  /* v1.28.66 — 6등급 비주얼 계단: 일반=매트 단색(장식 0) → 고급=투톤 라인 → 레어=메탈릭·포인트 →
   *  에픽=부분 발광·무늬 → 레전드=풀 이펙트 전용 오라 → 히든=프리즘/홀로그램. */
  if (opt.tier) drawTierAura(g, opt.tier, cx, headCy, rx, ry, opt.tierColor || stringCol, opt.tierColor2 || '#ffffff');

  g.save();
  g.translate(cx, 0);
  g.rotate(opt.tilt == null ? -0.10 : opt.tilt);

  // 그림자
  g.shadowColor = 'rgba(0,0,0,0.45)';
  g.shadowBlur = 8;
  g.shadowOffsetY = 3;

  // 거트
  g.beginPath();
  g.ellipse(0, headCy, rx * 0.96, ry * 0.96, 0, 0, Math.PI * 2);
  g.fillStyle = 'rgba(255,255,255,0.55)';
  g.fill();
  g.shadowColor = 'transparent';
  g.strokeStyle = stringCol;
  g.lineWidth = Math.max(0.5, scale * 0.0016);
  g.globalAlpha = 0.9;
  for (let i = -6; i <= 6; i++) {
    const x = (i / 6) * rx * 0.9;
    const yy = ry * 0.96 * Math.sqrt(Math.max(0, 1 - (x / (rx * 0.96)) ** 2));
    g.beginPath(); g.moveTo(x, headCy - yy); g.lineTo(x, headCy + yy); g.stroke();
  }
  for (let i = -7; i <= 7; i++) {
    const y = (i / 7) * ry * 0.9;
    const xx = rx * 0.96 * Math.sqrt(Math.max(0, 1 - (y / (ry * 0.96)) ** 2));
    g.beginPath(); g.moveTo(-xx, headCy + y); g.lineTo(xx, headCy + y); g.stroke();
  }
  g.globalAlpha = 1;

  // 스텐실
  if (cfg.stencil && cfg.stencil !== 'none') {
    const sc = partColor('stencil', cfg.stencil);
    g.strokeStyle = sc || '#f2c14e';
    g.fillStyle = sc || '#f2c14e';
    g.lineWidth = Math.max(1.2, scale * 0.006);
    g.lineCap = 'round';
    g.lineJoin = 'round';
    const P = (pts) => {
      g.beginPath();
      pts.forEach((p, i) => {
        const x = p[0] * rx * 0.8, y = headCy + p[1] * ry * 0.8;
        if (i) g.lineTo(x, y); else g.moveTo(x, y);
      });
      g.stroke();
    };
    if (cfg.stencil === 'x') { P([[-0.5, -0.5], [0.5, 0.5]]); P([[0.5, -0.5], [-0.5, 0.5]]); }
    else if (cfg.stencil === 'bolt') P([[0.12, -0.7], [-0.32, 0.02], [0.02, 0.02], [-0.14, 0.7], [0.4, -0.06], [0.05, -0.06], [0.12, -0.7]]);
    else if (cfg.stencil === 'crown') P([[-0.55, 0.3], [-0.55, -0.28], [-0.22, 0.05], [0, -0.45], [0.22, 0.05], [0.55, -0.28], [0.55, 0.3], [-0.55, 0.3]]);
    else if (cfg.stencil === 'shuttle') { P([[-0.4, -0.45], [0.4, -0.45], [0.18, 0.16], [-0.18, 0.16], [-0.4, -0.45]]); P([[0, 0.6], [0, 0.22]]); }
    else if (cfg.stencil === 'wing') {
      /* 스피드 윙 — 헤드 양옆 두 깃 날개 */
      [1, -1].forEach((s) => {
        P([[s * 0.08, -0.07], [s * 0.60, -0.72], [s * 1.02, -0.90], [s * 0.54, -0.12], [s * 0.08, -0.07]]);
        P([[s * 0.08, 0.15], [s * 0.54, -0.07], [s * 0.94, 0.22], [s * 0.46, 0.42], [s * 0.08, 0.15]]);
      });
    }
    else if (cfg.stencil === 'feather') {
      /* v1.28.52 — 깃털 아크: 화이트 아크 세 겹 + 끝마다 라임 깃꼬리 */
      const lime = partColor2('stencil', 'feather') || '#c6f24e';
      const F = (p) => [p[0] * rx * 0.86, headCy + p[1] * ry * 0.86];
      const arcs = [{ a: [-0.78, 0.16], c: [0.00, -1.02], b: [0.78, 0.16], w: 3.2 }, { a: [-0.62, 0.50], c: [0.00, -0.48], b: [0.62, 0.50], w: 2.4 }, { a: [-0.44, 0.76], c: [0.00, 0.00], b: [0.44, 0.76], w: 2.0 }];
      arcs.forEach((f) => {
        const A = F(f.a), Cc = F(f.c), B = F(f.b);
        g.strokeStyle = partColor('stencil', 'feather'); g.lineWidth = f.w;
        g.beginPath(); g.moveTo(A[0], A[1]); g.quadraticCurveTo(Cc[0], Cc[1], B[0], B[1]); g.stroke();
        [f.a, f.b].forEach((p) => {
          const dx = p[0] - f.c[0], dy = p[1] - f.c[1], d = Math.hypot(dx, dy) || 1;
          const P0 = F(p), P1 = F([p[0] + (dx / d) * 0.16, p[1] + (dy / d) * 0.16]);
          g.strokeStyle = lime; g.lineWidth = f.w * 0.8;
          g.beginPath(); g.moveTo(P0[0], P0[1]); g.lineTo(P1[0], P1[1]); g.stroke();
        });
      });
      g.strokeStyle = sc;
    }
    else if (cfg.stencil === 'emerald_crest' || cfg.stencil === 'cobalt_crest' || cfg.stencil === 'crimson_crest' || cfg.stencil === 'violet_crest') {
      /* 에메랄드·코발트·크림슨·바이올렛 크레스트 — 방패 판 + 밝은 테두리·V자 날개 아크 두 겹(색은 각 파츠) */
      const white = partColor2('stencil', cfg.stencil) || '#e9fff6';
      const C = (p) => [p[0] * rx * 0.8, headCy + p[1] * ry * 0.8];
      const plate = [[-0.44, -0.50], [0.44, -0.50], [0.44, -0.06], [0.30, 0.20], [0, 0.52], [-0.30, 0.20], [-0.44, -0.06]];
      g.beginPath();
      plate.forEach((p, i) => { const q = C(p); if (i) g.lineTo(q[0], q[1]); else g.moveTo(q[0], q[1]); });
      g.closePath();
      g.globalAlpha = 0.86;
      g.fill();
      g.globalAlpha = 1;
      g.strokeStyle = white;
      g.stroke();
      g.strokeStyle = white;
      P([[-0.36, -0.24], [0, 0.02], [0.36, -0.24]]);
      P([[-0.26, 0.12], [0, 0.32], [0.26, 0.12]]);
    }
    else if (cfg.stencil === 'star' || cfg.stencil === 'starcrown') {
      const pts = [];
      for (let i = 0; i < 10; i++) {
        const r = i % 2 === 0 ? 0.62 : 0.27;
        const a = -Math.PI / 2 + (i * Math.PI) / 5;
        pts.push([Math.cos(a) * r, Math.sin(a) * r + 0.03]);
      }
      pts.push(pts[0]);
      P(pts);
    }
  }

  // 프레임
  g.shadowColor = 'rgba(0,0,0,0.5)';
  g.shadowBlur = 6;
  g.beginPath();
  g.ellipse(0, headCy, rx, ry, 0, 0, Math.PI * 2);
  g.strokeStyle = frameCol;
  g.lineWidth = Math.max(1.6, body.hoop * scale * 2);
  g.stroke();
  g.shadowColor = 'transparent';
  /* v1.28.36 — 림라이트/음영 한 겹: 어두운 프레임도 입체·색 구분이 보이게 */
  if (opt.light || opt.studio) {
    g.beginPath();
    g.ellipse(0, headCy, rx, ry, 0, Math.PI * 1.02, Math.PI * 1.70);
    g.strokeStyle = 'rgba(255,255,255,0.62)';
    g.lineWidth = Math.max(1.1, body.hoop * scale * 0.62);
    g.stroke();
    g.beginPath();
    g.ellipse(0, headCy, rx, ry, 0, Math.PI * 0.06, Math.PI * 0.56);
    g.strokeStyle = 'rgba(0,0,0,0.32)';
    g.lineWidth = Math.max(1.0, body.hoop * scale * 0.5);
    g.stroke();
  }

  // 샤프트 · 그립 · 참 (헤드 클로즈업에서는 생략)
  if (!icon) {
    const headBottom = headCy + ry;
    const gripTop = bottom - body.gripLen * scale - 0.028 * scale;
    g.beginPath();
    g.moveTo(0, headBottom - scale * 0.01);
    g.lineTo(0, gripTop + 0.028 * scale);
    g.strokeStyle = frameCol;
    g.lineWidth = Math.max(1.4, body.shaftR * 2 * scale);
    g.stroke();

    // 그립
    const gh = body.gripLen * scale;
    const grd = g.createLinearGradient(-body.gripR * scale, 0, body.gripR * scale, 0);
    grd.addColorStop(0, gripCol);
    grd.addColorStop(1, gripCol2 || gripCol);
    g.fillStyle = grd;
    const gw = body.gripR * 2 * scale;
    g.beginPath();
    g.roundRect ? g.roundRect(-gw / 2, gripTop, gw, gh, gw * 0.3) : g.rect(-gw / 2, gripTop, gw, gh);
    g.fill();
    g.strokeStyle = 'rgba(255,255,255,0.12)';
    g.lineWidth = 0.7;
    for (let i = 1; i < 8; i++) {
      const y = gripTop + (gh / 8) * i;
      g.beginPath(); g.moveTo(-gw / 2, y); g.lineTo(gw / 2, y); g.stroke();
    }
    if (cfg.initial) {
      g.save();
      g.translate(0, gripTop + gh * 0.28);
      g.fillStyle = 'rgba(255,255,255,0.9)';
      g.font = '700 ' + Math.max(5, gw * 0.72) + 'px ' + FONT;
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      g.fillText(String(cfg.initial).slice(0, 4), 0, 0);
      g.restore();
    }

    // 참
    if (cfg.charm && cfg.charm !== 'none') {
      const cc = partColor('charm', cfg.charm) || '#f2c14e';
      g.fillStyle = cc;
      g.beginPath();
      g.arc(0, bottom + 4 * scale * 0.4, Math.max(1.4, 0.016 * scale), 0, Math.PI * 2);
      g.fill();
    }
  }
  g.restore();
}

/* v1.28.66 — 등급별 2D 카드 장식(비주얼 계단) */
function star4(g, x, y, r) {
  g.beginPath();
  for (let i = 0; i < 8; i++) {
    const a = i * Math.PI / 4;
    const rr = i % 2 === 0 ? r : r * 0.32;
    const px = x + Math.cos(a) * rr, py = y + Math.sin(a) * rr;
    if (i) g.lineTo(px, py); else g.moveTo(px, py);
  }
  g.closePath(); g.fill();
}
function hexA(hex, a) {
  const h = String(hex || '#ffffff').replace('#', '');
  const n = h.length === 3 ? h.split('').map((c) => c + c).join('') : h;
  const num = parseInt(n, 16);
  if (!isFinite(num)) return 'rgba(255,255,255,' + a + ')';
  return 'rgba(' + ((num >> 16) & 255) + ',' + ((num >> 8) & 255) + ',' + (num & 255) + ',' + a + ')';
}
function drawTierAura(g, tier, cx, cy, rx, ry, col, col2) {
  const R = Math.max(rx, ry);
  g.save();
  if (tier === 'a') {
    /* 고급: 투톤 라인 2줄 — 은은한 대각 아크 */
    g.lineWidth = Math.max(1.1, R * 0.05); g.lineCap = 'round';
    g.strokeStyle = hexA(col2, 0.55);
    g.beginPath(); g.ellipse(cx, cy, rx * 1.18, ry * 1.06, -0.5, Math.PI * 0.12, Math.PI * 0.58); g.stroke();
    g.strokeStyle = hexA(col, 0.60);
    g.beginPath(); g.ellipse(cx, cy, rx * 1.18, ry * 1.06, -0.5, Math.PI * 0.72, Math.PI * 1.10); g.stroke();
  } else if (tier === 'r') {
    /* 레어: 메탈릭 후광 + 포인트 글린트 */
    g.globalAlpha = 0.16; g.fillStyle = col;
    g.beginPath(); g.arc(cx, cy, R * 1.55, 0, Math.PI * 2); g.fill();
    g.globalAlpha = 1; g.fillStyle = 'rgba(255,255,255,0.92)';
    star4(g, cx + rx * 0.96, cy - ry * 0.84, R * 0.15);
    star4(g, cx - rx * 1.02, cy + ry * 0.5, R * 0.09);
  } else if (tier === 'e') {
    /* 에픽: 부분 발광 + 무늬 점 6개 */
    const rg = g.createRadialGradient(cx, cy, R * 0.2, cx, cy, R * 2.0);
    rg.addColorStop(0, hexA(col, 0.46)); rg.addColorStop(0.6, hexA(col2, 0.16)); rg.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = rg; g.beginPath(); g.arc(cx, cy, R * 2.0, 0, Math.PI * 2); g.fill();
    g.fillStyle = hexA(col2, 0.92);
    for (let i = 0; i < 6; i++) {
      const a = i * Math.PI / 3 + 0.4;
      g.beginPath(); g.arc(cx + Math.cos(a) * rx * 1.52, cy + Math.sin(a) * ry * 1.24, R * 0.045, 0, Math.PI * 2); g.fill();
    }
  } else if (tier === 'l') {
    /* 레전드: 전용 오라 — 이중 광선 링 + 글린트 */
    const rg = g.createRadialGradient(cx, cy, R * 0.3, cx, cy, R * 2.2);
    rg.addColorStop(0, hexA(col2, 0.55)); rg.addColorStop(0.5, hexA(col, 0.32)); rg.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = rg; g.beginPath(); g.arc(cx, cy, R * 2.2, 0, Math.PI * 2); g.fill();
    g.strokeStyle = hexA(col2, 0.88); g.lineWidth = Math.max(1.3, R * 0.05);
    g.beginPath(); g.ellipse(cx, cy, rx * 1.40, ry * 1.28, 0, 0, Math.PI * 2); g.stroke();
    g.strokeStyle = hexA(col, 0.78); g.lineWidth = Math.max(1.0, R * 0.035);
    g.beginPath(); g.ellipse(cx, cy, rx * 1.62, ry * 1.48, 0, 0, Math.PI * 2); g.stroke();
    g.fillStyle = hexA(col2, 0.95);
    star4(g, cx + rx * 1.16, cy - ry * 0.96, R * 0.18); star4(g, cx - rx * 1.16, cy + ry * 0.66, R * 0.11);
  } else if (tier === 'h') {
    /* 히든: 프리즘/홀로그램 — 무지개 원뿔 그라디언트 링 + 반짝임 */
    let st = null;
    try {
      if (g.createConicGradient) {
        st = g.createConicGradient(0.3, cx, cy);
        ['#ff6bd6', '#ffd45e', '#7cffd4', '#5fb8ff', '#b48cff', '#ff6bd6'].forEach((c, i, arr) => st.addColorStop(i / (arr.length - 1), hexA(c, 0.85)));
      }
    } catch (e) { st = null; }
    g.strokeStyle = st || hexA(col, 0.85); g.lineWidth = Math.max(1.8, R * 0.085);
    g.beginPath(); g.ellipse(cx, cy, rx * 1.46, ry * 1.34, 0, 0, Math.PI * 2); g.stroke();
    const rg = g.createRadialGradient(cx, cy, R * 0.2, cx, cy, R * 2.1);
    rg.addColorStop(0, 'rgba(255,255,255,0.40)'); rg.addColorStop(0.5, 'rgba(180,140,255,0.22)'); rg.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = rg; g.beginPath(); g.arc(cx, cy, R * 2.1, 0, Math.PI * 2); g.fill();
    g.fillStyle = 'rgba(255,255,255,0.95)';
    star4(g, cx + rx * 1.20, cy - ry * 0.90, R * 0.17); star4(g, cx - rx * 1.10, cy - ry * 0.20, R * 0.10); star4(g, cx + rx * 0.20, cy + ry * 1.15, R * 0.09);
  }
  g.restore();
}

/* ---------- 결과 카드 ---------- */
export function renderResultCard(data) {
  const W = 1080, H = 1350;
  const c = document.createElement('canvas');
  c.width = W; c.height = H;
  const g = c.getContext('2d');

  // 배경
  const bg = g.createLinearGradient(0, 0, W, H);
  bg.addColorStop(0, '#f7fcff');
  bg.addColorStop(0.55, '#eef7fd');
  bg.addColorStop(1, '#ffffff');
  g.fillStyle = bg;
  g.fillRect(0, 0, W, H);

  // 코트 라인 모티프
  g.save();
  g.translate(W / 2, H * 0.62);
  g.rotate(-0.16);
  g.strokeStyle = 'rgba(214,255,79,0.09)';
  g.lineWidth = 6;
  g.strokeRect(-420, -520, 840, 1040);
  g.beginPath(); g.moveTo(-420, 0); g.lineTo(420, 0); g.stroke();
  g.beginPath(); g.moveTo(0, -520); g.lineTo(0, 0); g.stroke();
  g.restore();

  // 상단 액센트
  g.fillStyle = '#5fa80c';
  g.fillRect(72, 76, 96, 8);
  g.font = '900 34px ' + FONT;
  g.fillStyle = '#7d94a1';
  g.fillText('COURT SMASH', 72, 140);
  g.font = '700 26px ' + FONT;
  g.fillStyle = 'rgba(95,168,12,0.9)';
  g.fillText(cardL('1:1 단식 경기 결과', '1:1 Singles Match Result'), 72, 182);

  // 승/패
  const win = data.win;
  g.font = '900 120px ' + FONT;
  g.fillStyle = win ? '#3f8f10' : '#c93333';
  g.fillText(win ? cardL('승리', 'VICTORY') : cardL('패배', 'DEFEAT'), 66, 320);
  g.font = '800 32px ' + FONT;
  g.fillStyle = '#4e636e';
  g.fillText(cardT(data.diff) + cardL(' 시합 · ', ' match · ') + data.date, 74, 374);

  // 급수 배지
  g.font = '800 30px ' + FONT;
  const badge = cardT(data.gradeName) + '  ' + data.rating;
  const bw = g.measureText(badge).width + 56;
  g.fillStyle = 'rgba(126,203,30,0.16)';
  g.strokeStyle = 'rgba(214,255,79,0.5)';
  g.lineWidth = 2;
  roundRect(g, W - 72 - bw, 250, bw, 64, 32);
  g.fill(); g.stroke();
  g.fillStyle = '#5fa80c';
  g.textAlign = 'center';
  g.fillText(badge, W - 72 - bw / 2, 293);
  g.textAlign = 'left';

  // 스코어
  g.font = '900 92px ' + FONT;
  g.fillStyle = '#14212a';
  const scoreTxt = data.sets.map((s) => s.me + ':' + s.ai).join('   ');
  g.fillText(scoreTxt, 72, 470);
  g.font = '600 28px ' + FONT;
  g.fillStyle = '#5d7482';
  g.fillText('vs ' + cardT(data.opponent) + '  ·  ' + cardT(data.diff), 74, 516);

  // 구분선
  g.strokeStyle = 'rgba(255,255,255,0.12)';
  g.lineWidth = 2;
  g.beginPath(); g.moveTo(72, 560); g.lineTo(W - 72, 560); g.stroke();

  // 스탯 3종
  const cells = [
    [cardL('정타율', 'Clean hit'), data.perfect + '%', cardL('정확도', 'Accuracy')],
    /* v1.29.24 — EN 복수형: 최장 랠리 1타는 '1 shot' */
    [cardL('최장 랠리', 'Best rally'), data.bestRally + cardL('타', data.bestRally === 1 ? ' shot' : ' shots'), cardL('꾸준함', 'Consistency')],
    [cardL('최고 시속', 'Top speed'), (data.dna ? data.dna.smashMax : 0) + 'km', cardL('파워', 'Power')],
  ];
  cells.forEach((cell, i) => {
    const x = 72 + i * 320;
    g.font = '700 22px ' + FONT;
    g.fillStyle = '#6b8290';
    g.fillText(cell[2], x, 618);
    g.font = '900 68px ' + FONT;
    g.fillStyle = i === 0 ? '#3f8f10' : '#14212a';
    g.fillText(cell[1], x, 692);
    g.font = '700 26px ' + FONT;
    g.fillStyle = '#4e636e';
    g.fillText(cell[0], x, 730);
  });

  // ---------- 내 배드민턴 DNA ----------
  const dna = data.dna || {};
  g.strokeStyle = 'rgba(214,255,79,0.22)';
  g.lineWidth = 2;
  roundRect(g, 60, 764, W - 120, 372, 22);
  g.fillStyle = 'rgba(126,203,30,0.07)';
  g.fill(); g.stroke();

  g.font = '800 20px ' + FONT;
  g.fillStyle = '#6b8290';
  g.fillText(cardL('경기 분석', 'Match Analysis'), 84, 806);
  g.font = '900 44px ' + FONT;
  g.fillStyle = dna.titleColor || '#3f8f10';
  g.fillText(cardT(dna.title || '올라운드 지휘관'), 84, 858);

  // 히트맵
  const mapC = document.createElement('canvas');
  drawDnaMap(mapC, dna, { w: 176, h: 176 });
  g.drawImage(mapC, 84, 882, 176, 176);
  g.font = '700 18px ' + FONT;
  g.fillStyle = '#6d827a';
  g.textAlign = 'center';
  g.fillText(cardL('상대 코트 코스', 'Opponent court zones'), 172, 1084);
  g.textAlign = 'left';

  // 비율 바
  const ratio = dna.ratio || {};
  const rows = [
    [cardL('스매시·공죽이기', 'Smash/Net Kill'), ratio.smash || 0, '#ff8a2f'],
    [cardL('드롭·헤어핀', 'Drop/Hairpin'), (ratio.drop || 0) + (ratio.net || 0), '#7fd8ff'],
    [cardL('클리어·언더', 'Clear/Under'), (ratio.clear || 0) + (ratio.lift || 0), '#8fe36a'],
    [cardL('드라이브·푸시', 'Drive/Push'), ratio.drive || 0, '#c6f24e'],
  ];
  rows.forEach((r, i) => {
    const y = 900 + i * 42;
    g.font = '700 20px ' + FONT;
    g.fillStyle = '#4e636e';
    g.fillText(r[0], 292, y + 7);
    g.fillStyle = 'rgba(23,44,56,0.12)';
    roundRect(g, 292, y + 14, 260, 12, 6); g.fill();
    g.fillStyle = r[2];
    roundRect(g, 292, y + 14, Math.max(2, 260 * Math.min(1, r[1])), 12, 6); g.fill();
    g.font = '800 20px ' + FONT;
    g.fillStyle = '#14212a';
    g.textAlign = 'right';
    g.fillText(Math.round(r[1] * 100) + '%', 630, y + 25);
    g.textAlign = 'left';
  });

  // 라켓 (DNA 박스 오른쪽)
  g.save();
  g.translate(W - 200, 950);
  const halo = g.createRadialGradient(0, 0, 8, 0, 0, 145);
  halo.addColorStop(0, 'rgba(126,203,30,0.26)');
  halo.addColorStop(1, 'rgba(126,203,30,0)');
  g.fillStyle = halo;
  g.beginPath(); g.arc(0, 0, 145, 0, Math.PI * 2); g.fill();
  g.rotate(-0.14);
  const rc = document.createElement('canvas');
  rc.width = 320; rc.height = 300;
  drawRacket(rc, data.racket, { tilt: 0, w: 320, h: 300 });
  g.drawImage(rc, -154, -146, 308, 288);
  g.restore();
  g.font = '700 22px ' + FONT;
  g.fillStyle = '#14212a';
  g.textAlign = 'right';
  g.fillText(cardT(data.racketName), W - 72, 1104);
  g.font = '600 18px ' + FONT;
  g.fillStyle = '#6b8290';
  g.fillText(cardL('내 커스텀 라켓', 'My custom racket') + (data.level ? ' · LV ' + data.level : ''), W - 72, 1130);
  g.textAlign = 'left';

  // 진행 정보 (레벨 · EXP · 연승)
  g.strokeStyle = 'rgba(255,255,255,0.1)';
  g.lineWidth = 2;
  g.beginPath(); g.moveTo(72, 1176); g.lineTo(W - 72, 1176); g.stroke();
  g.font = '800 24px ' + FONT;
  g.fillStyle = '#5fa80c';
  g.fillText('LV ' + (data.level || 1), 72, 1216);
  g.font = '700 22px ' + FONT;
  g.fillStyle = '#4e636e';
  g.fillText('EXP +' + (data.expGain || 0), 190, 1216);
  if (data.streak > 1) {
    g.fillStyle = '#b8640f';
    g.fillText('🔥 ' + data.streak + cardL('연승', '-win streak'), 350, 1216);
  }
  g.fillStyle = 'rgba(255,255,255,0.12)';
  roundRect(g, 72, 1234, W - 144, 10, 5); g.fill();
  g.fillStyle = '#5fa80c';
  roundRect(g, 72, 1234, Math.max(6, (W - 144) * Math.min(1, data.levelFrac || 0)), 10, 5); g.fill();

  // 푸터
  g.font = '600 22px ' + FONT;
  g.fillStyle = '#5f736c';
  g.fillText(data.date + '  ·  ' + data.url, 72, H - 56);

  // 비네트
  /* v1.27 — 밝은 카드에 맞춘 옅은 비네트(0.5 → 0.08). 예전 검은 비네트는 카드 전체를 회색으로 죽였습니다 */
  const vg = g.createRadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, H * 0.95);
  vg.addColorStop(0, 'rgba(24,44,36,0)');
  vg.addColorStop(1, 'rgba(24,44,36,0.08)');
  g.fillStyle = vg;
  g.fillRect(0, 0, W, H);

  return c;
}

/* ---------- 코스 히트맵 (상대 코트 3×3) ---------- */
export function drawDnaMap(canvas, dna, opt) {
  opt = opt || {};
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  const w = opt.w || canvas.clientWidth || 132;
  const h = opt.h || canvas.clientHeight || 132;
  canvas.width = Math.round(w * dpr);
  canvas.height = Math.round(h * dpr);
  const g = canvas.getContext('2d');
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.clearRect(0, 0, w, h);

  const pad = 6;
  const labelH = 11;
  const cw = (w - pad * 2) / 3, ch = (h - pad * 2 - labelH) / 3;
  const zone = (dna && dna.zone) || [0, 0, 0, 0, 0, 0, 0, 0, 0];
  const max = Math.max(1, ...zone);

  // 상대 코트 베이스 (v1.26 — 밝은 민트 코트)
  g.fillStyle = 'rgba(226,242,233,0.95)';
  g.fillRect(pad, pad, cw * 3, ch * 3);
  for (let r = 0; r < 3; r++) {
    for (let c = 0; c < 3; c++) {
      const v = zone[r * 3 + c] || 0;
      const k = v / max;
      g.fillStyle = 'rgba(240,250,244,0.95)';
      g.fillRect(pad + cw * c, pad + ch * r, cw, ch);
      if (k > 0) {
        g.fillStyle = 'rgba(126,203,30,' + (0.08 + k * 0.68) + ')';
        g.fillRect(pad + cw * c + 1, pad + ch * r + 1, cw - 2, ch - 2);
      }
      g.strokeStyle = 'rgba(23,44,56,0.16)';
      g.lineWidth = 1;
      g.strokeRect(pad + cw * c, pad + ch * r, cw, ch);
      if (v > 0) {
        g.fillStyle = 'rgba(20,34,42,0.9)';
        g.font = '800 9px ' + FONT;
        g.textAlign = 'center';
        g.textBaseline = 'middle';
        g.fillText(String(v), pad + cw * (c + 0.5), pad + ch * (r + 0.5));
      }
    }
  }
  // 네트 · 라벨
  g.strokeStyle = 'rgba(126,203,30,0.8)';
  g.lineWidth = 2.4;
  g.beginPath(); g.moveTo(pad, pad + 1); g.lineTo(pad + cw * 3, pad + 1); g.stroke();
  g.fillStyle = 'rgba(23,44,56,0.55)';
  g.font = '700 8px ' + FONT;
  g.textAlign = 'center';
  g.textBaseline = 'bottom';
  g.fillText(cardL('상대 코트', 'Opp. court'), w / 2, h - 1);
}

function roundRect(g, x, y, w, h, r) {
  g.beginPath();
  g.moveTo(x + r, y);
  g.arcTo(x + w, y, x + w, y + h, r);
  g.arcTo(x + w, y + h, x, y + h, r);
  g.arcTo(x, y + h, x, y, r);
  g.arcTo(x, y, x + w, y, r);
  g.closePath();
}

/* ---------- v1.28.19 — 9:16 인스타 스토리 공유 카드 (1080×1920) ----------
 *  시속(km/h) · 구질 · 최고 콤보 · 티어(아레나) · 트로피 · 내 라켓 이미지를 담은 1탭 공유 카드.
 *  중국풍·과한 장식 없이 밝은 스포츠 포스터 톤. */
export function renderShareCard(data) {
  const W = 1080, H = 1920;
  const c = document.createElement('canvas');
  c.width = W; c.height = H;
  const g = c.getContext('2d');
  const d = data || {};

  // 배경 — 밝은 민트-화이트
  const bg = g.createLinearGradient(0, 0, 0, H);
  bg.addColorStop(0, '#f7fcff');
  bg.addColorStop(0.52, '#eaf6f0');
  bg.addColorStop(1, '#ffffff');
  g.fillStyle = bg;
  g.fillRect(0, 0, W, H);

  // 코트 라인 모티프
  g.save();
  g.translate(W / 2, H * 0.65);
  g.rotate(-0.12);
  g.strokeStyle = 'rgba(95,168,12,0.10)';
  g.lineWidth = 8;
  g.strokeRect(-430, -680, 860, 1360);
  g.beginPath(); g.moveTo(-430, 0); g.lineTo(430, 0); g.stroke();
  g.beginPath(); g.moveTo(0, -680); g.lineTo(0, 0); g.stroke();
  g.beginPath(); g.moveTo(-430, -520); g.lineTo(430, -520); g.stroke();
  g.restore();

  // 상단 헤더
  g.textAlign = 'left';
  g.textBaseline = 'alphabetic';
  g.fillStyle = '#5fa80c';
  g.fillRect(72, 82, 112, 9);
  g.font = '900 36px ' + FONT;
  g.fillStyle = '#7d94a1';
  g.fillText('COURT SMASH', 72, 150);
  g.font = '800 27px ' + FONT;
  g.fillStyle = 'rgba(95,168,12,0.95)';
  g.fillText(cardL('인생 스매시 · 시속 전광판', 'Best Smash · Speed Board'), 72, 196);

  // 우측 상단 티어 배지
  const tierTxt = cardT(d.arenaName || 'D조') + '  ·  ' + (d.trophy != null ? d.trophy : 0) + cardL(' 트로피', d.trophy === 1 ? ' trophy' : ' trophies');   /* v1.29.24 — EN 복수형 */
  g.font = '800 28px ' + FONT;
  const tw = g.measureText(tierTxt).width + 54;
  g.fillStyle = 'rgba(126,203,30,0.16)';
  g.strokeStyle = 'rgba(95,168,12,0.45)';
  g.lineWidth = 3;
  roundRect(g, W - 72 - tw, 118, tw, 62, 31);
  g.fill(); g.stroke();
  g.fillStyle = '#3f7f10';
  g.textAlign = 'center';
  g.fillText(tierTxt, W - 72 - tw / 2, 160);
  g.textAlign = 'left';

  // 시속 대형 숫자
  const kmh = Math.max(0, Math.round(d.kmh || 0));
  g.textAlign = 'center';
  g.font = '900 58px ' + FONT;
  g.fillStyle = '#3f7f10';
  g.fillText(cardL('인생 스매시', 'BEST SMASH'), W / 2, 338);
  g.font = '900 300px ' + FONT;
  g.fillStyle = '#14212a';
  g.fillText(String(kmh), W / 2, 648);
  g.font = '900 84px ' + FONT;
  g.fillStyle = '#5fa80c';
  g.fillText('km/h', W / 2, 746);

  // 구질 배지
  const shotTxt = cardT(d.shotLabel || '스매시');
  g.font = '900 38px ' + FONT;
  const sw = g.measureText(shotTxt).width + 84;
  g.fillStyle = 'rgba(126,203,30,0.18)';
  roundRect(g, W / 2 - sw / 2, 786, sw, 72, 36);
  g.fill();
  g.fillStyle = '#3f7f10';
  g.fillText(shotTxt, W / 2, 836);

  // 스탯 3칸 — 최고 콤보 · 티어 · 시합 결과
  const cells = [
    [cardL('최고 콤보', 'Best combo'), (d.comboMax || 0) + cardL('콤보', ' combo'), cardL('콤보', 'Combo')],
    [cardL('티어', 'Tier'), cardT(d.arenaName || 'D조'), cardL('등급', 'Grade')],
    [cardL('시합 결과', 'Match'), (d.win == null ? cardL('연습', 'Practice') : (d.win ? cardL('승리', 'Win') : cardL('패배', 'Loss'))) + (d.score ? ' ' + d.score : ''), cardL('결과', 'Result')],
  ];
  const cw = 296, cg = 24;
  const x0 = (W - (cw * 3 + cg * 2)) / 2;
  cells.forEach((cell, i) => {
    const x = x0 + i * (cw + cg);
    g.fillStyle = 'rgba(255,255,255,0.86)';
    g.strokeStyle = 'rgba(23,44,56,0.12)';
    g.lineWidth = 3;
    roundRect(g, x, 900, cw, 156, 26);
    g.fill(); g.stroke();
    g.textAlign = 'center';
    g.font = '800 24px ' + FONT;
    g.fillStyle = '#6b8290';
    g.fillText(cell[2], x + cw / 2, 946);
    g.font = '900 44px ' + FONT;
    g.fillStyle = i === 1 ? '#3f7f10' : '#14212a';
    g.fillText(cell[1], x + cw / 2, 1012);
  });
  g.textAlign = 'center';

  // 내 라켓 (글로우 + 큰 라켓 이미지)
  const rx = W / 2, ry = 1430;
  const halo = g.createRadialGradient(rx, ry, 20, rx, ry, 300);
  halo.addColorStop(0, 'rgba(126,203,30,0.28)');
  halo.addColorStop(1, 'rgba(126,203,30,0)');
  g.fillStyle = halo;
  g.beginPath(); g.arc(rx, ry, 300, 0, Math.PI * 2); g.fill();
  const rc = document.createElement('canvas');
  rc.width = 460; rc.height = 520;
  drawRacket(rc, d.racket || {}, { tilt: 0.08, w: 460, h: 520 });
  g.drawImage(rc, rx - 230, ry - 262, 460, 520);
  g.font = '900 40px ' + FONT;
  g.fillStyle = '#14212a';
  g.fillText(cardT(d.racketName || cardL('내 라켓', 'My racket')), rx, 1764);
  g.font = '700 25px ' + FONT;
  g.fillStyle = '#6b8290';
  g.fillText(cardL('내 커스텀 라켓', 'My custom racket') + (d.level ? '  ·  LV ' + d.level : ''), rx, 1806);

  // 구분선 · 푸터
  g.strokeStyle = 'rgba(23,44,56,0.12)';
  g.lineWidth = 2;
  g.beginPath(); g.moveTo(72, 1834); g.lineTo(W - 72, 1834); g.stroke();
  g.font = '700 23px ' + FONT;
  g.fillStyle = '#5f736c';
  g.textAlign = 'left';
  g.fillText(d.date || '', 72, 1876);
  g.textAlign = 'right';
  g.fillText(d.url || 'csw42060713-byte.github.io/badminton-rally-3d', W - 72, 1876);
  g.textAlign = 'left';

  return c;
}

export function racketSpecText(cfg) {
  return [SLOT_LABEL.frame + ' ' + partName('frame', cfg.frame), partName('string', cfg.string), partName('grip', cfg.grip)]
    .concat(cfg.effect !== 'none' ? [partName('effect', cfg.effect)] : [])
    .join(' · ');
}
