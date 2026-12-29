/* ============================================================
 * court.js — 체육관 · 코트(13.4×6.1) · 네트 · 관중석 · 조명
 * ============================================================ */
import * as THREE from 'three';
import { mergeSubtree } from './merge.js?v=1.28.65';
import { COURT } from './config.js?v=1.28.65';

const TAU = Math.PI * 2;

/* ============================================================
 * v1.28.65 — 부팅 최적화: 대형 CanvasTexture(2048×512 등) 지연 페인트 큐
 *   buildGym 안에서는 무거운 캔버스 텍스처를 즉시 그리지 않고 빈 캔버스로 만들어 두었다가
 *   스플래시가 뜬 뒤 청크(paintDeferredAtMost)로 나눠 그립니다.
 *   texture.image.width 는 처음부터 실제 크기라 lookState() 등 기존 검증과 호환됩니다.
 * ============================================================ */
export const DEFERRED_TEX = [];
export let DEFERRED_TEX_TOTAL = 0;
let _deferBig = false;
const DEFER_AREA = 131072;   // 512×256 이상(= 대형 텍스처)만 지연 페인트
/** 예산(ms) 안에서 지연 텍스처를 순서대로 페인트합니다. */
export function paintDeferredAtMost(budgetMs) {
  const t0 = performance.now();
  let painted = 0;
  let labels = [];
  while (DEFERRED_TEX.length) {
    if (painted > 0 && performance.now() - t0 >= budgetMs) break;
    const job = DEFERRED_TEX.shift();
    const g = job.tex.image.getContext('2d');
    job.draw(g, job.w, job.h);
    job.tex.needsUpdate = true;
    painted += 1;
    labels.push(job.label);
  }
  return { painted, remaining: DEFERRED_TEX.length, labels, ms: +(performance.now() - t0).toFixed(1) };
}

export function canvasTex(w, h, draw, opts) {
  opts = opts || {};
  const defer = _deferBig && (opts.defer || (w * h >= DEFER_AREA));
  if (defer) {
    const c = document.createElement('canvas');
    c.width = w; c.height = h;
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    t.generateMipmaps = true;
    t.minFilter = THREE.LinearMipmapLinearFilter;
    if (opts.repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(opts.repeat[0], opts.repeat[1]); }
    DEFERRED_TEX.push({ w, h, draw, tex: t, label: opts.label || (w + 'x' + h) });
    DEFERRED_TEX_TOTAL += 1;
    return t;
  }
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d');
  draw(g, w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  /* v1.28.36 — 비스듬히 보는 바닥·매트·라인 텍스처 선명도(블러·모아레 완화) */
  t.anisotropy = 8;
  t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  if (opts.repeat) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(opts.repeat[0], opts.repeat[1]);
  }
  return t;
}

function noiseFill(g, w, h, amount, alpha) {
  const img = g.getImageData(0, 0, w, h);
  const d = img.data;
  for (let i = 0; i < d.length; i += 4) {
    const n = (Math.random() - 0.5) * amount;
    d[i] += n; d[i + 1] += n; d[i + 2] += n;
    if (alpha != null) d[i + 3] = alpha;
  }
  g.putImageData(img, 0, 0);
}

function envTexture() {
  // 금속 프레임 반사용 실내 환경 (v1.26 — 밝은 체육관 + 천장 조명)
  return canvasTex(512, 256, (g, w, h) => {
    const grd = g.createLinearGradient(0, 0, 0, h);
    grd.addColorStop(0, '#f4fbff');
    grd.addColorStop(0.42, '#dfeef6');
    grd.addColorStop(0.62, '#9fd3b8');
    grd.addColorStop(1, '#e7f2f6');
    g.fillStyle = grd; g.fillRect(0, 0, w, h);
    // 천장 조명 띠
    for (let i = 0; i < 6; i++) {
      const x = (i + 0.5) * (w / 6);
      const lg = g.createLinearGradient(x - 26, 0, x + 26, 0);
      lg.addColorStop(0, 'rgba(255,255,255,0)');
      lg.addColorStop(0.5, 'rgba(255,255,255,0.95)');
      lg.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = lg;
      g.fillRect(x - 26, 10, 52, 40);
    }
    g.fillStyle = 'rgba(214,255,79,0.18)';
    g.fillRect(0, h * 0.6, w, 2);
  });
}

/* ============================================================
 *  v1.28.65 — 파 엔드 관중석 일러스트 배경 (2048×512 · 80px/m)
 *  world: x −12.8..12.8 (25.6m) · y 0..6.4m.  캔버스 왼쪽 = 화면 왼쪽(world +x, rotation.y=π 평면)
 *  아래층 6열 · 발코니 LED 리본 · 위층 5열 · 상단 조명 띠 — 고해상도 CanvasTexture 1장(드로우콜 1).
 * ============================================================ */
function rrPath(g, x, y, w2, h2, r) {
  const q = Math.min(r, w2 / 2, h2 / 2);
  g.beginPath();
  g.moveTo(x + q, y);
  g.lineTo(x + w2 - q, y); g.quadraticCurveTo(x + w2, y, x + w2, y + q);
  g.lineTo(x + w2, y + h2 - q); g.quadraticCurveTo(x + w2, y + h2, x + w2 - q, y + h2);
  g.lineTo(x + q, y + h2); g.quadraticCurveTo(x, y + h2, x, y + h2 - q);
  g.lineTo(x, y + q); g.quadraticCurveTo(x, y, x + q, y);
  g.closePath();
}

function paintStadiumBackdrop(g, w, h) {
  const PXM = w / 25.6;
  const X = (x) => (12.8 - x) * PXM;
  const Y = (y) => h - y * PXM;
  let seed = 20261229;
  const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  const JERSEY = ['#4ea9f2', '#2c74d8', '#1f4c94', '#cdf55a', '#25c2a8', '#eef5fc', '#ff9a5e', '#ffc54a', '#6f8cf2', '#56c6ea', '#9ae66c', '#f6fafe'];
  const HAIR = ['#0f1829', '#1b2337', '#252e47', '#382c25', '#46526a', '#0a101c'];
  const SKIN = ['#e8bd94', '#d8a87a', '#f0cba6', '#c9966a', '#bb865e'];
  const ASLE = [-8.6, -2.9, 2.9, 8.6];
  const teamPal = (x) => x < -7 ? ['#3f95e8', '#2a6ccc', '#dfeefb', '#1f4a8c', '#27bfa4']
    : x < -2 ? ['#c6f24e', '#22b6a0', '#4aa4ee', '#e8f2fa', '#234a80']
      : x < 3 ? ['#2f78d8', '#55aef0', '#b9e64c', '#f4f9ff', '#ffb84a']
        : x < 8 ? ['#26bfa6', '#3c82dc', '#ff8f5a', '#eef4fb', '#55abe8']
          : ['#3a86de', '#1f4a8c', '#c6f24e', '#e9f2fa', '#ffc247'];

  g.fillStyle = '#07162a'; g.fillRect(0, 0, w, h);

  // ── 난간(0.92~1.02) · 전면 배리어(0~0.92) ──
  g.fillStyle = '#2b5d90'; g.fillRect(0, Y(1.02), w, Y(0.92) - Y(1.02));
  g.fillStyle = 'rgba(120,180,235,0.9)'; g.fillRect(0, Y(1.02), w, 2);
  const barG = g.createLinearGradient(0, Y(0.92), 0, Y(0));
  barG.addColorStop(0, '#12335c'); barG.addColorStop(0.5, '#0c2444'); barG.addColorStop(1, '#081a33');
  g.fillStyle = barG; g.fillRect(0, Y(0.92), w, Y(0) - Y(0.92));
  g.fillStyle = 'rgba(4,12,24,0.5)';
  for (let x = -12.8; x < 12.8; x += 1.6) g.fillRect(X(x) - 1, Y(0.92), 2, Y(0) - Y(0.92));
  g.fillStyle = '#d6ff4f'; g.fillRect(0, Y(0.92) - 3, w, 3);
  g.fillStyle = 'rgba(79,195,247,0.8)'; g.fillRect(0, Y(0.86) - 2, w, 2);

  // ── 발코니 파시아 + LED 리본(3.54~4.34) ──
  const fasG = g.createLinearGradient(0, Y(4.34), 0, Y(3.54));
  fasG.addColorStop(0, '#0c2546'); fasG.addColorStop(1, '#071a32');
  g.fillStyle = fasG; g.fillRect(0, Y(4.34), w, Y(3.54) - Y(4.34));
  g.fillStyle = '#04101f'; g.fillRect(0, Y(4.28), w, Y(3.60) - Y(4.28));
  g.fillStyle = 'rgba(120,170,230,0.10)';
  for (let y = Y(4.28) + 2; y < Y(3.60); y += 3) for (let x = 1; x < w; x += 3) g.fillRect(x, y, 1, 1);
  g.fillStyle = 'rgba(79,195,247,0.55)'; g.fillRect(0, Y(4.28), w, 2); g.fillRect(0, Y(3.60) - 2, w, 2);
  // 리본 문구 — 가운데(3D 스테이지 LED 보드 x −2.2..2.2)는 비워 둡니다
  g.textBaseline = 'middle';
  const midY = (Y(3.60) + Y(4.28)) / 2 + 1;
  const drawRibbon = (x0, x1) => {
    g.save(); g.beginPath(); g.rect(x0, Y(4.28), x1 - x0, Y(3.60) - Y(4.28)); g.clip();
    let x = x0 + 8;
    const items = [['COURT SMASH', '900 37px "Apple SD Gothic Neo", "Noto Sans KR", Arial, sans-serif', '#d6ff4f', 'rgba(214,255,79,0.85)'],
      ['◆', '900 22px Arial, sans-serif', '#4fc3f7', 'rgba(79,195,247,0.8)'],
      ['COURT SMASH LEAGUE', '800 30px "Apple SD Gothic Neo", "Noto Sans KR", Arial, sans-serif', '#bfe2ff', 'rgba(120,190,240,0.6)'],
      ['◆', '900 22px Arial, sans-serif', '#4fc3f7', 'rgba(79,195,247,0.8)']];
    let k = 0;
    while (x < x1) {
      const it = items[k % items.length];
      g.font = it[1]; g.fillStyle = it[2]; g.shadowColor = it[3]; g.shadowBlur = 9;
      g.fillText(it[0], x, midY);
      g.shadowBlur = 0;
      x += g.measureText(it[0]).width + 26;
      k++;
    }
    // LED 스캔라인
    g.fillStyle = 'rgba(0,0,0,0.22)';
    for (let y = Y(4.28); y < Y(3.60); y += 3) g.fillRect(x0, y, x1 - x0, 1);
    g.restore();
  };
  drawRibbon(0, X(2.2));
  drawRibbon(X(-2.2), w);

  // ── 관중석 덱(아래층·위층 공통) ──
  const deck = (yBase, nRows, rowH, sc, occ) => {
    const yTop = yBase + nRows * rowH;
    for (let r = nRows - 1; r >= 0; r--) {
      const yb = yBase + r * rowH;
      const yt = yb + rowH;
      const tg = g.createLinearGradient(0, Y(yt), 0, Y(yb));
      tg.addColorStop(0, '#1a3c66'); tg.addColorStop(1, '#0d2544');
      g.fillStyle = tg; g.fillRect(0, Y(yt), w, Y(yb) - Y(yt) + 1);
      // 좌석 등받이 — 섹션별 팀 컬러 좌석
      const seatStep = 0.46;
      for (let sx = -12.6; sx < 12.8; sx += seatStep) {
        const block = Math.floor((12.8 - sx) / 3.4) % 3;
        g.fillStyle = block === 0 ? 'rgba(58,120,192,0.6)' : block === 1 ? 'rgba(150,186,70,0.55)' : 'rgba(30,74,128,0.62)';
        g.fillRect(X(sx + 0.05), Y(yb + 0.33 * sc), 0.36 * sc * PXM, 0.26 * sc * PXM);
      }
      // 관중
      for (let sx = -12.6; sx < 12.8; sx += seatStep) {
        if (rnd() > occ) continue;
        const cxw = sx + 0.23;
        if (ASLE.some((a) => Math.abs(cxw - a) < 0.36)) continue;
        if (rnd() < 0.5) rnd();
        const fx = X(cxw + (rnd() - 0.5) * 0.07);
        const pal = teamPal(cxw);
        const jersey = rnd() < 0.24 ? JERSEY[Math.floor(rnd() * 5) % JERSEY.length] : pal[Math.floor(rnd() * 5)];
        const skin = SKIN[Math.floor(rnd() * SKIN.length)];
        const hair = HAIR[Math.floor(rnd() * HAIR.length)];
        const s = sc * (0.93 + rnd() * 0.14);
        const hR = 0.086 * s * PXM;
        const shY = Y(yb + 0.335 * s);
        const hipY = Y(yb + 0.03 * s);
        const bW = 0.33 * s * PXM;
        const headY = Y(yb + 0.445 * s) + (rnd() - 0.5) * 0.02 * PXM;
        // 응원 팔·깃발(9%)
        if (rnd() < 0.09) {
          const dir = rnd() < 0.5 ? -1 : 1;
          g.strokeStyle = skin; g.lineWidth = 0.06 * s * PXM; g.lineCap = 'round';
          g.beginPath(); g.moveTo(fx + dir * bW * 0.42, shY + 1); g.lineTo(fx + dir * bW * 0.72, shY - 0.22 * s * PXM); g.stroke();
          if (rnd() < 0.5) {
            g.fillStyle = rnd() < 0.5 ? '#d6ff4f' : '#56b6f0';
            g.fillRect(fx + dir * bW * 0.72 - 8, shY - 0.32 * s * PXM, 16, 11);
          }
        }
        // 몸통(둥근 어깨) + 아래 그늘 + 윤곽
        g.fillStyle = jersey;
        rrPath(g, fx - bW / 2, shY, bW, hipY - shY, bW * 0.32);
        g.fill();
        const bg = g.createLinearGradient(0, shY, 0, hipY);
        bg.addColorStop(0, 'rgba(255,255,255,0.12)'); bg.addColorStop(0.5, 'rgba(0,0,0,0)'); bg.addColorStop(1, 'rgba(2,10,22,0.46)');
        g.fillStyle = bg; rrPath(g, fx - bW / 2, shY, bW, hipY - shY, bW * 0.32); g.fill();
        g.strokeStyle = 'rgba(4,14,28,0.42)'; g.lineWidth = 1.1;
        rrPath(g, fx - bW / 2, shY, bW, hipY - shY, bW * 0.32); g.stroke();
        // 머리(피부) + 헤어/팀 모자
        g.fillStyle = skin; g.beginPath(); g.arc(fx, headY, hR, 0, TAU); g.fill();
        g.strokeStyle = 'rgba(4,14,28,0.34)'; g.lineWidth = 1; g.stroke();
        if (rnd() < 0.16) {
          g.fillStyle = jersey; g.beginPath(); g.arc(fx, headY - hR * 0.12, hR * 1.04, Math.PI, TAU); g.fill();
          g.fillRect(fx - hR * 1.04, headY - hR * 0.2, hR * 2.08, hR * 0.26);
        } else {
          g.fillStyle = hair; g.beginPath(); g.arc(fx, headY - hR * 0.1, hR * 1.04, Math.PI * 1.02, Math.PI * 1.98); g.fill();
        }
        // 어깨 아래 잘룩한 그림자(앞줄과 구분)
        g.fillStyle = 'rgba(3,10,22,0.5)'; g.fillRect(0, Y(yb) - 1.5, w, 3);
      }
    }
    // 계단 통로(멀리언처럼 보이는 수직 통로 + 계단선 + 난간)
    for (const ax of ASLE) {
      const x0 = X(ax + 0.34), x1 = X(ax - 0.34);
      g.fillStyle = '#081a30'; g.fillRect(x0, Y(yTop), x1 - x0, Y(yBase) - Y(yTop));
      g.fillStyle = 'rgba(80,130,190,0.35)';
      g.fillRect(x0, Y(yTop), 2, Y(yBase) - Y(yTop)); g.fillRect(x1 - 2, Y(yTop), 2, Y(yBase) - Y(yTop));
      for (let r = 0; r < nRows; r++) {
        const ys = Y(yBase + r * rowH);
        g.fillStyle = 'rgba(170,215,255,0.5)'; g.fillRect(x0 + 3, ys - 2, x1 - x0 - 6, 2);
        g.fillStyle = 'rgba(255,240,190,0.85)'; g.fillRect((x0 + x1) / 2 - 1.5, ys - 7, 3, 3);
      }
    }
    // 공기 원근 안개 — 위(먼 쪽)로 갈수록 푸른 빛이 끼어 밀려남
    const hz = g.createLinearGradient(0, Y(yTop), 0, Y(yBase));
    hz.addColorStop(0, 'rgba(168,206,242,0.24)'); hz.addColorStop(0.5, 'rgba(168,206,242,0.08)'); hz.addColorStop(1, 'rgba(168,206,242,0)');
    g.fillStyle = hz; g.fillRect(0, Y(yTop), w, Y(yBase) - Y(yTop));
  };

  deck(1.02, 6, 0.42, 1.0, 0.95);     // 아래층 6열 (1.02~3.54)
  deck(4.34, 5, 0.38, 0.86, 0.9);     // 위층 5열 (4.34~6.24)

  // ── 상단 파시아(6.24~6.40) + 경기장 조명 점 ──
  g.fillStyle = '#061629'; g.fillRect(0, 0, w, Y(6.24));
  g.fillStyle = 'rgba(110,182,236,0.85)'; g.fillRect(0, Y(6.28) - 2, w, 3);
  for (let x = -12.0; x <= 12.2; x += 2.4) {
    const px = X(x), py = Y(6.32);
    const lg = g.createRadialGradient(px, py, 0, px, py, 16);
    lg.addColorStop(0, 'rgba(255,250,230,0.95)'); lg.addColorStop(0.3, 'rgba(255,244,210,0.4)'); lg.addColorStop(1, 'rgba(255,244,210,0)');
    g.fillStyle = lg; g.beginPath(); g.arc(px, py, 16, 0, TAU); g.fill();
    g.fillStyle = '#fffaf0'; g.beginPath(); g.arc(px, py, 2.4, 0, TAU); g.fill();
  }
  // 좌우 끝 그늘(경기장 모퉁이의 깊이)
  for (const [x0, x1] of [[0, 210], [w - 210, w]]) {
    const sg = g.createLinearGradient(x0, 0, x1, 0);
    if (x0 === 0) { sg.addColorStop(0, 'rgba(3,10,22,0.55)'); sg.addColorStop(1, 'rgba(3,10,22,0)'); }
    else { sg.addColorStop(0, 'rgba(3,10,22,0)'); sg.addColorStop(1, 'rgba(3,10,22,0.55)'); }
    g.fillStyle = sg; g.fillRect(x0, 0, x1 - x0, h);
  }
  // 관객 카메라 플래시(작은 점) — 활기
  for (let i = 0; i < 46; i++) {
    const px = X(-12 + rnd() * 24), py = Y(1.2 + rnd() * 4.9);
    g.fillStyle = 'rgba(255,252,235,' + (0.35 + rnd() * 0.45).toFixed(2) + ')';
    g.beginPath(); g.arc(px, py, 0.9 + rnd() * 1.3, 0, TAU); g.fill();
  }
}

/* ============================================================
 *  v1.28.65 — 채광창 밴드(27.6m × 6.3m · 2048×512): 하늘 유리 + 창틀 격자 + 태양 광휘
 *  world y 6.0(아래)~12.3(위) · 캔버스 왼쪽 = 화면 왼쪽(world +x)
 * ============================================================ */
function paintSkyBand(g, w, h) {
  const PXM = w / 27.6;
  const X = (x) => (13.8 - x) * PXM;
  const Y = (y) => h * (12.3 - y) / 6.3;
  const sky = g.createLinearGradient(0, h, 0, 0);
  sky.addColorStop(0, '#6aa5dc'); sky.addColorStop(0.32, '#84baeb'); sky.addColorStop(0.72, '#b6dbf8'); sky.addColorStop(1, '#d2ebfd');
  g.fillStyle = sky; g.fillRect(0, 0, w, h);
  let sd = 7777;
  const rnd = () => { sd = (sd * 1664525 + 1013904223) >>> 0; return sd / 4294967296; };
  for (let i = 0; i < 30; i++) {
    const cx = rnd() * w, cy = 60 + rnd() * (h - 200), r = 36 + rnd() * 86;
    const cg = g.createRadialGradient(cx, cy, 0, cx, cy, r);
    cg.addColorStop(0, 'rgba(255,255,255,0.55)'); cg.addColorStop(0.6, 'rgba(255,255,255,0.18)'); cg.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = cg; g.beginPath(); g.ellipse(cx, cy, r * 1.8, r * 0.6, 0, 0, TAU); g.fill();
  }
  // 태양 광휘 — 화면 왼쪽 위(world +x)·3P/1P 모두 왼쪽에 잡히는 위치
  const sx = X(4.4), sy = Y(11.0);
  const sg = g.createRadialGradient(sx, sy, 0, sx, sy, 320);
  sg.addColorStop(0, 'rgba(255,252,238,0.98)'); sg.addColorStop(0.16, 'rgba(255,248,220,0.78)'); sg.addColorStop(0.48, 'rgba(255,244,210,0.22)'); sg.addColorStop(1, 'rgba(255,244,210,0)');
  g.fillStyle = sg; g.fillRect(0, 0, w, h);
  // 창틀 격자
  g.fillStyle = '#13345a';
  for (let k = 0; k <= 16; k++) g.fillRect((w / 16) * k - 4, 0, 8, h);
  g.fillRect(0, Y(9.9) - 4, w, 8); g.fillRect(0, Y(8.2) - 3, w, 6);
  g.fillStyle = 'rgba(120,185,240,0.65)';
  for (let k = 0; k <= 16; k++) g.fillRect((w / 16) * k + 5, 0, 2, h);
  // 상단 철골 빔(11.7~12.3) · 하단 스틸 밴드(6.0~7.0)
  const tb = g.createLinearGradient(0, 0, 0, Y(11.7));
  tb.addColorStop(0, '#0a2140'); tb.addColorStop(1, '#163a64');
  g.fillStyle = tb; g.fillRect(0, 0, w, Y(11.7));
  g.fillStyle = 'rgba(90,150,210,0.8)'; g.fillRect(0, Y(11.7) - 2, w, 3);
  const bb = g.createLinearGradient(0, Y(7.0), 0, h);
  bb.addColorStop(0, '#173e6a'); bb.addColorStop(1, '#0a2140');
  g.fillStyle = bb; g.fillRect(0, Y(7.0), w, h - Y(7.0));
  g.fillStyle = 'rgba(214,255,79,0.85)'; g.fillRect(0, Y(6.86), w, 4);
  g.fillStyle = 'rgba(79,195,247,0.85)'; g.fillRect(0, Y(6.77), w, 3);
  g.fillStyle = 'rgba(4,14,28,0.3)';
  for (let y = Y(11.7) + 8; y < Y(7.0); y += 28) g.fillRect(0, y, w, 1);
}

export function buildGym(scene, renderer) {
  /* v1.26.2 — 코트 스킨: root 아래에 스킨별 묶음(gym·beach·neon)을 두고
   *  보이는 묶음만 렌더합니다. 안 보이는 묶음은 드로우콜·조명 계산에서 빠집니다. */
  const root = new THREE.Group();
  root.name = 'court-root';
  scene.add(root);
  const group = new THREE.Group();        // 실내 체육관(기본) 전용
  group.name = 'skin-gym';
  root.add(group);

  /* v1.28.65 — PMREM 환경맵은 부팅 후 청크(ensureEnv)로 미룹니다.
   *  예전에는 buildGym 안에서 바로 PMREMGenerator.fromEquirectangular 로 첫 WebGL 렌더·셰이더 컴파일을
   *  일으켜 부팅 롱태스크의 대부분을 차지했습니다. 메뉴에서는 3D 씬을 숨기므로 뒤로 미뤄도 화면은 같습니다. */
  let envRT = null;
  function ensureGymEnv() {
    if (envRT) return envRT;
    const env = envTexture();
    const pmrem = new THREE.PMREMGenerator(renderer);
    envRT = pmrem.fromEquirectangular(env);
    scene.environment = envRT.texture;
    env.dispose();
    pmrem.dispose();
    return envRT;
  }
  _deferBig = true;
  const _deferRestore = () => { _deferBig = false; };

  /* ---------- 조명 (v1.26 — 밝고 산뜻한 실내 체육관) ---------- */
  /* v1.28.19 — 모바일 프래그먼트 비용 절감: 포인트 라이트를 5개 → 2개(하이베이 램프 2개)로
   *  줄이고, 은은한 벽·코트 워시(courtGlow·washBack·washFront)는 헴라이트를 1.12→1.30 으로
   *  올려 대신합니다. MeshStandardMaterial 은 픽셀마다 활성 포인트 라이트를 모두 계산하므로
   *  3개를 줄이면 경기 중 모든 픽셀의 조명 연산이 40% 가까이 가벼워집니다(실측 평균 밝기 차 <2%). */
  const hemi = new THREE.HemisphereLight(0xf0fff4, 0xc4e8cf, 1.38);
  scene.add(hemi);
  const key = new THREE.DirectionalLight(0xfff7e6, 2.3);
  key.position.set(-5, 13, 5.5);
  key.target.position.set(0, 0, 0);
  key.castShadow = true;
  /* v1.28.36 — 그림자 해상도 1024 → 1536(코트 전 면적에서 계단·자글거림 완화, GPU 부담은 절제) */
  key.shadow.mapSize.set(1536, 1536);
  key.shadow.camera.left = -8; key.shadow.camera.right = 8;
  key.shadow.camera.top = 11; key.shadow.camera.bottom = -11;
  key.shadow.camera.near = 1; key.shadow.camera.far = 30;
  /* v1.28.36 — 그림자 아크네(자글거림)·피터팬(떠 보임) 완화: normalBias 0.025 · bias -0.0006 */
  key.shadow.bias = -0.0006;
  key.shadow.normalBias = 0.025;
  key.shadow.intensity = 0.55;              // v1.26 — 밝은 체육관이라 그림자를 부드럽게 줄임
  scene.add(key, key.target);
  const rim = new THREE.DirectionalLight(0xdff0ff, 0.85);
  rim.position.set(6, 8, -9);
  scene.add(rim);
  // 창문 빛 — 한쪽 벽에서 들어오는 넓은 자연광(밝은 홀 느낌)
  const windowLight = new THREE.DirectionalLight(0xeaf6ff, 0.65);
  windowLight.position.set(8, 6, 9);
  scene.add(windowLight);

  const lampA = new THREE.PointLight(0xfffaf0, 88, 24, 2);
  lampA.position.set(-4.5, 8.6, -4);
  const lampB = new THREE.PointLight(0xfffaf0, 88, 24, 2);
  lampB.position.set(4.5, 8.6, 4);
  scene.add(lampA, lampB);
  /* v1.28.19 — courtGlow / washBack / washFront 포인트 라이트 3개 제거(헴라이트로 보정). */

  /* ---------- 바닥 (v1.28.43 — 메이플 마룻바닥 + 반사감) ---------- */
  /* v1.28.43 — 밋밋한 타일 → 체육관 메이플 플랭크 바닥: 결 방향으로 긴 판넬·엇갈린 끝이음·
   *  결(목리)을 캔버스에 그리고, roughness 0.42→0.26 · envMapIntensity 1.35 로 천장 조명이
   *  마루에 옅게 비치는 반사감을 줍니다(텍스처·재질만 교체 → 드로우콜 증가 0). */
  const floorTex = canvasTex(512, 512, (g, w, h) => {
    const pw = 32;
    const tones = ['#cf9557', '#c18448', '#d6a062', '#b97840', '#ca9155', '#c08a4b', '#d29a5e', '#b4753c'];
    for (let x = 0; x < w; x += pw) {
      g.fillStyle = tones[(x / pw) % tones.length];
      g.fillRect(x, 0, pw, h);
      // 결(목리) — 플랭크 안쪽의 옅은 세로 줄
      g.strokeStyle = 'rgba(96,64,30,0.16)';
      g.lineWidth = 1;
      for (let k = 0; k < 3; k++) {
        const gx = x + 5 + k * 9 + ((x * 7 + k * 13) % 5);
        g.beginPath(); g.moveTo(gx + 0.5, 0); g.lineTo(gx + 0.5, h); g.stroke();
      }
      // 플랭크 이음매
      g.fillStyle = 'rgba(72,46,22,0.42)';
      g.fillRect(x, 0, 1.5, h);
    }
    // 플랭크 끝 이음 — 줄마다 위치를 엇갈리게
    g.fillStyle = 'rgba(72,46,22,0.36)';
    let fs = 7;
    const frnd = () => { fs = (fs * 1103515245 + 12345) & 0x7fffffff; return fs / 0x7fffffff; };
    for (let x = 0; x < w; x += pw) {
      const y0 = Math.floor(frnd() * 4) * 128 + 64;
      g.fillRect(x + 1.5, y0, pw - 1.5, 1.5);
      g.fillRect(x + 1.5, (y0 + 256) % h, pw - 1.5, 1.5);
    }
    noiseFill(g, w, h, 5);
  }, { repeat: [7, 7] });
  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(34, 40),
    new THREE.MeshStandardMaterial({ map: floorTex, roughness: 0.26, metalness: 0.06, color: 0xf2e4d0, envMapIntensity: 1.35 })
  );
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -0.02;
  floor.receiveShadow = true;
  group.add(floor);

  /* ---------- 코트 매트 ---------- */
  // 매트 텍스처는 밝은 중성 회색으로 그리고, 무대 단계마다 material.color 로 색을 입힙니다
  //  (학교 체육관 초록 → 지역 리그 → 전국대회 파랑 → 아레나 네이비 → 체전급 청록)
  const matW = COURT.MAT.x * 2, matL = COURT.MAT.z * 2;
  const matTex = canvasTex(512, 1024, (g, w, h) => {
    /* v1.28.65 — 에메랄드 매트 입체감: 가장자리는 깊고 중앙(네트 앞)은 조명이 떨어지는 밝은 하이라이트 */
    const grd = g.createLinearGradient(0, 0, 0, h);
    grd.addColorStop(0, '#9cc0b0');
    grd.addColorStop(0.34, '#b4d2c2');
    grd.addColorStop(0.5, '#d4ecdf');
    grd.addColorStop(0.66, '#b4d2c2');
    grd.addColorStop(1, '#9cc0b0');
    g.fillStyle = grd; g.fillRect(0, 0, w, h);
    // 중앙 조명 하이라이트(은은한 타원)
    g.save();
    g.translate(w * 0.5, h * 0.5); g.scale(0.8, 1);
    const rg = g.createRadialGradient(0, 0, 8, 0, 0, h * 0.33);
    rg.addColorStop(0, 'rgba(255,255,255,0.55)'); rg.addColorStop(0.55, 'rgba(255,255,255,0.2)'); rg.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = rg; g.fillRect(-w, -h, w * 2, h * 2);
    g.restore();
    // 좌우 가장자리 그늘
    for (const sx of [0, w - 70]) {
      const eg = g.createLinearGradient(sx, 0, sx + 70, 0);
      if (sx === 0) { eg.addColorStop(0, 'rgba(6,40,30,0.4)'); eg.addColorStop(1, 'rgba(6,40,30,0)'); }
      else { eg.addColorStop(0, 'rgba(6,40,30,0)'); eg.addColorStop(1, 'rgba(6,40,30,0.4)'); }
      g.fillStyle = eg; g.fillRect(sx, 0, 70, h);
    }
    noiseFill(g, w, h, 10);
    // 매트 이음매
    g.strokeStyle = 'rgba(0,0,0,0.16)';
    g.lineWidth = 2;
    for (let i = 1; i < 10; i++) {
      g.beginPath(); g.moveTo(0, (h / 10) * i); g.lineTo(w, (h / 10) * i); g.stroke();
    }
  });
  const matMat = new THREE.MeshStandardMaterial({ map: matTex, roughness: 0.56, metalness: 0.04, color: 0x1a6b47 });
  const mat = new THREE.Mesh(new THREE.PlaneGeometry(matW, matL), matMat);
  mat.rotation.x = -Math.PI / 2;
  mat.position.y = 0.002;
  mat.receiveShadow = true;
  group.add(mat);

  /* ---------- 라인 ---------- */
  /* v1.28.36 — 라인 z-fighting 방지 polygonOffset + 선명한 흰 라인 */
  const lineMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.5, metalness: 0, emissive: 0xffffff, emissiveIntensity: 0.10, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
  const lineW = 0.04;
  const LINES = [];
  const addLine = (x1, z1, x2, z2, w) => LINES.push([x1, z1, x2, z2, w || lineW]);
  // 사이드라인 (복식·단식)
  [-COURT.DX, COURT.DX, -COURT.SX, COURT.SX].forEach((x) => addLine(x, -COURT.HALF_L, x, COURT.HALF_L, Math.abs(x) === COURT.SX ? 0.05 : 0.04));
  // 백바운더리
  [-COURT.HALF_L, COURT.HALF_L].forEach((z) => addLine(-COURT.DX, z, COURT.DX, z, 0.05));
  // 숏서비스라인
  [-COURT.SHORT_SERVICE, COURT.SHORT_SERVICE].forEach((z) => addLine(-COURT.DX, z, COURT.DX, z));
  // 복식 롱서비스라인
  [-COURT.LONG_SERVICE, COURT.LONG_SERVICE].forEach((z) => addLine(-COURT.DX, z, COURT.DX, z));
  // 센터라인 — 숏서비스라인에서 백바운더리까지
  addLine(0, -COURT.HALF_L, 0, -COURT.SHORT_SERVICE);
  addLine(0, COURT.SHORT_SERVICE, 0, COURT.HALF_L);
  const lineGeo = new THREE.BoxGeometry(1, 0.006, 1);
  const linesMesh = new THREE.InstancedMesh(lineGeo, lineMat, LINES.length);
  const m4 = new THREE.Matrix4();
  const q = new THREE.Quaternion();
  const sc = new THREE.Vector3();
  const pos = new THREE.Vector3();
  LINES.forEach((l, i) => {
    const dx = l[2] - l[0], dz = l[3] - l[1];
    const len = Math.hypot(dx, dz);
    pos.set((l[0] + l[2]) / 2, 0.008, (l[1] + l[3]) / 2);
    q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.atan2(dx, dz));
    sc.set(l[4], 1, len);
    m4.compose(pos, q, sc);
    linesMesh.setMatrixAt(i, m4);
  });
  linesMesh.receiveShadow = false;
  group.add(linesMesh);

  /* ---------- 네트 (v1.28.65 — 고대비 흰 상단 테이프·또렷한 격자 메시·폴/와이어 디테일) ---------- */
  const netGroup = new THREE.Group();
  netGroup.name = 'court-net';
  const postMat = new THREE.MeshStandardMaterial({ color: 0x1b2a38, roughness: 0.3, metalness: 0.74 });
  const postWhite = new THREE.MeshStandardMaterial({ color: 0xf6faf8, roughness: 0.36, metalness: 0.2, emissive: 0xe6f2ee, emissiveIntensity: 0.1 });
  [-COURT.POST_X, COURT.POST_X].forEach((x) => {
    const post = new THREE.Mesh(new THREE.CylinderGeometry(0.034, 0.046, COURT.NET_POST + 0.02, 16), postMat);
    post.position.set(x, (COURT.NET_POST + 0.02) / 2, 0);
    post.castShadow = true;
    netGroup.add(post);
    // 폴 상단 흰 슬리브(캡) — 밝은 벽·어두운 관중석 양쪽에서 폴 끝이 또렷하게 읽힘
    const sleeve = new THREE.Mesh(new THREE.CylinderGeometry(0.040, 0.042, 0.34, 16), postWhite);
    sleeve.position.set(x, COURT.NET_POST - 0.13, 0);
    netGroup.add(sleeve);
    const cap = new THREE.Mesh(new THREE.SphereGeometry(0.047, 12, 8), postWhite);
    cap.position.set(x, COURT.NET_POST + 0.035, 0);
    netGroup.add(cap);
    // 래칫(줄 감개) 박스 — 폴 옆의 와이어 고정 장치
    const ratchet = new THREE.Mesh(new THREE.BoxGeometry(0.082, 0.12, 0.082), postWhite);
    ratchet.position.set(x, COURT.NET_POST - 0.5, 0);
    netGroup.add(ratchet);
    const base = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.28, 0.075, 22), postMat);
    base.position.set(x, 0.038, 0);
    netGroup.add(base);
  });

  /* 네트 그물 — v1.28.65: 밋밋하던 1cm 안개 망(1024×160 · repeat 6) → 4.8cm 정사각 격자(80열×16행 · 1024×128).
   *  어두운 외곽선(2.8px) 위에 밝은 실(1.45px)을 얹어, 밝은 매트·하얀 벽 앞에서도 어두운 관중석 앞에서도
   *  격자가 또렷하게 남습니다. 맨 윗단에는 테이프가 드리우는 그림자 그라데이션. */
  const netTex = canvasTex(1024, 128, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    const cell = 8;
    const shd = g.createLinearGradient(0, 0, 0, 11);
    shd.addColorStop(0, 'rgba(4,14,24,0.58)'); shd.addColorStop(1, 'rgba(4,14,24,0)');
    g.fillStyle = shd; g.fillRect(0, 0, w, 11);
    for (const [lw, col] of [[2.3, 'rgba(7,20,32,0.52)'], [1.15, 'rgba(246,252,249,0.97)']]) {
      g.lineWidth = lw; g.strokeStyle = col;
      g.beginPath();
      for (let x = 0; x <= w; x += cell) { g.moveTo(x + 0.5, 0); g.lineTo(x + 0.5, h); }
      g.stroke();
      g.beginPath();
      for (let y = 0; y <= h; y += cell) { g.moveTo(0, y + 0.5); g.lineTo(w, y + 0.5); }
      g.stroke();
    }
    // 교차점 매듭
    g.fillStyle = 'rgba(255,255,255,0.96)';
    for (let x = 0; x <= w; x += cell) for (let y = 0; y <= h; y += cell) g.fillRect(x - 0.9, y - 0.9, 2.0, 2.0);
  });
  netTex.anisotropy = 16;
  netTex.minFilter = THREE.LinearMipmapLinearFilter;
  netTex.magFilter = THREE.LinearFilter;
  const netH = COURT.NET_POST - 0.76;
  const netMesh = new THREE.Mesh(
    new THREE.PlaneGeometry(COURT.POST_X * 2, netH, 1, 1),
    new THREE.MeshStandardMaterial({
      map: netTex, transparent: true, alphaTest: 0.08, side: THREE.DoubleSide,
      roughness: 0.85, metalness: 0, depthWrite: false, opacity: 1,
      emissive: 0xa8d8c8, emissiveIntensity: 0.16,
    })
  );
  netMesh.position.set(0, 0.76 + netH / 2, 0);
  netMesh.name = 'net-mesh';
  netGroup.add(netMesh);

  /* 상단 테이프 — v1.28.65: 0.062 → 0.078m 두께 + 직조(가로·세로 실) 텍스처 + 아래 그림자.
   *  UV 를 직접 넣어(u=가로 · v=위→아래) 흰 천이 위에서 아래로 살짝 어두워지며 아래 모서리에 그림자가 집힙니다. */
  const tapeTex = canvasTex(256, 32, (g, w, h) => {
    const grd = g.createLinearGradient(0, 0, 0, h);
    grd.addColorStop(0, '#ffffff'); grd.addColorStop(0.42, '#f7fbf8'); grd.addColorStop(0.84, '#e2ece8'); grd.addColorStop(1, '#aebfba');
    g.fillStyle = grd; g.fillRect(0, 0, w, h);
    g.strokeStyle = 'rgba(116,146,140,0.26)'; g.lineWidth = 1;
    for (let x = 0; x < w; x += 4) { g.beginPath(); g.moveTo(x + 0.5, 0); g.lineTo(x + 0.5, h); g.stroke(); }
    for (let y = 0; y < h; y += 5) { g.beginPath(); g.moveTo(0, y + 0.5); g.lineTo(w, y + 0.5); g.stroke(); }
    g.fillStyle = 'rgba(255,255,255,0.7)'; g.fillRect(0, 0, w, 3);
    g.fillStyle = 'rgba(18,38,48,0.4)'; g.fillRect(0, h - 3, w, 3);
  }, { repeat: [6, 1] });
  const tapeH = 0.078;
  const segs = 48;
  const tapeGeo = new THREE.BufferGeometry();
  const verts = [], uvs = [], idx = [];
  for (let i = 0; i <= segs; i++) {
    const x = -COURT.POST_X + (i / segs) * COURT.POST_X * 2;
    const top = COURT.NET_POST + (COURT.NET_CENTER - COURT.NET_POST) * (1 - Math.pow(Math.abs(x) / COURT.POST_X, 2));
    verts.push(x, top, 0.012, x, top - tapeH, 0.012, x, top, -0.012, x, top - tapeH, -0.012);
    const u = i / segs;
    uvs.push(u, 1, u, 0, u, 1, u, 0);
    if (i < segs) {
      const b = i * 4;
      idx.push(b, b + 4, b + 1, b + 1, b + 4, b + 5);
      idx.push(b + 2, b + 3, b + 6, b + 3, b + 7, b + 6);
      idx.push(b, b + 2, b + 4, b + 2, b + 6, b + 4);
      idx.push(b + 1, b + 5, b + 3, b + 3, b + 5, b + 7);
    }
  }
  tapeGeo.setAttribute('position', new THREE.Float32BufferAttribute(verts, 3));
  tapeGeo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
  tapeGeo.setIndex(idx);
  tapeGeo.computeVertexNormals();
  const tape = new THREE.Mesh(tapeGeo, new THREE.MeshStandardMaterial({
    map: tapeTex, color: 0xffffff, roughness: 0.58, side: THREE.DoubleSide,
    emissive: 0xffffff, emissiveIntensity: 0.1,
    polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
  }));
  tape.castShadow = true;
  tape.name = 'net-tape';
  netGroup.add(tape);
  // 테이프 아래 드리운 얇은 그림자 띠(그물 위 점선처럼) — 한 장의 평면
  const tapeShadow = new THREE.Mesh(
    new THREE.PlaneGeometry(COURT.POST_X * 2, 0.05),
    new THREE.MeshBasicMaterial({ color: 0x04121e, transparent: true, opacity: 0.3, depthWrite: false, side: THREE.DoubleSide })
  );
  tapeShadow.position.set(0, COURT.NET_POST - 0.055, 0.001);
  netGroup.add(tapeShadow);

  // 하단 밴드 — 흰 밴드(0.05m) + 은은한 발광으로 바닥에서도 네트 아래선이 보이게
  const band = new THREE.Mesh(
    new THREE.BoxGeometry(COURT.POST_X * 2, 0.05, 0.024),
    new THREE.MeshStandardMaterial({ color: 0xf0f5ef, roughness: 0.66, emissive: 0xdfeee6, emissiveIntensity: 0.12 })
  );
  band.position.set(0, 0.76, 0);
  netGroup.add(band);

  // 네트 상단 코드 + 양쪽 폴 와이어(래칫 → 코드 끝)
  const cordPts = [];
  for (let i = 0; i <= 40; i++) {
    const x = -COURT.POST_X + (i / 40) * COURT.POST_X * 2;
    const top = COURT.NET_POST + (COURT.NET_CENTER - COURT.NET_POST) * (1 - Math.pow(Math.abs(x) / COURT.POST_X, 2));
    cordPts.push(new THREE.Vector3(x, top + 0.004, 0));
  }
  const cord = new THREE.Line(
    new THREE.BufferGeometry().setFromPoints(cordPts),
    new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.92 })
  );
  netGroup.add(cord);
  const wirePts = [];
  [-COURT.POST_X, COURT.POST_X].forEach((x) => {
    wirePts.push(new THREE.Vector3(x, COURT.NET_POST - 0.5, 0), new THREE.Vector3(x * 0.985, COURT.NET_POST + 0.01, 0));
    wirePts.push(new THREE.Vector3(x, COURT.NET_POST - 0.5, 0), new THREE.Vector3(x, 0.42, 0));
  });
  const wires = new THREE.LineSegments(
    new THREE.BufferGeometry().setFromPoints(wirePts),
    new THREE.LineBasicMaterial({ color: 0xe8f4ff, transparent: true, opacity: 0.85 })
  );
  netGroup.add(wires);
  group.add(netGroup);

  /* ---------- 벽 · 관중석 · 천장 ---------- */
  /* v1.26.1 — 체육관 벽면을 '매끈한 흰 판'에서 패널 벽으로.
   *  · 세로 이음매·가로 띠를 그린 회색 텍스처를 벽 재질에 입혀(색은 단계별로 tint)
   *    드로우콜 추가 없이 벽면 패널 디테일을 냅니다.
   *  · 코트 뒤(엔드)는 하단에 어두운 띠(다도)를 두어, 하얀 셔틀콕이 밝은 벽과 겹치지 않게
   *    명암 대비를 만듭니다(실제 체육관 벽면도 하단이 어둡습니다). */
  const wallPanelTex = canvasTex(512, 256, (g, w, h) => {
    const grd = g.createLinearGradient(0, 0, 0, h);
    grd.addColorStop(0, '#f2f7fa');
    grd.addColorStop(0.55, '#e6eef3');
    grd.addColorStop(1, '#dde7ed');
    g.fillStyle = grd; g.fillRect(0, 0, w, h);
    // 세로 패널 이음매
    g.strokeStyle = 'rgba(120,150,165,0.28)';
    g.lineWidth = 2;
    for (let x = 0; x <= w; x += 64) { g.beginPath(); g.moveTo(x + 0.5, 0); g.lineTo(x + 0.5, h); g.stroke(); }
    // 패널 안쪽 미세 음영
    g.fillStyle = 'rgba(255,255,255,0.35)';
    for (let x = 0; x < w; x += 64) g.fillRect(x + 3, 3, 58, h - 6);
    // 가로 띠 (벽 상단 라인)
    g.fillStyle = 'rgba(120,150,165,0.22)';
    g.fillRect(0, 52, w, 3);
    noiseFill(g, w, h, 6);
  }, { repeat: [6, 2] });
  const wallMat = new THREE.MeshStandardMaterial({ map: wallPanelTex, color: 0xc3d7e0, roughness: 0.9, metalness: 0.02 });
  const wallBack = new THREE.Mesh(new THREE.PlaneGeometry(30, 16), wallMat);
  wallBack.position.set(0, 8, -13.6);
  group.add(wallBack);
  const wallFront = wallBack.clone();
  wallFront.position.set(0, 8, 13.6);
  wallFront.rotation.y = Math.PI;
  group.add(wallFront);
  const wallL = new THREE.Mesh(new THREE.PlaneGeometry(28, 16), wallMat);
  wallL.position.set(-13.5, 8, 0);
  wallL.rotation.y = Math.PI / 2;
  group.add(wallL);
  const wallR = wallL.clone();
  wallR.position.set(13.5, 6, 0);
  wallR.rotation.y = -Math.PI / 2;
  group.add(wallR);

  /* v1.26.1 — 벽 하단 다도(어두운 띠) + 스커트. 코트 뒤 경기장 벽의 대비를 만듭니다. */
  const dadoMat = new THREE.MeshStandardMaterial({ color: 0x2c6a5e, roughness: 0.85, metalness: 0.04 });
  const dadoTopMat = new THREE.MeshBasicMaterial({ color: 0x9fd9c6, transparent: true, opacity: 0.28 });
  /* 벽면 위쪽으로 이어지는 그라데이션 — 셔틀이 뜨는 2.2~5m 구간의 대비를 만듭니다.
   *  (흰 벽에 흰 셔틀콕이 묻히지 않게, 아래는 진하고 위로 갈수록 사라집니다) */
  const fadeTex = canvasTex(64, 256, (g, w, h) => {
    const grd = g.createLinearGradient(0, h, 0, 0);
    grd.addColorStop(0, 'rgba(23,64,60,0.62)');
    grd.addColorStop(0.35, 'rgba(30,74,70,0.40)');
    grd.addColorStop(0.75, 'rgba(40,86,82,0.14)');
    grd.addColorStop(1, 'rgba(40,86,82,0)');
    g.clearRect(0, 0, w, h);
    g.fillStyle = grd; g.fillRect(0, 0, w, h);
  });
  const fadeMat = new THREE.MeshBasicMaterial({ map: fadeTex, transparent: true, depthWrite: false });
  /* v1.28.65 — 파 엔드(+z) 벽 하단 띠는 새 관중석 배경(백드롭)이 덮으므로 뒤쪽(-z) 벽만 남깁니다 */
  [[-13.55, 0, 30]].forEach(([z, ry, w]) => {
    const band = new THREE.Mesh(new THREE.PlaneGeometry(w, 2.2), dadoMat);
    band.position.set(0, 1.1, z);
    band.rotation.y = ry;
    group.add(band);
    const edge = new THREE.Mesh(new THREE.PlaneGeometry(w, 0.05), dadoTopMat);
    edge.position.set(0, 2.22, z + (z > 0 ? -0.005 : 0.005));
    edge.rotation.y = ry;
    group.add(edge);
    const fade = new THREE.Mesh(new THREE.PlaneGeometry(w, 2.8), fadeMat);
    fade.position.set(0, 2.2 + 1.4, z + (z > 0 ? -0.01 : 0.01));
    fade.rotation.y = ry;
    group.add(fade);
  });
  [[-13.45, Math.PI / 2], [13.45, -Math.PI / 2]].forEach(([x, ry]) => {
    const band = new THREE.Mesh(new THREE.PlaneGeometry(28, 2.2), dadoMat);
    band.position.set(x, 1.1, 0);
    band.rotation.y = ry;
    group.add(band);
  });

  /* v1.26.1 — 심판대(네트 옆 의자) · 코트 사이드 펜스 기둥 · 라인저지 의자 */
  const equipMat = new THREE.MeshStandardMaterial({ color: 0x35505c, roughness: 0.55, metalness: 0.25 });
  const equipLight = new THREE.MeshStandardMaterial({ color: 0xdfe9ee, roughness: 0.7, metalness: 0.05 });
  {
    const ump = new THREE.Group();
    const post = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 1.35, 10), equipMat);
    post.position.y = 0.675; ump.add(post);
    const seat = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.07, 0.42), equipLight);
    seat.position.y = 1.3; ump.add(seat);
    const backr = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.4, 0.05), equipLight);
    backr.position.set(0, 1.52, -0.19); ump.add(backr);
    const foot = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.3, 0.06, 12), equipMat);
    foot.position.y = 0.03; ump.add(foot);
    const step = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.05, 0.24), equipMat);
    step.position.set(0, 0.45, 0.3); ump.add(step);
    ump.position.set(COURT.POST_X + 0.55, 0, -1.15);
    ump.rotation.y = -0.35;
    group.add(ump);
    // 반대쪽 라인저지 의자 2개(낮은 스툴)
    [[-(COURT.POST_X + 0.7), 1.25], [COURT.POST_X + 0.7, 7.4]].forEach(([x, z]) => {
      const stool = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.4, 0.3), equipLight);
      stool.position.set(x, 0.2, z);
      group.add(stool);
    });
  }

  /* v1.26.1 — 코트 사이드 펜스(낮은 광고판 울타리): 경기장 경계를 만듭니다.
   *  같은 재질·기하를 인스턴싱해 드로우콜은 1개로 유지합니다. */
  {
    const fenceTex = canvasTex(512, 128, (g, w, h) => {
      g.fillStyle = '#1d3f38'; g.fillRect(0, 0, w, h);
      g.fillStyle = 'rgba(214,255,79,0.85)';
      g.font = '900 46px "Apple SD Gothic Neo", "Noto Sans KR", "Noto Sans CJK KR", Arial, "Liberation Sans", sans-serif';
      g.textBaseline = 'middle';
      g.fillText('COURT SMASH', 26, h * 0.38);
      g.fillStyle = 'rgba(255,255,255,0.34)';
      g.font = '700 20px "Apple SD Gothic Neo", "Noto Sans KR", "Noto Sans CJK KR", Arial, "Liberation Sans", sans-serif';
      g.fillText('COURT SMASH LEAGUE', 30, h * 0.75);
      g.fillStyle = 'rgba(214,255,79,0.16)';
      g.fillRect(0, h - 10, w, 10);
    }, { repeat: [3, 1] });
    const fenceMat = new THREE.MeshStandardMaterial({ map: fenceTex, roughness: 0.75, metalness: 0.05, color: 0xffffff });
    const fenceGeo = new THREE.BoxGeometry(0.06, 0.82, 3.4);
    const spotsFence = [];
    for (let i = -3; i <= 3; i++) spotsFence.push([-(COURT.DX + 1.5), 0.41, i * 3.5]);
    for (let i = -3; i <= 3; i++) spotsFence.push([COURT.DX + 1.5, 0.41, i * 3.5]);
    const fence = new THREE.InstancedMesh(fenceGeo, fenceMat, spotsFence.length);
    const fm = new THREE.Matrix4();
    const fq = new THREE.Quaternion();
    const fs = new THREE.Vector3(1, 1, 1);
    const fp = new THREE.Vector3();
    spotsFence.forEach(([x, y, z], i) => {
      fp.set(x, y, z);
      fq.identity();
      fm.compose(fp, fq, fs);
      fence.setMatrixAt(i, fm);
    });
    fence.instanceMatrix.needsUpdate = true;
    group.add(fence);
  }

  // 벽 배너
  const bannerTex = canvasTex(1024, 256, (g, w, h) => {
    g.fillStyle = '#08120f'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#d6ff4f';
    g.font = '900 112px "Apple SD Gothic Neo", "Noto Sans KR", "Noto Sans CJK KR", Arial, "Liberation Sans", sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('COURT SMASH', w / 2, h / 2 + 6);
    g.strokeStyle = 'rgba(214,255,79,.35)';
    g.lineWidth = 6; g.strokeRect(8, 8, w - 16, h - 16);
  });
  const banner = new THREE.Mesh(
    new THREE.PlaneGeometry(9.6, 2.4),
    // 메뉴 배경에서 브랜드가 두 번 보이지 않도록 은은한 배경 사인으로
    new THREE.MeshBasicMaterial({ map: bannerTex, transparent: true, opacity: 0.3 })
  );
  banner.name = 'rally-banner';
  /* v1.28.19 — 벽 배너가 흡음 패널(front z=-13.485) 뒤에 묻혀 글자가 패널 사이로
   *  잘려 보이던 결함 수정: 패널 앞(z=-13.46)으로 올립니다. */
  banner.position.set(0, 6.9, -13.46);
  group.add(banner);

  // 상단 벽면 — 흡음 패널 + LED 라인으로 어두운 벽을 경기장처럼 (v1.10)
  /* v1.28.65 — 26장 개별 메시 → 뒤쪽 벽 13장 인스턴스 1콜. 파 엔드(+z) 패널은 새 채광창 밴드·관중석 배경이 덮습니다. */
  const panelMat = new THREE.MeshStandardMaterial({ color: 0xd5e5ec, roughness: 0.86, metalness: 0.03 });
  const panelGeo = new THREE.BoxGeometry(0.9, 4.6, 0.07);
  const panelsBack = new THREE.InstancedMesh(panelGeo, panelMat, 13);
  for (let i = -6; i <= 6; i++) {
    pos.set(i * 2.15, 9.0, -13.52); q.identity(); sc.set(1, 1, 1);
    m4.compose(pos, q, sc);
    panelsBack.setMatrixAt(i + 6, m4);
  }
  panelsBack.instanceMatrix.needsUpdate = true;
  group.add(panelsBack);
  const ledStripMat = new THREE.MeshBasicMaterial({ color: 0xcfeaff, toneMapped: false });
  const ledStripF = new THREE.Mesh(new THREE.BoxGeometry(29, 0.07, 0.05), ledStripMat);
  ledStripF.position.set(0, 11.0, -13.5);
  group.add(ledStripF);
  const sideStripMat = new THREE.MeshBasicMaterial({ color: 0x9fd8ff, toneMapped: false });
  for (const side of [-1, 1]) {
    const strip = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.06, 27), sideStripMat);
    strip.position.set(side * 13.42, 9.6, 0);
    group.add(strip);
  }

  /* v1.28.57 — 광고 보드 문구를 'COURT SMASH' 로 통일.
   *  이전 3단 나열 문구는 관중석·선수에 가려 'SH … LE …' 조각만 보여
   *  옛 브랜드 문구가 남은 것처럼 읽혔습니다(라이벌 근접 캡처의 낮은 초록 보드).
   * v1.28.65 — 초록 보드 → 'COURT SMASH' 딥 네이비(#08182f) + 라임 + 스카이블루 LED 톤. */
  const adTex = canvasTex(1024, 128, (g, w, h) => {
    const bg = g.createLinearGradient(0, 0, 0, h);
    bg.addColorStop(0, '#0b2140'); bg.addColorStop(1, '#061426');
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    g.fillStyle = 'rgba(79,195,247,0.7)'; g.fillRect(0, 6, w, 4); g.fillRect(0, h - 12, w, 4);
    g.fillStyle = '#d6ff4f';
    g.font = '900 76px "Apple SD Gothic Neo", "Noto Sans KR", "Noto Sans CJK KR", Arial, "Liberation Sans", sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('COURT SMASH', w / 2, h / 2 + 2);
  });
  const adMat = new THREE.MeshStandardMaterial({ map: adTex, emissive: 0x1b3f6a, emissiveIntensity: 0.45, roughness: 0.66 });
  // 평면 보드 — 상자(Box)를 돌리면 뒷면 UV로 글자가 거울처럼 보입니다
  /* v1.28.65 — 개별 7장 → InstancedMesh 1콜(뒤쪽 3 + 사이드 4). 파 엔드(z=+8.3)는 아래 LED 리본 보드 한 장으로 대체. */
  const adGeo = new THREE.PlaneGeometry(4.2, 0.85);
  const adSpots = [[-4.6, 0.42, -8.3, 0], [0, 0.42, -8.3, 0], [4.6, 0.42, -8.3, 0],
    [-5.6, 0.42, -2.6, Math.PI / 2], [-5.6, 0.42, 2.6, Math.PI / 2],
    [5.6, 0.42, -2.6, -Math.PI / 2], [5.6, 0.42, 2.6, -Math.PI / 2]];
  const ads = new THREE.InstancedMesh(adGeo, adMat, adSpots.length);
  const _adUp = new THREE.Vector3(0, 1, 0);
  adSpots.forEach((p, i) => {
    q.setFromAxisAngle(_adUp, p[3]);
    pos.set(p[0], p[1], p[2]); sc.set(1, 1, 1);
    m4.compose(pos, q, sc);
    ads.setMatrixAt(i, m4);
  });
  ads.instanceMatrix.needsUpdate = true;
  group.add(ads);
  /* v1.28.65 — 파 엔드 LED 리본 보드(코트 뒤 16.6m 한 장): 딥 네이비 + 라임 COURT SMASH + 스카이블루 구분등.
   *  관중석 배경 바로 앞을 가로질러 '경기장 LED 광고 띠' 느낌을 만듭니다. */
  const ribbonTex = canvasTex(1024, 128, (g, w, h) => {
    const bg = g.createLinearGradient(0, 0, 0, h);
    bg.addColorStop(0, '#0c2648'); bg.addColorStop(0.5, '#071a33'); bg.addColorStop(1, '#051224');
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    for (let y = 2; y < h; y += 4) { g.fillStyle = 'rgba(4,12,24,0.35)'; g.fillRect(0, y, w, 2); }
    g.fillStyle = 'rgba(79,195,247,0.85)'; g.fillRect(0, 5, w, 5); g.fillRect(0, h - 12, w, 5);
    g.textBaseline = 'middle';
    g.fillStyle = '#d6ff4f';
    g.shadowColor = 'rgba(214,255,79,0.8)'; g.shadowBlur = 12;
    g.font = '900 62px "Apple SD Gothic Neo", "Noto Sans KR", "Noto Sans CJK KR", Arial, "Liberation Sans", sans-serif';
    g.fillText('COURT SMASH', 44, h * 0.5);
    g.shadowBlur = 0;
    g.fillStyle = '#4fc3f7';
    g.font = '900 40px Arial, sans-serif';
    g.fillText('◆', 556, h * 0.5);
    g.fillStyle = '#e9f4ff';
    g.font = '800 46px "Apple SD Gothic Neo", "Noto Sans KR", "Noto Sans CJK KR", Arial, "Liberation Sans", sans-serif';
    g.fillText('LEAGUE', 618, h * 0.5 + 1);
    g.fillStyle = '#d6ff4f'; g.fillRect(822, 30, 150, 12); g.fillRect(822, 62, 100, 12); g.fillRect(822, 94, 124, 12);
  }, { repeat: [3, 1] });
  const ribbonMat = new THREE.MeshBasicMaterial({ map: ribbonTex, toneMapped: false });
  const farRibbon = new THREE.Mesh(new THREE.PlaneGeometry(16.6, 0.95), ribbonMat);
  farRibbon.position.set(0, 0.52, 8.32);
  farRibbon.rotation.y = Math.PI;
  farRibbon.name = 'far-led-ribbon';
  group.add(farRibbon);

  // 스폰서 띠 — (v1.28.65: 파 엔드 메시는 관중석 배경 리본으로 흡수, 뒤쪽 벽 텍스처만 유지)
  const sponsorTex = canvasTex(1024, 128, (g, w, h) => {
    g.fillStyle = '#0a1712'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#93b07a';
    g.font = '700 46px "Apple SD Gothic Neo", "Noto Sans KR", "Noto Sans CJK KR", Arial, "Liberation Sans", sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('COURT SMASH LEAGUE  ·  COURT A', w / 2, h / 2 + 2);
    g.strokeStyle = 'rgba(214,255,79,.22)';
    g.lineWidth = 3; g.strokeRect(4, 4, w - 8, h - 8);
  });
  const sponsorMat = new THREE.MeshStandardMaterial({
    map: sponsorTex, emissive: 0x1d3527, emissiveIntensity: 0.18, roughness: 0.85,
  });
  for (const xc of [-7.2, 0, 7.2]) {
    const sp = new THREE.Mesh(new THREE.PlaneGeometry(6.4, 0.72), sponsorMat);
    sp.position.set(xc, 5.30, -13.45);
    group.add(sp);
  }

  // 관중석 단 (v1.28.65 — 민트 블록 → 딥 네이비 스탠드 + 팀 컬러 좌석)
  const standMat = new THREE.MeshStandardMaterial({ color: 0x14304e, roughness: 0.88 });
  const seatGeo = new THREE.BoxGeometry(0.46, 0.4, 0.42);
  const seatMat = new THREE.MeshStandardMaterial({ color: 0x1f4a7c, roughness: 0.78 });
  const rows = 5, perRow = 26;
  const seats = new THREE.InstancedMesh(seatGeo, seatMat, rows * perRow * 2);
  let si = 0;
  const tmpC = new THREE.Color();
  const colors = [0x2a5f9e, 0x3273b8, 0x204a80, 0x3a82c4];
  for (let side = -1; side <= 1; side += 2) {
    for (let r = 0; r < rows; r++) {
      const x = side * (5.3 + r * 0.72);
      const y = 0.42 + r * 0.42;
      for (let i = 0; i < perRow; i++) {
        const z = -10.4 + i * 0.84;
        pos.set(x, y, z);
        q.identity();
        sc.set(1, 1, 1);
        m4.compose(pos, q, sc);
        seats.setMatrixAt(si, m4);
        tmpC.setHex(colors[(r + i) % colors.length]);
        seats.setColorAt(si, tmpC);
        si++;
      }
    }
  }
  seats.instanceMatrix.needsUpdate = true;
  if (seats.instanceColor) seats.instanceColor.needsUpdate = true;
  group.add(seats);

  // 관중 — v1.28.43: 색·키·앉은/선 리듬 + 미세한 응원 흔들림(득점 시 반응)
  /* v1.28.19 — 좌석 칸 하나당 한 명, 고정 시드로 섞은 칸의 좌석 윗면에 딱 맞춰 앉힘.
   * v1.28.43 — 단조로운 파스텔 캡슐 → 팀 컬러 옷·키 편차·약 3할은 '서 있는' 관중·머리카락/피부 톤 혼합.
   *  updateStage 가 30Hz 로 몸·머리 행렬을 갱신해 앉은 채 옅게 흔들리고, 득점 환호(cheer) 때
   *  일부가 일어나 팔을 들고 가볍게 튑니다. 평상시 팔 메시는 count 0 으로 그리지 않습니다. */
  const crowdGeo = new THREE.CapsuleGeometry(0.128, 0.30, 4, 8);
  const crowdMat = new THREE.MeshStandardMaterial({ color: 0xd2dae2, roughness: 0.95 });
  const crowdN = 150;
  const crowd = new THREE.InstancedMesh(crowdGeo, crowdMat, crowdN);
  const headGeo = new THREE.SphereGeometry(0.10, 8, 6);
  const headMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.88 });
  const heads = new THREE.InstancedMesh(headGeo, headMat, crowdN);
  const armGeo = new THREE.CapsuleGeometry(0.04, 0.24, 3, 6);
  const armMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9 });
  crowd.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  heads.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  /* v1.28.65 — 파스텔 캡슐 → 팀 응원 색(스카이블루·코발트·라임·틸·코랄·화이트)으로 짙고 또렷하게 */
  const crowdCols = [0x2f78d8, 0xd9503f, 0xefb02c, 0x1fa98e, 0x7a52b8, 0xef7a2a, 0xeef3f7, 0x24405e, 0x3aa0c8, 0xd85a8c, 0x4f8a2e, 0xb8302a];
  const hairCols = [0x1d1613, 0x2a211c, 0x3a2a1f, 0x55483c, 0x8a8f96, 0x15110f];
  const skinCols = [0xe3b98f, 0xd8a87a, 0xf0cba6, 0xc08f63];
  const seatCells = [];
  for (let sId = 0; sId < 2; sId++) for (let r = 0; r < rows; r++) for (let i = 0; i < perRow; i++) seatCells.push([sId, r, i]);
  let cSeed = 20261223;
  const cRnd = () => { cSeed = (cSeed * 1664525 + 1013904223) >>> 0; return cSeed / 4294967296; };
  /* v1.28.65 — 무작위로 흩뿌려 띄엄띄엄 서 있던 관중 → 앞줄(r=0)부터 파 엔드(z 큰 자리) 순으로 빽빽이 채워
   *  화면에 들어오는 스탠드 끝(파 엔드 쪽)이 꽉 찬 응원석으로 보입니다. */
  seatCells.sort((a, b) => (a[1] - b[1]) || (b[2] - a[2]) || (a[0] - b[0]));
  const nearAgents = [];
  const farAgents = [];
  for (let i = 0; i < crowdN; i++) {
    const cell = seatCells[i];
    const side = cell[0] === 0 ? -1 : 1;
    const r = cell[1], ci = cell[2];
    const rowY = 0.42 + r * 0.42;              // 좌석 박스 중심 y · 계단 윗면 = rowY − 0.21
    const stand = cRnd() < 0.3;                // 3할은 서 있는 관중
    const hK = 0.88 + cRnd() * 0.26;           // 키 편차
    const wK = 0.88 + cRnd() * 0.24;
    const x = side * (5.3 + r * 0.72) + (cRnd() - 0.5) * 0.06;
    const z = -10.4 + ci * 0.84 + (cRnd() - 0.5) * 0.08;
    const syK = stand ? 1.62 * hK : hK;
    const half = syK * 0.34;
    const col = crowdCols[(i * 5 + r * 3 + ci) % crowdCols.length];
    const a = {
      idx: i, x, z, ry: side > 0 ? -Math.PI / 2 : Math.PI / 2,
      sx: wK, sy: syK, sz: wK, headS: wK * (0.94 + cRnd() * 0.12),
      y: (stand ? (rowY - 0.21) : (rowY + 0.2)) + half, headDy: half + (stand ? 0.02 : 0.045),
      ph: cRnd() * TAU, swayAmp: 0.018 + cRnd() * 0.03, jumpAmp: 0.55 + cRnd() * 0.45,
      stand, col,
    };
    nearAgents.push(a);
    tmpC.setHex(col); crowd.setColorAt(i, tmpC);
    tmpC.setHex(cRnd() < 0.68 ? hairCols[(i + r) % hairCols.length] : skinCols[(i + r) % skinCols.length]);
    heads.setColorAt(i, tmpC);
  }
  if (crowd.instanceColor) crowd.instanceColor.needsUpdate = true;
  if (heads.instanceColor) heads.instanceColor.needsUpdate = true;
  group.add(crowd, heads);

  // 관중석 계단/난간 (v1.28.65 — 딥 네이비 베이스 + 스틸 블루 난간)
  for (let side = -1; side <= 1; side += 2) {
    const rail = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.06, 22), new THREE.MeshStandardMaterial({ color: 0x3a6ea5, metalness: 0.6, roughness: 0.4 }));
    rail.position.set(side * 5.15, 0.9, 0);
    group.add(rail);
    const base = new THREE.Mesh(new THREE.BoxGeometry(4.2, 0.42, 22), standMat);
    base.position.set(side * 7.1, 0.21, 0);
    group.add(base);
  }

  /* ---------- 천장 · 채광창 · 조명 (v1.28.65 — 채광창 지붕 + 아치 트러스 + 사선 햇빛) ---------- */
  // 실제 경기장 권장 높이(12m) — 클리어·로브가 천장을 뚫지 않도록 넉넉히
  /* v1.28.65 — 밋밋한 흰 판 → 채광창 지붕 텍스처(1024²): 강철 지붕 덱 + 하늘 유리 채광창 띠 + 창틀 격자.
   *  텍스처 위 = +z(파 엔드) · 좌우 = world x. 드로우콜 증가 0. */
  const ceilTex = canvasTex(1024, 1024, (g, w, h) => {
    const base = g.createLinearGradient(0, 0, 0, h);
    base.addColorStop(0, '#1a3f68'); base.addColorStop(0.5, '#1d446e'); base.addColorStop(1, '#15355a');
    g.fillStyle = base; g.fillRect(0, 0, w, h);
    const skyPane = (px0, py0, pw, ph) => {
      const sg = g.createLinearGradient(px0, py0, px0 + pw * 0.25, py0 + ph);
      sg.addColorStop(0, '#eef8ff'); sg.addColorStop(0.45, '#c2e2fc'); sg.addColorStop(1, '#8fc2ee');
      g.fillStyle = sg; g.fillRect(px0, py0, pw, ph);
      g.strokeStyle = 'rgba(18,52,90,0.85)'; g.lineWidth = 3;
      const cols = Math.max(2, Math.round(pw / 86));
      for (let c = 1; c < cols; c++) { const x = px0 + (pw / cols) * c; g.beginPath(); g.moveTo(x, py0); g.lineTo(x, py0 + ph); g.stroke(); }
      const rr = Math.max(2, Math.round(ph / 64));
      for (let r = 1; r < rr; r++) { const y = py0 + (ph / rr) * r; g.beginPath(); g.moveTo(px0, y); g.lineTo(px0 + pw, y); g.stroke(); }
      g.strokeStyle = '#2f6397'; g.lineWidth = 6; g.strokeRect(px0, py0, pw, ph);
    };
    // 채광창 띠 4줄 — 위쪽(+z · 화면에 보이는 쪽) 두 줄이 주로 보입니다
    skyPane(26, 18, 972, 150);
    skyPane(58, 212, 908, 250);
    skyPane(58, 520, 908, 250);
    skyPane(26, 838, 972, 150);
    // 지붕 강철 골조(세로 빔) — 채광창 사이를 가르는 어두운 철골 + 하이라이트
    g.strokeStyle = '#0c2440'; g.lineWidth = 9;
    for (let i = 0; i <= 8; i++) { const x = (w / 8) * i; g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
    g.strokeStyle = '#2b5f92'; g.lineWidth = 2;
    for (let i = 0; i <= 8; i++) { const x = (w / 8) * i + 5; g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
    // 해가 들어오는 쪽(화면 왼쪽 = world +x = 캔버스 오른쪽) 따뜻한 빛 반사
    const glow = g.createRadialGradient(w * 0.80, h * 0.36, 10, w * 0.80, h * 0.36, 360);
    glow.addColorStop(0, 'rgba(255,250,230,0.6)'); glow.addColorStop(1, 'rgba(255,250,230,0)');
    g.fillStyle = glow; g.fillRect(0, 0, w, h);
  });
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshBasicMaterial({ map: ceilTex, color: 0xdce6f0 }));
  ceil.rotation.x = Math.PI / 2;
  ceil.position.y = 12.0;
  ceil.name = 'skylight-roof';
  group.add(ceil);
  const trussMat = new THREE.MeshStandardMaterial({ color: 0x3b6a96, metalness: 0.45, roughness: 0.45 });
  const trussRow = new THREE.InstancedMesh(new THREE.BoxGeometry(26, 0.18, 0.18), trussMat, 5);
  for (let i = -2; i <= 2; i++) {
    pos.set(0, 11.45, i * 4.4); q.identity(); sc.set(1, 1, 1);
    m4.compose(pos, q, sc); trussRow.setMatrixAt(i + 2, m4);
  }
  trussRow.instanceMatrix.needsUpdate = true;
  group.add(trussRow);
  /* v1.28.43 — 천장 조명 빔 밸런스:
   *  · 밋밋한 흰 사각 패널 → 4구 LED 라인등 텍스처(발광 튜브 4줄 + 하우징 간격).
   *  · 패널 아래로 아주 옅은 빛 기둥(애디티브 그라데이션 원뿔 9개 + 하이베이 3개 = 인스턴스 1콜)을
   *    드려 천장에서 코트로 빛이 내려오는 공간감을 살립니다(실제 광원 추가 없음 → 프레임 영향 없음). */
  const panelTex = canvasTex(256, 64, (g, w, h) => {
    g.fillStyle = '#b7c7d1'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 4; i++) {
      const x = 8 + i * 62;
      const lg = g.createLinearGradient(0, 9, 0, h - 9);
      lg.addColorStop(0, '#ffffff'); lg.addColorStop(0.5, '#fff8e8'); lg.addColorStop(1, '#ffffff');
      g.fillStyle = lg; g.fillRect(x, 9, 50, h - 18);
    }
    g.fillStyle = 'rgba(96,116,128,0.55)';
    for (let i = 0; i < 5; i++) g.fillRect(i * 62, 0, 3, h);
  });
  const lightPanelMat = new THREE.MeshBasicMaterial({ map: panelTex, toneMapped: false, color: 0xffffff });
  const beamTex = canvasTex(64, 128, (g, w, h) => {
    const lg = g.createLinearGradient(0, 0, 0, h);
    lg.addColorStop(0, 'rgba(240,248,255,0.62)');
    lg.addColorStop(0.42, 'rgba(226,241,255,0.22)');
    lg.addColorStop(1, 'rgba(216,236,255,0)');
    g.fillStyle = lg; g.fillRect(0, 0, w, h);
  });
  const beamMat = new THREE.MeshBasicMaterial({ map: beamTex, transparent: true, opacity: 0.075, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false });
  const beamGeo = new THREE.CylinderGeometry(0.42, 1.55, 7.2, 14, 1, true);
  const beams = new THREE.InstancedMesh(beamGeo, beamMat, 12);
  let beamI = 0;
  const setBeam = (x, yTop, z, sx, sy, sz) => {
    pos.set(x, yTop - 7.2 * sy / 2, z); q.identity(); sc.set(sx, sy, sz);
    m4.compose(pos, q, sc); beams.setMatrixAt(beamI++, m4);
  };
  for (let i = -1; i <= 1; i++) {
    for (let j = -1; j <= 1; j++) {
      const x = i * 5.6, z = j * 5.2;
      setBeam(x, 11.24, z, 1.15, 1.0, 1.0);
    }
  }
  /* v1.28.65 — 라인등 패널·하우징 9+9개 개별 메시 → InstancedMesh 1+1콜 */
  const lightPanels = new THREE.InstancedMesh(new THREE.BoxGeometry(2.6, 0.09, 0.62), lightPanelMat, 9);
  const lightHousings = new THREE.InstancedMesh(new THREE.BoxGeometry(2.9, 0.24, 0.9), trussMat, 9);
  let lpI = 0;
  for (let i = -1; i <= 1; i++) {
    for (let j = -1; j <= 1; j++) {
      const x = i * 5.6, z = j * 5.2;
      q.identity(); sc.set(1, 1, 1);
      pos.set(x, 11.3, z); m4.compose(pos, q, sc); lightPanels.setMatrixAt(lpI, m4);
      pos.set(x, 11.5, z); m4.compose(pos, q, sc); lightHousings.setMatrixAt(lpI, m4);
      lpI++;
    }
  }
  lightPanels.instanceMatrix.needsUpdate = true;
  lightHousings.instanceMatrix.needsUpdate = true;
  group.add(lightPanels, lightHousings);
  // 백월 하이베이 3등 아래 빛 기둥(조금 좁고 짧게)
  for (const x of [-6.4, 0, 6.4]) setBeam(x, 10.78, 12.5, 0.72, 0.86, 0.72);
  beams.instanceMatrix.needsUpdate = true;
  beams.frustumCulled = false;
  beams.renderOrder = 2;
  group.add(beams);

  /* ---------- v1.13 — 상단 공간감: 백월 천장 트러스 · 조명 반사광 ----------
   * 3인칭 세로 화면에서 늘 보이는 z≈9~13 구역의 천장이 검게 비어 보여,
   * 매다는 트러스(현수재·사재)와 하이베이 조명, 벽면 반사광을 은은하게 얹었습니다.
   * 실제로 밝히는 광원은 늘리지 않고 발광면·애디티브 후광만 써서 프레임 비용을 지켰습니다. */
  const trussHiMat = new THREE.MeshStandardMaterial({ color: 0xa8bcc7, metalness: 0.5, roughness: 0.42 });
  const haloTex = canvasTex(128, 128, (g, w, h) => {
    const rg = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    rg.addColorStop(0, 'rgba(255,247,226,0.95)');
    rg.addColorStop(0.28, 'rgba(255,240,205,0.42)');
    rg.addColorStop(0.62, 'rgba(210,235,255,0.13)');
    rg.addColorStop(1, 'rgba(180,220,255,0)');
    g.fillStyle = rg; g.fillRect(0, 0, w, h);
  });
  // 코트 뒤쪽(백월) 천장을 가로지르는 트러스 2열 + 상현재 + 사재 + 현수재
  /* v1.28.65 — 36개 개별 메시 → InstancedMesh 1콜(단위 박스를 행렬로 늘여 빔·상현재·사재·현수재를 모두 그림) */
  const hiTruss = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), trussHiMat, 36);
  let htI = 0;
  const _hte = new THREE.Euler();
  const _htq = new THREE.Quaternion();
  const htAdd = (x, y, z, sx, sy, sz, rz) => {
    _hte.set(0, 0, rz || 0); _htq.setFromEuler(_hte);
    pos.set(x, y, z); sc.set(sx, sy, sz);
    m4.compose(pos, _htq, sc); hiTruss.setMatrixAt(htI++, m4);
  };
  for (const z of [9.9, 12.5]) {
    htAdd(0, 11.12, z, 27, 0.15, 0.15, 0);
    htAdd(0, 11.66, z, 27, 0.055, 0.055, 0);
    for (let i = -4; i <= 4; i++) htAdd(i * 3.0, 11.39, z, 0.045, 0.6, 0.045, i % 2 ? 0.52 : -0.52);
    for (let i = -3; i <= 3; i++) htAdd(i * 4.2, 11.83, z, 0.036, 0.55, 0.036, 0);
  }
  hiTruss.instanceMatrix.needsUpdate = true;
  group.add(hiTruss);
  // 하이베이 조명 — 백월 앞 천장에 매단 3등. 갓·발광면·은은한 후광 + 벽면 반사광
  const bulbMat = new THREE.MeshBasicMaterial({ color: 0xfff4dc, toneMapped: false });
  const shadeMat = new THREE.MeshStandardMaterial({ color: 0xb9cad3, metalness: 0.6, roughness: 0.4, side: THREE.DoubleSide });
  const haloMat = new THREE.SpriteMaterial({ map: haloTex, transparent: true, opacity: 0.16, blending: THREE.AdditiveBlending, depthWrite: false });
  const wallHaloMat = new THREE.SpriteMaterial({ map: haloTex, transparent: true, opacity: 0.09, blending: THREE.AdditiveBlending, depthWrite: false });
  for (const x of [-6.4, 0, 6.4]) {
    const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.016, 1.0, 6), trussHiMat);
    stem.position.set(x, 11.5, 12.5);
    group.add(stem);
    const shade = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.44, 0.3, 16, 1, true), shadeMat);
    shade.position.set(x, 10.92, 12.5);
    group.add(shade);
    const bulb = new THREE.Mesh(new THREE.CircleGeometry(0.33, 16), bulbMat);
    bulb.rotation.x = -Math.PI / 2;
    bulb.position.set(x, 10.79, 12.5);
    group.add(bulb);
    const halo = new THREE.Sprite(haloMat);
    halo.scale.set(4.0, 4.0, 1);
    halo.position.set(x, 10.72, 12.5);
    group.add(halo);
    /* v1.28.65 — 벽면 반사광 스프라이트는 새 채광창 밴드 뒤가 돼 제거(3콜 절약) */
  }
  // 상단 벽면 반사 띠 — LED 라인 빛이 위로 번지는 느낌 (보이지 않는 쪽 벽은 생략)
  const spillTex = canvasTex(64, 128, (g, w, h) => {
    const lg = g.createLinearGradient(0, h, 0, 0);
    lg.addColorStop(0, 'rgba(207,234,255,0.30)');
    lg.addColorStop(0.34, 'rgba(207,234,255,0.10)');
    lg.addColorStop(1, 'rgba(207,234,255,0)');
    g.fillStyle = lg; g.fillRect(0, 0, w, h);
  });
  const spillMat = new THREE.MeshBasicMaterial({ map: spillTex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0.55 });
  for (const zc of [-13.58]) {
    const spill = new THREE.Mesh(new THREE.PlaneGeometry(29, 1.12), spillMat);
    spill.position.set(0, 11.56, zc);
    spill.rotation.y = zc > 0 ? Math.PI : 0;
    group.add(spill);
  }
  // 천장 반사광 — 조명 아래 천장면이 완전히 검게 죽지 않도록 아주 옅은 빛 웅덩이
  const ceilGlowTex = canvasTex(512, 512, (g, w, h) => {
    const pool = (u, v, r, a) => {
      const rg = g.createRadialGradient(u * w, v * h, 0, u * w, v * h, r);
      rg.addColorStop(0, 'rgba(224,240,255,' + a + ')');
      rg.addColorStop(0.45, 'rgba(150,200,235,' + (a * 0.3).toFixed(3) + ')');
      rg.addColorStop(1, 'rgba(130,180,225,0)');
      g.fillStyle = rg;
      g.beginPath(); g.arc(u * w, v * h, r, 0, TAU); g.fill();
    };
    for (const u of [0.313, 0.5, 0.687]) for (const v of [0.327, 0.5, 0.673]) pool(u, v, 52, 0.42);
    for (const u of [0.287, 0.5, 0.713]) for (const v of [0.083, 0.917]) pool(u, v, 46, 0.33);
    // 조명 열을 따라 천장에 길게 번지는 반사광 (세로 띠)
    for (const u of [0.313, 0.5, 0.687]) {
      g.save();
      g.translate(u * w, h / 2);
      g.scale(0.3, 2.6);
      const rg = g.createRadialGradient(0, 0, 0, 0, 0, 170);
      rg.addColorStop(0, 'rgba(170,210,240,0.14)');
      rg.addColorStop(0.55, 'rgba(140,190,225,0.05)');
      rg.addColorStop(1, 'rgba(120,170,210,0)');
      g.fillStyle = rg;
      g.beginPath(); g.arc(0, 0, 170, 0, TAU); g.fill();
      g.restore();
    }
  });
  const ceilGlow = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshBasicMaterial({
    map: ceilGlowTex, transparent: true, opacity: 0.22, blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  ceilGlow.rotation.x = Math.PI / 2;
  ceilGlow.position.y = 11.985;
  group.add(ceilGlow);

  /* ---------- 소품 ---------- */
  // 심판 의자
  const chairMat = new THREE.MeshStandardMaterial({ color: 0x1b2a33, metalness: 0.45, roughness: 0.45 });
  const chair = new THREE.Group();
  const seat = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.08, 0.45), chairMat);
  seat.position.y = 1.35;
  chair.add(seat);
  const back = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.6, 0.06), chairMat);
  // v1.12 — 등받이는 심판 등 뒤(코트 반대쪽)로. (예전엔 코트 쪽이라 심판 몸을 가렸습니다)
  back.position.set(0, 1.66, -0.2);
  chair.add(back);
  for (const px of [-0.2, 0.2]) {
    for (const pz of [-0.18, 0.18]) {
      const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 1.3, 8), chairMat);
      leg.position.set(px, 0.65, pz);
      chair.add(leg);
    }
  }
  // v1.12 — 심판 의자를 세로 3인칭 화면 안(코트 밖 x≈3.58m)으로 당겼습니다.
  //  (v1.11까지는 x=4.5m 라 390×844 화면에서 늘 잘려 나갔습니다)
  chair.position.set(3.58, 0, 3.05);
  chair.rotation.y = -Math.PI / 2;
  group.add(chair);

  // 심판석 — 의자에 앉은 심판 + 스코어 데스크 (v1.10)
  const judgeSkin = new THREE.MeshStandardMaterial({ color: 0xc99a6e, roughness: 0.75 });
  const judgeShirt = new THREE.MeshStandardMaterial({ color: 0xe8edf2, roughness: 0.7 });
  const judgeDark = new THREE.MeshStandardMaterial({ color: 0x1b2733, roughness: 0.8 });
  const judge = new THREE.Group();
  const jTorso = new THREE.Mesh(new THREE.CapsuleGeometry(0.155, 0.30, 4, 12), judgeShirt);
  jTorso.position.y = 1.60;
  const jHead = new THREE.Mesh(new THREE.SphereGeometry(0.105, 12, 10), judgeSkin);
  jHead.position.y = 1.87;
  const jHair = new THREE.Mesh(new THREE.SphereGeometry(0.108, 12, 8, 0, Math.PI * 2, 0, Math.PI * 0.55), judgeDark);
  jHair.position.y = 1.885;
  const jArmL = new THREE.Mesh(new THREE.CapsuleGeometry(0.038, 0.26, 3, 8), judgeShirt);
  jArmL.position.set(-0.19, 1.58, 0.06); jArmL.rotation.x = -0.75;
  const jArmR = new THREE.Mesh(new THREE.CapsuleGeometry(0.038, 0.26, 3, 8), judgeShirt);
  jArmR.position.set(0.19, 1.58, 0.06); jArmR.rotation.x = -0.75;
  judge.add(jTorso, jHead, jHair, jArmL, jArmR);
  const desk = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.05, 0.34), chairMat);
  desk.position.set(0, 1.42, 0.30);
  judge.add(desk);
  const tablet = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.015, 0.16), new THREE.MeshStandardMaterial({
    color: 0x0d1a14, emissive: 0x9fe870, emissiveIntensity: 0.55, roughness: 0.5,
  }));
  tablet.position.set(0, 1.455, 0.30); tablet.rotation.x = -0.28;
  judge.add(tablet);
  judge.position.set(3.58, 0, 3.05);
  judge.rotation.y = -Math.PI / 2;
  group.add(judge);

  /* ---------- v1.12 코트 사이드 소품 (벤치·수건·가방·셔틀통·쿨러) ----------
   *  세로 3인칭 화면은 코트 폭이 화면을 꽉 채워 x가 3.4m를 넘으면 프레임 밖으로 나갑니다.
   *  그래서 소품은 '보이는 띠'(x 3.36~3.64m · z 1.4~6.6m) 안에 낮게(≤0.85m) 앉혔습니다.
   *  · 내 이동 한계는 ±3.4m, 상대 AI도 이 구간에서 3.2m로 막아 두어 부딪히지 않습니다.
   *  · 카메라와 선수를 가리지 않도록 모두 사이드라인 바깥, 무릎~허리 높이입니다. */
  const propMetal = new THREE.MeshStandardMaterial({ color: 0x23303a, metalness: 0.55, roughness: 0.45 });
  const propWood = new THREE.MeshStandardMaterial({ color: 0x5b4636, roughness: 0.72, metalness: 0.04 });
  const propWhite = new THREE.MeshStandardMaterial({ color: 0xeef2ea, roughness: 0.82 });
  const propLime = new THREE.MeshStandardMaterial({ color: 0xd6ff4f, roughness: 0.7, emissive: 0x2a3a08, emissiveIntensity: 0.35 });
  const propBag = new THREE.MeshStandardMaterial({ color: 0x1b2a44, roughness: 0.66, metalness: 0.08 });
  const propCork = new THREE.MeshStandardMaterial({ color: 0xf4f6ee, roughness: 0.8 });
  const propFeather = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.92, transparent: true, opacity: 0.95, side: THREE.DoubleSide });
  const propGlass = new THREE.MeshStandardMaterial({ color: 0xdff3ea, roughness: 0.18, metalness: 0.05, transparent: true, opacity: 0.32 });

  const makeShuttle = (s) => {
    const g = new THREE.Group();
    const sc = s || 1;
    const cork = new THREE.Mesh(new THREE.SphereGeometry(0.0125 * sc, 8, 6), propCork);
    cork.scale.y = 1.2;
    g.add(cork);
    const skirt = new THREE.Mesh(new THREE.CylinderGeometry(0.021 * sc, 0.0135 * sc, 0.05 * sc, 10, 1, true), propFeather);
    skirt.position.y = 0.033 * sc;
    g.add(skirt);
    return g;
  };

  // ① 심판 데스크 위 셔틀통 — 새 셔틀콕이 꽂힌 통 (심판이 교체해 주는 그 통)
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.058, 0.058, 0.30, 14, 1, true), propGlass);
  tube.position.set(0.16, 1.445 + 0.15, 0.30);
  judge.add(tube);
  const tubeCap = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.02, 14), propWhite);
  tubeCap.position.set(0.16, 1.445, 0.30);
  judge.add(tubeCap);
  for (let i = 0; i < 5; i++) {
    const sh2 = makeShuttle(1);
    sh2.position.set(0.16, 1.455 + 0.055 + i * 0.052, 0.30);
    sh2.rotation.x = Math.PI;                 // 통 안에서는 깃이 위로
    judge.add(sh2);
  }

  // ② 선수 벤치 — 수건·가방·물병이 놓인 팀 벤치 (파 엔드 사이드)
  const bench = new THREE.Group();
  const bSeat = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.055, 0.92), propWood);
  bSeat.position.y = 0.44;
  bSeat.castShadow = true;
  bench.add(bSeat);
  for (const bz of [-0.34, 0.34]) {
    const legA = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.44, 0.05), propMetal);
    legA.position.set(0.11, 0.22, bz);
    const legB = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.44, 0.05), propMetal);
    legB.position.set(-0.11, 0.22, bz);
    bench.add(legA, legB);
    const shelf = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.028, 0.05), propMetal);
    shelf.position.set(0, 0.18, bz);
    bench.add(shelf);
  }
  // 벤치 위 수건 두 장 (밝은 색 + 라임 라인)
  const towelA = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.035, 0.28), propWhite);
  towelA.position.set(0, 0.485, 0.24);
  towelA.rotation.y = 0.06;
  bench.add(towelA);
  const towelStripe = new THREE.Mesh(new THREE.BoxGeometry(0.225, 0.012, 0.045), propLime);
  towelStripe.position.set(0, 0.502, 0.24);
  bench.add(towelStripe);
  const towelB = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.03, 0.24), propWhite);
  towelB.position.set(0.01, 0.478, -0.24);
  towelB.rotation.y = -0.12;
  bench.add(towelB);
  // 라켓 가방 — 벤치 옆에 세워 둔 장비 가방
  const bag = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.30, 0.46), propBag);
  bag.position.set(0.0, 0.60, 0.02);
  bag.rotation.z = 0.03;
  bag.castShadow = true;
  bench.add(bag);
  const bagStripe = new THREE.Mesh(new THREE.BoxGeometry(0.165, 0.05, 0.462), propLime);
  bagStripe.position.set(0, 0.66, 0.02);
  bench.add(bagStripe);
  const bagHandle = new THREE.Mesh(new THREE.TorusGeometry(0.055, 0.012, 6, 12, Math.PI), propBag);
  bagHandle.position.set(0, 0.755, 0.02);
  bagHandle.rotation.y = Math.PI / 2;
  bench.add(bagHandle);
  // 물병 두 개
  [[-0.09, -0.36], [0.10, -0.33]].forEach(([bx, bz], i) => {
    const bottle = new THREE.Mesh(new THREE.CylinderGeometry(0.026, 0.028, 0.17, 10), propWhite);
    bottle.position.set(bx, 0.55, bz);
    bench.add(bottle);
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.02, 0.028, 8), i ? propLime : propMetal);
    cap.position.set(bx, 0.65, bz);
    bench.add(cap);
  });
  bench.position.set(3.5, 0, 4.35);          // 등받이 없이 코트를 보는 방향(길이 = 코트 방향)
  group.add(bench);

  // 벤치 옆 셔틀 바구니 — 랠리용 셔틀콕이 담긴 낮은 크레이트
  const crate = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.15, 0.26), propMetal);
  crate.position.set(3.5, 0.075, 3.5);
  group.add(crate);
  const crateIn = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.03, 0.22), propCork);
  crateIn.position.set(3.5, 0.145, 3.5);
  group.add(crateIn);
  /* v1.28.65 — 셔틀 바구니 셔틀콕 6개: 그룹×2메시 = 12콜 → 코르크·깃통 InstancedMesh 2콜 */
  {
    const cGeo = new THREE.SphereGeometry(0.0125 * 1.15, 8, 6);
    const sGeo = new THREE.CylinderGeometry(0.021 * 1.15, 0.0135 * 1.15, 0.05 * 1.15, 10, 1, true);
    const corkI = new THREE.InstancedMesh(cGeo, propCork, 6);
    const skirtI = new THREE.InstancedMesh(sGeo, propFeather, 6);
    for (let i = 0; i < 6; i++) {
      const bx = 3.5 + (i % 3 - 1) * 0.055, bz = 3.5 + (Math.floor(i / 3) - 0.5) * 0.07;
      q.setFromEuler(new THREE.Euler(0, 0, (i % 2 ? 1 : -1) * 0.18));
      sc.set(1, 1, 1);
      pos.set(bx, 0.16, bz); m4.compose(pos, q, sc); corkI.setMatrixAt(i, m4);
      pos.set(bx, 0.16 + 0.033 * 1.15, bz); m4.compose(pos, q, sc); skirtI.setMatrixAt(i, m4);
    }
    corkI.instanceMatrix.needsUpdate = true; skirtI.instanceMatrix.needsUpdate = true;
    group.add(corkI, skirtI);
  }

  // ③ 반대편 사이드 — 쿨러 박스 + 접힌 수건 (멀리서도 흰 점으로 경기장 디테일이 보이게)
  const cooler = new THREE.Group();
  const coolerBody = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.26, 0.44), new THREE.MeshStandardMaterial({ color: 0x1d4f7a, roughness: 0.6 }));
  coolerBody.position.y = 0.13;
  coolerBody.castShadow = true;
  cooler.add(coolerBody);
  const coolerLid = new THREE.Mesh(new THREE.BoxGeometry(0.30, 0.05, 0.46), propWhite);
  coolerLid.position.y = 0.285;
  cooler.add(coolerLid);
  const coolerTowel = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.03, 0.22), propWhite);
  coolerTowel.position.set(0, 0.325, -0.06);
  coolerTowel.rotation.y = 0.18;
  cooler.add(coolerTowel);
  cooler.position.set(-3.5, 0, 4.95);
  group.add(cooler);

  const icebox = new THREE.Group();
  const iceBox = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.28, 0.3), propMetal);
  iceBox.position.y = 0.14;
  icebox.add(iceBox);
  const iceTowel = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.03, 0.26), propWhite);
  iceTowel.position.y = 0.30;
  icebox.add(iceTowel);
  const iceBottle = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.032, 0.2, 10), propLime);
  iceBottle.position.set(0.06, 0.40, 0.04);
  icebox.add(iceBottle);
  icebox.position.set(-3.5, 0, 3.45);
  group.add(icebox);

  // 사이드 펜스 — 코트 옆 낮은 광고 펜스로 경기장 깊이를 만듭니다
  const fenceTex = canvasTex(512, 128, (g, w, h) => {
    g.fillStyle = '#0a1a15'; g.fillRect(0, 0, w, h);
    const grd = g.createLinearGradient(0, 0, 0, h);
    grd.addColorStop(0, 'rgba(214,255,79,0.14)');
    grd.addColorStop(0.16, 'rgba(214,255,79,0)');
    g.fillStyle = grd; g.fillRect(0, 0, w, h);
    g.fillStyle = 'rgba(214,255,79,0.82)';
    g.font = '800 46px "Apple SD Gothic Neo", "Noto Sans KR", "Noto Sans CJK KR", Arial, "Liberation Sans", sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('COURT SMASH', w / 2, h / 2 + 2);
    g.strokeStyle = 'rgba(255,255,255,0.16)';
    g.lineWidth = 4; g.strokeRect(6, 6, w - 12, h - 12);
  });
  const fenceMat = new THREE.MeshStandardMaterial({
    map: fenceTex, emissive: 0x1b3a2a, emissiveIntensity: 0.35, roughness: 0.62, side: THREE.DoubleSide,
  });
  const fencePostMat = new THREE.MeshStandardMaterial({ color: 0x1a2420, metalness: 0.5, roughness: 0.45 });
  /* v1.28.65 — 사이드 펜스 판 20장 + 기둥 20개 + 가로대 2개 = 42개 개별 메시 → InstancedMesh 3콜 */
  const fenceGeo = new THREE.PlaneGeometry(1.55, 0.72);
  const fencePl = new THREE.InstancedMesh(fenceGeo, fenceMat, 20);
  const fencePo = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.022, 0.022, 0.86, 8), fencePostMat, 20);
  const fenceRail = new THREE.InstancedMesh(new THREE.BoxGeometry(0.055, 0.045, 15.9), fencePostMat, 2);
  let fPi = 0, fQi = 0;
  for (const side of [-1, 1]) {
    for (let i = 0; i < 10; i++) {
      const z = -7.2 + i * 1.58;
      q.setFromEuler(new THREE.Euler(0, side > 0 ? -Math.PI / 2 : Math.PI / 2, 0));
      sc.set(1, 1, 1);
      pos.set(side * 4.18, 0.40, z); m4.compose(pos, q, sc); fencePl.setMatrixAt(fPi++, m4);
      q.identity();
      pos.set(side * 4.18, 0.43, z - 0.79); m4.compose(pos, q, sc); fencePo.setMatrixAt(fQi++, m4);
    }
    q.identity(); sc.set(1, 1, 1);
    pos.set(side * 4.18, 0.80, 0); m4.compose(pos, q, sc); fenceRail.setMatrixAt(side > 0 ? 1 : 0, m4);
  }
  fencePl.instanceMatrix.needsUpdate = true;
  fencePo.instanceMatrix.needsUpdate = true;
  fenceRail.instanceMatrix.needsUpdate = true;
  group.add(fencePl, fencePo, fenceRail);

  // 라인저지 — 파 엔드 양옆에 선 심판
  const lineJudge = (x, z, face) => {
    const g2 = new THREE.Group();
    const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.15, 0.34, 4, 10), judgeShirt);
    body.position.y = 1.15;
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.10, 12, 10), judgeSkin);
    head.position.y = 1.52;
    const shorts = new THREE.Mesh(new THREE.CapsuleGeometry(0.145, 0.16, 4, 10), judgeDark);
    shorts.position.y = 0.80;
    const legL = new THREE.Mesh(new THREE.CapsuleGeometry(0.052, 0.44, 3, 8), judgeDark);
    legL.position.set(-0.075, 0.45, 0);
    const legR = new THREE.Mesh(new THREE.CapsuleGeometry(0.052, 0.44, 3, 8), judgeDark);
    legR.position.set(0.075, 0.45, 0);
    g2.add(body, head, shorts, legL, legR);
    g2.position.set(x, 0, z);
    g2.rotation.y = face;
    group.add(g2);
  };
  lineJudge(-4.9, -7.9, 0.6);
  lineJudge(4.9, 7.9, Math.PI + 0.6);

  // 라인저지 의자 2개
  [[-4.6, -7.4], [4.6, 7.4]].forEach((p) => {
    const c2 = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.45, 0.36), chairMat);
    c2.position.set(p[0], 0.22, p[1]);
    group.add(c2);
  });

  /* ---------- v1.28.65 — 파 엔드 다층 관중석 배경 · 채광창 밴드 · 아치 트러스 · 사선 햇빛 ----------
   *  기존: 민트 블록 5단 계단 + 파스텔 캡슐 관중 70명(개별 메시 8콜)
   *  → 2048×512 일러스트 관중석 배경(1콜) + 채광창 밴드(1콜) + 아치 트러스 인스턴스(1콜) + 사선 햇빛 인스턴스(1콜) */
  const stadiumTex = canvasTex(2048, 512, paintStadiumBackdrop);
  stadiumTex.anisotropy = 8;
  const stadium = new THREE.Mesh(
    new THREE.PlaneGeometry(25.6, 6.4),
    new THREE.MeshBasicMaterial({ map: stadiumTex, toneMapped: false })
  );
  stadium.position.set(0, 3.2, 12.6);
  stadium.rotation.y = Math.PI;
  stadium.name = 'stadium-backdrop';
  group.add(stadium);

  const skyTex = canvasTex(2048, 512, paintSkyBand);
  skyTex.anisotropy = 4;
  const skyBand = new THREE.Mesh(
    new THREE.PlaneGeometry(27.6, 6.3),
    new THREE.MeshBasicMaterial({ map: skyTex, toneMapped: false })
  );
  skyBand.position.set(0, 9.15, 13.15);
  skyBand.rotation.y = Math.PI;
  skyBand.name = 'skylight-band';
  group.add(skyBand);

  /* 천장 아치 트러스 — 2열(z=12.95 · 11.75). 단위 박스 1개를 행렬로 늘여 상현·하현·수직재를 한 콜에 */
  const archMat = new THREE.MeshStandardMaterial({ color: 0x1b3f69, metalness: 0.5, roughness: 0.46 });
  const ARCH_HALF = 13.8, ARCH_BASE = 7.15, ARCH_RISE = 2.55;
  const archShape = (x) => 1 - Math.pow(x / ARCH_HALF, 2);
  const archY = (x) => ARCH_BASE + ARCH_RISE * archShape(x);
  const ARCH_SEG = 22;
  const archTruss = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), archMat, 2 * (ARCH_SEG * 2 + ARCH_SEG / 2 + 1));
  let acI = 0;
  const _ae = new THREE.Euler(), _aq = new THREE.Quaternion();
  const archBar = (x0, y0, x1, y1, z, th) => {
    const len = Math.hypot(x1 - x0, y1 - y0);
    _ae.set(0, 0, Math.atan2(y1 - y0, x1 - x0)); _aq.setFromEuler(_ae);
    pos.set((x0 + x1) / 2, (y0 + y1) / 2, z); sc.set(len + 0.02, th, th);
    m4.compose(pos, _aq, sc); archTruss.setMatrixAt(acI++, m4);
  };
  for (const z of [12.95, 11.75]) {
    const x0 = -ARCH_HALF, step = (2 * ARCH_HALF) / ARCH_SEG;
    for (let i = 0; i < ARCH_SEG; i++) {
      const xa = x0 + i * step, xb = xa + step;
      archBar(xa, archY(xa), xb, archY(xb), z, 0.14);
      archBar(xa, archY(xa) - 0.5 * archShape(xa), xb, archY(xb) - 0.5 * archShape(xb), z, 0.085);
    }
    for (let i = 0; i <= ARCH_SEG; i += 2) {
      const x = x0 + i * step;
      archBar(x, archY(x) - 0.5 * archShape(x), x, archY(x), z, 0.05);
    }
  }
  archTruss.instanceMatrix.needsUpdate = true;
  archTruss.name = 'arch-truss';
  group.add(archTruss);

  /* 사선 햇빛(God rays) — 채광창 왼쪽 위에서 관중석·코트 뒤로 내리쬐는 반투명 그라디언트 5장(인스턴스 1콜) */
  const rayTex = canvasTex(128, 256, (g, w, h) => {
    const gx = g.createLinearGradient(0, 0, w, 0);
    gx.addColorStop(0, 'rgba(255,250,236,0)'); gx.addColorStop(0.38, 'rgba(255,252,240,0.55)');
    gx.addColorStop(0.5, 'rgba(255,253,244,0.95)'); gx.addColorStop(0.62, 'rgba(255,252,240,0.55)');
    gx.addColorStop(1, 'rgba(255,250,236,0)');
    g.fillStyle = gx; g.fillRect(0, 0, w, h);
    const gy = g.createLinearGradient(0, 0, 0, h);
    gy.addColorStop(0, 'rgba(0,0,0,0)'); gy.addColorStop(0.1, 'rgba(0,0,0,1)'); gy.addColorStop(0.55, 'rgba(0,0,0,0.55)'); gy.addColorStop(1, 'rgba(0,0,0,0)');
    g.globalCompositeOperation = 'destination-in'; g.fillStyle = gy; g.fillRect(0, 0, w, h);
    g.globalCompositeOperation = 'source-over';
  });
  const rayMat = new THREE.MeshBasicMaterial({ map: rayTex, transparent: true, opacity: 0.3, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, fog: false });
  const RAY_DEFS = [
    [4.6, 10.6, -0.9, 2.2, 2.6],
    [2.8, 10.4, -2.2, 3.3, 1.7],
    [6.0, 10.0, 0.8, 3.6, 1.5],
    [1.2, 10.2, -3.6, 4.4, 2.0],
    [3.8, 10.2, -4.6, 1.4, 1.2],
  ];
  const rays = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), rayMat, RAY_DEFS.length);
  RAY_DEFS.forEach((d, i) => {
    const [tx, ty, bx, by, ww] = d;
    const dx = tx - bx, dy = ty - by, L = Math.hypot(dx, dy);
    _ae.set(0, 0, Math.atan2(-dx, dy)); _aq.setFromEuler(_ae);
    pos.set((tx + bx) / 2, (ty + by) / 2, 11.95 + i * 0.05); sc.set(ww, L, 1);
    m4.compose(pos, _aq, sc); rays.setMatrixAt(i, m4);
  });
  rays.instanceMatrix.needsUpdate = true;
  rays.renderOrder = 3;
  rays.frustumCulled = false;
  rays.name = 'god-rays';
  group.add(rays);

  /* 파 엔드 관중 데이터 — 3D 메시는 배경 일러스트로 대체했지만, 단계별 인원·서 있는 비율 통계용으로 유지 */
  const farCrowdN = 70;
  const farCells = [];
  for (let r = 0; r < rows; r++) for (let i = 0; i < 22; i++) farCells.push([r, i]);
  let fSeed = 20261224;
  const fRnd = () => { fSeed = (fSeed * 1664525 + 1013904223) >>> 0; return fSeed / 4294967296; };
  for (let i = farCells.length - 1; i > 0; i--) {
    const j = Math.floor(fRnd() * (i + 1));
    const t = farCells[i]; farCells[i] = farCells[j]; farCells[j] = t;
  }
  for (let i = 0; i < farCrowdN; i++) {
    const r = farCells[i][0], ci = farCells[i][1];
    const stand = fRnd() < 0.3;
    for (let k = 0; k < 9; k++) fRnd();        // 원래 난수 소비 순서(키·폭·흔들림 개성값) 유지
    const x = -7.7 + ci * 0.72, z = 8.5 + r * 0.72;
    farAgents.push({ idx: i, x, z, stand, col: crowdCols[(i * 7 + r * 5 + ci) % crowdCols.length] });
  }

  /* ---------- 관중 애니메이션 (v1.28.43) ----------
   *  · 평상시: 앉은 채 아주 작게 좌우로 흔들림(sway) · 숨쉬는 정도의 미세한 위아래.
   *  · 득점 환호(cheer): crowdCheer 가 1 → 지수 감쇠하며 일부가 팔을 들고 가볍게 튑니다.
   *  · 30Hz 로만 행렬을 다시 쓰고, 팔 메시는 환호 중에만 count>0 (평상시 드로우콜 0). */
  /* v1.28.65 — 파 엔드 관중은 배경 일러스트로 대체(3D 몸이 없으므로 응원 팔은 사이드 스탠드 관중만) */
  const armAgents = [];
  for (const a of nearAgents) if (a.idx % 3 === 0) armAgents.push({ a, grp: 0 });
  const arms = new THREE.InstancedMesh(armGeo, armMat, armAgents.length * 2);
  arms.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  armAgents.forEach((e, k) => {
    tmpC.setHex(e.a.col);
    arms.setColorAt(k * 2, tmpC); arms.setColorAt(k * 2 + 1, tmpC);
  });
  if (arms.instanceColor) arms.instanceColor.needsUpdate = true;
  arms.count = 0;
  arms.frustumCulled = false;
  group.add(arms);
  let visNear = crowdN, visFar = farCrowdN;
  let crowdT = 0, crowdCheer = 0, crowdAcc = 1;
  const _cp = new THREE.Vector3(), _cs = new THREE.Vector3(), _ce = new THREE.Euler(), _cq = new THREE.Quaternion(), _cm = new THREE.Matrix4();
  function poseCrowd(t, ck) {
    {                                   // v1.28.65 — 사이드 스탠드 3D 관중(파 엔드 70명은 일러스트 배경으로 대체)
      const agents = nearAgents;
      const bodyM = crowd;
      const headM = heads;
      const lim = visNear;
      for (let i = 0; i < agents.length && i < lim; i++) {
        const a = agents[i];
        const sway = Math.sin(t * 1.45 + a.ph) * a.swayAmp + Math.sin(t * 3.3 + a.ph * 1.7) * a.swayAmp * 0.4
          + Math.sin(t * 9.0 + a.ph * 2.1) * 0.09 * ck * (a.stand ? 1 : 0.5);
        const jump = ck > 0.01 ? Math.max(0, Math.sin(t * 8.2 + a.ph * 2.6)) * 0.075 * ck * a.jumpAmp * (a.stand ? 1.5 : 0.7) : 0;
        const bob = Math.sin(t * 1.15 + a.ph * 0.8) * 0.005 + jump;
        _ce.set(0, a.ry, sway, 'YXZ'); _cq.setFromEuler(_ce);
        _cp.set(a.x, a.y + bob, a.z);
        _cs.set(a.sx, a.sy, a.sz);
        _cm.compose(_cp, _cq, _cs);
        bodyM.setMatrixAt(i, _cm);
        // 머리 — 몸통 피벗 기준으로 흔들린 만큼만 수평 이동
        _cp.set(a.x - Math.sin(sway) * a.headDy, a.y + bob + Math.cos(sway) * a.headDy, a.z);
        _cs.set(a.headS, a.headS, a.headS);
        _cm.compose(_cp, _cq, _cs);
        headM.setMatrixAt(i, _cm);
      }
      bodyM.instanceMatrix.needsUpdate = true;
      headM.instanceMatrix.needsUpdate = true;
    }
    // 응원 팔 — 환호 중에만
    let ac = 0;
    if (ck > 0.02) {
      const raise = Math.min(1, ck * 1.6);
      for (const e of armAgents) {
        const a = e.a; const lim = e.grp === 0 ? visNear : visFar;
        if (a.idx >= lim) continue;
        const topY = a.y + a.sy * 0.34;
        const wave = Math.sin(t * 9.5 + a.ph * 2.2) * 0.32 * ck;
        const jump = Math.max(0, Math.sin(t * 8.2 + a.ph * 2.6)) * 0.075 * ck * a.jumpAmp * (a.stand ? 1.5 : 0.7);
        for (let s = -1; s <= 1; s += 2) {
          const dir = s;
          _ce.set(0, 0, dir * (0.30 + wave)); _cq.setFromEuler(_ce);
          _cp.set(a.x + dir * 0.17 * a.sx, topY + 0.02 + 0.18 * raise + jump, a.z);
          _cs.set(1, raise, 1);
          _cm.compose(_cp, _cq, _cs);
          arms.setMatrixAt(ac++, _cm);
        }
      }
    }
    arms.count = ac;
    if (ac) arms.instanceMatrix.needsUpdate = true;
  }
  poseCrowd(0, 0);

  // 파 엔드 대형 배너는 3인칭 시점에서 점수판과 겹쳐 '3D'만 떠 보여서 제거 (LED 보드가 대회 느낌을 냅니다)
  //  ※ v1.8 — 무대 단계마다 LED 문구가 바뀝니다.
  const ledTextures = {};
  /* v1.28.65 — 무대 LED 보드: 초록 판 → 딥 네이비 LED 도트 매트릭스(라임 제목 + 스카이블루 부제).
   *  관중석 배경의 발코니 LED 리본 한가운데(y 3.94)에 얹혀 무대 단계마다 문구가 바뀝니다. */
  const makeLed = (title, sub, accent) => canvasTex(1024, 160, (g, w, h) => {
    const bg = g.createLinearGradient(0, 0, 0, h);
    bg.addColorStop(0, '#0b2445'); bg.addColorStop(0.5, '#06162e'); bg.addColorStop(1, '#05111f');
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    g.fillStyle = 'rgba(110,160,220,0.10)';
    for (let y = 2; y < h; y += 3) for (let x = 1; x < w; x += 3) g.fillRect(x, y, 1, 1);
    g.fillStyle = 'rgba(79,195,247,0.75)'; g.fillRect(0, 4, w, 3); g.fillRect(0, h - 7, w, 3);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = accent || '#d6ff4f';
    g.shadowColor = accent || '#d6ff4f'; g.shadowBlur = 14;
    g.font = '900 74px "Apple SD Gothic Neo", "Noto Sans KR", "Noto Sans CJK KR", Arial, "Liberation Sans", sans-serif';
    g.fillText(title, w / 2, h * 0.39);
    g.shadowBlur = 0;
    g.fillStyle = '#b9d6f2';
    g.font = '700 30px "Apple SD Gothic Neo", "Noto Sans KR", "Noto Sans CJK KR", Arial, "Liberation Sans", sans-serif';
    g.fillText(sub, w / 2, h * 0.78);
    g.fillStyle = 'rgba(0,0,0,0.18)';
    for (let y = 0; y < h; y += 3) g.fillRect(0, y, w, 1);
  });
  ledTextures.school = makeLed('COURT SMASH', 'SCHOOL GYM · COURT A', '#d6ff4f');
  ledTextures.local = makeLed('지역 리그', 'LOCAL LEAGUE · ROUND 8', '#8fe1ff');
  ledTextures.national = makeLed('전국 대회', 'NATIONAL OPEN · COURT 1', '#ffd84a');
  ledTextures.arena = makeLed('ARENA NIGHT', 'COURT SMASH · ROUND 16', '#c6f24e');
  ledTextures.champ = makeLed('체전 결승', 'FINAL · CENTER COURT', '#f2c14e');
  const ledMat = new THREE.MeshBasicMaterial({ map: ledTextures.school, transparent: true, opacity: 0.86 });
  const led = new THREE.Mesh(new THREE.PlaneGeometry(4.4, 0.64), ledMat);
  led.position.set(0, 3.94, 12.52);
  led.rotation.y = Math.PI;
  led.name = 'stage-led';
  group.add(led);

  /* ---------- v1.28.43 — 코트사이드 전자 점수판 (실시간 점수) ----------
   *  파 엔드 왼쪽 코트 옆(펜스 끝과 관중석 사이)에 세운 스탠드형 점수판.
   *  setScore(me, ai) 가 캔버스 텍스처를 다시 그려 "YOU 3 : 2 AI" 를 실시간으로 바꿉니다
   *  (캔버스 512×224 · 1장 · 드로우콜 3개 추가). */
  const sbCanvas = document.createElement('canvas');
  sbCanvas.width = 512; sbCanvas.height = 224;
  const sbCtx = sbCanvas.getContext('2d');
  const sbTex = new THREE.CanvasTexture(sbCanvas);
  sbTex.colorSpace = THREE.SRGBColorSpace;
  sbTex.anisotropy = 4;
  let sbMe = 0, sbAi = 0;
  function drawScore(me, ai) {
    sbMe = me | 0; sbAi = ai | 0;
    const g = sbCtx, w = 512, h = 224;
    g.fillStyle = '#06100c'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#0d2119'; g.fillRect(8, 8, w - 16, h - 16);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.font = '800 38px "Apple SD Gothic Neo", "Noto Sans KR", Arial, sans-serif';
    g.fillStyle = '#9fb3ab'; g.fillText('YOU', 108, 52); g.fillText('AI', 404, 52);
    g.font = '900 112px Arial, "Noto Sans KR", sans-serif';
    g.fillStyle = '#d6ff4f'; g.fillText(String(Math.min(99, sbMe)), 108, 142);
    g.fillStyle = '#ff9a6b'; g.fillText(String(Math.min(99, sbAi)), 404, 142);
    g.fillStyle = '#e8f3ee'; g.font = '900 84px Arial, sans-serif'; g.fillText(':', 256, 132);
    g.fillStyle = 'rgba(214,255,79,0.28)'; g.fillRect(22, 196, w - 44, 4);
    sbTex.needsUpdate = true;
  }
  drawScore(0, 0);
  const sbGroup = new THREE.Group();
  const sbCase = new THREE.Mesh(new THREE.BoxGeometry(1.18, 0.58, 0.10), propMetal);
  sbGroup.add(sbCase);
  const sbFace = new THREE.Mesh(new THREE.PlaneGeometry(1.06, 0.46), new THREE.MeshBasicMaterial({ map: sbTex, toneMapped: false }));
  sbFace.position.z = 0.056;
  sbGroup.add(sbFace);
  const sbPole = new THREE.Mesh(new THREE.CylinderGeometry(0.028, 0.034, 1.26, 10), propMetal);
  sbPole.position.y = -0.92;
  sbGroup.add(sbPole);
  const sbBase = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.26, 0.05, 16), propMetal);
  sbBase.position.y = -1.57;
  sbGroup.add(sbBase);
  sbGroup.position.set(-4.78, 1.66, 7.72);
  sbGroup.rotation.y = Math.atan2(4.78, -7.72);     // 코트 중앙을 바라보게
  sbGroup.name = 'courtside-scoreboard';
  group.add(sbGroup);

  /* ---------- 무대 조명 (아레나·체전급) ---------- */
  const spotGroup = new THREE.Group();
  spotGroup.visible = false;
  scene.add(spotGroup);
  const spots = [];
  [[-4.2, -4.4], [4.2, -4.4], [-4.2, 4.4], [4.2, 4.4]].forEach((p, i) => {
    const sm = new THREE.MeshBasicMaterial({
      color: 0xbfe8ff, transparent: true, opacity: 0,
      blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide,
    });
    const cone = new THREE.Mesh(new THREE.ConeGeometry(1.75, 9.6, 24, 1, true), sm);
    cone.position.set(p[0] * 0.86, 6.6, p[1]);
    cone.rotation.z = -p[0] * 0.012;
    cone.rotation.x = p[1] * 0.012;
    spotGroup.add(cone);
    spots.push({ cone, mat: sm, phase: i * 1.7, x: p[0], z: p[1], baseOp: 0 });
  });

  /* ---------- 골드 트림 (체전급) ---------- */
  const goldGroup = new THREE.Group();
  goldGroup.visible = false;
  scene.add(goldGroup);
  const goldMat = new THREE.MeshBasicMaterial({ color: 0xf2c14e, transparent: true, opacity: 0.55 });
  [-1, 1].forEach((sx) => {
    const trim = new THREE.Mesh(new THREE.PlaneGeometry(0.16, 13.4), goldMat);
    trim.position.set(sx * (COURT.MAT.x - 0.12), 0.004, 0);
    trim.rotation.x = -Math.PI / 2;
    goldGroup.add(trim);
  });
  const goldRing = new THREE.Mesh(new THREE.RingGeometry(6.9, 7.05, 64), goldMat.clone());
  goldRing.rotation.x = -Math.PI / 2;
  goldRing.position.y = 0.006;
  goldGroup.add(goldRing);

  /* ---------- 무대 단계 적용 (v1.8: D조 → C조 → B조 → A조 → 체전급) ---------- */
  const STAGE_THEME = {
    school: {
      mat: 0x149558, wall: 0xc9e0e6, line: 0xffffff, lineE: 0.2, seat: 0x2a5f9e,
      crowd: 54, far: 28, led: 'school', ledOp: 0.86, key: 2.2, glow: 0xe8ffc8, glowI: 26,
      lamp: 0xfffaf0, lampI: 112, fog: 0xd6e6ee, spot: 0, gold: false, strip: 0.14,
    },
    local: {
      mat: 0x139055, wall: 0xc2dbe4, line: 0xffffff, lineE: 0.2, seat: 0x2c66aa,
      crowd: 88, far: 44, led: 'local', ledOp: 0.88, key: 2.3, glow: 0xdfffc4, glowI: 27,
      lamp: 0xfffdf6, lampI: 116, fog: 0xd6e6ee, spot: 0, gold: false, strip: 0.18,
    },
    national: {
      mat: 0x1f62a4, wall: 0xb5cedb, line: 0xffffff, lineE: 0.22, seat: 0x2f6fbe,
      crowd: 116, far: 56, led: 'national', ledOp: 0.9, key: 2.38, glow: 0xcfeaff, glowI: 28,
      lamp: 0xf4fbff, lampI: 118, fog: 0xd2e2f0, spot: 0, gold: false, strip: 0.24,
    },
    arena: {
      mat: 0x1f4f88, wall: 0xaec7d8, line: 0xffffff, lineE: 0.24, seat: 0x2b62a8,
      crowd: 150, far: 70, led: 'arena', ledOp: 0.92, key: 2.45, glow: 0xd8f0ff, glowI: 28,
      lamp: 0xf6fcff, lampI: 122, fog: 0xcfe0ee, spot: 0.1, gold: false, strip: 0.3,
    },
    champ: {
      mat: 0x11946c, wall: 0xbfdfd2, line: 0xfff8de, lineE: 0.26, seat: 0x1f7c72,
      crowd: 150, far: 70, led: 'champ', ledOp: 0.94, key: 2.52, glow: 0xfff2c8, glowI: 30,
      lamp: 0xfffdf4, lampI: 126, fog: 0xd8eae4, spot: 0.14, gold: true, strip: 0.34,
    },
  };
  let stageId = 'school';
  function setStage(id) {
    const th = STAGE_THEME[id] || STAGE_THEME.school;
    stageId = STAGE_THEME[id] ? id : 'school';
    matMat.color.setHex(th.mat);
    wallMat.color.setHex(th.wall);
    lineMat.color.setHex(th.line);
    lineMat.emissive.setHex(th.line);
    lineMat.emissiveIntensity = th.lineE;
    seatMat.color.setHex(th.seat);
    seatMat.emissiveIntensity = 0;
    if (ledTextures[th.led]) { ledMat.map = ledTextures[th.led]; ledMat.needsUpdate = true; }
    ledMat.opacity = th.ledOp;
    key.intensity = th.key;
    lampA.color.setHex(th.lamp); lampB.color.setHex(th.lamp);
    lampA.intensity = th.lampI; lampB.intensity = th.lampI;
    /* v1.28.19 — courtGlow 포인트 라이트 제거: 무대 색 기운은 헴라이트로 옮깁니다. */
    hemi.color.setHex(th.glow);
    if (scene.fog && scene.fog.color) scene.fog.color.setHex(th.fog);
    if (crowd) crowd.count = Math.min(crowdN, th.crowd);
    if (heads) heads.count = Math.min(crowdN, th.crowd);
    visNear = Math.min(crowdN, th.crowd);
    visFar = Math.min(farCrowdN, th.far);   // v1.28.65 — 파 엔드 3D 관중 메시 없음(일러스트 배경) · 통계값만 유지
    crowdAcc = 1;                       // 다음 updateStage 에서 새로 배치된 관중을 바로 반영
    stripMat.opacity = th.strip;
    spotGroup.visible = th.spot > 0;
    spots.forEach((s) => { s.baseOp = th.spot; s.mat.opacity = th.spot; });
    goldGroup.visible = !!th.gold;
    banner.material.opacity = th.gold ? 0.45 : 0.3;
    return stageId;
  }

  function updateStage(dt) {
    /* v1.28.43 — 관중 애니메이션: 30Hz 로만 행렬 갱신(평상시 흔들림 + 득점 환호 반응) */
    if (group.visible) {
      crowdT += dt;
      if (crowdCheer > 0) { crowdCheer *= Math.pow(0.16, dt); if (crowdCheer < 0.004) crowdCheer = 0; }
      crowdAcc += dt;
      if (crowdAcc >= 1 / 30) { poseCrowd(crowdT, crowdCheer); crowdAcc = 0; }
      /* v1.28.65 — 득점 환호 때 무대 LED 보드가 환하게 번쩍입니다(관중석 배경엔 3D 몸이 없으므로 LED가 반응) */
      const lk = 1 + 0.4 * crowdCheer;
      ledMat.color.setRGB(lk, lk, lk * 0.94);
    }
    if (!spotGroup.visible) return;
    for (const s of spots) {
      s.phase += dt * 0.55;
      s.cone.rotation.z = -s.x * 0.012 + Math.sin(s.phase) * 0.05;
      s.cone.rotation.x = s.z * 0.012 + Math.cos(s.phase * 0.8) * 0.04;
      s.mat.opacity = s.baseOp * (0.75 + Math.sin(s.phase * 1.6) * 0.25);
    }
  }
  /* v1.28.43 — 관중 환호(득점 반응) · 전자 점수판 */
  function cheer(v) {
    const c = v == null ? 1 : Math.max(0, Math.min(1, v));
    if (c <= 0) { crowdCheer = 0; arms.count = 0; } else crowdCheer = Math.max(crowdCheer, c);
    crowdAcc = 1;
    return crowdCheer;
  }
  function setScore(me, ai) { drawScore(me, ai); return { me: sbMe, ai: sbAi }; }
  cheer(0);

  // 벽면 라임 라인 (아레나 감성) — v1.28.65: 뒤쪽 벽만(파 엔드 +z는 관중석 배경 뒤)
  const stripMat = new THREE.MeshBasicMaterial({ color: 0x8fbf3a, transparent: true, opacity: 0.32 });
  [[-13.5, 0]].forEach(([z, ry]) => {
    const strip = new THREE.Mesh(new THREE.PlaneGeometry(17, 0.08), stripMat);
    strip.position.set(0, 3.2, z);
    strip.rotation.y = ry;
    group.add(strip);
  });

  /* ============================================================
   *  v1.26.2 — 코트 스킨 시스템 (실내 체육관 · 해변 · 나이트 네온)
   *  · 스킨마다 자기 코트·배경을 root 아래 별도 묶음으로 만들고, 보이는 하나만 렌더합니다.
   *  · 배경색·안개·조명은 스킨값으로 교체하고, 실내 체육관으로 돌아오면 급수 무대(setStage)를
   *    다시 입힙니다(급수별 매트·벽·관중 색은 그대로 유지).
   * ============================================================ */
  /* v1.28.65 — 해변·나이트 네온 코트는 부팅 시 동기 생성하지 않고, 스킨을 고를 때만(또는 유휴 워밍업에서)
   *  지연 생성합니다. 기본 체육관만 쓰는 사용자는 부팅에서 두 코트 전체(텍스처·메시) 비용을 아낍니다. */
  let beachSkin = null, neonSkin = null;
  function ensureBeach() {
    if (!beachSkin) {
      _deferBig = false;
      beachSkin = buildBeachCourt(scene, root);
      beachSkin._env.renderer = renderer;
      beachSkin.group.visible = (skinId === 'beach');
      /* 지연 생성된 코트도 정적 메시를 병합해 드로우콜을 낮춥니다 */
      try { mergeSubtree(beachSkin.group); } catch (e) { /* 무시 */ }
    }
    return beachSkin;
  }
  function ensureNeon() {
    if (!neonSkin) {
      _deferBig = false;
      neonSkin = buildNeonCourt(scene, root);
      neonSkin._env.renderer = renderer;
      neonSkin.group.visible = (skinId === 'neon');
      try { mergeSubtree(neonSkin.group); } catch (e) { /* 무시 */ }
    }
    return neonSkin;
  }
  const SKY = {
    gym: { bg: 0xdcecf5, fog: 0xdcecf5, density: 0.0042 },
    beach: { bg: 0x9fd0ee, fog: 0xdceef8, density: 0.0030 },
    neon: { bg: 0x060a16, fog: 0x0a1024, density: 0.0072 },
  };
  let skinId = 'gym';

  function lightGym() {
    /* v1.28.19 — 포인트 라이트 3개(courtGlow·washBack·washFront) 제거 → 헴라이트 1.12→1.30 보정
     * v1.28.57 — 생동감 업: 따뜻한 햇살 키라이트 + 에메랄드 헴라이트로 채도·명암 대비를 올립니다 */
    hemi.color.setHex(0xf0fff4); hemi.groundColor.setHex(0xbfe6cb); hemi.intensity = 1.38;
    key.color.setHex(0xfff7e6); key.position.set(-5, 13, 5.5); key.intensity = 2.32;
    key.shadow.intensity = 0.5;
    rim.color.setHex(0xccffe6); rim.position.set(6, 8, -9); rim.intensity = 1.08;
    windowLight.color.setHex(0xfff1d6); windowLight.intensity = 0.86;
    lampA.color.setHex(0xfffaf0); lampB.color.setHex(0xfffaf0);
  }
  function lightBeach() {
    hemi.color.setHex(0xbfe6ff); hemi.groundColor.setHex(0xf0dcb4); hemi.intensity = 1.32;
    key.color.setHex(0xfff2d2); key.position.set(-8, 15, 9); key.intensity = 2.55;
    key.shadow.intensity = 0.62;
    rim.color.setHex(0xcdeeff); rim.position.set(9, 9, -11); rim.intensity = 0.55;
    windowLight.color.setHex(0xd8f1ff); windowLight.intensity = 0.55;
    lampA.intensity = 0; lampB.intensity = 0;
  }
  function lightNeon() {
    hemi.color.setHex(0x5a7bff); hemi.groundColor.setHex(0x0a0d1a); hemi.intensity = 0.62;
    key.color.setHex(0xbcd2ff); key.position.set(-4, 14, 6); key.intensity = 1.18;
    key.shadow.intensity = 0.7;
    rim.color.setHex(0xff6bd6); rim.position.set(7, 7, -10); rim.intensity = 0.85;
    windowLight.color.setHex(0x7a4cff); windowLight.intensity = 0.45;
    lampA.intensity = 0; lampB.intensity = 0;
  }

  function setSkin(id) {
    const next = SKY[id] ? id : 'gym';
    skinId = next;
    group.visible = next === 'gym';
    if (next === 'beach') ensureBeach();
    if (next === 'neon') ensureNeon();
    if (beachSkin) beachSkin.group.visible = next === 'beach';
    if (neonSkin) neonSkin.group.visible = next === 'neon';
    if (next !== 'gym') { crowdCheer = 0; arms.count = 0; }   // v1.28.43 — 다른 스킨으로 가면 관중 환호도 끔
    const sky = SKY[next];
    if (scene.background && scene.background.isColor) scene.background.setHex(sky.bg);
    else scene.background = new THREE.Color(sky.bg);
    if (scene.fog) { scene.fog.color.setHex(sky.fog); scene.fog.density = sky.density; }
    if (next === 'beach') { lightBeach(); beachSkin.ensureEnv(); }
    else if (next === 'neon') { lightNeon(); neonSkin.ensureEnv(); }
    else { lightGym(); setStage(stageId); }
    // 금속 반사 환경도 스킨에 맞춥니다(실내 → 야외 → 야경)
    scene.environment = next === 'beach' ? beachSkin.env()
      : next === 'neon' ? neonSkin.env() : ensureGymEnv().texture;
    return skinId;
  }

  /* v1.28.65 — buildGym 이 끝나면 지연 페인트 모드를 끕니다(해변·네온 빌더는 동기 페인트 유지) */
  _deferBig = false;
  return {
    group, root, key, setStage, updateStage, setSkin,
    ensureEnv: ensureGymEnv,
    warmSkins: () => { ensureBeach(); ensureNeon(); return true; },
    get envRT() { return ensureGymEnv(); },
    /* v1.28.43 — 관중 반응·전자 점수판 */
    cheer, setScore,
    crowdState: () => ({
      cheer: +crowdCheer.toFixed(3), arms: arms.count, near: crowd.count, far: visFar,
      standing: nearAgents.filter((a) => a.stand && a.idx < visNear).length + farAgents.filter((a) => a.stand && a.idx < visFar).length,
      nearAgents: nearAgents.length, farAgents: farAgents.length, armAgents: armAgents.length,
      armCap: armAgents.length * 2, beamCount: beams.count, t: +crowdT.toFixed(2),
    }),
    /* v1.28.65 — 경기장 배경(관중석·채광창·아치·햇빛·네트) 검증용 상태 */
    lookState: () => ({
      backdrop: { name: stadium.name, w: 25.6, h: 6.4, z: 12.6, tex: [stadiumTex.image.width, stadiumTex.image.height] },
      skyBand: { name: skyBand.name, z: 13.15, tex: [skyTex.image.width, skyTex.image.height] },
      roof: { name: ceil.name, tex: [ceilTex.image.width, ceilTex.image.height] },
      arch: { instances: archTruss.count, apex: +archY(0).toFixed(2), z: [12.95, 11.75] },
      rays: { instances: rays.count, opacity: rayMat.opacity },
      led: { name: led.name, pos: led.position.toArray().map((v) => +v.toFixed(2)), opacity: +ledMat.opacity.toFixed(2), map: [ledMat.map.image.width, ledMat.map.image.height] },
      net: { tapeH: 0.078, tex: [netTex.image.width, netTex.image.height], cellPx: 8, tapeMap: !!tape.material.map, tapeShadow: !!tapeShadow },
      farRibbon: { name: farRibbon.name, pos: farRibbon.position.toArray().map((v) => +v.toFixed(2)) },
      armAgents: armAgents.length,
    }),
    score: () => ({ me: sbMe, ai: sbAi, visible: sbGroup.visible, pos: sbGroup.position.toArray().map((v) => +v.toFixed(2)) }),
    /* 검증용 — 관중 인스턴스 0번의 현재 행렬 요소(흔들림 변화 감지) */
    crowdProbe: (i) => { const mm = new THREE.Matrix4(); crowd.getMatrixAt(i || 0, mm); return mm.elements.map((v) => +v.toFixed(4)); },
    stage: () => stageId,
    themes: Object.keys(STAGE_THEME),
    skin: () => skinId,
    /* 스킨별로 셔틀콕 대비(어두운 후광)를 조금 더 줘야 하는지 — main.js가 셔틀에 적용 */
    shadeBoost: () => (skinId === 'beach' ? 1.55 : skinId === 'neon' ? 0.8 : 1),
    /* v1.28.5 — 낙하지점 링 대비 배율(해변의 밝은 모래·청록 매트에서 이중 윤곽을 강화) */
    ringBoost: () => (skinId === 'beach' ? 1.55 : 1),
  };
}

/* ============================================================
 *  v1.26.2 — 코트 스킨 공통 조각 (야외 코트의 라인·네트)
 * ============================================================ */
function buildCourtLines(parent, mat, y) {
  const LINES = [];
  const lineW = 0.04;
  const add = (x1, z1, x2, z2, w) => LINES.push([x1, z1, x2, z2, w || lineW]);
  [-COURT.DX, COURT.DX, -COURT.SX, COURT.SX].forEach((x) => add(x, -COURT.HALF_L, x, COURT.HALF_L, Math.abs(x) === COURT.SX ? 0.05 : 0.04));
  [-COURT.HALF_L, COURT.HALF_L].forEach((z) => add(-COURT.DX, z, COURT.DX, z, 0.05));
  [-COURT.SHORT_SERVICE, COURT.SHORT_SERVICE].forEach((z) => add(-COURT.DX, z, COURT.DX, z));
  [-COURT.LONG_SERVICE, COURT.LONG_SERVICE].forEach((z) => add(-COURT.DX, z, COURT.DX, z));
  add(0, -COURT.HALF_L, 0, -COURT.SHORT_SERVICE);
  add(0, COURT.SHORT_SERVICE, 0, COURT.HALF_L);
  const geo = new THREE.BoxGeometry(1, 0.006, 1);
  const mesh = new THREE.InstancedMesh(geo, mat, LINES.length);
  const m4 = new THREE.Matrix4(); const q = new THREE.Quaternion();
  const sc = new THREE.Vector3(); const pos = new THREE.Vector3();
  LINES.forEach((l, i) => {
    const dx = l[2] - l[0], dz = l[3] - l[1];
    const len = Math.hypot(dx, dz);
    pos.set((l[0] + l[2]) / 2, y == null ? 0.008 : y, (l[1] + l[3]) / 2);
    q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.atan2(dx, dz));
    sc.set(l[4], 1, len);
    m4.compose(pos, q, sc);
    mesh.setMatrixAt(i, m4);
  });
  mesh.instanceMatrix.needsUpdate = true;
  parent.add(mesh);
  return mesh;
}

function buildCourtNet(parent, opt) {
  opt = opt || {};
  const netGroup = new THREE.Group();
  const postMat = new THREE.MeshStandardMaterial({ color: opt.post || 0x20262b, roughness: 0.35, metalness: 0.7 });
  [-COURT.POST_X, COURT.POST_X].forEach((x) => {
    const post = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.045, COURT.NET_POST + 0.02, 12), postMat);
    post.position.set(x, (COURT.NET_POST + 0.02) / 2, 0);
    post.castShadow = true;
    netGroup.add(post);
    const base = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.26, 0.07, 14), postMat);
    base.position.set(x, 0.035, 0);
    netGroup.add(base);
  });
  const netTex = canvasTex(1024, 160, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    g.strokeStyle = opt.netLine || 'rgba(236,246,242,0.5)';
    g.lineWidth = 0.75;
    for (let x = 0; x <= w; x += 10) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
    for (let y = 0; y <= h; y += 10) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
  });
  netTex.wrapS = netTex.wrapT = THREE.RepeatWrapping;
  netTex.repeat.set(5, 1);
  const netH = COURT.NET_POST - 0.76;
  const netMesh = new THREE.Mesh(
    new THREE.PlaneGeometry(COURT.POST_X * 2, netH, 1, 1),
    new THREE.MeshStandardMaterial({
      map: netTex, transparent: true, alphaTest: 0.04, side: THREE.DoubleSide,
      roughness: 0.85, metalness: 0, depthWrite: false,
      emissive: opt.netGlow || 0xbfd8cc, emissiveIntensity: opt.netGlowI == null ? 0.12 : opt.netGlowI,
    })
  );
  netMesh.position.set(0, 0.76 + netH / 2, 0);
  netGroup.add(netMesh);
  const segs = 40;
  const tapeGeo = new THREE.BufferGeometry();
  const verts = [], idx = [];
  for (let i = 0; i <= segs; i++) {
    const x = -COURT.POST_X + (i / segs) * COURT.POST_X * 2;
    const top = COURT.NET_POST + (COURT.NET_CENTER - COURT.NET_POST) * (1 - Math.pow(Math.abs(x) / COURT.POST_X, 2));
    verts.push(x, top, 0.012, x, top - 0.062, 0.012, x, top, -0.012, x, top - 0.062, -0.012);
    if (i < segs) {
      const b = i * 4;
      idx.push(b, b + 4, b + 1, b + 1, b + 4, b + 5);
      idx.push(b + 2, b + 3, b + 6, b + 3, b + 7, b + 6);
      idx.push(b, b + 2, b + 4, b + 2, b + 6, b + 4);
      idx.push(b + 1, b + 5, b + 3, b + 3, b + 5, b + 7);
    }
  }
  tapeGeo.setAttribute('position', new THREE.Float32BufferAttribute(verts, 3));
  tapeGeo.setIndex(idx);
  tapeGeo.computeVertexNormals();
  const tape = new THREE.Mesh(tapeGeo, new THREE.MeshStandardMaterial({
    color: opt.tape || 0xf4f7f3, roughness: 0.55, side: THREE.DoubleSide,
    emissive: opt.tape || 0xf4f7f3, emissiveIntensity: opt.tapeGlow == null ? 0 : opt.tapeGlow,
  }));
  tape.castShadow = true;
  netGroup.add(tape);
  /* v1.26.2 — 밝은 모래·바다 배경에서 네트 윗선이 묻히지 않게 아래에 얇은 어두운 띠 */
  if (opt.band != null) {
    const band2 = new THREE.Mesh(
      new THREE.BoxGeometry(COURT.POST_X * 2, 0.052, 0.022),
      new THREE.MeshStandardMaterial({ color: opt.band, roughness: 0.62, metalness: 0.08 })
    );
    band2.position.set(0, 1.452, 0);
    netGroup.add(band2);
  }
  parent.add(netGroup);
  return netGroup;
}

/* ============================================================
 *  v1.26.2 — 해변 코트
 *  밝은 바다 · 모래사장 · 야자수 · 파라솔, 야외 하늘
 *  성능: 야자수·파라솔·타월·보트는 모두 인스턴싱(오브젝트당 1드로우콜).
 *  시인성: 수평선에 얇은 안개 띠를 두고, 셔틀콕은 main.js가 어두운 후광을 더 진하게 깝니다.
 * ============================================================ */
function buildBeachCourt(scene, root) {
  const g = new THREE.Group();
  g.name = 'skin-beach';
  g.visible = false;
  root.add(g);
  const TAU2 = Math.PI * 2;

  /* ---------- 하늘 돔 ---------- */
  const skyTex = canvasTex(32, 256, (c, w, h) => {
    const grd = c.createLinearGradient(0, 0, 0, h);
    grd.addColorStop(0.00, '#1550a0');
    grd.addColorStop(0.24, '#1e6ec0');
    grd.addColorStop(0.42, '#3f9bda');
    grd.addColorStop(0.54, '#78bfe9');
    grd.addColorStop(0.62, '#c3e2f4');
    grd.addColorStop(1.00, '#e4f1f7');
    c.fillStyle = grd; c.fillRect(0, 0, w, h);
  });
  const sky = new THREE.Mesh(
    new THREE.SphereGeometry(74, 20, 14),
    new THREE.MeshBasicMaterial({ map: skyTex, side: THREE.BackSide, fog: false })
  );
  sky.position.y = -4;
  g.add(sky);

  /* ---------- 모래 ---------- */
  const sandTex = canvasTex(256, 256, (c, w, h) => {
    c.fillStyle = '#f0dfb8';
    c.fillRect(0, 0, w, h);
    for (let i = 0; i < 5200; i++) {
      const a = Math.random();
      c.fillStyle = a > 0.55 ? 'rgba(255,250,232,0.55)' : 'rgba(186,158,110,0.35)';
      const r = 0.7 + Math.random() * 1.5;
      c.beginPath(); c.arc(Math.random() * w, Math.random() * h, r, 0, TAU2); c.fill();
    }
    // 바람에 쓸린 결
    c.strokeStyle = 'rgba(198,172,126,0.28)';
    for (let y = 0; y < h; y += 7) {
      c.lineWidth = 1 + Math.random() * 1.2;
      c.beginPath();
      c.moveTo(0, y);
      for (let x = 0; x <= w; x += 32) c.lineTo(x, y + Math.sin((x + y) * 0.05) * 1.8);
      c.stroke();
    }
  }, { repeat: [26, 26] });
  const sand = new THREE.Mesh(
    new THREE.PlaneGeometry(170, 58),
    new THREE.MeshStandardMaterial({ map: sandTex, color: 0xf6e8c8, roughness: 0.97, metalness: 0.0 })
  );
  sand.rotation.x = -Math.PI / 2;
  sand.position.set(0, -0.02, -13.5);      // v1.26.2 — 모래는 물가(z≈15.5)까지만 (+ 바다를 덮지 않게)
  sand.receiveShadow = true;
  g.add(sand);

  /* ---------- 물가(젖은 모래) + 바다 ---------- */
  const wet = new THREE.Mesh(
    new THREE.PlaneGeometry(170, 2.4),
    new THREE.MeshStandardMaterial({ color: 0xd9c299, roughness: 0.42, metalness: 0.08 })
  );
  wet.rotation.x = -Math.PI / 2;
  wet.position.set(0, -0.006, 14.4);
  g.add(wet);
  const foam = new THREE.Mesh(
    new THREE.PlaneGeometry(170, 0.5),
    new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.5, depthWrite: false })
  );
  foam.rotation.x = -Math.PI / 2;
  foam.position.set(0, 0.004, 15.4);
  g.add(foam);
  const seaTex = canvasTex(256, 256, (c, w, h) => {
    const grd = c.createLinearGradient(0, 0, 0, h);
    grd.addColorStop(0, '#1d6f96');
    grd.addColorStop(1, '#2b8ab4');
    c.fillStyle = grd; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 90; i++) {
      c.strokeStyle = 'rgba(255,255,255,' + (0.05 + Math.random() * 0.16) + ')';
      c.lineWidth = 1 + Math.random() * 1.6;
      const y = Math.random() * h, x = Math.random() * w, len = 12 + Math.random() * 46;
      c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + len / 2, y - 3, x + len, y); c.stroke();
    }
  }, { repeat: [14, 10] });
  const sea = new THREE.Mesh(
    new THREE.PlaneGeometry(320, 120),
    new THREE.MeshStandardMaterial({ map: seaTex, color: 0x14608c, roughness: 0.58, metalness: 0.03 })
  );
  sea.rotation.x = -Math.PI / 2;
  sea.position.set(0, -0.14, 75.5);
  g.add(sea);
  // 수평선 안개 띠 — 바다 끝과 하늘이 만나는 자리를 부드럽게
  const hazeTex = canvasTex(16, 64, (c, w, h) => {
    const grd = c.createLinearGradient(0, h, 0, 0);
    grd.addColorStop(0, 'rgba(214,236,247,0.95)');
    grd.addColorStop(0.55, 'rgba(214,236,247,0.55)');
    grd.addColorStop(1, 'rgba(214,236,247,0)');
    c.fillStyle = grd; c.fillRect(0, 0, w, h);
  });
  const haze = new THREE.Mesh(
    new THREE.PlaneGeometry(300, 4.6),
    new THREE.MeshBasicMaterial({ map: hazeTex, transparent: true, depthWrite: false, fog: false, opacity: 0.85 })
  );
  haze.position.set(0, 1.4, 128);
  g.add(haze);

  /* ---------- 코트 매트 · 라인 ---------- */
  const matW = COURT.MAT.x * 2, matL = COURT.MAT.z * 2;
  const matTex = canvasTex(512, 1024, (c, w, h) => {
    const grd = c.createLinearGradient(0, 0, w, h);
    grd.addColorStop(0, '#f6f9f4');
    grd.addColorStop(0.5, '#e7efe6');
    grd.addColorStop(1, '#dbe6dc');
    c.fillStyle = grd; c.fillRect(0, 0, w, h);
    noiseFill(c, w, h, 9);
    c.strokeStyle = 'rgba(0,0,0,0.10)'; c.lineWidth = 2;
    for (let i = 1; i < 10; i++) { c.beginPath(); c.moveTo(0, (h / 10) * i); c.lineTo(w, (h / 10) * i); c.stroke(); }
  });
  const mat = new THREE.Mesh(
    new THREE.PlaneGeometry(matW, matL),
    new THREE.MeshStandardMaterial({ map: matTex, color: 0x1f8f8a, roughness: 0.58, metalness: 0.02 })
  );
  mat.rotation.x = -Math.PI / 2;
  mat.position.y = 0.004;
  mat.receiveShadow = true;
  g.add(mat);
  const lineMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.45, metalness: 0, emissive: 0xffffff, emissiveIntensity: 0.14 });
  buildCourtLines(g, lineMat, 0.012);
  buildCourtNet(g, { tape: 0xf9fbf2, netLine: 'rgba(28,52,60,0.62)', band: 0x18363e });

  /* ---------- 야자수 (줄기·잎 모두 인스턴싱) ---------- */
  const palmSpots = [
    [-10.2, -8.0, 5.4], [-11.6, -1.6, 6.2], [-10.8, 5.4, 5.0], [-12.4, 11.2, 6.6],
    [10.2, -7.4, 5.8], [11.8, -0.4, 6.4], [10.6, 6.2, 5.2], [12.6, 12.4, 6.8],
    [-7.2, 21.5, 6.2], [0.4, 23.4, 6.8], [7.4, 21.0, 5.8], [-14.2, 18.6, 6.0], [14.6, 17.4, 6.4],
  ];
  const trunkGeo = new THREE.CylinderGeometry(0.075, 0.17, 1, 7, 3);
  trunkGeo.translate(0, 0.5, 0);
  const trunkMat = new THREE.MeshStandardMaterial({ color: 0xa8895c, roughness: 0.92 });
  const trunks = new THREE.InstancedMesh(trunkGeo, trunkMat, palmSpots.length);
  /* v1.26.2 — 잎은 원뿔 대신 '뻗었다가 처지는' 납작한 잎 조각으로.
   *  (원뿔을 돌리면 우산/천막처럼 보여 야자수로 읽히지 않았습니다) */
  const frondGeo = (() => {
    const seg = 9, pos = [], idx = [], len = 2.9;
    for (let i = 0; i <= seg; i++) {
      const t = i / seg;
      const x = t * len;
      const y = -Math.pow(t, 1.9) * 1.45;
      const w = 0.02 + 0.32 * Math.sin(Math.PI * Math.min(1, t * 0.94)) * Math.pow(1 - t, 0.42);
      pos.push(x, y, -w, x, y, w);
    }
    for (let i = 0; i < seg; i++) {
      const b = i * 2;
      idx.push(b, b + 2, b + 1, b + 1, b + 2, b + 3);
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setIndex(idx);
    geo.computeVertexNormals();
    return geo;
  })();
  const frondMat = new THREE.MeshStandardMaterial({ color: 0x2f8f45, roughness: 0.85, side: THREE.DoubleSide });
  const FR = 12;
  const fronds = new THREE.InstancedMesh(frondGeo, frondMat, palmSpots.length * FR);
  const pm = new THREE.Matrix4(), pq = new THREE.Quaternion(), pv = new THREE.Vector3(), ps = new THREE.Vector3();
  const qy = new THREE.Quaternion(), qz = new THREE.Quaternion();
  const AXY = new THREE.Vector3(0, 1, 0), AXZ = new THREE.Vector3(0, 0, 1);
  const leafC = new THREE.Color();
  palmSpots.forEach(([x, z, hgt], i) => {
    const lean = (Math.random() - 0.5) * 0.14;
    pq.setFromEuler(new THREE.Euler(lean, Math.random() * TAU2, (Math.random() - 0.5) * 0.14));
    pv.set(x, 0, z);
    ps.set(1 + Math.random() * 0.16, hgt, 1 + Math.random() * 0.16);
    pm.compose(pv, pq, ps);
    trunks.setMatrixAt(i, pm);
    for (let k = 0; k < FR; k++) {
      const yaw = (k / FR) * TAU2 + Math.random() * 0.5;
      const tilt = 0.30 + Math.random() * 0.55;          // 잎이 위로 솟았다가 처집니다
      qy.setFromAxisAngle(AXY, yaw);
      qz.setFromAxisAngle(AXZ, tilt);
      pq.copy(qy).multiply(qz);
      const rr = 0.1 + Math.random() * 0.1;
      pv.set(x + Math.cos(yaw) * rr, hgt - 0.05 + Math.random() * 0.12, z + Math.sin(yaw) * rr);
      const s = 0.78 + Math.random() * 0.4;
      ps.set(s, s * (0.85 + Math.random() * 0.3), s);
      pm.compose(pv, pq, ps);
      fronds.setMatrixAt(i * FR + k, pm);
      leafC.setHSL(0.27 + Math.random() * 0.05, 0.55, 0.24 + Math.random() * 0.11);
      fronds.setColorAt(i * FR + k, leafC);
    }
  });
  trunks.instanceMatrix.needsUpdate = true;
  fronds.instanceMatrix.needsUpdate = true;
  if (fronds.instanceColor) fronds.instanceColor.needsUpdate = true;
  trunks.castShadow = true;
  fronds.castShadow = true;
  g.add(trunks, fronds);

  /* ---------- 파라솔 · 비치 타월 ---------- */
  const sunSpots = [[-7.4, 4.2], [7.6, 3.4], [-8.6, 10.4], [8.8, 10.0]];
  const poleGeo = new THREE.CylinderGeometry(0.045, 0.05, 2.5, 8);
  poleGeo.translate(0, 1.25, 0);
  const poleMat = new THREE.MeshStandardMaterial({ color: 0xe8e2d2, roughness: 0.7 });
  const poles = new THREE.InstancedMesh(poleGeo, poleMat, sunSpots.length);
  const canopyTex = canvasTex(512, 64, (c, w, h) => {
    for (let i = 0; i < 16; i++) {
      c.fillStyle = i % 2 ? '#ffffff' : '#e4553f';
      c.fillRect((i * w) / 16, 0, w / 16, h);
    }
  });
  const canopyGeo = new THREE.ConeGeometry(1.35, 0.52, 16, 1, true);
  const canopyMat = new THREE.MeshStandardMaterial({ map: canopyTex, roughness: 0.78, side: THREE.DoubleSide });
  const canopies = new THREE.InstancedMesh(canopyGeo, canopyMat, sunSpots.length);
  sunSpots.forEach(([x, z], i) => {
    pq.identity();
    pv.set(x, 0, z); ps.set(1, 1, 1);
    pm.compose(pv, pq, ps);
    poles.setMatrixAt(i, pm);
    pv.set(x, 2.62, z);
    pm.compose(pv, pq, ps);
    canopies.setMatrixAt(i, pm);
  });
  poles.instanceMatrix.needsUpdate = true;
  canopies.instanceMatrix.needsUpdate = true;
  poles.castShadow = true; canopies.castShadow = true;
  g.add(poles, canopies);
  // 타월 — 모래 위에 편 작은 천 (인스턴싱 1콜)
  const towelGeo = new THREE.PlaneGeometry(0.9, 1.7);
  towelGeo.rotateX(-Math.PI / 2);
  const towelMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, side: THREE.DoubleSide });
  const towelSpots = [[-7.2, 2.6], [-8.0, 3.6], [7.4, 1.9], [8.2, 2.9], [-8.4, 9.0], [8.6, 9.4]];
  const towels = new THREE.InstancedMesh(towelGeo, towelMat, towelSpots.length);
  const twCols = [0x2fa8b8, 0xf2c14e, 0xe4553f, 0x4a8fe0, 0xd6ff4f, 0xf28fb0];
  towelSpots.forEach(([x, z], i) => {
    pq.setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.random() * 0.6);
    pv.set(x, 0.012, z); ps.set(1, 1, 1);
    pm.compose(pv, pq, ps);
    towels.setMatrixAt(i, pm);
    leafC.setHex(twCols[i % twCols.length]);
    towels.setColorAt(i, leafC);
  });
  towels.instanceMatrix.needsUpdate = true;
  if (towels.instanceColor) towels.instanceColor.needsUpdate = true;
  g.add(towels);

  /* ---------- 먼 섬 실루엣 (수평선 대비 + 풍경) ---------- */
  const isleMat = new THREE.MeshBasicMaterial({ color: 0x2c5f74, fog: true });
  [[-34, 104, 26, 5.2], [22, 116, 34, 7.4], [64, 100, 18, 3.4]].forEach(([x, z, wd, ht]) => {
    const isle = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), isleMat);
    isle.scale.set(wd, ht, wd * 0.4);
    isle.position.set(x, -0.6, z);
    g.add(isle);
  });

  /* ---------- 해변 사인 (브랜드) ---------- */
  const signTex = canvasTex(512, 160, (c, w, h) => {
    c.fillStyle = '#123d3a'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#d6ff4f';
    c.font = '900 54px "Apple SD Gothic Neo", "Noto Sans KR", "Noto Sans CJK KR", Arial, "Liberation Sans", sans-serif';
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText('COURT SMASH', w / 2, h * 0.42);
    c.fillStyle = 'rgba(255,255,255,0.72)';
    c.font = '700 28px "Apple SD Gothic Neo", "Noto Sans KR", "Noto Sans CJK KR", Arial, "Liberation Sans", sans-serif';
    c.fillText('BEACH COURT', w / 2, h * 0.78);
  });
  const sign = new THREE.Mesh(
    new THREE.PlaneGeometry(2.6, 0.86),
    new THREE.MeshStandardMaterial({ map: signTex, roughness: 0.8, side: THREE.DoubleSide })
  );
  sign.position.set(-2.2, 1.55, 11.4);
  sign.rotation.y = Math.PI - 0.12;
  sign.castShadow = true;
  g.add(sign);
  [[-3.4, 11.2], [-1.0, 11.6]].forEach(([x, z]) => {
    const post = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 1.62, 8), poleMat);
    post.position.set(x, 0.81, z);
    g.add(post);
  });

  /* ---------- 햇빛 · 구름 ---------- */
  const sunTex = canvasTex(128, 128, (c, w, h) => {
    const rg = c.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    rg.addColorStop(0, 'rgba(255,255,246,1)');
    rg.addColorStop(0.22, 'rgba(255,251,214,0.85)');
    rg.addColorStop(0.55, 'rgba(255,240,190,0.28)');
    rg.addColorStop(1, 'rgba(255,235,180,0)');
    c.fillStyle = rg; c.fillRect(0, 0, w, h);
  });
  const sun = new THREE.Sprite(new THREE.SpriteMaterial({
    map: sunTex, transparent: true, opacity: 0.95, depthWrite: false, fog: false, blending: THREE.AdditiveBlending,
  }));
  sun.scale.set(26, 26, 1);
  sun.position.set(-22, 30, 52);
  g.add(sun);
  const cloudTex = canvasTex(256, 128, (c, w, h) => {
    c.clearRect(0, 0, w, h);
    for (let i = 0; i < 16; i++) {
      const x = 40 + Math.random() * (w - 80), y = 44 + Math.random() * 40, r = 18 + Math.random() * 26;
      const rg = c.createRadialGradient(x, y, 0, x, y, r);
      rg.addColorStop(0, 'rgba(255,255,255,0.92)');
      rg.addColorStop(0.6, 'rgba(248,253,255,0.5)');
      rg.addColorStop(1, 'rgba(240,250,255,0)');
      c.fillStyle = rg; c.beginPath(); c.arc(x, y, r, 0, TAU2); c.fill();
    }
  });
  [[-30, 26, 62, 1.0], [18, 21, 68, 0.8], [40, 30, 55, 0.7]].forEach(([x, y, z, s]) => {
    const cl = new THREE.Sprite(new THREE.SpriteMaterial({
      map: cloudTex, transparent: true, opacity: 0.82, depthWrite: false, fog: false,
    }));
    cl.scale.set(26 * s, 13 * s, 1);
    cl.position.set(x, y, z);
    g.add(cl);
  });

  /* ---------- 야외 조명 (해변은 태양광 하나로 충분) ---------- */
  const sunLight = new THREE.DirectionalLight(0xfff0cc, 0.35);
  sunLight.position.set(-14, 20, 26);
  g.add(sunLight);

  const env = {
    tex: null,
    renderer: null,
    ensureWith: (renderer) => {
      if (env.tex || !renderer) return env.tex;
      const eq = canvasTex(256, 128, (c, w, h) => {
        const grd = c.createLinearGradient(0, 0, 0, h);
        grd.addColorStop(0, '#3f8ecb');
        grd.addColorStop(0.5, '#bfe4f5');
        grd.addColorStop(0.62, '#e8d9b4');
        grd.addColorStop(1, '#c9b58c');
        c.fillStyle = grd; c.fillRect(0, 0, w, h);
      });
      const pmrem = new THREE.PMREMGenerator(renderer);
      env.tex = pmrem.fromEquirectangular(eq).texture;
      eq.dispose(); pmrem.dispose();
      return env.tex;
    },
    env: () => env.tex,
  };

  return { group: g, env: () => env.tex, ensureEnv: () => env.ensureWith(env.renderer), _env: env };
}

/* ============================================================
 *  v1.26.2 — 나이트 네온 (야경 루프탑)
 * ============================================================ */
function buildNeonCourt(scene, root) {
  const g = new THREE.Group();
  g.name = 'skin-neon';
  g.visible = false;
  root.add(g);

  /* ---------- 밤하늘 + 별 ---------- */
  const nightTex = canvasTex(512, 256, (c, w, h) => {
    const grd = c.createLinearGradient(0, 0, 0, h);
    grd.addColorStop(0, '#05081a');
    grd.addColorStop(0.45, '#0b1436');
    grd.addColorStop(0.62, '#1c2a5e');
    grd.addColorStop(0.72, '#2b3f7c');
    grd.addColorStop(1, '#1a2340');
    c.fillStyle = grd; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 340; i++) {
      const y = Math.random() * h * 0.62;
      const a = 0.25 + Math.random() * 0.75;
      c.fillStyle = 'rgba(230,240,255,' + a.toFixed(2) + ')';
      const r = Math.random() < 0.88 ? 0.9 : 1.6;
      c.beginPath(); c.arc(Math.random() * w, y, r, 0, Math.PI * 2); c.fill();
    }
  });
  const sky = new THREE.Mesh(
    new THREE.SphereGeometry(74, 20, 14),
    new THREE.MeshBasicMaterial({ map: nightTex, side: THREE.BackSide, fog: false })
  );
  sky.position.y = -4;
  g.add(sky);
  const moonTex = canvasTex(64, 64, (c, w, h) => {
    const rg = c.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    rg.addColorStop(0, 'rgba(255,255,255,1)');
    rg.addColorStop(0.28, 'rgba(226,240,255,0.9)');
    rg.addColorStop(0.5, 'rgba(180,210,255,0.28)');
    rg.addColorStop(1, 'rgba(150,190,255,0)');
    c.fillStyle = rg; c.fillRect(0, 0, w, h);
  });
  const moon = new THREE.Sprite(new THREE.SpriteMaterial({ map: moonTex, transparent: true, depthWrite: false, fog: false }));
  moon.scale.set(16, 16, 1);
  moon.position.set(-20, 26, 48);
  g.add(moon);

  /* ---------- 도시 스카이라인 (건물 인스턴싱 + 창문 텍스처) ---------- */
  const winTex = canvasTex(128, 256, (c, w, h) => {
    c.fillStyle = '#0a1124'; c.fillRect(0, 0, w, h);
    const cols = 6, rows = 18;
    for (let y = 0; y < rows; y++) {
      for (let x = 0; x < cols; x++) {
        const on = Math.random() < 0.42;
        const warm = Math.random() < 0.6;
        c.fillStyle = on
          ? (warm ? 'rgba(255,214,140,' + (0.55 + Math.random() * 0.45).toFixed(2) + ')'
            : 'rgba(150,210,255,' + (0.5 + Math.random() * 0.5).toFixed(2) + ')')
          : 'rgba(20,32,58,0.85)';
        c.fillRect((x + 0.22) * (w / cols), (y + 0.3) * (h / rows), (w / cols) * 0.56, (h / rows) * 0.42);
      }
    }
  });
  const bldGeo = new THREE.BoxGeometry(1, 1, 1);
  bldGeo.translate(0, 0.5, 0);
  const bldMat = new THREE.MeshStandardMaterial({
    map: winTex, emissiveMap: winTex, emissive: 0x9fc7ff, emissiveIntensity: 0.55,
    color: 0x0c1428, roughness: 0.85, metalness: 0.05,
  });
  const bldSpots = [];
  for (let i = 0; i < 22; i++) {
    const ang = (i / 22) * Math.PI * 2;
    const rad = 34 + Math.random() * 16;
    bldSpots.push([Math.cos(ang) * rad, Math.sin(ang) * rad, 1.4 + Math.random() * 2.2, 6 + Math.random() * 16]);
  }
  const blds = new THREE.InstancedMesh(bldGeo, bldMat, bldSpots.length);
  const bm = new THREE.Matrix4(), bq = new THREE.Quaternion(), bv = new THREE.Vector3(), bs = new THREE.Vector3();
  bldSpots.forEach(([x, z, wd, ht], i) => {
    bq.setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.atan2(-x, -z));
    bv.set(x, 0, z + 8);
    bs.set(wd * 2.4, ht, wd * 2.4);
    bm.compose(bv, bq, bs);
    blds.setMatrixAt(i, bm);
  });
  blds.instanceMatrix.needsUpdate = true;
  g.add(blds);

  /* ---------- 루프탑 바닥 ---------- */
  const roofTex = canvasTex(256, 256, (c, w, h) => {
    c.fillStyle = '#131a2c'; c.fillRect(0, 0, w, h);
    c.strokeStyle = 'rgba(120,150,200,0.10)'; c.lineWidth = 2;
    for (let i = 0; i <= 4; i++) {
      c.beginPath(); c.moveTo((i * w) / 4, 0); c.lineTo((i * w) / 4, h); c.stroke();
      c.beginPath(); c.moveTo(0, (i * h) / 4); c.lineTo(w, (i * h) / 4); c.stroke();
    }
    noiseFill(c, w, h, 12);
  }, { repeat: [10, 10] });
  const roof = new THREE.Mesh(
    new THREE.PlaneGeometry(60, 60),
    new THREE.MeshStandardMaterial({ map: roofTex, color: 0x1a2338, roughness: 0.82, metalness: 0.18 })
  );
  roof.rotation.x = -Math.PI / 2;
  roof.position.y = -0.02;
  roof.receiveShadow = true;
  g.add(roof);

  /* v1.26.2 — 루프탑 난간(파라펫): 바닥 끝에서 도시 건물 밑동이 보이지 않게 가립니다 */
  const parapetMat = new THREE.MeshStandardMaterial({ color: 0x18233c, roughness: 0.82, metalness: 0.12 });
  const parapetTopMat = new THREE.MeshBasicMaterial({ color: 0x4fe0ff, toneMapped: false });
  [[0, -25, 52, 0], [0, 25, 52, 0], [-25, 0, 52, Math.PI / 2], [25, 0, 52, Math.PI / 2]].forEach(([x, z, wd, ry]) => {
    const wall = new THREE.Mesh(new THREE.BoxGeometry(wd, 1.15, 0.28), parapetMat);
    wall.position.set(x, 0.57, z);
    wall.rotation.y = ry;
    g.add(wall);
    const top = new THREE.Mesh(new THREE.BoxGeometry(wd, 0.045, 0.09), parapetTopMat);
    top.position.set(x, 1.16, z);
    top.rotation.y = ry;
    g.add(top);
  });

  /* ---------- 코트 ---------- */
  const matW = COURT.MAT.x * 2, matL = COURT.MAT.z * 2;
  const matTex = canvasTex(512, 1024, (c, w, h) => {
    const grd = c.createLinearGradient(0, 0, w, h);
    grd.addColorStop(0, '#2a3f6e');
    grd.addColorStop(0.5, '#22345c');
    grd.addColorStop(1, '#1a2a4c');
    c.fillStyle = grd; c.fillRect(0, 0, w, h);
    noiseFill(c, w, h, 8);
    c.strokeStyle = 'rgba(120,220,255,0.10)'; c.lineWidth = 2;
    for (let i = 1; i < 10; i++) { c.beginPath(); c.moveTo(0, (h / 10) * i); c.lineTo(w, (h / 10) * i); c.stroke(); }
  });
  const mat = new THREE.Mesh(
    new THREE.PlaneGeometry(matW, matL),
    new THREE.MeshStandardMaterial({ map: matTex, color: 0x2c4a8a, roughness: 0.42, metalness: 0.12 })
  );
  mat.rotation.x = -Math.PI / 2;
  mat.position.y = 0.004;
  mat.receiveShadow = true;
  g.add(mat);
  const lineMat = new THREE.MeshStandardMaterial({
    color: 0xd8f6ff, roughness: 0.3, metalness: 0, emissive: 0x6fe6ff, emissiveIntensity: 1.1, toneMapped: false,
  });
  buildCourtLines(g, lineMat, 0.012);
  buildCourtNet(g, { post: 0x1b2436, tape: 0xdff6ff, tapeGlow: 0.55, netGlow: 0x8fe6ff, netGlowI: 0.4 });

  /* ---------- 네온 라인(코트 테두리 · 백월) ---------- */
  const neonGeo = new THREE.BoxGeometry(1, 1, 1);
  const neonMat = new THREE.MeshBasicMaterial({ color: 0xff4fd8, toneMapped: false });
  const neonMat2 = new THREE.MeshBasicMaterial({ color: 0x4fe0ff, toneMapped: false });
  const strips = new THREE.InstancedMesh(neonGeo, neonMat, 12);
  const stripSpots = [];
  [-1, 1].forEach((s) => {
    stripSpots.push([s * (COURT.MAT.x + 0.24), 0.03, 0, 0.06, 0.05, COURT.MAT.z * 2]);
    stripSpots.push([0, 0.03, s * (COURT.MAT.z + 0.24), COURT.MAT.x * 2, 0.05, 0.06]);
    stripSpots.push([s * 6.2, 0.05, 0, 0.1, 0.04, 13.6]);
    stripSpots.push([s * 4.3, 0.05, 0, 0.06, 0.03, 13.2]);
    stripSpots.push([s * 8.6, 0.05, 0, 0.06, 0.03, 13.2]);
    stripSpots.push([s * 10.8, 0.05, 0, 0.06, 0.03, 13.2]);
  });
  stripSpots.forEach(([x, y, z, sx, sy, sz], i) => {
    bq.identity(); bv.set(x, y, z); bs.set(sx, sy, sz);
    bm.compose(bv, bq, bs);
    strips.setMatrixAt(i, bm);
  });
  strips.instanceMatrix.needsUpdate = true;
  g.add(strips);
  const rimLight = new THREE.Mesh(new THREE.BoxGeometry(0.08, 9, 0.08), neonMat2);
  rimLight.position.set(-9.4, 4.5, -9.4);
  g.add(rimLight);
  const rimLight2 = rimLight.clone();
  rimLight2.position.set(9.4, 4.5, -9.4);
  g.add(rimLight2);

  /* ---------- 조명탑 · 네온 글로우 ---------- */
  const towerMat = new THREE.MeshStandardMaterial({ color: 0x1d2740, metalness: 0.4, roughness: 0.5 });
  const towerGeo = new THREE.CylinderGeometry(0.08, 0.12, 7.5, 8);
  towerGeo.translate(0, 3.75, 0);
  const towers = new THREE.InstancedMesh(towerGeo, towerMat, 4);
  [[-9.6, -6.4], [9.6, -6.4], [-9.6, 8.6], [9.6, 8.6]].forEach(([x, z], i) => {
    bq.identity(); bv.set(x, 0, z); bs.set(1, 1, 1);
    bm.compose(bv, bq, bs);
    towers.setMatrixAt(i, bm);
  });
  towers.instanceMatrix.needsUpdate = true;
  g.add(towers);
  const floodTex = canvasTex(128, 128, (c, w, h) => {
    const rg = c.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    rg.addColorStop(0, 'rgba(255,255,255,0.95)');
    rg.addColorStop(0.3, 'rgba(200,232,255,0.45)');
    rg.addColorStop(1, 'rgba(140,200,255,0)');
    c.fillStyle = rg; c.fillRect(0, 0, w, h);
  });
  [[-9.6, 7.4, -6.4], [9.6, 7.4, -6.4], [-9.6, 7.4, 8.6], [9.6, 7.4, 8.6]].forEach(([x, y, z]) => {
    const fl = new THREE.Sprite(new THREE.SpriteMaterial({
      map: floodTex, transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending,
    }));
    fl.scale.set(6, 6, 1);
    fl.position.set(x, y, z);
    g.add(fl);
  });

  /* ---------- 네온 사인 ---------- */
  const neonSignTex = canvasTex(512, 128, (c, w, h) => {
    c.fillStyle = 'rgba(8,12,28,1)'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#ff4fd8';
    c.font = '900 64px "Apple SD Gothic Neo", "Noto Sans KR", "Noto Sans CJK KR", Arial, "Liberation Sans", sans-serif';
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.shadowColor = '#ff4fd8'; c.shadowBlur = 24;
    c.fillText('COURT SMASH', w / 2, h * 0.44);
    c.shadowBlur = 12;
    c.fillStyle = '#4fe0ff';
    c.font = '700 26px "Apple SD Gothic Neo", "Noto Sans KR", "Noto Sans CJK KR", Arial, "Liberation Sans", sans-serif';
    c.fillText('ROOFTOP NIGHT COURT', w / 2, h * 0.8);
  });
  const sign = new THREE.Mesh(
    new THREE.PlaneGeometry(5.6, 1.4),
    new THREE.MeshBasicMaterial({ map: neonSignTex, transparent: true, toneMapped: false, side: THREE.DoubleSide })
  );
  sign.position.set(0, 5.9, 13.0);
  sign.rotation.y = Math.PI;
  g.add(sign);

  /* ---------- 코트를 밝히는 네온 포인트 라이트 (이 그룹이 보일 때만 계산) ---------- */
  const pMagenta = new THREE.PointLight(0xff5ad0, 26, 22, 2);
  pMagenta.position.set(-6.5, 4.2, 3.0);
  const pCyan = new THREE.PointLight(0x5fe6ff, 30, 22, 2);
  pCyan.position.set(6.5, 4.2, -3.0);
  const pWarm = new THREE.PointLight(0xffd9a0, 14, 16, 2);
  pWarm.position.set(0, 5.4, 9.0);
  g.add(pMagenta, pCyan, pWarm);

  const env = { tex: null, renderer: null };
  const ensureEnv = () => {
    if (env.tex || !env.renderer) return env.tex;
    const eq = canvasTex(256, 128, (c, w, h) => {
      const grd = c.createLinearGradient(0, 0, 0, h);
      grd.addColorStop(0, '#05081a');
      grd.addColorStop(0.55, '#1b2a55');
      grd.addColorStop(0.8, '#2a1a44');
      grd.addColorStop(1, '#0c1220');
      c.fillStyle = grd; c.fillRect(0, 0, w, h);
      c.fillStyle = 'rgba(255,79,216,0.35)';
      c.fillRect(0, h * 0.58, w, 2);
      c.fillStyle = 'rgba(79,224,255,0.3)';
      c.fillRect(0, h * 0.66, w, 2);
    });
    const pmrem = new THREE.PMREMGenerator(env.renderer);
    env.tex = pmrem.fromEquirectangular(eq).texture;
    eq.dispose(); pmrem.dispose();
    return env.tex;
  };

  return { group: g, env: () => env.tex, ensureEnv, _env: env };
}
