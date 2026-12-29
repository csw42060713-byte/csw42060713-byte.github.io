/* ============================================================
 * racket.js — 내장 라켓 스킨을 3D 로 (프레임·거트·그립·스텐실·참·효과)
 *  1인칭 스윙 리그: 오버헤드/언더/백핸드 모션, 헤드 궤적 트레일
 * ============================================================ */
import * as THREE from 'three';
import { BODIES, partColor, partColor2, partRow, FX_STYLE, EVOLVE, evoStage } from './config.js?v=1.28.73';
import { canvasTex } from './court.js?v=1.28.73';

const UP = new THREE.Vector3(0, 1, 0);
/* v1.28.23 — 1인칭 팔 갱신용 재사용 버퍼 */
const _uaElbow = new THREE.Vector3(), _uaMid = new THREE.Vector3(), _uaDir = new THREE.Vector3(), _uaSlv = new THREE.Vector3();

/* ---------- 텍스처 ---------- */
function stringTexture(cfg) {
  const col = partColor('string', cfg.string);
  const st = partRow('stencil', cfg.stencil);
  const sCol = st ? st[2] : '#ffffff';
  return canvasTex(256, 320, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    /* v1.28.52 — 거트 결을 헤드 타원 안으로 클립(평면 네 모서리로 줄이 삐져나오지 않게) */
    g.save();
    g.beginPath();
    g.ellipse(w / 2, h / 2, w * 0.47, h * 0.47, 0, 0, Math.PI * 2);
    g.clip();
    g.strokeStyle = col;
    g.globalAlpha = 0.92;
    g.lineWidth = 1.15;
    const step = 6.4;
    for (let x = 0; x <= w; x += step) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
    g.globalAlpha = 0.75;
    for (let y = 0; y <= h; y += step) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
    g.globalAlpha = 1;
    if (cfg.stencil && cfg.stencil !== 'none') {
      g.strokeStyle = sCol;
      g.fillStyle = sCol;
      g.lineWidth = 7;
      g.lineCap = 'round';
      g.lineJoin = 'round';
      const cx = w / 2, cy = h / 2;
      const P = (pts) => {
        g.beginPath();
        pts.forEach((p, i) => {
          const x = cx + p[0] * w * 0.5, y = cy + p[1] * h * 0.5;
          if (i) g.lineTo(x, y); else g.moveTo(x, y);
        });
        g.stroke();
      };
      if (cfg.stencil === 'x') { P([[-0.34, -0.26], [0.34, 0.26]]); P([[0.34, -0.26], [-0.34, 0.26]]); }
      else if (cfg.stencil === 'bolt') P([[0.1, -0.5], [-0.24, 0.02], [0.02, 0.02], [-0.1, 0.5], [0.3, -0.04], [0.04, -0.04], [0.1, -0.5]]);
      else if (cfg.stencil === 'crown') P([[-0.4, 0.22], [-0.4, -0.2], [-0.17, 0.03], [0, -0.34], [0.17, 0.03], [0.4, -0.2], [0.4, 0.22], [-0.4, 0.22]]);
      else if (cfg.stencil === 'shuttle') { P([[-0.28, -0.34], [0.28, -0.34], [0.13, 0.12], [-0.13, 0.12], [-0.28, -0.34]]); P([[0, 0.42], [0, 0.16]]); }
      else if (cfg.stencil === 'wing') {
        /* 스피드 윙 — 헤드 양옆으로 뻗은 두 깃 날개(거트 면 안쪽으로 줄인 좌표) */
                [1, -1].forEach((s) => {
          P([[s * 0.07, -0.06], [s * 0.53, -0.62], [s * 0.92, -0.78], [s * 0.48, -0.10], [s * 0.07, -0.06]]);
          P([[s * 0.07, 0.13], [s * 0.48, -0.06], [s * 0.83, 0.19], [s * 0.40, 0.36], [s * 0.07, 0.13]]);
        });
      }
      else if (cfg.stencil === 'feather') {
        /* v1.28.52 — 깃털 아크: 화이트 아크 세 겹(셔틀 깃털 곡선) + 끝마다 라임 깃꼬리(보조색) */
        const lime = partColor2('stencil', 'feather') || '#c6f24e';
        const fk = { cx: w / 2, cy: h * 0.48, wx: w * 0.44, wy: h * 0.42 };
        const FP = (p) => [fk.cx + p[0] * fk.wx, fk.cy + p[1] * fk.wy];
        const arcs = [
          { a: [-0.78, 0.16], c: [0.00, -1.02], b: [0.78, 0.16], w: 8 },
          { a: [-0.62, 0.50], c: [0.00, -0.48], b: [0.62, 0.50], w: 6 },
          { a: [-0.44, 0.76], c: [0.00, 0.00], b: [0.44, 0.76], w: 5 },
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
        g.strokeStyle = sCol;
      }
      else if (cfg.stencil === 'emerald_crest' || cfg.stencil === 'cobalt_crest' || cfg.stencil === 'crimson_crest' || cfg.stencil === 'violet_crest') {
        /* 에메랄드·코발트·크림슨·바이올렛 크레스트 — 방패 판 + 밝은 테두리 + V자 날개 아크 두 겹.
         *  방패 좌표를 헤드 면에 맞게 줄여 그리고, 색은 각 파츠(판 색 · 테두리 보조색)를 씁니다. */
                const white = partColor2('stencil', cfg.stencil) || '#e9fff6';
        const kx = w / 2, ky = h * 0.48, kw = w * 0.39, kh = h * 0.34;
        const C = (p) => [kx + p[0] * kw, ky + p[1] * kh];
        const plate = [[-0.44, -0.50], [0.44, -0.50], [0.44, -0.06], [0.30, 0.20], [0, 0.52], [-0.30, 0.20], [-0.44, -0.06]];
        g.beginPath();
        plate.forEach((p, i) => { const q = C(p); if (i) g.lineTo(q[0], q[1]); else g.moveTo(q[0], q[1]); });
        g.closePath();
        const a0 = g.globalAlpha;
        g.globalAlpha = a0 * 0.86;
        g.fill();
        g.globalAlpha = a0;
        g.strokeStyle = white;
        g.lineWidth = 5;
        g.stroke();
        g.strokeStyle = white;
        g.lineWidth = 9;
        [[[-0.36, -0.24], [0, 0.02], [0.36, -0.24]]].forEach((arc) => {
          g.beginPath();
          arc.forEach((p, i) => { const q = C(p); if (i) g.lineTo(q[0], q[1]); else g.moveTo(q[0], q[1]); });
          g.stroke();
        });
        g.lineWidth = 6;
        g.beginPath();
        [[-0.26, 0.12], [0, 0.32], [0.26, 0.12]].forEach((p, i) => { const q = C(p); if (i) g.lineTo(q[0], q[1]); else g.moveTo(q[0], q[1]); });
        g.stroke();
      }
      else if (cfg.stencil === 'star' || cfg.stencil === 'starcrown') {
        const starPts = [];
        for (let i = 0; i < 10; i++) {
          const r = (i % 2 === 0) ? 0.46 : 0.2;
          const a = -Math.PI / 2 + (i * Math.PI) / 5;
          starPts.push([Math.cos(a) * r, Math.sin(a) * r + 0.02]);
        }
        starPts.push(starPts[0]);
        P(starPts);
        if (cfg.stencil === 'starcrown') {
          g.lineWidth = 4;
          for (let i = 0; i < 4; i++) {
            const a = -Math.PI / 2 + (i - 1.5) * 0.5;
            P([[Math.cos(a) * 0.62, Math.sin(a) * 0.62], [Math.cos(a) * 0.78, Math.sin(a) * 0.78]]);
          }
        }
      }
    }
    g.restore();
  });
}

function gripTexture(cfg) {
  const c1 = partColor('grip', cfg.grip);
  const c2 = partColor2('grip', cfg.grip);
  return canvasTex(128, 512, (g, w, h) => {
    g.fillStyle = c1;
    g.fillRect(0, 0, w, h);
    if (cfg.grip === 'twotone' && c2) {
      g.fillStyle = c2;
      const band = 26;
      for (let y = 0; y < h; y += band * 2) g.fillRect(0, y, w, band);
    } else if (cfg.grip === 'neon2tone' && c2) {
      g.save();
      g.strokeStyle = c2; g.lineWidth = 14;
      for (let i = -h; i < w + h; i += 26) {
        g.beginPath(); g.moveTo(i, 0); g.lineTo(i + h, h); g.stroke();
      }
      g.restore();
    } else if (cfg.grip === 'towel' || cfg.grip === 'white' || cfg.grip === 'mintcushion' || cfg.grip === 'cobalt_towel' || cfg.grip === 'crimson_towel' || cfg.grip === 'emerald_towel') {
      /* 민트 쿠션·코발트/크림슨/에메랄드 타월은 타월 결 — 말랑한 논슬립 오버그립으로 보이게 */
            g.globalAlpha = 0.1;
      g.fillStyle = '#000';
      for (let y = 0; y < h; y += 3) g.fillRect(0, y, w, 1);
      g.globalAlpha = 1;
    } else {
      // 오버그립 감김
      g.globalAlpha = 0.22;
      g.strokeStyle = '#000';
      g.lineWidth = 2;
      for (let i = -h; i < w + h; i += 12) {
        g.beginPath(); g.moveTo(i, 0); g.lineTo(i + h * 0.45, h); g.stroke();
      }
      g.globalAlpha = 1;
    }
    if (cfg.initial) {
      g.save();
      g.translate(w * 0.5, h * 0.12);
      g.rotate(-Math.PI / 2);
      g.fillStyle = 'rgba(255,255,255,0.92)';
      g.font = '900 26px "Apple SD Gothic Neo", "Noto Sans KR", "Noto Sans CJK KR", Arial, "Liberation Sans", sans-serif';
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      g.fillText(String(cfg.initial).slice(0, 6), 0, 0);
      g.restore();
    }
  });
}

/* ---------- 라켓 모델 ---------- */
export function buildRacketModel(cfg) {
  const body = BODIES[cfg.body] || BODIES.power77;
  const frameCol = partColor('frame', cfg.frame);
  const isMetal = /onyx|gold|ice|emerald|violet|rose|teal|copper|silver|celestia|navy/.test(cfg.frame);
  /* v1.26 — 밋밋한 민자 라켓 → 실제 카본 라켓 질감.
   *  프레임에 카본 직조(사선 트윌) 텍스처와 금속 광택, 그로멧·범퍼가드·그립 감김
   *  줄무늬를 더해 커스텀 라켓처럼 보이게 했습니다. */
  const carbonTex = canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = '#ffffff';
    g.fillRect(0, 0, w, h);
    // 사선 트윌 직조
    g.strokeStyle = 'rgba(0,0,0,0.16)';
    g.lineWidth = 3;
    for (let i = -h; i < w + h; i += 10) {
      g.beginPath(); g.moveTo(i, 0); g.lineTo(i + h, h); g.stroke();
    }
    g.strokeStyle = 'rgba(255,255,255,0.30)';
    g.lineWidth = 1.2;
    for (let i = -h; i < w + h; i += 10) {
      g.beginPath(); g.moveTo(i + 4, 0); g.lineTo(i + h + 4, h); g.stroke();
    }
    g.strokeStyle = 'rgba(0,0,0,0.08)';
    g.lineWidth = 1;
    for (let y = 0; y < h; y += 12) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
  }, { repeat: [3, 5] });
  const frameMat = new THREE.MeshStandardMaterial({
    color: frameCol,
    map: carbonTex,
    metalness: isMetal ? 0.72 : 0.3,
    roughness: isMetal ? 0.3 : 0.55,
    envMapIntensity: isMetal ? 1.6 : 0.9,
  });
  const accentMat = new THREE.MeshStandardMaterial({
    color: new THREE.Color(frameCol).lerp(new THREE.Color('#ffffff'), 0.42),
    metalness: 0.7, roughness: 0.3,
  });
  // 금속 광택 하이라이트(프레임 위얇은 선) — 방향광을 받아 한 줄로 반짝입니다
  const glossMat = new THREE.MeshStandardMaterial({
    color: new THREE.Color(frameCol).lerp(new THREE.Color('#ffffff'), 0.72),
    metalness: 0.95, roughness: 0.12, envMapIntensity: 2.1,
  });
  const gripMat = new THREE.MeshStandardMaterial({ map: gripTexture(cfg), roughness: 0.82, metalness: 0.02 });
  const buttMat = new THREE.MeshStandardMaterial({ color: 0x101314, roughness: 0.6 });

  const g = new THREE.Group();
  const gripLen = body.gripLen;
  const coneLen = 0.028;
  const headLen = body.ry * 2;
  const shaftLen = Math.max(0.16, 0.676 - gripLen - coneLen - headLen);

  // 그립
  const grip = new THREE.Mesh(new THREE.CylinderGeometry(body.gripR, body.gripR * 0.99, gripLen, 14, 1, false), gripMat);
  grip.position.y = gripLen / 2;
  g.add(grip);
  const butt = new THREE.Mesh(new THREE.CylinderGeometry(body.gripR * 1.12, body.gripR * 1.12, 0.014, 14), buttMat);
  butt.position.y = 0.006;
  g.add(butt);

  // 콘 + 샤프트
  const cone = new THREE.Mesh(new THREE.CylinderGeometry(body.shaftR, body.gripR * 1.01, coneLen, 14), frameMat);
  cone.position.y = gripLen + coneLen / 2;
  g.add(cone);
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(body.shaftR * 0.94, body.shaftR, shaftLen, 12), frameMat);
  shaft.position.y = gripLen + coneLen + shaftLen / 2;
  g.add(shaft);

  const headBottom = gripLen + coneLen + shaftLen;
  const headCY = headBottom + body.ry;

  /* v1.26 — 그립 감김 띠: 타월·오버그립이 한 바퀴씩 감긴 모양 (3줄) */
  for (let i = 0; i < 4; i++) {
    const ring = new THREE.Mesh(
      new THREE.TorusGeometry(body.gripR * 0.995, body.gripR * 0.10, 6, 20),
      new THREE.MeshStandardMaterial({ color: new THREE.Color(partColor('grip', cfg.grip)).multiplyScalar(0.86), roughness: 0.95, metalness: 0 })
    );
    ring.rotation.x = Math.PI / 2;
    ring.position.y = gripLen * (0.16 + i * 0.22);
    g.add(ring);
  }
  // 엉덩이캡 로고 링 (버트 캡)
  const buttRing = new THREE.Mesh(
    new THREE.TorusGeometry(body.gripR * 1.02, 0.0022, 6, 24),
    glossMat
  );
  buttRing.rotation.x = Math.PI / 2;
  buttRing.position.y = 0.014;
  g.add(buttRing);

  // T-조인트
  const tj = new THREE.Mesh(new THREE.BoxGeometry(body.tJoint, 0.05, body.shaftR * 2.1), frameMat);
  tj.position.y = headBottom + 0.018;
  g.add(tj);

  // 헤드 프레임 (타원 튜브)
  const pts = [];
  const N = 64;
  for (let i = 0; i < N; i++) {
    const a = (i / N) * Math.PI * 2;
    pts.push(new THREE.Vector3(Math.cos(a) * body.rx, headCY + Math.sin(a) * body.ry, 0));
  }
  const curve = new THREE.CatmullRomCurve3(pts, true, 'catmullrom', 0.4);
  const hoop = new THREE.Mesh(new THREE.TubeGeometry(curve, 96, body.hoop, 8, true), frameMat);
  g.add(hoop);
  // 프레임 안쪽 어깨(두께감)
  const hoop2 = new THREE.Mesh(new THREE.TubeGeometry(curve, 96, body.hoop * 0.55, 6, true), accentMat);
  hoop2.scale.set(0.985, 0.985, 1);
  hoop2.position.z = 0;
  g.add(hoop2);
  /* v1.26 — 헤드 광택 라인: 프레임 바깥쪽 한 줄이 금속처럼 반짝입니다 */
  const glossCurve = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(p.x * 1.008, p.y, p.z + body.hoop * 0.75)), true, 'catmullrom', 0.4);
  const gloss = new THREE.Mesh(new THREE.TubeGeometry(glossCurve, 96, body.hoop * 0.16, 5, true), glossMat);
  g.add(gloss);
  /* v1.26 — 그로멧(거트를 꿰는 작은 구멍 테) — 실제 라켓처럼 헤드 안쪽을 따라 붙습니다 */
  const gromMat = new THREE.MeshStandardMaterial({ color: 0x2a3138, roughness: 0.5, metalness: 0.35 });
  const gromGeo = new THREE.TorusGeometry(body.hoop * 0.62, 0.0016, 5, 8);
  for (let i = 0; i < 18; i++) {
    const a = (i / 18) * Math.PI * 2;
    const gm = new THREE.Mesh(gromGeo, gromMat);
    gm.position.set(Math.cos(a) * body.rx * 0.955, headCY + Math.sin(a) * body.ry * 0.955, body.hoop * 0.3);
    gm.rotation.y = Math.PI / 2;
    gm.rotation.x = -a;
    g.add(gm);
  }
  /* v1.26 — 범퍼 가드: 셔틀을 맞는 헤드 위쪽을 보호하는 검은 띠 */
  const bumperPts = [];
  for (let i = 0; i <= 16; i++) {
    const a = -Math.PI * 0.30 + (i / 16) * Math.PI * 0.60;
    bumperPts.push(new THREE.Vector3(Math.cos(a) * body.rx * 1.005, headCY + Math.sin(a) * body.ry * 1.005, 0));
  }
  const bumper = new THREE.Mesh(
    new THREE.TubeGeometry(new THREE.CatmullRomCurve3(bumperPts, false, 'catmullrom', 0.4), 24, body.hoop * 1.16, 6, false),
    new THREE.MeshStandardMaterial({ color: 0x1b2126, roughness: 0.72, metalness: 0.2 })
  );
  g.add(bumper);
  /* v1.26 — 샤프트 페인트 밴드 + T조인트 포인트 컬러 */
  const band = new THREE.Mesh(
    new THREE.CylinderGeometry(body.shaftR * 1.06, body.shaftR * 1.06, 0.026, 14),
    new THREE.MeshStandardMaterial({ color: partColor('string', cfg.string), metalness: 0.55, roughness: 0.32 })
  );
  band.position.y = gripLen + coneLen + shaftLen * 0.42;
  g.add(band);

  // 거트(스트링) — 텍스처 평면
  const stringTex = stringTexture(cfg);
  const stringMat = new THREE.MeshStandardMaterial({
    map: stringTex, transparent: true, alphaTest: 0.06, side: THREE.DoubleSide,
    roughness: 0.8, metalness: 0, color: 0xffffff, depthWrite: false,
    emissive: 0xffffff, emissiveIntensity: 0.18, emissiveMap: stringTex,
  });
  const stringBed = new THREE.Mesh(new THREE.PlaneGeometry(body.rx * 1.86, body.ry * 1.86), stringMat);
  stringBed.position.y = headCY;
  g.add(stringBed);

  // 참
  if (cfg.charm && cfg.charm !== 'none') {
    const chCol = partColor('charm', cfg.charm);
    const chMat = new THREE.MeshStandardMaterial({ color: chCol, metalness: 0.6, roughness: 0.3, emissive: new THREE.Color(chCol).multiplyScalar(0.14) });
    const charm = new THREE.Group();
    const string = new THREE.Mesh(new THREE.CylinderGeometry(0.0016, 0.0016, 0.055, 4), new THREE.MeshStandardMaterial({ color: 0xdedede, roughness: 0.9 }));
    string.position.y = -0.028;
    charm.add(string);
    let shape;
    if (cfg.charm === 'medal') shape = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.016, 0.004, 16), chMat);
    else if (cfg.charm === 'ace' || cfg.charm === 'comet') shape = new THREE.Mesh(new THREE.OctahedronGeometry(0.016, 0), chMat);
    else if (cfg.charm === 'pearl' || cfg.charm === 'streak') shape = new THREE.Mesh(new THREE.SphereGeometry(0.013, 10, 8), chMat);
    else if (cfg.charm === 'goldshuttle') shape = new THREE.Mesh(new THREE.ConeGeometry(0.014, 0.026, 8, 1, true), chMat);
    else if (cfg.charm === 'bolt_tag') {
      /* 번개 태그 — 금빛 메탈 태그 위에 라임 번개 두 마디 */
            shape = new THREE.Group();
      const tag = new THREE.Mesh(new THREE.BoxGeometry(0.030, 0.034, 0.005), chMat);
      shape.add(tag);
      const limeCol = partColor2('charm', 'bolt_tag') || '#c6f24e';
      const boltMat = new THREE.MeshStandardMaterial({
        color: new THREE.Color(limeCol), metalness: 0.35, roughness: 0.35,
        emissive: new THREE.Color(limeCol).multiplyScalar(0.5)
      });
      const b1 = new THREE.Mesh(new THREE.BoxGeometry(0.017, 0.006, 0.004), boltMat);
      b1.position.set(0.004, 0.008, 0.004); b1.rotation.z = 0.75;
      const b2 = new THREE.Mesh(new THREE.BoxGeometry(0.017, 0.006, 0.004), boltMat);
      b2.position.set(-0.004, -0.008, 0.004); b2.rotation.z = 0.75;
      shape.add(b1); shape.add(b2);
    }
    else if (cfg.charm === 'wing_tag' || cfg.charm === 'cobalt_wing' || cfg.charm === 'crimson_wing' || cfg.charm === 'emerald_wing') {
      /* 윙 태그·코발트 윙·크림슨 윙·에메랄드 윙 — 메탈 태그(둥근 사각) + 깃털 세 장씩 부채꼴.
       *  태그 색은 파츠 대표색(chMat), 깃 색은 보조색입니다. */
            shape = new THREE.Group();
      const tag = new THREE.Mesh(new THREE.BoxGeometry(0.028, 0.034, 0.005), chMat);
      shape.add(tag);
      const featherCol = partColor2('charm', cfg.charm) || '#e9fff6';
      const featherMat = new THREE.MeshStandardMaterial({
        color: new THREE.Color(featherCol), metalness: 0.25, roughness: 0.35,
        emissive: new THREE.Color(featherCol).multiplyScalar(0.28)
      });
      /* 깃털 좌표(±3.2,±1.4 → ±7.4)를 태그 크기에 맞게 줄인 값 */
      [[-0.008, -0.009, -0.019, -0.022], [-0.008, -0.001, -0.020, -0.004], [-0.008, 0.007, -0.018, 0.014],
        [0.008, -0.009, 0.019, -0.022], [0.008, -0.001, 0.020, -0.004], [0.008, 0.007, 0.018, 0.014]].forEach((fe) => {
        const dx = fe[2] - fe[0], dy = fe[3] - fe[1];
        const len = Math.sqrt(dx * dx + dy * dy);
        const feather = new THREE.Mesh(new THREE.BoxGeometry(len, 0.0026, 0.0026), featherMat);
        feather.position.set((fe[0] + fe[2]) / 2, (fe[1] + fe[3]) / 2, 0.0035);
        feather.rotation.z = Math.atan2(dy, dx);
        shape.add(feather);
      });
    }
    else shape = new THREE.Mesh(new THREE.BoxGeometry(0.018, 0.018, 0.004), chMat);
    shape.position.y = -0.062;
    shape.rotation.x = Math.PI / 2;
    charm.add(shape);
    charm.position.y = 0.002;
    g.add(charm);
  }

  // 효과(오라) — 헤드 주변. v1.8: 진화 단계가 오를수록 링이 겹치고 결정이 돌아다닙니다
  let aura = null;
  const auraExtra = [];
  let evoBits = null;
  const evo = Math.max(0, Math.min(EVOLVE.length - 1, cfg.evo | 0));
  const stage = evoStage(evo);
  const fx = FX_STYLE[cfg.effect];
  if (fx || evo > 0) {
    const col = new THREE.Color(fx ? fx.c : stage.color);
    const auraMat = new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0.28, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
    aura = new THREE.Mesh(new THREE.TorusGeometry(1, 0.06, 6, 48), auraMat);
    aura.scale.set(body.rx * 1.12, body.ry * 1.08, 0.4);
    aura.position.y = headCY;
    g.add(aura);
    // 진화 단계별 추가 링 — 바깥으로 한 겹씩 더 (색은 단계 색과 효과 색을 섞습니다)
    const evoCol = new THREE.Color(stage.color).lerp(col, 0.55);
    for (let i = 1; i < stage.rings; i++) {
      const m = new THREE.MeshBasicMaterial({
        color: i % 2 ? evoCol : col, transparent: true, opacity: 0.22 - i * 0.03,
        blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide,
      });
      const r = new THREE.Mesh(new THREE.TorusGeometry(1, 0.035 + i * 0.006, 5, 44), m);
      const sc = 1.12 + i * 0.11;
      r.scale.set(body.rx * sc, body.ry * (sc - 0.03), 0.4);
      r.position.y = headCY;
      r.userData.spin = (i % 2 ? 1 : -1) * (0.5 + i * 0.22);
      g.add(r);
      auraExtra.push(r);
    }
    // 진화 결정 — 헤드 주위를 도는 작은 결정 조각 (에픽부터)
    if (evo >= 2) {
      evoBits = new THREE.Group();
      evoBits.position.y = headCY;
      const bitMat = new THREE.MeshBasicMaterial({
        color: new THREE.Color(stage.color), transparent: true, opacity: 0.85,
        blending: THREE.AdditiveBlending, depthWrite: false,
      });
      const n = evo >= 3 ? 6 : 4;
      for (let i = 0; i < n; i++) {
        const b = new THREE.Mesh(new THREE.OctahedronGeometry(0.017 + (evo >= 3 ? 0.006 : 0), 0), bitMat);
        const a = (i / n) * Math.PI * 2;
        b.position.set(Math.cos(a) * body.rx * 1.35, Math.sin(a) * body.ry * 1.3, 0);
        b.userData.a = a;
        evoBits.add(b);
      }
      g.add(evoBits);
    }
  }

  g.traverse((o) => { if (o.isMesh) { o.castShadow = false; o.frustumCulled = true; } });
  return { group: g, headCY, aura, auraExtra, evoBits, evo, stage, body, headLen };
}

/* ---------- 스윙 리그 (1인칭 카메라 자식) ---------- */
const POSE = {
  rest: [[0.30, 0.02, -0.62]],
  smash: [
    /* v1.27.1 — 1인칭 스매시 궤적을 실제 5단계 리듬으로: 테이크백(오른뒤·위) → 라켓 드롭(어깨 뒤) →
     *  임팩트(몸 앞·높게, 손목 회내 스냅) → 팔로우스루(왼쪽 아래로 감김) → 복귀 */
    [0.0, 0.32, 0.16, -0.50],
    [0.09, 0.30, 0.44, -0.28],
    [0.13, 0.24, 0.28, -0.50],
    [0.16, 0.06, 0.12, -0.98],
    [0.30, -0.04, -0.42, -0.54],
    [0.42, 0.18, -0.26, -0.42],
  ],
  clear: [
    [0.0, 0.32, 0.14, -0.50],
    [0.10, 0.28, 0.40, -0.30],
    [0.18, 0.10, 0.24, -0.96],
    [0.32, 0.08, 0.52, -0.58],
    [0.44, 0.20, 0.30, -0.44],
  ],
  drop: [
    [0.0, 0.32, 0.12, -0.50],
    [0.09, 0.26, 0.36, -0.32],
    [0.17, 0.14, 0.20, -0.94],
    [0.30, 0.12, 0.00, -0.66],
    [0.42, 0.22, 0.06, -0.52],
  ],
  drive: [
    [0.0, 0.34, 0.14, -0.46],
    [0.08, 0.34, 0.22, -0.36],
    [0.15, 0.08, 0.02, -1.00],
    [0.28, -0.04, -0.02, -0.66],
    [0.40, 0.10, 0.04, -0.52],
  ],
  under: [
    [0.0, 0.34, -0.52, -0.40],
    [0.07, 0.30, -0.60, -0.46],
    [0.16, 0.18, -0.14, -0.86],
    [0.30, 0.12, 0.28, -0.74],
    [0.42, 0.18, 0.16, -0.56],
  ],
  serve: [
    [0.0, 0.30, -0.55, -0.42],
    [0.08, 0.26, -0.58, -0.46],
    [0.18, 0.16, -0.22, -0.86],
    [0.32, 0.14, 0.10, -0.72],
  ],
  /* v1.14 — 구질별 1인칭 라켓 궤적 (다섯 가지가 같은 동작을 쓰지 않도록 분리) */
  kill: [
    [0.0, 0.30, 0.34, -0.30],
    [0.07, 0.18, 0.52, -0.26],
    [0.14, 0.04, 0.30, -0.98],
    [0.24, 0.02, -0.26, -0.66],
    [0.38, 0.18, -0.20, -0.46],
  ],
  push: [
    [0.0, 0.30, -0.18, -0.30],
    [0.06, 0.22, -0.22, -0.52],
    [0.14, 0.10, 0.02, -0.88],
    [0.24, 0.10, 0.16, -0.70],
    [0.34, 0.18, 0.02, -0.52],
  ],
  hairpin: [
    [0.0, 0.30, -0.30, -0.40],
    [0.08, 0.26, -0.58, -0.44],
    [0.18, 0.20, -0.20, -0.80],
    [0.30, 0.16, 0.18, -0.70],
    [0.42, 0.22, 0.10, -0.54],
  ],
  lift: [
    [0.0, 0.34, -0.56, -0.40],
    [0.07, 0.30, -0.62, -0.46],
    [0.16, 0.16, -0.18, -0.88],
    [0.32, 0.10, 0.26, -0.72],
    [0.46, 0.18, 0.12, -0.52],
  ],
};

function easeInOut(t) { return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; }
function easeOut(t) { return 1 - Math.pow(1 - t, 3); }

export class RacketRig {
  constructor(camera, cfg, leftHand) {
    this.camera = camera;
    this.leftHand = !!leftHand;
    this.portrait = false;
    this.root = new THREE.Group();
    camera.add(this.root);
    this.model = null;
    this.anim = null;
    this.t = 0;
    this.contactAt = 0.16;
    this.contacted = false;
    this.onContact = null;
    this.setConfig(cfg);
    this._tmp = new THREE.Vector3();
    this._q = new THREE.Quaternion();
    this._qRoll = new THREE.Quaternion();
    this._reachLim = new THREE.Vector3();
    this._dir = new THREE.Vector3();
    this.shoulder = new THREE.Vector3(0.27, -0.43, -0.40);
    this.aim = { x: 0.20, y: 0.10, z: -1.2 };
    this.aimCur = { x: 0.20, y: 0.10, z: -1.2 };
    this.rollCur = 0;
    this.buildArm();
    this.rest(true);
  }

  buildArm() {
    const skin = new THREE.MeshStandardMaterial({ color: 0xd9a87f, roughness: 0.62 });
    const sleeve = new THREE.MeshStandardMaterial({ color: 0x1f6fd0, roughness: 0.66 });
    // 1인칭 팔은 전용 그룹에 담아 3인칭에서 라켓과 함께 통째로 숨깁니다
    this.armGroup = new THREE.Group();
    this.camera.add(this.armGroup);
    const hand = new THREE.Mesh(new THREE.SphereGeometry(0.042, 12, 10), skin);
    hand.scale.set(1, 1.15, 0.85);
    this.armGroup.add(hand);
    this.handMesh = hand;
    const fore = new THREE.Mesh(new THREE.CylinderGeometry(0.040, 0.048, 1, 10), skin);
    this.armGroup.add(fore);
    this.foreMesh = fore;
    const slv = new THREE.Mesh(new THREE.CylinderGeometry(0.062, 0.056, 1, 10), sleeve);
    this.armGroup.add(slv);
    this.sleeveMesh = slv;
  }

  /** 1인칭 라켓+팔 표시/숨김 (3인칭에서는 내 캐릭터가 보이므로 숨김) */
  setVisible(v) {
    this.root.visible = !!v;
    if (this.armGroup) this.armGroup.visible = !!v;
  }

  updateArm() {
    if (!this.handMesh) return;
    const sx = this.leftHand ? -1 : 1;
    const handPos = this.root.position;
    /* v1.28.23 — 매 프레임 new Vector3/clone 4개 제거(재사용 버퍼) */
    const elbow = _uaElbow.set(0.46 * sx, -0.76, -0.02);
    this.handMesh.position.copy(handPos);
    this.handMesh.position.x += 0.02 * sx;
    const mid = _uaMid.copy(elbow).lerp(handPos, 0.52);
    const len = elbow.distanceTo(handPos);
    const dir = _uaDir.copy(handPos).sub(elbow).normalize();
    this.foreMesh.position.copy(mid);
    this.foreMesh.scale.set(1, len * 0.92, 1);
    this.foreMesh.quaternion.setFromUnitVectors(UP, dir);
    const slvPos = _uaSlv.copy(elbow).lerp(handPos, 0.16);
    this.sleeveMesh.position.copy(slvPos);
    this.sleeveMesh.scale.set(1, len * 0.34, 1);
    this.sleeveMesh.quaternion.setFromUnitVectors(UP, dir);
  }

  setLeftHand(v) {
    this.leftHand = !!v;
    // 왼손 모드에서는 라켓·팔이 몸 왼쪽으로 — 거울 반전만 하고 위치는 그대로면 오른쪽에 남습니다
    this.shoulder.x = (this.leftHand ? -1 : 1) * (this.portrait ? 0.22 : 0.27);
    this.aim.x = (this.leftHand ? -1 : 1) * 0.20;
    this.aimCur.x = (this.leftHand ? -1 : 1) * 0.20;
    this.applyScale();
  }

  /** 화면이 세로로 좁은 폰에서는 라켓을 조금 작게 — 화면 밖으로 잘리지 않게 */
  setAspectScale(portrait) {
    this.portrait = !!portrait;
    this.uiScale = portrait ? 0.72 : 1;
    if (this.shoulder) this.shoulder.x = (this.leftHand ? -1 : 1) * (portrait ? 0.155 : 0.22);
    this.applyScale();
  }

  applyScale() {
    const s = 0.62 * (this.uiScale || 1);
    this.root.scale.set((this.leftHand ? -1 : 1) * s, s, s);
  }

  setConfig(cfg) {
    if (this.model) {
      this.root.remove(this.model.group);
      this.model.group.traverse((o) => {
        if (o.geometry) o.geometry.dispose();
        if (o.material) {
          const mats = Array.isArray(o.material) ? o.material : [o.material];
          mats.forEach((m) => { if (m.map) m.map.dispose(); m.dispose(); });
        }
      });
    }
    this.model = buildRacketModel(cfg);
    this.cfg = cfg;
    this.root.add(this.model.group);
    this.applyScale();
    this.headAnchor = new THREE.Object3D();
    this.headAnchor.position.y = this.model.headCY;
    this.model.group.add(this.headAnchor);
    this.rest();
  }

  rest(instant) {
    this.anim = null;
    this.aim = { x: (this.leftHand ? -1 : 1) * 0.155, y: 0.09, z: -1.2 };
    if (instant) {
      this.aimCur = Object.assign({}, this.aim);
      this.applyAim();
    }
  }

  applyAim() {
    this._dir.set(this.aimCur.x, this.aimCur.y, this.aimCur.z).sub(this.shoulder).normalize();
    this._q.setFromUnitVectors(UP, this._dir);
    /* v1.27.1 — 매 프레임 새 쿼터니언을 만들지 않고 재사용(GC 끊김 방지) */
    const roll = this._qRoll.setFromAxisAngle(this._dir, this.rollCur || 0);
    this.root.position.copy(this.shoulder);
    this.root.quaternion.copy(this._q).multiply(roll);
    this.updateArm();
  }

  /** type: smash|clear|drop|drive|under|serve|serveLong
   *  v1.14 — opt.fake {kind, side}: 초반은 초기 스와이프 방향으로 치는 척 테이크백
   *           opt.backhand: 몸 왼쪽(월드 +x) 공은 몸을 가로질러 백핸드로
   */
  swing(type, opt) {
    if (this.anim && this.anim.t < this.anim.dur * 0.75) return false;
    const KEY = { jumpSmash: 'smash', jumpCut: 'kill', jumpDrop: 'drop', crossDrop: 'drop', crossHairpin: 'hairpin', net: 'hairpin', serveLong: 'clear' };
    const key = POSE[type] ? type : (KEY[type] || 'clear');
    const frames = POSE[key].map((f) => ({ t: f[0], x: f[1], y: f[2], z: f[3] }));
    this.contactAt = key === 'smash' ? 0.16 : (key === 'serve' ? 0.18 : (key === 'under' ? 0.16 : (key === 'drive' ? 0.15 : (key === 'drop' ? 0.17 : 0.18))));
    const fake = opt && opt.fake ? { kind: opt.fake.kind || 'cross', side: opt.fake.side || 1 } : null;
    this.anim = { type: key, t: 0, dur: frames[frames.length - 1].t, frames, reach: null, fake, backhand: !!(opt && opt.backhand) };
    this.contacted = false;
    this.onContact = (opt && opt.onContact) || null;
    this.justSwung = true;
    return true;
  }

  /** 스윙 중 실제 셔틀콕 방향으로 뻗기 (world 좌표) */
  setReach(worldPos) {
    if (!this.anim) return;
    this.anim.reach = worldPos ? worldPos.clone() : null;
  }

  headWorld(out) {
    if (!this.headAnchor) return out.set(0, 0, 0);
    return this.headAnchor.getWorldPosition(out);
  }

  update(dt) {
    this.t += dt;
    // 대기 자세 — 호흡/무게중심
    if (!this.anim) {
      const sd = this.leftHand ? -1 : 1;
      const b = Math.sin(this.t * 1.6) * 0.012;
      const s = Math.sin(this.t * 0.9) * 0.022;
      const tx = sd * (0.07 + s), ty = 0.12 + b, tz = -1.2;
      const k = 1 - Math.exp(-14 * dt);
      this.aimCur.x += (tx - this.aimCur.x) * k;
      this.aimCur.y += (ty - this.aimCur.y) * k;
      this.aimCur.z += (tz - this.aimCur.z) * k;
      this.rollCur += (0 - this.rollCur) * k;
      this.applyAim();
      if (this.model.aura) {
        this.model.aura.material.opacity = (this.model.evo ? 0.2 : 0.16) + Math.sin(this.t * 2.2) * 0.06;
        this.model.aura.rotation.z = this.t * 0.6;
      }
      if (this.model.auraExtra) {
        const ax = this.model.auraExtra;
        for (let i = 0; i < ax.length; i++) ax[i].rotation.z = this.t * (ax[i].userData.spin || 0.6);
      }
      if (this.model.evoBits) this.model.evoBits.rotation.z = this.t * 0.9;
      return;
    }
    const a = this.anim;
    a.t += dt;
    const p = Math.min(1, a.t / a.dur);
    // 프레임 보간
    let i = 0;
    while (i < a.frames.length - 2 && p > a.frames[i + 1].t / a.dur) i++;
    const f0 = a.frames[i], f1 = a.frames[i + 1];
    const span = Math.max(0.0001, (f1.t - f0.t) / a.dur);
    let k = Math.min(1, Math.max(0, (p - f0.t / a.dur) / span));
    k = a.type === 'smash' && i >= 1 ? easeOut(k) : easeInOut(k);
    let x = f0.x + (f1.x - f0.x) * k;
    let y = f0.y + (f1.y - f0.y) * k;
    let z = f0.z + (f1.z - f0.z) * k;
    /* ---- 실전 페이크 — 초반은 초기 스와이프 방향으로 치는 척 세워 두고 꺾습니다 ---- */
    if (a.fake) {
      const fw = p < 0.28 ? 1 : Math.max(0, 1 - (p - 0.28) / 0.10);
      if (fw > 0) {
        const sd = a.fake.side || 1;
        x = x * (1 - fw) + (0.52 * sd) * fw;
        y = y * (1 - fw) + 0.34 * fw;
        z = z * (1 - fw) + (-0.50) * fw;
      }
    }
    // 백핸드 — 라켓이 몸 가로질러 화면 왼쪽으로
    if (a.backhand) x = -x * 0.92 - 0.10;
    // 왼손 모드에서는 스윙 궤적도 반대편으로 (거울 반전)
    if (this.leftHand) x = -x;

    // 임팩트 구간에서 셔틀 방향으로 뻗기
    const near = Math.abs(p - this.contactAt / a.dur);
    if (a.reach && near < 0.10) {
      this._tmp.copy(a.reach);
      this.camera.worldToLocal(this._tmp);
      const w = 1 - near / 0.10;
      // 카메라 공간에서 너무 멀리 가지 않게 제한 (재사용 버퍼)
      const lim = this._reachLim.set(
        THREE.MathUtils.clamp(this._tmp.x, -1.0, 1.0),
        THREE.MathUtils.clamp(this._tmp.y, -0.75, 0.95),
        THREE.MathUtils.clamp(this._tmp.z, -1.75, -0.25)
      );
      x += (lim.x - x) * 0.62 * w;
      y += (lim.y - y) * 0.62 * w;
      z += (lim.z - z) * 0.62 * w;
    }

    // 어깨에서 헤드 목표로 향하는 방향
    this.aimCur.x = x; this.aimCur.y = y; this.aimCur.z = z;
    const spin = (a.type === 'smash' || a.type === 'kill') ? -1 : 1;
    this.rollCur = spin * Math.sin(p * Math.PI) * (a.type === 'kill' ? 1.15 : 0.9) * (this.leftHand ? -1 : 1) * (a.backhand ? -1 : 1);
    this.applyAim();

    if (this.model.aura) {
      const boost = a.type === 'smash' ? 1 + Math.sin(p * Math.PI) * 0.9 : 1;
      this.model.aura.material.opacity = (0.18 + (this.model.evo || 0) * 0.03) * boost;
      this.model.aura.scale.set(this.model.body.rx * 1.12 * boost, this.model.body.ry * 1.08 * boost, 0.4);
    }
    if (this.model.auraExtra) {
      const boost2 = a.type === 'smash' ? 1 + Math.sin(p * Math.PI) * 0.6 : 1;
      const ax = this.model.auraExtra;
      for (let ai = 0; ai < ax.length; ai++) {
        const r = ax[ai];
        r.rotation.z = this.t * (r.userData.spin || 0.6);
        r.material.opacity = Math.min(0.5, 0.2 * boost2);
      }
    }
    if (this.model.evoBits) {
      this.model.evoBits.rotation.z = this.t * 0.9;
      const eb = this.model.evoBits.children;
      for (let i = 0; i < eb.length; i++) { eb[i].rotation.x = this.t * 2 + i; eb[i].rotation.y = this.t * 1.6 + i; }
    }

    if (!this.contacted && a.t >= this.contactAt + 0.005) {
      this.contacted = true;
      if (this.onContact) this.onContact();
    }
    if (p >= 1) {
      this.anim = null;
      this.rest();
    }
  }
}

/* ---------- 라켓 헤드 궤적 트레일 ---------- */
export class RacketTrail {
  constructor(scene, color) {
    this.N = 26;
    this.widthScale = 1;
    this.pts = [];
    this.maxAge = 0.19;
    const geo = new THREE.BufferGeometry();
    this.posArr = new Float32Array(this.N * 2 * 3);
    this.colArr = new Float32Array(this.N * 2 * 4);
    geo.setAttribute('position', new THREE.BufferAttribute(this.posArr, 3));
    geo.setAttribute('color', new THREE.BufferAttribute(this.colArr, 4));
    const idx = [];
    for (let i = 0; i < this.N - 1; i++) {
      const a = i * 2;
      idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);
    }
    geo.setIndex(idx);
    this.geo = geo;
    this.mat = new THREE.MeshBasicMaterial({
      vertexColors: true, transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending,
      depthWrite: false, side: THREE.DoubleSide,
    });
    this.mesh = new THREE.Mesh(geo, this.mat);
    this.mesh.frustumCulled = false;
    this.color = new THREE.Color(color || '#ffffff');
    scene.add(this.mesh);
    this.last = new THREE.Vector3(1e9, 0, 0);
    this._camPos = new THREE.Vector3();
    this._dir = new THREE.Vector3();
    this._side = new THREE.Vector3();
    /* v1.28.2 — 매 타구 프레임마다 점 객체·Vector3 를 새로 만들면 GC 스파이크가
     *  10~20ms 프레임 끊김으로 나타납니다. 점 슬롯을 재사용(풀)합니다. */
    this._pool = [];
  }

  setColor(c) { if (c) this.color.set(c); }

  reset() {
    while (this.pts.length) this._pool.push(this.pts.shift());
    this.geo.setDrawRange(0, 0);
  }

  push(p, now, strength) {
    if (p.distanceTo(this.last) < 0.035) return;
    if (this.last.lengthSq() < 1e8 && p.distanceTo(this.last) > 0.55) this.reset();
    this.last.copy(p);
    const it = this._pool.pop() || { p: new THREE.Vector3(), t: 0, s: 1 };
    it.p.copy(p); it.t = now; it.s = strength == null ? 1 : strength;
    this.pts.push(it);
    while (this.pts.length > this.N) this._pool.push(this.pts.shift());
  }

  update(now) {
    const pts = this.pts;
    while (pts.length && now - pts[0].t > this.maxAge) this._pool.push(pts.shift());
    const n = pts.length;
    if (n < 2) { this.geo.setDrawRange(0, 0); return; }
    const camPos = this._camPos;
    const dir = this._dir;
    const side = this._side;
    for (let i = 0; i < n; i++) {
      const cur = pts[i].p;
      const prev = pts[Math.max(0, i - 1)].p;
      const next = pts[Math.min(n - 1, i + 1)].p;
      dir.copy(next).sub(prev);
      if (dir.lengthSq() < 1e-8) dir.set(0, 1, 0);
      const w = (0.012 + 0.03 * (i / n) * pts[i].s) * this.widthScale;
      // 화면 기준 폭 — 카메라 시선과 수직 (매 프레임 새 Vector3 를 만들지 않도록 재사용)
      const toCam = camPos.copy(cur).negate().normalize();
      side.crossVectors(dir.normalize(), toCam).normalize().multiplyScalar(w);
      const age = 1 - (now - pts[i].t) / this.maxAge;
      const a = Math.max(0, age) * 0.9;
      const b = i * 6, c = i * 8;
      this.posArr[b] = cur.x + side.x; this.posArr[b + 1] = cur.y + side.y; this.posArr[b + 2] = cur.z + side.z;
      this.posArr[b + 3] = cur.x - side.x; this.posArr[b + 4] = cur.y - side.y; this.posArr[b + 5] = cur.z - side.z;
      this.colArr[c] = this.color.r; this.colArr[c + 1] = this.color.g; this.colArr[c + 2] = this.color.b; this.colArr[c + 3] = a;
      this.colArr[c + 4] = this.color.r; this.colArr[c + 5] = this.color.g; this.colArr[c + 6] = this.color.b; this.colArr[c + 7] = a * 0.35;
    }
    this.geo.attributes.position.needsUpdate = true;
    this.geo.attributes.color.needsUpdate = true;
    this.geo.setDrawRange(0, (n - 1) * 6);
  }
}
