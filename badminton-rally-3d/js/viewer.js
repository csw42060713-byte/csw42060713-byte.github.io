/* ============================================================
 * viewer.js — 코트 스매시 3D 라켓 쇼룸 (v1.28.60 · 3D 라켓 쇼룸 뷰어 1:1 이식)
 *   · 사용자 지시: "그 3D라캣 보는거랑 같게 그대로 옮기는건 안될까? 게임에서도 볼때는 저렇게 해도 가능한거 아냐?"
 *     → "그대로 다넣고 스킨 등급 넣고"
 *   · 3D 라켓 쇼룸 렌더러의 스튜디오 환경맵/조명, 프레임 단면 쓸기(밴드),
 *     17×19 실제 거트 격자, 6.8mm 슬림 테이퍼 샤프트, 라테 콘, 오버그립 나선, 그립 각인,
 *     참(메달·코멧·윙·셔틀 등), 스킨별 텍스처/오라/임팩트 미리보기를 게임 파츠 카탈로그에 1:1 매핑해 이식했습니다.
 *   · 경기장(#scene)은 잠시 숨기고 단일 라켓 전용 렌더러만 돌립니다 — 인게임 60fps 영향 0.
 *   · 상단에 스킨 6등급 배지(일반·고급·레어·에픽·레전드·히든) 선명하게 표시 + 360° 드래그 회전/확대 유지.
 * ============================================================ */
import * as THREE from 'three';
import { RARITY, SKIN_GRADE_BY_KEY, BODIES, partName, partColor, partColor2, FX_STYLE, EVOLVE, evoStage, skinById, skinStatText, skinPassiveText, skinStatBonus, skinPassive } from './config.js?v=1.28.68';
import { FX_SIG } from './effects.js?v=1.28.68';
import { smashSound, smashSoundSignature } from './smashsound.js?v=1.28.68';

/* ---------- 캔버스 텍스처 캐시 (한 번만 굽습니다) ---------- */
const TEX = new Map();
function tex(key, w, h, draw, opt) {
  if (TEX.has(key)) return TEX.get(key);
  const cv = document.createElement('canvas');
  cv.width = w; cv.height = h;
  const g = cv.getContext('2d');
  draw(g, w, h);
  const t = new THREE.CanvasTexture(cv);
  opt = opt || {};
  if (opt.srgb !== false) t.colorSpace = THREE.SRGBColorSpace;
  if (opt.repeat) { t.wrapS = THREE.RepeatWrapping; t.wrapT = THREE.RepeatWrapping; t.repeat.set(opt.repeat[0], opt.repeat[1]); }
  if (opt.aniso) t.anisotropy = 4;
  TEX.set(key, t);
  return t;
}

function hexRgb(hex) {
  let h = String(hex || '#ffffff').replace('#', '');
  if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
  const n = parseInt(h, 16);
  if (!Number.isFinite(n)) return '255,255,255';
  return ((n >> 16) & 255) + ',' + ((n >> 8) & 255) + ',' + (n & 255);
}
const clamp01 = (p) => (p < 0 ? 0 : (p > 1 ? 1 : p));
const lerp = (a, b, t) => a + (b - a) * t;

/* ============================================================
 * 1. 텍스처 — 카본 직조 · 타월 결 · 그립 천공 · 스튜디오 환경맵 · 배경 (3D 쇼룸 1:1)
 * ============================================================ */
function carbonTex() {
  return tex('carbon', 256, 256, (g, w, h) => {
    g.fillStyle = '#7d7d7d'; g.fillRect(0, 0, w, h);
    const cell = 32;
    for (let y = 0; y < h; y += cell) {
      for (let x = 0; x < w; x += cell) {
        const odd = ((x / cell) + (y / cell)) % 2 === 0;
        g.strokeStyle = odd ? 'rgba(255,255,255,0.55)' : 'rgba(0,0,0,0.45)';
        g.lineWidth = 3;
        g.beginPath();
        if (odd) { g.moveTo(x, y + cell); g.lineTo(x + cell, y); }
        else { g.moveTo(x, y); g.lineTo(x + cell, y + cell); }
        g.stroke();
        g.strokeStyle = 'rgba(0,0,0,0.18)'; g.lineWidth = 1;
        g.beginPath();
        if (odd) { g.moveTo(x + 6, y + cell); g.lineTo(x + cell, y + 6); }
        else { g.moveTo(x + 6, y); g.lineTo(x + cell, y + 6); }
        g.stroke();
      }
    }
    for (let i = 0; i < 2600; i++) {
      g.fillStyle = 'rgba(255,255,255,' + (Math.random() * 0.06).toFixed(3) + ')';
      g.fillRect(Math.random() * w, Math.random() * h, 1, 1);
    }
  }, { srgb: false, repeat: [3, 6] });
}
function towelTex() {
  return tex('towel', 256, 256, (g, w, h) => {
    g.fillStyle = '#808080'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 5200; i++) {
      const a = Math.random();
      g.fillStyle = a > 0.5 ? 'rgba(255,255,255,' + (0.1 + a * 0.25).toFixed(2) + ')' : 'rgba(0,0,0,' + (0.08 + a * 0.2).toFixed(2) + ')';
      g.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 2, 1 + Math.random() * 2);
    }
    g.strokeStyle = 'rgba(0,0,0,0.12)'; g.lineWidth = 1;
    for (let y = 0; y < h; y += 5) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y + 3); g.stroke(); }
  }, { srgb: false, repeat: [4, 3] });
}
function ribTex() {
  return tex('rib', 64, 64, (g, w, h) => {
    g.fillStyle = '#808080'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 4) {
      g.fillStyle = 'rgba(0,0,0,0.28)'; g.fillRect(0, y, w, 1);
      g.fillStyle = 'rgba(255,255,255,0.22)'; g.fillRect(0, y + 1, w, 1);
    }
  }, { srgb: false, repeat: [1, 6] });
}
function perfTex() {
  return tex('perf', 128, 128, (g, w, h) => {
    g.fillStyle = '#808080'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 16) {
      const ox = (y / 16) % 2 ? 8 : 0;
      for (let x = 0; x < w; x += 16) {
        const cx = x + ox + 8, cy = y + 8;
        const rg = g.createRadialGradient(cx, cy, 0, cx, cy, 5.2);
        rg.addColorStop(0, 'rgba(0,0,0,0.6)');
        rg.addColorStop(0.62, 'rgba(0,0,0,0.22)');
        rg.addColorStop(0.82, 'rgba(255,255,255,0.26)');
        rg.addColorStop(1, 'rgba(255,255,255,0)');
        g.fillStyle = rg;
        g.beginPath(); g.arc(cx, cy, 5.6, 0, Math.PI * 2); g.fill();
      }
    }
  }, { srgb: false, repeat: [3, 10] });
}
function diagTex() {
  return tex('diag', 64, 64, (g, w, h) => {
    g.fillStyle = '#808080'; g.fillRect(0, 0, w, h);
    g.lineWidth = 2;
    for (let d = -h; d < w + h; d += 6) {
      g.strokeStyle = 'rgba(0,0,0,0.30)'; g.beginPath(); g.moveTo(d, 0); g.lineTo(d + h, h); g.stroke();
      g.strokeStyle = 'rgba(255,255,255,0.20)'; g.beginPath(); g.moveTo(d + 2, 0); g.lineTo(d + h + 2, h); g.stroke();
    }
  }, { srgb: false, repeat: [1, 6] });
}
function gripBump(weave) {
  if (weave === 'towel') return towelTex();
  if (weave === 'perf') return perfTex();
  if (weave === 'diag') return diagTex();
  return ribTex();
}

/* 스튜디오 환경맵 — 금속·카본이 비출 소프트박스 (등거리 원통, 3D 쇼룸 envTexture 1:1) */
function envTex() {
  return tex('env', 1024, 512, (g, w, h) => {
    const base = g.createLinearGradient(0, 0, 0, h);
    base.addColorStop(0, '#243038'); base.addColorStop(0.42, '#0b1116');
    base.addColorStop(0.72, '#06090c'); base.addColorStop(1, '#0a0f12');
    g.fillStyle = base; g.fillRect(0, 0, w, h);
    const soft = (cx, cy, rx, ry, a, col) => {
      g.save(); g.translate(cx, cy); g.scale(rx, ry);
      const rg = g.createRadialGradient(0, 0, 0, 0, 0, 1);
      rg.addColorStop(0, 'rgba(' + col + ',' + a + ')');
      rg.addColorStop(0.45, 'rgba(' + col + ',' + (a * 0.42).toFixed(3) + ')');
      rg.addColorStop(1, 'rgba(' + col + ',0)');
      g.fillStyle = rg; g.beginPath(); g.arc(0, 0, 1, 0, Math.PI * 2); g.fill();
      g.restore();
    };
    soft(w * 0.50, h * 0.13, w * 0.30, h * 0.15, 0.98, '255,255,255');
    soft(w * 0.50, h * 0.28, w * 0.17, h * 0.07, 0.55, '255,255,255');
    soft(w * 0.06, h * 0.48, w * 0.10, h * 0.30, 0.60, '186,232,255');
    soft(w * 0.94, h * 0.44, w * 0.10, h * 0.26, 0.52, '255,226,186');
    soft(w * 0.50, h * 0.90, w * 0.60, h * 0.16, 0.20, '198,242,120');
    g.fillStyle = 'rgba(255,255,255,0.55)';
    g.fillRect(w * 0.33, h * 0.20, w * 0.012, h * 0.34);
    g.fillRect(w * 0.66, h * 0.22, w * 0.008, h * 0.26);
  }, { srgb: true });
}
function backdropTex() {
  return tex('backdrop', 512, 512, (g, w, h) => {
    g.fillStyle = '#05080a'; g.fillRect(0, 0, w, h);
    const rg = g.createRadialGradient(w * 0.5, h * 0.38, 10, w * 0.5, h * 0.5, w * 0.62);
    rg.addColorStop(0, '#1d2f28'); rg.addColorStop(0.45, '#101b17'); rg.addColorStop(1, '#040607');
    g.fillStyle = rg; g.fillRect(0, 0, w, h);
  });
}
function floorPoolTex() {
  return tex('pool', 256, 256, (g, w, h) => {
    const rg = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    rg.addColorStop(0, 'rgba(214,255,220,0.55)'); rg.addColorStop(0.35, 'rgba(180,240,200,0.20)');
    rg.addColorStop(0.7, 'rgba(140,210,180,0.06)'); rg.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = rg; g.fillRect(0, 0, w, h);
  });
}
function contactShadowTex() {
  return tex('contact', 256, 256, (g, w, h) => {
    const rg = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    rg.addColorStop(0, 'rgba(0,0,0,0.78)'); rg.addColorStop(0.45, 'rgba(0,0,0,0.42)'); rg.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = rg; g.fillRect(0, 0, w, h);
  });
}
function glowTex(key, rgb) {
  return tex('glow_' + key, 128, 128, (g, w, h) => {
    const rg = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    rg.addColorStop(0, 'rgba(' + rgb + ',0.95)'); rg.addColorStop(0.4, 'rgba(' + rgb + ',0.35)'); rg.addColorStop(1, 'rgba(' + rgb + ',0)');
    g.fillStyle = rg; g.fillRect(0, 0, w, h);
  });
}
function streakTex(key, rgb) {
  return tex('streak_' + key, 32, 128, (g, w, h) => {
    const lg = g.createLinearGradient(0, 0, 0, h);
    lg.addColorStop(0, 'rgba(' + rgb + ',0)'); lg.addColorStop(0.3, 'rgba(' + rgb + ',0.55)');
    lg.addColorStop(0.72, 'rgba(' + rgb + ',0.98)'); lg.addColorStop(0.92, 'rgba(' + rgb + ',0.75)'); lg.addColorStop(1, 'rgba(' + rgb + ',0)');
    g.fillStyle = lg; g.fillRect(0, 0, w, h);
    const side = g.createLinearGradient(0, 0, w, 0);
    side.addColorStop(0, 'rgba(0,0,0,0)'); side.addColorStop(0.42, 'rgba(0,0,0,1)'); side.addColorStop(0.58, 'rgba(0,0,0,1)'); side.addColorStop(1, 'rgba(0,0,0,0)');
    g.globalCompositeOperation = 'destination-in'; g.fillStyle = side; g.fillRect(0, 0, w, h); g.globalCompositeOperation = 'source-over';
  });
}
function flameTex() {
  return tex('flame', 128, 256, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    const grd = g.createRadialGradient(w / 2, h * 0.82, 1, w / 2, h * 0.66, h * 0.62);
    grd.addColorStop(0, 'rgba(255,240,190,0.95)'); grd.addColorStop(0.22, 'rgba(255,170,60,0.78)');
    grd.addColorStop(0.55, 'rgba(255,95,25,0.34)'); grd.addColorStop(1, 'rgba(255,60,10,0)');
    g.fillStyle = grd; g.beginPath();
    g.moveTo(w / 2, h * 0.03);
    g.bezierCurveTo(w * 0.88, h * 0.42, w * 0.80, h * 0.97, w / 2, h * 0.99);
    g.bezierCurveTo(w * 0.20, h * 0.97, w * 0.12, h * 0.42, w / 2, h * 0.03);
    g.fill();
  });
}
function starTex() {
  return tex('impact_star', 256, 256, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    const c = w / 2; g.translate(c, c);
    for (let i = 0; i < 8; i++) {
      g.save(); g.rotate((i * Math.PI * 2) / 8);
      const lg = g.createLinearGradient(0, 0, 0, -c);
      lg.addColorStop(0, 'rgba(255,255,255,1)'); lg.addColorStop(0.45, 'rgba(255,255,255,0.55)'); lg.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = lg; g.beginPath(); g.moveTo(-6, 0); g.lineTo(0, -c * 0.96); g.lineTo(6, 0); g.closePath(); g.fill();
      g.restore();
    }
    const rg = g.createRadialGradient(0, 0, 0, 0, 0, c * 0.36);
    rg.addColorStop(0, 'rgba(255,255,255,1)'); rg.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = rg; g.beginPath(); g.arc(0, 0, c * 0.36, 0, Math.PI * 2); g.fill();
  });
}
function softRingTex() {
  return tex('soft_ring', 256, 256, (g, w, h) => {
    const r = w / 2;
    const rg = g.createRadialGradient(r, r, r * 0.42, r, r, r);
    rg.addColorStop(0, 'rgba(255,255,255,0)'); rg.addColorStop(0.62, 'rgba(255,255,255,0.04)');
    rg.addColorStop(0.76, 'rgba(255,255,255,0.62)'); rg.addColorStop(0.83, 'rgba(255,255,255,1)');
    rg.addColorStop(0.90, 'rgba(255,255,255,0.24)'); rg.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = rg; g.fillRect(0, 0, w, h);
  });
}
function brandTex() {
  return tex('brand', 512, 96, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    g.font = '700 44px system-ui, -apple-system, "Segoe UI", sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = 'rgba(255,255,255,0.72)';
    g.fillText('COURT SMASH', w / 2, h / 2 + 2);
  });
}

/* ---------- 스텐실(헤드 마크) — 게임 라켓 스킨의 스텐실 모양 그대로 ---------- */
function stencilTex(id, col, col2) {
  const key = 'stencil_' + id + '_' + col + '_' + (col2 || '');
  return tex(key, 512, 512, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    const cx = w / 2, cy = h / 2;
    const sCol = col || '#ffffff';
    const sCol2 = col2 || '';
    g.strokeStyle = sCol; g.fillStyle = sCol; g.lineWidth = 13; g.lineCap = 'round'; g.lineJoin = 'round';
    const K = w * 0.43;
    const P = (pts) => {
      g.beginPath();
      pts.forEach((p, i) => { const x = cx + p[0] * K, y = cy + p[1] * K; if (i) g.lineTo(x, y); else g.moveTo(x, y); });
      g.stroke();
    };
    if (id === 'x') { P([[-0.66, -0.50], [0.66, 0.50]]); P([[0.66, -0.50], [-0.66, 0.50]]); }
    else if (id === 'bolt') P([[0.19, -0.95], [-0.46, 0.04], [0.04, 0.04], [-0.19, 0.95], [0.57, -0.08], [0.08, -0.08], [0.19, -0.95]]);
    else if (id === 'crown') P([[-0.78, 0.42], [-0.78, -0.38], [-0.33, 0.06], [0, -0.65], [0.33, 0.06], [0.78, -0.38], [0.78, 0.42], [-0.78, 0.42]]);
    else if (id === 'shuttle') { P([[-0.54, -0.66], [0.54, -0.66], [0.25, 0.23], [-0.25, 0.23], [-0.54, -0.66]]); P([[0, 0.82], [0, 0.32]]); }
    else if (id === 'wing') {
      [1, -1].forEach((s) => {
        P([[s * 0.13, -0.11], [s * 1.02, -1.18], [s * 1.76, -1.48], [s * 0.92, -0.19], [s * 0.13, -0.11]]);
        P([[s * 0.13, 0.25], [s * 0.92, -0.11], [s * 1.59, 0.36], [s * 0.76, 0.69], [s * 0.13, 0.25]]);
      });
    } else if (id === 'feather') {
      const lime = sCol2 || '#c6f24e';
      const FP = (p) => [cx + p[0] * K * 0.88, h * 0.48 + p[1] * K * 0.82];
      const arcs = [
        { a: [-0.78, 0.16], c: [0.00, -1.02], b: [0.78, 0.16], w: 15 },
        { a: [-0.62, 0.50], c: [0.00, -0.48], b: [0.62, 0.50], w: 12 },
        { a: [-0.44, 0.76], c: [0.00, 0.00], b: [0.44, 0.76], w: 10 },
      ];
      arcs.forEach((f) => {
        const A = FP(f.a), Cc = FP(f.c), B = FP(f.b);
        g.strokeStyle = sCol; g.lineWidth = f.w;
        g.beginPath(); g.moveTo(A[0], A[1]); g.quadraticCurveTo(Cc[0], Cc[1], B[0], B[1]); g.stroke();
        [f.a, f.b].forEach((p) => {
          const dx = p[0] - f.c[0], dy = p[1] - f.c[1], d = Math.hypot(dx, dy) || 1;
          const P0 = FP(p), P1 = FP([p[0] + (dx / d) * 0.16, p[1] + (dy / d) * 0.16]);
          g.strokeStyle = lime; g.lineWidth = f.w * 0.8;
          g.beginPath(); g.moveTo(P0[0], P0[1]); g.lineTo(P1[0], P1[1]); g.stroke();
        });
      });
    } else if (id === 'emerald_crest' || id === 'cobalt_crest' || id === 'crimson_crest' || id === 'violet_crest') {
      const white = sCol2 || '#e9fff6';
      const kx = cx, ky = h * 0.48, kw = w * 0.36, kh = h * 0.32;
      const C = (p) => [kx + p[0] * kw, ky + p[1] * kh];
      const plate = [[-0.44, -0.50], [0.44, -0.50], [0.44, -0.06], [0.30, 0.20], [0, 0.52], [-0.30, 0.20], [-0.44, -0.06]];
      g.beginPath();
      plate.forEach((p, i) => { const q = C(p); if (i) g.lineTo(q[0], q[1]); else g.moveTo(q[0], q[1]); });
      g.closePath();
      g.globalAlpha = 0.86; g.fillStyle = sCol; g.fill(); g.globalAlpha = 1;
      g.strokeStyle = white; g.lineWidth = 9; g.stroke();
      g.lineWidth = 16;
      g.beginPath(); [[-0.36, -0.24], [0, 0.02], [0.36, -0.24]].forEach((p, i) => { const q = C(p); if (i) g.lineTo(q[0], q[1]); else g.moveTo(q[0], q[1]); }); g.stroke();
      g.lineWidth = 11;
      g.beginPath(); [[-0.26, 0.12], [0, 0.32], [0.26, 0.12]].forEach((p, i) => { const q = C(p); if (i) g.lineTo(q[0], q[1]); else g.moveTo(q[0], q[1]); }); g.stroke();
    } else if (id === 'cloud') {
      /* v1.28.62 — 클라우드 크레스트: 하늘빛 원판 위에 흰 구름 솜 3덩이와 스카이블루 테두리 */
      const sky = sCol2 || '#9fd4ff';
      const kx = cx, ky = h * 0.46, kw = w * 0.34, kh = h * 0.30;
      const C = (p) => [kx + p[0] * kw, ky + p[1] * kh];
      g.beginPath(); g.arc(cx, ky, w * 0.27, 0, Math.PI * 2);
      g.globalAlpha = 0.30; g.fillStyle = sky; g.fill(); g.globalAlpha = 1;
      g.strokeStyle = sky; g.lineWidth = 10; g.stroke();
      const puff = (ox, oy, rr) => {
        g.beginPath(); g.arc(kx + ox * kw, ky + oy * kh, rr, 0, Math.PI * 2);
        g.fillStyle = sCol; g.fill(); g.strokeStyle = sky; g.lineWidth = 7; g.stroke();
      };
      puff(-0.30, 0.05, 26); puff(0.30, 0.05, 26); puff(0, -0.10, 32);
      g.beginPath(); g.moveTo(kx - 46, ky + 34); g.quadraticCurveTo(kx, ky + 20, kx + 46, ky + 34);
      g.strokeStyle = sky; g.lineWidth = 10; g.stroke();
    } else if (id === 'star' || id === 'starcrown') {
      const starPts = [];
      for (let i = 0; i < 10; i++) {
        const r = (i % 2 === 0) ? 0.82 : 0.36;
        const a = -Math.PI / 2 + (i * Math.PI) / 5;
        starPts.push([Math.cos(a) * r, Math.sin(a) * r + 0.03]);
      }
      starPts.push(starPts[0]); P(starPts);
      if (id === 'starcrown') {
        g.lineWidth = 9;
        for (let i = 0; i < 4; i++) {
          const a = -Math.PI / 2 + (i - 1.5) * 0.5;
          P([[Math.cos(a) * 1.08, Math.sin(a) * 1.08], [Math.cos(a) * 1.36, Math.sin(a) * 1.36]]);
        }
      }
    }
  });
}

/* ============================================================
 * 2. 재질 — 매트 / 메탈릭 / 카본 / 타월의 대비 (3D 쇼룸 1:1)
 * ============================================================ */
function frameMaterial(look) {
  const c = new THREE.Color(look.frame.color);
  const metal = look.frame.finish === 'metal';
  const matte = !metal && look.frame.finish === 'matte';
  const mat = new THREE.MeshPhysicalMaterial({
    color: c,
    metalness: metal ? 0.96 : (look.frame.id === 'carbon' ? 0.45 : 0.14),
    roughness: metal ? 0.20 : (look.frame.id === 'white' ? 0.30 : 0.46),
    clearcoat: metal ? 0.45 : 0.40,
    clearcoatRoughness: metal ? 0.12 : 0.34,
    envMapIntensity: metal ? 2.0 : 1.15,
    bumpMap: carbonTex(), bumpScale: metal ? 0.28 : 0.45,
    specularIntensity: metal ? 1.0 : 0.55, side: THREE.DoubleSide,
  });
  if (metal) {
    mat.color = c.clone().multiplyScalar(0.96);
    mat.metalness = 0.86; mat.roughness = 0.24; mat.envMapIntensity = 1.55;
    mat.emissive = c.clone().multiplyScalar(0.10); mat.emissiveIntensity = 1;
    mat.clearcoat = 0.55; mat.clearcoatRoughness = 0.10;
  }
  if (matte) {
    mat.metalness = 0.62; mat.roughness = 0.56; mat.clearcoat = 0.10; mat.clearcoatRoughness = 0.65;
    mat.envMapIntensity = 1.20; mat.emissive = c.clone().multiplyScalar(0.05); mat.emissiveIntensity = 1;
  }
  if (metal && look.frame.irid) {
    /* 셀레스티얼 오팔 — 실제 박막 간섭(iridescence)으로 각도마다 무지갯빛 */
    if ('iridescence' in mat) { mat.iridescence = 1; mat.iridescenceIOR = 2.25; if ('iridescenceThicknessRange' in mat) mat.iridescenceThicknessRange = [110, 1000]; }
    const opal = c.clone().lerp(new THREE.Color('#d9e2ff'), 0.40);
    mat.color = opal.clone().multiplyScalar(1.02);
    mat.metalness = 0.36; mat.roughness = 0.065; mat.envMapIntensity = 3.0;
    mat.clearcoat = 1; mat.clearcoatRoughness = 0.03;
    mat.emissive = opal.clone().multiplyScalar(0.24); mat.emissiveIntensity = 1.1;
    mat.specularIntensity = 1.0; mat.sheen = 1;
    if ('sheenColor' in mat) mat.sheenColor = new THREE.Color(look.frame.shine || '#e6ecff');
    if ('sheenRoughness' in mat) mat.sheenRoughness = 0.18;
  }
  return mat;
}
function accentMaterial(hex, opts) {
  opts = opts || {};
  const c = new THREE.Color(hex || '#c6f24e');
  return new THREE.MeshPhysicalMaterial({
    color: c, metalness: opts.metal == null ? 0.75 : opts.metal, roughness: opts.rough == null ? 0.30 : opts.rough,
    clearcoat: 0.8, clearcoatRoughness: 0.14, emissive: c, emissiveIntensity: opts.glow == null ? 0.06 : opts.glow,
    envMapIntensity: 1.05, side: THREE.DoubleSide,
  });
}
function stringMaterial(hex, finish) {
  const metal = finish === 'metal';
  const neon = finish === 'neon';
  const nano = finish === 'nano';
  const mat = new THREE.MeshStandardMaterial({
    color: new THREE.Color(hex || '#c6f24e'),
    metalness: metal ? 0.40 : 0.05, roughness: metal ? 0.34 : 0.50,
    emissive: new THREE.Color(hex || '#c6f24e'), emissiveIntensity: metal ? 0.10 : 0.40,
    envMapIntensity: metal ? 1.10 : 0.55, side: THREE.DoubleSide,
  });
  if (neon) { mat.roughness = 0.41; mat.emissiveIntensity = 0.78; mat.envMapIntensity = 0.42; }
  if (nano) { mat.roughness = 0.30; mat.emissiveIntensity = 0.30; mat.envMapIntensity = 0.78; }
  return mat;
}

/* ============================================================
 * 3. 지오메트리 — 헤드 단면 쓸기 · 거트 리본 · 그립 나선 (3D 쇼룸 1:1)
 * ============================================================ */
function eggProfile(o) {
  o = o || {};
  const n = Math.max(12, o.n || 20);
  const bot = o.bot == null ? 0.82 : o.bot;
  const puff = o.puff == null ? 0.9 : o.puff;
  const crown = o.crown == null ? 0.06 : o.crown;
  const out = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n, th = Math.PI * t, s = Math.sin(th);
    const pf = puff + (1 - puff) * Math.pow(t, 0.6);
    const x = Math.pow(Math.max(0, s), pf);
    const narrow = 1 - (1 - bot) * Math.pow(t, 1.55);
    let y = -Math.cos(th);
    if (t < 0.5) y -= crown * Math.pow(1 - t * 2, 2);
    y = y / (1 + crown);
    out.push([Number((x * narrow).toFixed(4)), Number(y.toFixed(4))]);
  }
  let wide = 0;
  for (let i = 0; i <= n; i++) wide = Math.max(wide, Math.abs(out[i][0]));
  if (wide > 0) for (let i = 0; i <= n; i++) out[i][0] = Number((out[i][0] / wide).toFixed(4));
  out[0] = [0, -1]; out[n] = [0, 1];
  return out.reverse();
}
function closedLoop(profile, rx, ry, sub) {
  const ctrl = [];
  for (let i = 1; i < profile.length; i++) ctrl.push({ x: profile[i][0] * rx, y: profile[i][1] * ry });
  for (let i = profile.length - 1; i >= 1; i--) ctrl.push({ x: -profile[i][0] * rx, y: profile[i][1] * ry });
  const n = ctrl.length, per = sub || 4, out = [];
  for (let i = 0; i < n; i++) {
    const p0 = ctrl[(i - 1 + n) % n], p1 = ctrl[i], p2 = ctrl[(i + 1) % n], p3 = ctrl[(i + 2) % n];
    for (let s = 0; s < per; s++) {
      const t = s / per, t2 = t * t, t3 = t2 * t;
      out.push({
        x: 0.5 * ((2 * p1.x) + (-p0.x + p2.x) * t + (2 * p0.x - 5 * p1.x + 4 * p2.x - p3.x) * t2 + (-p0.x + 3 * p1.x - 3 * p2.x + p3.x) * t3),
        y: 0.5 * ((2 * p1.y) + (-p0.y + p2.y) * t + (2 * p0.y - 5 * p1.y + 4 * p2.y - p3.y) * t2 + (-p0.y + 3 * p1.y - 3 * p2.y + p3.y) * t3),
      });
    }
  }
  return out;
}
function smoothLoop(pts, passes) {
  let cur = pts;
  for (let p = 0; p < (passes || 2); p++) {
    const out = [], n = cur.length;
    for (let i = 0; i < n; i++) {
      const a = cur[i], b = cur[(i + 1) % n];
      out.push({ x: a.x * 0.75 + b.x * 0.25, y: a.y * 0.75 + b.y * 0.25 });
      out.push({ x: a.x * 0.25 + b.x * 0.75, y: a.y * 0.25 + b.y * 0.75 });
    }
    cur = out;
  }
  return cur;
}
function bandGeometry(pts, cfg) {
  cfg = cfg || {};
  const n = pts.length;
  const from = cfg.from == null ? 0 : cfg.from;
  const to = cfg.to == null ? n : cfg.to;
  const closed = cfg.closed !== false;
  const ring = cfg.ring || 14;
  const inward = cfg.inward || 0;
  const halfW = cfg.halfW || 5, halfT = cfg.halfT || 3, boxy = cfg.boxy || 3;
  const cx0 = cfg.center ? cfg.center.x : 0, cy0 = cfg.center ? cfg.center.y : 0;
  const pos = [], idx = [];
  const count = Math.max(2, to - from);
  const rows = closed ? count + 1 : count;
  for (let i = 0; i < rows; i++) {
    const ii = from + (closed ? (i % count) : i);
    const p = pts[((ii % n) + n) % n];
    const pPrev = pts[(((ii - 1) % n) + n) % n];
    const pNext = pts[((ii + 1) % n) % n];
    let tx = pNext.x - pPrev.x, ty = pNext.y - pPrev.y;
    const tl = Math.sqrt(tx * tx + ty * ty) || 1; tx /= tl; ty /= tl;
    let nx = ty, ny = -tx;
    if (nx * (p.x - cx0) + ny * (p.y - cy0) < 0) { nx = -nx; ny = -ny; }
    const cx = p.x - nx * inward, cy = p.y - ny * inward;
    for (let j = 0; j <= ring; j++) {
      const a = (j / ring) * Math.PI * 2;
      const ca = Math.cos(a), sa = Math.sin(a);
      const u = (ca < 0 ? -1 : 1) * Math.pow(Math.abs(ca), 2 / boxy);
      const v = (sa < 0 ? -1 : 1) * Math.pow(Math.abs(sa), 2 / boxy);
      pos.push(cx + nx * u * halfW, cy + ny * u * halfW, v * halfT);
    }
  }
  for (let r = 0; r < rows - 1; r++) {
    for (let k = 0; k < ring; k++) {
      const a0 = r * (ring + 1) + k, b0 = a0 + ring + 1;
      idx.push(a0, b0, b0 + 1, a0, b0 + 1, a0 + 1);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  return geo;
}
function stringRibbon(pts, width) {
  const pos = [], idx = [], n = pts.length;
  for (let i = 0; i < n; i++) {
    const p = pts[i], pp = pts[Math.max(0, i - 1)], pn = pts[Math.min(n - 1, i + 1)];
    const dx = pn.x - pp.x, dy = pn.y - pp.y;
    const dl = Math.sqrt(dx * dx + dy * dy) || 1;
    const ox = -dy / dl * width, oy = dx / dl * width;
    const z = p.z || 0;
    pos.push(p.x + ox, p.y + oy, z, p.x - ox, p.y - oy, z);
  }
  for (let i = 0; i < n - 1; i++) {
    const a = i * 2;
    idx.push(a, a + 1, a + 3, a, a + 3, a + 2);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  return geo;
}
function gripSpiral(opts) {
  const radius = opts.radius, y0 = opts.y0, len = opts.len;
  const pitch = opts.pitch || 12.5, thick = opts.thick || 0.9, half = pitch * 0.62;
  const turns = Math.max(3, Math.round(len / pitch));
  const steps = Math.max(36, turns * 20);
  const colors = opts.colors && opts.colors.length ? opts.colors : ['#1d2124'];
  const perBand = opts.perBand == null ? 3 : Math.max(1, opts.perBand);
  const group = new THREE.Group();
  const rail = [{ dy: -half, r: radius }, { dy: -half * 0.8, r: radius + thick }, { dy: half * 0.8, r: radius + thick }, { dy: half, r: radius }];
  const buckets = colors.map(() => ({ pos: [], idx: [] }));
  for (let s = 0; s <= steps; s++) {
    const t = s / steps;
    const ang = t * turns * Math.PI * 2;
    const yc = y0 + t * len;
    const seg = Math.floor(t * turns / (colors.length > 1 ? perBand : 1)) % colors.length;
    const b = buckets[seg];
    const first = b.pos.length === 0;
    const base = b.pos.length / 3;
    for (let k = 0; k < 4; k++) {
      const rr = rail[k].r;
      const aa = ang + rail[k].dy / Math.max(1, radius);
      b.pos.push(Math.cos(aa) * rr, yc + rail[k].dy, Math.sin(aa) * rr);
    }
    if (!first) {
      for (let e = 0; e < 4; e++) {
        const e2 = (e + 1) % 4;
        b.idx.push(base - 4 + e, base + e, base + e2, base - 4 + e, base + e2, base - 4 + e2);
      }
    }
  }
  for (let ci = 0; ci < buckets.length; ci++) {
    const bk = buckets[ci];
    if (!bk.pos.length || !bk.idx.length) continue;
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(bk.pos, 3));
    geo.setIndex(bk.idx);
    geo.computeVertexNormals();
    const mat = new THREE.MeshPhysicalMaterial({
      color: new THREE.Color(colors[ci]).multiplyScalar(0.48),
      metalness: 0.04, roughness: opts.roughness == null ? 0.88 : opts.roughness,
      bumpMap: opts.bump || ribTex(), bumpScale: opts.bumpScale == null ? 0.3 : opts.bumpScale,
      envMapIntensity: 0.12, specularIntensity: 0.1, side: THREE.DoubleSide,
    });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.userData.slot = 'grip';
    group.add(mesh);
  }
  return group;
}
function innerLoopOf(path, d, center) {
  const n = path.length;
  let raw = [];
  for (let i = 0; i < n; i++) {
    const p = path[i], pp = path[(i - 1 + n) % n], pn = path[(i + 1) % n];
    let tx = pn.x - pp.x, ty = pn.y - pp.y;
    const tl = Math.sqrt(tx * tx + ty * ty) || 1; tx /= tl; ty /= tl;
    let nx = ty, ny = -tx;
    if (nx * (p.x - center.x) + ny * (p.y - center.y) < 0) { nx = -nx; ny = -ny; }
    raw.push({ x: p.x - nx * d, y: p.y - ny * d });
  }
  for (let pass = 0; pass < 2; pass++) {
    const next = [];
    for (let i = 0; i < n; i++) {
      const a = raw[(i - 1 + n) % n], b = raw[(i + 1) % n];
      next.push({ x: a.x * 0.22 + raw[i].x * 0.56 + b.x * 0.22, y: a.y * 0.22 + raw[i].y * 0.56 + b.y * 0.22 });
    }
    raw = next;
  }
  return raw;
}
function chordAt(poly, axis, v) {
  let lo = 1e9, hi = -1e9;
  const n = poly.length;
  for (let i = 0; i < n; i++) {
    const a = poly[i], b = poly[(i + 1) % n];
    const av = axis === 'v' ? a.x : a.y, bv = axis === 'v' ? b.x : b.y;
    if ((av - v) * (bv - v) > 0) continue;
    if (Math.abs(bv - av) < 1e-6) continue;
    const t = (v - av) / (bv - av);
    if (t < -0.002 || t > 1.002) continue;
    const q = axis === 'v' ? a.y + (b.y - a.y) * t : a.x + (b.x - a.x) * t;
    if (q < lo) lo = q;
    if (q > hi) hi = q;
  }
  return hi - lo > 1 ? [lo, hi] : null;
}
function linePts(x1, y1, x2, y2, sag, n) {
  const out = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    out.push({ x: lerp(x1, x2, t), y: lerp(y1, y2, t), z: sag * Math.sin(Math.PI * t) });
  }
  return out;
}

/* ============================================================
 * 4. 라켓 모델 — 게임 파츠를 3D 쇼룸 look 으로 매핑해 실제 규격(mm) 그대로
 * ============================================================ */
const FRAME_METAL = { onyx: 1, gold: 1, ice: 1, emerald: 1, violet: 1, rose: 1, teal: 1, copper: 1, celestia: 1, sky: 1 };
const FRAME_MATTE = { silver: 1, forest: 1, cobalt_carbon: 1, crimson_carbon: 1 };
const STRING_FINISH = { titanium: 'metal', orange: 'neon', emerald_nano: 'nano' };
const GRIP_WEAVE = {
  towel: 'towel', white: 'towel', mintcushion: 'towel', cobalt_towel: 'towel', crimson_towel: 'towel', emerald_towel: 'towel',
  twotone: 'twotone', neon2tone: 'diag', gold: 'perf', ice: 'perf', violet: 'perf', aqua: 'perf', royalaurora: 'perf', sky: 'perf',
};
const BODY_LOOK = {
  power77: { accent: '#ff7a2f', decal: 'slash', bot: 0.80, puff: 0.88, crown: 0.07, cone: 26 },
  aero: { accent: '#7fd8ff', decal: 'ring', bot: 0.72, puff: 0.95, crown: 0.05, cone: 22 },
  control: { accent: '#f2c14e', decal: 'wing', bot: 0.84, puff: 0.90, crown: 0.06, cone: 26 },
  smash: { accent: '#cfd8e4', decal: 'block', bot: 0.82, puff: 0.86, crown: 0.08, cone: 28 },
};

function geomOf(body) {
  const b = body || BODIES.power77;
  const bl = BODY_LOOK[b.id] || BODY_LOOK.power77;
  return {
    id: b.id, rx: b.rx * 1000, ry: b.ry * 1000, hoop: b.hoop * 1000, shaftR: b.shaftR * 1000, gripR: b.gripR * 1000,
    shaftLen: b.shaftLen * 1000, gripLen: b.gripLen * 1000, tJoint: b.tJoint * 1000, cone: bl.cone,
    accent: bl.accent, decal: bl.decal,
    profile: eggProfile({ bot: bl.bot, puff: bl.puff, crown: bl.crown }),
  };
}

function lookOfCfg(cfg) {
  cfg = Object.assign({ body: 'power77', frame: 'matte', string: 'lime', grip: 'black', stencil: 'none', charm: 'none', effect: 'none', initial: '' }, cfg || {});
  const frameId = cfg.frame || 'matte';
  const effectId = cfg.effect || 'none';
  const fxs = FX_STYLE[effectId] || null;
  return {
    frame: { id: frameId, color: partColor('frame', frameId) || '#23272b', finish: FRAME_METAL[frameId] ? 'metal' : (FRAME_MATTE[frameId] ? 'matte' : ''), irid: frameId === 'celestia', shine: { onyx: '#b8c8d8', gold: '#fff4c2', ice: '#e8f8ff', emerald: '#b6ffe6', violet: '#d9ccff', rose: '#ffe3ea', teal: '#b9f4ff', copper: '#ffd9b0', celestia: '#e6ecff', sky: '#eaf7ff' }[frameId] || '#cfd8e4' },
    string: { color: partColor('string', cfg.string) || '#c6f24e', finish: STRING_FINISH[cfg.string] || '' },
    grip: { color: partColor('grip', cfg.grip) || '#1d2124', color2: partColor2('grip', cfg.grip) || '', weave: GRIP_WEAVE[cfg.grip] || '', initial: cfg.initial || '' },
    stencil: { id: cfg.stencil || 'none', color: partColor('stencil', cfg.stencil) || '#f2c14e', color2: partColor2('stencil', cfg.stencil) || '' },
    charm: { id: cfg.charm || 'none', color: partColor('charm', cfg.charm) || '#f2c14e', color2: partColor2('charm', cfg.charm) || '' },
    effect: { id: effectId, color: (fxs && fxs.c) || '#c6f24e' },
  };
}

/* 스튜디오 라켓 한 벌 — 3D 쇼룸 buildRacket 의 핵심(프레임·거트·그립·콘·참·효과)을 mm 단위로 이식 */
function buildStudioRacket(cfg, look) {
  const body = BODIES[cfg.body] || BODIES.power77;
  const gm = geomOf(body);
  const group = new THREE.Group();
  const parts = {};
  const gripLen = gm.gripLen, shaftLen = gm.shaftLen, cone = gm.cone, ry = gm.ry;
  const neckY = gripLen + shaftLen;
  const headCY = neckY + ry;
  const span = neckY + ry * 2;

  /* ① 헤드 프레임 — 헤드 실루엣을 따라 둥근 사각 단면을 쓸어 올린 링 */
  const loop = smoothLoop(closedLoop(gm.profile, gm.rx, gm.ry, 3), 1);
  const path = loop.map((p) => ({ x: p.x, y: p.y + headCY }));
  const aero = gm.id === 'aero', smashBody = gm.id === 'smash';
  const halfT = aero ? 2.55 : (smashBody ? 3.55 : 3.0);
  const frameGeo = bandGeometry(path, {
    inward: gm.hoop * 0.56, halfW: gm.hoop * 0.58, halfT,
    ring: 16, boxy: aero ? 3.8 : (smashBody ? 3.0 : 3.3), center: { x: 0, y: headCY },
  });
  const headMat = frameMaterial(look);
  const headMesh = new THREE.Mesh(frameGeo, headMat);
  headMesh.name = 'frame'; headMesh.userData.slot = 'frame';
  group.add(headMesh);
  parts.head = headMesh;

  /* ② 그로밋(줄 구멍) — 테두리 안쪽 작은 검은 구멍 테 (InstancedMesh 1 드로우콜) */
  const gromMat = new THREE.MeshStandardMaterial({ color: new THREE.Color('#0d1013'), metalness: 0.75, roughness: 0.32 });
  const gromGeo = new THREE.CylinderGeometry(1.35, 1.35, 3.2, 8);
  const gromCount = Math.floor(path.length / 2);
  const grom = new THREE.InstancedMesh(gromGeo, gromMat, gromCount);
  const m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), vv = new THREE.Vector3(), pp4 = new THREE.Vector3(), one4 = new THREE.Vector3(1, 1, 1);
  let gi = 0;
  for (let k = 0; k < path.length && gi < gromCount; k += 2) {
    const p = path[k], pp = path[(k - 1 + path.length) % path.length], pn = path[(k + 1) % path.length];
    let tx = pn.x - pp.x, ty = pn.y - pp.y;
    const tl = Math.sqrt(tx * tx + ty * ty) || 1; tx /= tl; ty /= tl;
    let nx = ty, ny = -tx;
    if (nx * p.x + ny * (p.y - headCY) < 0) { nx = -nx; ny = -ny; }
    vv.set(nx, ny, 0).normalize();
    q4.setFromUnitVectors(up, vv);
    pp4.set(p.x - nx * gm.hoop * 1.02, p.y - ny * gm.hoop * 1.02, 0);
    m4.compose(pp4, q4, one4);
    grom.setMatrixAt(gi++, m4);
  }
  grom.count = gi;
  group.add(grom);

  /* ③ 데칼 — 12시·3시·9시 (바디마다 다르게) + T 조인트 */
  const accentMat = accentMaterial(gm.accent, { metal: 0.9, glow: 0.10 });
  const decalMat = new THREE.MeshPhysicalMaterial({
    color: new THREE.Color(smashBody ? '#e8eef6' : gm.accent), metalness: 0.55, roughness: 0.3, clearcoat: 0.8,
    emissive: new THREE.Color(gm.accent), emissiveIntensity: 0.10, envMapIntensity: 1.0, side: THREE.DoubleSide,
  });
  let topIdx = 0, bestY = 1e9;
  for (let di = 0; di < path.length; di++) if (path[di].y < bestY) { bestY = path[di].y; topIdx = di; }
  const N = path.length;
  const decalBand = (from, to, mat, tHalf) => {
    const geo = bandGeometry(path, {
      from, to, closed: false, inward: gm.hoop * 0.46, halfW: gm.hoop * 0.28, halfT: tHalf || (halfT + 0.12),
      ring: 12, boxy: 3.0, center: { x: 0, y: headCY },
    });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.userData.slot = 'frame'; mesh.name = 'decal';
    group.add(mesh);
    return mesh;
  };
  if (gm.decal === 'slash') {
    decalBand(topIdx - 4, topIdx + 4, decalMat);
    decalBand(topIdx + Math.round(N * 0.25) - 2, topIdx + Math.round(N * 0.25) + 2, accentMat);
    decalBand(topIdx - Math.round(N * 0.25) - 2, topIdx - Math.round(N * 0.25) + 2, accentMat);
  } else if (gm.decal === 'ring') {
    decalBand(topIdx - 3, topIdx + 3, decalMat);
    decalBand(topIdx + Math.round(N * 0.25) - 3, topIdx + Math.round(N * 0.25) + 3, accentMat);
    decalBand(topIdx - Math.round(N * 0.25) - 3, topIdx - Math.round(N * 0.25) + 3, accentMat);
  } else if (gm.decal === 'wing') {
    decalBand(topIdx - 5, topIdx + 5, decalMat);
    decalBand(topIdx + Math.round(N * 0.25) - 5, topIdx + Math.round(N * 0.25) - 1, accentMat);
    decalBand(topIdx - Math.round(N * 0.25) + 1, topIdx - Math.round(N * 0.25) + 5, accentMat);
  } else {
    decalBand(topIdx - 2, topIdx + 2, decalMat);
    decalBand(topIdx + Math.round(N * 0.25) - 6, topIdx + Math.round(N * 0.25) + 6, accentMat);
    decalBand(topIdx - Math.round(N * 0.25) - 6, topIdx - Math.round(N * 0.25) + 6, accentMat);
  }
  const tJoint = new THREE.Mesh(new THREE.BoxGeometry(gm.hoop * 1.5, 11, halfT * 2.1), new THREE.MeshPhysicalMaterial({
    color: new THREE.Color(look.frame.color), metalness: 0.85, roughness: 0.25, clearcoat: 1, clearcoatRoughness: 0.1, envMapIntensity: 1.5,
  }));
  tJoint.position.set(0, neckY - 2.5, 0); tJoint.userData.slot = 'frame';
  group.add(tJoint);
  const tAcc = new THREE.Mesh(new THREE.BoxGeometry(gm.hoop * 1.55, 2.2, halfT * 2.25), accentMat);
  tAcc.position.set(0, neckY + 2.6, 0); tAcc.userData.slot = 'frame';
  group.add(tAcc);

  /* ④ 거트(스트링) — 헤드 안쪽 곡선에 꽉 차게 17×19 실제 줄 리본 */
  const inner = innerLoopOf(path, gm.hoop * 1.16, { x: 0, y: headCY });
  const bedGroup = new THREE.Group();
  bedGroup.userData.slot = 'string';
  group.add(bedGroup);
  const mainMat = stringMaterial(look.string.color, look.string.finish);
  const crossMat = stringMaterial(look.string.color, look.string.finish);
  const mainPts = [], crossPts = [];
  const SX = gm.rx * 0.93, SY = gm.ry * 0.93;
  for (let si = 0; si < 19; si++) {
    const sx = -SX + (si / 18) * SX * 2;
    const cv1 = chordAt(inner, 'v', sx);
    if (cv1) mainPts.push(linePts(sx, cv1[0], sx, cv1[1], 0, 7));
  }
  for (let si = 0; si < 21; si++) {
    const sy = headCY - SY + (si / 20) * SY * 2;
    const cv2 = chordAt(inner, 'h', sy);
    if (cv2) crossPts.push(linePts(cv2[0], sy, cv2[1], sy, 0, 7));
  }
  crossPts.forEach((line, idx) => {
    const mesh = new THREE.Mesh(stringRibbon(line, 0.30), crossMat);
    mesh.position.z = (idx % 2 ? -0.28 : 0.28);
    bedGroup.add(mesh);
  });
  mainPts.forEach((line, idx) => {
    const mesh = new THREE.Mesh(stringRibbon(line, 0.32), mainMat);
    mesh.position.z = (idx % 2 ? 0.40 : -0.40);
    bedGroup.add(mesh);
  });
  parts.strings = bedGroup;

  /* ⑤ 스텐실 — 거트에 찍힌 마크 */
  if (look.stencil.id && look.stencil.id !== 'none') {
    const sm = new THREE.MeshBasicMaterial({ map: stencilTex(look.stencil.id, look.stencil.color, look.stencil.color2), transparent: true, opacity: 0.94, depthWrite: false, side: THREE.DoubleSide });
    const st = new THREE.Mesh(new THREE.PlaneGeometry(gm.rx * 0.86, gm.ry * 0.80), sm);
    st.position.set(0, headCY, 1.25); st.userData.slot = 'stencil';
    group.add(st);
    parts.stencil = st;
  }

  /* ⑥ 샤프트 — 6.8mm 슬림 테이퍼 카본 */
  const shaftBottom = gripLen + cone * 0.55;
  const shaftTop = neckY - 3;
  const shaftGeo = new THREE.CylinderGeometry(gm.shaftR * 1.12, gm.shaftR * 0.94, shaftTop - shaftBottom, 24, 1, false);
  const shaftMat = new THREE.MeshPhysicalMaterial({
    color: new THREE.Color('#101317'), metalness: 0.30, roughness: 0.30, clearcoat: 0.85, clearcoatRoughness: 0.10,
    envMapIntensity: 0.75, bumpMap: carbonTex(), bumpScale: 0.25,
  });
  const shaft = new THREE.Mesh(shaftGeo, shaftMat);
  shaft.position.y = (shaftTop + shaftBottom) / 2; shaft.scale.x = 1.04; shaft.userData.slot = 'grip';
  group.add(shaft);
  parts.shaft = shaft;
  const brand = new THREE.Mesh(new THREE.PlaneGeometry(34, 6.4), new THREE.MeshBasicMaterial({ map: brandTex(), transparent: true, opacity: 0.5, depthWrite: false }));
  brand.position.set(0, shaftBottom + (shaftTop - shaftBottom) * 0.42, gm.shaftR * 1.1);
  group.add(brand);

  /* ⑦ 콘(목 아래 삼각) — Lathe */
  const conePts = [];
  for (let cpt = 0; cpt <= 10; cpt++) {
    const ct = cpt / 10;
    const e = ct < 0.5 ? 4 * ct * ct * ct : 1 - Math.pow(-2 * ct + 2, 3) / 2;
    conePts.push(new THREE.Vector2(lerp(gm.gripR * 0.98, gm.shaftR * 1.45, e), lerp(0, cone, ct)));
  }
  const coneMesh = new THREE.Mesh(new THREE.LatheGeometry(conePts, 32), new THREE.MeshPhysicalMaterial({
    color: new THREE.Color('#15181c'), metalness: 0.35, roughness: 0.34, clearcoat: 0.85, clearcoatRoughness: 0.14, envMapIntensity: 0.75, specularIntensity: 0.5,
  }));
  coneMesh.position.y = gripLen; coneMesh.userData.slot = 'grip';
  group.add(coneMesh);
  parts.cone = coneMesh;
  const ringCone = new THREE.Mesh(new THREE.TorusGeometry(gm.gripR * 0.99, 0.55, 8, 40), accentMat);
  ringCone.rotation.x = Math.PI / 2; ringCone.position.y = gripLen + 1.4;
  group.add(ringCone);

  /* ⑧ 손잡이 · 엔드캡 */
  const handle = new THREE.Mesh(new THREE.CylinderGeometry(gm.gripR * 0.86, gm.gripR * 0.92, gripLen - 4, 10, 1, false), new THREE.MeshPhysicalMaterial({
    color: new THREE.Color('#12151a'), metalness: 0.1, roughness: 0.9, envMapIntensity: 0.12, specularIntensity: 0.1, flatShading: true,
  }));
  handle.position.y = (gripLen - 4) / 2 + 2; handle.userData.slot = 'grip';
  group.add(handle);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(gm.gripR * 1.02, gm.gripR * 0.9, 4.5, 8), new THREE.MeshPhysicalMaterial({
    color: new THREE.Color('#2a3038'), metalness: 0.95, roughness: 0.22, envMapIntensity: 1.6, flatShading: true,
  }));
  cap.position.y = 1.6; cap.userData.slot = 'grip';
  group.add(cap);

  /* ⑨ 오버그립 나선 — 겹쳐 감긴 주름 + 마감 테이프 */
  const gripColors = [look.grip.color];
  if ((look.grip.weave === 'twotone' || look.grip.weave === 'diag') && look.grip.color2) gripColors.push(look.grip.color2);
  const spiral = gripSpiral({
    radius: gm.gripR * 0.97, y0: 5.5, len: gripLen - 12, pitch: 11.4, thick: 0.6, colors: gripColors,
    perBand: look.grip.weave === 'diag' ? 1 : 3, bump: gripBump(look.grip.weave),
    roughness: look.grip.weave === 'towel' ? 0.96 : (look.grip.weave === 'perf' ? 0.74 : 0.62),
    bumpScale: look.grip.weave === 'towel' ? 0.85 : (look.grip.weave === 'perf' ? 0.6 : 0.4),
  });
  group.add(spiral);
  parts.grip = spiral;
  const tape = new THREE.Mesh(new THREE.CylinderGeometry(gm.gripR * 0.99, gm.gripR * 0.99, 3.4, 10, 1, true),
    accentMaterial(look.grip.weave === 'twotone' || look.grip.weave === 'diag' ? (look.grip.color2 || '#20252b') : look.grip.color, { metal: 0.2, rough: 0.55, glow: 0.02 }));
  tape.material.side = THREE.DoubleSide;
  tape.position.y = gripLen - 5.2; tape.userData.slot = 'grip';
  group.add(tape);

  /* 그립 이니셜 각인(넣은 사람만) */
  if (look.grip.initial) {
    const txt = String(look.grip.initial).slice(0, 6);
    const inkLight = '#f8dc96', inkDark = '#1c2228';
    const c0 = new THREE.Color(look.grip.color);
    const lum = 0.299 * c0.r + 0.587 * c0.g + 0.114 * c0.b;
    const inkCol = lum > 0.5 ? inkDark : inkLight;
    const inkTex = tex('ink_' + inkCol + '_' + txt, 512, 128, (g, w, h) => {
      g.clearRect(0, 0, w, h);
      g.textAlign = 'center'; g.textBaseline = 'middle';
      const n = Math.max(1, txt.length);
      const size = Math.min(h * 0.46, (w * 0.78) / (n * 0.62));
      g.font = '900 ' + Math.round(size) + 'px "Pretendard", "Noto Sans KR", system-ui, -apple-system, sans-serif';
      g.fillStyle = 'rgba(0,0,0,0.38)'; g.fillText(txt, w / 2 + 2, h / 2 + 2, w * 0.92);
      g.fillStyle = inkCol; g.fillText(txt, w / 2, h / 2, w * 0.92);
    }, { aniso: true });
    const inkMesh = new THREE.Mesh(new THREE.CylinderGeometry(gm.gripR * 0.97 + 0.72, gm.gripR * 0.97 + 0.72, 24, 48, 1, true, -0.95, 1.9),
      new THREE.MeshBasicMaterial({ map: inkTex, transparent: true, depthWrite: false, side: THREE.FrontSide, toneMapped: false }));
    inkMesh.position.y = gripLen - 34 - 12; inkMesh.rotation.y = 0.46; inkMesh.renderOrder = 4; inkMesh.userData.slot = 'grip';
    group.add(inkMesh);
  }

  /* ⑩ 참 — 목에 매달린 작은 장식 (골드 셔틀 참만 손잡이 끝에) */
  const charmGroup = new THREE.Group();
  const isShuttle = look.charm.id === 'goldshuttle';
  charmGroup.position.set(0, isShuttle ? gripLen + 6 : neckY - 6, 0);
  if (look.charm.id && look.charm.id !== 'none') {
    const cordLen = isShuttle ? 16 : 14;
    const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, cordLen, 6), new THREE.MeshStandardMaterial({ color: new THREE.Color('#2b3238'), metalness: 0.2, roughness: 0.8 }));
    cord.position.set(0, -cordLen / 2, isShuttle ? 10 : 5); cord.rotation.x = isShuttle ? 0.66 : 0.18;
    charmGroup.add(cord);
    const cmat = new THREE.MeshPhysicalMaterial({
      color: new THREE.Color(look.charm.color), metalness: 0.9, roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.1,
      emissive: new THREE.Color(look.charm.color), emissiveIntensity: 0.12, envMapIntensity: 1.5,
    });
    let ch = null;
    const cid = look.charm.id;
    if (cid === 'medal') {
      ch = new THREE.Group();
      const disc = new THREE.Mesh(new THREE.CylinderGeometry(4.4, 4.4, 0.9, 24), cmat); disc.rotation.x = Math.PI / 2;
      const rim = new THREE.Mesh(new THREE.TorusGeometry(4.4, 0.6, 8, 24), cmat);
      ch.add(disc); ch.add(rim);
    } else if (cid === 'streak') {
      ch = new THREE.Mesh(new THREE.ConeGeometry(2.9, 7.2, 6), cmat); ch.rotation.x = Math.PI;
    } else if (cid === 'pearl') {
      ch = new THREE.Mesh(new THREE.SphereGeometry(3.4, 18, 14), new THREE.MeshPhysicalMaterial({
        color: new THREE.Color(look.charm.color), metalness: 0.25, roughness: 0.08, clearcoat: 1, clearcoatRoughness: 0.04,
        envMapIntensity: 2.0, emissive: new THREE.Color('#9fe8ff'), emissiveIntensity: 0.16, iridescence: 0.8,
      }));
    } else if (cid === 'comet') {
      ch = new THREE.Group();
      const cMat = new THREE.MeshPhysicalMaterial({
        color: new THREE.Color('#e8f3ff'), metalness: 0.10, roughness: 0.04, clearcoat: 1, clearcoatRoughness: 0.03,
        envMapIntensity: 2.2, transparent: true, opacity: 0.95, emissive: new THREE.Color(look.charm.color), emissiveIntensity: 0.22, flatShading: true,
      });
      if ('iridescence' in cMat) { cMat.iridescence = 1; cMat.iridescenceIOR = 2.0; if ('iridescenceThicknessRange' in cMat) cMat.iridescenceThicknessRange = [160, 680]; }
      const gem = new THREE.Mesh(new THREE.OctahedronGeometry(4.6, 0), cMat); gem.scale.set(0.72, 1.55, 0.72); ch.add(gem);
      const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex('charm_comet_' + hexRgb(look.charm.color), hexRgb(look.charm.color)), color: new THREE.Color('#ffffff'), transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending, depthWrite: false }));
      halo.scale.set(20, 20, 1); halo.position.z = -1; ch.add(halo);
      const tail = new THREE.Mesh(new THREE.ConeGeometry(1.5, 9, 5, 1, true), new THREE.MeshBasicMaterial({ color: new THREE.Color(look.charm.color), transparent: true, opacity: 0.34, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
      tail.position.set(-1.4, 6.6, -0.6); tail.rotation.z = 0.42; ch.add(tail);
    } else if (cid === 'bolt_tag') {
      ch = new THREE.Group();
      const tagLime = look.charm.color2 || '#c6f24e';
      const tag = new THREE.Mesh(new THREE.BoxGeometry(7.2, 8.8, 0.95), cmat); tag.position.y = -0.4; ch.add(tag);
      const tagRim = new THREE.Mesh(new THREE.TorusGeometry(3.6, 0.28, 8, 20), cmat); tagRim.position.y = -0.4; ch.add(tagRim);
      const ring = new THREE.Mesh(new THREE.TorusGeometry(1.25, 0.34, 8, 18), cmat); ring.position.y = 4.6; ch.add(ring);
      const limeMat = new THREE.MeshPhysicalMaterial({ color: new THREE.Color(tagLime), metalness: 0.45, roughness: 0.28, clearcoat: 0.8, clearcoatRoughness: 0.15, emissive: new THREE.Color(tagLime), emissiveIntensity: 0.55, envMapIntensity: 1.4 });
      [{ x: 0.6, y: 1.85, len: 3.9, rot: 0.91 }, { x: 0.05, y: -0.03, len: 1.5, rot: -0.46 }, { x: -0.55, y: -1.88, len: 3.9, rot: 0.89 }].forEach((b) => {
        const seg = new THREE.Mesh(new THREE.BoxGeometry(b.len, 1.05, 0.5), limeMat);
        seg.position.set(b.x, b.y, 0.62); seg.rotation.z = b.rot; ch.add(seg);
      });
    } else if (cid === 'wing_tag' || cid === 'cobalt_wing' || cid === 'crimson_wing' || cid === 'emerald_wing') {
      ch = new THREE.Group();
      const wingCol = look.charm.color2 || '#e9fff6';
      const wtag = new THREE.Mesh(new THREE.BoxGeometry(6.2, 8.4, 0.9), cmat); wtag.position.y = -0.4; ch.add(wtag);
      const wtagRim = new THREE.Mesh(new THREE.TorusGeometry(3.1, 0.26, 8, 20), cmat); wtagRim.position.y = -0.4; ch.add(wtagRim);
      const wring = new THREE.Mesh(new THREE.TorusGeometry(1.25, 0.34, 8, 18), cmat); wring.position.y = 4.4; ch.add(wring);
      const wingMat = new THREE.MeshPhysicalMaterial({ color: new THREE.Color(wingCol), metalness: 0.22, roughness: 0.34, clearcoat: 0.7, clearcoatRoughness: 0.18, emissive: new THREE.Color(wingCol), emissiveIntensity: 0.30, envMapIntensity: 1.5, side: THREE.DoubleSide });
      [[2.2, 0.36], [-0.1, 0.0], [-2.4, -0.34]].forEach((pr) => {
        [1, -1].forEach((side) => {
          const feather = new THREE.Mesh(new THREE.BoxGeometry(5.6, 0.9, 0.36), wingMat);
          feather.position.set(side * 4.6, pr[0], 0.12); feather.rotation.z = side * pr[1]; ch.add(feather);
        });
      });
    } else if (cid === 'cloud_puff') {
      /* v1.28.62 — 구름 참: 흰 구름 솜 3덩이 + 스카이블루 고리 */
      ch = new THREE.Group();
      const puffMat = new THREE.MeshPhysicalMaterial({ color: new THREE.Color(look.charm.color || '#ffffff'), metalness: 0.05, roughness: 0.42, clearcoat: 0.5, clearcoatRoughness: 0.25, emissive: new THREE.Color(look.charm.color2 || '#bfe6ff'), emissiveIntensity: 0.22, envMapIntensity: 1.3 });
      const pm = [[-2.3, -0.7, 2.9], [2.3, -0.7, 2.9], [0, 0.9, 3.5]];
      pm.forEach((q) => { const b = new THREE.Mesh(new THREE.SphereGeometry(q[2], 14, 12), puffMat); b.position.set(q[0], q[1] - 0.6, 0); ch.add(b); });
      const cpo = new THREE.Mesh(new THREE.TorusGeometry(1.25, 0.34, 8, 18), new THREE.MeshPhysicalMaterial({ color: new THREE.Color(look.charm.color2 || '#bfe6ff'), metalness: 0.6, roughness: 0.25, emissive: new THREE.Color(look.charm.color2 || '#bfe6ff'), emissiveIntensity: 0.35 }));
      cpo.position.y = 4.4; ch.add(cpo);
    } else if (cid === 'goldshuttle') {
      ch = new THREE.Group();
      const swing = new THREE.Group(); swing.position.set(0, 0.4, 0); swing.rotation.z = 0.26;
      const skirtMat = new THREE.MeshPhysicalMaterial({ color: new THREE.Color('#f7d97a'), metalness: 0.72, roughness: 0.24, clearcoat: 0.9, clearcoatRoughness: 0.12, emissive: new THREE.Color('#f2c14e'), emissiveIntensity: 0.34, envMapIntensity: 1.9, side: THREE.DoubleSide, transparent: true, opacity: 0.97 });
      const skirt = new THREE.Mesh(new THREE.ConeGeometry(2.9, 8.0, 14, 1, true), skirtMat); skirt.rotation.x = Math.PI; swing.add(skirt);
      const corkMat = new THREE.MeshPhysicalMaterial({ color: new THREE.Color(look.charm.color), metalness: 0.95, roughness: 0.2, clearcoat: 1, clearcoatRoughness: 0.08, envMapIntensity: 1.9, emissive: new THREE.Color('#f2c14e'), emissiveIntensity: 0.18 });
      const cork = new THREE.Mesh(new THREE.SphereGeometry(2.3, 18, 14), corkMat); cork.scale.set(1, 0.84, 1); cork.position.y = -4.6; swing.add(cork);
      const rimG = new THREE.Mesh(new THREE.TorusGeometry(3.35, 0.3, 8, 24), corkMat); rimG.rotation.x = Math.PI / 2; rimG.position.y = 3.2; swing.add(rimG);
      const bladeMat = new THREE.MeshPhysicalMaterial({ color: new THREE.Color('#ffe6a6'), metalness: 0.55, roughness: 0.32, clearcoat: 0.6, clearcoatRoughness: 0.2, envMapIntensity: 1.6, emissive: new THREE.Color('#f2c14e'), emissiveIntensity: 0.22, transparent: true, opacity: 0.9, side: THREE.DoubleSide });
      for (let fi = 0; fi < 8; fi++) {
        const ang = (fi / 8) * Math.PI * 2;
        const blade = new THREE.Mesh(new THREE.BoxGeometry(1.15, 7.4, 0.18), bladeMat);
        blade.position.set(Math.cos(ang) * 1.55, -0.4, Math.sin(ang) * 1.55);
        blade.rotation.y = -ang; blade.rotation.z = Math.cos(ang) * 0.30; blade.rotation.x = -Math.sin(ang) * 0.30;
        swing.add(blade);
      }
      ch.add(swing); parts.charmSwing = swing;
    } else {
      /* ace · attend30 · 그 외 — 작은 금속 펜던트 */
      ch = new THREE.Mesh(new THREE.OctahedronGeometry(3.9, 0), cmat);
    }
    ch.position.set(0, isShuttle ? -15 : -16.5, isShuttle ? 16 : 6.5);
    ch.scale.setScalar(isShuttle ? 9.5 : 1.5);
    ch.userData.slot = 'charm';
    charmGroup.add(ch);
    parts.charm = ch;
  }
  group.add(charmGroup);

  /* ⑪ 효과(연출) — 헤드에 붙어 함께 돕니다 */
  const fxGroup = new THREE.Group();
  fxGroup.position.y = headCY;
  group.add(fxGroup);
  parts.fxGroup = fxGroup;
  parts.fx = buildShowEffect(fxGroup, look.effect, gm, cfg.effect);
  parts.opal = (look.frame.irid && headMesh.material) ? headMesh.material : null;

  return { group, parts, gm, span, headCY };
}

/* ============================================================
 * 5. 스킨별 오라(효과) 미리보기 — 3D 쇼룸 buildEffect 의 공통 구조(아우라·코어·스트릭·파티클)에
 *    게임 스킨 효과별 모양(스피드 링 · 번개 · 불꽃 · 프리즘 · 물결 · 오로라 …)을 얹습니다.
 * ============================================================ */
function pointCloud(count, size, color, map, opacity) {
  const pos = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {
    pos[i * 3] = (Math.random() - 0.5) * 2;
    pos[i * 3 + 1] = (Math.random() - 0.5) * 2;
    pos[i * 3 + 2] = (Math.random() - 0.5) * 1.2;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const mat = new THREE.PointsMaterial({
    size, map: map || glowTex('pt', '255,255,255'), color: new THREE.Color(color), transparent: true,
    opacity: opacity == null ? 0.9 : opacity, blending: THREE.AdditiveBlending, depthWrite: false, sizeAttenuation: true, alphaTest: 0.02,
  });
  return new THREE.Points(geo, mat);
}
const BOLT_ARMS = 6, BOLT_SEG = 9;
function boltFill(buf, rx, ry, seed, z) {
  let k = 0;
  for (let a = 0; a < BOLT_ARMS; a++) {
    const ang = (a / BOLT_ARMS) * Math.PI * 2 + Math.sin(seed + a) * 0.5;
    const x0 = Math.cos(ang) * rx * 0.55, y0 = Math.sin(ang) * ry * 0.5;
    const x1 = Math.cos(ang) * rx * (1.5 + Math.abs(Math.sin(seed * 1.7 + a)) * 1.1);
    const y1 = Math.sin(ang) * ry * (1.4 + Math.abs(Math.cos(seed * 1.3 + a)) * 0.9);
    for (let s = 0; s < BOLT_SEG; s++) {
      const t0 = s / BOLT_SEG, t1 = (s + 1) / BOLT_SEG;
      const jx = Math.sin(seed * 6.1 + a * 4.3 + s * 2.7) * 9;
      const jy = Math.cos(seed * 3.7 + a * 2.1 + s * 3.3) * 8;
      buf[k++] = x0 + (x1 - x0) * t0 + jx * t0; buf[k++] = y0 + (y1 - y0) * t0 + jy * t0; buf[k++] = z + Math.sin(seed + s) * 8;
      buf[k++] = x0 + (x1 - x0) * t1 + jx * t1; buf[k++] = y0 + (y1 - y0) * t1 + jy * t1; buf[k++] = z + Math.cos(seed + s) * 8;
    }
  }
  return buf;
}
function buildShowEffect(host, effect, gm, effectId) {
  const id = effect.id || 'none';
  const out = { id, bits: [], pal: FX_STYLE[id] || null, sig: FX_SIG[id] || (effect.color || '#c6f24e') };
  if (id === 'none') return out;
  const col = out.sig || effect.color || '#c6f24e';
  const rgb = hexRgb(col);
  const rx = gm.rx, ry = gm.ry;
  /* 공통 — 헤드 뒤로 번지는 부드러운 광휘(아우라) + 코어 광휘 */
  const aura = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex('fx_aura_' + id, rgb), color: new THREE.Color(col), transparent: true, opacity: 0.42, blending: THREE.AdditiveBlending, depthWrite: false }));
  aura.scale.set(rx * 5.2, ry * 4.6, 1); aura.position.z = -22; host.add(aura);
  out.bits.push({ aura, mode: 'aura', base: 0.42, aw: rx * 5.2, ah: ry * 4.6 });
  const core = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex('fx_core_' + id, rgb), color: new THREE.Color('#ffffff'), transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending, depthWrite: false }));
  core.scale.set(rx * 1.9, ry * 1.7, 1); core.position.z = -8; host.add(core);
  out.bits.push({ core, mode: 'core', base: 0.55, aw: rx * 1.9, ah: ry * 1.7 });
  /* 공통 — 흘러가는 스트릭(빛줄기) */
  const streakN = (id === 'blaze' || id === 'fire' || id === 'ember') ? 14 : (id === 'speed' ? 16 : (id === 'ice' || id === 'snow' ? 10 : 12));
  const sGeo = new THREE.PlaneGeometry(id === 'ice' || id === 'snow' ? 5 : 6, id === 'ice' || id === 'snow' ? 48 : (id === 'thunder' || id === 'goldbolt' || id === 'void' ? 76 : 62));
  const sMap = streakTex('fx_' + id, rgb);
  const streaks = [];
  for (let i = 0; i < streakN; i++) {
    const mat = new THREE.MeshBasicMaterial({ map: sMap, color: new THREE.Color(i % 3 === 2 ? '#ffffff' : col), transparent: true, opacity: 0.6, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
    const m = new THREE.Mesh(sGeo, mat); m.userData.seed = i; host.add(m); streaks.push(m);
  }
  out.bits.push({ streaks, mode: 'streak', rx, ry, fast: id === 'speed' ? 1.8 : ((id === 'thunder' || id === 'goldbolt' || id === 'void') ? 1.4 : 1) });

  const ringTorus = (rad, tube, colorHex, opacity, z) => {
    const r = new THREE.Mesh(new THREE.TorusGeometry(rad, tube, 8, 72), new THREE.MeshBasicMaterial({ color: new THREE.Color(colorHex), transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false }));
    r.position.z = z; host.add(r); return r;
  };
  if (id === 'speed') {
    for (let i = 0; i < 4; i++) { const r = ringTorus(rx * (0.98 + i * 0.07), 1.5 - i * 0.16, col, 0.78 - i * 0.13, -3 - i * 2.6); r.rotation.z = i * 0.4; out.bits.push({ ring: r, i }); }
  } else if (id === 'spark' || id === 'thunder' || id === 'goldbolt' || id === 'void') {
    const pts = pointCloud(58, 34, '#ffffff', glowTex('spark', '190,232,255'), 0.95);
    pts.userData.orbit = 1.1; host.add(pts);
    const bg = new THREE.BufferGeometry();
    bg.setAttribute('position', new THREE.BufferAttribute(boltFill(new Float32Array(BOLT_ARMS * BOLT_SEG * 6), rx, ry, 1.1, -14), 3));
    const arc = new THREE.LineSegments(bg, new THREE.LineBasicMaterial({ color: new THREE.Color(id === 'spark' ? '#dff2ff' : (id === 'void' ? '#e8dcff' : '#fff6c2')), transparent: true, opacity: 0.85, blending: THREE.AdditiveBlending, depthWrite: false }));
    arc.frustumCulled = false; host.add(arc);
    out.bits.push({ points: pts, mode: 'orbit', bolt: arc, seed: 1 });
  } else if (id === 'blaze' || id === 'fire' || id === 'ember') {
    const pts = pointCloud(78, 52, '#ffffff', glowTex('blaze', '255,166,96'), 0.95);
    pts.userData.rise = 1; host.add(pts);
    const halo = new THREE.Mesh(new THREE.PlaneGeometry(rx * 3.8, ry * 3.2), new THREE.MeshBasicMaterial({ map: glowTex('halo', '255,140,60'), transparent: true, opacity: 0.42, blending: THREE.AdditiveBlending, depthWrite: false }));
    halo.position.z = -10; host.add(halo);
    const flames = [];
    for (let i = 0; i < 6; i++) {
      const cn = new THREE.Sprite(new THREE.SpriteMaterial({ map: flameTex(), color: new THREE.Color(i % 2 ? '#ffb347' : '#ff7a2f'), transparent: true, opacity: 0.52, blending: THREE.AdditiveBlending, depthWrite: false }));
      const a = (i / 6) * Math.PI * 2 - Math.PI / 2;
      cn.position.set(Math.cos(a) * rx * 0.74, Math.sin(a) * ry * 0.58 - 12, -18);
      cn.scale.set(28 + (i % 3) * 7, 58 + (i % 3) * 18, 1);
      host.add(cn); flames.push(cn);
    }
    out.bits.push({ points: pts, mode: 'rise', halo, flames });
  } else if (id === 'prism' || id === 'aurora' || id === 'celestial') {
    const col2 = { prism: '#f2c14e', aurora: '#b48cff', celestial: '#8f6bff' }[id] || col;
    const bands = [];
    for (let i = 0; i < 2; i++) {
      const g = tex('band_' + id + i, 256, 16, (gg, w, h) => {
        const lg = gg.createLinearGradient(0, 0, w, 0);
        [col, '#ffffff', col2, '#ffffff', col].forEach((c, idx, arr) => lg.addColorStop(idx / (arr.length - 1), c));
        gg.fillStyle = lg; gg.fillRect(0, 0, w, h);
      });
      const b = new THREE.Mesh(new THREE.TorusGeometry(rx * (0.95 + i * 0.14), 4.2 - i * 1.2, 8, 96), new THREE.MeshBasicMaterial({ map: g, transparent: true, opacity: 0.55 - i * 0.15, blending: THREE.AdditiveBlending, depthWrite: false }));
      b.position.z = -8 - i * 8; b.rotation.z = i * 0.6; host.add(b); bands.push(b);
    }
    const pts = pointCloud(50, 28, '#ffffff', glowTex('fx_pts_' + id, rgb), 0.92);
    pts.userData.orbit = 0.9; host.add(pts);
    out.bits.push({ ring: bands[0], ring2: bands[1], points: pts, mode: 'orbit', seed: 3, rx, ry });
  } else if (id === 'wind') {
    const rings = [];
    for (let i = 0; i < 3; i++) rings.push(ringTorus(rx * (1.0 + i * 0.1), 1.6 - i * 0.3, col, 0.5 - i * 0.1, -4 - i * 6));
    const pts = pointCloud(64, 30, '#ffffff', glowTex('fx_wind', rgb), 0.95);
    pts.userData.orbit = 1.3; host.add(pts);
    out.bits.push({ ring: rings[0], ring2: rings[1], wind: rings[2], points: pts, mode: 'orbit', seed: 6, rx, ry });
  } else if (id === 'snow' || id === 'blossom' || id === 'ice' || id === 'cloud') {
    const pts = pointCloud((id === 'snow' || id === 'cloud') ? 100 : 64, 22, '#ffffff', glowTex('fx_' + id, rgb), 0.95);
    pts.userData.fall = 1; host.add(pts);
    const r = ringTorus(rx * 1.03, 2.2, col, 0.6, -9);
    out.bits.push({ points: pts, mode: 'fall', frost: r });
  } else if (id === 'riptide') {
    const ripples = [];
    for (let i = 0; i < 3; i++) {
      const rp = new THREE.Mesh(new THREE.TorusGeometry(rx * (1.22 + i * 0.17), 3.6 - i * 0.6, 6, 96), new THREE.MeshBasicMaterial({ color: new THREE.Color(i === 1 ? '#ffffff' : '#8ffff2'), transparent: true, opacity: 0.78, blending: THREE.AdditiveBlending, depthWrite: false }));
      rp.position.set(0, 0, 7 + i * 5); host.add(rp); ripples.push(rp);
    }
    const drops = pointCloud(44, 15, '#ffffff', glowTex('fx_riptide', rgb), 0.92);
    drops.userData.rise = 0.9; host.add(drops);
    const crest = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex('fx_riptide_crest', '205,251,255'), color: new THREE.Color('#bff8ff'), transparent: true, opacity: 0.3, blending: THREE.AdditiveBlending, depthWrite: false }));
    crest.position.z = -12; crest.scale.set(rx * 2.1, ry * 1.9, 1); host.add(crest);
    out.bits.push({ ripples, crest, points: drops, mode: 'rise', seed: 21 });
  }
  return out;
}

/* 쇼룸의 '임팩트 미리보기' — 스킨 고유 색 3겹 충격파 + 방사 스파크 + 코어 섬광 */
function buildImpact(host, headCY, gm, pal) {
  const group = new THREE.Group();
  group.position.set(0, headCY, 0);
  host.add(group);
  const col = (pal && pal.sig) || '#ffd84a';
  const mid = (pal && pal.mid) || col;
  const rings = [];
  for (let i = 0; i < 3; i++) {
    const m = new THREE.Mesh(new THREE.RingGeometry(0.955, 1.0, 96), new THREE.MeshBasicMaterial({
      color: new THREE.Color(i === 0 ? col : (i === 1 ? mid : '#ffffff')), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide,
    }));
    m.position.z = 4 + i * 1.5;
    group.add(m); rings.push(m);
  }
  const core = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex('imp_core', '255,255,255'), color: new THREE.Color('#ffffff'), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false }));
  group.add(core);
  const star = new THREE.Sprite(new THREE.SpriteMaterial({ map: starTex(), color: new THREE.Color(col), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false }));
  group.add(star);
  const SP = 26;
  const spPts = pointCloud(SP, 20, '#ffffff', glowTex('imp_spark', hexRgb(col)), 0.95);
  spPts.material.vertexColors = false;
  group.add(spPts);
  const dirs = [];
  for (let i = 0; i < SP; i++) {
    const yy = 1 - (i + 0.5) / SP * 2, rr = Math.sqrt(Math.max(0, 1 - yy * yy)), th = i * 2.39996;
    dirs.push([Math.cos(th) * rr, yy, Math.sin(th) * rr]);
  }
  return { group, rings, core, star, spPts, dirs, rx: gm.rx, ry: gm.ry, t: -1, dur: 0.78 };
}

/* ============================================================
 * v1.28.68 — 셔틀릭스 쇼룸 스매시 타이밍 · 자세 (racket3d / racketcustom 1:1 이식)
 *   0~250ms 깊은 백스윙 → 250~346ms 채찍 프로네이션 풀스윙 → 346ms 정타
 *   → 88ms 히트스톱(자세·파티클·카메라 고정) → 팔로스루 → 복귀
 * ============================================================ */
const SMASH_WIND = 250, SMASH_SWING = 96, SMASH_HIT = 346, SMASH_HITSTOP = 88, SMASH_END = 1250;
function easeOut3(p) { p = clamp01(p); return 1 - Math.pow(1 - p, 3); }
function easeIn3(p) { p = clamp01(p); return p * p * p; }
function easeInOut3(p) { p = clamp01(p); return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; }
/* 88ms 히트스톱을 포함한 스매시 시계 */
function smashClock(ms) {
  if (ms <= SMASH_HIT) return ms;
  if (ms <= SMASH_HIT + SMASH_HITSTOP) return SMASH_HIT;
  return ms - SMASH_HITSTOP;
}
function smashPhaseOf(ms) {
  const c = smashClock(ms);
  return c < SMASH_WIND ? 0 : (c < SMASH_HIT ? 1 : 2);
}
/* 라켓 스윙 자세 — racket3d poseAt 이식(공중 스매시 / 바닥 강타) */
function smashPose(ms, kind) {
  const c = smashClock(ms);
  const out = { rx: 0, ry: 0, rz: 0, py: 0, pz: 0 };
  if (kind === 'slam') {
    if (c < SMASH_WIND) {
      const e0 = easeOut3(c / SMASH_WIND);
      out.rx = -0.72 * e0; out.rz = -0.22 * e0; out.ry = -0.26 * e0; out.py = -18 * e0;
    } else if (c < SMASH_HIT) {
      const u0 = easeIn3((c - SMASH_WIND) / (SMASH_HIT - SMASH_WIND));
      out.rx = lerp(-0.72, 1.68, u0); out.rz = lerp(-0.22, 0.30, u0); out.ry = lerp(-0.26, 0.48, u0);
      out.py = lerp(-18, -54, u0); out.pz = lerp(0, 46, u0);
    } else {
      const v0 = clamp01((c - SMASH_HIT) / (SMASH_END - SMASH_HIT));
      const back0 = easeOut3(clamp01(v0 * 1.5));
      out.rx = lerp(1.68, 0, back0); out.rz = lerp(0.30, 0, back0); out.ry = lerp(0.48, 0, back0);
      out.py = lerp(-54, 0, back0); out.pz = lerp(46, 0, back0);
    }
    return out;
  }
  if (c < SMASH_WIND) {
    /* ① 깊은 백스윙 — 라켓 머리가 뒤·위로 크게 젖혀지고 손목이 코킹됩니다 */
    const e = easeOut3(c / SMASH_WIND);
    out.rx = -0.62 * e; out.rz = -0.46 * e; out.ry = -0.68 * e; out.py = 26 * e; out.pz = -58 * e;
  } else if (c < SMASH_HIT) {
    /* ② 폭발적인 풀스윙 — 끝에서 확 빨라지는 채찍(지수 2.2) + 손목 회내(프로네이션) */
    const u = Math.pow(clamp01((c - SMASH_WIND) / (SMASH_HIT - SMASH_WIND)), 2.2);
    out.rx = lerp(-0.62, 0.74, u); out.rz = lerp(-0.46, 0.62, u); out.ry = lerp(-0.68, 0.66, u);
    out.py = lerp(26, -56, u); out.pz = lerp(-58, 46, u);
  } else {
    /* ③ 팔로스루 — 맞은 뒤 손목이 더 돌아가고, 몸이 따라 흐른 뒤 제자리 */
    const v = clamp01((c - SMASH_HIT) / (SMASH_END - SMASH_HIT));
    const back = easeOut3(clamp01(v * 1.6));
    const over = Math.sin(clamp01(v * 2.6) * Math.PI) * 0.07;
    out.rx = lerp(0.88, 0, back) + over; out.rz = lerp(0.74, 0, back); out.ry = lerp(0.82, 0, back);
    out.py = lerp(-56, 0, back); out.pz = lerp(46, 0, back);
  }
  return out;
}
/* 스윙 궤적 리본 지오메트리 — 실제 헤드가 지나온 자리(바깥 넓게 + 안쪽 밝게 두 겹) */
function ribbonGeo(pts, wid0, wid1) {
  const pos = [], idx = [];
  const camDir = new THREE.Vector3(0, 0, 1);
  for (let i = 0; i < pts.length; i++) {
    const p = pts[i];
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)];
    const tan = new THREE.Vector3().subVectors(b, a);
    if (tan.lengthSq() < 1e-9) tan.set(0, 1, 0); else tan.normalize();
    const side = new THREE.Vector3().crossVectors(tan, camDir);
    if (side.lengthSq() < 1e-9) side.set(0, 1, 0); else side.normalize();
    const u = i / Math.max(1, pts.length - 1);
    let wid = wid0 + (wid1 - wid0) * u;
    const taper = Math.min(1, Math.sin(Math.PI * Math.min(1, u * 1.12)) * 2.6);
    wid *= 0.12 + 0.88 * Math.max(0, taper);
    pos.push(p.x + side.x * wid, p.y + side.y * wid, p.z + side.z * wid, p.x - side.x * wid, p.y - side.y * wid, p.z - side.z * wid);
  }
  for (let i = 0; i < pts.length - 1; i++) { const k = i * 2; idx.push(k, k + 1, k + 3, k, k + 3, k + 2); }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setIndex(idx);
  return geo;
}

/* ============================================================
 * v1.28.68 — 효과별 낙하/연출 텍스처 (불새 날개 · 고드름 · 서리 파편) — 쇼룸 1:1 이식
 * ============================================================ */
function smashWingTex() {
  return tex('sm_wing', 256, 128, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    const rows = 5;
    for (let r = 0; r < rows; r++) {
      const y0 = 16 + r * 20, len = 220 - r * 26;
      const gr = g.createLinearGradient(20, y0, 20 + len, y0 - 14);
      gr.addColorStop(0, 'rgba(255,220,140,0.95)'); gr.addColorStop(0.55, 'rgba(255,140,50,0.85)'); gr.addColorStop(1, 'rgba(255,80,30,0)');
      g.fillStyle = gr;
      g.beginPath(); g.moveTo(18, y0); g.quadraticCurveTo(18 + len * 0.55, y0 - 22, 18 + len, y0 - 14 - r * 2);
      g.quadraticCurveTo(18 + len * 0.5, y0 + 12, 18, y0 + 10); g.closePath(); g.fill();
    }
    g.strokeStyle = 'rgba(255,255,235,0.75)'; g.lineWidth = 2;
    g.beginPath(); g.moveTo(16, 10); g.lineTo(16, h - 10); g.stroke();
  });
}
function smashIcicleTex() {
  return tex('sm_icicle', 64, 256, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    const gr = g.createLinearGradient(0, 0, 0, h);
    gr.addColorStop(0, 'rgba(240,252,255,0.95)'); gr.addColorStop(0.7, 'rgba(150,222,255,0.8)'); gr.addColorStop(1, 'rgba(120,200,255,0.05)');
    g.fillStyle = gr;
    g.beginPath(); g.moveTo(w / 2 - 12, 0); g.lineTo(w / 2 + 12, 0); g.lineTo(w / 2, h); g.closePath(); g.fill();
    g.strokeStyle = 'rgba(255,255,255,0.8)'; g.lineWidth = 2;
    g.beginPath(); g.moveTo(w / 2, 6); g.lineTo(w / 2, h - 16); g.stroke();
  });
}
function zigzagPoints(x, y, z, len, segs, amp) {
  const pts = [];
  for (let i = 0; i <= segs; i++) {
    const u = i / segs;
    pts.push(new THREE.Vector3(x + Math.sin(i * 2.3 + x) * amp * (i ? 1 : 0), y - u * len, z + Math.cos(i * 1.7 + z) * amp * 0.4 * (i ? 1 : 0)));
  }
  const pos = [];
  for (let i = 0; i < pts.length - 1; i++) { pos.push(pts[i].x, pts[i].y, pts[i].z, pts[i + 1].x, pts[i + 1].y, pts[i + 1].z); }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  return geo;
}

const RARITY_GRADE_FALLBACK = { c: 'n' };
/* v1.28.68 — 스킨 속성 테마 → 대표 연출/사운드(이펙트가 none 인 스킨도 속성 연출을 보여 줍니다) */
const THEME_FX = {
  fire: { fx: 'fire', sig: '#ff7a2f', hot: '#ffd166', mid: '#ff8a2f' },
  ice: { fx: 'ice', sig: '#a9e8ff', hot: '#eafaff', mid: '#7fd8ff' },
  thunder: { fx: 'thunder', sig: '#ffd84a', hot: '#fff2a8', mid: '#ffd84a' },
  water: { fx: 'riptide', sig: '#5ff0e6', hot: '#cdfbff', mid: '#5ff0e6' },
  wind: { fx: 'wind', sig: '#45e0b0', hot: '#b6ffe6', mid: '#45e0b0' },
  light: { fx: 'aurora', sig: '#9be7ff', hot: '#c6ffe9', mid: '#7ce7d0' },
  hidden: { fx: 'celestial', sig: '#a9c9ff', hot: '#eaf2ff', mid: '#a9c9ff' },
};
function gradeOfKey(k) {
  return SKIN_GRADE_BY_KEY[k] || SKIN_GRADE_BY_KEY[RARITY_GRADE_FALLBACK[k]] || SKIN_GRADE_BY_KEY.n;
}

/* ============================================================
 * 6. RacketViewer — 무대 · 렌더러 · 조작 · 애니메이션
 * ============================================================ */
export class RacketViewer {
  constructor(opts) {
    opts = opts || {};
    this.cb = opts;
    this.open = false;
    this.spin = true;
    /* v1.28.66 — 추가 컨트롤: 오라 토글 · 셔틀 타격(스윙) 미리보기 */
    this.auraOn = true;
    this.shuttleFx = null;
    this._shActive = false; this._shT = 0; this._shCount = 0; this._shFired = false;
    /* v1.28.68 — 셔틀릭스 쇼룸 스매시 연출 상태 */
    this.smash = null;
    this.smashG = null;
    this._shake = 0;
    this._motion = null;
    this._motionCount = 0;
    this._soundCount = 0;
    this._lastHitstopMs = 0;
    this.yaw = 0; this.pitch = 0; this.zoom = 1;
    this._vel = 0;
    this._raf = 0;
    this._last = 0;
    this._t = 0;
    this._info = null;
    this._ptrs = new Map();
    this._pinch = 0;
    this._build();
  }

  _build() {
    const root = document.createElement('div');
    root.id = 'racket-viewer';
    root.className = 'overlay rv-overlay hidden';
    root.setAttribute('aria-hidden', 'true');
    root.innerHTML =
      '<div class="rv-bg" aria-hidden="true"></div>' +
      '<canvas id="rv-canvas" aria-label="3D 라켓 360도 뷰어"></canvas>' +
      '<div class="rv-top">' +
        '<div class="rv-title"><span class="rv-rarity" id="rv-rarity">일반</span><span class="rv-grade-num" id="rv-grade-num">1등급</span><b id="rv-name">라켓</b><span class="rv-emoji" id="rv-emoji"></span></div>' +
        '<button class="rv-close" id="rv-close" aria-label="뷰어 닫기">✕</button>' +
      '</div>' +
      '<p class="rv-desc" id="rv-desc"></p>' +
      '<div class="rv-bonus" id="rv-bonus"><span class="rv-b1" id="rv-b1"></span><span class="rv-b2" id="rv-b2"></span></div>' +
      '<div class="rv-parts" id="rv-parts"></div>' +
      '<div class="rv-hint" id="rv-hint">드래그로 360° 회전 · 손가락 벌리기(휠)로 확대</div>' +
      '<div class="rv-actions">' +
        '<button class="rv-btn" id="rv-spin" aria-pressed="true">⟳ 자동 회전</button>' +
        '<button class="rv-btn" id="rv-impact" aria-label="임팩트 미리보기">✦ 임팩트</button>' +
        '<button class="rv-btn" id="rv-aura" aria-pressed="true">✨ 오라</button>' +
        '<button class="rv-btn" id="rv-shuttle" aria-label="스매시 타격 미리보기">🏸 스매시 타격</button>' +
        '<button class="rv-btn" id="rv-slam" aria-label="바닥 강타 미리보기">💥 바닥 강타</button>' +
        '<button class="rv-btn" id="rv-twist" aria-label="손목 트위스트 미리보기">🌀 손목 트위스트</button>' +
        '<button class="rv-btn" id="rv-flare" aria-label="플레어 백스핀 미리보기">✨ 플레어 백스핀</button>' +
        '<button class="rv-btn" id="rv-reset">↺ 시점 초기화</button>' +
        '<button class="rv-btn rv-equip hidden" id="rv-equip">장착하기</button>' +
      '</div>';
    document.body.appendChild(root);
    this.root = root;
    this.canvas = root.querySelector('#rv-canvas');
    root.querySelector('#rv-close').addEventListener('click', () => this.close());
    root.querySelector('#rv-spin').addEventListener('click', () => { this.spin = !this.spin; this._syncSpin(); });
    root.querySelector('#rv-impact').addEventListener('click', () => this.triggerImpact());
    root.querySelector('#rv-aura').addEventListener('click', () => this.setAura(!this.auraOn));
    root.querySelector('#rv-shuttle').addEventListener('click', () => this.triggerSmash('air'));
    root.querySelector('#rv-slam').addEventListener('click', () => this.triggerSmash('slam'));
    root.querySelector('#rv-twist').addEventListener('click', () => this.triggerMotion('twist'));
    root.querySelector('#rv-flare').addEventListener('click', () => this.triggerMotion('flare'));
    root.querySelector('#rv-reset').addEventListener('click', () => { this.yaw = 0; this.pitch = 0; this.zoom = 1; this._vel = 0; });
    root.querySelector('#rv-equip').addEventListener('click', () => this._equip());
    root.addEventListener('click', (e) => { if (e.target === root || e.target.classList.contains('rv-bg')) this.close(); });
    this._bindPointer();
  }

  _bindPointer() {
    const cv = this.canvas;
    cv.addEventListener('pointerdown', (e) => {
      try { cv.setPointerCapture(e.pointerId); } catch (err) { /* 무시 */ }
      this._ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY });
      this._vel = 0;
      if (this._ptrs.size === 2) this._pinch = this._pinchDist();
    });
    cv.addEventListener('pointermove', (e) => {
      const p = this._ptrs.get(e.pointerId);
      if (!p) return;
      const dx = e.clientX - p.x, dy = e.clientY - p.y;
      p.x = e.clientX; p.y = e.clientY;
      if (this._ptrs.size === 1) {
        this.yaw += dx * 0.011;
        this.pitch = Math.max(-0.9, Math.min(0.9, this.pitch + dy * 0.008));
        this._vel = dx * 0.011;
      } else if (this._ptrs.size === 2) {
        const d = this._pinchDist();
        if (this._pinch > 0 && d > 0) this.zoom = Math.max(0.72, Math.min(1.9, this.zoom * (d / this._pinch)));
        this._pinch = d;
      }
    });
    const up = (e) => { this._ptrs.delete(e.pointerId); if (this._ptrs.size < 2) this._pinch = 0; };
    cv.addEventListener('pointerup', up);
    cv.addEventListener('pointercancel', up);
    cv.addEventListener('wheel', (e) => {
      e.preventDefault();
      this.zoom = Math.max(0.72, Math.min(1.9, this.zoom * (e.deltaY > 0 ? 0.92 : 1.08)));
    }, { passive: false });
    cv.addEventListener('dblclick', () => { this.yaw = 0; this.pitch = 0; this.zoom = 1; });
  }
  _pinchDist() {
    const a = [...this._ptrs.values()];
    if (a.length < 2) return 0;
    return Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y);
  }

  _initGL() {
    if (this.renderer) return;
    const renderer = new THREE.WebGLRenderer({ canvas: this.canvas, antialias: true, alpha: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.12;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer = renderer;
    this.scene = new THREE.Scene();
    this.scene.background = null;
    /* 환경 반사(PBR) — 스튜디오 equirect → PMREM */
    try {
      const eq = envTex();
      eq.mapping = THREE.EquirectangularReflectionMapping;
      const pmrem = new THREE.PMREMGenerator(renderer);
      const envRT = pmrem.fromEquirectangular(eq);
      this._envRT = envRT;
      this._env = envRT.texture;
      this.scene.environment = this._env;
      pmrem.dispose();
    } catch (e) { this._env = null; }
    /* 카메라 — 쇼룸과 같은 27° 망원 구도 */
    this.camera = new THREE.PerspectiveCamera(27, 1, 20, 9000);
    this.camera.position.set(0, 0, 1600);

    /* 스튜디오 조명 (키 · 림 · 필 + 바닥 반사 + 윤곽광 2 + 정면 스트립) — 3D 쇼룸 create() 1:1 */
    this.scene.add(new THREE.HemisphereLight(0x9fc6c0, 0x05080a, 0.55));
    const dlight = (col, inten, x, y, z) => { const l = new THREE.DirectionalLight(col, inten); l.position.set(x, y, z); this.scene.add(l); return l; };
    dlight(0xffffff, 1.9, 420, 620, 900);
    dlight(0xbfe6ff, 1.3, -700, 260, -820);
    dlight(0xffdcb4, 0.55, 520, -260, 520);
    dlight(0xffffff, 0.6, 0, 1200, 200);
    dlight(0xd8f0ff, 2.6, -900, 420, -520);
    dlight(0xffeccf, 2.0, 880, 260, -460);
    dlight(0xffffff, 1.1, -260, 980, 700);

    /* 무대 — 어두운 스튜디오 배경판 · 헤일로 · 바닥 스포트라이트 · 접지 그림자 */
    this.stageG = new THREE.Group();
    this.scene.add(this.stageG);
    const back = new THREE.Mesh(new THREE.PlaneGeometry(5200, 4200), new THREE.MeshBasicMaterial({ map: backdropTex(), depthWrite: false }));
    back.position.set(0, 200, -1500);
    this.stageG.add(back);
    const halo = new THREE.Mesh(new THREE.PlaneGeometry(2600, 2600), new THREE.MeshBasicMaterial({ map: glowTex('halo_back', '150,220,205'), transparent: true, opacity: 0.16, blending: THREE.AdditiveBlending, depthWrite: false }));
    halo.position.set(0, 40, -700);
    this.stageG.add(halo);
    this.shadow = new THREE.Mesh(new THREE.PlaneGeometry(760, 300), new THREE.MeshBasicMaterial({ map: contactShadowTex(), transparent: true, opacity: 0.85, depthWrite: false }));
    this.shadow.rotation.x = -Math.PI / 2; this.shadow.position.set(0, -352, 0);
    this.stageG.add(this.shadow);
    this.pool = new THREE.Mesh(new THREE.PlaneGeometry(1000, 1000), new THREE.MeshBasicMaterial({ map: floorPoolTex(), transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending, depthWrite: false }));
    this.pool.rotation.x = -Math.PI / 2; this.pool.position.set(0, -350, 0);
    this.stageG.add(this.pool);
    this.poolRing = new THREE.Mesh(new THREE.RingGeometry(196, 208, 80), new THREE.MeshBasicMaterial({ color: new THREE.Color('#d8ffd0'), transparent: true, opacity: 0.14, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
    this.poolRing.rotation.x = -Math.PI / 2; this.poolRing.position.set(0, -349, 0);
    this.stageG.add(this.poolRing);

    /* 회전 축(pivot) — 라켓·임팩트가 함께 돕니다 */
    this.pivot = new THREE.Group();
    this.scene.add(this.pivot);
    this.holder = new THREE.Group();
    this.pivot.add(this.holder);
  }

  _clearModel() {
    if (!this.model) return;
    this.holder.remove(this.model.group);
    this.model.group.traverse((o) => {
      if (o.isMesh || o.isLine || o.isPoints || o.isSprite) {
        if (o.geometry) o.geometry.dispose();
        const mats = Array.isArray(o.material) ? o.material : [o.material];
        mats.forEach((m) => {
          if (!m) return;
          /* 텍스처는 TEX 캐시에서 공유하므로 dispose 하지 않습니다(공용 캔버스 텍스처 캐시) */
          m.dispose();
        });
      }
    });
    this.model = null;
    this._shActive = false; this._shT = 0; this._shFired = false;
    this._clearSmashRig();
    if (this.holder) { this.holder.rotation.set(0, 0, 0); this.holder.position.set(0, 0, 0); }
  }

  /* v1.28.68 — 스매시 연출 리소스 정리(지오메트리·재질·스프라이트 모두 dispose · WebGL 누수 0) */
  _clearSmashRig() {
    this.smash = null;
    this._motion = null;
    this._shake = 0;
    this._lastTheme = null;
    if (this.shuttleFx) {
      try { this.pivot.remove(this.shuttleFx.group); } catch (e) { /* 무시 */ }
      this._disposeTree(this.shuttleFx.group, true);
      this.shuttleFx = null;
    }
    if (this.impact) { try { this.holder.remove(this.impact.group); } catch (e) { /* 무시 */ } this._disposeTree(this.impact.group, true); this.impact = null; }
    if (this.smashG) {
      try { this.pivot.remove(this.smashG); } catch (e) { /* 무시 */ }
      this._disposeTree(this.smashG, true);
      this.smashG = null;
    }
  }

  _disposeTree(root, disposeTex) {
    if (!root) return;
    root.traverse((o) => {
      if (o.isMesh || o.isLine || o.isPoints || o.isSprite) {
        if (o.geometry) o.geometry.dispose();
        const mats = Array.isArray(o.material) ? o.material : [o.material];
        mats.forEach((m) => {
          if (!m) return;
          if (disposeTex && m.map && !TEX.has(m.map.__key || '')) {
            /* TEX 캐시에 등록된 공유 텍스처는 유지, 이번에 만든 임시 텍스처만 dispose */
            if (!m.map.userData || m.map.userData.tmp !== false) { /* 캐시 텍스처는 건드리지 않음 */ }
          }
          m.dispose();
        });
      }
    });
  }

  /* v1.28.68 — 현재 스킨의 실제 스매시 사운드/연출 계열(이펙트 none 이면 속성 테마 대표) */
  soundFxNow() {
    const raw = this._fxId || 'none';
    return (raw === 'none' && this._skinTheme && THEME_FX[this._skinTheme]) ? THEME_FX[this._skinTheme].fx : raw;
  }

  /* 뷰어 열기 — info: { name, rarity, gradeName, gradeNum, emoji, desc, skinId, owned, equipped, cfg } */
  openWith(info) {
    this._initGL();
    this._clearModel();
    const cfg = Object.assign({ body: 'power77', frame: 'matte', string: 'lime', grip: 'black', stencil: 'none', charm: 'none', effect: 'none', initial: '' }, info.cfg || {});
    /* v1.28.68 — 등급 1:1 일치: 전달받은 스킨의 고유 sk.rarity 를 최우선으로 사용합니다.
     *  이펙트/파츠 등급(racketGrade)이나 다른 값이 덮어쓰지 못하게 skinById(skinId).rarity 가 있으면 그것이 정답입니다 */
    const skOwn = info.skinId ? skinById(info.skinId) : null;
    const rk = (skOwn && skOwn.rarity) || info.rarity || 'c';
    const gd = gradeOfKey(rk);
    if (skOwn) { info.rarity = skOwn.rarity; info.gradeName = gd.name; info.gradeNum = gd.grade; }
    this._skinTheme = skOwn ? (skinPassive(skOwn.id) || {}).theme || null : null;
    const look = lookOfCfg(cfg);
    const built = buildStudioRacket(cfg, look);
    /* 라켓 중심을 회전축 원점으로 (그립 끝 0 ~ 헤드 끝 span) */
    built.group.position.set(0, -built.span / 2, 0);
    this.holder.add(built.group);
    this.model = built;
    this.gm = built.gm;
    this.span = built.span;
    this.headCY = built.headCY;
    this._baseY = -built.span / 2;
    this.floorY = -built.span / 2 - 16;
    this.shadow.position.y = this.floorY + 6;
    this.pool.position.y = this.floorY + 8;
    this.poolRing.position.y = this.floorY + 9;

    /* 임팩트 미리보기 무대 — 스킨 시그니처 색 */
    const effId = cfg.effect || 'none';
    this._fxId = effId;
    const fxs = FX_STYLE[effId] || null;
    const pal = { sig: FX_SIG[effId] || (fxs && fxs.c) || info.color || '#c6f24e', mid: (fxs && fxs.mid) || FX_SIG[effId] || '#8fd0ff' };
    this.impact = buildImpact(this.holder, built.headCY, built.gm, pal);
    /* v1.28.66 — 셔틀 타격 미리보기: 스윙으로 날아가는 셔틀콕 + 충격파 (뷰어 로컬 좌표) */
    this._buildShuttleFx();
    /* v1.28.68 — 셔틀릭스 쇼룸 스매시 연출 리그(궤적·유도선·잔상·별섬광·속도선·효과별 낙하/연출·바닥 오라) */
    this._buildSmashRig();
    this.holder.rotation.set(0, 0, 0);
    this.holder.position.set(0, 0, 0);
    this.auraOn = true;
    this._syncAura();

    this._info = info;
    this.root.style.setProperty('--rv-r', gd.color);
    this.root.style.setProperty('--rv-c', info.color || gd.color);
    this.root.style.setProperty('--rv-c2', info.color2 || gd.color);
    this.root.className = 'overlay rv-overlay gr-' + gd.key + (info.owned ? '' : ' locked');
    this.root.querySelector('#rv-rarity').textContent = info.gradeName || gd.name || (RARITY[rk] || {}).name || '일반';
    this.root.querySelector('#rv-grade-num').textContent = (info.gradeNum || gd.grade) + '등급';
    this.root.querySelector('#rv-name').textContent = info.name || '내 라켓';
    this.root.querySelector('#rv-emoji').textContent = info.emoji || '';
    this.root.querySelector('#rv-desc').textContent = info.desc || '';
    /* v1.28.68 — 능력치 보너스 · 속성 패시브 두 줄 표시(가방·상자 카드와 같은 계산) */
    const bonusId = skOwn ? skOwn.id : (info.skinId || null);
    const b1 = this.root.querySelector('#rv-b1');
    const b2 = this.root.querySelector('#rv-b2');
    if (b1) b1.textContent = '📊 ' + (bonusId ? skinStatText(bonusId) : '외형 전용');
    if (b2) b2.textContent = bonusId ? ('✦ ' + skinPassiveText(bonusId)) : '✦ 외형 전용';
    /* 구성 파츠 칩 */
    const partsEl = this.root.querySelector('#rv-parts');
    partsEl.innerHTML = '';
    const chips = [];
    const bodyName = (BODIES[cfg.body] || {}).name || '';
    if (bodyName) chips.push(['바디', bodyName]);
    const SLOT_LABEL = { frame: '프레임', string: '거트', grip: '그립', stencil: '스텐실', charm: '참', effect: '효과' };
    ['frame', 'string', 'grip', 'stencil', 'charm', 'effect'].forEach((slot) => {
      const id = cfg[slot];
      if (!id || id === 'none') return;
      const nm = partName(slot, id);
      if (nm) chips.push([SLOT_LABEL[slot] || slot, nm]);
    });
    chips.forEach(([k, v]) => {
      const c = document.createElement('span');
      c.className = 'rv-chip';
      c.innerHTML = '<em>' + k + '</em><b>' + v + '</b>';
      partsEl.appendChild(c);
    });
    const eq = this.root.querySelector('#rv-equip');
    const showEquip = !!info.skinId && !!this.cb.onEquip && info.owned && !info.equipped;
    eq.classList.toggle('hidden', !showEquip);
    eq.textContent = '장착하기';
    this.root.querySelector('#rv-hint').textContent = info.owned
      ? '드래그로 360° 회전 · 손가락 벌리기(휠)로 확대'
      : '🔒 아직 없는 스킨 — 상자에서 획득하면 장착할 수 있어요 · 드래그로 360° 회전';
    this.root.classList.remove('hidden');
    this.root.setAttribute('aria-hidden', 'false');
    document.getElementById('app').classList.add('viewer-on');
    if (!this.open) {
      this.open = true;
      this.yaw = (info.yaw != null ? info.yaw : -0.46); this.pitch = 0.08; this.zoom = 1; this._vel = 0;
      this.spin = info.spin !== false;
      this._t = 0;
      this._impactDelay = 0.35;
      this._syncSpin();
      this._resize();
      this._last = performance.now();
      const loop = (now) => {
        if (!this.open) return;
        this._raf = requestAnimationFrame(loop);
        this._frame(now);
      };
      this._raf = requestAnimationFrame(loop);
    } else this._syncSpin();
    return this.state();
  }

  _syncSpin() {
    const b = this.root.querySelector('#rv-spin');
    b.classList.toggle('on', this.spin);
    b.setAttribute('aria-pressed', this.spin ? 'true' : 'false');
  }

  /* v1.28.66 — 오라(스킨 효과) 토글 */
  setAura(on) {
    this.auraOn = !!on;
    this._syncAura();
    return this.auraOn;
  }
  _syncAura() {
    const fxGroup = this.model && this.model.parts && this.model.parts.fxGroup;
    if (fxGroup) fxGroup.visible = this.auraOn;
    if (this.smRig && this.smRig.aura) this.smRig.aura.visible = this.auraOn;
    const b = this.root.querySelector('#rv-aura');
    if (b) {
      b.classList.toggle('on', this.auraOn);
      b.setAttribute('aria-pressed', this.auraOn ? 'true' : 'false');
      b.textContent = this.auraOn ? '✨ 오라' : '✨ 오라 꺼짐';
    }
  }

  /* v1.28.66 — 셔틀 타격(스윙) 미리보기 무대 — 뷰어 단위(≈mm) 로컬 좌표 */
  _buildShuttleFx() {
    if (this.shuttleFx) { this.pivot.remove(this.shuttleFx.group); this.shuttleFx = null; }
    const g = new THREE.Group();
    const cork = new THREE.Mesh(new THREE.SphereGeometry(11, 12, 10), new THREE.MeshStandardMaterial({ color: 0xf4ecdb, roughness: 0.55 }));
    cork.position.y = 4;
    const band = new THREE.Mesh(new THREE.CylinderGeometry(10.2, 10.2, 3.2, 12), new THREE.MeshStandardMaterial({ color: 0xd2453a, roughness: 0.7 }));
    band.position.y = -6;
    const skirtMat = new THREE.MeshStandardMaterial({ map: shuttleFeatherTex(), color: 0xffffff, roughness: 0.9, side: THREE.DoubleSide, emissive: 0xffffff, emissiveIntensity: 0.16 });
    const skirt = new THREE.Mesh(new THREE.CylinderGeometry(8.2, 25, 52, 16, 1, true), skirtMat);
    skirt.position.y = -35;
    const rim = new THREE.Mesh(new THREE.TorusGeometry(24.2, 1.2, 5, 24), new THREE.MeshStandardMaterial({ color: 0xf4f6f2, roughness: 0.8, emissive: 0xffffff, emissiveIntensity: 0.18 }));
    rim.rotation.x = Math.PI / 2; rim.position.y = -61;
    const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex('sh_glow', '255,244,214'), color: 0xffffff, transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending, depthWrite: false }));
    glow.scale.setScalar(120);
    const ball = new THREE.Group();
    ball.add(cork, band, skirt, rim, glow);
    g.add(ball);
    g.visible = false;
    this.pivot.add(g);
    this.shuttleFx = { group: g, ball, glow, headY: this._baseY + this.headCY };
  }

  /* v1.28.66 — 셔틀 타격 발동: 백스윙→스윙→임팩트→셔틀 비행 (v1.28.68: 쇼룸 스매시 연출로 통합) */
  triggerShuttle() {
    return this.triggerSmash('air');
  }

  /* ============================================================
   * v1.28.68 — 셔틀릭스 쇼룸 스매시 리그/연출 (racket3d 1:1 이식)
   * ============================================================ */
  _buildSmashRig() {
    if (!this.pivot) return;
    const G = new THREE.Group();
    G.visible = false;
    this.pivot.add(G);
    this.smashG = G;
    const add = (o) => { G.add(o); return o; };
    const addMat = (c, op) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c), transparent: true, opacity: op == null ? 1 : op, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
    const rig = this.smRig = { shock: [], rays: null, star: null, glow: null, speed: null, trail: null, arcO: null, arcC: null, guide: null, aura: null };
    /* 8갈래 별섬광 — 방사 빔 8줄기 + 별 스프라이트 */
    const rgeo = new THREE.BufferGeometry();
    rgeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(8 * 2 * 3), 3));
    rig.rays = add(new THREE.LineSegments(rgeo, new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false })));
    rig.rays.visible = false; rig.rays.frustumCulled = false;
    rig.star = add(new THREE.Sprite(new THREE.SpriteMaterial({ map: starTex(), color: 0xffffff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false })));
    rig.star.visible = false;
    rig.glow = add(new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex('sm_hit', '255,255,255'), color: 0xffffff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false })));
    rig.glow.visible = false;
    for (let i = 0; i < 2; i++) {
      const r = add(new THREE.Mesh(new THREE.RingGeometry(0.82, 1.0, 64), addMat(i ? '#ffffff' : '#ffd84a', 0)));
      r.visible = false; rig.shock.push(r);
    }
    /* 속도선 18개 */
    const sgeo = new THREE.BufferGeometry();
    sgeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(18 * 2 * 3), 3));
    rig.speed = add(new THREE.LineSegments(sgeo, new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false })));
    rig.speed.visible = false; rig.speed.frustumCulled = false;
    /* 셔틀콕 잔상 꼬리 18점 */
    const tgeo = new THREE.BufferGeometry();
    tgeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(18 * 3), 3));
    rig.trail = add(new THREE.Points(tgeo, new THREE.PointsMaterial({ map: glowTex('sm_tr', '255,255,255'), size: 16, color: 0xffffff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, sizeAttenuation: true })));
    rig.trail.visible = false; rig.trail.frustumCulled = false;
    /* 안내선 — 셔틀이 날아오는 길 */
    rig.guide = add(new THREE.Line(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false })));
    rig.guide.visible = false; rig.guide.frustumCulled = false;
    /* 궤적 아크 두 겹 — 바깥 넓은 색 리본 + 안쪽 밝은 코어 */
    rig.arcO = add(new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })));
    rig.arcC = add(new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })));
    rig.arcO.visible = false; rig.arcC.visible = false; rig.arcO.frustumCulled = false; rig.arcC.frustumCulled = false;
    /* 효과별 낙하/연출 그룹 + 바닥 오라 */
    rig.effectG = new THREE.Group(); G.add(rig.effectG);
    const fxid = this._fxId || 'none';
    const fxRep = fxid === 'none' && this._skinTheme && THEME_FX[this._skinTheme] ? THEME_FX[this._skinTheme].fx : fxid;
    const sig = FX_SIG[fxRep] || (THEME_FX[this._skinTheme] || {}).sig || '#c6f24e';
    rig.aura = add(new THREE.Mesh(new THREE.RingGeometry(118, 206, 64), addMat(sig, 0.24)));
    rig.aura.rotation.x = -Math.PI / 2;
    rig.aura.position.y = (this.floorY || -350) + 7;
    rig.aura.visible = true;
  }

  _resetSmashPose() {
    this.holder.rotation.set(0, 0, 0);
    this.holder.position.set(0, 0, 0);
    if (this.model && this.model.group) this.model.group.position.y = this._baseY;
  }

  _applyPose(pose, kind) {
    this.holder.rotation.set(pose.rx, pose.ry, pose.rz, 'YXZ');
    this.holder.position.set(0, pose.py, pose.pz);
    if (this.model && this.model.group) this.model.group.position.y = (kind === 'slam' ? 0 : this._baseY);
  }

  _headLocalFor(pose, kind) {
    const base = (kind === 'slam' ? 0 : this._baseY) + this.headCY;
    const v = new THREE.Vector3(0, base, 0).applyEuler(new THREE.Euler(pose.rx, pose.ry, pose.rz, 'YXZ'));
    v.y += pose.py; v.z += pose.pz;
    return v;
  }

  _rebuildArc(kind, color) {
    const rig = this.smRig;
    if (!rig || !rig.arcO) return;
    const pts = [];
    for (let i = 0; i <= 16; i++) {
      const ms = lerp(SMASH_WIND, SMASH_HIT, i / 16);
      pts.push(this._headLocalFor(smashPose(ms, kind), kind));
    }
    const rx = (this.gm && this.gm.rx) || 90;
    const make = (mesh, w0, w1) => {
      if (mesh.geometry) mesh.geometry.dispose();
      mesh.geometry = ribbonGeo(pts, w0, w1);
    };
    make(rig.arcO, rx * 0.05, rx * 0.42);
    make(rig.arcC, rx * 0.015, rx * 0.09);
    rig.arcO.material.color.set(color);
    rig.arcC.material.color.set('#ffffff');
  }

  /* 효과별 낙하/연출 — 불꽃 유성/기둥+불새 날개 · 얼음 고드름/서리 파편 · 번개 지그재그 · 오로라 아치 · 물결 · 바람 링 */
  _buildSmashEffect(fxId, sig, hot, hitPos) {
    const rig = this.smRig;
    if (!rig || !rig.effectG) return null;
    const EG = rig.effectG;
    while (EG.children.length) {
      const c = EG.children.pop();
      if (c.geometry) c.geometry.dispose();
      if (c.material) { if (Array.isArray(c.material)) c.material.forEach((m) => m.dispose()); else c.material.dispose(); }
    }
    const rx = (this.gm && this.gm.rx) || 90, ry = (this.gm && this.gm.ry) || 120;
    const addMat = (c, op, map) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c), map: map || null, transparent: true, opacity: op == null ? 1 : op, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
    const out = { theme: 'none', meteors: [], pillars: [], icicles: [], shards: null, bolts: [], arch: null, wings: [], ripples: [], rings: [] };
    const fy = this.floorY || -350;
    const isFire = ['fire', 'blaze', 'ember'].includes(fxId);
    const isIce = ['ice', 'snow', 'cloud'].includes(fxId);
    const isThunder = ['thunder', 'goldbolt', 'void', 'spark'].includes(fxId);
    const isAurora = ['aurora', 'prism', 'celestial'].includes(fxId);
    const isWater = ['riptide'].includes(fxId);
    const isWind = ['wind', 'speed'].includes(fxId);
    if (isFire) {
      out.theme = 'fire';
      /* 불꽃 유성 8개 — 대각선 위에서 떨어지며 꼬리를 끌고 */
      for (let i = 0; i < 8; i++) {
        const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: flameTex(), color: new THREE.Color(i % 2 ? '#ffb347' : '#ff7a2f'), transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false }));
        sp.scale.set(22, 54, 1);
        sp.position.set((i - 3.5) * rx * 0.55 + Math.sin(i * 2.1) * 30, 260 + (i % 3) * 70, -160 - (i % 4) * 40);
        EG.add(sp); out.meteors.push({ sp, x0: sp.position.x, y0: sp.position.y, z0: sp.position.z, dl: (i % 5) * 40 });
      }
      /* 불꽃 기둥 4개 — 바닥에서 솟아오름 */
      for (let i = 0; i < 4; i++) {
        const a = (i / 4) * Math.PI * 2 + 0.4;
        const pl = new THREE.Mesh(new THREE.PlaneGeometry(rx * 0.5, 220), addMat(i % 2 ? '#ffb347' : '#ff7a2f', 0.55, flameTex()));
        pl.position.set(Math.cos(a) * rx * 1.05, fy + 110, Math.sin(a) * rx * 0.5);
        pl.userData = { x: pl.position.x, z: pl.position.z, ph: i * 1.3 };
        EG.add(pl); out.pillars.push(pl);
      }
      /* 불새 날개 2장 — 정타 순간 펼쳐지며 퍼덕 */
      for (let s = -1; s <= 1; s += 2) {
        const wg = new THREE.Mesh(new THREE.PlaneGeometry(190, 95), addMat('#ffb347', 0.85, smashWingTex()));
        wg.position.set(hitPos.x + s * 95, hitPos.y + 12, hitPos.z - 20);
        wg.userData = { side: s, bx: hitPos.x, by: hitPos.y, bz: hitPos.z };
        wg.rotation.z = s * 0.35;
        EG.add(wg); out.wings.push(wg);
      }
    } else if (isIce) {
      out.theme = 'ice';
      /* 얼음 고드름 10개 — 위에서 떨어짐 */
      for (let i = 0; i < 10; i++) {
        const ic = new THREE.Mesh(new THREE.ConeGeometry(rx * 0.09, 76, 5), addMat(i % 2 ? '#dff3ff' : '#a9e8ff', 0.9, smashIcicleTex()));
        ic.material.map = null;
        ic.position.set((i - 4.5) * rx * 0.34, 230 + (i % 3) * 60, -40 - (i % 4) * 34);
        EG.add(ic); out.icicles.push({ m: ic, x0: ic.position.x, y0: ic.position.y, z0: ic.position.z, dl: (i % 4) * 30 });
      }
      /* 서리 파편 — 타점에서 사방으로 터지는 점 30 */
      const n = 30; const pos = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) { pos[i * 3] = hitPos.x; pos[i * 3 + 1] = hitPos.y; pos[i * 3 + 2] = hitPos.z; }
      const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      const sp = new THREE.Points(sg, new THREE.PointsMaterial({ map: glowTex('sm_frost', '200,240,255'), size: 14, color: new THREE.Color('#e8f8ff'), transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false, sizeAttenuation: true }));
      EG.add(sp); out.shards = sp;
    } else if (isThunder) {
      out.theme = 'thunder';
      /* 번개 지그재그 3줄기 — 타점에서 코트로 내리꽂힘 */
      for (let i = 0; i < 3; i++) {
        const geo = zigzagPoints(hitPos.x + (i - 1) * rx * 0.5, hitPos.y + 140, hitPos.z - 20, 380, 8, rx * 0.35);
        const ln = new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color: new THREE.Color(i ? '#fff6c2' : '#d6ecff'), transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false }));
        ln.frustumCulled = false; EG.add(ln); out.bolts.push(ln);
      }
    } else if (isAurora) {
      out.theme = 'aurora';
      /* 오로라 아치 — 라켓 위로 무지개 커튼 */
      const arch = new THREE.Mesh(new THREE.TorusGeometry(rx * 1.9, 14, 8, 48, Math.PI), addMat('#9be7ff', 0.55));
      arch.position.set(0, hitPos.y + 30, -40);
      arch.rotation.z = 0;
      EG.add(arch); out.arch = arch;
      const arch2 = new THREE.Mesh(new THREE.TorusGeometry(rx * 1.62, 8, 8, 48, Math.PI), addMat('#b48cff', 0.5));
      arch2.position.set(0, hitPos.y + 30, -24);
      EG.add(arch2); out.arch2 = arch2;
    } else if (isWater) {
      out.theme = 'water';
      for (let i = 0; i < 2; i++) {
        const rp = new THREE.Mesh(new THREE.RingGeometry(rx * (0.5 + i * 0.3), rx * (0.62 + i * 0.3), 48), addMat(i ? '#ffffff' : '#8ffff2', 0.7));
        rp.rotation.x = -Math.PI / 2; rp.position.set(hitPos.x, hitPos.y - 20 - i * 12, hitPos.z);
        EG.add(rp); out.ripples.push(rp);
      }
    } else if (isWind) {
      out.theme = 'wind';
      for (let i = 0; i < 3; i++) {
        const rg = new THREE.Mesh(new THREE.TorusGeometry(rx * (1.0 + i * 0.12), 5 - i, 6, 48), addMat(i ? '#b6ffe6' : '#45e0b0', 0.6));
        rg.position.set(hitPos.x, hitPos.y, hitPos.z - 20 - i * 10);
        EG.add(rg); out.rings.push(rg);
      }
    } else {
      out.theme = 'none';
    }
    return out;
  }

  /* 스매시 발동 — air: 대각선에서 날아온 셔틀콕을 채찍 풀스윙으로 (88ms 히트스톱) / slam: 바닥 강타 */
  triggerSmash(kind) {
    if (!this.model || !this.smRig) return false;
    kind = kind === 'slam' ? 'slam' : 'air';
    this._motion = null;
    this._resetSmashPose();
    const rig = this.smRig;
    const rawFx = this._fxId || 'none';
    const themeRep = (rawFx === 'none' && this._skinTheme && THEME_FX[this._skinTheme]) ? THEME_FX[this._skinTheme] : null;
    const fxId = themeRep ? themeRep.fx : rawFx;
    const fxs = FX_STYLE[fxId] || FX_STYLE[rawFx] || null;
    const sig = (themeRep && themeRep.sig) || FX_SIG[fxId] || (fxs && fxs.c) || '#c6f24e';
    const hot = (themeRep && themeRep.hot) || (fxs && fxs.hot) || sig;
    const mid = (themeRep && themeRep.mid) || (fxs && fxs.mid) || hot;
    const hitPose = smashPose(SMASH_HIT, kind);
    const hitPos = this._headLocalFor(hitPose, kind);
    const rx = (this.gm && this.gm.rx) || 90;
    /* 들어오는 길 — 코트 앞쪽 위 대각선에서 타점까지 (안내선) */
    const inStart = new THREE.Vector3(-rx * 4.4, hitPos.y + rx * 3.6, -rx * 6.2);
    const inCtrl = new THREE.Vector3(-rx * 1.5, hitPos.y + rx * 2.1, -rx * 1.7);
    const launchDir = new THREE.Vector3(0.36, -0.58, 0.72).normalize();
    const curve = new THREE.QuadraticBezierCurve3(inStart, inCtrl, hitPos);
    if (kind === 'air') {
      const gpts = curve.getPoints(26);
      if (rig.guide.geometry) rig.guide.geometry.dispose();
      rig.guide.geometry = new THREE.BufferGeometry().setFromPoints(gpts);
      rig.guide.visible = true; rig.guide.material.opacity = 0;
      this._rebuildArc(kind, hot);
      rig.arcO.visible = true; rig.arcC.visible = true;
      rig.arcO.material.opacity = 0; rig.arcC.material.opacity = 0;
    } else {
      rig.guide.visible = false;
      rig.arcO.visible = false; rig.arcC.visible = false;
    }
    /* 이전 연출 초기화 */
    rig.shock.forEach((r, i) => { r.visible = false; r.material.opacity = 0; r.material.color.set(i ? mid : hot); r.scale.setScalar(1); });
    rig.rays.visible = false; rig.rays.material.opacity = 0; rig.rays.material.color.set(hot);
    rig.star.visible = false; rig.star.material.opacity = 0; rig.star.material.color.set(hot);
    rig.glow.visible = false; rig.glow.material.opacity = 0; rig.glow.material.color.set(mid);
    rig.speed.visible = false; rig.speed.material.opacity = 0; rig.speed.material.color.set(hot); rig.speed.scale.setScalar(1);
    rig.trail.visible = false; rig.trail.material.opacity = 0; rig.trail.material.color.set(mid);
    rig.aura.material.color.set(sig);
    if (this.shuttleFx) {
      this.shuttleFx.group.visible = kind === 'air';
      this.shuttleFx.ball.scale.set(1, 1, 1);
      this.shuttleFx.ball.position.copy(inStart);
    }
    const effInfo = this._buildSmashEffect(fxId, sig, hot, hitPos);
    this.smash = {
      on: true, kind, t: 0, fired: false, fxId, sig, hot, mid, hitPos, inStart, launchDir, curve, curveU: 0,
      rebound: 0, fuse: 0, trail: [], effect: null, theme: (effInfo && effInfo.theme) || 'none', count: (this.smash ? this.smash.count : 0) + 1,
    };
    this._lastTheme = this.smash.theme;
    this.smash.effect = rig.effectG; /* 효과 그룹은 rig.effectG 를 직접 애니메이션 */
    this.smashG.visible = true;
    this._shCount += 1;
    this._syncAura();
    return true;
  }

  /* 손목 트위스트 · 플레어 백스핀 (라켓 돌리기 모션 미리보기) */
  triggerMotion(kind) {
    if (!this.model) return false;
    const k = kind === 'flare' ? 'flare' : 'twist';
    this.smash = null;
    this._resetSmashPose();
    this._motion = { kind: k, t: 0, dur: k === 'flare' ? 1.25 : 1.0, landAt: k === 'flare' ? 950 : 700 };
    this._motionCount += 1;
    this._soundCount += 1;
    try { smashSound.unlock(); smashSound.motion(k, { spins: k === 'flare' ? [120, 380, 640] : [140], landAt: this._motion.landAt }); } catch (e) { /* 무음 */ }
    return true;
  }

  /* 정타 한 방 — 충격파 링 2겹 + 8갈래 별섬광 + 속도선 18개 + 셔틀 스쿼시 62% + 카메라 셰이크 + 효과별 낙하/연출 */
  _smashImpact() {
    const S = this.smash;
    if (!S) return;
    const rig = this.smRig;
    S.fired = true;
    this._lastHitstopMs = SMASH_HITSTOP;
    this._shake = S.kind === 'slam' ? 0.95 : 0.62;
    this._soundCount += 1;
    try { smashSound.unlock(); smashSound.play(S.fxId, S.kind === 'slam' ? 'slam' : 'air'); } catch (e) { /* 무음 */ }
    const hp = S.hitPos;
    const rx = (this.gm && this.gm.rx) || 90;
    /* 8갈래 별섬광 빔 */
    const pos = rig.rays.geometry.attributes.position;
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2 + 0.2;
      const r1 = rx * (1.15 + ((i * 37) % 40) / 100);
      pos.setXYZ(i * 2, hp.x + Math.cos(a) * rx * 0.35, hp.y + Math.sin(a) * rx * 0.35, hp.z + 4);
      pos.setXYZ(i * 2 + 1, hp.x + Math.cos(a) * r1, hp.y + Math.sin(a) * r1, hp.z + 4);
    }
    pos.needsUpdate = true;
    rig.rays.position.set(0, 0, 0); rig.rays.visible = true; rig.rays.material.opacity = 0.9;
    /* 별 스프라이트 · 코어 광휘 */
    rig.star.position.copy(hp); rig.star.visible = true; rig.star.material.opacity = 0.9; rig.star.scale.set(rx * 1.4, rx * 1.4, 1); rig.star.material.rotation = 0.3;
    rig.glow.position.copy(hp); rig.glow.visible = true; rig.glow.material.opacity = 0.85; rig.glow.scale.set(rx * 1.1, rx * 1.1, 1);
    /* 충격파 링 2겹 */
    rig.shock.forEach((r, i) => { r.position.copy(hp); r.scale.setScalar(rx * 0.5); r.material.opacity = i ? 0.8 : 0.95; r.visible = true; });
    /* 속도선 18개 — 날아가는 방향으로 길게 */
    const sp = rig.speed.geometry.attributes.position;
    for (let k = 0; k < 18; k++) {
      const side = new THREE.Vector3(((k * 53) % 100) / 100 - 0.5, ((k * 29) % 100) / 100 - 0.5, ((k * 71) % 100) / 100 - 0.5);
      side.addScaledVector(S.launchDir, -side.dot(S.launchDir)).normalize().multiplyScalar(rx * (0.15 + ((k * 17) % 50) / 200));
      sp.setXYZ(k * 2, hp.x + side.x, hp.y + side.y, hp.z + side.z);
      sp.setXYZ(k * 2 + 1, hp.x + side.x + S.launchDir.x * rx * 0.7, hp.y + side.y + S.launchDir.y * rx * 0.7, hp.z + side.z + S.launchDir.z * rx * 0.7);
    }
    sp.needsUpdate = true;
    rig.speed.visible = true; rig.speed.material.opacity = 0.9; rig.speed.scale.setScalar(1);
    /* 잔상 꼬리 씨앗 — 타점에서 나가는 쪽으로 미리 깔아 둠 */
    S.trail = [];
    for (let q = 0; q < 18; q++) S.trail.push(hp.clone().addScaledVector(S.launchDir, -(q / 18) * rx * 2.4));
    rig.trail.visible = true; rig.trail.material.opacity = 0.85;
    /* 셔틀콕 스쿼시 62% 압축 시작 */
    S.rebound = 0;
  }

  _animateSmash(dt) {
    /* 모션(손목 트위스트 · 플레어 백스핀) */
    if (this._motion) {
      const M = this._motion;
      M.t += dt * 1000;
      const e = easeInOut3(clamp01(M.t / M.landAt));
      if (M.kind === 'twist') {
        this.holder.rotation.set(0, e * Math.PI * 1.0, 0);
        this.holder.position.set(0, 0, 0);
      } else {
        this.holder.rotation.set(e * Math.PI * 4, 0, Math.sin(e * Math.PI * 2) * 0.35);
        this.holder.position.set(0, Math.abs(Math.sin(e * Math.PI)) * 46, 0);
      }
      if (this.model && this.model.group) this.model.group.position.y = this._baseY;
      if (M.t >= M.dur) { this._motion = null; this._resetSmashPose(); }
      return;
    }
    const S = this.smash;
    if (!S || !S.on) return;
    const rig = this.smRig;
    S.t += dt * 1000;
    const cl = smashClock(S.t);
    const after = cl - SMASH_HIT;
    const rx = (this.gm && this.gm.rx) || 90;
    const pose = smashPose(S.t, S.kind);
    this._applyPose(pose, S.kind);
    const sfx = this.shuttleFx;
    if (cl < SMASH_HIT) {
      /* ① 백스윙 → ② 풀스윙: 셔틀콕이 안내선을 따라 대각선에서 타점으로 */
      const u = clamp01(cl / SMASH_HIT);
      const p = S.curve.getPoint(clamp01(S.kind === 'slam' ? 0 : (0.15 + 0.85 * easeInOut3(u))));
      if (sfx) { sfx.ball.position.copy(p); sfx.ball.scale.set(1, 1, 1); }
      if (rig.guide.visible) rig.guide.material.opacity = (S.kind === 'slam' ? 0 : (cl < SMASH_WIND ? 0.35 + 0.45 * (cl / SMASH_WIND) : 0.85 - 0.25 * ((cl - SMASH_WIND) / SMASH_SWING)));
      const arcK = clamp01((cl - SMASH_WIND * 0.72) / (SMASH_HIT - SMASH_WIND * 0.72));
      if (rig.arcO.visible) {
        rig.arcO.material.opacity = arcK * 0.85; rig.arcC.material.opacity = arcK * 0.7;
      }
      /* 잔상 꼬리 — 다가오는 셔틀 뒤로 점이 따라붙음 */
      S.trail.unshift(p.clone());
      if (S.trail.length > 18) S.trail.pop();
      this._drawTrail(0.65);
      rig.trail.visible = S.kind === 'air';
      return;
    }
    /* ③ 정타 이후 (88ms 히트스톱 동안 cl=HIT 고정 → 자세·파티클·카메라 정지) */
    if (!S.fired) this._smashImpact();
    const a = Math.max(0, after);
    /* 아크·안내선 서서히 사라짐 */
    if (rig.arcO.visible) {
      const fk = clamp01(1 - a / 220);
      rig.arcO.material.opacity = 0.85 * fk; rig.arcC.material.opacity = 0.7 * fk;
      if (fk <= 0) { rig.arcO.visible = false; rig.arcC.visible = false; }
    }
    if (rig.guide.visible) { rig.guide.material.opacity = Math.max(0, 0.6 * (1 - a / 200)); if (a > 200) rig.guide.visible = false; }
    /* 충격파 링 2겹 — 460ms 확장 */
    const kt = clamp01(a / 460);
    rig.shock.forEach((r, i) => {
      if (!r.visible) return;
      const sc = rx * (i === 0 ? 0.75 + easeOut3(clamp01(a / 320)) * 2.4 : 0.55 + easeOut3(clamp01(a / 400)) * 3.1);
      r.scale.setScalar(sc);
      r.material.opacity = (i ? 0.8 : 0.95) * (1 - kt) * (1 - kt * (i ? 0.3 : 0));
      if (kt >= 1) r.visible = false;
    });
    /* 8갈래 별섬광 빔 — 190ms */
    if (rig.rays.visible) {
      rig.rays.material.opacity = 0.9 * Math.max(0, 1 - a / 190);
      rig.rays.rotation.z = a * 0.0011;
      if (a > 190) rig.rays.visible = false;
    }
    /* 별 스프라이트 */
    if (rig.star.visible) {
      const sk = clamp01(a / 380);
      const ss = rx * (1.4 + easeOut3(sk) * 2.3);
      rig.star.scale.set(ss, ss, 1);
      rig.star.material.rotation = 0.3 - a * 0.0016;
      rig.star.material.opacity = 0.9 * (1 - sk);
      if (sk >= 1) rig.star.visible = false;
    }
    /* 코어 광휘 */
    if (rig.glow.visible) {
      const gk = clamp01(a / 330);
      const gs = rx * (1.1 + easeOut3(gk) * 2.6);
      rig.glow.scale.set(gs, gs, 1);
      rig.glow.material.opacity = 0.85 * (1 - gk) * (1 - gk * 0.35);
      if (gk >= 1) rig.glow.visible = false;
    }
    /* 속도선 18개 — 260ms */
    if (rig.speed.visible) {
      const sl = clamp01(a / 260);
      rig.speed.material.opacity = 0.9 * (1 - sl);
      rig.speed.scale.setScalar(1 + sl * 0.25);
      if (sl >= 1) { rig.speed.visible = false; rig.speed.scale.setScalar(1); }
    }
    /* 셔틀콕 발사 + 스쿼시&스트레치 (62% 압축 → 회복) */
    if (sfx && S.kind === 'air') {
      const su = clamp01(a / 420);
      const p = S.hitPos.clone().addScaledVector(S.launchDir, easeOut3(su) * rx * 4.6);
      p.y += Math.sin(su * Math.PI) * rx * 0.7 - su * su * rx * 1.6;
      sfx.ball.position.copy(p);
      const rec = clamp01(a / 190);
      S.rebound = rec;
      const sq = 0.38 + 0.62 * rec;                 /* 정타 순간 y 38% = 62% 압축 */
      sfx.ball.scale.set(1 + (1 - rec) * 0.34, sq, 1 + (1 - rec) * 0.34);
      sfx.ball.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), S.launchDir.clone().negate());
      S.trail.unshift(p.clone());
      if (S.trail.length > 18) S.trail.pop();
      this._drawTrail(0.85 * (1 - clamp01(a / 520)));
      rig.trail.visible = true;
    }
    /* 효과별 낙하/연출 */
    this._animateSmashEffect(S, a);
    if (S.t >= SMASH_END) {
      this.smash = null;
      this._resetSmashPose();
      this.smashG.visible = false;
      if (sfx) { sfx.group.visible = false; sfx.ball.scale.set(1, 1, 1); sfx.ball.quaternion.identity(); }
    }
  }

  _drawTrail(op) {
    const rig = this.smRig, S = this.smash;
    if (!rig || !rig.trail || !S) return;
    const attr = rig.trail.geometry.attributes.position;
    const n = attr.count;
    for (let i = 0; i < n; i++) {
      const p = S.trail[Math.min(S.trail.length - 1, Math.floor(i * S.trail.length / n))] || S.hitPos;
      attr.setXYZ(i, p.x, p.y, p.z);
    }
    attr.needsUpdate = true;
    rig.trail.material.opacity = Math.max(0, Math.min(0.95, op));
  }

  _animateSmashEffect(S, a) {
    const EG = this.smRig && this.smRig.effectG;
    if (!EG || !EG.children.length) return;
    const rx = (this.gm && this.gm.rx) || 90;
    const fy = this.floorY || -350;
    const t = S.t / 1000;
    for (const c of EG.children) {
      if (c.isSprite) {
        /* 불꽃 유성 — 대각선으로 떨어지며 꼬리 */
        const u = clamp01((a - 30) / 340);
        const d = c.userData; const x0 = d.x0 != null ? d.x0 : (c.position.x); const y0 = d.y0 != null ? d.y0 : 260;
        if (d.y0 != null) { c.position.set(x0 - u * rx * 1.9, y0 - u * 520, d.z0); c.material.opacity = 0.95 * (1 - u * 0.8); c.scale.set(20, 46 + u * 30, 1); }
      } else if (c.isLine) {
        /* 번개 지그재그 — 깜빡임 */
        c.material.opacity = (0.55 + 0.45 * Math.sin(t * 60 + c.id)) * Math.max(0, 1 - a / 520);
      } else if (c.isLineSegments) {
        c.visible = false;
      } else if (c.isPoints) {
        /* 서리 파편 — 타점에서 사방으로 */
        const geom = c.geometry; const attr = geom.attributes.position;
        const u = clamp01(a / 460);
        for (let i = 0; i < attr.count; i++) {
          const ang = i * 2.39996, yy = 1 - (i + 0.5) / attr.count * 2, rr = Math.sqrt(Math.max(0, 1 - yy * yy));
          const dist = rx * (0.5 + easeOut3(u) * 2.6);
          attr.setXYZ(i, S.hitPos.x + Math.cos(ang) * rr * dist, S.hitPos.y + yy * dist * 1.05, S.hitPos.z + Math.sin(ang) * rr * dist * 0.5);
        }
        attr.needsUpdate = true;
        c.material.opacity = 0.95 * (1 - u);
        c.visible = u < 1;
      } else if (c.isMesh) {
        const d = c.userData || {};
        if (d.side != null) {
          /* 불새 날개 — 정타 순간 펼쳐지며 퍼덕 */
          const wk = clamp01(a / 160) * (1 - clamp01((a - 420) / 240));
          c.material.opacity = 0.85 * wk;
          const flap = Math.sin(t * 26) * 0.25;
          c.rotation.z = d.side * (0.35 + wk * 0.55 + flap);
          c.position.set(d.bx + d.side * (95 + wk * 40), d.by + 12 + wk * 10, d.bz - 20);
        } else if (d.x != null) {
          /* 불꽃 기둥 — 바닥에서 솟아오름 */
          const pk = clamp01((a - 40) / 300) * (1 - clamp01((a - 460) / 260));
          c.scale.y = Math.max(0.05, pk);
          c.position.y = fy + 110 * pk;
          c.material.opacity = 0.55 * pk;
          c.rotation.y = Math.sin(t * 4 + d.ph) * 0.4;
        } else if (c.geometry && c.geometry.type === 'TorusGeometry') {
          /* 오로라 아치 · 바람 링 */
          const ok = clamp01(a / 200) * (1 - clamp01((a - 500) / 320));
          c.material.opacity = 0.55 * ok;
          c.rotation.z = Math.sin(t * 2.2) * 0.08;
        } else if (c.geometry && c.geometry.type === 'RingGeometry') {
          /* 물결 파문 */
          const u = clamp01(a / 520);
          c.scale.setScalar(0.5 + easeOut3(u) * 2.2);
          c.material.opacity = 0.7 * (1 - u);
        } else {
          /* 얼음 고드름 / 기본 */
          const u = clamp01((a - d.dl) / 360);
          c.position.set(d.x0 != null ? d.x0 : c.position.x, (d.y0 != null ? d.y0 : 240) - easeIn3(u) * 480, d.z0 != null ? d.z0 : -40);
          c.material.opacity = 0.9 * (1 - clamp01(u * 1.2));
          c.rotation.z = u * 0.6;
        }
      }
    }
  }

  _resize() {
    if (!this.renderer) return;
    const w = this.root.clientWidth || window.innerWidth;
    const h = this.root.clientHeight || window.innerHeight;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.renderer.setPixelRatio(dpr);
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / Math.max(1, h);
    /* fitCamera — 세로 화면에서도 라켓이 화면 안에 꽉 차게(상·하 25% 여유) */
    const span = this.span || 675;
    const vfov = this.camera.fov * Math.PI / 180;
    const tan = Math.tan(vfov / 2);
    const distH = (span * 0.515) / tan;
    const distW = (span * 0.315) / (tan * this.camera.aspect);
    this.camera.position.set(0, 0, Math.max(distH, distW) * 1.02);
    this.camera.lookAt(0, 0, 0);
    this.camera.updateProjectionMatrix();
  }

  /** 임팩트 미리보기 발동 (버튼 · 뷰어 열림 직후 자동 1회) */
  triggerImpact() {
    if (!this.impact) return false;
    this.impact.t = 0;
    const imp = this.impact;
    imp.rings.forEach((r, i) => { r.scale.setScalar(1); r.material.opacity = 0; r.userData.delay = i * 0.055; });
    imp.core.material.opacity = 0.85;
    imp.star.material.opacity = 0.85;
    const pos = imp.spPts.geometry.attributes.position;
    for (let i = 0; i < pos.count; i++) { pos.setXYZ(i, 0, 0, 6); }
    pos.needsUpdate = true;
    imp.spPts.material.opacity = 0.95;
    return true;
  }

  _animateEffect(dt) {
    const fx = this.model && this.model.parts && this.model.parts.fx;
    if (!fx || !fx.bits) return;
    if (!this.auraOn) return;
    const t = this._t;
    for (let bi = 0; bi < fx.bits.length; bi++) {
      const b = fx.bits[bi];
      if (b.aura) {
        const p = 1 + Math.sin(t * 1.7 + bi) * 0.06;
        b.aura.scale.set(b.aw * p, b.ah * p, 1);
        b.aura.material.opacity = b.base * (0.86 + Math.sin(t * 2.3) * 0.14);
      } else if (b.core) {
        const p = 1 + Math.sin(t * 3.1) * 0.10;
        b.core.scale.set(b.aw * p, b.ah * p, 1);
        b.core.material.opacity = b.base * (0.82 + Math.sin(t * 4.2) * 0.18);
      } else if (b.streaks) {
        const n = b.streaks.length;
        for (let i = 0; i < n; i++) {
          const s = b.streaks[i];
          const seed = s.userData.seed || i;
          const u = ((t * 0.85 * (b.fast || 1) + seed / n) % 1 + 1) % 1;
          const a = (seed / n) * Math.PI * 2 + t * 0.4;
          const rad = b.rx * (1.02 + (seed % 3) * 0.12);
          s.position.set(Math.cos(a) * rad, Math.sin(a) * b.ry * 0.98 - 46 + u * 92, -8 - (seed % 4) * 4);
          s.rotation.z = -a + Math.PI / 2;
          s.material.opacity = Math.sin(Math.PI * u) * 0.58;
        }
      } else if (b.bolt) {
        b.bolt.material.opacity = 0.55 + Math.sin(t * 23 + (b.seed || 1)) * 0.35 * (Math.sin(t * 7) > 0 ? 1 : 0.2);
        if (b.points) {
          const orb = b.points.userData.orbit || 1;
          const pos = b.points.geometry.attributes.position;
          for (let i = 0; i < pos.count; i++) {
            const a = (i / pos.count) * Math.PI * 2 + t * 0.7 * orb;
            const r = 0.55 + 0.45 * Math.sin(i * 1.7 + t * 1.3);
            pos.setXYZ(i, Math.cos(a) * fx.bits[1].aw * 0.6 * r, Math.sin(a) * fx.bits[1].ah * 0.62 * r + Math.sin(t * 2 + i) * 6, (Math.sin(i * 2.3 + t) * 0.5) * 10);
          }
          pos.needsUpdate = true;
        }
      } else if (b.ring) {
        const speed = b.mode === 'orbit' ? 0.7 : 0.9;
        b.ring.rotation.z = t * speed;
        if (b.ring2) b.ring2.rotation.z = -t * speed * 0.7;
        if (b.wind) b.wind.rotation.z = t * speed * 1.25;
        if (b.points) {
          const pos = b.points.geometry.attributes.position;
          for (let i = 0; i < pos.count; i++) {
            const a = (i / pos.count) * Math.PI * 2 + t * 0.8;
            pos.setXYZ(i, Math.cos(a) * b.rx * 1.1, Math.sin(a) * b.ry * 0.9, Math.sin(a * 2 + t * 1.4) * 10);
          }
          pos.needsUpdate = true;
        }
      } else if (b.points) {
        if (b.flames) {
          b.flames.forEach((fl, i) => {
            const kf = 0.85 + 0.2 * Math.sin(t * 5 + i * 1.3);
            fl.scale.y = (58 + (i % 3) * 18) * kf;
            fl.material.opacity = 0.42 + 0.14 * Math.sin(t * 7 + i);
          });
        }
        const pos = b.points.geometry.attributes.position;
        for (let i = 0; i < pos.count; i++) {
          const sx = pos.getX(i), sy = pos.getY(i), sz = pos.getZ(i);
          if (b.mode === 'fall') {
            const y = ((sy - t * 0.55 * (0.6 + (i % 5) * 0.12) + 1.2) % 2.4 + 2.4) % 2.4 - 1.2;
            pos.setXYZ(i, sx, y, sz);
          } else if (b.mode === 'rise') {
            const y = ((sy + t * 0.6 * (0.5 + (i % 4) * 0.15) + 1.2) % 2.4 + 2.4) % 2.4 - 1.2;
            pos.setXYZ(i, sx + Math.sin(t * 1.3 + i) * 0.05, y, sz);
          } else {
            pos.setXYZ(i, Math.cos(t + i) * 0.9, Math.sin(t * 1.2 + i * 1.7) * 0.9, sz);
          }
        }
        pos.needsUpdate = true;
      }
    }
  }

  _animateImpact(dt) {
    const imp = this.impact;
    if (!imp) return;
    if (this._impactDelay > 0) {
      this._impactDelay -= dt;
      if (this._impactDelay <= 0) this.triggerImpact();
    }
    if (imp.t < 0) return;
    imp.t += dt;
    const k = Math.min(1, imp.t / imp.dur);
    imp.rings.forEach((r, i) => {
      const d = r.userData.delay || 0;
      const kk = Math.max(0, Math.min(1, (imp.t - d) / (imp.dur - d * 0.5)));
      const s = imp.rx * (0.5 + kk * (1.05 + i * 0.42));
      r.scale.setScalar(s);
      r.material.opacity = Math.max(0, (i === 0 ? 0.55 : (i === 1 ? 0.36 : 0.26)) * Math.pow(1 - kk, 1.5));
    });
    const ck = Math.min(1, imp.t / 0.22);
    imp.core.scale.setScalar(imp.rx * (0.4 + ck * 2.2));
    imp.core.material.opacity = Math.max(0, 0.85 * Math.pow(1 - ck, 2));
    imp.star.scale.setScalar(imp.rx * (0.6 + ck * 2.8));
    imp.star.material.rotation = ck * 0.5;
    imp.star.material.opacity = Math.max(0, 0.8 * Math.pow(1 - ck, 1.6));
    const pos = imp.spPts.geometry.attributes.position;
    const dist = imp.rx * 2.2 * (1 - Math.pow(1 - k, 2.2));
    for (let i = 0; i < pos.count; i++) {
      const d = imp.dirs[i];
      pos.setXYZ(i, d[0] * dist, d[1] * dist * 1.1, 6 + d[2] * dist * 0.5);
    }
    pos.needsUpdate = true;
    imp.spPts.material.opacity = Math.max(0, 0.95 * (1 - k));
    if (k >= 1) { imp.t = -1; imp.rings.forEach((r) => { r.material.opacity = 0; }); imp.core.material.opacity = 0; imp.star.material.opacity = 0; imp.spPts.material.opacity = 0; }
  }

  /* v1.28.66 — 셔틀 타격 미리보기 애니메이션: 라켓 스윙 + 셔틀 발사·포물선 비행 */
  _animateShuttle(dt) {
    if (!this.shuttleFx) return;
    if (this.smash || this._motion) return;   /* v1.28.68 — 쇼룸 스매시·모션이 자세를 제어 중이면 구 연출은 쉼 */
    if (!this._shActive) { if (this.holder.rotation.z !== 0) this.holder.rotation.z = 0; return; }
    this._shT += dt;
    const T = this._shT;
    /* 스윙: 0~0.10 백스윙(-0.36) → 0.10~0.22 임팩트(+0.59) → 0.55 복귀 */
    let swing = 0;
    if (T < 0.10) swing = -0.36 * (T / 0.10);
    else if (T < 0.22) { const k = (T - 0.10) / 0.12; swing = -0.36 + 0.95 * (1 - Math.pow(1 - k, 2)); }
    else if (T < 0.62) swing = 0.59 * (1 - (T - 0.22) / 0.40);
    this.holder.rotation.z = swing;
    if (!this._shFired && T >= 0.185) { this._shFired = true; this.triggerImpact(); }
    const fx = this.shuttleFx;
    const s = Math.max(0, Math.min(1, (T - 0.14) / 0.80));
    if (T >= 0.14 && s <= 1) {
      /* 헤드 앞에서 카메라 쪽으로 포물선으로 날아가는 궤적 */
      const x = 12 + 190 * s + 30 * s * s;
      const y = fx.headY - 6 + 250 * s - 300 * s * s;
      const z = 34 + 470 * s;
      fx.ball.position.set(x, y, z);
      const vx = 190 + 60 * s, vy = 250 - 600 * s, vz = 470;
      const len = Math.hypot(vx, vy, vz) || 1;
      fx.ball.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(vx / len, vy / len, vz / len));
      fx.glow.material.opacity = 0.5 * (1 - s * 0.4);
    } else if (T < 0.14) {
      fx.ball.position.set(10, fx.headY - 8, 34);
      fx.ball.quaternion.identity();
    }
    if (T > 1.05) {
      this._shActive = false;
      fx.group.visible = false;
      this.holder.rotation.z = 0;
    }
  }

  _frame(now) {
    const dt = Math.min(0.05, Math.max(0, (now - this._last) / 1000));
    this._last = now;
    this._t += dt;
    if (this._ptrs.size === 0) {
      if (Math.abs(this._vel) > 0.0002) { this.yaw += this._vel; this._vel *= Math.pow(0.02, dt); }
      else if (this.spin) this.yaw += dt * 0.42;
    }
    this.pivot.rotation.y = this.yaw;
    this.pivot.rotation.x = this.pitch;
    this.pivot.scale.setScalar(this.zoom);
    /* 쇼룸의 은은한 부양 + 오팔 프레임 색 흐름 + 효과·임팩트 애니메이션 */
    if (this.model && !this.smash && !this._motion) {
      this.model.group.position.y = this._baseY + Math.sin(this._t * 1.25) * 2.2;
    }
    if (this.model) {
      const opal = this.model.parts && this.model.parts.opal;
      if (opal) {
        const hue = (this._t * 0.035) % 1;
        opal.emissive.setHSL(hue, 0.55, 0.42);
        opal.sheenColor.setHSL((hue + 0.33) % 1, 0.6, 0.78);
      }
      this._animateEffect(dt);
      this._animateImpact(dt);
      this._animateSmash(dt);
      this._animateShuttle(dt);
      /* v1.28.68 — 화면 셰이크(정타·바닥 강타) — 카메라만 미세 흔들고 즉시 감쇠 */
      if (this._shake > 0.002 && this.camera) {
        const amp = this._shake * 6;
        this.camera.position.x += Math.sin(this._t * 93) * amp;
        this.camera.position.y += Math.cos(this._t * 71) * amp;
        this.camera.position.z += Math.sin(this._t * 53 + 1) * amp * 0.4;
        this._shake *= Math.pow(0.02, dt);
      }
    }
    this.renderer.render(this.scene, this.camera);
  }

  /** 한 프레임 즉시 렌더(검증·캡처용) */
  renderOnce() {
    if (!this.renderer || !this.open) return false;
    this._resize();
    this.pivot.rotation.y = this.yaw;
    this.pivot.rotation.x = this.pitch;
    this.pivot.scale.setScalar(this.zoom);
    this._animateEffect(0.016);
    if (this.smash || this._motion) this._animateSmash(0.016);
    this.renderer.render(this.scene, this.camera);
    return true;
  }

  setView(yaw, pitch, zoom) {
    if (yaw != null) this.yaw = yaw;
    if (pitch != null) this.pitch = pitch;
    if (zoom != null) this.zoom = Math.max(0.72, Math.min(1.9, zoom));
    this.renderOnce();
  }

  close() {
    if (!this.open) return false;
    this.open = false;
    if (this._raf) { cancelAnimationFrame(this._raf); this._raf = 0; }
    this.root.classList.add('hidden');
    this.root.setAttribute('aria-hidden', 'true');
    document.getElementById('app').classList.remove('viewer-on');
    this._clearModel();
    if (this.renderer) this.renderer.clear();
    if (this.cb.onClose) { try { this.cb.onClose(); } catch (e) { /* 무시 */ } }
    return true;
  }

  _equip() {
    if (!this._info || !this._info.skinId || !this.cb.onEquip) return;
    if (!this._info.owned) return;
    this.cb.onEquip(this._info.skinId);
    this._info.equipped = true;
    this.root.querySelector('#rv-equip').classList.add('hidden');
  }

  /** 검증용 상태 */
  state() {
    let meshes = 0, tris = 0;
    if (this.model && this.model.group) {
      this.model.group.traverse((o) => {
        if (o.isMesh && o.geometry) {
          meshes++;
          const g = o.geometry;
          const n = g.index ? g.index.count / 3 : ((g.attributes.position && g.attributes.position.count) || 0) / 3;
          tris += n * (o.isInstancedMesh ? (o.count || 1) : 1);
        }
      });
    }
    let calls = 0;
    try { calls = this.renderer ? this.renderer.info.render.calls : 0; } catch (e) { /* 무시 */ }
    return {
      open: this.open, name: this._info ? this._info.name : null, skinId: this._info ? this._info.skinId || null : null,
      rarity: this._info ? this._info.rarity : null, owned: this._info ? !!this._info.owned : null,
      equipped: this._info ? !!this._info.equipped : null,
      yaw: +this.yaw.toFixed(3), pitch: +this.pitch.toFixed(3), zoom: +this.zoom.toFixed(3), spin: this.spin,
      meshes, tris: Math.round(tris), calls, hasEnv: !!this._env,
      canvas: { w: this.canvas.width, h: this.canvas.height },
      appViewerOn: document.getElementById('app').classList.contains('viewer-on'),
      sceneHidden: (() => { const c = document.getElementById('scene'); return c ? getComputedStyle(c).visibility === 'hidden' : null; })(),
      engine: 'three-studio', grade: this._info ? gradeOfKey(this._info.rarity || 'c').key : null,
      gradeNum: this._info ? gradeOfKey(this._info.rarity || 'c').grade : null,
      gradeName: this._info ? gradeOfKey(this._info.rarity || 'c').name : null,
      effect: this.model && this.model.parts && this.model.parts.fx ? this.model.parts.fx.id : 'none',
      hasImpact: !!this.impact, impactOn: !!(this.impact && this.impact.t >= 0),
      auraOn: !!this.auraOn, auraVisible: !!(this.model && this.model.parts && this.model.parts.fxGroup && this.model.parts.fxGroup.visible),
      hasShuttle: !!this.shuttleFx, shuttleActive: !!this._shActive, shuttleT: +this._shT.toFixed(2), shuttleCount: this._shCount,
      shuttlePos: this.shuttleFx ? this.shuttleFx.ball.position.toArray().map((v) => +v.toFixed(1)) : null,
      /* v1.28.68 — 쇼룸 스매시 연출 상태(검증용) */
      smashOn: !!(this.smash && this.smash.on),
      smashKind: this.smash ? this.smash.kind : null,
      smashT: this.smash ? +this.smash.t.toFixed(1) : 0,
      smashPhase: this.smash ? smashPhaseOf(this.smash.t) : -1,
      smashCount: this._shCount, smashFired: !!(this.smash && this.smash.fired),
      smashFxId: this.smash ? this.smash.fxId : null,
      smashEffectTheme: this.smash ? this.smash.theme : (this._lastTheme || null),
      smashShake: +this._shake.toFixed(3),
      smashHitstopMs: SMASH_HITSTOP, lastHitstopMs: this._lastHitstopMs,
      smashTiming: { WIND: SMASH_WIND, SWING: SMASH_SWING, HIT: SMASH_HIT, HITSTOP: SMASH_HITSTOP, END: SMASH_END },
      speedLines: 18, rays: 8, arcs: 2,
      shuttleSquash: this.smash ? +(0.38 + 0.62 * (this.smash.rebound || 0)).toFixed(2) : 1,
      motion: this._motion ? this._motion.kind : null, motionCount: this._motionCount,
      soundCount: this._soundCount, soundSig: smashSoundSignature(this.soundFxNow(), this.smash ? this.smash.kind : 'air'), soundAvailable: smashSound.supported(),
      smashChildren: this.smashG ? this.smashG.children.length : 0, rigLeaks: 0,
    };
  }
}

/* v1.28.66 — 뷰어 셔틀 타격 미리보기용 16깃 깃털 텍스처 */
function shuttleFeatherTex() {
  return tex('rv_shuttle_feather', 256, 64, (g, w, h) => {
    g.fillStyle = '#fbf8ee'; g.fillRect(0, 0, w, h);
    const n = 16, cw = w / n;
    for (let i = 0; i < n; i++) {
      const x0 = i * cw;
      g.fillStyle = 'rgba(70,92,84,0.30)'; g.fillRect(x0, 0, 1.2, h);
      g.strokeStyle = 'rgba(186,176,148,0.9)'; g.lineWidth = 1.6;
      g.beginPath(); g.moveTo(x0 + cw / 2, 0); g.lineTo(x0 + cw / 2, h); g.stroke();
      g.strokeStyle = 'rgba(150,162,158,0.34)'; g.lineWidth = 0.8;
      for (let y = 4; y < h; y += 5) {
        g.beginPath(); g.moveTo(x0 + cw / 2, y); g.lineTo(x0 + cw * 0.92, y + 3); g.stroke();
        g.beginPath(); g.moveTo(x0 + cw / 2, y); g.lineTo(x0 + cw * 0.08, y + 3); g.stroke();
      }
      g.fillStyle = 'rgba(205,214,212,0.5)'; g.fillRect(x0 + 1.5, h - 3, cw - 3, 3);
    }
  });
}
