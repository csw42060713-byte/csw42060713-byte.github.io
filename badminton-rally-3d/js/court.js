/* ============================================================
 * court.js — 체육관 · 코트(13.4×6.1) · 네트 · 관중석 · 조명
 * ============================================================ */
import * as THREE from 'three';
import { COURT } from './config.js?v=1.3b10';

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
  // 금속 프레임 반사용 실내 환경 (어두운 체육관 + 천장 조명)
  return canvasTex(512, 256, (g, w, h) => {
    const grd = g.createLinearGradient(0, 0, 0, h);
    grd.addColorStop(0, '#1a2a26');
    grd.addColorStop(0.45, '#0c1714');
    grd.addColorStop(0.62, '#0a5c3e');
    grd.addColorStop(1, '#071310');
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
    g.fillStyle = 'rgba(214,255,79,0.13)';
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

  /* ---------- 조명 ---------- */
  scene.add(new THREE.HemisphereLight(0xbfe4ff, 0x16382e, 1.05));
  const key = new THREE.DirectionalLight(0xffffff, 2.0);
  key.position.set(-5, 13, 5.5);
  key.target.position.set(0, 0, 0);
  key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024);
  key.shadow.camera.left = -8; key.shadow.camera.right = 8;
  key.shadow.camera.top = 11; key.shadow.camera.bottom = -11;
  key.shadow.camera.near = 1; key.shadow.camera.far = 30;
  key.shadow.bias = -0.0008;
  key.shadow.normalBias = 0.02;
  scene.add(key, key.target);
  const rim = new THREE.DirectionalLight(0x9fd8ff, 0.45);
  rim.position.set(6, 8, -9);
  scene.add(rim);

  const lampA = new THREE.PointLight(0xfff2d8, 90, 22, 2);
  lampA.position.set(-4.5, 8.6, -4);
  const lampB = new THREE.PointLight(0xfff2d8, 90, 22, 2);
  lampB.position.set(4.5, 8.6, 4);
  scene.add(lampA, lampB);
  const courtGlow = new THREE.PointLight(0xd6ff90, 24, 16, 2);
  courtGlow.position.set(0, 7.5, 0);
  scene.add(courtGlow);
  // 양쪽 벽·관중석 워시 — 어두운 벽이 검은 구멍처럼 보이지 않게
  const washBack = new THREE.PointLight(0xbfe0ff, 26, 26, 2);
  washBack.position.set(0, 7.2, 11.5);
  scene.add(washBack);
  const washFront = new THREE.PointLight(0xcfe8ff, 20, 24, 2);
  washFront.position.set(0, 7.2, -11.5);
  scene.add(washFront);

  /* ---------- 바닥 ---------- */
  const floorTex = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#10201c';
    g.fillRect(0, 0, w, h);
    const tile = 64;
    for (let y = 0; y < h; y += tile) {
      for (let x = 0; x < w; x += tile) {
        g.fillStyle = (x / tile + y / tile) % 2 ? '#0f1e1a' : '#122420';
        g.fillRect(x, y, tile, tile);
        g.strokeStyle = 'rgba(255,255,255,0.03)';
        g.strokeRect(x + 0.5, y + 0.5, tile, tile);
      }
    }
    noiseFill(g, w, h, 12);
  }, { repeat: [7, 8] });
  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(34, 40),
    new THREE.MeshStandardMaterial({ map: floorTex, roughness: 0.42, metalness: 0.12, color: 0xa8c0b8 })
  );
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -0.02;
  floor.receiveShadow = true;
  group.add(floor);

  /* ---------- 코트 매트 ---------- */
  const matW = COURT.MAT.x * 2, matL = COURT.MAT.z * 2;
  const matTex = canvasTex(512, 1024, (g, w, h) => {
    const grd = g.createLinearGradient(0, 0, w, h);
    grd.addColorStop(0, '#12734a');
    grd.addColorStop(0.5, '#0f6a44');
    grd.addColorStop(1, '#0c5d3b');
    g.fillStyle = grd; g.fillRect(0, 0, w, h);
    noiseFill(g, w, h, 10);
    // 매트 이음매
    g.strokeStyle = 'rgba(0,0,0,0.18)';
    g.lineWidth = 2;
    for (let i = 1; i < 10; i++) {
      g.beginPath(); g.moveTo(0, (h / 10) * i); g.lineTo(w, (h / 10) * i); g.stroke();
    }
  });
  const mat = new THREE.Mesh(
    new THREE.PlaneGeometry(matW, matL),
    new THREE.MeshStandardMaterial({ map: matTex, roughness: 0.62, metalness: 0.02 })
  );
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
  const wallMat = new THREE.MeshStandardMaterial({ color: 0x12241f, roughness: 0.88, metalness: 0.05 });
  const wallBack = new THREE.Mesh(new THREE.PlaneGeometry(30, 12), wallMat);
  wallBack.position.set(0, 6, -13.6);
  group.add(wallBack);
  const wallFront = wallBack.clone();
  wallFront.position.set(0, 6, 13.6);
  wallFront.rotation.y = Math.PI;
  group.add(wallFront);
  const wallL = new THREE.Mesh(new THREE.PlaneGeometry(28, 12), wallMat);
  wallL.position.set(-13.5, 6, 0);
  wallL.rotation.y = Math.PI / 2;
  group.add(wallL);
  const wallR = wallL.clone();
  wallR.position.set(13.5, 6, 0);
  wallR.rotation.y = -Math.PI / 2;
  group.add(wallR);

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
    new THREE.PlaneGeometry(12, 3),
    new THREE.MeshBasicMaterial({ map: bannerTex, transparent: true, opacity: 0.9 })
  );
  banner.position.set(0, 6.6, -13.5);
  group.add(banner);

  // 광고 보드 (코트 주변)
  const adTex = canvasTex(1024, 128, (g, w, h) => {
    g.fillStyle = '#0e2c22'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#d6ff4f';
    g.font = '800 58px -apple-system, "Apple SD Gothic Neo", sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('SHUTTLE  ·  RALLY  ·  SMASH', w / 2, h / 2);
  });
  const adMat = new THREE.MeshStandardMaterial({ map: adTex, emissive: 0x2a4a2a, emissiveIntensity: 0.35, roughness: 0.7, side: THREE.DoubleSide });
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

  // 관중석 단
  const standMat = new THREE.MeshStandardMaterial({ color: 0x142622, roughness: 0.85 });
  const seatGeo = new THREE.BoxGeometry(0.46, 0.4, 0.42);
  const seatMat = new THREE.MeshStandardMaterial({ color: 0x1d5c47, roughness: 0.8 });
  const rows = 5, perRow = 26;
  const seats = new THREE.InstancedMesh(seatGeo, seatMat, rows * perRow * 2);
  let si = 0;
  const tmpC = new THREE.Color();
  const colors = [0x1d5c47, 0x226b52, 0x1a4f3e, 0x2a7a5d];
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
  const crowdCols = [0x27384a, 0x3b2b3a, 0x2c3a2a, 0x3d3226, 0x22303d, 0x362b33];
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
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshStandardMaterial({ color: 0x0b1714, roughness: 1 }));
  ceil.rotation.x = Math.PI / 2;
  ceil.position.y = 10.5;
  group.add(ceil);
  const trussMat = new THREE.MeshStandardMaterial({ color: 0x18211e, metalness: 0.5, roughness: 0.5 });
  for (let i = -2; i <= 2; i++) {
    const truss = new THREE.Mesh(new THREE.BoxGeometry(26, 0.18, 0.18), trussMat);
    truss.position.set(0, 9.6, i * 4.4);
    group.add(truss);
  }
  const lightPanelMat = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xffffff, emissiveIntensity: 3.2, toneMapped: false });
  const coneMat = new THREE.MeshBasicMaterial({ color: 0xdff0ff, transparent: true, opacity: 0.045, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
  for (let i = -1; i <= 1; i++) {
    for (let j = -1; j <= 1; j++) {
      const x = i * 5.6, z = j * 5.2;
      const panel = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.09, 0.62), lightPanelMat);
      panel.position.set(x, 9.48, z);
      group.add(panel);
      const housing = new THREE.Mesh(new THREE.BoxGeometry(2.9, 0.24, 0.9), trussMat);
      housing.position.set(x, 9.68, z);
      group.add(housing);
      // 광원 콘은 화면에서 얼룩처럼 보여 생략 (조명 패널 + 포인트 라이트로 충분)
    }
  }

  /* ---------- 소품 ---------- */
  // 심판 의자
  const chairMat = new THREE.MeshStandardMaterial({ color: 0x1b2a33, metalness: 0.45, roughness: 0.45 });
  const chair = new THREE.Group();
  const seat = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.08, 0.45), chairMat);
  seat.position.y = 1.35;
  chair.add(seat);
  const back = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.6, 0.06), chairMat);
  back.position.set(0, 1.66, 0.2);
  chair.add(back);
  for (const px of [-0.2, 0.2]) {
    for (const pz of [-0.18, 0.18]) {
      const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 1.3, 8), chairMat);
      leg.position.set(px, 0.65, pz);
      chair.add(leg);
    }
  }
  chair.position.set(4.5, 0, 1.1);
  chair.rotation.y = -Math.PI / 2;
  group.add(chair);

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

  // 파 엔드 대형 배너 + 대회 보드
  const wallBanner = new THREE.Mesh(
    new THREE.PlaneGeometry(5.2, 1.5),
    new THREE.MeshBasicMaterial({ map: bannerTex, transparent: true, opacity: 0.42 })
  );
  wallBanner.position.set(0, 8.4, 13.55);
  wallBanner.rotation.y = Math.PI;
  group.add(wallBanner);

  const ledTex = canvasTex(1024, 256, (g, w, h) => {
    g.fillStyle = '#07110d'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#d6ff4f';
    g.font = '900 120px -apple-system, "Apple SD Gothic Neo", sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('SMASH RALLY 3D', w / 2, h * 0.40);
    g.fillStyle = '#9fb3ab';
    g.font = '600 46px -apple-system, "Apple SD Gothic Neo", sans-serif';
    g.fillText('1 : 1  SINGLES  ·  GYM  COURT  A', w / 2, h * 0.74);
  });
  const led = new THREE.Mesh(new THREE.PlaneGeometry(4.6, 1.15), new THREE.MeshBasicMaterial({ map: ledTex, transparent: true, opacity: 0.62 }));
  led.position.set(0, 5.9, 13.4);
  led.rotation.y = Math.PI;
  group.add(led);

  // 벽면 라임 라인 (아레나 감성)
  const stripMat = new THREE.MeshBasicMaterial({ color: 0x8fbf3a, transparent: true, opacity: 0.32 });
  [[13.5, Math.PI], [-13.5, 0]].forEach(([z, ry]) => {
    const strip = new THREE.Mesh(new THREE.PlaneGeometry(17, 0.08), stripMat);
    strip.position.set(0, 3.2, z);
    strip.rotation.y = ry;
    group.add(strip);
  });

  return { group, envRT, key };
}
