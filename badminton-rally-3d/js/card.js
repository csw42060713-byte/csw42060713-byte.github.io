/* ============================================================
 * card.js — 라켓 아이콘 · 경기 결과 하이라이트 카드(Canvas)
 * ============================================================ */
import { BODIES, partColor, partColor2, partName, SLOT_LABEL } from './config.js';

const FONT = '"Pretendard", -apple-system, "Apple SD Gothic Neo", "Malgun Gothic", sans-serif';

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

  const body = BODIES[cfg.body] || BODIES.power77;
  const icon = !!opt.icon;
  const scale = icon ? (h * 0.78) / (2 * body.ry) : (h * 0.9) / 0.676;
  const cx = w / 2;
  const bottom = icon ? h * 0.46 + body.ry * scale * 0.0 : h * 0.95;
  const rx = body.rx * scale, ry = body.ry * scale;
  const headCy = icon ? h * 0.46 : bottom - 0.676 * scale + ry;
  const frameCol = partColor('frame', cfg.frame) || '#23272b';
  const stringCol = partColor('string', cfg.string) || '#c6f24e';
  const gripCol = partColor('grip', cfg.grip) || '#1d2124';
  const gripCol2 = partColor2('grip', cfg.grip);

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
  g.fillStyle = 'rgba(10,20,16,0.55)';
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

  // 샤프트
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
  bg.addColorStop(0, '#0a1a15');
  bg.addColorStop(0.55, '#071310');
  bg.addColorStop(1, '#040b09');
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
  g.fillStyle = '#d6ff4f';
  g.fillRect(72, 76, 96, 8);
  g.font = '900 34px ' + FONT;
  g.fillStyle = '#9fb3ab';
  g.fillText('SMASH RALLY 3D', 72, 140);
  g.font = '700 26px ' + FONT;
  g.fillStyle = 'rgba(214,255,79,0.85)';
  g.fillText('1:1 단식 경기 결과', 72, 182);

  // 승/패
  const win = data.win;
  g.font = '900 148px ' + FONT;
  g.fillStyle = win ? '#d6ff4f' : '#ff8b8b';
  g.fillText(win ? 'WIN' : 'LOSE', 68, 330);
  g.font = '800 40px ' + FONT;
  g.fillStyle = '#e8f4ee';
  g.fillText(win ? '시합 승리' : '시합 패배', 74, 386);

  // 급수 배지
  g.font = '800 30px ' + FONT;
  const badge = data.gradeName + '  ' + data.rating;
  const bw = g.measureText(badge).width + 56;
  g.fillStyle = 'rgba(214,255,79,0.12)';
  g.strokeStyle = 'rgba(214,255,79,0.5)';
  g.lineWidth = 2;
  roundRect(g, W - 72 - bw, 250, bw, 64, 32);
  g.fill(); g.stroke();
  g.fillStyle = '#d6ff4f';
  g.textAlign = 'center';
  g.fillText(badge, W - 72 - bw / 2, 293);
  g.textAlign = 'left';

  // 스코어
  g.font = '900 92px ' + FONT;
  g.fillStyle = '#ffffff';
  const scoreTxt = data.sets.map((s) => s.me + ':' + s.ai).join('   ');
  g.fillText(scoreTxt, 72, 520);
  g.font = '600 28px ' + FONT;
  g.fillStyle = '#8fa8a0';
  g.fillText('vs ' + data.opponent + '  ·  ' + data.diff, 74, 566);

  // 구분선
  g.strokeStyle = 'rgba(255,255,255,0.12)';
  g.lineWidth = 2;
  g.beginPath(); g.moveTo(72, 610); g.lineTo(W - 72, 610); g.stroke();

  // 스탯 3종
  const cells = [
    ['정타율', data.perfect + '%', 'PERFECT'],
    ['최장 랠리', data.bestRally + '타', 'LONGEST'],
    ['위닝샷', data.winners + '개', 'WINNER'],
  ];
  cells.forEach((cell, i) => {
    const x = 72 + i * 320;
    g.font = '700 24px ' + FONT;
    g.fillStyle = '#7f948c';
    g.fillText(cell[2], x, 690);
    g.font = '900 76px ' + FONT;
    g.fillStyle = i === 0 ? '#d6ff4f' : '#ffffff';
    g.fillText(cell[1], x, 768);
    g.font = '700 28px ' + FONT;
    g.fillStyle = '#c6d8d0';
    g.fillText(cell[0], x, 810);
  });

  // 라켓 (은은한 후광 + 그림자)
  g.save();
  g.translate(W - 250, 880);
  const halo = g.createRadialGradient(0, -20, 10, 0, -20, 190);
  halo.addColorStop(0, 'rgba(214,255,79,0.20)');
  halo.addColorStop(1, 'rgba(214,255,79,0)');
  g.fillStyle = halo;
  g.beginPath(); g.arc(0, -20, 190, 0, Math.PI * 2); g.fill();
  g.rotate(-0.12);
  const rc = document.createElement('canvas');
  rc.width = 340; rc.height = 300;
  drawRacket(rc, data.racket, { tilt: 0, w: 340, h: 300 });
  g.drawImage(rc, -170, -160, 340, 300);
  g.restore();
  g.font = '700 26px ' + FONT;
  g.fillStyle = '#c6d8d0';
  g.textAlign = 'right';
  g.fillText(data.racketName, W - 72, 1030);
  g.font = '600 20px ' + FONT;
  g.fillStyle = '#6d827a';
  g.fillText('내 커스텀 라켓', W - 72, 1064);
  g.textAlign = 'left';

  // 푸터
  g.font = '600 22px ' + FONT;
  g.fillStyle = '#5f736c';
  g.fillText(data.date + '  ·  ' + data.url, 72, H - 64);

  // 비네트
  const vg = g.createRadialGradient(W / 2, H / 2, H * 0.2, W / 2, H / 2, H * 0.85);
  vg.addColorStop(0, 'rgba(0,0,0,0)');
  vg.addColorStop(1, 'rgba(0,0,0,0.5)');
  g.fillStyle = vg;
  g.fillRect(0, 0, W, H);

  return c;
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

export function racketSpecText(cfg) {
  return [SLOT_LABEL.frame + ' ' + partName('frame', cfg.frame), partName('string', cfg.string), partName('grip', cfg.grip)]
    .concat(cfg.effect !== 'none' ? [partName('effect', cfg.effect)] : [])
    .join(' · ');
}
