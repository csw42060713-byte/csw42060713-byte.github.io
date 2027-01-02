/* ============================================================
 * shuttle.js — 셔틀콕 3D (코르크 + 깃털 스커트) · 잔상 트레일 · 착지 링
 * ============================================================ */
import * as THREE from 'three';
import { RacketTrail } from './racket.js?v=1.29.22';
import { registerCanvasRepaint } from './canvasreg.js?v=1.29.22';

/* v1.28.2 — 밝은 네트 테이프·흰 벽을 지날 때 흰 셔틀이 완전히 묻히던 문제:
 *  가운데는 투명하고 가장자리만 어두운 '테두리 링' 텍스처를 셔틀 뒤에 깔아
 *  어떤 배경에서도 윤곽이 남게 합니다(셔틀 자체 색은 그대로). */
function rimSprite() {
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const paint = (g) => {
    try { g.clearRect(0, 0, 64, 64); } catch (e) { /* 무시 */ }
    const grd = g.createRadialGradient(32, 32, 10, 32, 32, 31);
    grd.addColorStop(0, 'rgba(20,40,55,0)');
    grd.addColorStop(0.62, 'rgba(20,40,55,0)');
    grd.addColorStop(0.82, 'rgba(16,34,48,0.85)');
    grd.addColorStop(1, 'rgba(16,34,48,0)');
    g.fillStyle = grd;
    g.fillRect(0, 0, 64, 64);
  };
  paint(c.getContext('2d'));
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  registerCanvasRepaint(() => { paint(c.getContext('2d')); t.needsUpdate = true; });
  return t;
}

function glowSprite() {
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const paint = (g) => {
    try { g.clearRect(0, 0, 64, 64); } catch (e) { /* 무시 */ }
    const grd = g.createRadialGradient(32, 32, 0, 32, 32, 32);
    grd.addColorStop(0, 'rgba(255,255,255,0.9)');
    grd.addColorStop(0.3, 'rgba(255,255,255,0.35)');
    grd.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = grd;
    g.fillRect(0, 0, 64, 64);
  };
  paint(c.getContext('2d'));
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  registerCanvasRepaint(() => { paint(c.getContext('2d')); t.needsUpdate = true; });
  return t;
}

/* v1.28.37 — 예상 궤적 아크용 둥근 점 텍스처(가운데 밝고 가장자리 부드럽게 사라짐) */
function arcDotTex() {
  const c = document.createElement('canvas');
  c.width = c.height = 32;
  const paint = (g) => {
    try { g.clearRect(0, 0, 32, 32); } catch (e) { /* 무시 */ }
    const grd = g.createRadialGradient(16, 16, 1, 16, 16, 15);
    grd.addColorStop(0, 'rgba(255,255,255,1)');
    grd.addColorStop(0.55, 'rgba(255,255,255,0.92)');
    grd.addColorStop(0.82, 'rgba(255,255,255,0.35)');
    grd.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = grd;
    g.fillRect(0, 0, 32, 32);
  };
  paint(c.getContext('2d'));
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  registerCanvasRepaint(() => { paint(c.getContext('2d')); t.needsUpdate = true; });
  return t;
}
const ARC_MAX = 64;
const ARC_LINE_MAX = 128;

/* v1.28.66 — 리얼 셔틀콕 텍스처: 코르크 가죽 질감 + 16깃 깃털 결/줄기.
 *  Cone/Cylinder 의 UV 가 둘레를 u 0..1 로 감으므로 16칸(깃뿌리 16개) × 각 칸에
 *  깃축(줄기) 1개 + 좌우 깃가지 결 + 칸 경계 그림자를 그려 넣습니다. */
function featherTex() {
  const w = 512, h = 128, n = 16;
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const paint = (g) => {
    try { g.clearRect(0, 0, w, h); } catch (e) { /* 무시 */ }
    /* 바탕: 깃털 안쪽 밝은 크림 → 끝부분 흰색 */
    const bg = g.createLinearGradient(0, 0, 0, h);
    bg.addColorStop(0, '#f6f2e4');
    bg.addColorStop(0.55, '#ffffff');
    bg.addColorStop(1, '#eef3f0');
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    const cw = w / n;
    for (let i = 0; i < n; i++) {
      const x0 = i * cw;
      /* 깃 사이 경계 홈(살짝 어두운 선) */
      g.fillStyle = 'rgba(70,92,84,0.28)';
      g.fillRect(x0, 0, 1.4, h);
      g.fillStyle = 'rgba(70,92,84,0.10)';
      g.fillRect(x0 + 1.4, 0, 3, h);
      /* 깃축(줄기) — 깃 끝 쪽으로 가늘게 */
      const cx = x0 + cw * 0.5;
      const sg = g.createLinearGradient(0, 0, 0, h);
      sg.addColorStop(0, 'rgba(186,176,148,0.95)');
      sg.addColorStop(1, 'rgba(228,224,208,0.55)');
      g.strokeStyle = sg; g.lineWidth = 2.2;
      g.beginPath(); g.moveTo(cx, 0); g.lineTo(cx, h); g.stroke();
      /* 깃가지 결 — 줄기에서 양쪽으로 비스듬히 뻗는 미세 선 */
      g.lineWidth = 1;
      g.strokeStyle = 'rgba(150,162,158,0.34)';
      for (let y = 6; y < h; y += 7) {
        const len = cw * 0.42;
        g.beginPath(); g.moveTo(cx, y); g.lineTo(cx + len, y + 5); g.stroke();
        g.beginPath(); g.moveTo(cx, y); g.lineTo(cx - len, y + 5); g.stroke();
      }
      /* 깃 끝의 옅은 회색 테두리(깃털 끝 질감) */
      g.fillStyle = 'rgba(205,214,212,0.5)';
      g.fillRect(x0 + 2, h - 4, cw - 4, 4);
    }
  };
  paint(c.getContext('2d'));
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  registerCanvasRepaint(() => { paint(c.getContext('2d')); t.needsUpdate = true; });
  return t;
}
function corkTex() {
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const paint = (g) => {
    try { g.clearRect(0, 0, 64, 64); } catch (e) { /* 무시 */ }
    g.fillStyle = '#f4ecdb'; g.fillRect(0, 0, 64, 64);
    for (let i = 0; i < 110; i++) {
      g.fillStyle = 'rgba(196,176,142,' + (0.18 + Math.random() * 0.25) + ')';
      g.beginPath(); g.arc(Math.random() * 64, Math.random() * 64, 0.6 + Math.random() * 1.4, 0, Math.PI * 2); g.fill();
    }
    /* 가죽 랩 이음선 */
    g.strokeStyle = 'rgba(160,140,110,0.45)'; g.lineWidth = 1.5;
    g.beginPath(); g.moveTo(0, 32); g.lineTo(64, 32); g.stroke();
  };
  paint(c.getContext('2d'));
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  registerCanvasRepaint(() => { paint(c.getContext('2d')); t.needsUpdate = true; });
  return t;
}

export class ShuttleView {
  constructor(scene) {
    this.scene = scene;
    this.group = new THREE.Group();

    const corkMat = new THREE.MeshStandardMaterial({ color: 0xffffff, map: corkTex(), roughness: 0.58, metalness: 0.02 });
    const cork = new THREE.Mesh(new THREE.SphereGeometry(0.0135, 14, 10), corkMat);
    cork.position.y = 0.018;
    cork.scale.set(1, 1.06, 1);
    cork.castShadow = true;
    this.group.add(cork);
    /* v1.29.22 — 체육관 흰 네트 테이프·밝은 해변 하늘 위에서도 흰 코르크가 묻히지 않게 얇은 어두운 테두리(뒷면 확장 껍질 1콜) */
    const corkRim = new THREE.Mesh(cork.geometry, new THREE.MeshBasicMaterial({ color: 0x0c1014, side: THREE.BackSide, toneMapped: false }));
    corkRim.position.copy(cork.position);
    corkRim.scale.set(1.34, 1.42, 1.34);
    corkRim.castShadow = false;
    this.group.add(corkRim);
    this.corkRim = corkRim;
    /* v1.28.66 — 코르크 래핑 빨간 띠 + 깃털 묶음 띠 */
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.0128, 0.0128, 0.0034, 14), new THREE.MeshStandardMaterial({ color: 0xd2453a, roughness: 0.7 }));
    band.position.y = 0.0105;
    this.group.add(band);
    const collar = new THREE.Mesh(new THREE.CylinderGeometry(0.0118, 0.0132, 0.006, 14), new THREE.MeshStandardMaterial({ color: 0xefe6d2, roughness: 0.85 }));
    collar.position.y = 0.0055;
    this.group.add(collar);

    /* v1.28.66 — 16깃 깃털 스커트: 코르크 쪽이 좁고 뒤로 갈수록 넓어지는 실제 셔틀 실루엣.
     *  UV 둘레 16칸 = 깃뿌리 16개에 1:1로 맞춰 깃털 결 텍스처를 입힙니다. */
    const featherMat = new THREE.MeshStandardMaterial({
      color: 0xffffff, map: featherTex(), roughness: 0.9, metalness: 0, transparent: true, opacity: 0.97,
      side: THREE.DoubleSide, emissive: 0xffffff, emissiveIntensity: 0.12,
    });
    const SK_TOP = 0.0108, SK_BOT = 0.0305, SK_H = 0.066, SK_Y = -0.022;
    const skirt = new THREE.Mesh(new THREE.CylinderGeometry(SK_TOP, SK_BOT, SK_H, 16, 1, true), featherMat);
    skirt.position.y = SK_Y;
    skirt.castShadow = true;
    this.group.add(skirt);
    /* 16개 깃축(줄기) — InstancedMesh 1콜로 묶어 기존 10개 개별 메시보다 드로우콜을 줄입니다 */
    const dr = SK_BOT - SK_TOP;
    const ribLen = Math.hypot(SK_H, dr) + 0.002;
    const ribGeo = new THREE.CylinderGeometry(0.00055, 0.00085, ribLen, 3);
    const ribMat = new THREE.MeshStandardMaterial({ color: 0xfffdf2, roughness: 0.85, transparent: true, opacity: 0.72 });
    const ribs = new THREE.InstancedMesh(ribGeo, ribMat, 16);
    const _m4 = new THREE.Matrix4(), _q = new THREE.Quaternion(), _p = new THREE.Vector3(), _s = new THREE.Vector3(1, 1, 1), _d = new THREE.Vector3(), _up = new THREE.Vector3(0, 1, 0);
    const rMid = (SK_TOP + SK_BOT) * 0.5;
    for (let i = 0; i < 16; i++) {
      const a = (i / 16) * Math.PI * 2;
      _p.set(Math.cos(a) * rMid, SK_Y, Math.sin(a) * rMid);
      _d.set(Math.cos(a) * dr, -SK_H, Math.sin(a) * dr).normalize();
      _q.setFromUnitVectors(_up, _d);
      _m4.compose(_p, _q, _s);
      ribs.setMatrixAt(i, _m4);
    }
    ribs.instanceMatrix.needsUpdate = true;
    this.group.add(ribs);
    this.ribs = ribs;
    // 깃털 끝 띠 링
    const rim = new THREE.Mesh(
      new THREE.TorusGeometry(SK_BOT - 0.001, 0.0014, 5, 24),
      new THREE.MeshStandardMaterial({ color: 0xf4f6f2, roughness: 0.82, emissive: 0xffffff, emissiveIntensity: 0.16 })
    );
    rim.rotation.x = Math.PI / 2;
    rim.position.y = SK_Y - SK_H * 0.5;
    this.group.add(rim);

    const glow = new THREE.Sprite(new THREE.SpriteMaterial({
      map: glowSprite(), color: 0xffffff, transparent: true, opacity: 0.45,
      blending: THREE.AdditiveBlending, depthWrite: false, depthTest: true,
    }));
    glow.scale.setScalar(0.12);
    this.group.add(glow);
    this.glow = glow;

    /* v1.26.1 — 시인성: 밝은 벽·천장을 배경으로 흰 셔틀콕이 묻히지 않게,
     *  셔틀 뒤에 아주 옅은 어두운 후광을 깔아 윤곽을 잡아 줍니다.
     *  (가산 합성인 glow 와 달리 일반 알파라 배경이 밝을수록 대비가 생깁니다) */
    const shade = new THREE.Sprite(new THREE.SpriteMaterial({
      map: glowSprite(), color: 0x123040, transparent: true, opacity: 0.30,
      depthWrite: false, depthTest: true,
    }));
    shade.scale.setScalar(0.155);
    shade.position.z = -0.012;
    this.group.add(shade);
    this.shade = shade;

    /* v1.28.2 — 어두운 '테두리 링' 한 겹 더 (흰 배경에서도 윤곽 유지) */
    const rimRing = new THREE.Sprite(new THREE.SpriteMaterial({
      map: rimSprite(), color: 0xffffff, transparent: true, opacity: 0.62,
      depthWrite: false, depthTest: true,
    }));
    rimRing.scale.setScalar(0.115);
    rimRing.position.z = -0.014;
    this.group.add(rimRing);
    this.rimRing = rimRing;

    /* v1.26.2 — 해변처럼 배경이 아주 밝은 코트에서는 후광을 조금 더 진하게,
     *  나이트 네온처럼 어두운 코트에서는 옅게 (court.js 의 shadeBoost 값) */
    this._shadeBoost = 1;

    // 바닥 그림자
    this.shadow = new THREE.Mesh(
      new THREE.CircleGeometry(0.055, 20),
      new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.28, depthWrite: false })
    );
    this.shadow.rotation.x = -Math.PI / 2;
    scene.add(this.shadow);

    this.trail = new RacketTrail(scene, '#ffd24a');
    this.trail.maxAge = 0.34;
    this.trail.N = 26;
    this.trail.widthScale = 3.4;
    this.trail.mat.opacity = 0.78;
    /* v1.28.2 — 궤적 꼬리를 가산(빛) 합성에서 일반 합성으로 바꿉니다.
     *  가산은 밝은 천장·맨 벽을 지날 때 배경과 함께 날아가 궤적이 사라졌습니다
     *  (기준 영상의 노란 궤적처럼 항상 또렷하게 남도록 호박색·일반 합성·굵기 상향). */
    this.trail.mat.blending = THREE.NormalBlending;
    this.trail.mat.needsUpdate = true;
    scene.add(this.group);
    this.group.visible = false;

  /* v1.28.2 — 착지 링 시인성: 가산(빛) 합성 라임은 초록 코트 위에서 배경과 섞여
   *  거의 보이지 않았습니다(특히 해변 스킨의 밝은 모래). 이제 호박색 불투명 링 +
   *  어두운 윤곽 링을 겹쳐 어떤 코트에서도 한눈에 읽히게 합니다(기준 영상의 오렌지 링).
   *  v1.28.5 — 해변 스킨 모래·청록 매트에서도 한눈에 구분되도록 이중 윤곽(바깥·안쪽
   *  짙은 테두리)을 두르고, 톤매핑을 끄고(toneMapped:false), 해변에서는 링 색을 더 진한
   *  주황으로 올리며 내부 링·점 펄스 대비를 강화합니다. */
  this._ringBoost = 1;
  this.ringMat = new THREE.MeshBasicMaterial({ color: 0xffc12e, transparent: true, opacity: 0.85, depthWrite: false, side: THREE.DoubleSide, toneMapped: false });
    this.ring = new THREE.Mesh(new THREE.RingGeometry(0.445, 0.525, 56), this.ringMat);
    this.ring.rotation.x = -Math.PI / 2;
    this.ring.position.y = 0.012;
    this.ring.visible = false;
    scene.add(this.ring);
    this.ringEdgeMat = new THREE.MeshBasicMaterial({ color: 0x0b1a24, transparent: true, opacity: 0.32, depthWrite: false, side: THREE.DoubleSide, toneMapped: false });
    this.ringEdge = new THREE.Mesh(new THREE.RingGeometry(0.530, 0.592, 56), this.ringEdgeMat);
    this.ringEdge.rotation.x = -Math.PI / 2;
    this.ringEdge.position.y = 0.0118;
    this.ringEdge.visible = false;
    scene.add(this.ringEdge);
    /* v1.28.5 — 안쪽 어두운 윤곽: 밝은 링 안쪽과 섬유 사이를 갈라 이중 윤곽을 만듭니다 */
    this.ringEdgeInMat = new THREE.MeshBasicMaterial({ color: 0x0b1a24, transparent: true, opacity: 0.24, depthWrite: false, side: THREE.DoubleSide, toneMapped: false });
    this.ringEdgeIn = new THREE.Mesh(new THREE.RingGeometry(0.404, 0.448, 56), this.ringEdgeInMat);
    this.ringEdgeIn.rotation.x = -Math.PI / 2;
    this.ringEdgeIn.position.y = 0.0117;
    this.ringEdgeIn.visible = false;
    scene.add(this.ringEdgeIn);
    /* v1.28.36 — 낙하지점 링 대비 강화: 기준 영상(Pure Badminton)처럼 밝은 흰-노랑 윤곽을
     *  금색 링 바깥톱니에 한 겹 더해 초록 코트·모래·네온 스킨 어디서나 한눈에 보이게 합니다. */
    this.ringGlowMat = new THREE.MeshBasicMaterial({ color: 0xfff7dc, transparent: true, opacity: 0.85, depthWrite: false, side: THREE.DoubleSide, toneMapped: false });
    this.ringGlow = new THREE.Mesh(new THREE.RingGeometry(0.516, 0.548, 56), this.ringGlowMat);
    this.ringGlow.rotation.x = -Math.PI / 2;
    this.ringGlow.position.y = 0.0122;
    this.ringGlow.visible = false;
    scene.add(this.ringGlow);
    /* v1.28.66 — 과녁 타깃 링: 바깥 4방향 눈금(십자 조준) + 안쪽 불스아이 링으로 입체감·시인성 강화.
     *  모두 바닥(y≈0.012)에 눕고 반투명이라 플레이어·상대 시야를 가리지 않습니다. */
    this.tickMat = new THREE.MeshBasicMaterial({ color: 0xfff7dc, transparent: true, opacity: 0.9, depthWrite: false, side: THREE.DoubleSide, toneMapped: false });
    this.ticks = [];
    for (let i = 0; i < 4; i++) {
      const tk = new THREE.Mesh(new THREE.RingGeometry(0.606, 0.668, 8, 1, i * Math.PI / 2 - 0.16, 0.32), this.tickMat);
      tk.rotation.x = -Math.PI / 2;
      tk.position.y = 0.0126;
      tk.visible = false;
      scene.add(tk);
      this.ticks.push(tk);
    }
    this.bullMat = new THREE.MeshBasicMaterial({ color: 0xfff7dc, transparent: true, opacity: 0.95, depthWrite: false, side: THREE.DoubleSide, toneMapped: false });
    this.bull = new THREE.Mesh(new THREE.RingGeometry(0.085, 0.125, 28), this.bullMat);
    this.bull.rotation.x = -Math.PI / 2;
    this.bull.position.y = 0.0128;
    this.bull.visible = false;
    scene.add(this.bull);
    this.dot = new THREE.Mesh(new THREE.CircleGeometry(0.07, 16), this.ringMat.clone());
    this.ringEdgeIn.renderOrder = 0;
    this.dot.rotation.x = -Math.PI / 2;
    this.dot.visible = false;
    scene.add(this.dot);
    // 안쪽 가이드 링 — 바깥 링과 이중으로 그려 착지점을 한눈에 (v1.10)
    this.innerMat = this.ringMat.clone();
    this.inner = new THREE.Mesh(new THREE.RingGeometry(0.215, 0.245, 40), this.innerMat);
    this.inner.rotation.x = -Math.PI / 2;
    this.inner.position.y = 0.0115;
    this.inner.visible = false;
    scene.add(this.inner);

    // 타이밍 수축 링 — 떨어지는 시간에 맞춰 줄어듭니다
    this.timeMat = new THREE.MeshBasicMaterial({
      color: 0xffffff, transparent: true, opacity: 0, depthWrite: false,
      side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    });
    this.timing = new THREE.Mesh(new THREE.RingGeometry(0.9, 0.965, 48), this.timeMat);
    this.timing.rotation.x = -Math.PI / 2;
    this.timing.position.y = 0.013;
    this.timing.visible = false;
    scene.add(this.timing);

    // 세로 기둥 — 1인칭에서도 착지 지점이 보이게
    this.beamMat = new THREE.MeshBasicMaterial({
      color: 0xd6ff4f, transparent: true, opacity: 0, depthWrite: false,
      blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    });
    this.beam = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.05, 1.05, 12, 1, true), this.beamMat);
    this.beam.position.y = 0.525;
    this.beam.visible = false;
    scene.add(this.beam);

    /* v1.28.37 — 예상 궤적 예고선(가이드 ON일 때만): 지금 셔틀 위치에서 낙하점까지
     *  실제 물리 시뮬레이션 경로를 은은하게 잇습니다. 한 드로우콜.
     *  v1.29.22 — 기준 영상의 가는 노란 포물선처럼: 얇은 연속 선(Line) + 미세한 노란 비즈(Points)로 정리.
     *  기존의 굵은 주황 점선은 셔틀 잔상·낙하 링과 겹쳐 지저분했습니다. */
    this.arcMat = new THREE.PointsMaterial({
      map: arcDotTex(), color: 0xffe14d, size: 0.062, sizeAttenuation: true, transparent: true,
      opacity: 0, depthWrite: false, depthTest: true, toneMapped: false, blending: THREE.NormalBlending,
    });
    this.arcPos = new Float32Array(ARC_MAX * 3);
    const arcGeo = new THREE.BufferGeometry();
    arcGeo.setAttribute('position', new THREE.BufferAttribute(this.arcPos, 3));
    arcGeo.setDrawRange(0, 0);
    this.arc = new THREE.Points(arcGeo, this.arcMat);
    this.arc.frustumCulled = false;
    this.arc.visible = false;
    this.arc.renderOrder = 1;
    scene.add(this.arc);
    /* v1.29.22 — 얇은 노란 포물선 본체(연속선). 가는 점선 사이를 이어 '궤적 선'으로 읽히게 합니다. */
    this.arcLineMat = new THREE.LineBasicMaterial({ color: 0xffe14d, transparent: true, opacity: 0, depthWrite: false, depthTest: true, toneMapped: false });
    this.arcLinePos = new Float32Array(ARC_LINE_MAX * 3);
    const arcLineGeo = new THREE.BufferGeometry();
    arcLineGeo.setAttribute('position', new THREE.BufferAttribute(this.arcLinePos, 3));
    arcLineGeo.setDrawRange(0, 0);
    this.arcLine = new THREE.Line(arcLineGeo, this.arcLineMat);
    this.arcLine.frustumCulled = false;
    this.arcLine.visible = false;
    this.arcLine.renderOrder = 1;
    scene.add(this.arcLine);
    this.arcIn = true;

    this._q = new THREE.Quaternion();
    this._up = new THREE.Vector3(0, 1, 0);
    this._dir = new THREE.Vector3();
    this._p = new THREE.Vector3();
    this._tPrev = new THREE.Vector3();
    this._tMid = new THREE.Vector3();
    this._tHas = false;
    this._wq = new THREE.Quaternion();
    this.t = 0;
    this.tumble = 0;
    this.vis = new THREE.Vector3();
    this.warpT = 0;
    this.warpDur = 0;
  }

  setShadeBoost(k) {
    if (!this.shade) return;
    const kk = Math.max(0.4, Math.min(2.2, k || 1));
    this._shadeBoost = kk;
    /* v1.28.46 — 밝은 체육관 천장·흰 관중석 배경(1인칭 고공 셔틀 실측 Δ16)에서도 윤곽이 서게
     *  어두운 후광·테두리 링을 한 단계 진하게(체육관 0.38→0.46 · 0.62→0.74 · 테두리 링 크기 0.115→0.126). */
    this.shade.material.opacity = Math.min(0.70, 0.46 * kk);
    this.shade.scale.setScalar(0.178 * (0.94 + 0.26 * kk));
    if (this.rimRing) {
      this.rimRing.material.opacity = Math.min(0.92, 0.74 * (0.9 + 0.14 * kk));
      this.rimRing.scale.setScalar(0.126);
    }
  }

  /* v1.28.5 — 스킨별 낙하지점 링 대비(해변 1.55 · 체육관/네온 1) */
  setRingBoost(k) {
    this._ringBoost = Math.max(1, Math.min(1.8, k || 1));
  }

  /* v1.29.22 — 스킨별 궤적 예고선 색·세기·굵기 조정(기본: 노란 포물선 #ffe14d · 1배).
   *  나이트 네온처럼 어두운 코트는 같은 밝기도 더 강조돼 보이므로 코트별로 맞춥니다. */
  setArcStyle(style) {
    this._arcColor = (style && style.color) || 0xffe14d;
    this._arcMul = Math.max(0.5, Math.min(1.2, (style && style.mul) || 1));
    this._arcSizeMul = Math.max(0.6, Math.min(1.2, (style && style.size) || 1));
  }

  show(at, scale) {
    this.group.visible = true;
    this.group.position.set(at.x, at.y, at.z);
    if (scale) this.group.scale.setScalar(scale);
    this.trail.reset();
    this._tHas = false;   // 새 타구 — 이전 위치와 잊지 않게 선을 긋지 않습니다
    this.warpT = 0;
    this.vis.copy(this.group.position);
  }

  /* v1.24 — 온라인에서 상대 타구가 도착해 공이 다른 자리로 옮겨갈 때, 한 프레임에
   *  튀지 않고 90ms 동안 짧게 미끄러져 새 위치로 붙습니다(순간이동 감소). */
  /* v1.24 — 온라인에서 상대 타구가 도착해 공이 다른 자리로 옮겨갈 때, 한 프레임에
   *  튀지 않고 90ms 동안 짧게 미끄러져 새 위치로 붙습니다(순간이동 감소). */
  showWarp(at, scale, ms) {
    const from = this.group.position.clone();
    this.show(at, scale);
    const d = from.distanceTo(this.group.position);
    if (d > 0.3 && d < 14) {
      this.vis.copy(from);
      this.warpDur = (ms == null ? 90 : ms) / 1000;
      this.warpT = this.warpDur;
    }
  }

  warp(ms) {
    this.vis.copy(this.group.position);
    this.warpT = (ms == null ? 90 : ms) / 1000;
    this.warpDur = this.warpT;
  }

  /* v1.20 — 구질별 잔상 색·높비: 스매시는 따뜻하고 진하게, 드롭·푸시는 열은 콕색으로 */
  setShot(kind) {
    /* v1.28.37 — 샷별 궤적 시인성 구분: 주황(스매시) · 하늘-하양(수비 커트) · 크림(헤어핀) · 열은 호박(드롭) */
    const hard = kind === 'smash' || kind === 'jumpSmash' || kind === 'jumpCut' || kind === 'kill';
    const cutK = kind === 'cut';
    const hairK = kind === 'hairpin' || kind === 'crossHairpin' || kind === 'net';
    const soft = kind === 'drop' || kind === 'crossDrop' || kind === 'jumpDrop';
    let col = '#ffc63a', w = 3.6, op = 0.78, tk = 'normal';
    /* v1.28.57 — 잔상 강화: 스매시는 골드-화이트로 더 굵고 길게, 드라이브는 라임-화이트 궤적 */
    if (hard) { col = '#ffe36a'; w = 5.8; op = 1.0; tk = 'smash'; }
    else if (kind === 'drive') { col = '#e6ffb0'; w = 4.0; op = 0.88; tk = 'drive'; }
    else if (cutK) { col = '#aeeeff'; w = 2.7; op = 0.80; tk = 'cut'; }
    else if (hairK) { col = '#fff1c6'; w = 2.3; op = 0.72; tk = 'hairpin'; }
    else if (soft) { col = '#ffd873'; w = 3.2; op = 0.78; tk = 'drop'; }
    this.trail.setColor(col);
    this.trail.widthScale = w;
    this.trail.mat.opacity = op;
    this.trailKind = tk;
  }
  hide() {
    this.group.visible = false;
    this.ring.visible = false;
    this.dot.visible = false;
    this.inner.visible = false;
    if (this.ringEdge) this.ringEdge.visible = false;
    if (this.ringEdgeIn) this.ringEdgeIn.visible = false;
    if (this.ringGlow) this.ringGlow.visible = false;
    if (this.ticks) this.ticks.forEach((tk) => { tk.visible = false; });
    if (this.bull) this.bull.visible = false;
    if (this.arc) this.arc.visible = false;
    if (this.arcLine) this.arcLine.visible = false;
    this.timing.visible = false;
    this.beam.visible = false;
    this.trail.reset();
    this.shadow.visible = false;
  }

  update(dt, s) {
    this.t += dt;
    if (!s) { this.shadow.visible = false; return; }
    this.group.visible = true;
    if (this.warpT > 0) {
      this.warpT = Math.max(0, this.warpT - dt);
      const k = 1 - Math.exp(-34 * dt);
      this.vis.x += (s.x - this.vis.x) * k;
      this.vis.y += (s.y + 0.005 - this.vis.y) * k;
      this.vis.z += (s.z - this.vis.z) * k;
      if (this.warpT <= 0) this.vis.set(s.x, s.y + 0.005, s.z);
      this.group.position.copy(this.vis);
    } else {
      this.group.position.set(s.x, s.y + 0.005, s.z);
      this.vis.copy(this.group.position);
    }
    const sp = Math.hypot(s.vx, s.vy, s.vz);
    if (sp > 0.6) {
      this._dir.set(s.vx, s.vy, s.vz).normalize();
      this._q.setFromUnitVectors(this._up, this._dir);
      // 살짝 흔들리는 깃털 느낌
      const wob = s.letCord ? Math.sin(this.t * 26) * 0.5 : Math.sin(this.t * 9) * (sp > 20 ? 0.16 : 0.05);
      this._wq.setFromAxisAngle(this._dir, wob);
      this.group.quaternion.slerp(this._q.premultiply(this._wq), 1 - Math.exp(-26 * dt));
    } else if (s.landed) {
      // 바닥에 떨어져 눕기
      this._dir.set(s.vx, -0.2, s.vz);
      if (this._dir.lengthSq() < 0.01) this._dir.set(0, 0.2, 1);
      this._dir.normalize();
      this._q.setFromUnitVectors(this._up, this._dir);
      this.group.quaternion.slerp(this._q, 1 - Math.exp(-9 * dt));
    }
    /* v1.20 — 먼 공도 눈에 잡히게 발광을 조금 키웠습니다(과하지 않게 상한 유지) */
    this.glow.material.opacity = 0.42 + Math.min(0.16, sp / 120);
    this.glow.scale.setScalar(0.22 + Math.min(0.16, s.y * 0.02));

    this._p.set(s.x, s.y, s.z);
    /* v1.20 — 궤적 잔상: 예전엔 6m/s 이상만 남아 느린 드롭·푸시는 궤적이 사라졌습니다.
     *  이제 2.4m/s 부터 짧게 남고, 빠를수록 길고 진해집니다.
     *  프레임이 밀리는 기기에서도 선이 끊기지 않게 프레임 사이를 보간해 점을 넣습니다. */
    const tNow = performance.now() / 1000;
    if (!s.landed) {
      this.trail.maxAge = 0.15 + Math.min(0.24, sp * 0.0062) + (this.trailKind === 'smash' ? 0.10 : (this.trailKind === 'drive' ? 0.04 : 0));
      if (sp > 2.4) {
        const stg = Math.min(1.5, 0.45 + sp / 40);
        if (this._tHas) {
          const gap = this._tPrev.distanceTo(this._p);
          if (gap > 0.11) {
            const n = Math.min(8, Math.floor(gap / 0.11));
            for (let i = 1; i <= n; i++) {
              this._tMid.copy(this._tPrev).lerp(this._p, i / (n + 1));
              this.trail.push(this._tMid, tNow - dt * (1 - i / (n + 1)), stg);
            }
          }
        }
        this.trail.push(this._p, tNow, stg);
      }
      this._tPrev.copy(this._p);
      this._tHas = true;
    } else {
      this._tHas = false;
    }
    this.trail.update(tNow);

    // 그림자
    this.shadow.visible = true;
    this.shadow.position.set(s.x, 0.006, s.z);
    const k = Math.max(0, 1 - s.y / 6);
    this.shadow.scale.setScalar(0.7 + k * 0.9);
    this.shadow.material.opacity = 0.1 + k * 0.22;
  }

  setLanding(x, z, inCourt, alpha, timeLeft, camDist) {
    if (alpha <= 0.02) {
      this.ring.visible = false;
      this.dot.visible = false;
      this.inner.visible = false;
      this.ringEdge.visible = false;
      this.ringEdgeIn.visible = false;
      this.ringGlow.visible = false;
      if (this.ticks) this.ticks.forEach((tk) => { tk.visible = false; });
      if (this.bull) this.bull.visible = false;
      this.timing.visible = false;
      this.beam.visible = false;
      return;
    }
    this.ring.visible = true;
    this.dot.visible = true;
    this.inner.visible = true;
    this.ringEdge.visible = true;
    this.ringEdgeIn.visible = true;
    this.ringGlow.visible = true;
    this.ring.position.set(x, 0.012, z);
    this.dot.position.set(x, 0.011, z);
    this.inner.position.set(x, 0.0115, z);
    this.ringEdge.position.set(x, 0.0118, z);
    this.ringEdgeIn.position.set(x, 0.0117, z);
    this.ringGlow.position.set(x, 0.0122, z);
    /* v1.28.5 — 밝은 해변 스킨(모래·청록 매트)에서는 링을 더 진한 주황으로,
     *  이중 윤곽과 내부 펄스를 더 강하게 해 한눈에 구분되게 합니다. */
    const eb = Math.max(0, Math.min(1, ((this._ringBoost || 1) - 1) / 0.55));
    const c = inCourt ? (eb > 0.5 ? 0xff6a12 : 0xffc12e) : (eb > 0.5 ? 0xff2626 : 0xff5f5f);
    this.ringMat.color.setHex(c);
    this.dot.material.color.setHex(c);
    this.innerMat.color.setHex(c);
    const pulse = 1 + Math.sin(this.t * 6) * (0.045 + 0.03 * eb);
    this.ring.scale.setScalar(pulse);
    this.inner.scale.setScalar(2 - pulse);
    this.ringEdge.scale.setScalar(pulse);
    this.ringEdgeIn.scale.setScalar(2 - pulse);
    this.ringGlow.scale.setScalar(pulse);
    this.ringMat.opacity = (0.90 + 0.08 * eb) * alpha;
    this.ringGlowMat.color.setHex(inCourt ? 0xfff7dc : 0xffd6d6);
    this.ringGlowMat.opacity = (0.78 + 0.14 * eb) * alpha;
    this.innerMat.opacity = (0.46 + 0.26 * eb + 0.10 * eb * Math.sin(this.t * 6 + Math.PI)) * alpha;
    this.dot.material.opacity = (0.88 + 0.10 * eb) * alpha;
    this.ringEdgeMat.opacity = (0.36 + 0.56 * eb) * alpha;
    this.ringEdgeInMat.opacity = (0.22 + 0.52 * eb) * alpha;
    /* v1.28.66 — 과녁 눈금 4방향 + 안쪽 불스아이 (pulse·eb 계산 뒤에 적용) */
    if (this.ticks) {
      for (let i = 0; i < this.ticks.length; i++) {
        const tk = this.ticks[i];
        tk.visible = true;
        tk.position.set(x, 0.0126, z);
        tk.scale.setScalar(pulse);
      }
      this.tickMat.color.setHex(inCourt ? 0xfff7dc : 0xffd6d6);
      this.tickMat.opacity = (0.84 + 0.14 * eb) * alpha;
    }
    if (this.bull) {
      this.bull.visible = true;
      this.bull.position.set(x, 0.0128, z);
      this.bull.scale.setScalar(2 - pulse);
      this.bullMat.color.setHex(inCourt ? 0xffffff : 0xffd6d6);
      this.bullMat.opacity = (0.80 + 0.16 * eb) * alpha;
    }

    // 타이밍 링 — 남은 시간이 줄수록 바깥에서 안으로 조여듭니다
    const t = Math.max(0, Math.min(2.6, timeLeft == null ? 1.2 : timeLeft));
    const k = Math.max(0.16, Math.min(1, t / 1.5));
    this.timing.visible = true;
    this.timing.position.set(x, 0.013, z);
    this.timing.scale.setScalar(0.5 + k * 1.0);
    this.timeMat.color.setHex(c);
    this.timeMat.opacity = (0.12 + (1 - k) * 0.3) * alpha;

    // 세로 빛기둥 — 1인칭에서 콕 위치를 알려주되, 코앞에 떨어질 때 화면을 덮지 않게 거리로 감쇠
    const nearK = camDist == null ? 1 : Math.max(0, Math.min(1, (camDist - 0.9) / 1.9));
    this.beam.visible = nearK > 0.02;
    this.beam.position.set(x, 0.525, z);
    this.beamMat.color.setHex(c);
    this.beamMat.opacity = (0.07 + (1 - k) * 0.10) * alpha * nearK;
    this.beam.scale.setScalar(1 + (1 - k) * 0.2);
  }

  /* v1.29.22 — 예상 궤적 아크. pts: [[x,y,z],...] (현재 셔틀 위치 → 낙하점), alpha: 가이드 강도.
   *  얇은 노란 연속선(Line) + 그 위에 미세한 노란 비즈(Points) — 기준 영상의 가는 포물선. */
  setGuideArc(pts, alpha, inCourt) {
    if (!this.arc) return;
    if (!pts || pts.length < 2 || !(alpha > 0.02)) {
      if (this.arc.visible) this.arc.visible = false;
      if (this.arcLine && this.arcLine.visible) this.arcLine.visible = false;
      return;
    }
    const n0 = pts.length;
    const n = Math.min(ARC_LINE_MAX, n0);
    const lpos = this.arcLinePos;
    for (let i = 0; i < n; i++) {
      const pt = pts[n === n0 ? i : Math.round((i * (n0 - 1)) / (n - 1))];
      lpos[i * 3] = pt[0]; lpos[i * 3 + 1] = pt[1]; lpos[i * 3 + 2] = pt[2];
    }
    this.arcLine.geometry.attributes.position.needsUpdate = true;
    this.arcLine.geometry.setDrawRange(0, n);
    /* 비즈는 듬성듬성(선 위의 작은 점) — 궤적 방향을 한눈에 따라가게 */
    const stride = Math.max(1, Math.round((n - 1) / (ARC_MAX - 1)));
    let nb = 0;
    for (let i = 0; i < n && nb < ARC_MAX; i += stride) {
      const pt = pts[n === n0 ? i : Math.round((i * (n0 - 1)) / (n - 1))];
      this.arcPos[nb * 3] = pt[0]; this.arcPos[nb * 3 + 1] = pt[1]; this.arcPos[nb * 3 + 2] = pt[2];
      nb++;
    }
    /* 마지막(낙하지점) 비즈는 항상 포함해 링과 맞물리게 */
    if (nb < ARC_MAX && (n - 1) % stride !== 0) {
      const pt = pts[n - 1];
      this.arcPos[nb * 3] = pt[0]; this.arcPos[nb * 3 + 1] = pt[1]; this.arcPos[nb * 3 + 2] = pt[2];
      nb++;
    }
    this.arc.geometry.attributes.position.needsUpdate = true;
    this.arc.geometry.setDrawRange(0, nb);
    this.arcIn = !!inCourt;
    /* 노란 포물선(코트 안 #ffe14d · 네온은 골드 #ffd45a · 밖은 경고 적색) — 가이드 강도에 비례해 진하게 */
    /* v1.29.22 — 예고선 세기를 낙하 링과 같은 가이드 강도(alpha)에 그대로 비례시킵니다:
     *  초보(0.95) 0.88/0.66 · 중수(0.70) 0.65/0.49 · 고수(0.28) 0.26/0.20 · 선수(0.10) 0.10/0.08.
     *  직전 버전은 고정 하한(0.34/0.24)이 있어 고수·선수에서도 링(0.25/0.09)보다 예고선이 훨씬 진했습니다. */
    const col = inCourt ? (this._arcColor || 0xffe14d) : 0xff5a4a;
    const am = inCourt ? (this._arcMul || 1) : 1;
    this.arcMat.color.setHex(col);
    this.arcLineMat.color.setHex(col);
    this.arcMat.opacity = Math.min(0.88, Math.max(0.10, 0.93 * alpha)) * am;
    this.arcLineMat.opacity = Math.min(0.66, Math.max(0.08, 0.70 * alpha)) * am;
    this.arcMat.size = (0.048 + 0.017 * Math.min(1, alpha / 0.95)) * (inCourt ? (this._arcSizeMul || 1) : 1) + 0.004 * Math.sin(this.t * 6);
    this.arc.visible = true;
    this.arcLine.visible = true;
  }
}
