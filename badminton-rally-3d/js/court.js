/* ============================================================
 * court.js — 체육관 · 코트(13.4×6.1) · 네트 · 관중석 · 조명
 * ============================================================ */
import * as THREE from 'three';
import { COURT } from './config.js?v=1.26.1';

const TAU = Math.PI * 2;

export function canvasTex(w, h, draw, opts) {
  opts = opts || {};
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d');
  draw(g, w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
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

export function buildGym(scene, renderer) {
  const group = new THREE.Group();
  scene.add(group);

  const env = envTexture();
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envRT = pmrem.fromEquirectangular(env);
  scene.environment = envRT.texture;
  env.dispose();
  pmrem.dispose();

  /* ---------- 조명 (v1.26 — 밝고 산똻한 실내 체육관) ---------- */
  scene.add(new THREE.HemisphereLight(0xf4fbff, 0xd8e6dc, 1.12));
  const key = new THREE.DirectionalLight(0xffffff, 2.15);
  key.position.set(-5, 13, 5.5);
  key.target.position.set(0, 0, 0);
  key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024);
  key.shadow.camera.left = -8; key.shadow.camera.right = 8;
  key.shadow.camera.top = 11; key.shadow.camera.bottom = -11;
  key.shadow.camera.near = 1; key.shadow.camera.far = 30;
  key.shadow.bias = -0.0008;
  key.shadow.normalBias = 0.02;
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
  const courtGlow = new THREE.PointLight(0xe6ffc0, 30, 16, 2);
  courtGlow.position.set(0, 7.5, 0);
  scene.add(courtGlow);
  // 양쪽 벽·관중석 워시 — 밝은 벽을 고르게 밝혀 음영이 죽지 않게
  const washBack = new THREE.PointLight(0xf2fbff, 34, 28, 2);
  washBack.position.set(0, 7.2, 11.5);
  scene.add(washBack);
  const washFront = new THREE.PointLight(0xf7fcff, 30, 26, 2);
  washFront.position.set(0, 7.2, -11.5);
  scene.add(washFront);

  /* ---------- 바닥 ---------- */
  const floorTex = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#dfe8ec';
    g.fillRect(0, 0, w, h);
    const tile = 64;
    for (let y = 0; y < h; y += tile) {
      for (let x = 0; x < w; x += tile) {
        g.fillStyle = (x / tile + y / tile) % 2 ? '#d7e2e8' : '#e8f0f4';
        g.fillRect(x, y, tile, tile);
        g.strokeStyle = 'rgba(90,120,135,0.10)';
        g.strokeRect(x + 0.5, y + 0.5, tile, tile);
      }
    }
    noiseFill(g, w, h, 8);
  }, { repeat: [7, 8] });
  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(34, 40),
    new THREE.MeshStandardMaterial({ map: floorTex, roughness: 0.5, metalness: 0.06, color: 0xf4fbfe })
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
    const grd = g.createLinearGradient(0, 0, w, h);
    grd.addColorStop(0, '#f4f8f5');
    grd.addColorStop(0.5, '#e9efeb');
    grd.addColorStop(1, '#dee6e1');
    g.fillStyle = grd; g.fillRect(0, 0, w, h);
    noiseFill(g, w, h, 10);
    // 매트 이음매
    g.strokeStyle = 'rgba(0,0,0,0.14)';
    g.lineWidth = 2;
    for (let i = 1; i < 10; i++) {
      g.beginPath(); g.moveTo(0, (h / 10) * i); g.lineTo(w, (h / 10) * i); g.stroke();
    }
  });
  const matMat = new THREE.MeshStandardMaterial({ map: matTex, roughness: 0.62, metalness: 0.02, color: 0x1a6b47 });
  const mat = new THREE.Mesh(new THREE.PlaneGeometry(matW, matL), matMat);
  mat.rotation.x = -Math.PI / 2;
  mat.position.y = 0.002;
  mat.receiveShadow = true;
  group.add(mat);

  /* ---------- 라인 ---------- */
  const lineMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.5, metalness: 0, emissive: 0xffffff, emissiveIntensity: 0.12 });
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

  /* ---------- 네트 ---------- */
  const netGroup = new THREE.Group();
  const postMat = new THREE.MeshStandardMaterial({ color: 0x20262b, roughness: 0.35, metalness: 0.7 });
  [-COURT.POST_X, COURT.POST_X].forEach((x) => {
    const post = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.045, COURT.NET_POST + 0.02, 14), postMat);
    post.position.set(x, (COURT.NET_POST + 0.02) / 2, 0);
    post.castShadow = true;
    netGroup.add(post);
    const base = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.26, 0.07, 20), postMat);
    base.position.set(x, 0.035, 0);
    netGroup.add(base);
  });

  // 네트 그물 — 캔버스 텍스처(실제 15mm 망)
  const netTex = canvasTex(1024, 160, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    g.strokeStyle = 'rgba(236,246,242,0.5)';
    g.lineWidth = 0.75;
    const cell = 10;
    for (let x = 0; x <= w; x += cell) {
      g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke();
    }
    for (let y = 0; y <= h; y += cell) {
      g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke();
    }
  });
  netTex.wrapS = netTex.wrapT = THREE.RepeatWrapping;
  netTex.repeat.set(5, 1);
  netTex.anisotropy = 8;
  const netH = COURT.NET_POST - 0.76;
  const netMesh = new THREE.Mesh(
    new THREE.PlaneGeometry(COURT.POST_X * 2, netH, 1, 1),
    new THREE.MeshStandardMaterial({
      map: netTex, transparent: true, alphaTest: 0.04, side: THREE.DoubleSide,
      roughness: 0.85, metalness: 0, depthWrite: false, opacity: 1,
      emissive: 0xbfd8cc, emissiveIntensity: 0.12,
    })
  );
  netMesh.position.set(0, 0.76 + netH / 2, 0);
  netGroup.add(netMesh);

  // 상단 테이프 (가운데가 살짝 높은 프로파일)
  const segs = 48;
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
  const tape = new THREE.Mesh(tapeGeo, new THREE.MeshStandardMaterial({ color: 0xf4f7f3, roughness: 0.55, side: THREE.DoubleSide }));
  tape.castShadow = true;
  netGroup.add(tape);

  // 하단 밴드
  const band = new THREE.Mesh(
    new THREE.BoxGeometry(COURT.POST_X * 2, 0.045, 0.02),
    new THREE.MeshStandardMaterial({ color: 0xe9eee8, roughness: 0.7 })
  );
  band.position.set(0, 0.76, 0);
  netGroup.add(band);

  // 네트 상단 코드
  const cordPts = [];
  for (let i = 0; i <= 40; i++) {
    const x = -COURT.POST_X + (i / 40) * COURT.POST_X * 2;
    const top = COURT.NET_POST + (COURT.NET_CENTER - COURT.NET_POST) * (1 - Math.pow(Math.abs(x) / COURT.POST_X, 2));
    cordPts.push(new THREE.Vector3(x, top + 0.004, 0));
  }
  const cord = new THREE.Line(
    new THREE.BufferGeometry().setFromPoints(cordPts),
    new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.75 })
  );
  netGroup.add(cord);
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
  [[-13.55, 0, 30], [13.55, Math.PI, 30]].forEach(([z, ry, w]) => {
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
      g.font = 'italic 900 46px -apple-system, "Apple SD Gothic Neo", sans-serif';
      g.textBaseline = 'middle';
      g.fillText('SMASH RALLY 3D', 26, h * 0.38);
      g.fillStyle = 'rgba(255,255,255,0.34)';
      g.font = '700 20px -apple-system, sans-serif';
      g.fillText('SHUTTLE LEAGUE', 30, h * 0.75);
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
    g.font = 'italic 900 112px -apple-system, "Apple SD Gothic Neo", sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('SMASH RALLY 3D', w / 2, h / 2 + 6);
    g.strokeStyle = 'rgba(214,255,79,.35)';
    g.lineWidth = 6; g.strokeRect(8, 8, w - 16, h - 16);
  });
  const banner = new THREE.Mesh(
    new THREE.PlaneGeometry(9.6, 2.4),
    // 메뉴 배경에서 브랜드가 두 번 보이지 않도록 은은한 배경 사인으로
    new THREE.MeshBasicMaterial({ map: bannerTex, transparent: true, opacity: 0.3 })
  );
  banner.name = 'rally-banner';
  banner.position.set(0, 6.9, -13.5);
  group.add(banner);

  // 상단 벽면 — 흡음 패널 + LED 라인으로 어두운 벽을 경기장처럼 (v1.10)
  const panelMat = new THREE.MeshStandardMaterial({ color: 0xd5e5ec, roughness: 0.86, metalness: 0.03 });
  const panelGeo = new THREE.BoxGeometry(0.9, 4.6, 0.07);
  for (let i = -6; i <= 6; i++) {
    const pnl = new THREE.Mesh(panelGeo, panelMat);
    pnl.position.set(i * 2.15, 9.0, -13.52);
    group.add(pnl);
    const pnl2 = new THREE.Mesh(panelGeo, panelMat);
    pnl2.position.set(i * 2.15, 9.0, 13.52);
    group.add(pnl2);
  }
  const ledStripMat = new THREE.MeshBasicMaterial({ color: 0xcfeaff, toneMapped: false });
  const ledStripF = new THREE.Mesh(new THREE.BoxGeometry(29, 0.07, 0.05), ledStripMat);
  ledStripF.position.set(0, 11.0, -13.5);
  group.add(ledStripF);
  const ledStripB = ledStripF.clone();
  ledStripB.position.set(0, 10.4, 13.5);
  group.add(ledStripB);
  const sideStripMat = new THREE.MeshBasicMaterial({ color: 0x9fd8ff, toneMapped: false });
  for (const side of [-1, 1]) {
    const strip = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.06, 27), sideStripMat);
    strip.position.set(side * 13.42, 9.6, 0);
    group.add(strip);
  }

  // 광고 보드 (코트 주변)
  const adTex = canvasTex(1024, 128, (g, w, h) => {
    g.fillStyle = '#0e2c22'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#d6ff4f';
    g.font = '800 58px -apple-system, "Apple SD Gothic Neo", sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('SHUTTLE  ·  RALLY  ·  SMASH', w / 2, h / 2);
  });
  const adMat = new THREE.MeshStandardMaterial({ map: adTex, emissive: 0x2a4a2a, emissiveIntensity: 0.35, roughness: 0.7 });
  // 평면 보드 — 상자(Box)를 돌리면 뒷면 UV로 글자가 거울처럼 보입니다
  const adGeo = new THREE.PlaneGeometry(4.2, 0.85);
  [[-4.6, 0.42, -8.3, 0], [0, 0.42, -8.3, 0], [4.6, 0.42, -8.3, 0],
   [-4.6, 0.42, 8.3, Math.PI], [0, 0.42, 8.3, Math.PI], [4.6, 0.42, 8.3, Math.PI],
   [-5.6, 0.42, -2.6, Math.PI / 2], [-5.6, 0.42, 2.6, Math.PI / 2],
   [5.6, 0.42, -2.6, -Math.PI / 2], [5.6, 0.42, 2.6, -Math.PI / 2]].forEach((p) => {
    const ad = new THREE.Mesh(adGeo, adMat);
    ad.position.set(p[0], p[1], p[2]);
    ad.rotation.y = p[3];
    group.add(ad);
  });

  // 스폰서 띠 — 관중석 위 낮은 띠 (경기장 톤을 해치지 않게 어둡게)
  const sponsorTex = canvasTex(1024, 128, (g, w, h) => {
    g.fillStyle = '#0a1712'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#93b07a';
    g.font = '700 46px -apple-system, "Apple SD Gothic Neo", sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('SHUTTLE RALLY LEAGUE  ·  COURT A', w / 2, h / 2 + 2);
    g.strokeStyle = 'rgba(214,255,79,.22)';
    g.lineWidth = 3; g.strokeRect(4, 4, w - 8, h - 8);
  });
  const sponsorMat = new THREE.MeshStandardMaterial({
    map: sponsorTex, emissive: 0x1d3527, emissiveIntensity: 0.18, roughness: 0.85,
  });
  for (const zc of [-13.45, 13.45]) {
    for (const xc of [-7.2, 0, 7.2]) {
      const sp = new THREE.Mesh(new THREE.PlaneGeometry(6.4, 0.72), sponsorMat);
      sp.position.set(xc, 5.30, zc);
      sp.rotation.y = zc > 0 ? Math.PI : 0;
      group.add(sp);
    }
  }

  // 관중석 단
  const standMat = new THREE.MeshStandardMaterial({ color: 0xc9d9e2, roughness: 0.88 });
  const seatGeo = new THREE.BoxGeometry(0.46, 0.4, 0.42);
  const seatMat = new THREE.MeshStandardMaterial({ color: 0x8fb8cf, roughness: 0.78 });
  const rows = 5, perRow = 26;
  const seats = new THREE.InstancedMesh(seatGeo, seatMat, rows * perRow * 2);
  let si = 0;
  const tmpC = new THREE.Color();
  const colors = [0x8fb8cf, 0xa8cbe0, 0x7fabc6, 0xbfd9e8];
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

  // 관중(단순 실루엣) — 좌석 위에 앉은 사람들
  const crowdGeo = new THREE.CapsuleGeometry(0.16, 0.34, 3, 6);
  const crowdMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.95, vertexColors: false });
  const crowdN = 150;
  const crowd = new THREE.InstancedMesh(crowdGeo, crowdMat, crowdN);
  const headGeo = new THREE.SphereGeometry(0.105, 8, 6);
  const headMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9 });
  const heads = new THREE.InstancedMesh(headGeo, headMat, crowdN);
  const crowdCols = [0x5c7290, 0x8a6f7f, 0x6f8a68, 0x9b8a6a, 0x5f7f92, 0x86737f, 0x7f93a8, 0x9aa87f];
  for (let i = 0; i < crowdN; i++) {
    const side = i % 2 ? 1 : -1;
    const r = Math.floor(Math.random() * rows);
    const x = side * (5.3 + r * 0.72);
    const y = 0.42 + r * 0.42 + 0.34;
    const z = -10.3 + Math.random() * 21;
    pos.set(x + (Math.random() - 0.5) * 0.1, y, z);
    q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), side > 0 ? -Math.PI / 2 : Math.PI / 2);
    sc.set(1, 1, 1);
    m4.compose(pos, q, sc);
    crowd.setMatrixAt(i, m4);
    tmpC.setHex(crowdCols[i % crowdCols.length]);
    crowd.setColorAt(i, tmpC);
    pos.y += 0.28;
    m4.compose(pos, q, sc);
    heads.setMatrixAt(i, m4);
    tmpC.setHex(i % 5 === 0 ? 0xd8b48c : 0x2a211c);
    heads.setColorAt(i, tmpC);
  }
  crowd.instanceMatrix.needsUpdate = true;
  if (crowd.instanceColor) crowd.instanceColor.needsUpdate = true;
  heads.instanceMatrix.needsUpdate = true;
  if (heads.instanceColor) heads.instanceColor.needsUpdate = true;
  group.add(crowd, heads);

  // 관중석 계단/난간
  for (let side = -1; side <= 1; side += 2) {
    const rail = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.06, 22), new THREE.MeshStandardMaterial({ color: 0x2b3b36, metalness: 0.6, roughness: 0.4 }));
    rail.position.set(side * 5.15, 0.9, 0);
    group.add(rail);
    const base = new THREE.Mesh(new THREE.BoxGeometry(4.2, 0.42, 22), standMat);
    base.position.set(side * 7.1, 0.21, 0);
    group.add(base);
  }

  /* ---------- 천장 · 조명 ---------- */
  // 실제 경기장 권장 높이(12m) — 클리어·로브가 천장을 뚫지 않도록 넉넉히
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshStandardMaterial({ color: 0xeaf3f8, roughness: 1 }));
  ceil.rotation.x = Math.PI / 2;
  ceil.position.y = 12.0;
  group.add(ceil);
  const trussMat = new THREE.MeshStandardMaterial({ color: 0xb9c9d4, metalness: 0.45, roughness: 0.45 });
  for (let i = -2; i <= 2; i++) {
    const truss = new THREE.Mesh(new THREE.BoxGeometry(26, 0.18, 0.18), trussMat);
    truss.position.set(0, 11.45, i * 4.4);
    group.add(truss);
  }
  const lightPanelMat = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xffffff, emissiveIntensity: 3.2, toneMapped: false });
  const coneMat = new THREE.MeshBasicMaterial({ color: 0xdff0ff, transparent: true, opacity: 0.045, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
  for (let i = -1; i <= 1; i++) {
    for (let j = -1; j <= 1; j++) {
      const x = i * 5.6, z = j * 5.2;
      const panel = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.09, 0.62), lightPanelMat);
      panel.position.set(x, 11.3, z);
      group.add(panel);
      const housing = new THREE.Mesh(new THREE.BoxGeometry(2.9, 0.24, 0.9), trussMat);
      housing.position.set(x, 11.5, z);
      group.add(housing);
      // 광원 콘은 화면에서 얼룩처럼 보여 생략 (조명 패널 + 포인트 라이트로 충분)
    }
  }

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
  for (const z of [9.9, 12.5]) {
    const beam = new THREE.Mesh(new THREE.BoxGeometry(27, 0.15, 0.15), trussHiMat);
    beam.position.set(0, 11.12, z);
    group.add(beam);
    const top = new THREE.Mesh(new THREE.BoxGeometry(27, 0.055, 0.055), trussHiMat);
    top.position.set(0, 11.66, z);
    group.add(top);
    for (let i = -4; i <= 4; i++) {
      const brace = new THREE.Mesh(new THREE.BoxGeometry(0.045, 0.6, 0.045), trussHiMat);
      brace.position.set(i * 3.0, 11.39, z);
      brace.rotation.z = i % 2 ? 0.52 : -0.52;
      group.add(brace);
    }
    for (let i = -3; i <= 3; i++) {
      const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.55, 6), trussHiMat);
      rod.position.set(i * 4.2, 11.83, z);
      group.add(rod);
    }
  }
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
    // 벽면에 번지는 조명 반사광 (흡음 패널 위쪽)
    const wg = new THREE.Sprite(wallHaloMat);
    wg.scale.set(6.2, 6.2, 1);
    wg.position.set(x * 0.94, 10.35, 13.45);
    group.add(wg);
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
  for (const zc of [13.58, -13.58]) {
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
    map: ceilGlowTex, transparent: true, opacity: 0.42, blending: THREE.AdditiveBlending, depthWrite: false,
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
  for (let i = 0; i < 6; i++) {
    const s3 = makeShuttle(1.15);
    s3.position.set(3.5 + (i % 3 - 1) * 0.055, 0.16, 3.5 + (Math.floor(i / 3) - 0.5) * 0.07);
    s3.rotation.z = (Math.random() - 0.5) * 0.5;
    group.add(s3);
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
    g.font = '800 46px -apple-system, "Apple SD Gothic Neo", sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('SMASH RALLY 3D', w / 2, h / 2 + 2);
    g.strokeStyle = 'rgba(255,255,255,0.16)';
    g.lineWidth = 4; g.strokeRect(6, 6, w - 12, h - 12);
  });
  const fenceMat = new THREE.MeshStandardMaterial({
    map: fenceTex, emissive: 0x1b3a2a, emissiveIntensity: 0.35, roughness: 0.62, side: THREE.DoubleSide,
  });
  const fencePostMat = new THREE.MeshStandardMaterial({ color: 0x1a2420, metalness: 0.5, roughness: 0.45 });
  const fenceGeo = new THREE.PlaneGeometry(1.55, 0.72);
  for (const side of [-1, 1]) {
    for (let i = 0; i < 10; i++) {
      const z = -7.2 + i * 1.58;
      const f = new THREE.Mesh(fenceGeo, fenceMat);
      f.position.set(side * 4.18, 0.40, z);
      f.rotation.y = side > 0 ? -Math.PI / 2 : Math.PI / 2;
      group.add(f);
      const post = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.86, 8), fencePostMat);
      post.position.set(side * 4.18, 0.43, z - 0.79);
      group.add(post);
    }
    const rail = new THREE.Mesh(new THREE.BoxGeometry(0.055, 0.045, 15.9), fencePostMat);
    rail.position.set(side * 4.18, 0.80, 0);
    group.add(rail);
  }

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

  /* ---------- 상대편(파 엔드) 관중석 · 배너 ---------- */
  const farSeat = new THREE.InstancedMesh(seatGeo, seatMat, rows * 22);
  let fs = 0;
  for (let r = 0; r < rows; r++) {
    const z = 8.5 + r * 0.72;
    const y = 0.46 + r * 0.42;
    for (let i = 0; i < 22; i++) {
      const x = -7.7 + i * 0.72;
      pos.set(x, y, z);
      q.identity();
      sc.set(1, 1, 1);
      m4.compose(pos, q, sc);
      farSeat.setMatrixAt(fs, m4);
      tmpC.setHex(colors[(r + i) % colors.length]);
      farSeat.setColorAt(fs, tmpC);
      fs++;
    }
  }
  farSeat.instanceMatrix.needsUpdate = true;
  if (farSeat.instanceColor) farSeat.instanceColor.needsUpdate = true;
  group.add(farSeat);
  for (let r = 0; r < rows; r++) {
    const base = new THREE.Mesh(new THREE.BoxGeometry(17, 0.42, 0.7), standMat);
    base.position.set(0, 0.21 + r * 0.42, 8.5 + r * 0.72);
    group.add(base);
  }

  const farCrowdN = 70;
  const farCrowd = new THREE.InstancedMesh(crowdGeo, crowdMat, farCrowdN);
  const farHeads = new THREE.InstancedMesh(headGeo, headMat, farCrowdN);
  for (let i = 0; i < farCrowdN; i++) {
    const r = Math.floor(Math.random() * rows);
    const x = -7.6 + Math.random() * 15.2;
    const y = 0.46 + r * 0.42 + 0.34;
    const z = 8.6 + r * 0.72;
    pos.set(x, y, z);
    q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI);
    sc.set(1, 1, 1);
    m4.compose(pos, q, sc);
    farCrowd.setMatrixAt(i, m4);
    tmpC.setHex(crowdCols[i % crowdCols.length]);
    farCrowd.setColorAt(i, tmpC);
    pos.y += 0.28;
    m4.compose(pos, q, sc);
    farHeads.setMatrixAt(i, m4);
    tmpC.setHex(i % 4 === 0 ? 0xd8b48c : 0x2a211c);
    farHeads.setColorAt(i, tmpC);
  }
  farCrowd.instanceMatrix.needsUpdate = true;
  if (farCrowd.instanceColor) farCrowd.instanceColor.needsUpdate = true;
  farHeads.instanceMatrix.needsUpdate = true;
  if (farHeads.instanceColor) farHeads.instanceColor.needsUpdate = true;
  group.add(farCrowd, farHeads);

  // 파 엔드 대형 배너는 3인칭 시점에서 점수판과 겹쳐 '3D'만 떠 보여서 제거 (LED 보드가 대회 느낌을 냅니다)
  //  ※ v1.8 — 무대 단계마다 LED 문구가 바뀝니다.
  const ledTextures = {};
  const makeLed = (title, sub, accent) => canvasTex(1024, 256, (g, w, h) => {
    g.fillStyle = '#07110d'; g.fillRect(0, 0, w, h);
    g.fillStyle = accent || '#d6ff4f';
    g.font = '900 112px -apple-system, "Apple SD Gothic Neo", sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(title, w / 2, h * 0.40);
    g.fillStyle = '#9fb3ab';
    g.font = '600 44px -apple-system, "Apple SD Gothic Neo", sans-serif';
    g.fillText(sub, w / 2, h * 0.75);
  });
  ledTextures.school = makeLed('SMASH RALLY 3D', 'SCHOOL GYM · COURT A', '#d6ff4f');
  ledTextures.local = makeLed('지역 리그', 'LOCAL LEAGUE · ROUND 8', '#8fe1ff');
  ledTextures.national = makeLed('전국 대회', 'NATIONAL OPEN · COURT 1', '#ffd84a');
  ledTextures.arena = makeLed('ARENA NIGHT', 'SMASH RALLY 3D · ROUND 16', '#c6f24e');
  ledTextures.champ = makeLed('체전 결승', 'FINAL · CENTER COURT', '#f2c14e');
  const ledMat = new THREE.MeshBasicMaterial({ map: ledTextures.school, transparent: true, opacity: 0.62 });
  const led = new THREE.Mesh(new THREE.PlaneGeometry(4.6, 1.0), ledMat);
  led.position.set(0, 4.3, 13.4);
  led.rotation.y = Math.PI;
  group.add(led);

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
      mat: 0x1d7d52, wall: 0xc3d7e0, line: 0xffffff, lineE: 0.1, seat: 0x9cc3d8,
      crowd: 54, far: 28, led: 'school', ledOp: 0.34, key: 2.2, glow: 0xe8ffc8, glowI: 26,
      lamp: 0xfffaf0, lampI: 112, fog: 0xd6e6ee, spot: 0, gold: false, strip: 0.14,
    },
    local: {
      mat: 0x1b7a50, wall: 0xbcd3de, line: 0xffffff, lineE: 0.12, seat: 0x8fbad6,
      crowd: 88, far: 44, led: 'local', ledOp: 0.44, key: 2.3, glow: 0xdfffc4, glowI: 27,
      lamp: 0xfffdf6, lampI: 116, fog: 0xd6e6ee, spot: 0, gold: false, strip: 0.18,
    },
    national: {
      mat: 0x1f62a4, wall: 0xb5cedb, line: 0xffffff, lineE: 0.16, seat: 0x8ab2d6,
      crowd: 116, far: 56, led: 'national', ledOp: 0.56, key: 2.38, glow: 0xcfeaff, glowI: 28,
      lamp: 0xf4fbff, lampI: 118, fog: 0xd2e2f0, spot: 0, gold: false, strip: 0.24,
    },
    arena: {
      mat: 0x1f4f88, wall: 0xaec7d8, line: 0xffffff, lineE: 0.18, seat: 0x7fa6c8,
      crowd: 150, far: 70, led: 'arena', ledOp: 0.66, key: 2.45, glow: 0xd8f0ff, glowI: 28,
      lamp: 0xf6fcff, lampI: 122, fog: 0xcfe0ee, spot: 0.1, gold: false, strip: 0.3,
    },
    champ: {
      mat: 0x177063, wall: 0xb8d3ca, line: 0xfff8de, lineE: 0.2, seat: 0x93c2b0,
      crowd: 150, far: 70, led: 'champ', ledOp: 0.72, key: 2.52, glow: 0xfff2c8, glowI: 30,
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
    courtGlow.color.setHex(th.glow);
    courtGlow.intensity = th.glowI;
    if (scene.fog && scene.fog.color) scene.fog.color.setHex(th.fog);
    if (crowd) crowd.count = th.crowd;
    if (heads) heads.count = th.crowd;
    if (farCrowd) farCrowd.count = th.far;
    if (farHeads) farHeads.count = th.far;
    stripMat.opacity = th.strip;
    spotGroup.visible = th.spot > 0;
    spots.forEach((s) => { s.baseOp = th.spot; s.mat.opacity = th.spot; });
    goldGroup.visible = !!th.gold;
    banner.material.opacity = th.gold ? 0.45 : 0.3;
    return stageId;
  }

  function updateStage(dt) {
    if (!spotGroup.visible) return;
    for (const s of spots) {
      s.phase += dt * 0.55;
      s.cone.rotation.z = -s.x * 0.012 + Math.sin(s.phase) * 0.05;
      s.cone.rotation.x = s.z * 0.012 + Math.cos(s.phase * 0.8) * 0.04;
      s.mat.opacity = s.baseOp * (0.75 + Math.sin(s.phase * 1.6) * 0.25);
    }
  }

  // 벽면 라임 라인 (아레나 감성)
  const stripMat = new THREE.MeshBasicMaterial({ color: 0x8fbf3a, transparent: true, opacity: 0.32 });
  [[13.5, Math.PI], [-13.5, 0]].forEach(([z, ry]) => {
    const strip = new THREE.Mesh(new THREE.PlaneGeometry(17, 0.08), stripMat);
    strip.position.set(0, 3.2, z);
    strip.rotation.y = ry;
    group.add(strip);
  });

  return { group, envRT, key, setStage, updateStage, stage: () => stageId, themes: Object.keys(STAGE_THEME) };
}
