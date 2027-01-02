/* ============================================================
 * court.js — 체육관 · 코트(13.4×6.1) · 네트 · 관중석 · 조명
 * ============================================================ */
import * as THREE from 'three';
import { mergeSubtree } from './merge.js?v=1.29.27';
import { COURT } from './config.js?v=1.29.27';
import { registerCanvasRepaint } from './canvasreg.js?v=1.29.27';

const TAU = Math.PI * 2;
/* v1.28.91 — 비등방성 필터 상한: Math.min(8, renderer.capabilities.getMaxAnisotropy()) 를 코트 텍스처 전체에 일관 적용(드로우콜 증가 0) */
let _anisoCap = 8;

/* ============================================================
 * v1.28.83 — 실사급 생성 텍스처(512×512 WebP) — 기본 실내 체육관 코트 바닥 전용
 *   · assets/textures/gym-wood.webp : 체육관 원목 마루(플랭크 · 512² · ~37KB)
 *   · assets/textures/bwf-mat.webp  : 녹색 PVC 경기 매트(512² · ~54KB)
 *   · 부팅을 막지 않는 비동기 로드 — 도착 전/실패 시 기존 절차형 캔버스 유지.
 *   · 다른 코트 스킨 4종(해변·네온·선셋·블로솜)은 각자 빌더의 텍스처 그대로(영향 0).
 * ============================================================ */
export const SR_REPEAT = { wood: [10, 12], mat: [2, 4] };   // 마루(34×40m) 10×12 · 매트(7.3×14.7m) 2×4 — 정사각 타일 비율 유지
/* v1.28.83 — 실내 체육관 조명(강한 헴·키라이트)에서도 실사 텍스처의 결이 살아 보이게 하는 재질 색조
 *  (시료 원색 × 색조 → 밝은 체육관 조명에서도 과포화·과노출 없이 원목 마루·녹색 PVC 매트로 읽힘) */
const SR_FLOOR_TINT = 0xa27a4e;
const SR_MAT_TINT = { school: 0x17604a, local: 0x17604a };   // v1.28.91 — 노출·조명 상향에도 흰 라인 대비 유지(≥3.0:1) 위해 실사 매트 틴트 −10%
export const SR_TEX_URL = {
  wood: './assets/textures/gym-wood.webp?v=1.29.27',
  mat: './assets/textures/bwf-mat.webp?v=1.29.27',
};

/* ============================================================
 * v1.28.66 — 부팅 최적화: 대형 CanvasTexture(2048×512 등) 지연 페인트 큐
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
  try { (window.__SR_DEFER_LOG = window.__SR_DEFER_LOG || []).push(['chunk@', Math.round(t0)]); } catch (e) { /* 무시 */ }
  while (DEFERRED_TEX.length) {
    if (painted > 0 && performance.now() - t0 >= budgetMs) break;
    const job = DEFERRED_TEX.shift();
    const tj = performance.now();
    const g = job.tex.image.getContext('2d');
    job.draw(g, job.w, job.h);
    job.tex.needsUpdate = true;
    painted += 1;
    labels.push(job.label);
    /* v1.28.83 — 계측: 지연 텍스처 페인트 한 건이 오래 걸리면 부팅 중 메인 스레드가 멈춥니다(라벨·시간 기록) */
    try {
      const rec = window.__SR_DEFER_LOG = window.__SR_DEFER_LOG || [];
      rec.push([job.label, job.w + 'x' + job.h, Math.round(performance.now() - tj)]);
    } catch (e) { /* 무시 */ }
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
    t.anisotropy = Math.min(8, _anisoCap);
    t.generateMipmaps = true;
    t.minFilter = THREE.LinearMipmapLinearFilter;
    if (opts.repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(opts.repeat[0], opts.repeat[1]); }
    DEFERRED_TEX.push({ w, h, draw, tex: t, label: opts.label || (w + 'x' + h) });
    DEFERRED_TEX_TOTAL += 1;
    /* v1.28.91 — GPU 컨텍스트 복구 후 캔버스 내용 소실 대비: 재페인트 등록 */
    registerCanvasRepaint(() => { const g2 = c.getContext('2d'); draw(g2, w, h); t.needsUpdate = true; });
    return t;
  }
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d');
  draw(g, w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  /* v1.28.36 — 비스듬히 보는 바닥·매트·라인 텍스처 선명도(블러·모아레 완화) */
  t.anisotropy = Math.min(8, _anisoCap);
  t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  if (opts.repeat) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(opts.repeat[0], opts.repeat[1]);
  }
  /* v1.28.91 — GPU 컨텍스트 복구 후 캔버스 내용 소실 대비: 재페인트 등록 */
  registerCanvasRepaint(() => { draw(g, w, h); t.needsUpdate = true; });
  return t;
}

/* v1.28.78 — PBR 데이터 맵(roughness/bump)용 경량 절차형 캔버스 텍스처(선형 색공간 · 다운로드 0) */
function dataTex(w, h, draw, repeat) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d');
  draw(g, w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.NoColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  if (repeat) t.repeat.set(repeat[0], repeat[1]);
  t.anisotropy = Math.min(4, _anisoCap);
  t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  /* v1.28.91 — GPU 컨텍스트 복구 후 캔버스 내용 소실 대비: 재페인트 등록 */
  registerCanvasRepaint(() => { draw(g, w, h); t.needsUpdate = true; });
  return t;
}

/* v1.28.78 — PBR 질감 512px 절차형: 체육관 마루 결(roughness/bump) */
function floorPbrMaps() {
  const rough = dataTex(512, 512, (g, w, h) => {
    g.fillStyle = '#4d4d4d'; g.fillRect(0, 0, w, h);          // 왁스 광택(≈0.30)
    let sd = 1717;
    const rnd = () => { sd = (sd * 1103515245 + 12345) & 0x7fffffff; return sd / 0x7fffffff; };
    for (let x = 0; x < w; x += 32) {                            // 플랭크별 미세한 광택 차이
      const v = Math.round(56 + rnd() * 46);
      g.fillStyle = 'rgb(' + v + ',' + v + ',' + v + ')';
      g.fillRect(x + 2, 0, 30, h);
      g.fillStyle = '#9a9a9a'; g.fillRect(x, 0, 2, h);          // 플랭크 이음매는 더 거침
    }
    for (let k = 0; k < 220; k++) {                              // 결 방향 미세 스크래치
      const x = rnd() * w, y = rnd() * h, l = 10 + rnd() * 34;
      g.strokeStyle = 'rgba(20,20,20,' + (0.10 + rnd() * 0.16).toFixed(3) + ')';
      g.lineWidth = 1;
      g.beginPath(); g.moveTo(x, y); g.lineTo(x + (rnd() - 0.5) * 2, y + l); g.stroke();
    }
  }, [7, 7]);
  const bump = dataTex(512, 512, (g, w, h) => {
    g.fillStyle = '#808080'; g.fillRect(0, 0, w, h);
    let sd = 919;
    const rnd = () => { sd = (sd * 1103515245 + 12345) & 0x7fffffff; return sd / 0x7fffffff; };
    for (let x = 0; x < w; x += 32) {
      const v = Math.round(110 + rnd() * 36);
      g.fillStyle = 'rgb(' + v + ',' + v + ',' + v + ')';
      g.fillRect(x + 1, 0, 31, h);
      g.fillStyle = '#2e2e2e'; g.fillRect(x, 0, 2, h);          // 이음매 홈
      for (let k = 0; k < 3; k++) {
        const gx = x + 5 + k * 9 + ((x * 7 + k * 13) % 5);
        g.fillStyle = 'rgba(40,40,40,0.45)'; g.fillRect(gx, 0, 1, h);
      }
    }
  }, [7, 7]);
  return { rough, bump, size: [512, 512] };
}

/* v1.28.78 — PBR 질감 512px 절차형: 코트 매트 입자(roughness/bump) */
function matPbrMaps() {
  const rough = dataTex(512, 512, (g, w, h) => {
    g.fillStyle = '#7c7c7c'; g.fillRect(0, 0, w, h);          // 매트 기본 거칠기(≈0.49)
    let sd = 991;
    const rnd = () => { sd = (sd * 1103515245 + 12345) & 0x7fffffff; return sd / 0x7fffffff; };
    for (let k = 0; k < 4200; k++) {                             // 매트 입자별 광택 변화
      const x = Math.floor(rnd() * w), y = Math.floor(rnd() * h);
      const v = Math.round(70 + rnd() * 92);
      g.fillStyle = 'rgba(' + v + ',' + v + ',' + v + ',0.72)';
      g.fillRect(x, y, 2, 2);
    }
    g.strokeStyle = '#d2d2d2'; g.lineWidth = 2;                 // 매트 이음매는 거침
    for (let i = 1; i < 10; i++) { g.beginPath(); g.moveTo(0, (h / 10) * i); g.lineTo(w, (h / 10) * i); g.stroke(); }
  }, [1, 1]);
  const bump = dataTex(512, 512, (g, w, h) => {
    const img = g.createImageData(w, h); const d = img.data;
    let sd = 4242;
    for (let i = 0; i < d.length; i += 4) {
      sd = (sd * 1103515245 + 12345) & 0x7fffffff;
      const v = 128 + Math.round(((sd / 0x7fffffff) - 0.5) * 84);
      d[i] = d[i + 1] = d[i + 2] = v; d[i + 3] = 255;
    }
    g.putImageData(img, 0, 0);
    g.strokeStyle = 'rgba(30,30,30,0.6)'; g.lineWidth = 2;
    for (let i = 1; i < 10; i++) { g.beginPath(); g.moveTo(0, (h / 10) * i); g.lineTo(w, (h / 10) * i); g.stroke(); }
  }, [1, 1]);
  return { rough, bump, size: [512, 512] };
}

/* v1.28.78 — PBR 질감: 네트 그물 실 굵기 bump + roughness(512×64 · 8px 격자) */
function netPbrMaps(cellPx) {
  const cell = cellPx || 4;
  const rough = dataTex(512, 64, (g, w, h) => {
    g.fillStyle = '#f0f0f0'; g.fillRect(0, 0, w, h);           // 구멍(투명)은 거침
    g.strokeStyle = '#5e5e5e'; g.lineWidth = 1.8;              // 실은 매끄럽게
    g.beginPath();
    for (let x = 0; x <= w; x += cell) { g.moveTo(x + 0.5, 0); g.lineTo(x + 0.5, h); }
    for (let y = 0; y <= h; y += cell) { g.moveTo(0, y + 0.5); g.lineTo(w, y + 0.5); }
    g.stroke();
    g.fillStyle = '#484848';
    for (let x = 0; x <= w; x += cell) for (let y = 0; y <= h; y += cell) g.fillRect(x - 1, y - 1, 2.6, 2.6);
  }, [1, 1]);
  const bump = dataTex(512, 64, (g, w, h) => {
    g.fillStyle = '#000000'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#ffffff'; g.lineWidth = 1.8;
    g.beginPath();
    for (let x = 0; x <= w; x += cell) { g.moveTo(x + 0.5, 0); g.lineTo(x + 0.5, h); }
    for (let y = 0; y <= h; y += cell) { g.moveTo(0, y + 0.5); g.lineTo(w, y + 0.5); }
    g.stroke();
    g.fillStyle = '#ffffff';
    for (let x = 0; x <= w; x += cell) for (let y = 0; y <= h; y += cell) g.fillRect(x - 1, y - 1, 2.6, 2.6);
  }, [1, 1]);
  return { rough, bump, size: [512, 64], cell };
}

/* v1.28.78 — 프로시저럴 도시 야경 밀도(InstancedMesh: 빌딩 1콜 + 안테나 1콜 + 비콘 Points 1콜) */
function buildCityDensity(parent, opt) {
  opt = opt || {};
  let sd = opt.seed || 20261230;
  const rnd = () => { sd = (sd * 1103515245 + 12345) & 0x7fffffff; return sd / 0x7fffffff; };
  const pal = opt.palette || ['#5fe6ff', '#ff5ad0', '#ffd98a', '#8f9cff', '#69ffd0'];
  const winTex = canvasTex(128, 256, (g, w, h) => {
    g.fillStyle = opt.wall || '#0b1230'; g.fillRect(0, 0, w, h);
    const cols = 8, rows = 16, cw = w / cols, ch = h / rows;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      if (rnd() < 0.40) continue;
      g.fillStyle = pal[Math.floor(rnd() * pal.length)];
      g.globalAlpha = 0.55 + rnd() * 0.45;
      g.fillRect(c * cw + 2, r * ch + 2.5, cw - 4, ch - 5);
    }
    g.globalAlpha = 1;
    g.fillStyle = 'rgba(0,0,0,0.38)';
    for (let r = 0; r < rows; r++) g.fillRect(0, r * ch, w, 1.5);
  });
  winTex.magFilter = THREE.NearestFilter;
  const N = opt.count || 26;
  const mat = new THREE.MeshBasicMaterial({ map: winTex, color: 0xffffff, toneMapped: false, fog: false });
  const inst = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), mat, N);
  const zBase = opt.z || 12.7;
  const col = new THREE.Color();
  const mm = new THREE.Matrix4(), qq = new THREE.Quaternion(), vv = new THREE.Vector3(), ss = new THREE.Vector3();
  const tops = [];
  const sideN = Math.floor(N * 0.3);
  for (let i = 0; i < N; i++) {
    let x, z, wd, ht, dp;
    if (i < sideN) {                       // 좌우 가장자리 옆 건물(|x| 9.4~13.4) — 코트 시야 가림 0
      const side = i % 2 === 0 ? -1 : 1;
      x = side * (9.4 + rnd() * 4.0); z = 4.5 + rnd() * 8.0; wd = 1.9 + rnd() * 1.8; ht = 4.2 + rnd() * 6.8; dp = 1.8 + rnd() * 1.8;
    } else {                               // 뒤쪽 스카이라인(z 13.0~16.0)
      x = (rnd() * 2 - 1) * 13.4; z = zBase + 0.3 + rnd() * 3.0; wd = 1.25 + rnd() * 1.7; ht = 3.0 + rnd() * 7.2; dp = 1.2 + rnd() * 1.4;
      tops.push([x, ht, z]);
    }
    vv.set(x, ht / 2, z); ss.set(wd, ht, dp); qq.identity();
    mm.compose(vv, qq, ss); inst.setMatrixAt(i, mm);
    col.set(opt.tint || 0xffffff).multiplyScalar(0.68 + rnd() * 0.42);
    inst.setColorAt(i, col);
  }
  inst.instanceMatrix.needsUpdate = true;
  if (inst.instanceColor) inst.instanceColor.needsUpdate = true;
  inst.frustumCulled = false; inst.name = opt.name || 'city-buildings';
  parent.add(inst);

  const AN = Math.min(14, tops.length);
  const aGeo = new THREE.CylinderGeometry(0.028, 0.05, 1, 5);
  aGeo.translate(0, 0.5, 0);
  const aMat = new THREE.MeshBasicMaterial({ color: opt.antenna || 0x9fb8ff, toneMapped: false, fog: false });
  const ants = new THREE.InstancedMesh(aGeo, aMat, AN);
  const bp = new Float32Array(AN * 3);
  for (let i = 0; i < AN; i++) {
    const t = tops[i]; const hgt = 1.1 + rnd() * 2.3;
    vv.set(t[0], t[1], t[2]); ss.set(1, hgt, 1); qq.identity(); mm.compose(vv, qq, ss); ants.setMatrixAt(i, mm);
    bp[i * 3] = t[0]; bp[i * 3 + 1] = t[1] + hgt; bp[i * 3 + 2] = t[2];
  }
  ants.instanceMatrix.needsUpdate = true; ants.frustumCulled = false; ants.name = (opt.name || 'city') + '-antennas';
  parent.add(ants);
  const bg = new THREE.BufferGeometry(); bg.setAttribute('position', new THREE.BufferAttribute(bp, 3));
  const beacons = new THREE.Points(bg, new THREE.PointsMaterial({ color: opt.beacon || 0xff4d5e, size: 0.24, sizeAttenuation: true, transparent: true, opacity: 0.95, depthWrite: false, toneMapped: false, fog: false }));
  beacons.name = (opt.name || 'city') + '-beacons'; beacons.frustumCulled = false;
  parent.add(beacons);
  return { buildings: inst, antennas: ants, beacons, count: N, antennasCount: AN, winSize: [128, 256], sideN };
}

/* v1.28.78 — 가짜 네온 글로우: 후처리 Bloom 없이 가벼운 radial-gradient additive 할로(인스턴스 1콜) */
function addGlowHalos(parent, spots, opt) {
  opt = opt || {};
  const tex = canvasTex(128, 128, (g, w, h) => {
    const rg = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    rg.addColorStop(0, 'rgba(255,255,255,0.95)'); rg.addColorStop(0.28, 'rgba(255,255,255,0.42)'); rg.addColorStop(0.62, 'rgba(255,255,255,0.10)'); rg.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = rg; g.fillRect(0, 0, w, h);
  });
  const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, opacity: opt.opacity == null ? 0.62 : opt.opacity, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, fog: false });
  const inst = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), mat, spots.length);
  const mm = new THREE.Matrix4(), qq = new THREE.Quaternion(), vv = new THREE.Vector3(), ss = new THREE.Vector3(), col = new THREE.Color();
  qq.setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI);
  spots.forEach((s, i) => {
    vv.set(s[0], s[1], s[2]); ss.set(s[3], s[4] || s[3], 1); mm.compose(vv, qq, ss); inst.setMatrixAt(i, mm);
    col.set(s[5] || '#5fe6ff'); inst.setColorAt(i, col);
  });
  inst.instanceMatrix.needsUpdate = true;
  if (inst.instanceColor) inst.instanceColor.needsUpdate = true;
  inst.frustumCulled = false; inst.name = opt.name || 'glow-halos'; inst.renderOrder = 5;
  parent.add(inst);
  return { inst, count: spots.length, size: [128, 128], additive: true };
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

/* v1.28.67 — 코트 반쪽 중앙에 은은한 셔틀콕 · COURT SMASH 엠블럼 데칼(양 반코트 2개)
 *  별도 오프스크린 캔버스에 꽉 찬 색으로 그린 뒤 globalAlpha 로 한 번에 얹어 겹침 알파 누적을 막는다.
 *  (흰·시안 계열 저알파 → 3종 코트 모두 배경 대비를 해치지 않는 스포츠 코트 워터마크)
 *  텍스처 좌표 기준: 코트 매트 7.3m×14.7m → 512×1024 (약 70px/m). 반코트 중앙 z=±3.55m → cy = h/2 ± 247. */
function paintCourtDecal(g, cx, cy, r, color, alpha) {
  const N = Math.ceil(r * 2 + 6);
  const tc = document.createElement('canvas'); tc.width = N; tc.height = N;
  const c = tc.getContext('2d');
  c.translate(N / 2, N / 2);
  c.fillStyle = color; c.strokeStyle = color;
  /* 바깥 링 + 안쪽 얇은 링 */
  c.lineWidth = Math.max(2.4, r * 0.060);
  c.beginPath(); c.arc(0, 0, r * 0.96, 0, Math.PI * 2); c.stroke();
  c.lineWidth = Math.max(1.2, r * 0.028);
  c.beginPath(); c.arc(0, 0, r * 0.81, 0, Math.PI * 2); c.stroke();
  /* 셔틀콕 실루엣 — 위로 퍼지는 깃 5장 + 코르크 볼 */
  c.save();
  c.translate(0, r * 0.04);
  for (let i = -2; i <= 2; i++) {
    c.save();
    c.rotate(i * 0.20);
    c.beginPath();
    c.moveTo(-r * 0.070, r * 0.10);
    c.lineTo(-r * 0.150, -r * 0.52);
    c.lineTo(r * 0.150, -r * 0.52);
    c.lineTo(r * 0.070, r * 0.10);
    c.closePath(); c.fill();
    c.restore();
  }
  /* 깃 상단 밴드 + 코르크 */
  c.fillRect(-r * 0.34, -r * 0.56, r * 0.68, r * 0.085);
  c.beginPath(); c.arc(0, r * 0.22, r * 0.135, 0, Math.PI * 2); c.fill();
  c.restore();
  /* 아래쪽 COURT SMASH 문구(작게) */
  c.save();
  c.font = '900 ' + Math.max(9, Math.round(r * 0.17)) + 'px system-ui, -apple-system, sans-serif';
  c.textAlign = 'center'; c.textBaseline = 'middle';
  c.fillText('COURT SMASH', 0, r * 0.60);
  c.restore();
  g.save();
  g.globalAlpha = alpha;
  g.drawImage(tc, cx - N / 2, cy - N / 2);
  g.restore();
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
 *  v1.28.66 — 파 엔드 관중석 일러스트 배경 (2048×512 · 80px/m)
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
  /* v1.28.80 — 관중석 색감을 국제대회 중계처럼 어두운 네이비·딥 슬레이트 블루·차콜 계열로 차분하게
   *  (사용자: "배경 관중석 원색 알록달록 블록 느낌 완전히 빼 주세요" · "실제 국제대회처럼 차분하게 톤다운") */
  /* v1.28.91 — 전체 화사한 밝기 업: 어두운 네이비 관중석 → 밝은 사파이어·스카이 블루 관중석(하루 낮 경기장 톤) */
  /* v1.28.91 — 밝은 사파이어 관중석: 좌석은 중간 톤, 관중은 밝은 하늘·화이트·미드 블루로 또렷하게 읽히도록 */
  const JERSEY = ['#9cc2e6', '#5a8cc4', '#c9dcf0', '#3f74ac', '#6f9fd2', '#b6d3ee', '#4c80ba', '#84b0dc', '#3a6ca4', '#a8cbea'];
  const HAIR = ['#1c2740', '#232f4c', '#2a3756', '#1a2338', '#273350', '#2d3b5c'];
  const SKIN = ['#dcb79e', '#e5c3ac', '#d4ad94', '#ecd0bb', '#dab59d'];
  const ASLE = [-8.6, -2.9, 2.9, 8.6];
  const teamPal = (x) => x < -7 ? ['#6f9fd2', '#3f74ac', '#a8cbea', '#4c80ba', '#84b0dc']
    : x < -2 ? ['#78a8d8', '#4479b2', '#b0d0ec', '#5287be', '#8cb6e0']
      : x < 3 ? ['#6a9bce', '#3c71a8', '#a2c7e8', '#487db6', '#80aedc']
        : x < 8 ? ['#74a4d6', '#4277b0', '#acceec', '#4f84bc', '#88b4e0']
          : ['#6f9fd2', '#3b70a8', '#a4c8e8', '#4a7fb8', '#7eacda'];

  g.fillStyle = '#2a64a8'; g.fillRect(0, 0, w, h);   // v1.28.91 — #07162a → 밝은 사파이어

  // ── 난간(0.92~1.02) · 전면 배리어(0~0.92) ──
  g.fillStyle = '#46a0ea'; g.fillRect(0, Y(1.02), w, Y(0.92) - Y(1.02));
  g.fillStyle = 'rgba(190,232,255,0.95)'; g.fillRect(0, Y(1.02), w, 2);
  const barG = g.createLinearGradient(0, Y(0.92), 0, Y(0));
  barG.addColorStop(0, '#2a5f9e'); barG.addColorStop(0.5, '#1a4a82'); barG.addColorStop(1, '#144070');
  g.fillStyle = barG; g.fillRect(0, Y(0.92), w, Y(0) - Y(0.92));
  g.fillStyle = 'rgba(8,30,60,0.52)';
  for (let x = -12.8; x < 12.8; x += 1.6) g.fillRect(X(x) - 1, Y(0.92), 2, Y(0) - Y(0.92));
  g.fillStyle = '#d6ff4f'; g.fillRect(0, Y(0.92) - 3, w, 3);
  g.fillStyle = 'rgba(79,195,247,0.8)'; g.fillRect(0, Y(0.86) - 2, w, 2);

  // ── 발코니 파시아 + LED 리본(3.54~4.34) ──
  const fasG = g.createLinearGradient(0, Y(4.34), 0, Y(3.54));
  fasG.addColorStop(0, '#235c9a'); fasG.addColorStop(1, '#1a4a84');
  g.fillStyle = fasG; g.fillRect(0, Y(4.34), w, Y(3.54) - Y(4.34));
  g.fillStyle = '#123f74'; g.fillRect(0, Y(4.28), w, Y(3.60) - Y(4.28));
  g.fillStyle = 'rgba(180,220,255,0.12)';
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
      g.save();
      /* v1.28.83 — 부팅 멈춤 수정: g.filter='blur(1.25px)' 를 줄마다 걸면 2048×512 캔버스 한 장에
       *  소프트웨어 래스터에서 19초가 걸렸습니다(실기기·원격 브라우저 "게임이 안 들어가져"의 원인).
       *  필터 대신 아래 색·명암을 차분하게 둬 거리감만 유지합니다(그리기 자체는 수십 ms). */
      const yb = yBase + r * rowH;
      const yt = yb + rowH;
      const tg = g.createLinearGradient(0, Y(yt), 0, Y(yb));
      tg.addColorStop(0, '#3b78bc'); tg.addColorStop(1, '#1f4f88');   // v1.28.91 — 밝은 사파이어 좌석
      g.fillStyle = tg; g.fillRect(0, Y(yt), w, Y(yb) - Y(yt) + 1);
      // 좌석 등받이 — 차분한 딥 슬레이트 블루 (원색 팀 컬러 블록 제거)
      const seatStep = 0.46;
      for (let sx = -12.6; sx < 12.8; sx += seatStep) {
        const block = Math.floor((12.8 - sx) / 3.4) % 3;
        g.fillStyle = block === 0 ? 'rgba(130,180,235,0.42)' : block === 1 ? 'rgba(150,198,245,0.36)' : 'rgba(110,164,222,0.46)';
        g.fillRect(X(sx + 0.05), Y(yb + 0.33 * sc), 0.36 * sc * PXM, 0.26 * sc * PXM);
      }
      // 관중 — v1.28.80 미세 블러(거리감·보케) 처리로 실루엣처럼 부드럽게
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
          if (rnd() < 0.42) {
            g.fillStyle = rnd() < 0.5 ? '#46a0ea' : '#3a8ad6';   /* v1.28.91 — 밝은 하늘 블루 응원 깃발 */
            g.fillRect(fx + dir * bW * 0.72 - 8, shY - 0.32 * s * PXM, 16, 11);
          }
        }
        // 몸통(둥근 어깨) + 아래 그늘 + 윤곽
        g.fillStyle = jersey;
        rrPath(g, fx - bW / 2, shY, bW, hipY - shY, bW * 0.32);
        g.fill();
        const bg = g.createLinearGradient(0, shY, 0, hipY);
        bg.addColorStop(0, 'rgba(255,255,255,0.18)'); bg.addColorStop(0.5, 'rgba(0,0,0,0)'); bg.addColorStop(1, 'rgba(12,40,76,0.50)');
        g.fillStyle = bg; rrPath(g, fx - bW / 2, shY, bW, hipY - shY, bW * 0.32); g.fill();
        g.strokeStyle = 'rgba(10,30,60,0.55)'; g.lineWidth = 1.1;
        rrPath(g, fx - bW / 2, shY, bW, hipY - shY, bW * 0.32); g.stroke();
        // 머리(어둡게 톤다운한 피부) + 헤어/모자
        g.fillStyle = skin; g.beginPath(); g.arc(fx, headY, hR, 0, TAU); g.fill();
        g.strokeStyle = 'rgba(10,30,60,0.45)'; g.lineWidth = 1; g.stroke();
        if (rnd() < 0.16) {
          g.fillStyle = jersey; g.beginPath(); g.arc(fx, headY - hR * 0.12, hR * 1.04, Math.PI, TAU); g.fill();
          g.fillRect(fx - hR * 1.04, headY - hR * 0.2, hR * 2.08, hR * 0.26);
        } else {
          g.fillStyle = hair; g.beginPath(); g.arc(fx, headY - hR * 0.1, hR * 1.04, Math.PI * 1.02, Math.PI * 1.98); g.fill();
        }
        // 어깨 아래 잘룩한 그림자(앞줄과 구분)
        g.fillStyle = 'rgba(8,30,60,0.55)'; g.fillRect(0, Y(yb) - 1.5, w, 3);
      }
      g.restore();
    }
    // 계단 통로(멀리언처럼 보이는 수직 통로 + 계단선 + 난간)
    for (const ax of ASLE) {
      const x0 = X(ax + 0.34), x1 = X(ax - 0.34);
      g.fillStyle = '#143c6e'; g.fillRect(x0, Y(yTop), x1 - x0, Y(yBase) - Y(yTop));
      g.fillStyle = 'rgba(150,200,245,0.5)';
      g.fillRect(x0, Y(yTop), 2, Y(yBase) - Y(yTop)); g.fillRect(x1 - 2, Y(yTop), 2, Y(yBase) - Y(yTop));
      for (let r = 0; r < nRows; r++) {
        const ys = Y(yBase + r * rowH);
        g.fillStyle = 'rgba(200,230,255,0.6)'; g.fillRect(x0 + 3, ys - 2, x1 - x0 - 6, 2);
        g.fillStyle = 'rgba(255,240,190,0.85)'; g.fillRect((x0 + x1) / 2 - 1.5, ys - 7, 3, 3);
      }
    }
    // 공기 원근 안개 — 위(먼 쪽)로 갈수록 푸른 빛이 끼어 밀려남
    const hz = g.createLinearGradient(0, Y(yTop), 0, Y(yBase));
    hz.addColorStop(0, 'rgba(200,230,252,0.20)'); hz.addColorStop(0.5, 'rgba(200,230,252,0.07)'); hz.addColorStop(1, 'rgba(200,230,252,0)');
    g.fillStyle = hz; g.fillRect(0, Y(yTop), w, Y(yBase) - Y(yTop));
  };

  deck(1.02, 6, 0.42, 1.0, 0.95);     // 아래층 6열 (1.02~3.54)
  deck(4.34, 5, 0.38, 0.86, 0.9);     // 위층 5열 (4.34~6.24)

  // ── 상단 파시아(6.24~6.40) + 경기장 조명 점 ──
  g.fillStyle = '#1a4a84'; g.fillRect(0, 0, w, Y(6.24));
  g.fillStyle = 'rgba(140,206,246,0.9)'; g.fillRect(0, Y(6.28) - 2, w, 3);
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
    if (x0 === 0) { sg.addColorStop(0, 'rgba(12,40,76,0.28)'); sg.addColorStop(1, 'rgba(12,40,76,0)'); }
    else { sg.addColorStop(0, 'rgba(12,40,76,0)'); sg.addColorStop(1, 'rgba(12,40,76,0.28)'); }
    g.fillStyle = sg; g.fillRect(x0, 0, x1 - x0, h);
  }
  // v1.28.80 — 은은한 응원 불빛(보케 점): 작은 시안/화이트 점이 살짝 반짝 (원색·흰 플래시 남발 제거)
  for (let i = 0; i < 86; i++) {
    const px = X(-12 + rnd() * 24), py = Y(1.25 + rnd() * 4.8);
    const warm = rnd() < 0.14;
    const r = 2.2 + rnd() * 3.6;
    const col = warm ? '180,220,255' : (rnd() < 0.5 ? '150,225,255' : '235,246,255');
    const a = 0.16 + rnd() * 0.30;
    const bg2 = g.createRadialGradient(px, py, 0, px, py, r);
    bg2.addColorStop(0, 'rgba(' + col + ',' + a.toFixed(2) + ')');
    bg2.addColorStop(0.45, 'rgba(' + col + ',' + (a * 0.45).toFixed(2) + ')');
    bg2.addColorStop(1, 'rgba(' + col + ',0)');
    g.fillStyle = bg2; g.beginPath(); g.arc(px, py, r, 0, TAU); g.fill();
  }
  // 대기 원근 헤이즈 — 관중석 전체를 살짝 푸른 어둠으로 덮어 차분하게
  const hzAll = g.createLinearGradient(0, 0, 0, Y(1.0));
  hzAll.addColorStop(0, 'rgba(190,226,250,0.12)'); hzAll.addColorStop(0.55, 'rgba(190,226,250,0.05)'); hzAll.addColorStop(1, 'rgba(190,226,250,0.02)');
  g.fillStyle = hzAll; g.fillRect(0, 0, w, Y(1.0));
}

/* ============================================================
 *  v1.28.66 — 채광창 밴드(27.6m × 6.3m · 2048×512): 하늘 유리 + 창틀 격자 + 태양 광휘
 *  world y 6.0(아래)~12.3(위) · 캔버스 왼쪽 = 화면 왼쪽(world +x)
 * ============================================================ */
function paintSkyBand(g, w, h) {
  const PXM = w / 27.6;
  const X = (x) => (13.8 - x) * PXM;
  const Y = (y) => h * (12.3 - y) / 6.3;
  const sky = g.createLinearGradient(0, h, 0, 0);
  sky.addColorStop(0, '#8cc2f0'); sky.addColorStop(0.32, '#a4d2f5'); sky.addColorStop(0.72, '#cbe8fc'); sky.addColorStop(1, '#e4f5ff');   // v1.28.91 — 채광창 하늘 밝게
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

/* ============================================================
 * v1.28.76 — 입체감 강화 공통 헬퍼
 *   · contactTexShared()  : 접지 그림자(contact shadow) 라디얼 텍스처
 *   · sheenTexShared()    : 코트 바닥 천장 채광 반사(sheen) 레이어 텍스처
 *   · addSheenPlane()     : 매트/바닥 위 애디티브 광택 평면 1장(드로우콜 +1)
 *   · makeNetWaver()      : 셔틀이 네트·테이프를 치거나 스칠 때 상단 테이프·그물·코드가
 *                           감쇠 사인파로 "출렁!" 흔들리는 정점 변형(드로우콜 +0)
 * ============================================================ */
let _contactTex = null, _sheenTex = null;
function contactTexShared() {
  if (_contactTex) return _contactTex;
  _contactTex = canvasTex(128, 128, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    const rg = g.createRadialGradient(w / 2, h / 2, 2, w / 2, h / 2, w / 2);
    rg.addColorStop(0, 'rgba(0,0,0,0.74)');
    rg.addColorStop(0.40, 'rgba(0,0,0,0.52)');
    rg.addColorStop(0.76, 'rgba(0,0,0,0.15)');
    rg.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = rg; g.fillRect(0, 0, w, h);
  });
  return _contactTex;
}
function sheenTexShared() {
  if (_sheenTex) return _sheenTex;
  _sheenTex = canvasTex(256, 256, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    /* 천장 라인등이 매트에 비치는 대각 반사 띠 4줄 */
    g.save();
    g.translate(w / 2, h / 2); g.rotate(-0.42);
    for (const [x0, bw, a] of [[-105, 26, 0.30], [-38, 54, 0.42], [44, 30, 0.28], [98, 20, 0.18]]) {
      const lg = g.createLinearGradient(x0 - bw, 0, x0 + bw, 0);
      lg.addColorStop(0, 'rgba(255,252,240,0)'); lg.addColorStop(0.5, 'rgba(255,252,240,' + a + ')'); lg.addColorStop(1, 'rgba(255,252,240,0)');
      g.fillStyle = lg; g.fillRect(x0 - bw, -h * 2, bw * 2, h * 4);
    }
    g.restore();
    /* 중앙(네트 앞) 채광 하이라이트 풀 */
    const rg = g.createRadialGradient(w * 0.5, h * 0.5, 6, w * 0.5, h * 0.5, w * 0.46);
    rg.addColorStop(0, 'rgba(255,255,246,0.36)'); rg.addColorStop(0.55, 'rgba(240,255,236,0.12)'); rg.addColorStop(1, 'rgba(240,255,236,0)');
    g.fillStyle = rg; g.fillRect(0, 0, w, h);
  });
  return _sheenTex;
}
function addSheenPlane(parent, ww, ll, y, name) {
  const mat = new THREE.MeshBasicMaterial({
    map: sheenTexShared(), transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending,
    depthWrite: false, toneMapped: false, fog: false,
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(ww, ll), mat);
  m.rotation.x = -Math.PI / 2;
  m.position.y = y;
  m.renderOrder = 1;
  m.name = name || 'court-sheen';
  parent.add(m);
  return m;
}
function makeNetWaver(parts) {
  const tapeGeo = parts.tapeGeo, netMesh = parts.netMesh, cord = parts.cord;
  const postX = parts.postX;
  const tapePos = tapeGeo.attributes.position, tapeBase = tapePos.array.slice();
  const netPos = netMesh.geometry.attributes.position, netBase = netPos.array.slice();
  const cordPos = cord.geometry.attributes.position, cordBase = cordPos.array.slice();
  let netMinY = 1e9, netMaxY = -1e9;
  for (let i = 1; i < netBase.length; i += 3) { if (netBase[i] < netMinY) netMinY = netBase[i]; if (netBase[i] > netMaxY) netMaxY = netBase[i]; }
  const spanY = Math.max(0.001, netMaxY - netMinY);
  const OMEGA = 18.0;       /* rad/s — 출렁 진동 */
  const SIGMA = 1.05;       /* 흔들리는 좌우 폭(m) */
  const DAMP = 3.4;         /* 감쇠 */
  const PROP = 0.085;       /* 파동 전파 지연(s/m) */
  const LIFE = 2.4;
  const st = { amp: 0, t: 9, x0: 0, dir: 1, hits: 0, maxDz: 0, peak: 0, applied: false };
  function dispAt(x, t) {
    if (t >= LIFE || st.amp <= 0) return 0;
    const tt = t - Math.abs(x - st.x0) * PROP;
    if (tt < 0) return 0;
    const edge = Math.max(0, 1 - Math.pow(Math.abs(x) / postX, 8));
    const d = x - st.x0;
    const env = Math.exp(-DAMP * tt) * Math.cos(OMEGA * tt);
    const loc = Math.exp(-(d * d) / (2 * SIGMA * SIGMA)) - 0.32 * Math.exp(-(d * d) / (2 * (SIGMA * 2.4) * (SIGMA * 2.4)));
    return st.amp * st.dir * edge * env * loc;
  }
  function restore() {
    tapePos.array.set(tapeBase); tapePos.needsUpdate = true;
    netPos.array.set(netBase); netPos.needsUpdate = true;
    cordPos.array.set(cordBase); cordPos.needsUpdate = true;
    st.applied = false;
  }
  return {
    hit(amp, x, dir) {
      st.amp = Math.min(0.42, Math.max(st.amp * Math.max(0, 1 - st.t * 0.5), amp));
      st.t = 0; st.dir = dir >= 0 ? 1 : -1;
      st.x0 = Math.max(-postX + 0.35, Math.min(postX - 0.35, x || 0));
      st.hits += 1;
      return st.hits;
    },
    update(dt) {
      st.t += dt;
      if (st.t >= LIFE || st.amp <= 0.0004) {
        if (st.applied) restore();
        st.maxDz = 0;
        return;
      }
      let mdz = 0;
      for (let i = 0; i < tapeBase.length; i += 3) {
        const x = tapeBase[i], y = tapeBase[i + 1], bz = tapeBase[i + 2];
        const dz = dispAt(x, st.t);
        tapePos.array[i + 2] = bz + dz;
        tapePos.array[i + 1] = y - 0.24 * Math.abs(dz);
        if (Math.abs(dz) > mdz) mdz = Math.abs(dz);
      }
      tapePos.needsUpdate = true;
      for (let i = 0; i < netBase.length; i += 3) {
        const x = netBase[i], y = netBase[i + 1], bz = netBase[i + 2];
        const v = Math.max(0, Math.min(1, (y - netMinY) / spanY));
        const dz = dispAt(x, st.t) * (0.30 + 0.70 * v);
        netPos.array[i + 2] = bz + dz;
        netPos.array[i + 1] = y - 0.10 * Math.abs(dz) * v;
      }
      netPos.needsUpdate = true;
      for (let i = 0; i < cordBase.length; i += 3) {
        const x = cordBase[i], y = cordBase[i + 1];
        const dz = dispAt(x, st.t);
        cordPos.array[i + 2] = cordBase[i + 2] + dz;
        cordPos.array[i + 1] = y - 0.26 * Math.abs(dz);
      }
      cordPos.needsUpdate = true;
      st.applied = true;
      st.maxDz = mdz;
      if (mdz > st.peak) st.peak = mdz;
    },
    state() {
      return { amp: +st.amp.toFixed(3), t: +st.t.toFixed(2), x0: +st.x0.toFixed(2), dir: st.dir, hits: st.hits,
        maxDz: +st.maxDz.toFixed(3), peak: +st.peak.toFixed(3), active: st.applied };
    },
    resetPeak() { st.peak = 0; return true; },
  };
}

export function buildGym(scene, renderer) {
  /* v1.28.91 — 비등방성 상한(최대 8) — 매트·원목 마루·네트 등 주요 텍스처에 일관 적용 */
  try {
    const mx = (renderer && renderer.capabilities && renderer.capabilities.getMaxAnisotropy) ? renderer.capabilities.getMaxAnisotropy() : 4;
    _anisoCap = Math.max(1, Math.min(8, mx || 4));
  } catch (e) { _anisoCap = 4; }
  /* v1.26.2 — 코트 스킨: root 아래에 스킨별 묶음(gym·beach·neon)을 두고
   *  보이는 묶음만 렌더합니다. 안 보이는 묶음은 드로우콜·조명 계산에서 빠집니다. */
  const root = new THREE.Group();
  root.name = 'court-root';
  scene.add(root);
  const group = new THREE.Group();        // 실내 체육관(기본) 전용
  group.name = 'skin-gym';
  root.add(group);

  /* v1.28.66 — PMREM 환경맵은 부팅 후 청크(ensureEnv)로 미룹니다.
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
  const hemi = new THREE.HemisphereLight(0xf4fffa, 0xd2efdc, 1.58);   // v1.28.91 — 밝고 화사한 체육관(1.38→1.58)
  scene.add(hemi);
  const key = new THREE.DirectionalLight(0xfff7e6, 2.55);   // v1.28.91 — 키라이트 2.3→2.55(단계별 th.key 가 덮어씀)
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
  const rim = new THREE.DirectionalLight(0xdff0ff, 1.20);   // v1.28.91 — 0.85→1.20
  rim.position.set(6, 8, -9);
  scene.add(rim);
  // 창문 빛 — 한쪽 벽에서 들어오는 넓은 자연광(밝은 홀 느낌)
  const windowLight = new THREE.DirectionalLight(0xeaf6ff, 0.95);   // v1.28.91 — 0.65→0.95
  windowLight.position.set(8, 6, 9);
  scene.add(windowLight);

  const lampA = new THREE.PointLight(0xfffaf0, 104, 24, 2);   // v1.28.91 — 88→104(+18%)
  lampA.position.set(-4.5, 8.6, -4);
  const lampB = new THREE.PointLight(0xfffaf0, 104, 24, 2);   // v1.28.91 — 88→104(+18%)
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
  /* v1.28.78 — PBR 질감: 마루 결 roughnessMap/bumpMap (512px 절차형) */
  const floorPbr = floorPbrMaps();
  const floorMat = new THREE.MeshStandardMaterial({
    map: floorTex, roughness: 1.0, roughnessMap: floorPbr.rough, bumpMap: floorPbr.bump, bumpScale: 0.012,
    metalness: 0.06, color: 0xfbf2e4, envMapIntensity: 1.35,
  });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(34, 40), floorMat);
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -0.02;
  floor.receiveShadow = true;
  group.add(floor);

  /* ---------- 코트 매트 ---------- */
  // 매트 텍스처는 밝은 중성 회색으로 그리고, 무대 단계마다 material.color 로 색을 입힙니다
  //  (학교 체육관 초록 → 지역 리그 → 전국대회 파랑 → 아레나 네이비 → 체전급 청록)
  const matW = COURT.MAT.x * 2, matL = COURT.MAT.z * 2;
  const matTex = canvasTex(512, 1024, (g, w, h) => {
    /* v1.28.66 — 에메랄드 매트 입체감: 가장자리는 깊고 중앙(네트 앞)은 조명이 떨어지는 밝은 하이라이트 */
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
    /* v1.28.67 — 반코트 중앙 엠블럼 데칼(실내 체육관) */
    paintCourtDecal(g, w * 0.5, h * 0.5 - 247, 91, '#ffffff', 0.11);
    paintCourtDecal(g, w * 0.5, h * 0.5 + 247, 91, '#ffffff', 0.11);
  });
  /* v1.28.78 — PBR 질감: 매트 입자 roughnessMap/bumpMap (512px 절차형) */
  const matPbr = matPbrMaps();
  const matMat = new THREE.MeshStandardMaterial({ map: matTex, roughness: 1.0, roughnessMap: matPbr.rough, bumpMap: matPbr.bump, bumpScale: 0.012, metalness: 0.05, color: 0x1a6b47, envMapIntensity: 1.05 });
  const mat = new THREE.Mesh(new THREE.PlaneGeometry(matW, matL), matMat);
  mat.rotation.x = -Math.PI / 2;
  mat.position.y = 0.002;
  mat.receiveShadow = true;
  group.add(mat);

  /* ============ v1.28.83 — 실사급 생성 텍스처(원목 마루 · 녹색 PVC 매트) 비동기 로드 ============
   *  · floor(34×40m): gym-wood.webp 를 SR_REPEAT.wood 로 타일 → floorMat.map 교체(재질색=흰색).
   *  · mat(7.3×14.7m): bwf-mat.webp 를 SR_REPEAT.mat 로 512×1024 캔버스에 타일한 뒤 기존의
   *    중앙 조명 하이라이트·가장자리 그늘·매트 이음매·COURT SMASH 엠블럼을 그대로 얹어 matTexPhoto 로 만듭니다.
   *    녹색 무대(school/local)에서만 map 으로 쓰고, 파랑·네이비·청록 무대(national/arena/champ)는
   *    기존 절차형 캔버스 + 무대 색조를 유지합니다.
   *  · 실패(오프라인·파일 없음)해도 기존 절차형 텍스처가 그대로 보입니다(폴백).
   *  · 다른 코트 스킨 4종(해변·네온·선셋·블로솜)은 각자 빌더의 텍스처를 그대로 유지합니다. */
  const srTex = { wood: { loaded: false, error: null, w: 0, h: 0 }, mat: { loaded: false, error: null, w: 0, h: 0 } };
  let srFloorTex = null, matTexPhoto = null, srMatMean = null;
  const matTexBase = matTex;
  const _srLoader = new THREE.TextureLoader();
  function _srPrep(t, repeat) {
    t.colorSpace = THREE.SRGBColorSpace;
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(repeat[0], repeat[1]);
    t.anisotropy = Math.min(8, _anisoCap);
    t.generateMipmaps = true;
    t.minFilter = THREE.LinearMipmapLinearFilter;
    return t;
  }
  function _paintMatPhoto(img) {
    const c = document.createElement('canvas'); c.width = 512; c.height = 1024;
    const g = c.getContext('2d');
    const rx = SR_REPEAT.mat[0], ry = SR_REPEAT.mat[1];
    const tw = c.width / rx, th = c.height / ry;
    /* v1.28.91 — 캔버스 내용 소실 대비 재페인트용으로 그리기 자체를 함수로 감싸 돕니다 */
    const paint = (gx) => {
      const g = gx;
      try { g.clearRect(0, 0, c.width, c.height); } catch (e) { /* 무시 */ }
      for (let j = 0; j < ry; j++) for (let i = 0; i < rx; i++) g.drawImage(img, i * tw, j * th, tw, th);
      /* 중앙 조명 하이라이트(은은한 타원) — 기존 절차형 매트와 같은 위치 */
      g.save();
      g.translate(c.width * 0.5, c.height * 0.5); g.scale(0.8, 1);
      const rg = g.createRadialGradient(0, 0, 8, 0, 0, c.height * 0.33);
      rg.addColorStop(0, 'rgba(255,255,255,0.11)'); rg.addColorStop(0.55, 'rgba(255,255,255,0.045)'); rg.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = rg; g.fillRect(-c.width, -c.height, c.width * 2, c.height * 2);
      g.restore();
      /* 좌우 가장자리 그늘 */
      for (const sx of [0, c.width - 70]) {
        const eg = g.createLinearGradient(sx, 0, sx + 70, 0);
        if (sx === 0) { eg.addColorStop(0, 'rgba(4,28,22,0.42)'); eg.addColorStop(1, 'rgba(4,28,22,0)'); }
        else { eg.addColorStop(0, 'rgba(4,28,22,0)'); eg.addColorStop(1, 'rgba(4,28,22,0.42)'); }
        g.fillStyle = eg; g.fillRect(sx, 0, 70, c.height);
      }
      /* 매트 이음매 9줄 */
      g.strokeStyle = 'rgba(0,0,0,0.17)'; g.lineWidth = 2;
      for (let i = 1; i < 10; i++) { g.beginPath(); g.moveTo(0, (c.height / 10) * i); g.lineTo(c.width, (c.height / 10) * i); g.stroke(); }
      /* 반코트 중앙 엠블렘(유지) */
      paintCourtDecal(g, c.width * 0.5, c.height * 0.5 - 247, 91, '#ffffff', 0.12);
      paintCourtDecal(g, c.width * 0.5, c.height * 0.5 + 247, 91, '#ffffff', 0.12);
    };
    paint(g);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = Math.min(8, _anisoCap);
    t.generateMipmaps = true;
    t.minFilter = THREE.LinearMipmapLinearFilter;
    registerCanvasRepaint(() => { try { paint(c.getContext('2d')); t.needsUpdate = true; } catch (e) { /* 무시 */ } });
    return t;
  }
  /* 마루 PBR(광택·요철)도 같은 타일 비율로 맞춰 결 방향이 어긋나지 않게 */
  floorPbr.rough.repeat.set(SR_REPEAT.wood[0], SR_REPEAT.wood[1]);
  floorPbr.bump.repeat.set(SR_REPEAT.wood[0], SR_REPEAT.wood[1]);
  _srLoader.load(SR_TEX_URL.wood, (t) => {
    _srPrep(t, SR_REPEAT.wood);
    srFloorTex = t;
    floorMat.map = t;
    floorMat.color.setHex(SR_FLOOR_TINT);
    floorMat.needsUpdate = true;
    srTex.wood.loaded = true; srTex.wood.w = t.image.width; srTex.wood.h = t.image.height;
  }, undefined, (e) => { srTex.wood.error = String((e && e.message) || e || 'load-error'); });
  _srLoader.load(SR_TEX_URL.mat, (t) => {
    const img = t.image;
    matTexPhoto = _paintMatPhoto(img);
    try {
      const mc = matTexPhoto.image.getContext('2d').getImageData(0, 0, 512, 1024).data;
      let r0 = 0, g0 = 0, b0 = 0, n0 = 0;
      for (let i = 0; i < mc.length; i += 4 * 97) { r0 += mc[i]; g0 += mc[i + 1]; b0 += mc[i + 2]; n0++; }
      srMatMean = [Math.round(r0 / n0), Math.round(g0 / n0), Math.round(b0 / n0)];
    } catch (e) { srMatMean = null; }
    srTex.mat.loaded = true; srTex.mat.w = img.width; srTex.mat.h = img.height;
    setStage(stageId);        // 녹색 무대(school/local)면 즉시 실사 매트로 교체
  }, undefined, (e) => { srTex.mat.error = String((e && e.message) || e || 'load-error'); });

  /* ---------- v1.28.76 — 코트 바닥 광택(sheen) + 접지 그림자(contact shadow) ----------
   *  · 매트 위 천장 채광 반사 레이어(애디티브 1콜) — 밋밋한 매트에 광택·원근감을 줍니다.
   *  · 마루 바닥에도 같은 반사 풀 1장(낮은 불투명도).
   *  · 접지 그림자: 선수 2명(동적) + 네트 폴·심판대·스툴·네트 아래 띠 → InstancedMesh 1콜. */
  const matSheen = addSheenPlane(group, matW, matL, 0.0045, 'mat-sheen');
  matSheen.material.opacity = 0.34;
  const floorSheen = addSheenPlane(group, 17, 23, -0.010, 'floor-sheen');
  floorSheen.material.opacity = 0.16;
  const contactMat = new THREE.MeshBasicMaterial({ map: contactTexShared(), transparent: true, depthWrite: false, toneMapped: false });
  const contactGeo = new THREE.PlaneGeometry(1, 1); contactGeo.rotateX(-Math.PI / 2);
  const CONTACT_N = 7;
  const contacts = new THREE.InstancedMesh(contactGeo, contactMat, CONTACT_N);
  contacts.name = 'contact-shadows'; contacts.renderOrder = 1; contacts.frustumCulled = false;
  const _cM = new THREE.Matrix4(); const _cQ = new THREE.Quaternion(); const _cP = new THREE.Vector3(); const _cS = new THREE.Vector3();
  function setContact(i, x, z, sx, sz, y) {
    _cP.set(x, y == null ? 0.007 : y, z); _cS.set(sx, 1, sz == null ? sx : sz);
    _cM.compose(_cP, _cQ, _cS); contacts.setMatrixAt(i, _cM); contacts.instanceMatrix.needsUpdate = true;
  }
  /* 0·1 내 선수·상대(동적) / 2·3 네트 폴 / 4 심판대 / 5 왼쪽 스툴 / 6 네트 아래 띠 그림자 */
  setContact(0, 0, -2.6, 0.98);
  setContact(1, 0, 3.2, 0.98);
  setContact(2, -COURT.POST_X, 0, 0.86);
  setContact(3, COURT.POST_X, 0, 0.86);
  setContact(4, COURT.POST_X + 0.55, -1.15, 0.78);
  setContact(5, -(COURT.POST_X + 0.7), 1.25, 0.56);
  setContact(6, 0, 0, 6.6, 0.42);
  root.add(contacts);

  /* v1.28.80 — 로비 캐릭터 발밑 '찰싹' 전용 접지 그림자(더 진하고 촘촘 · 로비에서만 표시, 1콜) */
  const lobbyContactMat = new THREE.MeshBasicMaterial({ map: contactTexShared(), transparent: true, depthWrite: false, toneMapped: false });
  const lobbyContactMesh = new THREE.Mesh(contactGeo, lobbyContactMat);
  lobbyContactMesh.name = 'lobby-contact';
  lobbyContactMesh.position.set(0, 0.012, -2.6);
  lobbyContactMesh.scale.set(0.90, 1, 0.58);
  lobbyContactMesh.renderOrder = 2;
  lobbyContactMesh.visible = false;
  root.add(lobbyContactMesh);

  /* ---------- 라인 ---------- */
  /* v1.28.36 — 라인 z-fighting 방지 polygonOffset + 선명한 흰 라인 */
  const lineMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.5, metalness: 0, emissive: 0xffffff, emissiveIntensity: 0.18, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });   // v1.28.91 — 노출 상향에도 흰 라인 대비 유지(0.10→0.18)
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

  /* ---------- 네트 (v1.28.66 — 고대비 흰 상단 테이프·또렷한 격자 메시·폴/와이어 디테일) ---------- */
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

  /* 네트 그물 — v1.28.66: 밋밋하던 1cm 안개 망(1024×160 · repeat 6) → 4.8cm 정사각 격자(80열×16행 · 1024×128).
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
  netTex.anisotropy = _anisoCap;   /* v1.28.91 — 16 → min(8, maxAniso) 일관 */
  netTex.minFilter = THREE.LinearMipmapLinearFilter;
  netTex.magFilter = THREE.LinearFilter;
  const netH = COURT.NET_POST - 0.76;
  /* v1.28.78 — PBR 질감: 네트 실 굵기 bumpMap + roughnessMap (512×64 절차형) */
  const netPbr = netPbrMaps(4);
  const netMat = new THREE.MeshStandardMaterial({
    map: netTex, transparent: true, alphaTest: 0.08, side: THREE.DoubleSide,
    roughness: 1.0, roughnessMap: netPbr.rough, bumpMap: netPbr.bump, bumpScale: 0.02,
    metalness: 0, depthWrite: false, opacity: 1,
    emissive: 0xa8d8c8, emissiveIntensity: 0.16,
  });
  const netMesh = new THREE.Mesh(new THREE.PlaneGeometry(COURT.POST_X * 2, netH, 24, 4), netMat);
  netMesh.position.set(0, 0.76 + netH / 2, 0);
  netMesh.name = 'net-mesh';
  netGroup.add(netMesh);

  /* 상단 테이프 — v1.28.66: 0.062 → 0.078m 두께 + 직조(가로·세로 실) 텍스처 + 아래 그림자.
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
  tape.userData.noMerge = true;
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
  /* v1.28.76 — 네트 물리 흔들림(출렁!) 준비: 상단 테이프·그물·코드 정점을 감쇠 사인파로 흔듭니다 */
  netMesh.userData.noMerge = true;
  const gymWaver = makeNetWaver({ tapeGeo, netMesh, cord, postX: COURT.POST_X });
  const wirePts = [];
  [-COURT.POST_X, COURT.POST_X].forEach((x) => {
    wirePts.push(new THREE.Vector3(x, COURT.NET_POST - 0.5, 0), new THREE.Vector3(x * 0.985, COURT.NET_POST + 0.01, 0));
    wirePts.push(new THREE.Vector3(x, COURT.NET_POST - 0.5, 0), new THREE.Vector3(x, 0.42, 0));
  });
  /* v1.28.76 — 장력 끈(가이 로프) 4줄: 폴 상단 → 코트 밖 바닥 앵커(같은 LineSegments 콜에 추가) */
  [-COURT.POST_X, COURT.POST_X].forEach((x) => {
    wirePts.push(new THREE.Vector3(x, COURT.NET_POST - 0.14, 0), new THREE.Vector3(x * 1.075, 0.012, 0.92));
    wirePts.push(new THREE.Vector3(x, COURT.NET_POST - 0.14, 0), new THREE.Vector3(x * 1.075, 0.012, -0.92));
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
  /* v1.28.66 — 파 엔드(+z) 벽 하단 띠는 새 관중석 배경(백드롭)이 덮으므로 뒤쪽(-z) 벽만 남깁니다 */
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
  /* v1.28.66 — 26장 개별 메시 → 뒤쪽 벽 13장 인스턴스 1콜. 파 엔드(+z) 패널은 새 채광창 밴드·관중석 배경이 덮습니다. */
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
   * v1.28.66 — 초록 보드 → 'COURT SMASH' 딥 네이비(#08182f) + 라임 + 스카이블루 LED 톤. */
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
  /* v1.28.66 — 개별 7장 → InstancedMesh 1콜(뒤쪽 3 + 사이드 4). 파 엔드(z=+8.3)는 아래 LED 리본 보드 한 장으로 대체. */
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
  /* v1.28.66 — 파 엔드 LED 리본 보드(코트 뒤 16.6m 한 장): 딥 네이비 + 라임 COURT SMASH + 스카이블루 구분등.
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

  // 스폰서 띠 — (v1.28.66: 파 엔드 메시는 관중석 배경 리본으로 흡수, 뒤쪽 벽 텍스처만 유지)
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

  // 관중석 단 (v1.28.66 — 민트 블록 → 딥 네이비 스탠드 + 팀 컬러 좌석)
  const standMat = new THREE.MeshStandardMaterial({ color: 0x27568c, roughness: 0.88 });   // v1.28.91 — 0x14304e→0x27568c
  const seatGeo = new THREE.BoxGeometry(0.46, 0.4, 0.42);
  const seatMat = new THREE.MeshStandardMaterial({ color: 0x3670b4, roughness: 0.78 });   // v1.28.91 — 0x1f4a7c→0x3670b4
  const rows = 5, perRow = 26;
  const seats = new THREE.InstancedMesh(seatGeo, seatMat, rows * perRow * 2);
  let si = 0;
  const tmpC = new THREE.Color();
  const colors = [0x17304f, 0x1d3a5e, 0x142a46, 0x214066];   /* v1.28.80 — 원색 좌석 → 딥 슬레이트 블루 */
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
  /* v1.28.80 — 원색 알록달록(노랑·주황·초록·분홍) 완전 제거 → 어두운 네이비·딥 슬레이트·차콜 실루엣
   *  (사용자: "너무 촌스러워" · "사람들이 ... 네모/원통형 블록 사람 모양 자체가 촌스러움") */
  const crowdCols = [0x14213a, 0x18263f, 0x101c30, 0x1d2c46, 0x162438, 0x1a2a44, 0x122036, 0x1b2b47];
  const hairCols = [0x0b1220, 0x101a2c, 0x141e33, 0x1c2338, 0x0a101c, 0x121c30];
  const skinCols = [0x6f665f, 0x7a7068, 0x665e59, 0x847870];   /* 어둡게 톤다운한 피부(실루엣) */
  const seatCells = [];
  for (let sId = 0; sId < 2; sId++) for (let r = 0; r < rows; r++) for (let i = 0; i < perRow; i++) seatCells.push([sId, r, i]);
  let cSeed = 20261223;
  const cRnd = () => { cSeed = (cSeed * 1664525 + 1013904223) >>> 0; return cSeed / 4294967296; };
  /* v1.28.66 — 무작위로 흩뿌려 띄엄띄엄 서 있던 관중 → 앞줄(r=0)부터 파 엔드(z 큰 자리) 순으로 빽빽이 채워
   *  화면에 들어오는 스탠드 끝(파 엔드 쪽)이 꽉 찬 응원석으로 보입니다. */
  seatCells.sort((a, b) => (a[1] - b[1]) || (b[2] - a[2]) || (a[0] - b[0]));
  const nearAgents = [];
  const farAgents = [];
  /* v1.28.80 — 캡슐 총높이 = 0.30 + 2*0.128 = 0.556 → 반높이 0.278.
   *  예전엔 half = syK*0.34 로 부풀려 앉은 관중 엉덩이·선 관중 발이 좌석/계단에서 6cm 떠 있었습니다(붕붕 뜸).
   *  이제 실제 반높이(0.278)로 계산해 좌석 윗면(rowY+0.2)과 계단 바닥(rowY−0.21)에 딱 안착시킵니다. */
  const CAP_HALF = 0.278;
  for (let i = 0; i < crowdN; i++) {
    const cell = seatCells[i];
    const side = cell[0] === 0 ? -1 : 1;
    const r = cell[1], ci = cell[2];
    const rowY = 0.42 + r * 0.42;              // 좌석 박스 중심 y · 계단 윗면 = rowY − 0.21 · 좌석 윗면 = rowY + 0.2
    const stand = cRnd() < 0.22;               // 2할 정도만 서 있는 관중(차분한 응원석)
    const hK = 0.94 + cRnd() * 0.14;           // 키 편차(완만하게)
    const wK = 1.05 + cRnd() * 0.22;           // 어깨 폭 — 옆 사람과 실루엣이 겹쳐 사람 모양이 덜 튀어나오게
    const x = side * (5.3 + r * 0.72) + (cRnd() - 0.5) * 0.06;
    const z = -10.4 + ci * 0.84 + (cRnd() - 0.5) * 0.08;
    const syK = stand ? 1.55 * hK : hK;
    const half = syK * CAP_HALF;
    const col = crowdCols[(i * 5 + r * 3 + ci) % crowdCols.length];
    const a = {
      idx: i, x, z, ry: side > 0 ? -Math.PI / 2 : Math.PI / 2,
      sx: wK, sy: syK, sz: wK * 1.15, headS: wK * (0.86 + cRnd() * 0.10),
      y: (stand ? (rowY - 0.21) : (rowY + 0.2)) + half,
      headDy: half + CAP_HALF * syK * 0.62,
      ph: cRnd() * TAU, swayAmp: 0.012 + cRnd() * 0.018, jumpAmp: 0.55 + cRnd() * 0.45,
      stand, col,
    };
    nearAgents.push(a);
    tmpC.setHex(col); crowd.setColorAt(i, tmpC);
    tmpC.setHex(cRnd() < 0.70 ? hairCols[(i + r) % hairCols.length] : skinCols[(i + r) % skinCols.length]);
    heads.setColorAt(i, tmpC);
  }
  if (crowd.instanceColor) crowd.instanceColor.needsUpdate = true;
  if (heads.instanceColor) heads.instanceColor.needsUpdate = true;
  group.add(crowd, heads);

  /* v1.28.80 — 은은한 응원 불빛(보케 점): 어두운 관중석 위에 시안·화이트 작은 점이 잔잔히 반짝 (Points 1콜) */
  const bokehTex = canvasTex(64, 64, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    const rg = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    rg.addColorStop(0, 'rgba(255,255,255,0.95)'); rg.addColorStop(0.35, 'rgba(200,238,255,0.55)'); rg.addColorStop(1, 'rgba(120,200,255,0)');
    g.fillStyle = rg; g.fillRect(0, 0, w, h);
  });
  const BOKEH_N = 64;
  const bokehPos = new Float32Array(BOKEH_N * 3);
  const bokehCol = new Float32Array(BOKEH_N * 3);
  const bokehBase = [];
  let bSeed = 20261230;
  const bRnd = () => { bSeed = (bSeed * 1664525 + 1013904223) >>> 0; return bSeed / 4294967296; };
  for (let i = 0; i < BOKEH_N; i++) {
    const side = bRnd() < 0.5 ? -1 : 1;
    const rr2 = bRnd(), cci = bRnd();
    bokehPos[i * 3] = side * (5.35 + rr2 * 3.0) + (bRnd() - 0.5) * 0.3;
    bokehPos[i * 3 + 1] = 1.55 + rr2 * 0.42 + bRnd() * 0.5;
    bokehPos[i * 3 + 2] = -10.0 + cci * 17.6;
    const warm = bRnd() < 0.12;
    bokehBase.push({ ph: bRnd() * TAU, sp: 0.5 + bRnd() * 1.3, r: warm ? 1.0 : 0.62, g: warm ? 0.84 : 0.90, b: warm ? 0.55 : 1.0, a: 0.5 + bRnd() * 0.5 });
  }
  const bokehGeo = new THREE.BufferGeometry();
  bokehGeo.setAttribute('position', new THREE.BufferAttribute(bokehPos, 3));
  bokehGeo.setAttribute('color', new THREE.BufferAttribute(bokehCol, 3));
  const bokehMat = new THREE.PointsMaterial({ map: bokehTex, size: 0.13, sizeAttenuation: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexColors: true, opacity: 0.85, toneMapped: false });
  const bokeh = new THREE.Points(bokehGeo, bokehMat);
  bokeh.name = 'crowd-bokeh'; bokeh.frustumCulled = false; bokeh.renderOrder = 2;
  group.add(bokeh);

  // 관중석 계단/난간 (v1.28.66 — 딥 네이비 베이스 + 스틸 블루 난간)
  for (let side = -1; side <= 1; side += 2) {
    const rail = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.06, 22), new THREE.MeshStandardMaterial({ color: 0x3a6ea5, metalness: 0.6, roughness: 0.4 }));
    rail.position.set(side * 5.15, 0.9, 0);
    group.add(rail);
    const base = new THREE.Mesh(new THREE.BoxGeometry(4.2, 0.42, 22), standMat);
    base.position.set(side * 7.1, 0.21, 0);
    group.add(base);
  }

  /* ---------- 천장 · 채광창 · 조명 (v1.28.66 — 채광창 지붕 + 아치 트러스 + 사선 햇빛) ---------- */
  // 실제 경기장 권장 높이(12m) — 클리어·로브가 천장을 뚫지 않도록 넉넉히
  /* v1.28.66 — 밋밋한 흰 판 → 채광창 지붕 텍스처(1024²): 강철 지붕 덱 + 하늘 유리 채광창 띠 + 창틀 격자.
   *  텍스처 위 = +z(파 엔드) · 좌우 = world x. 드로우콜 증가 0. */
  const ceilTex = canvasTex(1024, 1024, (g, w, h) => {
    const base = g.createLinearGradient(0, 0, 0, h);
    base.addColorStop(0, '#2a5d94'); base.addColorStop(0.5, '#3168a2'); base.addColorStop(1, '#234f80');   // v1.28.91 — 밝은 하늘빛 지붕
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
    g.strokeStyle = '#1a4674'; g.lineWidth = 9;
    for (let i = 0; i <= 8; i++) { const x = (w / 8) * i; g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
    g.strokeStyle = '#4f8fca'; g.lineWidth = 2;
    for (let i = 0; i <= 8; i++) { const x = (w / 8) * i + 5; g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
    // 해가 들어오는 쪽(화면 왼쪽 = world +x = 캔버스 오른쪽) 따뜻한 빛 반사
    const glow = g.createRadialGradient(w * 0.80, h * 0.36, 10, w * 0.80, h * 0.36, 360);
    glow.addColorStop(0, 'rgba(255,250,230,0.6)'); glow.addColorStop(1, 'rgba(255,250,230,0)');
    g.fillStyle = glow; g.fillRect(0, 0, w, h);
  });
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshBasicMaterial({ map: ceilTex, color: 0xf0f6fc }));   // v1.28.91 — 천장 반사광 밝게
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
  /* v1.28.66 — 라인등 패널·하우징 9+9개 개별 메시 → InstancedMesh 1+1콜 */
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
  /* v1.28.66 — 36개 개별 메시 → InstancedMesh 1콜(단위 박스를 행렬로 늘여 빔·상현재·사재·현수재를 모두 그림) */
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
    /* v1.28.66 — 벽면 반사광 스프라이트는 새 채광창 밴드 뒤가 돼 제거(3콜 절약) */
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
  /* v1.28.66 — 셔틀 바구니 셔틀콕 6개: 그룹×2메시 = 12콜 → 코르크·깃통 InstancedMesh 2콜 */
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
  /* v1.28.66 — 사이드 펜스 판 20장 + 기둥 20개 + 가로대 2개 = 42개 개별 메시 → InstancedMesh 3콜 */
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

  /* ---------- v1.28.66 — 파 엔드 다층 관중석 배경 · 채광창 밴드 · 아치 트러스 · 사선 햇빛 ----------
   *  기존: 민트 블록 5단 계단 + 파스텔 캡슐 관중 70명(개별 메시 8콜)
   *  → 2048×512 일러스트 관중석 배경(1콜) + 채광창 밴드(1콜) + 아치 트러스 인스턴스(1콜) + 사선 햇빛 인스턴스(1콜) */
  const stadiumTex = canvasTex(2048, 512, paintStadiumBackdrop);
  stadiumTex.anisotropy = Math.min(8, _anisoCap);
  const stadium = new THREE.Mesh(
    new THREE.PlaneGeometry(25.6, 6.4),
    new THREE.MeshBasicMaterial({ map: stadiumTex, toneMapped: false })
  );
  stadium.position.set(0, 3.2, 12.6);
  stadium.rotation.y = Math.PI;
  stadium.name = 'stadium-backdrop';
  group.add(stadium);

  const skyTex = canvasTex(2048, 512, paintSkyBand);
  skyTex.anisotropy = Math.min(4, _anisoCap);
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

  /* v1.28.76 — 천장 볼륨 빛줄기(실내 체육관): 코트 한가운데로 비스듬힝 내려오는 은은한 빛기둥 3장(인스턴스 1콜).
   *  화면 왼쪽 위에서 오른쪽 아래로 사선 강하 — 먼지·공기감을 살리고 코트 중앙에 밝은 풀을 만듭니다. */
  const shaftTex = canvasTex(64, 256, (g, w, h) => {
    const gx = g.createLinearGradient(0, 0, w, 0);
    gx.addColorStop(0, 'rgba(255,252,240,0)'); gx.addColorStop(0.5, 'rgba(255,252,240,0.5)'); gx.addColorStop(1, 'rgba(255,252,240,0)');
    g.fillStyle = gx; g.fillRect(0, 0, w, h);
    const gy = g.createLinearGradient(0, 0, 0, h);
    gy.addColorStop(0, 'rgba(0,0,0,0)'); gy.addColorStop(0.12, 'rgba(0,0,0,1)'); gy.addColorStop(0.62, 'rgba(0,0,0,0.5)'); gy.addColorStop(1, 'rgba(0,0,0,0)');
    g.globalCompositeOperation = 'destination-in'; g.fillStyle = gy; g.fillRect(0, 0, w, h);
    g.globalCompositeOperation = 'source-over';
  });
  const shaftMat = new THREE.MeshBasicMaterial({ map: shaftTex, transparent: true, opacity: 0.17, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, fog: false });
  const shaftDefs = [[-1.2, 5.6, 0.4, -0.36, 1.5, 12.5], [2.2, 5.4, -1.6, -0.31, 1.05, 12.2], [0.4, 5.8, 2.6, -0.42, 0.85, 12.4]];
  const shafts = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), shaftMat, shaftDefs.length);
  const _shE = new THREE.Euler();
  shaftDefs.forEach((d, i) => {
    _shE.set(0, 0, d[3]); _aq.setFromEuler(_shE);
    pos.set(d[0], d[1], d[2]); sc.set(d[4], d[5], 1);
    m4.compose(pos, _aq, sc); shafts.setMatrixAt(i, m4);
  });
  shafts.instanceMatrix.needsUpdate = true;
  shafts.renderOrder = 3;
  shafts.frustumCulled = false;
  shafts.name = 'volume-shafts';
  group.add(shafts);

  /* v1.28.78 — 볼류메트릭 스포트라이트 빛줄기(A25 무렉): 천장 하이베이 램프에서 코트로 떨어지는
   *  반투명 additive 콘 메쉬 4기(인스턴스 1콜). 후처리 Bloom 없이도 3인칭·로비에서 공기감·깊이감을 줍니다. */
  const coneTex = canvasTex(64, 128, (g, w, h) => {
    const gy = g.createLinearGradient(0, 0, 0, h);
    gy.addColorStop(0, 'rgba(255,250,232,0.95)');
    gy.addColorStop(0.32, 'rgba(226,244,255,0.46)');
    gy.addColorStop(0.78, 'rgba(206,238,255,0.13)');
    gy.addColorStop(1, 'rgba(200,236,255,0)');
    g.fillStyle = gy; g.fillRect(0, 0, w, h);
    const gx = g.createLinearGradient(0, 0, w, 0);
    gx.addColorStop(0, 'rgba(0,0,0,0)'); gx.addColorStop(0.26, 'rgba(0,0,0,1)'); gx.addColorStop(0.74, 'rgba(0,0,0,1)'); gx.addColorStop(1, 'rgba(0,0,0,0)');
    g.globalCompositeOperation = 'destination-in'; g.fillStyle = gx; g.fillRect(0, 0, w, h); g.globalCompositeOperation = 'source-over';
  });
  const coneMat = new THREE.MeshBasicMaterial({ map: coneTex, transparent: true, opacity: 0.26, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, fog: false });
  const CONE_DEFS = [[-4.5, -4.0], [4.5, 4.0], [-3.3, 3.1], [3.5, -3.1]];
  const cones = new THREE.InstancedMesh(new THREE.ConeGeometry(2.35, 9.6, 18, 1, true), coneMat, CONE_DEFS.length);
  CONE_DEFS.forEach((d, i) => {
    pos.set(d[0], 10.5 - 4.8, d[1]); q.identity(); sc.set(1, 1, 1);
    m4.compose(pos, q, sc); cones.setMatrixAt(i, m4);
  });
  cones.instanceMatrix.needsUpdate = true;
  cones.renderOrder = 4;
  cones.frustumCulled = false;
  cones.name = 'spot-cones';
  group.add(cones);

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
  /* v1.28.66 — 파 엔드 관중은 배경 일러스트로 대체(3D 몸이 없으므로 응원 팔은 사이드 스탠드 관중만) */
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
    {                                   // v1.28.66 — 사이드 스탠드 3D 관중(파 엔드 70명은 일러스트 배경으로 대체)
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
    // v1.28.80 — 보케 점 반짝임(잔잔하게) · 어두운 관중 사이로 시안/화이트 불빛
    {
      const bc = bokehGeo.attributes.color;
      for (let i = 0; i < bokehBase.length; i++) {
        const b = bokehBase[i];
        const tw = 0.30 + 0.70 * (0.5 + 0.5 * Math.sin(t * b.sp + b.ph));
        const k2 = b.a * tw * (1 + 0.5 * ck);
        bc.array[i * 3] = b.r * k2; bc.array[i * 3 + 1] = b.g * k2; bc.array[i * 3 + 2] = b.b * k2;
      }
      bc.needsUpdate = true;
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
  /* v1.28.66 — 무대 LED 보드: 초록 판 → 딥 네이비 LED 도트 매트릭스(라임 제목 + 스카이블루 부제).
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
  sbTex.anisotropy = Math.min(4, _anisoCap);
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
  /* v1.28.91 — 점수판 캔버스도 GPU 복구 시 내용이 날아가므로 재그리기 등록 */
  registerCanvasRepaint(() => { try { drawScore(sbMe, sbAi); } catch (e) { /* 무시 */ } });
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
    /* v1.28.91 — 전체 화사한 밝기 업: 벽·좌석·헴 라이트·키·램프를 밝고 경쾌하게(키 +16% · 램프 +12%) */
    school: {
      mat: 0x149558, wall: 0xe4f3f7, line: 0xffffff, lineE: 0.22, seat: 0x3f83ca,
      crowd: 54, far: 28, led: 'school', ledOp: 0.86, key: 2.55, glow: 0xf3ffe2, glowI: 26,
      lamp: 0xfffaf0, lampI: 124, fog: 0xe6f2f8, spot: 0, gold: false, strip: 0.14,
    },
    local: {
      mat: 0x139055, wall: 0xdceff5, line: 0xffffff, lineE: 0.22, seat: 0x4489d2,
      crowd: 88, far: 44, led: 'local', ledOp: 0.88, key: 2.62, glow: 0xecffd9, glowI: 27,
      lamp: 0xfffdf6, lampI: 126, fog: 0xe6f2f8, spot: 0, gold: false, strip: 0.18,
    },
    national: {
      mat: 0x1f62a4, wall: 0xd4e8f2, line: 0xffffff, lineE: 0.24, seat: 0x4a90dc,
      crowd: 116, far: 56, led: 'national', ledOp: 0.9, key: 2.68, glow: 0xe2f4ff, glowI: 28,
      lamp: 0xf4fbff, lampI: 128, fog: 0xdfeef8, spot: 0, gold: false, strip: 0.24,
    },
    arena: {
      mat: 0x1f4f88, wall: 0xcfe4f0, line: 0xffffff, lineE: 0.26, seat: 0x4488d4,
      crowd: 150, far: 70, led: 'arena', ledOp: 0.92, key: 2.74, glow: 0xe6f6ff, glowI: 28,
      lamp: 0xf6fcff, lampI: 130, fog: 0xdbeaf6, spot: 0.1, gold: false, strip: 0.3,
    },
    champ: {
      mat: 0x11946c, wall: 0xdaf0e8, line: 0xfff8de, lineE: 0.28, seat: 0x35a396,
      crowd: 150, far: 70, led: 'champ', ledOp: 0.94, key: 2.80, glow: 0xfff8dd, glowI: 30,
      lamp: 0xfffdf4, lampI: 132, fog: 0xe4f4ef, spot: 0.14, gold: true, strip: 0.34,
    },
  };
  let stageId = 'school';
  function setStage(id) {
    const th = STAGE_THEME[id] || STAGE_THEME.school;
    stageId = STAGE_THEME[id] ? id : 'school';
    /* v1.28.83 — 실사 매트(녹색 PVC)는 녹색 무대(school/local)에서만 · 다른 무대는 절차형 캔버스 + 무대 색조 */
    const srGreen = !!matTexPhoto && (stageId === 'school' || stageId === 'local');
    if (srGreen) {
      if (matMat.map !== matTexPhoto) { matMat.map = matTexPhoto; matMat.needsUpdate = true; }
      matMat.color.setHex(stageId === 'local' ? SR_MAT_TINT.local : SR_MAT_TINT.school);
      matMat.envMapIntensity = 0.5;      // v1.28.83 — 실사 매트: 낮은 각도(로비)에서 하늘 반사로 씻기지 않게
    } else {
      if (matMat.map !== matTexBase) { matMat.map = matTexBase; matMat.needsUpdate = true; }
      matMat.color.setHex(th.mat);
      matMat.envMapIntensity = 1.05;
    }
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
    visFar = Math.min(farCrowdN, th.far);   // v1.28.66 — 파 엔드 3D 관중 메시 없음(일러스트 배경) · 통계값만 유지
    crowdAcc = 1;                       // 다음 updateStage 에서 새로 배치된 관중을 바로 반영
    stripMat.opacity = th.strip;
    spotGroup.visible = th.spot > 0;
    spots.forEach((s) => { s.baseOp = th.spot; s.mat.opacity = th.spot; });
    goldGroup.visible = !!th.gold;
    banner.material.opacity = th.gold ? 0.45 : 0.3;
    return stageId;
  }

  function updateStage(dt) {
    /* v1.28.76 — 네트 흔들림(출렁!) 갱신: 체육관 + 지연 생성된 해변·네온 네트 */
    gymWaver.update(dt);
    if (beachSkin && beachSkin.net && beachSkin.net.waver) beachSkin.net.waver.update(dt);
    if (neonSkin && neonSkin.net && neonSkin.net.waver) neonSkin.net.waver.update(dt);
    /* v1.28.76 — 새 코트 2종: 네트 흔들림 + 블로섬 꽃잎 파티클(보일 때만) */
    if (sunsetSkin && sunsetSkin.net && sunsetSkin.net.waver) sunsetSkin.net.waver.update(dt);
    if (blossomSkin && blossomSkin.net && blossomSkin.net.waver) blossomSkin.net.waver.update(dt);
    if (blossomSkin && blossomSkin.group.visible && blossomSkin.petals) blossomSkin.petals.update(dt);
    if (darkSkin && darkSkin.net && darkSkin.net.waver) darkSkin.net.waver.update(dt);
    /* v1.28.76 — 코트 바닥 광택(sheen) 미세 일렁임 — 천장 조명이 살아 움직이는 느낌 */
    if (group.visible) {
      /* v1.28.83 — 실사 매트(photo)일 때는 sheen 을 조금 낮춰(0.34→0.24) PVC 결이 광택에 씻기지 않게 */
      const _shBase = (matTexPhoto && matMat.map === matTexPhoto) ? 0.24 : 0.34;
      matSheen.material.opacity = _shBase + 0.05 * Math.sin(crowdT * 0.7);
      floorSheen.material.opacity = 0.16 + 0.03 * Math.sin(crowdT * 0.55 + 1.3);
    }
    /* v1.28.43 — 관중 애니메이션: 30Hz 로만 행렬 갱신(평상시 흔들림 + 득점 환호 반응) */
    if (group.visible) {
      crowdT += dt;
      if (crowdCheer > 0) { crowdCheer *= Math.pow(0.16, dt); if (crowdCheer < 0.004) crowdCheer = 0; }
      crowdAcc += dt;
      if (crowdAcc >= 1 / 30) { poseCrowd(crowdT, crowdCheer); crowdAcc = 0; }
      /* v1.28.66 — 득점 환호 때 무대 LED 보드가 환하게 번쩍입니다(관중석 배경엔 3D 몸이 없으므로 LED가 반응) */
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

  // 벽면 라임 라인 (아레나 감성) — v1.28.66: 뒤쪽 벽만(파 엔드 +z는 관중석 배경 뒤)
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
  /* v1.28.66 — 해변·나이트 네온 코트는 부팅 시 동기 생성하지 않고, 스킨을 고를 때만(또는 유휴 워밍업에서)
   *  지연 생성합니다. 기본 체육관만 쓰는 사용자는 부팅에서 두 코트 전체(텍스처·메시) 비용을 아낍니다. */
  let beachSkin = null, neonSkin = null, sunsetSkin = null, blossomSkin = null, darkSkin = null;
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
  /* v1.28.76 — 새 코트 아레나 2종(선셋 루프탑 · 스프링 블로섬): 해변·네온처럼 고를 때만 지연 생성 */
  function ensureSunset() {
    if (!sunsetSkin) {
      _deferBig = false;
      sunsetSkin = buildSunsetCourt(scene, root);
      sunsetSkin._env.renderer = renderer;
      sunsetSkin.group.visible = (skinId === 'sunset');
      try { mergeSubtree(sunsetSkin.group); } catch (e) { /* 무시 */ }
    }
    return sunsetSkin;
  }
  function ensureBlossom() {
    if (!blossomSkin) {
      _deferBig = false;
      blossomSkin = buildBlossomCourt(scene, root);
      blossomSkin._env.renderer = renderer;
      blossomSkin.group.visible = (skinId === 'blossom');
      try { mergeSubtree(blossomSkin.group); } catch (e) { /* 무시 */ }
    }
    return blossomSkin;
  }
  /* v1.29.27 — 🌌 다크 아레나(프로 대회 핀조명) — 고를 때만 지연 생성 */
  function ensureDark() {
    if (!darkSkin) {
      _deferBig = false;
      darkSkin = buildDarkArenaCourt(scene, root);
      darkSkin._env.renderer = renderer;
      darkSkin.group.visible = (skinId === 'dark');
      try { mergeSubtree(darkSkin.group); } catch (e) { /* 무시 */ }
    }
    return darkSkin;
  }
  const SKY = {
    gym: { bg: 0xe6f3fb, fog: 0xe4f1fa, density: 0.0034 },
    dark: { bg: 0x05070f, fog: 0x070a14, density: 0.0058 },
    beach: { bg: 0x9fd0ee, fog: 0xdceef8, density: 0.0030 },
    neon: { bg: 0x060a16, fog: 0x0a1024, density: 0.0072 },
    sunset: { bg: 0xff9a56, fog: 0xff9e6e, density: 0.0040 },
    blossom: { bg: 0xbfe3ff, fog: 0xe2f2fb, density: 0.0026 },
  };
  let skinId = 'gym';

  function lightGym() {
    /* v1.28.19 — 포인트 라이트 3개(courtGlow·washBack·washFront) 제거 → 헴라이트 1.12→1.30 보정
     * v1.28.57 — 생동감 업: 따뜻한 햇살 키라이트 + 에메랄드 헴라이트로 채도·명암 대비를 올립니다 */
    hemi.color.setHex(0xf4fffa); hemi.groundColor.setHex(0xd2efdc); hemi.intensity = 1.58;   // v1.28.91 — 밝고 화사한 체육관
    key.color.setHex(0xfff7e6); key.position.set(-5, 13, 5.5); key.intensity = 2.55;
    key.shadow.intensity = 0.44;
    rim.color.setHex(0xdcfff0); rim.position.set(6, 8, -9); rim.intensity = 1.20;
    windowLight.color.setHex(0xfff4de); windowLight.intensity = 0.95;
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
  /* v1.28.76 — 선셋 루프탑(따뜻한 노을) · 스프링 블로섬(맑은 봄 햇살) 조명 */
  function lightSunset() {
    hemi.color.setHex(0xffc890); hemi.groundColor.setHex(0x4a2a30); hemi.intensity = 1.08;
    key.color.setHex(0xffb070); key.position.set(-7, 9, 10); key.intensity = 2.10;
    key.shadow.intensity = 0.58;
    rim.color.setHex(0xff7a9a); rim.position.set(7, 6, -10); rim.intensity = 0.75;
    windowLight.color.setHex(0xffd0a0); windowLight.intensity = 0.5;
    lampA.intensity = 0; lampB.intensity = 0;
  }
  /* v1.29.27 — 🌌 다크 아레나: 주변(헴·림)은 짙게 죽이고 키라이트만 차가운 핀조명처럼 코트에 쏩니다 */
  function lightDark() {
    hemi.color.setHex(0x4a66b0); hemi.groundColor.setHex(0x0a1226); hemi.intensity = 0.46;
    key.color.setHex(0xf2f8ff); key.position.set(-2.5, 15, 3.2); key.intensity = 2.75;
    key.shadow.intensity = 0.72;
    rim.color.setHex(0x5a8cff); rim.position.set(6.5, 7, -10); rim.intensity = 0.95;
    windowLight.color.setHex(0x3a63ff); windowLight.intensity = 0.45;
    lampA.intensity = 0; lampB.intensity = 0;
  }
  function lightBlossom() {
    hemi.color.setHex(0xdff4ff); hemi.groundColor.setHex(0xd8f0c8); hemi.intensity = 1.22;
    key.color.setHex(0xfff6e0); key.position.set(-7, 15, 9); key.intensity = 2.12;
    key.shadow.intensity = 0.58;
    rim.color.setHex(0xffd6e8); rim.position.set(8, 8, -10); rim.intensity = 0.62;
    windowLight.color.setHex(0xe4f4ff); windowLight.intensity = 0.5;
    lampA.intensity = 0; lampB.intensity = 0;
  }

  function setSkin(id) {
    const next = SKY[id] ? id : 'gym';
    skinId = next;
    group.visible = next === 'gym';
    if (next === 'beach') ensureBeach();
    if (next === 'neon') ensureNeon();
    if (next === 'dark') ensureDark();
    if (next === 'sunset') ensureSunset();
    if (next === 'blossom') ensureBlossom();
    if (beachSkin) beachSkin.group.visible = next === 'beach';
    if (neonSkin) neonSkin.group.visible = next === 'neon';
    if (sunsetSkin) sunsetSkin.group.visible = next === 'sunset';
    if (blossomSkin) blossomSkin.group.visible = next === 'blossom';
    if (darkSkin) darkSkin.group.visible = next === 'dark';
    if (next !== 'gym') { crowdCheer = 0; arms.count = 0; }   // v1.28.43 — 다른 스킨으로 가면 관중 환호도 끔
    const sky = SKY[next];
    if (scene.background && scene.background.isColor) scene.background.setHex(sky.bg);
    else scene.background = new THREE.Color(sky.bg);
    if (scene.fog) { scene.fog.color.setHex(sky.fog); scene.fog.density = sky.density; }
    if (next === 'beach') { lightBeach(); beachSkin.ensureEnv(); }
    else if (next === 'neon') { lightNeon(); neonSkin.ensureEnv(); }
    else if (next === 'sunset') { lightSunset(); sunsetSkin.ensureEnv(); }
    else if (next === 'blossom') { lightBlossom(); blossomSkin.ensureEnv(); }
    else if (next === 'dark') { lightDark(); darkSkin.ensureEnv(); }
    else { lightGym(); setStage(stageId); }
    // 금속 반사 환경도 스킨에 맞춥니다(실내 → 야외 → 야경 → 노을 → 봄)
    scene.environment = next === 'beach' ? beachSkin.env()
      : next === 'neon' ? neonSkin.env()
      : next === 'sunset' ? sunsetSkin.env()
      : next === 'blossom' ? blossomSkin.env()
      : next === 'dark' ? darkSkin.env() : ensureGymEnv().texture;
    return skinId;
  }

  /* v1.28.66 — buildGym 이 끝나면 지연 페인트 모드를 끕니다(해변·네온 빌더는 동기 페인트 유지) */
  _deferBig = false;
  return {
    group, root, key, setStage, updateStage, setSkin,
    ensureEnv: ensureGymEnv,
    warmSkins: () => { ensureBeach(); ensureNeon(); ensureSunset(); ensureBlossom(); ensureDark(); return true; },
    get envRT() { return ensureGymEnv(); },
    /* v1.28.43 — 관중 반응·전자 점수판 */
    cheer, setScore,
    crowdState: () => ({
      cheer: +crowdCheer.toFixed(3), arms: arms.count, near: crowd.count, far: visFar,
      standing: nearAgents.filter((a) => a.stand && a.idx < visNear).length + farAgents.filter((a) => a.stand && a.idx < visFar).length,
      nearAgents: nearAgents.length, farAgents: farAgents.length, armAgents: armAgents.length,
      armCap: armAgents.length * 2, beamCount: beams.count, bokeh: BOKEH_N, t: +crowdT.toFixed(2),
    }),
    /* v1.28.66 — 경기장 배경(관중석·채광창·아치·햇빛·네트) 검증용 상태 */
    lookState: () => ({
      backdrop: { name: stadium.name, w: 25.6, h: 6.4, z: 12.6, tex: [stadiumTex.image.width, stadiumTex.image.height] },
      skyBand: { name: skyBand.name, z: 13.15, tex: [skyTex.image.width, skyTex.image.height] },
      roof: { name: ceil.name, tex: [ceilTex.image.width, ceilTex.image.height] },
      arch: { instances: archTruss.count, apex: +archY(0).toFixed(2), z: [12.95, 11.75] },
      rays: { instances: rays.count, opacity: rayMat.opacity },
      led: { name: led.name, pos: led.position.toArray().map((v) => +v.toFixed(2)), opacity: +ledMat.opacity.toFixed(2), map: [ledMat.map.image.width, ledMat.map.image.height] },
      net: { tapeH: 0.078, tex: [netTex.image.width, netTex.image.height], cellPx: 8, tapeMap: !!tape.material.map, tapeShadow: !!tapeShadow },
      /* v1.28.78 — PBR 질감(roughnessMap/bumpMap) · 볼류메트릭 스포트라이트 콘 */
      pbr: {
        floor: { rough: !!floorMat.roughnessMap, bump: !!floorMat.bumpMap, size: floorPbr.size, roughTex: [floorPbr.rough.image.width, floorPbr.rough.image.height] },
        mat: { rough: !!matMat.roughnessMap, bump: !!matMat.bumpMap, size: matPbr.size },
        net: { rough: !!netMat.roughnessMap, bump: !!netMat.bumpMap, size: netPbr.size, cell: netPbr.cell },
      },
      volumetric: { name: cones.name, instances: cones.count, opacity: +coneMat.opacity.toFixed(3), additive: coneMat.blending === THREE.AdditiveBlending, tex: [coneTex.image.width, coneTex.image.height], height: 9.6, radius: 2.35 },
      farRibbon: { name: farRibbon.name, pos: farRibbon.position.toArray().map((v) => +v.toFixed(2)) },
      armAgents: armAgents.length,
    }),
    score: () => ({ me: sbMe, ai: sbAi, visible: sbGroup.visible, pos: sbGroup.position.toArray().map((v) => +v.toFixed(2)) }),
    /* 검증용 — 관중 인스턴스 0번의 현재 행렬 요소(흔들림 변화 감지) */
    crowdProbe: (i) => { const mm = new THREE.Matrix4(); crowd.getMatrixAt(i || 0, mm); return mm.elements.map((v) => +v.toFixed(4)); },
    stage: () => stageId,
    themes: Object.keys(STAGE_THEME),
    skin: () => skinId,
    /* v1.28.66 — 해변·나이트 네온 코트 업그레이드 검증용 상태 */
    skinLook: () => (skinId === 'beach' && beachSkin ? beachSkin.look() : skinId === 'neon' && neonSkin ? neonSkin.look() : skinId === 'sunset' && sunsetSkin ? sunsetSkin.look() : skinId === 'blossom' && blossomSkin ? blossomSkin.look() : skinId === 'dark' && darkSkin ? darkSkin.look() : null),
    /* 스킨별로 셔틀콕 대비(어두운 후광)를 조금 더 줘야 하는지 — main.js가 셔틀에 적용 */
    shadeBoost: () => (skinId === 'beach' ? 1.7 : skinId === 'neon' ? 0.8 : skinId === 'sunset' ? 1.3 : skinId === 'blossom' ? 1.45 : skinId === 'dark' ? 0.9 : 1),
    /* v1.28.5 — 낙하지점 링 대비 배율(해변의 밝은 모래·청록 매트에서 이중 윤곽을 강화) */
    ringBoost: () => (skinId === 'beach' ? 1.55 : skinId === 'blossom' ? 1.35 : skinId === 'sunset' ? 1.15 : skinId === 'dark' ? 1.2 : 1),
    /* v1.29.24 — 궤적 예고선 색·세기·굵기 조정.
     *  나이트 네온: 어두운 인디고 바탕 + 시안·마젠타 네온 라인이라 레몬 옐로(#ffe14d)가 유독 튀고 두꺼워 보입니다.
     *  낙하 링과 같은 골드 계열(#ffd45a)로 낮추고 세기 0.86배·굵기 0.90배로 네온 팔레트에 어울리게 맞춥니다. */
    /* v1.29.24 — 해변은 밝은 청록 매트 위 노란 선(#ffe14d)이 묻혀 체육관·네온보다 흐릿했습니다.
     *  낙하 링과 같은 진한 앰버(#ff8a1a)로 바꾸고 세기·굵기를 살짝 올려 같은 급으로 또렷하게. */
    arcStyle: () => (skinId === 'neon' ? { color: 0xffd45a, mul: 0.86, size: 0.90 }
      : skinId === 'beach' ? { color: 0xff8a1a, mul: 1.06, size: 1.04 }
      : skinId === 'dark' ? { color: 0xffe14d, mul: 1.08, size: 1.06 }
      : { color: 0xffe14d, mul: 1, size: 1 }),
    /* v1.28.76 — 그래픽 입체감: 네트 출렁! · 접지 그림자 · 바닥 광택 검증/구동 API */
    netWave: (amp, x, dir) => {
      const cur = skinId === 'beach' && beachSkin && beachSkin.net ? beachSkin.net.waver
        : skinId === 'neon' && neonSkin && neonSkin.net ? neonSkin.net.waver
        : skinId === 'sunset' && sunsetSkin && sunsetSkin.net ? sunsetSkin.net.waver
        : skinId === 'blossom' && blossomSkin && blossomSkin.net ? blossomSkin.net.waver
        : skinId === 'dark' && darkSkin && darkSkin.net ? darkSkin.net.waver : gymWaver;
      const r = cur.hit(amp == null ? 0.14 : amp, x == null ? 0 : x, dir == null ? 1 : dir);
      return { hits: r, skin: skinId };
    },
    netState: () => ({
      gym: gymWaver.state(),
      beach: beachSkin && beachSkin.net && beachSkin.net.waver ? beachSkin.net.waver.state() : null,
      neon: neonSkin && neonSkin.net && neonSkin.net.waver ? neonSkin.net.waver.state() : null,
      sunset: sunsetSkin && sunsetSkin.net && sunsetSkin.net.waver ? sunsetSkin.net.waver.state() : null,
      blossom: blossomSkin && blossomSkin.net && blossomSkin.net.waver ? blossomSkin.net.waver.state() : null,
      dark: darkSkin && darkSkin.net && darkSkin.net.waver ? darkSkin.net.waver.state() : null,
      skin: skinId,
    }),
    /* v1.28.83 — 실사급 코트 텍스처 상태(검증용): 원목 마루 · 녹색 PVC 매트 · 타일 반복 · 적용 여부 */
    /* v1.28.83 — 검증용: 바닥 sheen(애디티브) 잠시 켜기/끄기 */
    srSheen: (on) => { matSheen.visible = !!on; floorSheen.visible = !!on; return { mat: matSheen.visible, floor: floorSheen.visible }; },
    srMatColor: (hex) => { if (hex != null) { matMat.color.setHex(hex); } return '#' + matMat.color.getHexString(); },
    srFloorColor: (hex) => { if (hex != null) { floorMat.color.setHex(hex); } return '#' + floorMat.color.getHexString(); },
    srEnv: (v) => { if (v != null) { matMat.envMapIntensity = v; floorMat.envMapIntensity = v; } return [matMat.envMapIntensity, floorMat.envMapIntensity]; },
    srTexState: () => ({
      wood: {
        loaded: srTex.wood.loaded, error: srTex.wood.error, w: srTex.wood.w, h: srTex.wood.h,
        map: !!srFloorTex && floorMat.map === srFloorTex, url: SR_TEX_URL.wood,
        repeat: floorMat.map && floorMat.map.repeat ? [+floorMat.map.repeat.x.toFixed(2), +floorMat.map.repeat.y.toFixed(2)] : null,
        color: '#' + floorMat.color.getHexString(),
      },
      mat: {
        loaded: srTex.mat.loaded, error: srTex.mat.error, w: srTex.mat.w, h: srTex.mat.h,
        photo: !!matTexPhoto, map: matTexPhoto && matMat.map === matTexPhoto ? 'photo' : 'base',
        repeat: SR_REPEAT.mat.slice(), color: '#' + matMat.color.getHexString(), url: SR_TEX_URL.mat,
        emblem: true, size: [512, 1024],
        photoMean: srMatMean,
        mapSize: matMat.map && matMat.map.image ? [matMat.map.image.width, matMat.map.image.height] : null,
        floorMapSize: floorMat.map && floorMat.map.image ? [floorMat.map.image.width, floorMat.map.image.height] : null,
      },
      repeat: { wood: SR_REPEAT.wood.slice(), mat: SR_REPEAT.mat.slice() },
      skin: skinId, stage: stageId,
      tint: { floor: '#' + SR_FLOOR_TINT.toString(16).padStart(6, '0'), mat: '#' + (stageId === 'local' ? SR_MAT_TINT.local : SR_MAT_TINT.school).toString(16).padStart(6, '0') },
    }),
    /* v1.28.91 — 비등방성 필터 검증용: 상한(최대 8 · maxAniso) + 주요 코트 텍스처별 실측값 */
    aniso: () => {
      let maxAn = 0;
      try { maxAn = renderer.capabilities.getMaxAnisotropy ? renderer.capabilities.getMaxAnisotropy() : 0; } catch (e) { /* 무시 */ }
      return { max: maxAn, cap: _anisoCap,
        list: [
          { id: 'floorMap', a: floorMat.map ? floorMat.map.anisotropy : 0 },
          { id: 'matMap', a: matMat.map ? matMat.map.anisotropy : 0 },
          { id: 'net', a: netTex.anisotropy },
          { id: 'tape', a: tapeTex.anisotropy },
          { id: 'floorBase', a: floorTex.anisotropy },
          { id: 'matBase', a: matTex.anisotropy },
          { id: 'stadium', a: stadiumTex.anisotropy },
        ] };
    },
    /* v1.28.91 — 텍스처 생존 진단(검은 코트 회귀 검증용): GL 업로드 여부·버전·캔버스 픽셀 평균 */
    texDiag: () => {
      const pxMean = (img) => {
        try {
          if (!img || !img.width || !img.height || !img.getContext) return null;
          const g = img.getContext('2d');
          const sw = Math.min(img.width, 24), sh = Math.min(img.height, 24);
          const d = g.getImageData(0, 0, sw, sh).data;
          let r = 0, gg = 0, b = 0, a = 0, n = 0;
          for (let i = 0; i < d.length; i += 4) { r += d[i]; gg += d[i + 1]; b += d[i + 2]; a += d[i + 3]; n++; }
          return [Math.round(r / n), Math.round(gg / n), Math.round(b / n), Math.round(a / n)];
        } catch (e) { return 'err'; }
      };
      const list = [];
      const add = (name, tex) => {
        if (!tex) { list.push({ name: name, none: true }); return; }
        let up = null, glVer = null;
        try { const pr = renderer.properties.get(tex); up = !!pr.__webglTexture; glVer = pr.__version; } catch (e) { up = 'err'; }
        list.push({ name: name, uuid: String(tex.uuid || '').slice(0, 6), version: tex.version, uploaded: up, glVer: glVer,
          w: tex.image ? (tex.image.width || 0) : 0, h: tex.image ? (tex.image.height || 0) : 0, px: pxMean(tex.image) });
      };
      add('matMap', matMat.map); add('matBase', matTexBase); add('matPhoto', matTexPhoto);
      add('floorMap', floorMat.map); add('floorBase', floorTex);
      add('stadium', stadiumTex); add('sky', skyTex); add('ceil', ceilTex); add('net', netTex); add('sb', sbTex);
      add('matRough', matPbr.rough); add('floorRough', floorPbr.rough);
      return { skin: skinId, stage: stageId, list: list, mem: { tex: renderer.info.memory.textures, geoms: renderer.info.memory.geometries } };
    },
    netResetPeak: () => {
      gymWaver.resetPeak();
      if (beachSkin && beachSkin.net && beachSkin.net.waver) beachSkin.net.waver.resetPeak();
      if (neonSkin && neonSkin.net && neonSkin.net.waver) neonSkin.net.waver.resetPeak();
      if (sunsetSkin && sunsetSkin.net && sunsetSkin.net.waver) sunsetSkin.net.waver.resetPeak();
      if (blossomSkin && blossomSkin.net && blossomSkin.net.waver) blossomSkin.net.waver.resetPeak();
      if (darkSkin && darkSkin.net && darkSkin.net.waver) darkSkin.net.waver.resetPeak();
      return true;
    },
    contact: (i, x, z, s) => { setContact(i | 0, x, z, s == null ? 0.98 : s); return true; },
    /* v1.28.80 — 로비 발밑 전용 접지 그림자 on/off · (x,z) 추적 · (sx,sz) 타원 크기 */
    lobbyContact: (on, x, z, sx, sz) => {
      if (on != null) lobbyContactMesh.visible = !!on;   // on === null → 상태 조회만
      if (on) {
        if (x != null) lobbyContactMesh.position.x = x;
        if (z != null) lobbyContactMesh.position.z = z;
        if (sx != null) lobbyContactMesh.scale.x = sx;
        if (sz != null) lobbyContactMesh.scale.z = sz;
      }
      return { on: lobbyContactMesh.visible, x: +lobbyContactMesh.position.x.toFixed(2), z: +lobbyContactMesh.position.z.toFixed(2), sx: +lobbyContactMesh.scale.x.toFixed(2), sz: +lobbyContactMesh.scale.z.toFixed(2) };
    },
    sheenState: () => ({
      mat: +matSheen.material.opacity.toFixed(3), floor: +floorSheen.material.opacity.toFixed(3), y: +matSheen.position.y.toFixed(4),
      map: [matSheen.material.map.image.width, matSheen.material.map.image.height], additive: matSheen.material.blending === THREE.AdditiveBlending,
      contacts: contacts.count, shafts: shafts.count, shaftOpacity: +shaftMat.opacity.toFixed(3), shaftDefs: shaftDefs.length,
      contactPos: (i) => { const mm = new THREE.Matrix4(); contacts.getMatrixAt((i || 0) | 0, mm); return [mm.elements[12], mm.elements[13], mm.elements[14]].map((v) => +v.toFixed(2)); },
    }),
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

/* ============================================================
 *  v1.28.66 — 야외 코트 공통: 고대비 프로 네트 (v1.28.63 체육관 네트와 동급)
 *  · 4.8cm 정사각 격자(80열×16행 · 1024×128) 이중 스트로크(어두운 외곽선 + 밝은 실)
 *  · 직조 테이프(0.078m · 256×32) + 아래 그림자 띠 · 폴 슬리브/캡/래칫/베이스 · 코드·와이어
 *  · opt 로 해변(흰 테이프)·네온(빛나는 시안 테이프) 색을 바꿉니다.
 * ============================================================ */
function buildProNet(parent, opt) {
  const netPbr = netPbrMaps(4);   // v1.28.78 — 네트 PBR(실 굵기 bump · roughness)
  opt = opt || {};
  const netGroup = new THREE.Group();
  netGroup.name = 'court-net';
  const postMat = new THREE.MeshStandardMaterial({ color: opt.post || 0x1b2a38, roughness: 0.32, metalness: 0.72 });
  const postTrim = new THREE.MeshStandardMaterial({ color: opt.trim || 0xf6faf8, roughness: 0.36, metalness: 0.2, emissive: opt.trimGlow || 0xe6f2ee, emissiveIntensity: opt.trimGlowI == null ? 0.1 : opt.trimGlowI });
  [-COURT.POST_X, COURT.POST_X].forEach((x) => {
    const post = new THREE.Mesh(new THREE.CylinderGeometry(0.034, 0.046, COURT.NET_POST + 0.02, 16), postMat);
    post.position.set(x, (COURT.NET_POST + 0.02) / 2, 0);
    post.castShadow = true;
    netGroup.add(post);
    const sleeve = new THREE.Mesh(new THREE.CylinderGeometry(0.040, 0.042, 0.34, 16), postTrim);
    sleeve.position.set(x, COURT.NET_POST - 0.13, 0);
    netGroup.add(sleeve);
    const cap = new THREE.Mesh(new THREE.SphereGeometry(0.047, 12, 8), postTrim);
    cap.position.set(x, COURT.NET_POST + 0.035, 0);
    netGroup.add(cap);
    const ratchet = new THREE.Mesh(new THREE.BoxGeometry(0.082, 0.12, 0.082), postTrim);
    ratchet.position.set(x, COURT.NET_POST - 0.5, 0);
    netGroup.add(ratchet);
    const base = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.28, 0.075, 22), postMat);
    base.position.set(x, 0.038, 0);
    netGroup.add(base);
  });
  const netTex = canvasTex(1024, 128, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    const cell = 8;
    const shd = g.createLinearGradient(0, 0, 0, 11);
    shd.addColorStop(0, opt.netShadow || 'rgba(4,14,24,0.58)'); shd.addColorStop(1, 'rgba(4,14,24,0)');
    g.fillStyle = shd; g.fillRect(0, 0, w, 11);
    for (const [lw, col] of [[2.3, opt.netDark || 'rgba(7,20,32,0.52)'], [1.15, opt.netLight || 'rgba(246,252,249,0.97)']]) {
      g.lineWidth = lw; g.strokeStyle = col;
      g.beginPath();
      for (let x = 0; x <= w; x += cell) { g.moveTo(x + 0.5, 0); g.lineTo(x + 0.5, h); }
      g.stroke();
      g.beginPath();
      for (let y = 0; y <= h; y += cell) { g.moveTo(0, y + 0.5); g.lineTo(w, y + 0.5); }
      g.stroke();
    }
    g.fillStyle = opt.netKnot || 'rgba(255,255,255,0.96)';
    for (let x = 0; x <= w; x += cell) for (let y = 0; y <= h; y += cell) g.fillRect(x - 0.9, y - 0.9, 2.0, 2.0);
  });
  netTex.anisotropy = _anisoCap;   /* v1.28.91 — 16 → min(8, maxAniso) 일관 */
  netTex.minFilter = THREE.LinearMipmapLinearFilter;
  netTex.magFilter = THREE.LinearFilter;
  const netH = COURT.NET_POST - 0.76;
  const netMesh = new THREE.Mesh(
    new THREE.PlaneGeometry(COURT.POST_X * 2, netH, 24, 4),
    new THREE.MeshStandardMaterial({
      map: netTex, transparent: true, alphaTest: 0.08, side: THREE.DoubleSide,
      roughness: 1.0, roughnessMap: netPbr.rough, bumpMap: netPbr.bump, bumpScale: 0.02,
      metalness: 0, depthWrite: false, opacity: 1,
      emissive: opt.netEmissive || 0xa8d8c8, emissiveIntensity: opt.netGlowI == null ? 0.16 : opt.netGlowI,
    })
  );
  netMesh.position.set(0, 0.76 + netH / 2, 0);
  netMesh.name = 'net-mesh';
  netGroup.add(netMesh);

  const tapeTex = canvasTex(256, 32, (g, w, h) => {
    const grd = g.createLinearGradient(0, 0, 0, h);
    grd.addColorStop(0, opt.tapeTop || '#ffffff'); grd.addColorStop(0.42, opt.tapeMid || '#f7fbf8');
    grd.addColorStop(0.84, opt.tapeLow || '#e2ece8'); grd.addColorStop(1, opt.tapeEdge || '#aebfba');
    g.fillStyle = grd; g.fillRect(0, 0, w, h);
    g.strokeStyle = opt.tapeWeave || 'rgba(116,146,140,0.26)'; g.lineWidth = 1;
    for (let x = 0; x < w; x += 4) { g.beginPath(); g.moveTo(x + 0.5, 0); g.lineTo(x + 0.5, h); g.stroke(); }
    for (let y = 0; y < h; y += 5) { g.beginPath(); g.moveTo(0, y + 0.5); g.lineTo(w, y + 0.5); g.stroke(); }
    g.fillStyle = opt.tapeShine || 'rgba(255,255,255,0.7)'; g.fillRect(0, 0, w, 3);
    g.fillStyle = opt.tapeShade || 'rgba(18,38,48,0.4)'; g.fillRect(0, h - 3, w, 3);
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
    emissive: opt.tapeEmissive || 0xffffff, emissiveIntensity: opt.tapeGlow == null ? 0.1 : opt.tapeGlow,
    polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
  }));
  tape.castShadow = true;
  tape.name = 'net-tape';
  tape.userData.noMerge = true;
  netGroup.add(tape);
  const tapeShadow = new THREE.Mesh(
    new THREE.PlaneGeometry(COURT.POST_X * 2, 0.05),
    new THREE.MeshBasicMaterial({ color: opt.shadowCol || 0x04121e, transparent: true, opacity: opt.shadowOp == null ? 0.3 : opt.shadowOp, depthWrite: false, side: THREE.DoubleSide })
  );
  tapeShadow.position.set(0, COURT.NET_POST - 0.055, 0.001);
  netGroup.add(tapeShadow);
  const band = new THREE.Mesh(
    new THREE.BoxGeometry(COURT.POST_X * 2, 0.05, 0.024),
    new THREE.MeshStandardMaterial({ color: opt.band || 0xf0f5ef, roughness: 0.66, emissive: opt.bandGlow || 0xdfeee6, emissiveIntensity: opt.bandGlowI == null ? 0.12 : opt.bandGlowI })
  );
  band.position.set(0, 0.76, 0);
  netGroup.add(band);
  const cordPts = [];
  for (let i = 0; i <= 40; i++) {
    const x = -COURT.POST_X + (i / 40) * COURT.POST_X * 2;
    const top = COURT.NET_POST + (COURT.NET_CENTER - COURT.NET_POST) * (1 - Math.pow(Math.abs(x) / COURT.POST_X, 2));
    cordPts.push(new THREE.Vector3(x, top + 0.004, 0));
  }
  const cord = new THREE.Line(new THREE.BufferGeometry().setFromPoints(cordPts), new THREE.LineBasicMaterial({ color: opt.cordCol || 0xffffff, transparent: true, opacity: 0.92 }));
  netGroup.add(cord);
  /* v1.28.76 — 프로 네트도 물리 흔들림(출렁!) — 정점 변형(드로우콜 0) + 장력 끈 */
  netMesh.userData.noMerge = true;
  const waver = makeNetWaver({ tapeGeo, netMesh, cord, postX: COURT.POST_X });
  const wirePts = [];
  [-COURT.POST_X, COURT.POST_X].forEach((x) => {
    wirePts.push(new THREE.Vector3(x, COURT.NET_POST - 0.5, 0), new THREE.Vector3(x * 0.985, COURT.NET_POST + 0.01, 0));
    wirePts.push(new THREE.Vector3(x, COURT.NET_POST - 0.5, 0), new THREE.Vector3(x, 0.42, 0));
    wirePts.push(new THREE.Vector3(x, COURT.NET_POST - 0.14, 0), new THREE.Vector3(x * 1.075, 0.012, 0.92));
    wirePts.push(new THREE.Vector3(x, COURT.NET_POST - 0.14, 0), new THREE.Vector3(x * 1.075, 0.012, -0.92));
  });
  const wires = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(wirePts), new THREE.LineBasicMaterial({ color: opt.wireCol || 0xe8f4ff, transparent: true, opacity: 0.85 }));
  netGroup.add(wires);
  parent.add(netGroup);
  return { group: netGroup, netTex, tapeTex, tapeMesh: tape, netMesh, waver, netPbr };
}

/* ============================================================
 *  v1.28.66 — 해변 코트 배경 페인터 (2048×1024 · 26.6m × 13.3m · 77px/m)
 *  캔버스 왼쪽 = 화면 왼쪽(world +x, rotation.y=π 평면) · 아래 = world y 0
 *  하늘 그라데이션 · 태양 광휘 · 구름 · 갈매기 · 먼 섬 · 반짝이는 바다 수평선 ·
 *  돛단배 · 부서지는 파도(흰 거품) · 젖은 모래 → 따뜻한 모래
 * ============================================================ */
function paintBeachScape(g, w, h) {
  const WW = 26.6, HH = 13.3, PXM = w / WW;
  const X = (x) => (WW / 2 - x) * PXM;
  const Y = (y) => h - y * PXM;
  let seed = 20261266;
  const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  const R = (a, b) => a + rnd() * (b - a);
  const HOR = 4.02;          // 수평선 world y
  const SHORE = 1.42;        // 물가 world y

  /* 1) 하늘 — 맑은 코발트 → 수평선 옅은 하늘빛 */
  const sky = g.createLinearGradient(0, 0, 0, Y(HOR));
  sky.addColorStop(0.00, '#0f4aa6');
  sky.addColorStop(0.20, '#1a68c8');
  sky.addColorStop(0.42, '#3692e0');
  sky.addColorStop(0.66, '#74c0ec');
  sky.addColorStop(0.86, '#b2e2f6');
  sky.addColorStop(1.00, '#e8f7fc');
  g.fillStyle = sky; g.fillRect(0, 0, w, Y(HOR) + 1);

  /* 2) 태양 광휘 — world x +2.6 · y 11.2 (3인칭 화면 왼쪽 위) */
  const sx = X(2.6), sy = Y(11.2);
  const sg = g.createRadialGradient(sx, sy, 0, sx, sy, 460);
  sg.addColorStop(0, 'rgba(255,255,250,1)');
  sg.addColorStop(0.09, 'rgba(255,252,232,0.95)');
  sg.addColorStop(0.24, 'rgba(255,246,208,0.5)');
  sg.addColorStop(0.56, 'rgba(255,242,196,0.16)');
  sg.addColorStop(1, 'rgba(255,242,196,0)');
  g.fillStyle = sg; g.fillRect(0, 0, w, h);
  g.fillStyle = 'rgba(255,252,230,0.28)';
  g.beginPath(); g.ellipse(sx, sy, 190, 8, 0, 0, TAU); g.fill();
  g.beginPath(); g.ellipse(sx, sy, 8, 120, 0, 0, TAU); g.fill();
  g.fillStyle = 'rgba(255,255,252,0.99)';
  g.beginPath(); g.arc(sx, sy, 30, 0, TAU); g.fill();
  g.strokeStyle = 'rgba(255,250,225,0.55)'; g.lineWidth = 3;
  g.beginPath(); g.arc(sx, sy, 46, 0, TAU); g.stroke();

  /* 3) 구름 — 뭉게구름(밑 그늘 + 흰 몸통 + 따뜻한 하이라이트) */
  const cloud = (cxw, cyw, cww) => {
    const cx = X(cxw), cy = Y(cyw), cw = cww * PXM, ch = cw * 0.36;
    const puffs = [];
    const n = 13;
    for (let i = 0; i < n; i++) {
      const t = (i + 0.5) / n;
      const env = Math.sin(Math.PI * t);
      const r = ch * (0.2 + 0.56 * env * (0.6 + rnd() * 0.5));
      const px = cx - cw / 2 + t * cw + R(-cw * 0.025, cw * 0.025);
      const py = cy - r * 0.5 - env * ch * 0.34 * rnd();
      puffs.push([px, py, r]);
    }
    puffs.forEach(([px, py, r]) => {
      const cg = g.createRadialGradient(px, py + r * 0.32, r * 0.1, px, py + r * 0.32, r * 1.1);
      cg.addColorStop(0, 'rgba(170,202,232,0.8)');
      cg.addColorStop(0.62, 'rgba(194,219,241,0.4)');
      cg.addColorStop(1, 'rgba(216,234,248,0)');
      g.fillStyle = cg; g.beginPath(); g.arc(px, py + r * 0.3, r * 1.1, 0, TAU); g.fill();
    });
    puffs.forEach(([px, py, r]) => {
      const cg = g.createRadialGradient(px - r * 0.28, py - r * 0.4, r * 0.06, px, py, r);
      cg.addColorStop(0, 'rgba(255,255,255,0.97)');
      cg.addColorStop(0.58, 'rgba(250,253,255,0.88)');
      cg.addColorStop(1, 'rgba(236,246,255,0)');
      g.fillStyle = cg; g.beginPath(); g.arc(px, py, r, 0, TAU); g.fill();
    });
    // 햇빛 받은 위쪽 크림빛
    const lg = g.createLinearGradient(0, cy - ch * 0.55, 0, cy + ch * 0.08);
    lg.addColorStop(0, 'rgba(255,244,214,0.32)'); lg.addColorStop(1, 'rgba(255,244,214,0)');
    g.fillStyle = lg; g.beginPath(); g.ellipse(cx, cy - ch * 0.2, cw * 0.42, ch * 0.34, 0, 0, TAU); g.fill();
  };
  /* 태양 자리(2.6, 11.2)는 비워 두고 구름을 배치 */
  const CLOUDS = [
    [8.3, 10.7, 4.8], [-6.6, 10.9, 4.4], [5.2, 8.0, 2.9], [-2.1, 8.2, 2.5], [-10.4, 8.2, 4.0], [11.4, 7.7, 3.6],
    [-4.4, 6.1, 1.8], [1.2, 5.9, 1.5], [-7.8, 5.4, 1.9], [6.8, 5.2, 1.7], [12.0, 12.1, 3.0], [-11.4, 12.5, 2.9], [0.1, 12.8, 2.2],
  ];
  CLOUDS.forEach(([cx, cy, cw]) => cloud(cx, cy, cw));

  /* 4) 갈매기 — 작은 흰 날갯짝 */
  for (let i = 0; i < 9; i++) {
    const gx = R(-8, 9), gy = R(5.4, 8.4), gs = R(0.7, 1.25);
    const px = X(gx), py = Y(gy);
    g.strokeStyle = 'rgba(255,255,255,0.92)'; g.lineWidth = 2.2 * gs; g.lineCap = 'round';
    g.beginPath(); g.moveTo(px - 9 * gs, py); g.quadraticCurveTo(px - 4 * gs, py - 6 * gs, px, py); g.quadraticCurveTo(px + 4 * gs, py - 6 * gs, px + 9 * gs, py); g.stroke();
  }

  /* 5) 먼 섬 실루엣 (수평선 위 — 대기 원근으로 푸른빛) */
  const island = (x0, wdt, ht, col) => {
    g.fillStyle = col;
    g.beginPath();
    g.moveTo(X(x0 - wdt / 2), Y(HOR));
    for (let i = 0; i <= 24; i++) {
      const t = i / 24;
      const xx = x0 - wdt / 2 + t * wdt;
      const yy = HOR + ht * Math.pow(Math.sin(Math.PI * t), 0.75) * (0.78 + 0.22 * Math.sin(t * 21 + x0));
      g.lineTo(X(xx), Y(yy));
    }
    g.lineTo(X(x0 + wdt / 2), Y(HOR));
    g.closePath(); g.fill();
  };
  island(8.9, 3.6, 0.52, 'rgba(66,116,152,0.74)');
  island(11.3, 2.2, 0.34, 'rgba(88,138,168,0.62)');
  island(-9.2, 4.0, 0.58, 'rgba(62,112,150,0.74)');
  island(-12.0, 2.0, 0.3, 'rgba(88,138,168,0.6)');

  /* 6) 수평선 안개 + 바다 */
  const sea = g.createLinearGradient(0, Y(HOR), 0, Y(SHORE));
  sea.addColorStop(0.00, '#0e5cb0');
  sea.addColorStop(0.14, '#157dc6');
  sea.addColorStop(0.40, '#199fcc');
  sea.addColorStop(0.66, '#2ac2cc');
  sea.addColorStop(0.88, '#6edcd6');
  sea.addColorStop(1.00, '#b0f1e6');
  g.fillStyle = sea; g.fillRect(0, Y(HOR), w, Y(SHORE) - Y(HOR) + 1);
  const hz = g.createLinearGradient(0, Y(HOR + 0.6), 0, Y(HOR));
  hz.addColorStop(0, 'rgba(232,247,253,0)'); hz.addColorStop(1, 'rgba(232,247,253,0.46)');
  g.fillStyle = hz; g.fillRect(0, Y(HOR + 0.6), w, Y(HOR) - Y(HOR + 0.6));
  g.fillStyle = 'rgba(255,255,255,0.9)'; g.fillRect(0, Y(HOR) - 2, w, 3);
  /* 7) 태양 반짝임(글리터) — 수평선 아래로 넓어지는 황금빛 점선 */
  for (let i = 0; i < 340; i++) {
    const t = rnd();
    const y = HOR - 0.03 - t * 2.5;
    const spread = 0.16 + t * 1.7;
    const x = 2.6 + (rnd() - 0.5) * 2 * spread * (rnd() < 0.55 ? 1 : 0.55);
    const len = (0.05 + rnd() * 0.22) * (0.45 + t);
    g.fillStyle = 'rgba(255,253,238,' + (0.36 + rnd() * 0.6).toFixed(2) + ')';
    g.fillRect(X(x) - (len * PXM) / 2, Y(y), len * PXM, 1.4 + t * 2.8);
  }
  /* 8) 잔물결 — 수평 물결 하이라이트 */
  for (let i = 0; i < 64; i++) {
    const t = rnd();
    const y = HOR - 0.05 - t * 2.45;
    const x0 = R(-13.3, 13.3);
    const len = R(0.35, 2.3) * (0.35 + t);
    g.strokeStyle = 'rgba(232,251,255,' + (0.12 + rnd() * 0.34 * (0.35 + t)).toFixed(2) + ')';
    g.lineWidth = 1 + t * 1.6;
    g.beginPath(); g.moveTo(X(x0), Y(y));
    const seg = 6;
    for (let k = 1; k <= seg; k++) g.lineTo(X(x0 - (len * k) / seg), Y(y + Math.sin(k * 1.7 + i) * 0.03 * (0.3 + t)));
    g.stroke();
  }
  /* 9) 돛단배 4척 — 흰 돛 + 반영 */
  const sailboat = (x, y, s) => {
    const px = X(x), py = Y(y);
    g.fillStyle = 'rgba(20,44,78,0.88)';
    g.beginPath(); g.moveTo(px - 7 * s, py); g.lineTo(px + 7 * s, py); g.lineTo(px + 5 * s, py + 3 * s); g.lineTo(px - 5 * s, py + 3 * s); g.closePath(); g.fill();
    g.fillStyle = '#fffdf4';
    g.beginPath(); g.moveTo(px + 0.6 * s, py); g.lineTo(px + 0.6 * s, py - 14 * s); g.lineTo(px + 7.4 * s, py - 1 * s); g.closePath(); g.fill();
    g.fillStyle = '#ffe9c0';
    g.beginPath(); g.moveTo(px - 0.6 * s, py); g.lineTo(px - 0.6 * s, py - 10.5 * s); g.lineTo(px - 5.4 * s, py - 1 * s); g.closePath(); g.fill();
    g.fillStyle = 'rgba(255,255,255,0.2)'; g.fillRect(px - 4 * s, py + 4.5 * s, 8 * s, 1.6 * s);
  };
  sailboat(-1.5, HOR + 0.01, 1.25);
  sailboat(5.9, HOR + 0.02, 0.92);
  sailboat(-6.8, HOR + 0.01, 0.82);
  sailboat(9.6, HOR + 0.01, 0.72);

  /* 10) 부서지는 파도 — 흰 거품 띠(스캘럽) + 옅은 물거품 */
  const foamBand = (yBase, amp, thick, alpha) => {
    g.fillStyle = 'rgba(255,255,255,' + alpha + ')';
    g.beginPath();
    g.moveTo(0, Y(yBase));
    for (let px = 0; px <= w; px += 6) { const xx = px / PXM; g.lineTo(px, Y(yBase + Math.sin(xx * 1.9) * amp + Math.sin(xx * 0.72 + 1.3) * amp * 0.7)); }
    for (let px = w; px >= 0; px -= 6) { const xx = px / PXM; g.lineTo(px, Y(yBase - thick + Math.sin(xx * 1.9 + 0.75) * amp * 0.85)); }
    g.closePath(); g.fill();
  };
  foamBand(1.86, 0.045, 0.17, 0.9);
  g.strokeStyle = 'rgba(255,255,255,0.55)'; g.lineWidth = 2;
  for (let i = 0; i < 44; i++) {
    const xx = R(-13.3, 13.3), yy = R(1.52, 1.66);
    g.beginPath(); g.arc(X(xx), Y(yy), R(3, 8), 0, TAU); g.stroke();
  }

  /* 11) 젖은 모래 + 반사 streaks → 따뜻한 모래 */
  const wet = g.createLinearGradient(0, Y(1.55), 0, Y(1.0));
  wet.addColorStop(0, '#b7a176'); wet.addColorStop(0.45, '#cdb588'); wet.addColorStop(1, '#e4cfa2');
  g.fillStyle = wet; g.fillRect(0, Y(1.55), w, Y(1.0) - Y(1.55) + 1);
  for (let i = 0; i < 46; i++) {
    const yy = R(1.04, 1.48);
    g.fillStyle = 'rgba(255,247,226,' + (0.1 + rnd() * 0.2).toFixed(2) + ')';
    g.fillRect(X(R(-13.3, 13.3)), Y(yy), R(0.4, 1.9) * PXM, 2);
  }
  const sand = g.createLinearGradient(0, Y(1.05), 0, Y(0));
  sand.addColorStop(0, '#f1e0bd'); sand.addColorStop(0.5, '#ecd7ac'); sand.addColorStop(1, '#e0c48e');
  g.fillStyle = sand; g.fillRect(0, Y(1.05), w, Y(0) - Y(1.05) + 1);
  for (let i = 0; i < 900; i++) {
    const px = rnd() * w, py = Y(R(0.02, 1.02));
    g.fillStyle = rnd() < 0.5 ? 'rgba(255,250,232,0.35)' : 'rgba(174,142,92,0.22)';
    g.fillRect(px, py, R(1, 3), 1.2);
  }
  /* 12) 따뜻한 햇빛 워시(왼쪽 위 → 오른쪽 아래) */
  const wash = g.createLinearGradient(X(9), 0, X(-9), h);
  wash.addColorStop(0, 'rgba(255,244,206,0.16)'); wash.addColorStop(0.5, 'rgba(255,244,206,0.03)'); wash.addColorStop(1, 'rgba(20,40,70,0.10)');
  g.fillStyle = wash; g.fillRect(0, 0, w, h);
  /* 좌우 모서리 그늘 */
  for (const [x0, x1] of [[0, 150], [w - 150, w]]) {
    const eg = g.createLinearGradient(x0, 0, x1, 0);
    if (x0 === 0) { eg.addColorStop(0, 'rgba(6,28,52,0.34)'); eg.addColorStop(1, 'rgba(6,28,52,0)'); }
    else { eg.addColorStop(0, 'rgba(6,28,52,0)'); eg.addColorStop(1, 'rgba(6,28,52,0.34)'); }
    g.fillStyle = eg; g.fillRect(x0, 0, x1 - x0, h);
  }
}

/* ============================================================
 *  v1.28.66 — 해변 하늘 돔 (1024×512 · 배경 상단과 같은 하늘빛 + 높은 구름)
 * ============================================================ */
function paintBeachSky(g, w, h) {
  const grd = g.createLinearGradient(0, 0, 0, h);
  grd.addColorStop(0.00, '#0c3f97');
  grd.addColorStop(0.22, '#1458b6');
  grd.addColorStop(0.36, '#1f74d2');
  grd.addColorStop(0.44, '#3c95e2');
  grd.addColorStop(0.50, '#7cc4ee');
  grd.addColorStop(0.56, '#c6e8f8');
  grd.addColorStop(1.00, '#e8f7fc');
  g.fillStyle = grd; g.fillRect(0, 0, w, h);
  let sd = 660701;
  const rnd = () => { sd = (sd * 1664525 + 1013904223) >>> 0; return sd / 4294967296; };
  for (let i = 0; i < 70; i++) {
    const cx = rnd() * w, cy = 118 + rnd() * 118, r = 14 + rnd() * 46;
    const cg = g.createRadialGradient(cx, cy - r * 0.2, 0, cx, cy, r);
    cg.addColorStop(0, 'rgba(255,255,255,0.72)'); cg.addColorStop(0.55, 'rgba(255,255,255,0.3)'); cg.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = cg; g.beginPath(); g.ellipse(cx, cy, r * 1.9, r * 0.62, 0, 0, TAU); g.fill();
  }
}

/* ============================================================
 *  v1.28.66 — 해변 관중 컷아웃 스트립 (2048×256 · 24m × 3m · 85.3px/m · 투명 배경)
 *  비치파라솔 · 서핑보드 · 여름옷 관중(모자·선글라스·응원 팔·비치볼·깃발)
 * ============================================================ */
function paintBeachCrowd(g, w, h) {
  const WW = 24.0, HH = 3.0, PXM = w / WW;
  const X = (x) => (WW / 2 - x) * PXM;
  const Y = (y) => h - y * PXM;
  g.clearRect(0, 0, w, h);
  let seed = 660702;
  const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  const R = (a, b) => a + rnd() * (b - a);
  const SKIN = ['#f2c9a2', '#e3b184', '#f7d8b8', '#cf9c6e', '#b9855a', '#fbe3cc'];
  const HAIR = ['#241812', '#3a2418', '#5a3a22', '#141018', '#8a5a2e', '#c9a05a', '#d9d2c4'];
  const CLOTH = ['#ffffff', '#ff7a5c', '#29bfc4', '#ffd44f', '#4aa8f0', '#b6ec38', '#1d3f6e', '#ff8fb0', '#7fe3c4', '#f4f7fb', '#ffa94d', '#26a69a'];
  const CAPC = ['#ff6f5e', '#24b8c0', '#ffd44f', '#b6ec38', '#4aa8f0', '#ffffff', '#ff8fb0'];

  /* ---------- 1) 비치파라솔 (관중 뒤) ---------- */
  const UMB = [
    [8.4, 2.42, 1.15, '#1fb5bd', '#ffffff'], [5.5, 2.3, 1.05, '#ff7a5c', '#fff7e6'], [2.9, 2.46, 1.1, '#ffd44f', '#ffffff'],
    [-0.5, 2.28, 1.0, '#2aa7e8', '#ffffff'], [-3.5, 2.42, 1.12, '#b6ec38', '#ffffff'], [-6.7, 2.32, 1.02, '#ff8fb0', '#fff6ee'], [-9.7, 2.44, 1.08, '#24b8c0', '#ffffff'],
  ];
  UMB.forEach(([ux, ucy, ur, c1, c2]) => {
    const px = X(ux), py = Y(ucy), rpx = ur * PXM, rpy = ur * 0.42 * PXM;
    // 폴
    g.strokeStyle = '#8a7458'; g.lineWidth = 4; g.lineCap = 'round';
    g.beginPath(); g.moveTo(px, py - rpy * 0.2); g.lineTo(px + 6, Y(0)); g.stroke();
    // 캐노피 돔(8조각 줄무늬)
    const N = 8;
    for (let i = 0; i < N; i++) {
      const a0 = Math.PI + (i / N) * Math.PI, a1 = Math.PI + ((i + 1) / N) * Math.PI;
      g.beginPath();
      g.moveTo(px, py - rpy * 0.35);
      g.lineTo(px + Math.cos(a0) * rpx, py + Math.sin(a0) * rpy * 0.9 + rpy * 0.38);
      g.quadraticCurveTo(px + Math.cos((a0 + a1) / 2) * rpx * 1.06, py + Math.sin((a0 + a1) / 2) * rpy + rpy * 0.1, px + Math.cos(a1) * rpx, py + Math.sin(a1) * rpy * 0.9 + rpy * 0.38);
      g.closePath();
      g.fillStyle = i % 2 ? c2 : c1; g.fill();
    }
    // 아래 그늘 + 하이라이트
    const sh = g.createLinearGradient(0, py - rpy * 0.3, 0, py + rpy * 1.3);
    sh.addColorStop(0, 'rgba(255,255,255,0.22)'); sh.addColorStop(0.55, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(8,20,40,0.24)');
    g.fillStyle = sh; g.beginPath(); g.ellipse(px, py + rpy * 0.32, rpx, rpy * 0.95, 0, 0, TAU); g.fill();
    g.fillStyle = c1; g.beginPath(); g.arc(px, py - rpy * 0.36, 5, 0, TAU); g.fill();
  });

  /* ---------- 2) 서핑보드 (세로로 꽂힌) ---------- */
  const BOARD = [[3.55, 2.05, 0.5, '#ff7a5c', '#fff7e6'], [-4.9, 1.95, 0.48, '#24b8c0', '#eafffb'], [7.05, 1.85, 0.45, '#ffd44f', '#ffffff'], [-8.3, 2.0, 0.46, '#4aa8f0', '#f4fbff']];
  BOARD.forEach(([bx, bh, bw, c1, c2]) => {
    const px = X(bx), top = Y(bh), bot = Y(0.15), wpx = bw * PXM;
    g.fillStyle = c1;
    g.beginPath();
    g.moveTo(px, top);
    g.bezierCurveTo(px + wpx * 0.62, top + (bot - top) * 0.18, px + wpx * 0.58, bot - (bot - top) * 0.1, px, bot);
    g.bezierCurveTo(px - wpx * 0.58, bot - (bot - top) * 0.1, px - wpx * 0.62, top + (bot - top) * 0.18, px, top);
    g.fill();
    g.strokeStyle = c2; g.lineWidth = Math.max(2, wpx * 0.1);
    g.beginPath(); g.moveTo(px, top + (bot - top) * 0.1); g.lineTo(px, bot - (bot - top) * 0.06); g.stroke();
    g.fillStyle = 'rgba(255,255,255,0.35)';
    g.beginPath(); g.ellipse(px - wpx * 0.18, top + (bot - top) * 0.28, wpx * 0.12, (bot - top) * 0.18, 0.1, 0, TAU); g.fill();
  });

  /* ---------- 3) 유목/사인 기둥에 건 작은 깃발 ---------- */
  const FLAGS = [[1.15, 2.25, '#ff7a5c'], [-2.3, 2.2, '#b6ec38'], [5.95, 2.18, '#29bfc4'], [-7.3, 2.22, '#ffd44f']];
  FLAGS.forEach(([fx, fh, col]) => {
    const px = X(fx), top = Y(fh), bot = Y(0.15);
    g.strokeStyle = '#e8e2d0'; g.lineWidth = 4;
    g.beginPath(); g.moveTo(px, top); g.lineTo(px, bot); g.stroke();
    g.fillStyle = col;
    g.beginPath(); g.moveTo(px, top); g.lineTo(px + 34, top + 12); g.lineTo(px, top + 24); g.closePath(); g.fill();
    g.fillStyle = 'rgba(255,255,255,0.4)'; g.fillRect(px, top, 3, 24);
  });

  /* ---------- 4) 일러스트 해변 관중 ---------- */
  let people = 0;
  const person = (x, s) => {
    people++;
    const px = X(x), base = Y(0);
    const hgt = 1.7 * s;
    const shY = Y(1.40 * s);                   // 어깨 world y
    const hipY = Y(0.60 * s);
    const bW = 0.40 * s * PXM;
    const headR = 0.108 * s * PXM;
    const headY = Y(1.545 * s);
    const skin = SKIN[Math.floor(rnd() * SKIN.length)];
    const shirt = CLOTH[Math.floor(rnd() * CLOTH.length)];
    const hair = HAIR[Math.floor(rnd() * HAIR.length)];
    // 응원 팔(위로 든) 26%
    const cheer = rnd() < 0.26;
    const armDir = rnd() < 0.5 ? -1 : 1;
    if (cheer) {
      g.strokeStyle = skin; g.lineWidth = 0.085 * s * PXM; g.lineCap = 'round';
      for (const dir of (rnd() < 0.45 ? [-armDir, armDir] : [armDir])) {
        g.beginPath(); g.moveTo(px + dir * bW * 0.42, shY + 4);
        g.quadraticCurveTo(px + dir * bW * 0.78, shY - 0.18 * s * PXM, px + dir * bW * 0.66, shY - 0.36 * s * PXM);
        g.stroke();
        g.fillStyle = skin; g.beginPath(); g.arc(px + dir * bW * 0.66, shY - 0.39 * s * PXM, 0.055 * s * PXM, 0, TAU); g.fill();
      }
      // 비치볼(10%)
      if (rnd() < 0.14) {
        const bx = px + armDir * bW * 0.7, by = shY - 0.52 * s * PXM, br = 0.16 * s * PXM;
        const cols = ['#ff6f5e', '#ffffff', '#29bfc4', '#ffd44f', '#ff8fb0', '#4aa8f0'];
        for (let k = 0; k < 6; k++) {
          g.fillStyle = cols[k]; g.beginPath(); g.moveTo(bx, by); g.arc(bx, by, br, (k / 6) * TAU, ((k + 1) / 6) * TAU); g.closePath(); g.fill();
        }
        g.fillStyle = 'rgba(255,255,255,0.85)'; g.beginPath(); g.arc(bx, by, 3, 0, TAU); g.fill();
      }
    }
    // 몸통(라운드 숄더) + 셔츠 그라데이션 + 외곽선
    g.fillStyle = shirt; rrPath(g, px - bW / 2, shY, bW, hipY - shY, bW * 0.34); g.fill();
    const bg = g.createLinearGradient(0, shY, 0, hipY);
    bg.addColorStop(0, 'rgba(255,255,255,0.16)'); bg.addColorStop(0.5, 'rgba(0,0,0,0)'); bg.addColorStop(1, 'rgba(10,24,40,0.4)');
    g.fillStyle = bg; rrPath(g, px - bW / 2, shY, bW, hipY - shY, bW * 0.34); g.fill();
    g.strokeStyle = 'rgba(10,30,48,0.42)'; g.lineWidth = 1.2; rrPath(g, px - bW / 2, shY, bW, hipY - shY, bW * 0.34); g.stroke();
    // 목 + 머리
    g.fillStyle = skin; g.fillRect(px - 0.05 * s * PXM, headY, 0.1 * s * PXM, 0.1 * s * PXM);
    g.beginPath(); g.arc(px, headY, headR, 0, TAU); g.fill();
    g.strokeStyle = 'rgba(10,30,48,0.36)'; g.lineWidth = 1.1; g.stroke();
    // 모자 / 헤어
    const hatRoll = rnd();
    if (hatRoll < 0.3) {
      // 챙 넓은 선햇
      const straw = rnd() < 0.5 ? '#f4dfa4' : '#f7ead0';
      g.fillStyle = straw; g.beginPath(); g.ellipse(px, headY - headR * 0.42, headR * 2.0, headR * 0.62, 0, 0, TAU); g.fill();
      g.fillStyle = 'rgba(120,90,50,0.35)'; g.beginPath(); g.ellipse(px, headY - headR * 0.36, headR * 1.98, headR * 0.5, 0, 0, Math.PI); g.fill();
      g.fillStyle = straw; g.beginPath(); g.arc(px, headY - headR * 0.62, headR * 0.95, Math.PI, TAU); g.fill();
      g.fillStyle = rnd() < 0.5 ? '#ff7a5c' : '#29bfc4'; g.fillRect(px - headR * 0.92, headY - headR * 0.86, headR * 1.84, Math.max(4, headR * 0.24));
    } else if (hatRoll < 0.58) {
      // 캡
      const cap = CAPC[Math.floor(rnd() * CAPC.length)];
      g.fillStyle = cap; g.beginPath(); g.arc(px, headY - headR * 0.12, headR * 1.06, Math.PI * 1.02, Math.PI * 1.98); g.fill();
      g.fillRect(px - headR * 1.06, headY - headR * 0.24, headR * 2.12, headR * 0.3);
      g.beginPath(); g.ellipse(px + (rnd() < 0.5 ? -1 : 1) * headR * 0.9, headY - headR * 0.1, headR * 0.8, headR * 0.22, 0, 0, TAU); g.fill();
    } else {
      g.fillStyle = hair; g.beginPath(); g.arc(px, headY - headR * 0.12, headR * 1.06, Math.PI * 1.0, Math.PI * 2.0); g.fill();
      if (rnd() < 0.35) { g.beginPath(); g.arc(px, headY - headR * 0.5, headR * 0.55, 0, TAU); g.fill(); }   // 묶음머리
    }
    // 선글라스 24%
    if (rnd() < 0.24) {
      g.fillStyle = 'rgba(14,22,32,0.9)';
      g.fillRect(px - headR * 0.78, headY - headR * 0.12, headR * 0.62, headR * 0.36);
      g.fillRect(px + headR * 0.16, headY - headR * 0.12, headR * 0.62, headR * 0.36);
      g.fillRect(px - headR * 0.2, headY - headR * 0.02, headR * 0.4, Math.max(2, headR * 0.12));
    }
    // 셔츠 앞 무늬(가끔 스트라이프)
    if (rnd() < 0.3) {
      g.fillStyle = 'rgba(255,255,255,0.35)';
      for (let k = 1; k <= 2; k++) g.fillRect(px - bW * 0.46, shY + (hipY - shY) * (k / 3), bW * 0.92, Math.max(3, (hipY - shY) * 0.07));
    }
    void base; void hgt;
  };
  // 뒤→앞 두 줄(뒷줄은 살짝 작게·어둡게)
  const slots = [];
  for (let x = -11.75; x <= 11.75; x += 0.34) slots.push(x);
  // 뒷줄 (뒤쪽 사람들)
  slots.forEach((x) => {
    const cx = x + R(-0.06, 0.06);
    const near = Math.abs(cx + 0.3) < 8.2;
    if (rnd() > (near ? 0.72 : 0.5)) return;
    person(cx + R(-0.1, 0.1), R(0.93, 1.0));
  });
  // 앞줄
  slots.forEach((x) => {
    const cx = x + R(-0.07, 0.07);
    const near = Math.abs(cx + 0.3) < 9.2;
    if (rnd() > (near ? 0.9 : 0.62)) return;
    person(cx, R(0.97, 1.12));
  });
  g.__beachPeople = people;
  g.__beachUmbrellas = UMB.length;
  g.__beachBoards = BOARD.length;
  g.__beachFlags = FLAGS.length;
}

/* ============================================================
 *  v1.28.66 — 해변 코트 빌더
 * ============================================================ */
function buildBeachCourt(scene, root) {
  const g = new THREE.Group();
  g.name = 'skin-beach';
  g.visible = false;
  root.add(g);

  /* ---------- 하늘 돔 ---------- */
  const domeTex = canvasTex(1024, 512, paintBeachSky);
  const sky = new THREE.Mesh(
    new THREE.SphereGeometry(74, 24, 16),
    new THREE.MeshBasicMaterial({ map: domeTex, side: THREE.BackSide, fog: false, toneMapped: false })
  );
  sky.position.y = -4;
  sky.name = 'beach-sky';
  g.add(sky);

  /* ---------- 파 엔드 해변 배경 (26.6×13.3m · z 13.2 · 2048×1024) ---------- */
  const backdropTex = canvasTex(2048, 1024, paintBeachScape);
  backdropTex.anisotropy = Math.min(8, _anisoCap);
  const backdrop = new THREE.Mesh(
    new THREE.PlaneGeometry(26.6, 13.3),
    new THREE.MeshBasicMaterial({ map: backdropTex, toneMapped: false, fog: false })
  );
  backdrop.position.set(0, 6.65, 13.2);
  backdrop.rotation.y = Math.PI;
  backdrop.name = 'beach-backdrop';
  g.add(backdrop);

  /* ---------- 모래 (따뜻한 모래사장 · 90×70m · z −21.8..13.2) ---------- */
  const sandTex = canvasTex(512, 512, (c, w, h) => {
    c.fillStyle = '#f2e2bc'; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 5200; i++) {
      const a = Math.random();
      c.fillStyle = a > 0.55 ? 'rgba(255,252,238,0.5)' : 'rgba(184,152,102,0.28)';
      const r = 0.7 + Math.random() * 1.6;
      c.beginPath(); c.arc(Math.random() * w, Math.random() * h, r, 0, TAU); c.fill();
    }
    // 바람에 쓸린 결
    c.strokeStyle = 'rgba(196,168,120,0.3)';
    for (let y = 0; y < h; y += 9) {
      c.lineWidth = 1 + Math.random() * 1.2;
      c.beginPath(); c.moveTo(0, y);
      for (let x = 0; x <= w; x += 32) c.lineTo(x, y + Math.sin((x + y) * 0.05) * 2.2);
      c.stroke();
    }
  }, { repeat: [18, 14] });
  const sand = new THREE.Mesh(
    new THREE.PlaneGeometry(90, 70),
    new THREE.MeshStandardMaterial({ map: sandTex, color: 0xfbeed2, roughness: 0.96, metalness: 0 })
  );
  sand.rotation.x = -Math.PI / 2;
  sand.position.set(0, -0.02, 13.2 - 35);
  sand.receiveShadow = true;
  sand.name = 'beach-sand';
  g.add(sand);

  /* ---------- 코트 매트 — 따뜻한 모래 에이프런 + 터콰이즈 코트 ---------- */
  const matW = COURT.MAT.x * 2, matL = COURT.MAT.z * 2;
  const matTex = canvasTex(512, 1024, (c, w, h) => {
    const SX = w / matW, SZ = h / matL;
    // 모래 에이프런
    c.fillStyle = '#ecd7a6'; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 1400; i++) {
      c.fillStyle = i % 3 ? 'rgba(255,249,228,0.5)' : 'rgba(178,146,96,0.26)';
      c.fillRect(Math.random() * w, Math.random() * h, 1.6, 1.6);
    }
    // 터콰이즈 코트 필드 (court 6.1×13.4 안쪽 + 여유 0.1m)
    const fx0 = (matW / 2 - COURT.DX - 0.14) * SX, fx1 = w - fx0;
    const fz0 = (matL / 2 - COURT.HALF_L - 0.14) * SZ, fz1 = h - fz0;
    const fw = fx1 - fx0, fh = fz1 - fz0;
    const gx = c.createLinearGradient(fx0, fz0, fx1, fz1);
    gx.addColorStop(0, '#08626c'); gx.addColorStop(0.45, '#0b7379'); gx.addColorStop(0.55, '#0d7d80'); gx.addColorStop(1, '#075d66');
    c.fillStyle = gx; c.fillRect(fx0, fz0, fw, fh);
    // 중앙 조명 하이라이트
    c.save(); c.translate(w / 2, h / 2); c.scale(0.72, 1);
    const rg = c.createRadialGradient(0, 0, 10, 0, 0, h * 0.34);
    rg.addColorStop(0, 'rgba(255,255,255,0.24)'); rg.addColorStop(0.55, 'rgba(255,255,255,0.09)'); rg.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = rg; c.fillRect(-w, -h, w * 2, h * 2); c.restore();
    // 가장자리 그늘
    for (const s of [0, w - 82]) {
      const eg = c.createLinearGradient(s, 0, s + 82, 0);
      if (s === 0) { eg.addColorStop(0, 'rgba(4,52,54,0.42)'); eg.addColorStop(1, 'rgba(4,52,54,0)'); }
      else { eg.addColorStop(0, 'rgba(4,52,54,0)'); eg.addColorStop(1, 'rgba(4,52,54,0.42)'); }
      c.fillStyle = eg; c.fillRect(s, fz0, 82, fh);
    }
    // 매트 이음매 + 노이즈
    c.strokeStyle = 'rgba(0,0,0,0.14)'; c.lineWidth = 2;
    for (let i = 1; i < 10; i++) { c.beginPath(); c.moveTo(fx0, fz0 + (fh / 10) * i); c.lineTo(fx1, fz0 + (fh / 10) * i); c.stroke(); }
    noiseFill(c, w, h, 8);
    // v1.28.67 — 반코트 중앙 엠블럼 데칼(해변)
    paintCourtDecal(c, w * 0.5, h * 0.5 - 247, 91, '#ffffff', 0.11);
    paintCourtDecal(c, w * 0.5, h * 0.5 + 247, 91, '#ffffff', 0.11);
    // 필드 테두리: 밝은 터콰이즈 트림 + 짙은 외곽선
    c.strokeStyle = '#0a6d72'; c.lineWidth = 10; c.strokeRect(fx0, fz0, fw, fh);
    c.strokeStyle = '#8ff3e6'; c.lineWidth = 4; c.strokeRect(fx0 + 7, fz0 + 7, fw - 14, fh - 14);
  });
  const mat = new THREE.Mesh(
    new THREE.PlaneGeometry(matW, matL),
    new THREE.MeshStandardMaterial({ map: matTex, color: 0xffffff, roughness: 0.6, metalness: 0.02 })
  );
  mat.rotation.x = -Math.PI / 2;
  mat.position.y = 0.004;
  mat.receiveShadow = true;
  mat.name = 'beach-mat';
  g.add(mat);
  /* v1.28.76 — 해변 매트에도 채광 광택(sheen) 레이어 1장 */
  const beachSheen = addSheenPlane(g, matW, matL, 0.006, 'beach-sheen');
  beachSheen.material.opacity = 0.22;
  const lineMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.42, metalness: 0, emissive: 0xffffff, emissiveIntensity: 0.2, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
  buildCourtLines(g, lineMat, 0.012);
  const net = buildProNet(g, {
    post: 0x1d4b55, trim: 0xf7fbf6, trimGlow: 0xffffff, trimGlowI: 0.14,
    tapeTop: '#ffffff', tapeMid: '#fbfefa', tapeLow: '#e9f2ee', tapeEdge: '#b6c8c2',
    tapeEmissive: 0xffffff, tapeGlow: 0.14,
    netDark: 'rgba(8,44,56,0.58)', netLight: 'rgba(250,255,252,0.98)', netKnot: 'rgba(255,255,255,0.98)',
    netEmissive: 0xb8e8e0, netGlowI: 0.18,
    band: 0xf4faf5, bandGlow: 0xe6f4ee, bandGlowI: 0.16,
    shadowOp: 0.26,
  });

  /* ---------- 해변 관중 컷아웃 스트립 (24×3m · z 10.6) ---------- */
  const crowdTex = canvasTex(2048, 256, paintBeachCrowd);
  crowdTex.anisotropy = Math.min(8, _anisoCap);
  const crowd = new THREE.Mesh(
    new THREE.PlaneGeometry(24, 3.0),
    new THREE.MeshBasicMaterial({ map: crowdTex, transparent: true, alphaTest: 0.35, side: THREE.DoubleSide, fog: false, toneMapped: false })
  );
  crowd.position.set(0, 1.5, 10.6);
  crowd.rotation.y = Math.PI;
  crowd.name = 'beach-crowd';
  g.add(crowd);

  /* ---------- 3D 목재 펜스 (z 9.9) + 캡 + 가로대 + 배너 기둥 (InstancedMesh 1콜) ---------- */
  const FZ = 9.9, FTOP = 1.04, FX0 = -11.4, FX1 = 11.4, FPOSTS = 20;
  const woodMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.88, metalness: 0.02 });
  const boxGeo = new THREE.BoxGeometry(1, 1, 1);
  const fence = new THREE.InstancedMesh(boxGeo, woodMat, FPOSTS * 2 + 4);
  let fi = 0;
  const fm = new THREE.Matrix4(), fq = new THREE.Quaternion(), fv = new THREE.Vector3(), fs = new THREE.Vector3(), fc = new THREE.Color();
  const setInst = (mesh, i, x, y, z, sx, sy, sz, hex) => {
    fq.identity(); fv.set(x, y, z); fs.set(sx, sy, sz); fm.compose(fv, fq, fs);
    mesh.setMatrixAt(i, fm); if (hex != null) mesh.setColorAt(i, fc.setHex(hex));
  };
  for (let i = 0; i < FPOSTS; i++) {
    const x = FX0 + (i / (FPOSTS - 1)) * (FX1 - FX0);
    setInst(fence, fi++, x, FTOP / 2, FZ, 0.12, FTOP, 0.12, i % 2 ? 0xa9763f : 0x9c6b38);
  }
  for (let i = 0; i < FPOSTS; i++) {
    const x = FX0 + (i / (FPOSTS - 1)) * (FX1 - FX0);
    setInst(fence, fi++, x, FTOP + 0.035, FZ, 0.17, 0.07, 0.17, 0xdcae72);
  }
  setInst(fence, fi++, (FX0 + FX1) / 2, 0.98, FZ, FX1 - FX0 + 0.12, 0.085, 0.06, 0x8f5e2c);
  setInst(fence, fi++, (FX0 + FX1) / 2, 0.5, FZ, FX1 - FX0 + 0.12, 0.065, 0.06, 0x9a6a36);
  setInst(fence, fi++, -1.75, 0.52, 9.56, 0.09, 1.04, 0.09, 0x8f5e2c);     // 배너 기둥 2
  setInst(fence, fi++, 1.05, 0.52, 9.56, 0.09, 1.04, 0.09, 0x8f5e2c);
  fence.instanceMatrix.needsUpdate = true;
  if (fence.instanceColor) fence.instanceColor.needsUpdate = true;
  fence.castShadow = true; fence.receiveShadow = true;
  fence.frustumCulled = false;
  fence.name = 'beach-fence';
  g.add(fence);

  /* ---------- 삼각 깃발(bunting) — 인스턴스 1콜 ---------- */
  const bunGeo = new THREE.BufferGeometry();
  bunGeo.setAttribute('position', new THREE.Float32BufferAttribute([-0.085, 0, 0, 0.085, 0, 0, 0, -0.17, 0], 3));
  bunGeo.computeVertexNormals();
  const BUN_N = (FPOSTS - 1) * 3;
  const bunt = new THREE.InstancedMesh(bunGeo, new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, toneMapped: false, fog: false }), BUN_N);
  const BUN_COL = [0xff6f5e, 0x2fc6c9, 0xffd44f, 0xb6ec38, 0xffffff, 0xff8fb0];
  let bi = 0;
  for (let i = 0; i < FPOSTS - 1; i++) {
    const xa = FX0 + (i / (FPOSTS - 1)) * (FX1 - FX0), xb = FX0 + ((i + 1) / (FPOSTS - 1)) * (FX1 - FX0);
    for (let k = 0; k < 3; k++) {
      const t = (k + 0.5) / 3;
      const x = xa + (xb - xa) * t;
      const sag = Math.sin(Math.PI * t) * 0.06;
      setInst(bunt, bi, x, FTOP - 0.07 - sag, FZ + 0.05, 1, 1, 1);
      bunt.setColorAt(bi, fc.setHex(BUN_COL[(i * 3 + k) % BUN_COL.length]));
      bi++;
    }
  }
  bunt.instanceMatrix.needsUpdate = true;
  if (bunt.instanceColor) bunt.instanceColor.needsUpdate = true;
  bunt.frustumCulled = false;
  bunt.name = 'beach-bunting';
  g.add(bunt);

  /* ---------- 브랜드 배너 (펜스 앞 · 3.0×0.76m · z 9.5) ---------- */
  const bannerTex = canvasTex(512, 128, (c, w, h) => {
    c.fillStyle = '#0d4a48'; c.fillRect(0, 0, w, h);
    c.strokeStyle = '#c6f24e'; c.lineWidth = 8; c.strokeRect(7, 7, w - 14, h - 14);
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillStyle = '#d6ff4f';
    c.font = '900 62px "Apple SD Gothic Neo", "Noto Sans KR", "Noto Sans CJK KR", Arial, sans-serif';
    c.fillText('COURT SMASH', w / 2, h * 0.42);
    c.fillStyle = '#f2fbff';
    c.font = '800 26px "Apple SD Gothic Neo", "Noto Sans KR", "Noto Sans CJK KR", Arial, sans-serif';
    c.fillText('BEACH COURT', w / 2, h * 0.79);
  });
  const banner = new THREE.Mesh(
    new THREE.PlaneGeometry(3.0, 0.76),
    new THREE.MeshStandardMaterial({ map: bannerTex, roughness: 0.72, metalness: 0.0, side: THREE.DoubleSide })
  );
  banner.position.set(-0.35, 0.74, 9.5);
  banner.rotation.y = Math.PI;
  banner.name = 'beach-banner';
  g.add(banner);

  /* ---------- 3D 야자수 (줄기·잎·코코넛 인스턴싱 3콜) ---------- */
  const palmSpots = [
    [-3.85, 12.25, 4.75], [2.55, 12.45, 5.05],          // 3인칭 좌우 프레임
    [5.6, 11.4, 4.65], [7.9, 10.1, 5.15], [-7.3, 11.1, 5.0], [-9.8, 10.3, 4.5], [9.9, 11.6, 5.3], [-5.6, 12.75, 4.4],
  ];
  const trunkGeo = new THREE.CylinderGeometry(0.08, 0.19, 1, 8, 4);
  trunkGeo.translate(0, 0.5, 0);
  const trunkMat = new THREE.MeshStandardMaterial({ color: 0xa8895c, roughness: 0.92 });
  const trunks = new THREE.InstancedMesh(trunkGeo, trunkMat, palmSpots.length);
  const frondGeo = (() => {
    const seg = 15, pos = [], idx = [], len = 3.15;
    for (let i = 0; i <= seg; i++) {
      const t = i / seg;
      const x = t * len;
      const y = -Math.pow(t, 1.85) * 1.55;
      const serr = 1 + 0.16 * Math.sin(t * 26);           // 잔잎 물결
      const w = (0.025 + 0.36 * Math.sin(Math.PI * Math.min(1, t * 0.94)) * Math.pow(1 - t, 0.4)) * serr;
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
  const frondMat = new THREE.MeshStandardMaterial({ color: 0x2f8f45, roughness: 0.82, side: THREE.DoubleSide });
  const FR = 13;
  const fronds = new THREE.InstancedMesh(frondGeo, frondMat, palmSpots.length * FR);
  const pm = new THREE.Matrix4(), pq = new THREE.Quaternion(), pv = new THREE.Vector3(), ps = new THREE.Vector3();
  const qy = new THREE.Quaternion(), qz = new THREE.Quaternion();
  const AXY = new THREE.Vector3(0, 1, 0), AXZ = new THREE.Vector3(0, 0, 1);
  const leafC = new THREE.Color();
  const coco = new THREE.InstancedMesh(new THREE.SphereGeometry(0.15, 8, 6), new THREE.MeshStandardMaterial({ color: 0x5a4126, roughness: 0.9 }), palmSpots.length * 3);
  palmSpots.forEach(([x, z, hgt], i) => {
    const lean = ((i % 2 ? 1 : -1) * 0.05) + Math.sin(i * 1.7) * 0.04;
    pq.setFromEuler(new THREE.Euler(lean, i * 1.3, lean * 0.6));
    pv.set(x, 0, z);
    ps.set(1 + (i % 3) * 0.06, hgt, 1 + (i % 3) * 0.06);
    pm.compose(pv, pq, ps);
    trunks.setMatrixAt(i, pm);
    for (let k = 0; k < FR; k++) {
      const yaw = (k / FR) * TAU + i * 0.7;
      const tilt = 0.26 + ((k * 37) % 11) / 11 * 0.52;
      qy.setFromAxisAngle(AXY, yaw);
      qz.setFromAxisAngle(AXZ, tilt);
      pq.copy(qy).multiply(qz);
      const rr = 0.09 + ((k * 13) % 5) / 5 * 0.1;
      pv.set(x + Math.cos(yaw) * rr, hgt - 0.05 + ((k * 7) % 3) * 0.05, z + Math.sin(yaw) * rr);
      const s = 0.8 + ((k * 29) % 9) / 9 * 0.36;
      ps.set(s, s * (0.86 + ((k * 17) % 5) / 5 * 0.26), s);
      pm.compose(pv, pq, ps);
      fronds.setMatrixAt(i * FR + k, pm);
      leafC.setHSL(0.27 + ((k * 11) % 7) / 7 * 0.05, 0.56, 0.23 + ((k * 19) % 7) / 7 * 0.12);
      fronds.setColorAt(i * FR + k, leafC);
    }
    for (let k = 0; k < 3; k++) {
      const a = k * 2.1 + i;
      pq.identity(); pv.set(x + Math.cos(a) * 0.17, hgt - 0.24, z + Math.sin(a) * 0.17); ps.set(1, 1.15, 1);
      pm.compose(pv, pq, ps);
      coco.setMatrixAt(i * 3 + k, pm);
    }
  });
  trunks.instanceMatrix.needsUpdate = true;
  fronds.instanceMatrix.needsUpdate = true;
  if (fronds.instanceColor) fronds.instanceColor.needsUpdate = true;
  coco.instanceMatrix.needsUpdate = true;
  trunks.castShadow = true; fronds.castShadow = true;
  trunks.frustumCulled = false; fronds.frustumCulled = false; coco.frustumCulled = false;
  trunks.name = 'beach-palm-trunks'; fronds.name = 'beach-palm-fronds'; coco.name = 'beach-palm-coconuts';
  g.add(trunks, fronds, coco);

  /* ---------- 야외 조명 (햇살 보조) ---------- */
  const sunLight = new THREE.DirectionalLight(0xfff0cc, 0.35);
  sunLight.position.set(-14, 20, 26);
  g.add(sunLight);

  const env = {
    tex: null, renderer: null,
    ensureWith: (renderer) => {
      if (env.tex || !renderer) return env.tex;
      const eq = canvasTex(256, 128, (c, w, h) => {
        const grd = c.createLinearGradient(0, 0, 0, h);
        grd.addColorStop(0, '#1f6fd0');
        grd.addColorStop(0.42, '#8fd0f0');
        grd.addColorStop(0.52, '#e8f5fa');
        grd.addColorStop(0.6, '#6fd8d2');
        grd.addColorStop(0.8, '#f0dcb4');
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

  return {
    group: g, env: () => env.tex, ensureEnv: () => env.ensureWith(env.renderer), _env: env,
    net,
    look: () => ({
      backdrop: { name: backdrop.name, w: 26.6, h: 13.3, z: 13.2, tex: [backdropTex.image.width, backdropTex.image.height] },
      sky: { name: sky.name, tex: [domeTex.image.width, domeTex.image.height] },
      crowd: { name: crowd.name, w: 24, h: 3.0, z: 10.6, tex: [crowdTex.image.width, crowdTex.image.height],
        people: (crowdTex.image.getContext('2d') || {}).__beachPeople || 0, umbrellas: (crowdTex.image.getContext('2d') || {}).__beachUmbrellas || 0,
        surfboards: (crowdTex.image.getContext('2d') || {}).__beachBoards || 0, flags: (crowdTex.image.getContext('2d') || {}).__beachFlags || 0 },
      fence: { name: fence.name, instances: fence.count, posts: FPOSTS, z: FZ, top: FTOP, banner: banner.name },
      bunting: { name: bunt.name, instances: bunt.count },
      palms: { trunks: trunks.count, fronds: fronds.count, frondsPer: FR, coconuts: coco.count },
      net: { tex: [net.netTex.image.width, net.netTex.image.height], tapeMap: !!net.tapeMesh.material.map, tapeH: 0.078, cell: 8 },
      mat: { tex: [matTex.image.width, matTex.image.height], w: matW, l: matL },
    }),
  };
}

/* ============================================================
 *  v1.28.66 — 나이트 네온 배경 페인터 (2048×1024 · 26.6m × 13.3m · 77px/m)
 *  딥 인디고/바이올렛 밤하늘 · 별 · 네온 링 문 · 두 겹 도시 야경 실루엣(창문 불빛) ·
 *  네온 간판 · 수평선 네온 글로우 · 루프탑 데크
 * ============================================================ */
function paintNeonScape(g, w, h) {
  const WW = 26.6, HH = 13.3, PXM = w / WW;
  const X = (x) => (WW / 2 - x) * PXM;
  const Y = (y) => h - y * PXM;
  let seed = 20261267;
  const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  const R = (a, b) => a + rnd() * (b - a);
  const BASE = 3.3;

  /* 1) 밤하늘 — 딥 인디고 → 바이올렛 → 수평선 마젠타 글로우 */
  const sky = g.createLinearGradient(0, 0, 0, Y(BASE));
  sky.addColorStop(0.00, '#05061c');
  sky.addColorStop(0.22, '#0a0e34');
  sky.addColorStop(0.46, '#141850');
  sky.addColorStop(0.68, '#241a62');
  sky.addColorStop(0.86, '#3c2278');
  sky.addColorStop(1.00, '#5c2e8e');
  g.fillStyle = sky; g.fillRect(0, 0, w, Y(BASE) + 1);

  /* 2) 별 — 700점 + 밝은 별 십자 스파클 */
  for (let i = 0; i < 700; i++) {
    const x = rnd() * w, y = rnd() * Y(6.0);
    const a = 0.2 + rnd() * 0.75;
    const r = rnd() < 0.9 ? 0.9 : 1.7;
    g.fillStyle = 'rgba(' + (rnd() < 0.8 ? '226,236,255' : '255,214,246') + ',' + a.toFixed(2) + ')';
    g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
  }
  for (let i = 0; i < 16; i++) {
    const x = rnd() * w, y = rnd() * Y(7.5), r = 5 + rnd() * 5;
    g.strokeStyle = 'rgba(220,236,255,0.75)'; g.lineWidth = 1.2;
    g.beginPath(); g.moveTo(x - r, y); g.lineTo(x + r, y); g.moveTo(x, y - r); g.lineTo(x, y + r); g.stroke();
    g.fillStyle = 'rgba(255,255,255,0.95)'; g.beginPath(); g.arc(x, y, 1.8, 0, TAU); g.fill();
  }

  /* 3) 네온 링 문 (world x +2.5 · y 11.0) — 보랏빛 광휘 + 시안 네온 링 */
  const mx = X(2.5), my = Y(11.0);
  const mg = g.createRadialGradient(mx, my, 10, mx, my, 300);
  mg.addColorStop(0, 'rgba(190,206,255,0.5)'); mg.addColorStop(0.3, 'rgba(140,150,255,0.2)'); mg.addColorStop(1, 'rgba(120,130,255,0)');
  g.fillStyle = mg; g.fillRect(mx - 320, my - 320, 640, 640);
  g.save(); g.shadowColor = 'rgba(95,230,255,0.95)'; g.shadowBlur = 26;
  g.strokeStyle = '#7ceaff'; g.lineWidth = 6; g.beginPath(); g.arc(mx, my, 62, 0, TAU); g.stroke();
  g.restore();
  const md = g.createRadialGradient(mx - 16, my - 18, 4, mx, my, 54);
  md.addColorStop(0, '#ffffff'); md.addColorStop(0.5, '#e6e2ff'); md.addColorStop(1, '#a79cf0');
  g.fillStyle = md; g.beginPath(); g.arc(mx, my, 52, 0, TAU); g.fill();
  g.fillStyle = 'rgba(36,26,98,0.9)'; g.beginPath(); g.arc(mx + 24, my - 14, 44, 0, TAU); g.fill();

  /* 4) 먼 도시 실루엣(보랏빛 안개) */
  const farB = [];
  for (let x = -13.3; x < 13.3;) {
    const wd = R(0.7, 1.9), ht = R(1.6, 5.4);
    farB.push([x + wd / 2, wd, ht]);
    x += wd + R(-0.06, 0.1);
  }
  farB.forEach(([cx, wd, ht]) => {
    g.fillStyle = 'rgba(44,34,104,0.9)';
    g.fillRect(X(cx + wd / 2), Y(BASE + ht), wd * PXM, ht * PXM + 2);
    if (rnd() < 0.4) g.fillRect(X(cx) - 2, Y(BASE + ht + 0.5), 4, 0.5 * PXM);
  });
  // 먼 창문 점묘
  for (let i = 0; i < 500; i++) {
    const x = R(-13.3, 13.3), y = R(BASE + 0.6, BASE + 4.6);
    g.fillStyle = rnd() < 0.6 ? 'rgba(255,214,150,' + R(0.25, 0.6).toFixed(2) + ')' : 'rgba(140,210,255,' + R(0.25, 0.6).toFixed(2) + ')';
    g.fillRect(X(x), Y(y), 2.2, 2.2);
  }
  // 수평선 안개 띠
  const hz = g.createLinearGradient(0, Y(BASE + 1.4), 0, Y(BASE));
  hz.addColorStop(0, 'rgba(120,70,190,0)'); hz.addColorStop(1, 'rgba(150,80,220,0.42)');
  g.fillStyle = hz; g.fillRect(0, Y(BASE + 1.4), w, Y(BASE) - Y(BASE + 1.4));

  /* 5) 가까운 도시 실루엣 + 창문 불빛 */
  const WIN = ['#ffd27a', '#ffd27a', '#ffd27a', '#6fe6ff', '#ff6bd6', '#c6ff5e'];
  const near = [
    [10.9, 2.3, 4.6], [8.9, 1.5, 6.0], [7.2, 1.9, 3.9], [5.5, 1.3, 5.1], [3.9, 1.7, 3.4],
    [2.2, 1.2, 4.2], [0.3, 1.6, 3.1], [-1.5, 1.4, 4.4], [-3.1, 1.8, 3.6], [-5.0, 1.5, 5.4],
    [-6.7, 1.9, 4.1], [-8.5, 1.4, 5.7], [-10.3, 2.1, 3.7], [-12.1, 1.6, 4.9],
  ];
  near.forEach(([cx, wd, ht]) => {
    const x0 = X(cx + wd / 2), y0 = Y(BASE + ht), wpx = wd * PXM, hpx = ht * PXM + 2;
    const bg = g.createLinearGradient(0, y0, 0, Y(BASE));
    bg.addColorStop(0, '#141642'); bg.addColorStop(0.55, '#0c0e2c'); bg.addColorStop(1, '#080a20');
    g.fillStyle = bg; g.fillRect(x0, y0, wpx, hpx);
    // 옥상 네온 엣지 (시안/마젠타 얇은 선)
    g.fillStyle = rnd() < 0.5 ? 'rgba(111,230,255,0.8)' : 'rgba(255,107,214,0.8)';
    g.fillRect(x0, y0, wpx, 2.5);
    // 창문 격자
    const cols = Math.max(2, Math.floor(wd / 0.26)), rows = Math.max(3, Math.floor(ht / 0.32));
    const cw = wpx / cols, chh = hpx / rows;
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        if (rnd() < 0.52) continue;
        g.fillStyle = WIN[Math.floor(rnd() * WIN.length)];
        g.globalAlpha = 0.35 + rnd() * 0.55;
        g.fillRect(x0 + c * cw + cw * 0.22, y0 + r * chh + chh * 0.26, cw * 0.56, chh * 0.46);
      }
    }
    g.globalAlpha = 1;
  });

  /* 6) 히어로 타워 5채 + 안테나 + 네온 간판 */
  const tower = (cx, wd, ht, edge) => {
    const x0 = X(cx + wd / 2), y0 = Y(BASE + ht), wpx = wd * PXM, hpx = ht * PXM + 2;
    const bg = g.createLinearGradient(x0, y0, x0 + wpx, y0);
    bg.addColorStop(0, '#0a0c26'); bg.addColorStop(0.5, '#161a48'); bg.addColorStop(1, '#0a0c26');
    g.fillStyle = bg; g.fillRect(x0, y0, wpx, hpx);
    g.save(); g.shadowColor = edge; g.shadowBlur = 18; g.strokeStyle = edge; g.lineWidth = 3;
    g.strokeRect(x0 + 1.5, y0 + 1.5, wpx - 3, hpx - 3); g.restore();
    // 창문
    const cols = Math.max(2, Math.floor(wd / 0.22)), rows = Math.max(3, Math.floor(ht / 0.28));
    const cw = wpx / cols, chh = hpx / rows;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      if (rnd() < 0.45) continue;
      g.fillStyle = WIN[Math.floor(rnd() * WIN.length)]; g.globalAlpha = 0.4 + rnd() * 0.5;
      g.fillRect(x0 + c * cw + cw * 0.22, y0 + r * chh + chh * 0.28, cw * 0.56, chh * 0.42);
    }
    g.globalAlpha = 1;
    return { x0, y0, wpx, hpx };
  };
  const t1 = tower(8.9, 1.5, 6.0, 'rgba(111,230,255,0.95)');
  // 안테나 + 적색 항공등
  g.fillStyle = '#1a1e4c'; g.fillRect(t1.x0 + t1.wpx / 2 - 2, t1.y0 - 1.9 * PXM, 4, 1.9 * PXM);
  g.save(); g.shadowColor = '#ff4d6a'; g.shadowBlur = 14; g.fillStyle = '#ff5c78'; g.beginPath(); g.arc(t1.x0 + t1.wpx / 2, t1.y0 - 1.9 * PXM, 5, 0, TAU); g.fill(); g.restore();
  const t2 = tower(-6.7, 1.9, 4.1, 'rgba(255,107,214,0.95)');
  const t3 = tower(3.9, 1.7, 3.4, 'rgba(198,255,94,0.9)');
  const t4 = tower(-3.1, 1.8, 3.6, 'rgba(111,230,255,0.9)');
  const t5 = tower(-10.3, 2.1, 3.7, 'rgba(255,107,214,0.9)');
  // 세로 네온 간판 (마젠타) — t3 오른쪽
  g.save(); g.shadowColor = 'rgba(255,90,208,0.95)'; g.shadowBlur = 20;
  g.fillStyle = '#ff5ad0'; g.fillRect(t3.x0 - 20, t3.y0 + 30, 8, 120);
  g.fillStyle = '#5fe6ff'; g.fillRect(t3.x0 - 34, t3.y0 + 44, 8, 78);
  g.restore();
  // 가로 네온 간판 (라임) — t4 위
  g.save(); g.shadowColor = 'rgba(198,255,94,0.95)'; g.shadowBlur = 18;
  g.fillStyle = '#c6ff5e'; g.fillRect(t4.x0 + 14, t4.y0 + 26, t4.wpx - 28, 10);
  g.fillStyle = 'rgba(198,255,94,0.9)'; g.fillRect(t4.x0 + 14, t4.y0 + 46, (t4.wpx - 28) * 0.6, 8);
  g.restore();
  // t3 위 마젠타 네온 사인 'NEON' (3인칭 화면 왼쪽 위) · t4 위 시안 표시등
  g.save(); g.shadowColor = 'rgba(255,90,208,0.95)'; g.shadowBlur = 22;
  g.fillStyle = '#ffd6f4'; g.font = '900 46px "Apple SD Gothic Neo", "Noto Sans KR", Arial, sans-serif';
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText('NEON', X(3.9), t3.y0 - 26);
  g.restore();
  g.save(); g.shadowColor = 'rgba(95,230,255,0.95)'; g.shadowBlur = 20;
  g.fillStyle = '#d8f8ff'; g.font = '900 40px "Apple SD Gothic Neo", "Noto Sans KR", Arial, sans-serif';
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText('24H', X(-3.1), t4.y0 - 24);
  g.restore();

  /* 7) 수평선 마젠타/시안 글로우 + 루프탑 파라펫 */
  const glow = g.createLinearGradient(0, Y(BASE + 0.9), 0, Y(BASE - 0.2));
  glow.addColorStop(0, 'rgba(255,90,208,0)'); glow.addColorStop(0.55, 'rgba(255,90,208,0.3)'); glow.addColorStop(1, 'rgba(95,230,255,0.36)');
  g.fillStyle = glow; g.fillRect(0, Y(BASE + 0.9), w, Y(BASE - 0.2) - Y(BASE + 0.9));
  // 루프탑 데크(아래 — 대부분 관중 스트립 뒤에 가려짐)
  const deck = g.createLinearGradient(0, Y(BASE), 0, h);
  deck.addColorStop(0, '#141a3e'); deck.addColorStop(0.5, '#0b0e26'); deck.addColorStop(1, '#070916');
  g.fillStyle = deck; g.fillRect(0, Y(BASE), w, Y(0) - Y(BASE));
  // 데크 네온 라인(수평)
  for (const [yy, col] of [[3.12, 'rgba(95,230,255,0.85)'], [2.98, 'rgba(255,90,208,0.6)'], [2.1, 'rgba(198,255,94,0.34)'], [1.3, 'rgba(95,230,255,0.26)']]) {
    g.save(); g.shadowColor = col; g.shadowBlur = 10; g.fillStyle = col; g.fillRect(0, Y(yy), w, 2.6); g.restore();
  }
  // 파라펫 블록 암부
  g.fillStyle = 'rgba(6,8,22,0.65)'; g.fillRect(0, Y(3.02), w, Y(2.86) - Y(3.02));
}

/* ============================================================
 *  v1.28.66 — 나이트 네온 하늘 돔 (1024×512 · 별이 총총한 딥 인디고)
 * ============================================================ */
function paintNeonSky(g, w, h) {
  const grd = g.createLinearGradient(0, 0, 0, h);
  grd.addColorStop(0.00, '#04051a');
  grd.addColorStop(0.26, '#070a28');
  grd.addColorStop(0.40, '#0d1240');
  grd.addColorStop(0.50, '#1b1a58');
  grd.addColorStop(0.60, '#2a1c62');
  grd.addColorStop(1.00, '#120f2e');
  g.fillStyle = grd; g.fillRect(0, 0, w, h);
  let sd = 660703;
  const rnd = () => { sd = (sd * 1664525 + 1013904223) >>> 0; return sd / 4294967296; };
  for (let i = 0; i < 520; i++) {
    const x = rnd() * w, y = rnd() * h * 0.55;
    g.fillStyle = 'rgba(226,236,255,' + (0.25 + rnd() * 0.75).toFixed(2) + ')';
    g.beginPath(); g.arc(x, y, rnd() < 0.9 ? 1 : 1.8, 0, TAU); g.fill();
  }
  // 옅은 보랏빛 구름 띠
  for (let i = 0; i < 26; i++) {
    const cx = rnd() * w, cy = 150 + rnd() * 90, r = 26 + rnd() * 70;
    const cg = g.createRadialGradient(cx, cy, 0, cx, cy, r);
    cg.addColorStop(0, 'rgba(120,90,200,0.16)'); cg.addColorStop(1, 'rgba(120,90,200,0)');
    g.fillStyle = cg; g.beginPath(); g.ellipse(cx, cy, r * 2.4, r * 0.5, 0, 0, TAU); g.fill();
  }
}

/* ============================================================
 *  v1.28.66 — 나이트 네온 관중 실루엣 스트립 (2048×256 · 24×3m · 투명 · 85.3px/m)
 *  어두운 관중 실루엣 + 시안·마젠타·라임 응원봉(글로우) + 폰 플래시 + 네온 깃발
 * ============================================================ */
function paintNeonCrowd(g, w, h) {
  const WW = 24.0, PXM = w / WW;
  const X = (x) => (WW / 2 - x) * PXM;
  const Y = (y) => h - y * PXM;
  g.clearRect(0, 0, w, h);
  let seed = 660704;
  const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  const R = (a, b) => a + rnd() * (b - a);
  const STICK = ['#5fe6ff', '#ff5ad0', '#c6ff5e', '#7c9bff', '#ffd45e'];
  const RIM = ['rgba(95,230,255,0.85)', 'rgba(255,90,208,0.85)', 'rgba(198,255,94,0.8)'];
  const N_STICK_MAX = 260;
  let sticks = 0;

  const person = (x, s) => {
    const px = X(x);
    const shY = Y(1.40 * s), hipY = Y(0.5 * s);
    const bW = 0.42 * s * PXM, headR = 0.108 * s * PXM, headY = Y(1.55 * s);
    const body = rnd() < 0.5 ? '#0c0f26' : '#10132e';
    // 응원봉 (위로 든 팔) — 62%
    const nArm = rnd() < 0.62 ? (rnd() < 0.4 ? 2 : 1) : 0;
    const dir0 = rnd() < 0.5 ? -1 : 1;
    for (let a = 0; a < nArm; a++) {
      const dir = a === 0 ? dir0 : -dir0;
      const raise = R(0.28, 0.62) * s * PXM;
      const handX = px + dir * bW * R(0.5, 0.86), handY = shY - raise;
      g.strokeStyle = '#0e1128'; g.lineWidth = 0.09 * s * PXM; g.lineCap = 'round';
      g.beginPath(); g.moveTo(px + dir * bW * 0.42, shY + 4); g.quadraticCurveTo(px + dir * bW * 0.8, shY - raise * 0.55, handX, handY); g.stroke();
      if (sticks < N_STICK_MAX) {
        const col = STICK[Math.floor(rnd() * STICK.length)];
        const len = R(0.31, 0.46) * s * PXM;
        const ang = dir * R(0.12, 0.5) + R(-0.12, 0.12);
        const ex = handX + Math.sin(ang) * len, ey = handY - Math.cos(ang) * len;
        g.save();
        g.shadowColor = col; g.shadowBlur = 20;
        g.strokeStyle = col; g.lineWidth = 0.062 * s * PXM; g.lineCap = 'round';
        g.beginPath(); g.moveTo(handX, handY); g.lineTo(ex, ey); g.stroke();
        g.shadowBlur = 8; g.strokeStyle = 'rgba(255,255,255,0.95)'; g.lineWidth = 0.024 * s * PXM;
        g.beginPath(); g.moveTo(handX + Math.sin(ang) * len * 0.18, handY - Math.cos(ang) * len * 0.18); g.lineTo(ex, ey); g.stroke();
        g.restore();
        sticks++;
      }
    }
    // 몸통 실루엣 + 네온 림라이트
    g.fillStyle = body; rrPath(g, px - bW / 2, shY, bW, hipY - shY, bW * 0.34); g.fill();
    const rim = RIM[Math.floor(rnd() * RIM.length)];
    g.strokeStyle = rim; g.lineWidth = 1.6; g.globalAlpha = 0.55;
    g.beginPath(); g.moveTo(px - bW * 0.46, shY + 6); g.quadraticCurveTo(px - bW * 0.5, shY, px - bW * 0.2, shY - 1); g.stroke();
    g.globalAlpha = 1;
    // 머리 실루엣 + 약한 림
    g.fillStyle = '#0d1028'; g.beginPath(); g.arc(px, headY, headR, 0, TAU); g.fill();
    g.strokeStyle = rim; g.globalAlpha = 0.5; g.lineWidth = 1.4;
    g.beginPath(); g.arc(px, headY, headR, Math.PI * 1.05, Math.PI * 1.75); g.stroke();
    g.globalAlpha = 1;
    // 폰 플래시(작은 흰 점) 12%
    if (rnd() < 0.12) {
      const fx = px + R(-0.2, 0.2) * PXM, fy = headY - R(0.2, 0.45) * PXM;
      g.save(); g.shadowColor = '#ffffff'; g.shadowBlur = 12; g.fillStyle = 'rgba(255,255,255,0.95)';
      g.beginPath(); g.arc(fx, fy, 3.4, 0, TAU); g.fill(); g.restore();
    }
  };
  const slots = [];
  for (let x = -11.75; x <= 11.75; x += 0.34) slots.push(x);
  slots.forEach((x) => { const cx = x + R(-0.06, 0.06); if (rnd() > 0.68) return; person(cx + R(-0.1, 0.1), R(0.92, 1.0)); });
  slots.forEach((x) => { const cx = x + R(-0.07, 0.07); const near = Math.abs(cx + 0.3) < 9.2; if (rnd() > (near ? 0.88 : 0.6)) return; person(cx, R(0.97, 1.12)); });

  // 네온 깃발 2개 (COURT SMASH · NIGHT)
  [[4.4, 2.55, 'COURT SMASH', '#ff5ad0'], [-5.8, 2.5, 'NIGHT OPEN', '#5fe6ff']].forEach(([fx, fy, txt, col]) => {
    const px = X(fx), py = Y(fy);
    g.save(); g.shadowColor = col; g.shadowBlur = 18;
    g.fillStyle = col; g.globalAlpha = 0.9; g.fillRect(px - 52, py - 16, 104, 30); g.globalAlpha = 1;
    g.shadowBlur = 0; g.fillStyle = '#06101e'; g.font = '900 17px "Apple SD Gothic Neo", "Noto Sans KR", Arial, sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, px, py);
    g.restore();
  });

  g.__neonSticks = sticks;
  return sticks;
}

/* ============================================================
 *  v1.28.66 — 나이트 네온 코트 빌더
 * ============================================================ */
function buildNeonCourt(scene, root) {
  const g = new THREE.Group();
  g.name = 'skin-neon';
  g.visible = false;
  root.add(g);

  /* ---------- 하늘 돔 ---------- */
  const domeTex = canvasTex(1024, 512, paintNeonSky);
  const sky = new THREE.Mesh(
    new THREE.SphereGeometry(74, 24, 16),
    new THREE.MeshBasicMaterial({ map: domeTex, side: THREE.BackSide, fog: false, toneMapped: false })
  );
  sky.position.y = -4;
  sky.name = 'neon-sky';
  g.add(sky);

  /* ---------- 파 엔드 도시 야경 배경 (26.6×13.3m · z 13.2 · 2048×1024) ---------- */
  const backdropTex = canvasTex(2048, 1024, paintNeonScape);
  backdropTex.anisotropy = Math.min(8, _anisoCap);
  const backdrop = new THREE.Mesh(
    new THREE.PlaneGeometry(26.6, 13.3),
    new THREE.MeshBasicMaterial({ map: backdropTex, toneMapped: false, fog: false })
  );
  backdrop.position.set(0, 6.65, 13.2);
  backdrop.rotation.y = Math.PI;
  backdrop.name = 'neon-backdrop';
  g.add(backdrop);

  /* v1.28.78 — 프로시저럴 도시 야경 밀도(InstancedMesh 빌딩+안테나+비콘) + 가짜 네온 글로우 할로(Bloom 금지) */
  const city = buildCityDensity(g, { seed: 78031, z: 12.7, name: 'neon-city', palette: ['#5fe6ff', '#ff5ad0', '#ffd98a', '#8f9cff', '#69ffd0'], wall: '#0a1030', antenna: 0xa9c4ff, beacon: 0xff4d5e, tint: 0xbfd0ff });
  const halos = addGlowHalos(g, [
    [-6.3, 0.32, 0.2, 3.2, 2.4, '#4fe0ff'], [6.3, 0.32, 0.2, 3.2, 2.4, '#ff4fd8'],
    [0, 0.42, 6.9, 3.8, 2.6, '#4fe0ff'], [-2.4, 0.42, 6.9, 2.6, 2.0, '#ff4fd8'],
    [3.2, 3.42, 10.15, 4.2, 2.2, '#5fe6ff'], [-5.2, 3.42, 10.15, 3.4, 2.0, '#ff5ad0'],
  ], { name: 'neon-halos', opacity: 0.5 });

  /* ---------- 루프탑 바닥 ---------- */
  const roofTex = canvasTex(256, 256, (c, w, h) => {
    c.fillStyle = '#11172e'; c.fillRect(0, 0, w, h);
    c.strokeStyle = 'rgba(120,150,220,0.12)'; c.lineWidth = 2;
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
  roof.position.set(0, -0.02, 4);
  roof.receiveShadow = true;
  roof.name = 'neon-roof';
  g.add(roof);

  /* ---------- 코트 매트 — 다크 인디고 코트 + 네온 그리드 ---------- */
  const matW = COURT.MAT.x * 2, matL = COURT.MAT.z * 2;
  const matTex = canvasTex(512, 1024, (c, w, h) => {
    const grd = c.createLinearGradient(0, 0, w, h);
    grd.addColorStop(0, '#1b2a55'); grd.addColorStop(0.5, '#162247'); grd.addColorStop(1, '#101a3a');
    c.fillStyle = grd; c.fillRect(0, 0, w, h);
    // 네온 코트 내부: 중앙 은은한 보랏빛 하이라이트
    c.save(); c.translate(w / 2, h / 2); c.scale(0.72, 1);
    const rg = c.createRadialGradient(0, 0, 10, 0, 0, h * 0.34);
    rg.addColorStop(0, 'rgba(120,90,255,0.22)'); rg.addColorStop(0.6, 'rgba(80,60,200,0.08)'); rg.addColorStop(1, 'rgba(0,0,0,0)');
    c.fillStyle = rg; c.fillRect(-w, -h, w * 2, h * 2); c.restore();
    // 그리드(6.1×13.4 코트 영역에 1m 격자)
    c.strokeStyle = 'rgba(110,200,255,0.10)'; c.lineWidth = 1.4;
    for (let i = 1; i < 13; i++) { c.beginPath(); c.moveTo(0, (h / 13.4) * i); c.lineTo(w, (h / 13.4) * i); c.stroke(); }
    for (let i = 1; i < 6; i++) { c.beginPath(); c.moveTo((w / 6.1) * i, 0); c.lineTo((w / 6.1) * i, h); c.stroke(); }
    noiseFill(c, w, h, 8);
    // v1.28.67 — 반코트 중앙 엠블럼 데칼(나이트 네온 · 시안 저알파)
    paintCourtDecal(c, w * 0.5, h * 0.5 - 247, 91, '#8fe9ff', 0.17);
    paintCourtDecal(c, w * 0.5, h * 0.5 + 247, 91, '#8fe9ff', 0.17);
    // 매트 테두리 네온 라인(시안 + 마젠타)
    const fx0 = (matW / 2 - COURT.DX - 0.1) / matW * w, fx1 = w - fx0;
    const fz0 = (matL / 2 - COURT.HALF_L - 0.1) / matL * h, fz1 = h - fz0;
    c.strokeStyle = 'rgba(95,230,255,0.85)'; c.lineWidth = 5; c.strokeRect(fx0, fz0, fx1 - fx0, fz1 - fz0);
    c.strokeStyle = 'rgba(255,90,208,0.55)'; c.lineWidth = 2; c.strokeRect(fx0 + 9, fz0 + 9, fx1 - fx0 - 18, fz1 - fz0 - 18);
  });
  const mat = new THREE.Mesh(
    new THREE.PlaneGeometry(matW, matL),
    new THREE.MeshStandardMaterial({ map: matTex, color: 0xb9c8ff, roughness: 0.42, metalness: 0.16, envMapIntensity: 1.15 })
  );
  mat.rotation.x = -Math.PI / 2;
  mat.position.y = 0.004;
  mat.receiveShadow = true;
  mat.name = 'neon-mat';
  g.add(mat);
  /* v1.28.76 — 나이트 네온 매트에도 반사 광택(sheen) 레이어 1장(네온 블루 틴트) */
  const neonSheen = addSheenPlane(g, matW, matL, 0.006, 'neon-sheen');
  neonSheen.material.opacity = 0.30;
  neonSheen.material.color.setHex(0x8fb8ff);
  const lineMat = new THREE.MeshStandardMaterial({
    color: 0xd8f6ff, roughness: 0.3, metalness: 0, emissive: 0x6fe6ff, emissiveIntensity: 1.15, toneMapped: false,
    polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
  });
  buildCourtLines(g, lineMat, 0.012);
  const net = buildProNet(g, {
    post: 0x1b2438, trim: 0x9feaff, trimGlow: 0x4fe0ff, trimGlowI: 0.85,
    tapeTop: '#ffffff', tapeMid: '#e6fbff', tapeLow: '#b8f0ff', tapeEdge: '#5fc8e8',
    tapeWeave: 'rgba(70,140,170,0.35)', tapeShine: 'rgba(255,255,255,0.85)', tapeShade: 'rgba(30,110,150,0.55)',
    tapeEmissive: 0x8fe8ff, tapeGlow: 0.72,
    netDark: 'rgba(10,30,60,0.62)', netLight: 'rgba(170,240,255,0.96)', netKnot: 'rgba(235,252,255,0.98)', netShadow: 'rgba(4,10,26,0.66)',
    netEmissive: 0x7fd8ff, netGlowI: 0.55,
    band: 0xdff6ff, bandGlow: 0x7fe6ff, bandGlowI: 0.7,
    shadowCol: 0x030616, shadowOp: 0.4,
    cordCol: 0xc8f4ff, wireCol: 0xa8e8ff,
  });

  /* ---------- 네온 관중 실루엣 + 응원봉 스트립 (24×3m · z 10.6) ---------- */
  const crowdTex = canvasTex(2048, 256, paintNeonCrowd);
  crowdTex.anisotropy = Math.min(8, _anisoCap);
  const crowd = new THREE.Mesh(
    new THREE.PlaneGeometry(24, 3.0),
    new THREE.MeshBasicMaterial({ map: crowdTex, transparent: true, alphaTest: 0.3, side: THREE.DoubleSide, fog: false, toneMapped: false })
  );
  crowd.position.set(0, 1.5, 10.6);
  crowd.rotation.y = Math.PI;
  crowd.name = 'neon-crowd';
  g.add(crowd);

  /* ---------- 네온 리본 LED 보드 (시안·마젠타·라임 발광 · 14m × 0.72m · z 10.25 · y 3.42) ---------- */
  const ribbonTex = canvasTex(2048, 128, (c, w, h) => {
    c.fillStyle = '#060a1e'; c.fillRect(0, 0, w, h);
    // LED 도트 매트릭스
    c.fillStyle = 'rgba(120,150,230,0.10)';
    for (let y = 2; y < h; y += 4) for (let x = 2; x < w; x += 4) c.fillRect(x, y, 1.4, 1.4);
    c.textBaseline = 'middle'; c.textAlign = 'left';
    const msg = [
      ['COURT SMASH', '900 74px "Apple SD Gothic Neo", "Noto Sans KR", Arial, sans-serif', '#5fe6ff', 'rgba(95,230,255,0.95)'],
      ['◆', '900 46px Arial, sans-serif', '#ff5ad0', 'rgba(255,90,208,0.95)'],
      ['NIGHT COURT', '900 66px "Apple SD Gothic Neo", "Noto Sans KR", Arial, sans-serif', '#c6ff5e', 'rgba(198,255,94,0.95)'],
      ['◆', '900 46px Arial, sans-serif', '#ff5ad0', 'rgba(255,90,208,0.95)'],
    ];
    let x = 10, k = 0;
    while (x < w) {
      const it = msg[k % msg.length];
      c.font = it[1]; c.fillStyle = it[2]; c.shadowColor = it[3]; c.shadowBlur = 16;
      c.fillText(it[0], x, h / 2 + 2);
      c.shadowBlur = 0;
      x += c.measureText(it[0]).width + 34;
      k++;
    }
    // 스캔라인 + 위아래 네온 보더
    c.fillStyle = 'rgba(0,0,0,0.26)';
    for (let y = 0; y < h; y += 4) c.fillRect(0, y, w, 1.5);
    c.fillStyle = '#ff5ad0'; c.fillRect(0, 0, w, 4);
    c.fillStyle = '#5fe6ff'; c.fillRect(0, h - 4, w, 4);
  });
  const ribbon = new THREE.Mesh(
    new THREE.PlaneGeometry(14, 0.72),
    new THREE.MeshBasicMaterial({ map: ribbonTex, toneMapped: false, fog: false, side: THREE.DoubleSide })
  );
  ribbon.position.set(-0.3, 3.42, 10.25);
  ribbon.rotation.y = Math.PI;
  ribbon.name = 'neon-ribbon';
  g.add(ribbon);
  // 리본 받침 프레임(상·하 바)
  const frameMat = new THREE.MeshStandardMaterial({ color: 0x151a34, roughness: 0.5, metalness: 0.5 });
  const rBarT = new THREE.Mesh(new THREE.BoxGeometry(14.3, 0.06, 0.14), frameMat);
  rBarT.position.set(-0.3, 3.8, 10.25);
  const rBarB = new THREE.Mesh(new THREE.BoxGeometry(14.3, 0.06, 0.14), frameMat);
  rBarB.position.set(-0.3, 3.04, 10.25);
  g.add(rBarT, rBarB);

  /* ---------- 루프탑 난간(파라펫) + 네온 상단 라인 ---------- */
  const parapetMat = new THREE.MeshStandardMaterial({ color: 0x18233c, roughness: 0.82, metalness: 0.12 });
  const paraTopA = new THREE.MeshBasicMaterial({ color: 0x4fe0ff, toneMapped: false });
  const paraTopB = new THREE.MeshBasicMaterial({ color: 0xff4fd8, toneMapped: false });
  [[0, 12.85, 26.6, 0, paraTopA], [-12.9, 6.4, 13.4, Math.PI / 2, paraTopB], [12.9, 6.4, 13.4, Math.PI / 2, paraTopB]].forEach(([x, z, wd, ry, tm]) => {
    const wall = new THREE.Mesh(new THREE.BoxGeometry(wd, 1.15, 0.28), parapetMat);
    wall.position.set(x, 0.57, z);
    wall.rotation.y = ry;
    g.add(wall);
    const top = new THREE.Mesh(new THREE.BoxGeometry(wd, 0.045, 0.09), tm);
    top.position.set(x, 1.16, z);
    top.rotation.y = ry;
    g.add(top);
  });

  /* ---------- 코트를 감싸는 네온 스트립 (시안·마젠타·라임) — 인스턴스 1콜 ---------- */
  const neonGeo = new THREE.BoxGeometry(1, 1, 1);
  const stripDefs = [
    [0x4fe0ff, [[(COURT.MAT.x + 0.26), 0.03, 0, 0.07, 0.05, COURT.MAT.z * 2], [-(COURT.MAT.x + 0.26), 0.03, 0, 0.07, 0.05, COURT.MAT.z * 2],
      [0, 0.03, (COURT.MAT.z + 0.26), COURT.MAT.x * 2, 0.05, 0.07], [0, 0.03, -(COURT.MAT.z + 0.26), COURT.MAT.x * 2, 0.05, 0.07]]],
    [0xff4fd8, [[6.3, 0.05, 0, 0.1, 0.04, 13.9], [-6.3, 0.05, 0, 0.1, 0.04, 13.9], [4.5, 0.05, 0, 0.06, 0.03, 13.4], [-4.5, 0.05, 0, 0.06, 0.03, 13.4]]],
    [0xc6ff5e, [[8.8, 0.05, 0, 0.07, 0.03, 13.4], [-8.8, 0.05, 0, 0.07, 0.03, 13.4], [11.0, 0.05, 0, 0.07, 0.03, 13.4], [-11.0, 0.05, 0, 0.07, 0.03, 13.4]]],
  ];
  const stripCount = stripDefs.reduce((a, d) => a + d[1].length, 0);
  const nm4 = new THREE.Matrix4(), nq = new THREE.Quaternion(), nv = new THREE.Vector3(), ns = new THREE.Vector3(), nc = new THREE.Color();
  const stripsGroup = new THREE.Group();
  stripsGroup.name = 'neon-strips';
  stripDefs.forEach(([hex, list]) => {
    const sm = new THREE.InstancedMesh(neonGeo, new THREE.MeshBasicMaterial({ color: hex, toneMapped: false }), list.length);
    list.forEach(([x, y, z, sx, sy, sz], i) => {
      nv.set(x, y, z); ns.set(sx, sy, sz); nq.identity(); nm4.compose(nv, nq, ns);
      sm.setMatrixAt(i, nm4);
    });
    sm.instanceMatrix.needsUpdate = true;
    sm.frustumCulled = false;
    stripsGroup.add(sm);
  });
  g.add(stripsGroup);

  /* ---------- 3D 조명 타워 2기 (3인칭 프레임 좌우 가장자리 · floodlight 글로우) ---------- */
  const towerMat = new THREE.MeshStandardMaterial({ color: 0x1d2740, metalness: 0.4, roughness: 0.5 });
  const towerGeo = new THREE.CylinderGeometry(0.065, 0.10, 7.4, 8);
  towerGeo.translate(0, 3.7, 0);
  const towerDefs = [[5.25, 12.25], [-5.95, 12.15]];
  const towers = new THREE.InstancedMesh(towerGeo, towerMat, towerDefs.length);
  towerDefs.forEach(([x, z], i) => { nq.identity(); nv.set(x, 0, z); ns.set(1, 1, 1); nm4.compose(nv, nq, ns); towers.setMatrixAt(i, nm4); });
  towers.instanceMatrix.needsUpdate = true;
  towers.frustumCulled = false;
  towers.name = 'neon-towers';
  g.add(towers);
  const floodTex = canvasTex(128, 128, (c, w, h) => {
    const rg = c.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    rg.addColorStop(0, 'rgba(255,255,255,0.96)'); rg.addColorStop(0.28, 'rgba(200,232,255,0.5)'); rg.addColorStop(1, 'rgba(140,200,255,0)');
    c.fillStyle = rg; c.fillRect(0, 0, w, h);
  });
  const floodMat = new THREE.SpriteMaterial({ map: floodTex, transparent: true, opacity: 0.8, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
  towerDefs.forEach(([x, z]) => {
    const bar = new THREE.Mesh(new THREE.BoxGeometry(0.44, 0.15, 0.12), new THREE.MeshBasicMaterial({ color: 0xe6f8ff, toneMapped: false }));
    bar.position.set(x, 7.42, z);
    g.add(bar);
    const fl = new THREE.Sprite(floodMat.clone());
    fl.scale.set(4.6, 4.6, 1);
    fl.position.set(x, 7.5, z + 0.05);
    g.add(fl);
  });

  /* ---------- 코트를 밝히는 네온 포인트 라이트 (그룹이 보일 때만 계산) ---------- */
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
      c.fillStyle = 'rgba(255,79,216,0.35)'; c.fillRect(0, h * 0.58, w, 2);
      c.fillStyle = 'rgba(79,224,255,0.3)'; c.fillRect(0, h * 0.66, w, 2);
    });
    const pmrem = new THREE.PMREMGenerator(env.renderer);
    env.tex = pmrem.fromEquirectangular(eq).texture;
    eq.dispose(); pmrem.dispose();
    return env.tex;
  };

  return {
    group: g, env: () => env.tex, ensureEnv, _env: env,
    net,
    look: () => ({
      backdrop: { name: backdrop.name, w: 26.6, h: 13.3, z: 13.2, tex: [backdropTex.image.width, backdropTex.image.height] },
      sky: { name: sky.name, tex: [domeTex.image.width, domeTex.image.height] },
      crowd: { name: crowd.name, w: 24, h: 3.0, z: 10.6, tex: [crowdTex.image.width, crowdTex.image.height], sticks: (crowdTex.image.getContext('2d') || {}).__neonSticks || 0 },
      ribbon: { name: ribbon.name, w: 14, h: 0.72, z: 10.25, tex: [ribbonTex.image.width, ribbonTex.image.height] },
      towers: { name: towers.name, count: towers.count, lights: 2 },
      strips: { count: stripCount, colors: ['#4fe0ff', '#ff4fd8', '#c6ff5e'] },
      net: { tex: [net.netTex.image.width, net.netTex.image.height], tapeMap: !!net.tapeMesh.material.map, tapeH: 0.078, cell: 8 },
      mat: { tex: [matTex.image.width, matTex.image.height], w: matW, l: matL },
      /* v1.28.78 — 도시 야경 밀도 · 가짜 네온 글로우 · 네트 PBR */
      city: { buildings: city.count, antennas: city.antennasCount, beacons: city.antennasCount, winTex: city.winSize, side: city.sideN, instanced: !!(city.buildings.isInstancedMesh && city.antennas.isInstancedMesh), drawCalls: 3 },
      halos: { count: halos.count, additive: halos.additive, size: halos.size, drawCalls: 1 },
      pbr: { net: { rough: !!net.netMesh.material.roughnessMap, bump: !!net.netMesh.material.bumpMap, size: net.netPbr.size } },
    }),
  };
}

/* ============================================================
 *  v1.28.76 — 🌇 선셋 루프탑 (sunset) · 🌸 스프링 블로섬 (blossom) — 새 코트 아레나 2종 (3 → 5종)
 *   · 선셋 루프탑: 2048px 노을 하늘 그라데이션 + 도시 스카이라인(창문 불빛) + 웜 오렌지/딥틸 코트
 *                  + 바닥 석양 반사 광택(sheen) + 루프탑 난간·스트링 라이트 + 네트 출렁
 *   · 스프링 블로섬: 맑은 봄 하늘 + 벚꽃 나무 실루엣(배경 + 3D) + 꽃잎 미세 파티클(저부하 36장 인스턴스 1콜)
 *                  + 산뜻한 세이지/크림 코트 + 네트 출렁
 *   · 접지 그림자는 체육관과 같은 공용 contacts(root) 인스턴스를 그대로 씁니다.
 * ============================================================ */

/* ---------- 🌇 선셋 루프탑: 하늘 돔 (2048×1024 노을 그라데이션) ---------- */
function paintSunsetSky(g, w, h) {
  const grd = g.createLinearGradient(0, 0, 0, h);
  grd.addColorStop(0.00, '#160f3a');
  grd.addColorStop(0.24, '#3b1f5e');
  grd.addColorStop(0.42, '#8a3263');
  grd.addColorStop(0.52, '#e2613f');
  grd.addColorStop(0.60, '#ff9a45');
  grd.addColorStop(0.68, '#ffc861');
  grd.addColorStop(0.80, '#ffb46a');
  grd.addColorStop(1.00, '#3a2350');
  g.fillStyle = grd; g.fillRect(0, 0, w, h);
  const sx = w * 0.5, sy = h * 0.62;
  const rg = g.createRadialGradient(sx, sy, 10, sx, sy, w * 0.34);
  rg.addColorStop(0, 'rgba(255,246,206,0.95)'); rg.addColorStop(0.18, 'rgba(255,196,100,0.60)');
  rg.addColorStop(0.5, 'rgba(255,120,70,0.22)'); rg.addColorStop(1, 'rgba(255,100,70,0)');
  g.fillStyle = rg; g.fillRect(0, 0, w, h);
  g.fillStyle = '#fff4cc'; g.beginPath(); g.arc(sx, sy, w * 0.036, 0, TAU); g.fill();
  let sd = 660741;
  const rnd = () => { sd = (sd * 1664525 + 1013904223) >>> 0; return sd / 4294967296; };
  for (let i = 0; i < 90; i++) {
    const cx = rnd() * w, cy = h * (0.30 + rnd() * 0.30), r = 30 + rnd() * 110;
    const cg = g.createRadialGradient(cx, cy, 0, cx, cy, r);
    cg.addColorStop(0, 'rgba(255,170,110,0.28)'); cg.addColorStop(1, 'rgba(255,150,100,0)');
    g.fillStyle = cg; g.beginPath(); g.ellipse(cx, cy, r * 2.8, r * 0.36, 0, 0, TAU); g.fill();
  }
  for (let i = 0; i < 60; i++) {
    g.fillStyle = 'rgba(255,240,220,' + (0.25 + rnd() * 0.5).toFixed(2) + ')';
    g.beginPath(); g.arc(rnd() * w, rnd() * h * 0.2, 1.2, 0, TAU); g.fill();
  }
  g.__sunsetSkyStops = 8;
}

/* ---------- 🌇 선셋 루프탑: 파 엔드 도시 스카이라인 배경 (2048×1024 · 26.6×13.3m) ---------- */
function paintSunsetScape(g, w, h) {
  const WW = 26.6, PXM = w / WW;
  const X = (x) => (WW / 2 - x) * PXM;
  const Y = (y) => h - y * PXM;
  let seed = 20261274;
  const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  const R = (a, b) => a + rnd() * (b - a);
  /* 노을 하늘 */
  const sky = g.createLinearGradient(0, 0, 0, Y(0));
  sky.addColorStop(0.00, '#1a1442');
  sky.addColorStop(0.26, '#3a1e5c');
  sky.addColorStop(0.46, '#7c2e63');
  sky.addColorStop(0.62, '#d4523f');
  sky.addColorStop(0.76, '#ff8a3a');
  sky.addColorStop(0.90, '#ffc45e');
  sky.addColorStop(1.00, '#ffe39a');
  g.fillStyle = sky; g.fillRect(0, 0, w, h);
  /* 지는 해 + 광휘 */
  const sx = X(-2.2), sy = Y(2.4);
  const glow = g.createRadialGradient(sx, sy, 6, sx, sy, 560);
  glow.addColorStop(0, 'rgba(255,242,190,0.98)');
  glow.addColorStop(0.16, 'rgba(255,205,110,0.82)');
  glow.addColorStop(0.42, 'rgba(255,130,60,0.40)');
  glow.addColorStop(1, 'rgba(255,90,60,0)');
  g.fillStyle = glow; g.fillRect(0, 0, w, h);
  g.fillStyle = '#fff3c8'; g.beginPath(); g.arc(sx, sy, 88, 0, TAU); g.fill();
  /* 구름 띠 */
  for (let i = 0; i < 46; i++) {
    const cx = R(0, w), cy = R(h * 0.16, h * 0.60), r = R(30, 120);
    const cg = g.createRadialGradient(cx, cy, 0, cx, cy, r);
    const warm = cy > h * 0.42;
    cg.addColorStop(0, warm ? 'rgba(255,180,110,0.34)' : 'rgba(190,120,200,0.26)');
    cg.addColorStop(1, 'rgba(255,160,100,0)');
    g.fillStyle = cg; g.beginPath(); g.ellipse(cx, cy, r * 2.6, r * 0.42, 0, 0, TAU); g.fill();
  }
  /* 먼 스카이라인 (보랏빛 안개) */
  let bx = -10;
  while (bx < WW + 10) {
    const bw = R(0.5, 1.5), bh = R(1.4, 4.6);
    g.fillStyle = 'rgba(46,26,72,0.78)';
    g.fillRect(X(bx), Y(bh), bw * PXM + 1, bh * PXM);
    bx += bw * 0.86;
  }
  /* 가까운 스카이라인 + 창문 불빛 */
  let wx = -12, win = 0, towers = 0;
  while (wx < WW + 12) {
    const bw = R(0.7, 1.9), bh = R(0.9, 3.6);
    towers++;
    g.fillStyle = '#1c1230'; g.fillRect(X(wx), Y(bh), bw * PXM + 1, (bh + 0.4) * PXM + 2);
    if (rnd() < 0.4) g.fillRect(X(wx + bw * 0.5) - 3, Y(bh + 0.7), 6, 0.7 * PXM);
    for (let yy = 0.25; yy < bh - 0.2; yy += 0.30) {
      for (let xx = 0.12; xx < bw - 0.14; xx += 0.22) {
        if (rnd() < 0.46) {
          g.fillStyle = rnd() < 0.72 ? 'rgba(255,206,110,0.92)' : 'rgba(255,238,190,0.92)';
          g.fillRect(X(wx + xx), Y(yy), 0.10 * PXM, 0.13 * PXM);
          win++;
        }
      }
    }
    wx += bw * 0.92;
  }
  /* 전경 루프탑 난간 실루엣 */
  g.fillStyle = '#150e26'; g.fillRect(0, Y(0.95), w, 0.95 * PXM + 4);
  g.fillStyle = 'rgba(255,170,90,0.55)'; g.fillRect(0, Y(0.95), w, 3);
  g.__sunsetWin = win; g.__sunsetTowers = towers;
  return win;
}

/* ---------- 🌇 선셋 루프탑: 관중 실루엣 스트립 (2048×256 · 24×3m · 투명) ---------- */
function paintSunsetCrowd(g, w, h) {
  const WW = 24.0, PXM = w / WW;
  const X = (x) => (WW / 2 - x) * PXM;
  const Y = (y) => h - y * PXM;
  g.clearRect(0, 0, w, h);
  let seed = 660742;
  const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  const R = (a, b) => a + rnd() * (b - a);
  const RIM = ['rgba(255,176,96,0.92)', 'rgba(255,214,130,0.92)', 'rgba(255,120,120,0.82)'];
  let phones = 0;
  const person = (x, s) => {
    const px = X(x);
    const shY = Y(1.40 * s), hipY = Y(0.5 * s);
    const bW = 0.42 * s * PXM, headR = 0.108 * s * PXM, headY = Y(1.55 * s);
    const body = rnd() < 0.5 ? '#221434' : '#2c1a3c';
    if (rnd() < 0.42) {
      const dir = rnd() < 0.5 ? -1 : 1;
      const raise = R(0.25, 0.55) * s * PXM;
      const handX = px + dir * bW * R(0.5, 0.86), handY = shY - raise;
      g.strokeStyle = '#26163a'; g.lineWidth = 0.09 * s * PXM; g.lineCap = 'round';
      g.beginPath(); g.moveTo(px + dir * bW * 0.42, shY + 4); g.quadraticCurveTo(px + dir * bW * 0.8, shY - raise * 0.55, handX, handY); g.stroke();
    }
    g.fillStyle = body; rrPath(g, px - bW / 2, shY, bW, hipY - shY, bW * 0.34); g.fill();
    const rim = RIM[Math.floor(rnd() * RIM.length)];
    g.strokeStyle = rim; g.lineWidth = 2.0; g.globalAlpha = 0.7;
    g.beginPath(); g.moveTo(px - bW * 0.46, shY + 6); g.quadraticCurveTo(px - bW * 0.5, shY, px - bW * 0.2, shY - 1); g.stroke();
    g.beginPath(); g.moveTo(px + bW * 0.46, shY + 6); g.quadraticCurveTo(px + bW * 0.5, shY, px + bW * 0.2, shY - 1); g.stroke();
    g.globalAlpha = 1;
    g.fillStyle = '#1d1230'; g.beginPath(); g.arc(px, headY, headR, 0, TAU); g.fill();
    g.strokeStyle = rim; g.globalAlpha = 0.75; g.lineWidth = 1.6;
    g.beginPath(); g.arc(px, headY, headR, Math.PI * 1.05, Math.PI * 1.95); g.stroke();
    g.globalAlpha = 1;
    if (rnd() < 0.16) {
      const fx = px + R(-0.2, 0.2) * PXM, fy = headY - R(0.2, 0.45) * PXM;
      g.save(); g.shadowColor = '#ffffff'; g.shadowBlur = 12; g.fillStyle = 'rgba(255,250,230,0.95)';
      g.beginPath(); g.arc(fx, fy, 3.2, 0, TAU); g.fill(); g.restore();
      phones++;
    }
  };
  const slots = [];
  for (let x = -11.75; x <= 11.75; x += 0.34) slots.push(x);
  slots.forEach((x) => { const cx = x + R(-0.06, 0.06); if (rnd() > 0.68) return; person(cx + R(-0.1, 0.1), R(0.92, 1.0)); });
  slots.forEach((x) => { const cx = x + R(-0.07, 0.07); const near = Math.abs(cx + 0.3) < 9.2; if (rnd() > (near ? 0.88 : 0.6)) return; person(cx, R(0.97, 1.12)); });
  g.__sunsetPhones = phones;
  return phones;
}

/* ---------- 🌇 선셋 루프탑 코트 빌더 ---------- */
function buildSunsetCourt(scene, root) {
  const g = new THREE.Group();
  g.name = 'skin-sunset';
  g.visible = false;
  root.add(g);

  /* 하늘 돔 (2048×1024) */
  const domeTex = canvasTex(2048, 1024, paintSunsetSky);
  const sky = new THREE.Mesh(
    new THREE.SphereGeometry(74, 24, 16),
    new THREE.MeshBasicMaterial({ map: domeTex, side: THREE.BackSide, fog: false, toneMapped: false })
  );
  sky.position.y = -4;
  sky.name = 'sunset-sky';
  g.add(sky);

  /* 파 엔드 도시 스카이라인 배경 (26.6×13.3m · z 13.2 · 2048×1024) */
  const backdropTex = canvasTex(2048, 1024, paintSunsetScape);
  backdropTex.anisotropy = Math.min(8, _anisoCap);
  const backdrop = new THREE.Mesh(
    new THREE.PlaneGeometry(26.6, 13.3),
    new THREE.MeshBasicMaterial({ map: backdropTex, toneMapped: false, fog: false })
  );
  backdrop.position.set(0, 6.65, 13.2);
  backdrop.rotation.y = Math.PI;
  backdrop.name = 'sunset-backdrop';
  g.add(backdrop);

  /* v1.28.78 — 프로시저럴 도시 야경 밀도 + 가짜 노을 글로우 할로 */
  const city = buildCityDensity(g, { seed: 78032, z: 12.8, name: 'sunset-city', palette: ['#ffd98a', '#ffb56b', '#ffe9b0', '#ff8a5a', '#8fb8ff'], wall: '#241436', antenna: 0xffd0a0, beacon: 0xff5a4d, tint: 0xffd8b8 });
  const halos = addGlowHalos(g, [
    [-10, 5.2, 12.4, 5.2, 3.4, '#ffb070'], [9.5, 5.0, 12.4, 4.6, 3.0, '#ffd58a'], [0, 2.6, 12.5, 5.0, 2.2, '#ff8a5a'],
  ], { name: 'sunset-halos', opacity: 0.42 });

  /* 루프탑 바닥 (따뜻한 테라코타 콘크리트) */
  const roofTex = canvasTex(256, 256, (c, w, h) => {
    c.fillStyle = '#6a4640'; c.fillRect(0, 0, w, h);
    c.strokeStyle = 'rgba(255,190,140,0.10)'; c.lineWidth = 2;
    for (let i = 0; i <= 4; i++) {
      c.beginPath(); c.moveTo((i * w) / 4, 0); c.lineTo((i * w) / 4, h); c.stroke();
      c.beginPath(); c.moveTo(0, (i * h) / 4); c.lineTo(w, (i * h) / 4); c.stroke();
    }
    noiseFill(c, w, h, 12);
  }, { repeat: [10, 10] });
  const roof = new THREE.Mesh(
    new THREE.PlaneGeometry(60, 60),
    new THREE.MeshStandardMaterial({ map: roofTex, color: 0x9a6a5a, roughness: 0.86, metalness: 0.05 })
  );
  roof.rotation.x = -Math.PI / 2;
  roof.position.set(0, -0.02, 4);
  roof.receiveShadow = true;
  roof.name = 'sunset-roof';
  g.add(roof);

  /* 코트 매트 — 웜 오렌지 에이프런 + 딥틸 코트 + 석양 반사 하이라이트 */
  const matW = COURT.MAT.x * 2, matL = COURT.MAT.z * 2;
  const matTex = canvasTex(512, 1024, (c, w, h) => {
    const SX = w / matW, SZ = h / matL;
    c.fillStyle = '#c8642c'; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 1200; i++) {
      c.fillStyle = i % 3 ? 'rgba(255,190,130,0.32)' : 'rgba(120,50,20,0.22)';
      c.fillRect(Math.random() * w, Math.random() * h, 1.8, 1.8);
    }
    const fx0 = (matW / 2 - COURT.DX - 0.14) * SX, fx1 = w - fx0;
    const fz0 = (matL / 2 - COURT.HALF_L - 0.14) * SZ, fz1 = h - fz0;
    const fw = fx1 - fx0, fh = fz1 - fz0;
    const gx = c.createLinearGradient(fx0, fz0, fx1, fz1);
    gx.addColorStop(0, '#0b4a55'); gx.addColorStop(0.45, '#0d5a63'); gx.addColorStop(0.55, '#0f6469'); gx.addColorStop(1, '#0a414c');
    c.fillStyle = gx; c.fillRect(fx0, fz0, fw, fh);
    /* 석양 반사 — 위쪽(파 엔드)에서 번지는 따뜻한 오렌지 하이라이트 */
    c.save(); c.translate(w / 2, fz0 + fh * 0.34); c.scale(0.72, 1);
    const rg = c.createRadialGradient(0, 0, 10, 0, 0, fh * 0.40);
    rg.addColorStop(0, 'rgba(255,170,90,0.42)'); rg.addColorStop(0.5, 'rgba(255,130,70,0.16)'); rg.addColorStop(1, 'rgba(255,120,60,0)');
    c.fillStyle = rg; c.fillRect(-w, -h, w * 2, h * 2); c.restore();
    /* 가장자리 그늘 */
    for (const s of [0, w - 82]) {
      const eg = c.createLinearGradient(s, 0, s + 82, 0);
      if (s === 0) { eg.addColorStop(0, 'rgba(40,16,20,0.42)'); eg.addColorStop(1, 'rgba(40,16,20,0)'); }
      else { eg.addColorStop(0, 'rgba(40,16,20,0)'); eg.addColorStop(1, 'rgba(40,16,20,0.42)'); }
      c.fillStyle = eg; c.fillRect(s, fz0, 82, fh);
    }
    /* 매트 이음매 + 노이즈 */
    c.strokeStyle = 'rgba(0,0,0,0.14)'; c.lineWidth = 2;
    for (let i = 1; i < 10; i++) { c.beginPath(); c.moveTo(fx0, fz0 + (fh / 10) * i); c.lineTo(fx1, fz0 + (fh / 10) * i); c.stroke(); }
    noiseFill(c, w, h, 8);
    paintCourtDecal(c, w * 0.5, h * 0.5 - 247, 91, '#ffe2b0', 0.13);
    paintCourtDecal(c, w * 0.5, h * 0.5 + 247, 91, '#ffe2b0', 0.13);
    /* 필드 테두리: 딥 오렌지 + 골드 크림 트림 */
    c.strokeStyle = '#b3541e'; c.lineWidth = 10; c.strokeRect(fx0, fz0, fw, fh);
    c.strokeStyle = '#ffd08a'; c.lineWidth = 4; c.strokeRect(fx0 + 7, fz0 + 7, fw - 14, fh - 14);
  });
  const mat = new THREE.Mesh(
    new THREE.PlaneGeometry(matW, matL),
    new THREE.MeshStandardMaterial({ map: matTex, color: 0xffffff, roughness: 0.5, metalness: 0.05, envMapIntensity: 1.0 })
  );
  mat.rotation.x = -Math.PI / 2;
  mat.position.y = 0.004;
  mat.receiveShadow = true;
  mat.name = 'sunset-mat';
  g.add(mat);
  /* 바닥 석양 반사 광택(sheen) — 따뜻한 오렌지 틴트 */
  const sheen = addSheenPlane(g, matW, matL, 0.006, 'sunset-sheen');
  sheen.material.opacity = 0.30;
  sheen.material.color.setHex(0xffb26b);
  const lineMat = new THREE.MeshStandardMaterial({
    color: 0xfff3dc, roughness: 0.42, metalness: 0, emissive: 0xffd9a0, emissiveIntensity: 0.26,
    polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
  });
  buildCourtLines(g, lineMat, 0.012);
  const net = buildProNet(g, {
    post: 0x3a2a2e, trim: 0xffd9a0, trimGlow: 0xffb060, trimGlowI: 0.35,
    tapeTop: '#fff7e6', tapeMid: '#ffeccb', tapeLow: '#ffd8a0', tapeEdge: '#c98a4a',
    tapeEmissive: 0xffc070, tapeGlow: 0.3,
    netDark: 'rgba(30,14,22,0.55)', netLight: 'rgba(255,236,200,0.96)', netKnot: 'rgba(255,246,225,0.98)',
    netEmissive: 0xffb070, netGlowI: 0.26,
    band: 0xfff0d2, bandGlow: 0xffc070, bandGlowI: 0.3,
    shadowCol: 0x180810, shadowOp: 0.26,
    cordCol: 0xffe9c2, wireCol: 0xffd8a0,
  });

  /* 관중 실루엣 스트립 (24×3m · z 10.6) */
  const crowdTex = canvasTex(2048, 256, paintSunsetCrowd);
  crowdTex.anisotropy = Math.min(8, _anisoCap);
  const crowd = new THREE.Mesh(
    new THREE.PlaneGeometry(24, 3.0),
    new THREE.MeshBasicMaterial({ map: crowdTex, transparent: true, alphaTest: 0.35, side: THREE.DoubleSide, fog: false, toneMapped: false })
  );
  crowd.position.set(0, 1.5, 10.6);
  crowd.rotation.y = Math.PI;
  crowd.name = 'sunset-crowd';
  g.add(crowd);

  /* 루프탑 난간(파라펫) + 상단 석양 라인 — 인스턴스 1콜 */
  const railMat = new THREE.MeshStandardMaterial({ color: 0x35242c, roughness: 0.72, metalness: 0.25 });
  const railDefs = [
    [0, 0.50, 12.85, 26.6, 1.0, 0.26], [-12.9, 0.50, 6.4, 0.26, 1.0, 13.4], [12.9, 0.50, 6.4, 0.26, 1.0, 13.4],
    [0, 1.02, 12.85, 26.6, 0.07, 0.32], [-12.9, 1.02, 6.4, 0.32, 0.07, 13.4], [12.9, 1.02, 6.4, 0.32, 0.07, 13.4],
  ];
  const rails = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), railMat, railDefs.length);
  {
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), s = new THREE.Vector3();
    railDefs.forEach(([x, y, z, sx, sy, sz], i) => { v.set(x, y, z); s.set(sx, sy, sz); q.identity(); m4.compose(v, q, s); rails.setMatrixAt(i, m4); });
    rails.instanceMatrix.needsUpdate = true; rails.frustumCulled = false; rails.name = 'sunset-rails'; g.add(rails);
  }
  /* 난간 상단 따뜻한 석양 라인 — 인스턴스 1콜 */
  const trimDefs = [[0, 1.08, 12.85, 26.6, 0.045, 0.09], [-12.9, 1.08, 6.4, 0.09, 0.045, 13.4], [12.9, 1.08, 6.4, 0.09, 0.045, 13.4]];
  const trims = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: 0xffb066, toneMapped: false }), trimDefs.length);
  {
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), s = new THREE.Vector3();
    trimDefs.forEach(([x, y, z, sx, sy, sz], i) => { v.set(x, y, z); s.set(sx, sy, sz); q.identity(); m4.compose(v, q, s); trims.setMatrixAt(i, m4); });
    trims.instanceMatrix.needsUpdate = true; trims.frustumCulled = false; trims.name = 'sunset-trims'; g.add(trims);
  }
  /* 루프탑 스트링 라이트 — 전구 36개 인스턴스 1콜 */
  const BULB_N = 36;
  const bulbs = new THREE.InstancedMesh(new THREE.SphereGeometry(0.055, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffd88a, toneMapped: false }), BULB_N);
  {
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), s = new THREE.Vector3(1, 1, 1);
    for (let i = 0; i < BULB_N; i++) {
      const u = i / (BULB_N - 1);
      const x = -11.6 + u * 23.2;
      const sag = Math.sin(u * Math.PI) * 0.35 + Math.sin(u * Math.PI * 3) * 0.08;
      v.set(x, 3.05 - sag, 11.1); q.identity(); m4.compose(v, q, s); bulbs.setMatrixAt(i, m4);
    }
    bulbs.instanceMatrix.needsUpdate = true; bulbs.frustumCulled = false; bulbs.name = 'sunset-bulbs'; g.add(bulbs);
  }

  /* 저녁 햇살 보조광 */
  const sunLight = new THREE.DirectionalLight(0xffb070, 0.5);
  sunLight.position.set(-14, 8, 28);
  g.add(sunLight);

  const env = { tex: null, renderer: null };
  const ensureEnv = () => {
    if (env.tex || !env.renderer) return env.tex;
    const eq = canvasTex(256, 128, (c, w, h) => {
      const grd = c.createLinearGradient(0, 0, 0, h);
      grd.addColorStop(0, '#22164a');
      grd.addColorStop(0.42, '#7a2e62');
      grd.addColorStop(0.56, '#ff8a3a');
      grd.addColorStop(0.64, '#ffc45e');
      grd.addColorStop(0.74, '#1a5a63');
      grd.addColorStop(1, '#2a2030');
      c.fillStyle = grd; c.fillRect(0, 0, w, h);
      c.fillStyle = 'rgba(255,236,180,0.55)'; c.fillRect(0, h * 0.54, w, 3);
    });
    const pmrem = new THREE.PMREMGenerator(env.renderer);
    env.tex = pmrem.fromEquirectangular(eq).texture;
    eq.dispose(); pmrem.dispose();
    return env.tex;
  };

  return {
    group: g, env: () => env.tex, ensureEnv, _env: env, net,
    look: () => ({
      backdrop: { name: backdrop.name, w: 26.6, h: 13.3, z: 13.2, tex: [backdropTex.image.width, backdropTex.image.height],
        windows: (backdropTex.image.getContext('2d') || {}).__sunsetWin | 0, towers: (backdropTex.image.getContext('2d') || {}).__sunsetTowers | 0 },
      sky: { name: sky.name, tex: [domeTex.image.width, domeTex.image.height], stops: (domeTex.image.getContext('2d') || {}).__sunsetSkyStops | 0 },
      crowd: { name: crowd.name, w: 24, h: 3.0, z: 10.6, tex: [crowdTex.image.width, crowdTex.image.height], phones: (crowdTex.image.getContext('2d') || {}).__sunsetPhones | 0 },
      rails: { name: rails.name, instances: rails.count, trim: trims.name },
      bulbs: { name: bulbs.name, instances: bulbs.count },
      sheen: { name: sheen.name, mat: +sheen.material.opacity.toFixed(2), color: '#' + sheen.material.color.getHexString() },
      /* v1.28.78 — 도시 야경 밀도 · 가짜 노을 글로우 · 네트 PBR */
      city: { buildings: city.count, antennas: city.antennasCount, beacons: city.antennasCount, winTex: city.winSize, side: city.sideN, instanced: !!(city.buildings.isInstancedMesh && city.antennas.isInstancedMesh), drawCalls: 3 },
      halos: { count: halos.count, additive: halos.additive, size: halos.size, drawCalls: 1 },
      pbr: { net: { rough: !!net.netMesh.material.roughnessMap, bump: !!net.netMesh.material.bumpMap, size: net.netPbr.size } },
      net: { tex: [net.netTex.image.width, net.netTex.image.height], tapeMap: !!net.tapeMesh.material.map, tapeH: 0.078, cell: 8 },
      mat: { tex: [matTex.image.width, matTex.image.height], w: matW, l: matL },
    }),
  };
}

/* ============================================================
 *  v1.29.27 — 🌌 다크 아레나 (dark) — 프로 대회 조명 코트 (신규 6번째 코트 · 무료 기본 선택)
 *   · 천장·관중석은 짙은 네이비/차콜로 낮추고 코트 매트(블루 에이프런 + 그린 코트) 위만
 *     핀조명처럼 쨍하게 대비를 살립니다. (Shadow Map 추가 0 · 새 Light 0 — 기존 hemi/key/rim 톤만 교체)
 *   · 테두리 LED 보드 `COURT SMASH OPEN · SEOUL` + 또렷한 흰 코트 라인 + 반투명 라이트콘 2개(가산 1콜)
 *   · 관중석 배경 1장(2048×1024) + 어두운 하늘 돔 1장(1024×512) — 가볍게
 * ============================================================ */
function paintDarkArenaSky(g, w, h) {
  const grd = g.createLinearGradient(0, 0, 0, h);
  grd.addColorStop(0.00, '#04060d');
  grd.addColorStop(0.45, '#070b18');
  grd.addColorStop(0.72, '#0a1226');
  grd.addColorStop(1.00, '#05070f');
  g.fillStyle = grd; g.fillRect(0, 0, w, h);
  let sd = 260102;
  const rnd = () => { sd = (sd * 1664525 + 1013904223) >>> 0; return sd / 4294967296; };
  /* 천장 트러스 라인 + 먼 조명 점 */
  g.strokeStyle = 'rgba(120,150,220,0.10)'; g.lineWidth = 2;
  for (let i = 0; i < 7; i++) {
    const y = h * (0.12 + i * 0.075);
    g.beginPath(); g.moveTo(0, y); g.lineTo(w, y + (i % 2 ? 10 : -8)); g.stroke();
  }
  for (let i = 0; i < 60; i++) {
    const x = rnd() * w, y = h * (0.05 + rnd() * 0.5);
    const r = 2 + rnd() * 4;
    const lg = g.createRadialGradient(x, y, 0, x, y, r * 3);
    lg.addColorStop(0, 'rgba(190,220,255,0.55)'); lg.addColorStop(1, 'rgba(120,160,255,0)');
    g.fillStyle = lg; g.beginPath(); g.arc(x, y, r * 3, 0, TAU); g.fill();
  }
  g.__darkSkyLamps = 60;
}

function paintDarkArenaBackdrop(g, w, h) {
  const WW = 26.6, PXM = w / WW;
  const Y = (y) => h - y * PXM;
  let seed = 260126;
  const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  /* 어두운 아레나 벽 */
  const bg = g.createLinearGradient(0, 0, 0, h);
  bg.addColorStop(0.00, '#05070f');
  bg.addColorStop(0.55, '#0a1122');
  bg.addColorStop(0.82, '#0d1730');
  bg.addColorStop(1.00, '#060a14');
  g.fillStyle = bg; g.fillRect(0, 0, w, h);
  /* 관중석(어둡게) — 4단 계단 + 사람 실루엣 */
  const tiers = [3.1, 4.2, 5.3, 6.4];
  tiers.forEach((ty, ti) => {
    const y = Y(ty);
    g.fillStyle = 'rgba(16,26,52,' + (0.55 + ti * 0.08).toFixed(2) + ')';
    g.fillRect(0, y, w, h * 0.11);
    g.fillStyle = 'rgba(70,100,170,0.16)'; g.fillRect(0, y, w, 3);
    for (let i = 0; i < 150; i++) {
      const cx = rnd() * w, ch = 16 + rnd() * 12, cy = y + 10 + rnd() * 16;
      const tone = 46 + Math.floor(rnd() * 46);
      g.fillStyle = 'rgb(' + Math.round(tone * 0.55) + ',' + Math.round(tone * 0.72) + ',' + Math.round(tone * 1.25) + ')';
      g.beginPath(); g.arc(cx, cy, 3.4 + rnd() * 1.6, 0, TAU); g.fill();
      g.fillRect(cx - 4.5, cy + 3, 9, 12 + rnd() * 6);
    }
  });
  /* 핀조명 빔 3개(배경 위 희미한 삼각 빛) */
  for (const bx of [w * 0.22, w * 0.5, w * 0.78]) {
    const lg = g.createLinearGradient(bx, 0, bx, Y(0.5));
    lg.addColorStop(0, 'rgba(120,170,255,0.20)'); lg.addColorStop(1, 'rgba(120,170,255,0)');
    g.fillStyle = lg;
    g.beginPath(); g.moveTo(bx - 30, 0); g.lineTo(bx + 30, 0); g.lineTo(bx + 210, Y(0.4)); g.lineTo(bx - 210, Y(0.4)); g.closePath(); g.fill();
  }
  /* 바닥 띠 */
  g.fillStyle = '#05080f'; g.fillRect(0, Y(2.4), w, h - Y(2.4));
  g.__darkSeats = 4 * 150;
}

function buildDarkArenaCourt(scene, root) {
  const g = new THREE.Group();
  g.name = 'skin-dark';
  g.visible = false;
  root.add(g);

  /* 어두운 천장·하늘 돔 */
  const domeTex = canvasTex(1024, 512, paintDarkArenaSky);
  const sky = new THREE.Mesh(
    new THREE.SphereGeometry(74, 20, 12),
    new THREE.MeshBasicMaterial({ map: domeTex, side: THREE.BackSide, fog: false, toneMapped: false })
  );
  sky.position.y = -4;
  sky.name = 'dark-sky';
  g.add(sky);

  /* 파 엔드 어두운 관중석 배경 */
  const backdropTex = canvasTex(2048, 1024, paintDarkArenaBackdrop);
  backdropTex.anisotropy = Math.min(8, _anisoCap);
  const backdrop = new THREE.Mesh(
    new THREE.PlaneGeometry(26.6, 13.3),
    new THREE.MeshBasicMaterial({ map: backdropTex, toneMapped: false, fog: false })
  );
  backdrop.position.set(0, 6.65, 13.2);
  backdrop.rotation.y = Math.PI;
  backdrop.name = 'dark-backdrop';
  g.add(backdrop);

  /* 아레나 바닥 — 짙은 차콜 */
  const floorTex = canvasTex(256, 256, (c, w, h) => {
    c.fillStyle = '#0b0f1a'; c.fillRect(0, 0, w, h);
    c.strokeStyle = 'rgba(90,120,180,0.08)'; c.lineWidth = 2;
    for (let i = 0; i <= 4; i++) {
      c.beginPath(); c.moveTo((i * w) / 4, 0); c.lineTo((i * w) / 4, h); c.stroke();
      c.beginPath(); c.moveTo(0, (i * h) / 4); c.lineTo(w, (i * h) / 4); c.stroke();
    }
    noiseFill(c, w, h, 8);
  }, { repeat: [8, 8] });
  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(60, 60),
    new THREE.MeshStandardMaterial({ map: floorTex, color: 0x1a2236, roughness: 0.82, metalness: 0.08 })
  );
  floor.rotation.x = -Math.PI / 2;
  floor.position.set(0, -0.02, 4);
  floor.receiveShadow = true;
  floor.name = 'dark-floor';
  g.add(floor);

  /* 코트 매트 — 블루 에이프런 + 그린 코트(투톤) · 핀조명 대비 */
  const matW = COURT.MAT.x * 2, matL = COURT.MAT.z * 2;
  const matTex = canvasTex(512, 1024, (c, w, h) => {
    const SX = w / matW, SZ = h / matL;
    /* 블루 에이프런 */
    const ag = c.createLinearGradient(0, 0, w, h);
    ag.addColorStop(0, '#1b4fa8'); ag.addColorStop(0.5, '#16408c'); ag.addColorStop(1, '#123577');
    c.fillStyle = ag; c.fillRect(0, 0, w, h);
    const fx0 = (matW / 2 - COURT.DX - 0.16) * SX, fx1 = w - fx0;
    const fz0 = (matL / 2 - COURT.HALF_L - 0.16) * SZ, fz1 = h - fz0;
    const fw = fx1 - fx0, fh = fz1 - fz0;
    /* 그린 코트(밝고 쨍한 대회 매트) */
    const gx = c.createLinearGradient(fx0, fz0, fx0, fz1);
    gx.addColorStop(0, '#12a678'); gx.addColorStop(0.5, '#0f976d'); gx.addColorStop(1, '#0c845f');
    c.fillStyle = gx; c.fillRect(fx0, fz0, fw, fh);
    /* 핀조명 받는 듯한 밝은 풀 — 중앙 상단 하이라이트 */
    c.save(); c.translate(w / 2, fz0 + fh * 0.46); c.scale(0.78, 1);
    const rg = c.createRadialGradient(0, 0, 8, 0, 0, fh * 0.52);
    rg.addColorStop(0, 'rgba(210,255,235,0.30)'); rg.addColorStop(0.5, 'rgba(160,255,220,0.12)'); rg.addColorStop(1, 'rgba(160,255,220,0)');
    c.fillStyle = rg; c.fillRect(-w, -h, w * 2, h * 2); c.restore();
    /* 가장자리 그늘 — 대비를 위해 살짝만 */
    for (const s of [0, w - 70]) {
      const eg = c.createLinearGradient(s, 0, s + 70, 0);
      if (s === 0) { eg.addColorStop(0, 'rgba(4,10,26,0.32)'); eg.addColorStop(1, 'rgba(4,10,26,0)'); }
      else { eg.addColorStop(0, 'rgba(4,10,26,0)'); eg.addColorStop(1, 'rgba(4,10,26,0.32)'); }
      c.fillStyle = eg; c.fillRect(s, fz0, 70, fh);
    }
    /* 매트 이음매 + 미세 입자 */
    c.strokeStyle = 'rgba(0,0,0,0.13)'; c.lineWidth = 2;
    for (let i = 1; i < 10; i++) { c.beginPath(); c.moveTo(fx0, fz0 + (fh / 10) * i); c.lineTo(fx1, fz0 + (fh / 10) * i); c.stroke(); }
    noiseFill(c, w, h, 6);
    paintCourtDecal(c, w * 0.5, h * 0.5 - 247, 91, '#eafff4', 0.12);
    paintCourtDecal(c, w * 0.5, h * 0.5 + 247, 91, '#eafff4', 0.12);
    /* 필드 테두리: 딥 블루 + 화이트 트림 */
    c.strokeStyle = '#0d2f6b'; c.lineWidth = 11; c.strokeRect(fx0, fz0, fw, fh);
    c.strokeStyle = '#eaf4ff'; c.lineWidth = 4; c.strokeRect(fx0 + 7, fz0 + 7, fw - 14, fh - 14);
  });
  const mat = new THREE.Mesh(
    new THREE.PlaneGeometry(matW, matL),
    new THREE.MeshStandardMaterial({ map: matTex, color: 0xffffff, roughness: 0.48, metalness: 0.05, envMapIntensity: 1.0 })
  );
  mat.rotation.x = -Math.PI / 2;
  mat.position.y = 0.004;
  mat.receiveShadow = true;
  mat.name = 'dark-mat';
  g.add(mat);
  const sheen = addSheenPlane(g, matW, matL, 0.006, 'dark-sheen');
  sheen.material.opacity = 0.24;
  sheen.material.color.setHex(0x9fd8ff);

  /* 선명한 흰 코트 라인 */
  const lineMat = new THREE.MeshStandardMaterial({
    color: 0xffffff, roughness: 0.36, metalness: 0, emissive: 0xdff0ff, emissiveIntensity: 0.42,
    polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
  });
  buildCourtLines(g, lineMat, 0.012);

  /* 프로 네트 — 어두운 기둥 + 밝은 테이프 */
  const net = buildProNet(g, {
    post: 0x101a2c, trim: 0xeaf4ff, trimGlow: 0xa8d0ff, trimGlowI: 0.4,
    tapeTop: '#ffffff', tapeMid: '#eef6ff', tapeLow: '#d6e6fa', tapeEdge: '#8fa9cc',
    tapeEmissive: 0xcfe4ff, tapeGlow: 0.38,
    netDark: 'rgba(8,16,34,0.62)', netLight: 'rgba(228,242,255,0.97)', netKnot: 'rgba(255,255,255,0.98)',
    netEmissive: 0xbcd8ff, netGlowI: 0.3,
    band: 0xeaf4ff, bandGlow: 0xa8d0ff, bandGlowI: 0.36,
    shadowCol: 0x03060e, shadowOp: 0.3,
    cordCol: 0xeaf4ff, wireCol: 0xbcd8ff,
  });

  /* 테두리 LED 보드 — 'COURT SMASH OPEN · SEOUL' (백보드 + 좌우 사이드보드)
   *  v1.29.27 — 390px 세로 화면에서 오른쪽 끝 'SEOUL' 이 화면 밖으로 잘리던 문제(캡처 실측: 글자 폭
   *  780/1024px = 화면 557/585px → 양옆 여백 14px, 'L' 이 화면 밖): 글자 실측 폭이 텍스처 폭의
   *  68%(696px)를 넘지 않게 폰트를 자동 축소(52 → 46px, 글자 폭 690px ≈ 화면 492px → 양옆 46px 여백).
   *  글자 내용·보드 크기·위치는 그대로. */
  const LED_LABEL = 'COURT SMASH OPEN  ·  SEOUL';
  const LED_FONT = (px) => '900 ' + px + 'px system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif';
  const LED_FIT_FRAC = 0.68;
  const darkLedFit = { back: { base: 52, px: 52, w: 0, maxW: 0 }, side: { base: 50, px: 50, w: 0, maxW: 0 } };
  const ledFit = (c, w, key, basePx) => {
    const maxW = w * LED_FIT_FRAC;
    c.font = LED_FONT(basePx);
    let tw = c.measureText(LED_LABEL).width;
    let px = basePx;
    if (tw > maxW) { px = Math.max(30, Math.floor(basePx * maxW / tw)); c.font = LED_FONT(px); tw = c.measureText(LED_LABEL).width; }
    darkLedFit[key].px = px; darkLedFit[key].w = +tw.toFixed(1); darkLedFit[key].maxW = +maxW.toFixed(1);
  };
  const ledTex = canvasTex(1024, 96, (c, w, h) => {
    c.fillStyle = '#071226'; c.fillRect(0, 0, w, h);
    const lg = c.createLinearGradient(0, 0, 0, h);
    lg.addColorStop(0, 'rgba(40,110,255,0.35)'); lg.addColorStop(0.5, 'rgba(0,0,0,0)'); lg.addColorStop(1, 'rgba(0,220,180,0.30)');
    c.fillStyle = lg; c.fillRect(0, 0, w, h);
    c.fillStyle = '#8fe9ff'; c.fillRect(0, 0, w, 4); c.fillRect(0, h - 4, w, 4);
    c.textAlign = 'center'; c.textBaseline = 'middle';
    ledFit(c, w, 'back', 52);
    c.fillStyle = '#f2fbff';
    c.fillText(LED_LABEL, w / 2, h / 2 + 2);
  });
  const ledMat = new THREE.MeshBasicMaterial({ map: ledTex, toneMapped: false, fog: false });
  const ledBack = new THREE.Mesh(new THREE.BoxGeometry(15.0, 0.90, 0.12), ledMat);
  ledBack.position.set(0, 0.62, 10.9);
  ledBack.name = 'dark-led-back';
  g.add(ledBack);
  const ledSideTex = canvasTex(1024, 96, (c, w, h) => {
    c.fillStyle = '#061024'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#7ee0ff'; c.fillRect(0, 0, w, 4); c.fillRect(0, h - 4, w, 4);
    c.textAlign = 'center'; c.textBaseline = 'middle';
    ledFit(c, w, 'side', 50);
    c.fillStyle = '#f2fbff';
    c.fillText(LED_LABEL, w / 2, h / 2 + 2);
  });
  const ledSideMat = new THREE.MeshBasicMaterial({ map: ledSideTex, toneMapped: false, fog: false });
  for (const sx of [-1, 1]) {
    const b = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.86, 17.5), ledSideMat);
    b.position.set(sx * (COURT.DX + 2.3), 0.58, 1.2);
    b.name = 'dark-led-side' + (sx < 0 ? 'L' : 'R');
    g.add(b);
  }

  /* 관중 실루엣 스트립 (어둡게 · 24×3m · z 10.6) */
  const crowdTex = canvasTex(2048, 256, (c, w, h) => {
    c.clearRect(0, 0, w, h);
    let sd3 = 260126;
    const rnd = () => { sd3 = (sd3 * 1664525 + 1013904223) >>> 0; return sd3 / 4294967296; };
    for (let i = 0; i < 130; i++) {
      const x = rnd() * w, y = h * (0.42 + rnd() * 0.42), r = 20 + rnd() * 12;
      const t = 18 + Math.floor(rnd() * 26);
      c.fillStyle = 'rgb(' + Math.round(t * 0.6) + ',' + Math.round(t * 0.8) + ',' + Math.round(t * 1.5) + ')';
      c.beginPath(); c.arc(x, y - r, r * 0.62, 0, TAU); c.fill();
      c.beginPath(); c.ellipse(x, y + r * 0.55, r * 0.86, r * 1.05, 0, 0, TAU); c.fill();
      if (rnd() < 0.16) {
        c.strokeStyle = 'rgba(150,200,255,0.55)'; c.lineWidth = 5;
        c.beginPath(); c.moveTo(x + r * 0.7, y + r * 0.4); c.lineTo(x + r * 0.9, y - r * 0.7); c.stroke();
      }
    }
  });
  crowdTex.anisotropy = Math.min(8, _anisoCap);
  const crowd = new THREE.Mesh(
    new THREE.PlaneGeometry(24, 3.0),
    new THREE.MeshBasicMaterial({ map: crowdTex, transparent: true, alphaTest: 0.30, side: THREE.DoubleSide, fog: false, toneMapped: false, color: 0x9fb6e0 })
  );
  crowd.position.set(0, 4.1, 10.6);
  crowd.rotation.y = Math.PI;
  crowd.name = 'dark-crowd';
  g.add(crowd);

  /* 핀조명 라이트콘 2개(반투명 가산 · 1콜) */
  const coneTex = canvasTex(64, 256, (c, w, h) => {
    const lg = c.createLinearGradient(0, 0, 0, h);
    lg.addColorStop(0, 'rgba(190,225,255,0.85)'); lg.addColorStop(0.55, 'rgba(150,200,255,0.35)'); lg.addColorStop(1, 'rgba(120,180,255,0)');
    c.fillStyle = lg; c.fillRect(0, 0, w, h);
    const sg = c.createLinearGradient(0, 0, w, 0);
    sg.addColorStop(0, 'rgba(0,0,0,1)'); sg.addColorStop(0.5, 'rgba(0,0,0,0)'); sg.addColorStop(1, 'rgba(0,0,0,1)');
    c.globalCompositeOperation = 'destination-out'; c.fillStyle = sg; c.fillRect(0, 0, w, h);
  });
  const coneGeo = new THREE.ConeGeometry(2.25, 8.2, 26, 1, true);
  const coneMat = new THREE.MeshBasicMaterial({
    map: coneTex, transparent: true, opacity: 0.16, blending: THREE.AdditiveBlending,
    depthWrite: false, side: THREE.DoubleSide, toneMapped: false, fog: false, color: 0xbfe0ff,
  });
  const cones = new THREE.InstancedMesh(coneGeo, coneMat, 2);
  {
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), s = new THREE.Vector3(1, 1, 1);
    [-1.7, 1.7].forEach((cx, i) => { v.set(cx, 5.9, 0.4); q.identity(); m4.compose(v, q, s); cones.setMatrixAt(i, m4); });
    cones.instanceMatrix.needsUpdate = true; cones.frustumCulled = false; cones.name = 'dark-cones'; g.add(cones);
  }

  /* 스코어보드 뒤 헤일로(딥 블루) — 가산 1콜 */
  const halos = addGlowHalos(g, [
    [-6.5, 4.6, 12.2, 4.4, 2.8, '#3f7cff'], [6.5, 4.6, 12.2, 4.4, 2.8, '#3f7cff'], [0, 2.2, 12.3, 5.0, 1.8, '#1fd3a8'],
  ], { name: 'dark-halos', opacity: 0.30 });

  const env = { tex: null, renderer: null };
  const ensureEnv = () => {
    if (env.tex || !env.renderer) return env.tex;
    const eq = canvasTex(256, 128, (c, w, h) => {
      const grd = c.createLinearGradient(0, 0, 0, h);
      grd.addColorStop(0, '#05070f'); grd.addColorStop(0.42, '#0b1430'); grd.addColorStop(0.52, '#1b4fa8');
      grd.addColorStop(0.62, '#12a678'); grd.addColorStop(0.75, '#0d5c8c'); grd.addColorStop(1, '#070b16');
      c.fillStyle = grd; c.fillRect(0, 0, w, h);
      c.fillStyle = 'rgba(200,230,255,0.6)'; c.fillRect(w * 0.32, h * 0.10, w * 0.12, 6); c.fillRect(w * 0.56, h * 0.10, w * 0.12, 6);
      c.fillStyle = 'rgba(140,220,255,0.45)'; c.fillRect(0, h * 0.50, w, 3);
    });
    const pmrem = new THREE.PMREMGenerator(env.renderer);
    env.tex = pmrem.fromEquirectangular(eq).texture;
    eq.dispose(); pmrem.dispose();
    return env.tex;
  };

  return {
    group: g, env: () => env.tex, ensureEnv, _env: env, net,
    look: () => ({
      backdrop: { name: backdrop.name, w: 26.6, h: 13.3, z: 13.2, tex: [backdropTex.image.width, backdropTex.image.height],
        seats: (backdropTex.image.getContext('2d') || {}).__darkSeats | 0 },
      sky: { name: sky.name, tex: [domeTex.image.width, domeTex.image.height], lamps: (domeTex.image.getContext('2d') || {}).__darkSkyLamps | 0 },
      crowd: { name: crowd.name, w: 24, h: 3.0, z: 10.6, tex: [crowdTex.image.width, crowdTex.image.height] },
      led: { back: ledBack.name, sides: 2, text: 'COURT SMASH OPEN · SEOUL', tex: [ledTex.image.width, ledTex.image.height],
        fit: { frac: LED_FIT_FRAC, back: Object.assign({}, darkLedFit.back), side: Object.assign({}, darkLedFit.side) } },
      cones: { name: cones.name, instances: cones.count, opacity: +coneMat.opacity.toFixed(2), additive: coneMat.blending === THREE.AdditiveBlending, height: 8.2, radius: 2.25 },
      halos: { count: halos.count, additive: halos.additive, size: halos.size, drawCalls: 1 },
      mat: { tex: [matTex.image.width, matTex.image.height], w: matW, l: matL, twoTone: true },
      sheen: { name: sheen.name, mat: +sheen.material.opacity.toFixed(2), color: '#' + sheen.material.color.getHexString() },
      net: { tex: [net.netTex.image.width, net.netTex.image.height], tapeMap: !!net.tapeMesh.material.map, tapeH: 0.078, cell: 8 },
      pbr: { net: { rough: !!net.netMesh.material.roughnessMap, bump: !!net.netMesh.material.bumpMap, size: net.netPbr.size } },
    }),
  };
}

/* ---------- 🌸 스프링 블로섬: 하늘 돔 (2048×1024 맑은 봄 하늘) ---------- */
function paintBlossomSky(g, w, h) {
  const grd = g.createLinearGradient(0, 0, 0, h);
  grd.addColorStop(0.00, '#4f9be0');
  grd.addColorStop(0.30, '#7fbcec');
  grd.addColorStop(0.48, '#b6def7');
  grd.addColorStop(0.58, '#e4f3fc');
  grd.addColorStop(0.70, '#f7e6ee');
  grd.addColorStop(0.82, '#d9efdb');
  grd.addColorStop(1.00, '#a8d2b4');
  g.fillStyle = grd; g.fillRect(0, 0, w, h);
  let sd = 660751;
  const rnd = () => { sd = (sd * 1664525 + 1013904223) >>> 0; return sd / 4294967296; };
  for (let i = 0; i < 90; i++) {
    const cx = rnd() * w, cy = h * (0.18 + rnd() * 0.30), r = 26 + rnd() * 90;
    const cg = g.createRadialGradient(cx, cy - r * 0.2, 0, cx, cy, r);
    cg.addColorStop(0, 'rgba(255,255,255,0.85)'); cg.addColorStop(0.55, 'rgba(255,255,255,0.34)'); cg.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = cg; g.beginPath(); g.ellipse(cx, cy, r * 2.1, r * 0.6, 0, 0, TAU); g.fill();
  }
  for (let i = 0; i < 150; i++) {
    g.fillStyle = 'rgba(255,196,214,' + (0.5 + rnd() * 0.4).toFixed(2) + ')';
    g.beginPath(); g.ellipse(rnd() * w, h * (0.15 + rnd() * 0.6), 3 + rnd() * 3, 2 + rnd() * 2, rnd() * 3, 0, TAU); g.fill();
  }
  g.__blossomSkyPetals = 150;
}

/* ---------- 🌸 스프링 블로섬: 파 엔드 공원·벚꽃 배경 (2048×1024 · 26.6×13.3m) ---------- */
function paintBlossomScape(g, w, h) {
  const WW = 26.6, PXM = w / WW;
  const X = (x) => (WW / 2 - x) * PXM;
  const Y = (y) => h - y * PXM;
  let seed = 20261275;
  const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  const R = (a, b) => a + rnd() * (b - a);
  /* 맑은 봄 하늘 */
  const sky = g.createLinearGradient(0, 0, 0, Y(2.0));
  sky.addColorStop(0.00, '#5aa6e6');
  sky.addColorStop(0.45, '#8fc8f1');
  sky.addColorStop(0.80, '#cfe9fb');
  sky.addColorStop(1.00, '#f2f8fb');
  g.fillStyle = sky; g.fillRect(0, 0, w, h);
  /* 뭉게구름 */
  for (let i = 0; i < 30; i++) {
    const cx = R(0, w), cy = R(h * 0.12, h * 0.42), r = R(34, 88);
    const cg = g.createRadialGradient(cx, cy - r * 0.2, 0, cx, cy, r);
    cg.addColorStop(0, 'rgba(255,255,255,0.92)'); cg.addColorStop(0.55, 'rgba(255,255,255,0.4)'); cg.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = cg; g.beginPath(); g.ellipse(cx, cy, r * 2.0, r * 0.62, 0, 0, TAU); g.fill();
  }
  /* 먼 언덕 */
  for (const [hx, hw, hh, col] of [[-8, 16, 2.6, 'rgba(128,170,168,0.72)'], [7, 18, 2.2, 'rgba(140,184,164,0.72)'], [0, 12, 1.7, 'rgba(150,196,170,0.62)']]) {
    g.fillStyle = col; g.beginPath(); g.ellipse(X(hx), Y(1.6), hw * PXM * 0.5, hh * PXM, 0, Math.PI, 0); g.fill();
  }
  /* 공원 잔디 (지면) */
  const lawn = g.createLinearGradient(0, Y(2.2), 0, h);
  lawn.addColorStop(0, '#8ec78f'); lawn.addColorStop(0.5, '#79b87f'); lawn.addColorStop(1, '#69a86f');
  g.fillStyle = lawn; g.fillRect(0, Y(2.2), w, h - Y(2.2));
  /* 잔디 결 + 흩날린 꽃잎 */
  for (let i = 0; i < 700; i++) {
    g.fillStyle = rnd() < 0.5 ? 'rgba(210,240,190,0.20)' : 'rgba(40,96,60,0.16)';
    g.fillRect(rnd() * w, Y(R(0, 2.2)), 2, R(3, 7));
  }
  for (let i = 0; i < 260; i++) {
    g.fillStyle = 'rgba(255,204,222,' + (0.55 + rnd() * 0.35).toFixed(2) + ')';
    g.beginPath(); g.ellipse(rnd() * w, Y(R(0.05, 2.1)), R(2, 4.2), R(1.4, 2.4), rnd() * 3, 0, TAU); g.fill();
  }
  /* 벚꽃 나무 실루엣 (배경 숲) */
  let trees = 0, blobs = 0;
  const TREE_X = [];
  for (let x = -12.4; x <= 12.4; x += R(1.5, 2.4)) TREE_X.push(x);
  TREE_X.forEach((tx) => {
    const th = R(2.3, 3.3);
    const px = X(tx), py = Y(0.2);
    /* 줄기 */
    g.strokeStyle = '#5a4036'; g.lineCap = 'round';
    g.lineWidth = R(13, 19);
    g.beginPath(); g.moveTo(px, py); g.quadraticCurveTo(px + R(-14, 14), py - th * PXM * 0.5, px + R(-18, 18), py - th * PXM); g.stroke();
    /* 가지 2~3 */
    for (let b = 0; b < 3; b++) {
      g.lineWidth = R(5, 8); g.beginPath();
      const by = py - th * PXM * R(0.55, 0.92);
      g.moveTo(px, by); g.lineTo(px + R(-80, 80), by - R(26, 60)); g.stroke();
    }
    /* 분홍 꽃무리 — 둥근 캐노피 9~13 덩어리 */
    const clusters = 9 + Math.floor(rnd() * 5);
    for (let k = 0; k < clusters; k++) {
      const cx = px + R(-95, 95), cy = py - th * PXM + R(-64, 34), r = R(26, 54);
      const cg = g.createRadialGradient(cx - r * 0.25, cy - r * 0.3, 1, cx, cy, r);
      const light = rnd() < 0.4;
      cg.addColorStop(0, light ? 'rgba(255,236,244,0.98)' : 'rgba(255,206,224,0.98)');
      cg.addColorStop(0.62, light ? 'rgba(255,196,220,0.96)' : 'rgba(246,160,196,0.96)');
      cg.addColorStop(1, 'rgba(240,140,180,0.0)');
      g.fillStyle = cg; g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.fill();
      blobs++;
    }
    trees++;
  });
  /* 옅은 안개 (원경) */
  const fog = g.createLinearGradient(0, Y(3.2), 0, Y(0.6));
  fog.addColorStop(0, 'rgba(240,248,252,0)'); fog.addColorStop(0.5, 'rgba(240,248,252,0.16)'); fog.addColorStop(1, 'rgba(240,248,252,0)');
  g.fillStyle = fog; g.fillRect(0, Y(3.2), w, 2.6 * PXM);
  g.__blossomTrees = trees; g.__blossomBlobs = blobs;
  return trees;
}

/* ---------- 🌸 스프링 블로섬: 관중 컷아웃 스트립 (2048×256 · 24×3m · 투명) ---------- */
function paintBlossomCrowd(g, w, h) {
  const WW = 24.0, PXM = w / WW;
  const X = (x) => (WW / 2 - x) * PXM;
  const Y = (y) => h - y * PXM;
  g.clearRect(0, 0, w, h);
  let seed = 660752;
  const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  const R = (a, b) => a + rnd() * (b - a);
  const CLOTH = ['#ffd9e4', '#d8f0ff', '#e6f7d9', '#fff3c9', '#e9dcff', '#ffffff'];
  const HAIR = ['#3a2a26', '#4a342c', '#2b2430', '#5a4034'];
  let petals = 0;
  const person = (x, s) => {
    const px = X(x);
    const shY = Y(1.40 * s), hipY = Y(0.5 * s);
    const bW = 0.42 * s * PXM, headR = 0.108 * s * PXM, headY = Y(1.55 * s);
    const cloth = CLOTH[Math.floor(rnd() * CLOTH.length)];
    /* 위로 든 팔 (반가움) 35% */
    if (rnd() < 0.35) {
      const dir = rnd() < 0.5 ? -1 : 1;
      const raise = R(0.25, 0.5) * s * PXM;
      g.strokeStyle = cloth; g.lineWidth = 0.09 * s * PXM; g.lineCap = 'round';
      g.beginPath(); g.moveTo(px + dir * bW * 0.42, shY + 4); g.quadraticCurveTo(px + dir * bW * 0.8, shY - raise * 0.55, px + dir * bW * R(0.6, 0.95), shY - raise); g.stroke();
    }
    g.fillStyle = cloth; rrPath(g, px - bW / 2, shY, bW, hipY - shY, bW * 0.34); g.fill();
    g.strokeStyle = 'rgba(120,150,140,0.30)'; g.lineWidth = 1.4; g.stroke();
    /* 머리 + 머리카락 */
    g.fillStyle = '#f2d2bc'; g.beginPath(); g.arc(px, headY, headR, 0, TAU); g.fill();
    g.fillStyle = HAIR[Math.floor(rnd() * HAIR.length)];
    g.beginPath(); g.arc(px, headY - headR * 0.18, headR * 0.98, Math.PI, TAU); g.fill();
    /* 흩날린 꽃잎 */
    if (rnd() < 0.3) {
      g.fillStyle = 'rgba(255,170,200,0.95)';
      g.beginPath(); g.ellipse(px + R(-0.3, 0.3) * PXM, headY - R(0.1, 0.5) * PXM, 4.4, 2.6, rnd() * 3, 0, TAU); g.fill();
      petals++;
    }
  };
  const slots = [];
  for (let x = -11.75; x <= 11.75; x += 0.34) slots.push(x);
  slots.forEach((x) => { const cx = x + R(-0.06, 0.06); if (rnd() > 0.66) return; person(cx + R(-0.1, 0.1), R(0.92, 1.0)); });
  slots.forEach((x) => { const cx = x + R(-0.07, 0.07); const near = Math.abs(cx + 0.3) < 9.2; if (rnd() > (near ? 0.86 : 0.58)) return; person(cx, R(0.97, 1.12)); });
  g.__blossomCrowdPetals = petals;
  return petals;
}

/* ---------- 🌸 스프링 블로섬 코트 빌더 ---------- */
function buildBlossomCourt(scene, root) {
  const g = new THREE.Group();
  g.name = 'skin-blossom';
  g.visible = false;
  root.add(g);

  /* 하늘 돔 (2048×1024) */
  const domeTex = canvasTex(2048, 1024, paintBlossomSky);
  const sky = new THREE.Mesh(
    new THREE.SphereGeometry(74, 24, 16),
    new THREE.MeshBasicMaterial({ map: domeTex, side: THREE.BackSide, fog: false, toneMapped: false })
  );
  sky.position.y = -4;
  sky.name = 'blossom-sky';
  g.add(sky);

  /* 파 엔드 벚꽃 공원 배경 (26.6×13.3m · z 13.2 · 2048×1024) */
  const backdropTex = canvasTex(2048, 1024, paintBlossomScape);
  backdropTex.anisotropy = Math.min(8, _anisoCap);
  const backdrop = new THREE.Mesh(
    new THREE.PlaneGeometry(26.6, 13.3),
    new THREE.MeshBasicMaterial({ map: backdropTex, toneMapped: false, fog: false })
  );
  backdrop.position.set(0, 6.65, 13.2);
  backdrop.rotation.y = Math.PI;
  backdrop.name = 'blossom-backdrop';
  g.add(backdrop);

  /* 공원 잔디 바닥 */
  const grassTex = canvasTex(256, 256, (c, w, h) => {
    c.fillStyle = '#82bd86'; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 2400; i++) {
      c.fillStyle = i % 3 ? 'rgba(210,240,190,0.28)' : 'rgba(40,100,60,0.24)';
      c.fillRect(Math.random() * w, Math.random() * h, 1.6, 4.5);
    }
  }, { repeat: [16, 12] });
  const lawn = new THREE.Mesh(
    new THREE.PlaneGeometry(90, 70),
    new THREE.MeshStandardMaterial({ map: grassTex, color: 0xd9f0d4, roughness: 0.95, metalness: 0 })
  );
  lawn.rotation.x = -Math.PI / 2;
  lawn.position.set(0, -0.02, 13.2 - 35);
  lawn.receiveShadow = true;
  lawn.name = 'blossom-lawn';
  g.add(lawn);

  /* 코트 매트 — v1.28.76: 차분한 세이지 그린 코트(#5f8f72~#6b9b7d 계열) + 분홍 포인트.
   *  v1.28.76까지 크림(#c7d5ae~#dfe7c6) 바탕이라 흰 코트 라인이 거의 안 보였습니다(육안 적발).
   *  바탕을 세이지 그린으로 내려 흰/아이보리 라인 대비 ≥3.5:1 · 핑크 벚꽃·네트·셔틀콕 시인성 UP. */
  const matW = COURT.MAT.x * 2, matL = COURT.MAT.z * 2;
  const matTex = canvasTex(512, 1024, (c, w, h) => {
    const SX = w / matW, SZ = h / matL;
    c.fillStyle = '#4c7a61'; c.fillRect(0, 0, w, h);                 // 에이프런 — 깊은 세이지
    for (let i = 0; i < 1200; i++) {
      c.fillStyle = i % 3 ? 'rgba(190,228,200,0.20)' : 'rgba(20,56,40,0.22)';
      c.fillRect(Math.random() * w, Math.random() * h, 1.8, 1.8);
    }
    const fx0 = (matW / 2 - COURT.DX - 0.14) * SX, fx1 = w - fx0;
    const fz0 = (matL / 2 - COURT.HALF_L - 0.14) * SZ, fz1 = h - fz0;
    const fw = fx1 - fx0, fh = fz1 - fz0;
    const gx = c.createLinearGradient(fx0, fz0, fx1, fz1);
    gx.addColorStop(0, '#588f77'); gx.addColorStop(0.45, '#609a84'); gx.addColorStop(0.55, '#64a088'); gx.addColorStop(1, '#5b9480');
    c.fillStyle = gx; c.fillRect(fx0, fz0, fw, fh);
    /* 중앙 봄 햇살 + 분홍 포인트 (바탕이 짙어져 옅게 — 라인 대비 보호) */
    c.save(); c.translate(w / 2, h / 2); c.scale(0.72, 1);
    const rg = c.createRadialGradient(0, 0, 10, 0, 0, h * 0.34);
    rg.addColorStop(0, 'rgba(255,214,228,0.16)'); rg.addColorStop(0.55, 'rgba(255,236,244,0.07)'); rg.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = rg; c.fillRect(-w, -h, w * 2, h * 2); c.restore();
    /* 가장자리 그늘 */
    for (const s of [0, w - 82]) {
      const eg = c.createLinearGradient(s, 0, s + 82, 0);
      if (s === 0) { eg.addColorStop(0, 'rgba(16,44,30,0.36)'); eg.addColorStop(1, 'rgba(16,44,30,0)'); }
      else { eg.addColorStop(0, 'rgba(16,44,30,0)'); eg.addColorStop(1, 'rgba(16,44,30,0.36)'); }
      c.fillStyle = eg; c.fillRect(s, fz0, 82, fh);
    }
    c.strokeStyle = 'rgba(0,0,0,0.10)'; c.lineWidth = 2;
    for (let i = 1; i < 10; i++) { c.beginPath(); c.moveTo(fx0, fz0 + (fh / 10) * i); c.lineTo(fx1, fz0 + (fh / 10) * i); c.stroke(); }
    noiseFill(c, w, h, 6);
    paintCourtDecal(c, w * 0.5, h * 0.5 - 247, 91, '#ffb6cd', 0.26);
    paintCourtDecal(c, w * 0.5, h * 0.5 + 247, 91, '#ffb6cd', 0.26);
    /* 필드 테두리: 딥 세이지 + 분홍 트림 */
    c.strokeStyle = '#315f49'; c.lineWidth = 10; c.strokeRect(fx0, fz0, fw, fh);
    c.strokeStyle = '#ffb6cd'; c.lineWidth = 4; c.strokeRect(fx0 + 7, fz0 + 7, fw - 14, fh - 14);
  });
  const mat = new THREE.Mesh(
    new THREE.PlaneGeometry(matW, matL),
    new THREE.MeshStandardMaterial({ map: matTex, color: 0x8c8c8c, roughness: 0.85, metalness: 0.01, envMapIntensity: 0.15 })
  );
  mat.rotation.x = -Math.PI / 2;
  mat.position.y = 0.004;
  mat.receiveShadow = true;
  mat.name = 'blossom-mat';
  g.add(mat);
  /* 봄 햇살 반사 광택(sheen) — 은은한 화이트 핑크 */
  const sheen = addSheenPlane(g, matW, matL, 0.006, 'blossom-sheen');
  sheen.material.opacity = 0.10;                       /* v1.28.76 — 짙어진 코트 위 광택은 은은하게(라인 대비 보호) */
  sheen.material.color.setHex(0xdfeee4);
  const lineMat = new THREE.MeshStandardMaterial({
    color: 0xffffff, roughness: 0.42, metalness: 0, emissive: 0xfff6e6, emissiveIntensity: 0.30,
    polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
  });
  buildCourtLines(g, lineMat, 0.012);
  const net = buildProNet(g, {
    post: 0x3f6a58, trim: 0xfff6fa, trimGlow: 0xffd6e6, trimGlowI: 0.22,
    tapeTop: '#ffffff', tapeMid: '#fff7fa', tapeLow: '#ffe6ef', tapeEdge: '#e2a8bc',
    tapeEmissive: 0xffe0ec, tapeGlow: 0.2,
    netDark: 'rgba(30,62,50,0.55)', netLight: 'rgba(255,255,252,0.98)', netKnot: 'rgba(255,255,255,0.98)',
    netEmissive: 0xdcf4e4, netGlowI: 0.18,
    band: 0xfff8f4, bandGlow: 0xffd6e4, bandGlowI: 0.2,
    shadowCol: 0x1c3a2c, shadowOp: 0.24,
    cordCol: 0xfff8fa, wireCol: 0xeafaf0,
  });

  /* 관중 스트립 (24×3m · z 10.6) */
  const crowdTex = canvasTex(2048, 256, paintBlossomCrowd);
  crowdTex.anisotropy = Math.min(8, _anisoCap);
  const crowd = new THREE.Mesh(
    new THREE.PlaneGeometry(24, 3.0),
    new THREE.MeshBasicMaterial({ map: crowdTex, transparent: true, alphaTest: 0.35, side: THREE.DoubleSide, fog: false, toneMapped: false })
  );
  crowd.position.set(0, 1.5, 10.6);
  crowd.rotation.y = Math.PI;
  crowd.name = 'blossom-crowd';
  g.add(crowd);

  /* 3D 벚꽃 나무 — 줄기 인스턴스 1콜 + 꽃무리(구) 인스턴스 1콜 */
  const treeSpots = [[-3.9, 12.1, 1.05], [2.6, 12.35, 1.15], [5.8, 11.3, 1.0], [-7.6, 11.0, 1.1], [8.4, 10.6, 0.95], [-9.8, 10.2, 1.0], [6.4, 9.6, 0.8], [-5.9, 9.7, 0.82]];
  const trunkGeo = new THREE.CylinderGeometry(0.09, 0.2, 1, 8, 3);
  trunkGeo.translate(0, 0.5, 0);
  const trunkMat = new THREE.MeshStandardMaterial({ color: 0x5a4036, roughness: 0.9 });
  const trunks = new THREE.InstancedMesh(trunkGeo, trunkMat, treeSpots.length);
  const CAN_PER = 5;
  const canGeo = new THREE.IcosahedronGeometry(0.62, 1);
  const canMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.85, metalness: 0, flatShading: true });
  const canopies = new THREE.InstancedMesh(canGeo, canMat, treeSpots.length * CAN_PER);
  {
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), s = new THREE.Vector3(), col = new THREE.Color();
    const PINK = [0xffd6e4, 0xffc0d6, 0xffe4ee, 0xf9a8c6, 0xffd0de];
    treeSpots.forEach(([x, z, hgt], i) => {
      v.set(x, 0, z); q.setFromEuler(new THREE.Euler(0.03 * (i % 2 ? 1 : -1), i * 1.1, 0.02)); s.set(1, hgt, 1);
      m4.compose(v, q, s); trunks.setMatrixAt(i, m4);
      for (let k = 0; k < CAN_PER; k++) {
        const a = (k / CAN_PER) * TAU + i * 0.9;
        const rr = k === 0 ? 0 : 0.55 + ((k * 7) % 3) * 0.12;
        const cy = hgt + (k === 0 ? 0.42 : 0.12 + ((k * 5) % 3) * 0.14);
        const cs = k === 0 ? 1.35 : 0.95 + ((k * 11) % 4) * 0.1;
        v.set(x + Math.cos(a) * rr, cy, z + Math.sin(a) * rr * 0.7);
        q.identity(); s.set(cs, cs * 0.82, cs);
        m4.compose(v, q, s); canopies.setMatrixAt(i * CAN_PER + k, m4);
        canopies.setColorAt(i * CAN_PER + k, col.setHex(PINK[(i + k) % PINK.length]));
      }
    });
    trunks.instanceMatrix.needsUpdate = true; canopies.instanceMatrix.needsUpdate = true;
    if (canopies.instanceColor) canopies.instanceColor.needsUpdate = true;
    trunks.castShadow = true; canopies.castShadow = true;
    trunks.frustumCulled = false; canopies.frustumCulled = false;
    trunks.name = 'blossom-trunks'; canopies.name = 'blossom-canopies';
    g.add(trunks, canopies);
  }

  /* 꽃잎 미세 파티클 — 저부하: 평면 36장 InstancedMesh 1콜 · 매 프레임 가볍게 흩날림 */
  const PETAL_N = 36;
  const petalGeo = new THREE.PlaneGeometry(0.062, 0.04);
  const petalMat = new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide, transparent: true, opacity: 0.92, toneMapped: false, fog: false });
  const petalMesh = new THREE.InstancedMesh(petalGeo, petalMat, PETAL_N);
  const petalSeed = [];
  {
    const col = new THREE.Color();
    const PINK = [0xffd0de, 0xffb6cf, 0xffe2ec, 0xfba8c4];
    for (let i = 0; i < PETAL_N; i++) {
      petalSeed.push({ x: -6.2 + Math.random() * 12.4, z: -4.5 + Math.random() * 11.5, y: Math.random() * 5.2, spd: 0.28 + Math.random() * 0.38, ph: Math.random() * 6.28, sw: 0.25 + Math.random() * 0.45, rs: 1.2 + Math.random() * 2.2 });
      petalMesh.setColorAt(i, col.setHex(PINK[i % PINK.length]));
    }
    if (petalMesh.instanceColor) petalMesh.instanceColor.needsUpdate = true;
    petalMesh.frustumCulled = false;
    petalMesh.name = 'blossom-petals';
    g.add(petalMesh);
  }
  const _petM4 = new THREE.Matrix4(), _petQ = new THREE.Quaternion(), _petE = new THREE.Euler(), _petV = new THREE.Vector3(), _petS = new THREE.Vector3(1, 1, 1);
  const petals = {
    mesh: petalMesh, count: PETAL_N, t: 0,
    update(dt) {
      this.t += dt;
      /* v1.28.91 — 매 프레임 new Matrix4/Quaternion/Euler/Vector3 제거(모듈 스크래치 재사용 · GC 0) */
      for (let i = 0; i < PETAL_N; i++) {
        const p = petalSeed[i];
        const y = 5.2 - (((p.y + this.t * p.spd) % 5.4) + 5.4) % 5.4;       // 5.2 → −0.2m 순환 낙하
        const x = p.x + Math.sin(this.t * 0.7 + p.ph) * p.sw;
        const z = p.z + Math.cos(this.t * 0.5 + p.ph * 1.3) * 0.3;
        _petE.set(this.t * p.rs + p.ph, this.t * p.rs * 0.6 + p.ph, Math.sin(this.t + p.ph) * 0.9);
        _petQ.setFromEuler(_petE);
        _petV.set(x, y, z); _petM4.compose(_petV, _petQ, _petS);
        petalMesh.setMatrixAt(i, _petM4);
      }
      petalMesh.instanceMatrix.needsUpdate = true;
    },
  };
  petals.update(0);

  /* 봄 햇살 보조광 */
  const sunLight = new THREE.DirectionalLight(0xfff4dc, 0.42);
  sunLight.position.set(-12, 22, 26);
  g.add(sunLight);

  const env = { tex: null, renderer: null };
  const ensureEnv = () => {
    if (env.tex || !env.renderer) return env.tex;
    const eq = canvasTex(256, 128, (c, w, h) => {
      const grd = c.createLinearGradient(0, 0, 0, h);
      grd.addColorStop(0, '#4f9be0');
      grd.addColorStop(0.42, '#a8d6f4');
      grd.addColorStop(0.52, '#f7e6ee');
      grd.addColorStop(0.62, '#9fd39c');
      grd.addColorStop(1, '#6aa870');
      c.fillStyle = grd; c.fillRect(0, 0, w, h);
    });
    const pmrem = new THREE.PMREMGenerator(env.renderer);
    env.tex = pmrem.fromEquirectangular(eq).texture;
    eq.dispose(); pmrem.dispose();
    return env.tex;
  };

  return {
    group: g, env: () => env.tex, ensureEnv, _env: env, net, petals,
    look: () => ({
      backdrop: { name: backdrop.name, w: 26.6, h: 13.3, z: 13.2, tex: [backdropTex.image.width, backdropTex.image.height],
        trees: (backdropTex.image.getContext('2d') || {}).__blossomTrees | 0, blobs: (backdropTex.image.getContext('2d') || {}).__blossomBlobs | 0 },
      sky: { name: sky.name, tex: [domeTex.image.width, domeTex.image.height], petals: (domeTex.image.getContext('2d') || {}).__blossomSkyPetals | 0 },
      crowd: { name: crowd.name, w: 24, h: 3.0, z: 10.6, tex: [crowdTex.image.width, crowdTex.image.height], petals: (crowdTex.image.getContext('2d') || {}).__blossomCrowdPetals | 0 },
      trees: { trunks: trunks.count, canopies: canopies.count, per: CAN_PER },
      petals: { name: petalMesh.name, instances: PETAL_N, calls: 1, t: +petals.t.toFixed(2),
        sample: (() => { const mm = new THREE.Matrix4(); petalMesh.getMatrixAt(0, mm); return [mm.elements[12], mm.elements[13], mm.elements[14]].map((n) => +n.toFixed(2)); })() },
      sheen: { name: sheen.name, mat: +sheen.material.opacity.toFixed(2), color: '#' + sheen.material.color.getHexString() },
      net: { tex: [net.netTex.image.width, net.netTex.image.height], tapeMap: !!net.tapeMesh.material.map, tapeH: 0.078, cell: 8 },
      mat: { tex: [matTex.image.width, matTex.image.height], w: matW, l: matL },
    }),
  };
}
