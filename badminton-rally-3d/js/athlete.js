/* ============================================================
 * athlete.js — 선수 3D 모델(풋워크 · 준비자세 · 스윙 · 점프 스매시 · 런지)
 *  상대 AI 와 3인칭 내 캐릭터가 같은 리그를 씁니다.
 *
 *  ※ 리모델링(v1.2): 목각 인형처럼 끊겨 보이던 몸통/반바지/팔다리를
 *     관절 구(球)로 겹쳐 잇고, 라테 곡면으로 근육 실루엣을 이어 붙였습니다.
 *     - 상체: 어깨 → 허리로 좁아지는 역삼각형 유니폼(깃·소매 커프·등번호)
 *     - 하체: 허리 밴드 → 반바지 통 → 허벅지 → 무릎 → 종아리 → 양말 → 배드민턴화
 *     - 팔: 소매 안에서 상박 → 팔꿈치 → 전완(손목 밴드) → 주먹 → 라켓
 * ============================================================ */
import * as THREE from 'three';
import { buildRacketModel } from './racket.js?v=1.8.0';

const SKIN = 0xe0b189;

function mat(color, opt) {
  return new THREE.MeshStandardMaterial(Object.assign({ color, roughness: 0.72, metalness: 0.03 }, opt || {}));
}

/* 라테 곡면 — 점 목록을 y축으로 회전시켜 매끈한 실루엣을 만듭니다
   (점은 y 오름차순으로 정리해야 법선이 바깥을 향합니다) */
function lathe(profile, material, segs, zScale, yRot) {
  const sorted = profile.slice().sort((a, b) => a[1] - b[1]);
  const pts = sorted.map((p) => new THREE.Vector2(Math.max(0.0002, p[0]), p[1]));
  const g = new THREE.LatheGeometry(pts, segs || 20);
  // 이음새(phi=0)를 정면이 아닌 옆으로 돌려 얼굴 한가운데 선이 보이지 않게
  g.rotateY(yRot == null ? Math.PI / 2 : yRot);
  // 회전 뒤에 앞뒤(z)만 눌러야 가로로 넓고 앞뒤로 얇은 사람 실루엣이 됩니다
  if (zScale) g.scale(1, 1, zScale);
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, material);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

/* 팔·다리 뼈대 — 위(0)에서 아래(-len)로 가늘어지는 곡면. 양 끝은 관절 구가 덮습니다 */
function limb(rTop, rBot, len, material, bulge, bulgeAt) {
  const N = 9;
  const b = bulge || 0;
  const at = bulgeAt == null ? 0.35 : bulgeAt;
  const pts = [];
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    const base = rTop + (rBot - rTop) * t;
    const bell = Math.exp(-Math.pow((t - at) / 0.26, 2));
    pts.push([base + b * bell, -len * t]);
  }
  const mesh = lathe(pts, material, 14);
  mesh.castShadow = true;
  return mesh;
}

function sphere(r, material, sx, sy, sz, seg) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, seg || 14, seg ? seg - 2 : 12), material);
  m.scale.set(sx == null ? 1 : sx, sy == null ? 1 : sy, sz == null ? 1 : sz);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

function ring(r, tube, material, seg) {
  const m = new THREE.Mesh(new THREE.TorusGeometry(r, tube, 6, seg || 18), material);
  m.rotation.x = Math.PI / 2;
  m.castShadow = true;
  return m;
}

/* 등번호 텍스처 — 유니폼 뒷면에만 붙습니다 */
let numberTex = null;
function jerseyNumber(n) {
  if (!numberTex) {
    const c = document.createElement('canvas');
    c.width = 128; c.height = 160;
    const g = c.getContext('2d');
    g.clearRect(0, 0, 128, 160);
    g.fillStyle = 'rgba(255,255,255,0.92)';
    g.font = 'bold 118px system-ui, -apple-system, Segoe UI, Roboto, sans-serif';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.fillText(String(n == null ? 7 : n), 64, 84);
    numberTex = new THREE.CanvasTexture(c);
    numberTex.colorSpace = THREE.SRGBColorSpace;
    numberTex.anisotropy = 4;
  }
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.115, 0.145), new THREE.MeshBasicMaterial({
    map: numberTex, transparent: true, depthWrite: false, opacity: 0.92,
  }));
  m.castShadow = false;
  return m;
}

export class Athlete {
  constructor(opts) {
    opts = opts || {};
    const kit = opts.kit || {};
    this.skinMat = mat(kit.skin || SKIN, { roughness: 0.58, metalness: 0 });
    this.shirtMat = mat(kit.shirt || 0x1c6fd6, { roughness: 0.78, metalness: 0.02 });
    this.shirtDark = mat(new THREE.Color(kit.shirt || 0x1c6fd6).multiplyScalar(0.72).getHex(), { roughness: 0.8 });
    this.shortsMat = mat(kit.shorts || 0x14161c, { roughness: 0.8, metalness: 0.02 });
    this.shoeMat = mat(kit.shoe || 0xf6f7f4, { roughness: 0.46, metalness: 0.02 });
    this.soleMat = mat(0xe2e6e0, { roughness: 0.7 });
    this.rubberMat = mat(kit.accent || 0xd6ff4f, { roughness: 0.55 });
    this.hairMat = mat(kit.hair || 0x17120f, { roughness: 0.88, metalness: 0 });
    this.accentMat = mat(kit.accent || 0xd6ff4f, { roughness: 0.62 });
    this.bandMat = mat(new THREE.Color(kit.accent || 0xd6ff4f).multiplyScalar(0.86).getHex(), { roughness: 0.8 });
    this.eyeMat = mat(0x241a14, { roughness: 0.35 });
    this.sockMat = mat(0xf4f6f2, { roughness: 0.82 });

    this.root = new THREE.Group();
    this.body = new THREE.Group();
    this.root.add(this.body);

    /* ---------------- 골반 · 반바지 ---------------- */
    this.hips = new THREE.Group();
    this.hips.position.y = 0.96;
    this.body.add(this.hips);

    // 허리 밴드 — 유니폼 밑단을 덮어 '허리가 뜬' 느낌을 없앱니다
    const waistBand = lathe([[0.148, 0.055], [0.156, 0.03], [0.154, 0.0], [0.148, -0.02]], this.shortsMat, 22, 0.74);
    this.hips.add(waistBand);
    const waistLine = lathe([[0.150, 0.004], [0.158, 0.020], [0.159, 0.045], [0.150, 0.058]], this.accentMat, 24, 0.76);
    this.hips.add(waistLine);

    // 엉덩이 — 반바지 윗통 (옆·뒤에서 허벅지가 비치지 않게 앞뒤 두께를 덜 눌렀습니다)
    const seat = lathe([[0.030, -0.158], [0.090, -0.156], [0.140, -0.150], [0.172, -0.134], [0.188, -0.104], [0.193, -0.058], [0.188, -0.008], [0.160, 0.020]], this.shortsMat, 26, 0.78);
    this.hips.add(seat);

    // 가랑이 — 두 통이 만나는 안쪽 이음새를 가려 줍니다
    const crotch = sphere(0.090, this.shortsMat, 0.55, 0.92, 0.80, 14);
    crotch.position.set(0, -0.100, 0);
    this.hips.add(crotch);

    // (반바지 통은 다리 관절을 따라가도록 _makeLeg 안에서 만듭니다)

    /* ---------------- 몸통 · 유니폼 ---------------- */
    this.torso = new THREE.Group();
    this.torso.position.y = 0.04;
    this.hips.add(this.torso);

    const chestProfile = [
      [0.136, -0.120],  // 반바지 안으로 들어간 밑단
      [0.140, 0.00],
      [0.138, 0.07],
      [0.136, 0.15],
      [0.146, 0.23],
      [0.164, 0.31],
      [0.180, 0.380],
      [0.186, 0.428],
      [0.160, 0.474],
      [0.105, 0.515],
      [0.078, 0.545],
      [0.040, 0.572],
      [0.002, 0.568],
    ];
    const chest = lathe(chestProfile, this.shirtMat, 26, 0.64);
    this.torso.add(chest);

    // 어깨 요크(옷 어깨 라인) — 색 대비로 실루엣을 잡아 줍니다
    const yoke = lathe([[0.170, 0.44], [0.178, 0.405], [0.166, 0.373]], this.shirtDark, 26, 0.64);
    this.torso.add(yoke);

    // 깃 — 어두운 카라 + 얇은 포인트 라인
    const collar = lathe([[0.066, 0.532], [0.075, 0.540], [0.074, 0.556], [0.068, 0.564]], this.shirtDark, 22, 0.8);
    this.torso.add(collar);
    const collarLine = lathe([[0.0755, 0.540], [0.0780, 0.545], [0.0765, 0.551]], this.accentMat, 22, 0.8);
    this.torso.add(collarLine);
    // 브이넥 포인트
    const vNeck = new THREE.Mesh(new THREE.ConeGeometry(0.022, 0.052, 3), this.accentMat);
    vNeck.rotation.x = Math.PI;
    vNeck.position.set(0, 0.520, 0.094);
    vNeck.scale.z = 0.35;
    this.torso.add(vNeck);

    // 등번호
    const num = jerseyNumber(kit.number);
    num.position.set(0, 0.345, -0.126);
    num.rotation.y = Math.PI;
    this.torso.add(num);

    // 승모근 — 목과 어깨 사이를 채워 목이 붕 뜨지 않게
    const trap = sphere(0.085, this.shirtMat, 1.55, 0.52, 0.85, 14);
    trap.position.set(0, 0.505, -0.01);
    this.torso.add(trap);

    /* ---------------- 머리 ---------------- */
    this.head = new THREE.Group();
    this.head.position.y = 0.545;
    this.torso.add(this.head);

    const neck = lathe([[0.046, -0.035], [0.049, 0.015], [0.047, 0.048], [0.038, 0.062], [0.018, 0.070], [0.002, 0.072]], this.skinMat, 18);
    this.head.add(neck);

    /* 머리통 — 턱→광대→이마→정수리를 한 곡면으로 (이음새 없이) */
    const headProfile = [
      [0.002, 0.030],
      [0.018, 0.034],
      [0.030, 0.041],
      [0.042, 0.052],
      [0.058, 0.063],
      [0.070, 0.083],
      [0.080, 0.103],
      [0.088, 0.124],
      [0.093, 0.146],
      [0.095, 0.167],
      [0.093, 0.188],
      [0.086, 0.208],
      [0.073, 0.226],
      [0.052, 0.242],
      [0.026, 0.252],
      [0.002, 0.256],
    ];
    const skull = lathe(headProfile, this.skinMat, 24, 0.9);
    skull.castShadow = false;
    this.head.add(skull);
    // 뒤통수 살짝 — 납작해 보이지 않게
    const occiput = sphere(0.084, this.skinMat, 1.0, 0.9, 0.95, 16);
    occiput.position.set(0, 0.160, -0.020);
    occiput.castShadow = false;
    this.head.add(occiput);
    // 귀
    [-1, 1].forEach((side) => {
      const ear = sphere(0.021, this.skinMat, 0.45, 1.0, 0.8, 10);
      ear.position.set(side * 0.089, 0.138, 0.002);
      ear.castShadow = false;
      this.head.add(ear);
    });
    // 코
    const nose = sphere(0.0105, this.skinMat, 0.95, 1.15, 1.4, 10);
    nose.position.set(0, 0.108, 0.077);
    nose.castShadow = false;
    this.head.add(nose);
    // 눈
    [-1, 1].forEach((side) => {
      const eye = sphere(0.0088, this.eyeMat, 1.4, 0.8, 0.4, 10);
      eye.position.set(side * 0.031, 0.132, 0.080);
      this.head.add(eye);
    });
    // 눈썹
    [-1, 1].forEach((side) => {
      const brow = new THREE.Mesh(new THREE.BoxGeometry(0.028, 0.005, 0.008), this.hairMat);
      brow.position.set(side * 0.032, 0.147, 0.080);
      brow.rotation.z = side * 0.1;
      this.head.add(brow);
    });
    // 입
    const lip = new THREE.Mesh(new THREE.BoxGeometry(0.026, 0.0045, 0.006), mat(0x9a6250, { roughness: 0.62 }));
    lip.position.set(0, 0.078, 0.074);
    this.head.add(lip);

    /* 헤어 — 짧은 스포츠 컷: 정수리·뒤통수를 덮고 앞머리는 살짝 */
    const hairProfile = [
      [0.1015, 0.178],
      [0.1040, 0.186],
      [0.1015, 0.202],
      [0.0965, 0.218],
      [0.0900, 0.232],
      [0.0790, 0.245],
      [0.0530, 0.248],
      [0.0260, 0.254],
      [0.0020, 0.258],
    ];
    const hairCap = lathe(hairProfile, this.hairMat, 24, 0.93);
    hairCap.castShadow = false;
    this.head.add(hairCap);
    // 뒤통수 헤어 — 두피를 덮는 둥근 덩어리 (두개골보다 살짝 크게 잡아 톱니처럼 파고들지 않게)
    const backHair = sphere(0.094, this.hairMat, 1.0, 0.92, 1.0, 18);
    backHair.position.set(0, 0.150, -0.035);
    backHair.castShadow = false;
    this.head.add(backHair);
    // 앞머리 — 이마 위로 살짝 흘러내리는 볼륨
    const fringe = sphere(0.046, this.hairMat, 1.7, 0.34, 0.85, 14);
    fringe.position.set(0.006, 0.190, 0.062);
    fringe.rotation.x = -0.42;
    fringe.rotation.z = 0.08;
    fringe.castShadow = false;
    this.head.add(fringe);
    // 옆머리
    [-1, 1].forEach((side) => {
      const sideHair = sphere(0.024, this.hairMat, 0.45, 0.9, 0.62, 10);
      sideHair.position.set(side * 0.076, 0.160, 0.008);
      sideHair.castShadow = false;
      this.head.add(sideHair);
    });
    // 헤어밴드 — 앞머리 경계를 정리하고 스포츠 느낌을 줍니다
    const bandRing = lathe([[0.0975, 0.163], [0.1000, 0.170], [0.0998, 0.181], [0.0975, 0.188]], this.bandMat, 28, 0.94);
    bandRing.castShadow = false;
    this.head.add(bandRing);

    /* ---------------- 팔 ---------------- */
    this.armL = this._makeArm(-1);
    this.armR = this._makeArm(1);
    this.torso.add(this.armL.shoulder, this.armR.shoulder);

    /* ---------------- 휴식 소품 (물병 · 수건) ---------------- */
    const plastic = new THREE.MeshStandardMaterial({ color: 0xbfe9ff, roughness: 0.28, metalness: 0.05, transparent: true, opacity: 0.72 });
    const capMat = new THREE.MeshStandardMaterial({ color: 0x1f6fd0, roughness: 0.5 });
    this.bottleProp = new THREE.Group();
    const bottle = new THREE.Mesh(new THREE.CylinderGeometry(0.031, 0.031, 0.15, 12), plastic);
    bottle.position.y = -0.06;
    this.bottleProp.add(bottle);
    const water = new THREE.Mesh(new THREE.CylinderGeometry(0.026, 0.026, 0.075, 10), new THREE.MeshStandardMaterial({ color: 0x59c6ff, roughness: 0.2, transparent: true, opacity: 0.75 }));
    water.position.y = -0.085;
    this.bottleProp.add(water);
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.021, 0.021, 0.028, 10), capMat);
    cap.position.y = 0.017;
    this.bottleProp.add(cap);
    this.bottleProp.visible = false;
    this.armR.hand.add(this.bottleProp);

    this.towelProp = new THREE.Group();
    const towelMat = new THREE.MeshStandardMaterial({ color: 0xf4f6ef, roughness: 0.95 });
    const towel = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.028, 0.11), towelMat);
    towel.position.set(0.01, -0.045, 0.02);
    this.towelProp.add(towel);
    const towelTrim = new THREE.Mesh(new THREE.BoxGeometry(0.152, 0.022, 0.022), new THREE.MeshStandardMaterial({ color: 0x2f8f5a, roughness: 0.9 }));
    towelTrim.position.set(0.01, -0.045, 0.075);
    this.towelProp.add(towelTrim);
    this.towelProp.visible = false;
    this.armR.hand.add(this.towelProp);
    this.restA = null;

    /* ---------------- 다리 ---------------- */
    this.legL = this._makeLeg(-1);
    this.legR = this._makeLeg(1);
    this.hips.add(this.legL.hip, this.legR.hip);

    /* ---------------- 라켓 (오른손) ---------------- */
    this.racketPivot = new THREE.Group();
    // 라켓은 몸 오른쪽(월드 -x) 손에 — 1인칭 라켓과 같은 손
    this.armL.hand.add(this.racketPivot);
    this.setRacket(opts.racket);

    // 그림자 · 풋워크 상태
    this.phase = 0;
    this.jumpY = 0;
    this.swingState = null;
    this.lean = 0;
    this.footstep = 0;
    this.onFootstep = opts.onFootstep || null;
    this.gait = 0;         // 이동 거리로 돌아가는 보폭 위상(미끄러짐 방지)
    this.stepCount = 0;
    this.idleT = Math.random() * 3;
    this.split = 0;        // 스플릿 스텝 타이머
    this.splitCool = 0;
    this.splitPow = 1;
    this.lunge = 0;        // 앞발 런지(0..1)
    this.slide = 0;        // 슬라이딩 자세(0..1)
    this.land = 0;         // 착지 스쿼시(0..1)
    // 관절 목표값을 그대로 꽂으면 스텝이 바뀔 때 다리가 튀므로 한 번 걸러 부드럽게 잇습니다
    this._pose = { hl: 0, hr: 0, kl: 0, kr: 0, sl: 0, sr: 0 };
    this._armTarget = { sx: -0.34, sz: -0.18, ex: -0.8 };
    this.baseStance = 0.16;
    this._legBase = { l: this.legL.ankle.position.y, r: this.legR.ankle.position.y };

    // 그림자는 각 파츠가 스스로 켭니다(머리·머리카락은 얼굴에 그늘이 지지 않게 끔)
    this.root.traverse((o) => { if (o.isMesh) o.receiveShadow = true; });
  }

  /** 유니폼 색 교체 — 상대 스타일(수비·공격·네트·올라운드)과 내 급수(v1.8: D조→체전급)에 맞춰 키트를 바꿉니다 */
  setKit(kit) {
    if (!kit) return;
    const col = (hex, mul) => new THREE.Color(hex).multiplyScalar(mul || 1).getHex();
    if (kit.shirt != null) {
      this.shirtMat.color.setHex(kit.shirt);
      this.shirtDark.color.setHex(col(kit.shirt, 0.72));
    }
    if (kit.shorts != null) this.shortsMat.color.setHex(kit.shorts);
    if (kit.accent != null) {
      this.accentMat.color.setHex(kit.accent);
      this.rubberMat.color.setHex(kit.accent);
      this.bandMat.color.setHex(col(kit.accent, 0.86));
    }
    if (kit.hair != null) this.hairMat.color.setHex(kit.hair);
    if (kit.shoe != null) this.shoeMat.color.setHex(kit.shoe);
    if (kit.sock != null) this.sockMat.color.setHex(kit.sock);
  }

  /** 스플릿 스텝 — 상대가 칠 때 톡 튀어 준비하는 동작 */
  splitStep(power) {
    if (this.splitCool > 0) return;
    this.split = 0.34;
    this.splitCool = 0.55;
    this.splitPow = power == null ? 1 : power;
    if (this.onFootstep) this.onFootstep(0.45);
  }

  /** 휴식 모션 — 물 마시기 / 수건으로 땀 닦기 */
  rest(kind) {
    if (this.swingState) return false;
    const k = kind === 'wipe' ? 'wipe' : 'drink';
    this.restA = { kind: k, t: 0, dur: k === 'drink' ? 2.8 : 2.3, side: Math.random() < 0.5 ? 1 : -1 };
    this.bottleProp.visible = k === 'drink';
    this.towelProp.visible = k === 'wipe';
    return true;
  }

  restActive() { return !!this.restA; }

  /** 앞발 런지 — 타구 순간 몸을 앞으로 던지는 동작 */
  lungeTo(power) {
    this.lunge = Math.max(this.lunge, Math.min(1, power == null ? 0.8 : power));
  }

  _makeArm(side) {
    const shoulder = new THREE.Group();
    shoulder.position.set(side * 0.158, 0.432, 0);

    const upper = limb(0.055, 0.047, 0.27, this.skinMat, 0.007, 0.32);
    upper.name = 'upperArm';
    shoulder.add(upper);

    // 반소매 — 어깨 관절을 둥글게 덮되, 어깨 패드처럼 부풀지 않게 살을 맞춥니다
    const sleeve = lathe([[0.060, -0.132], [0.062, -0.115], [0.064, -0.080], [0.066, -0.040],
      [0.062, 0.000], [0.052, 0.022], [0.032, 0.034], [0.002, 0.038]], this.shirtMat, 18, 0.97);
    sleeve.position.y = 0.005;
    shoulder.add(sleeve);
    const cuff = lathe([[0.0660, -0.148], [0.0680, -0.138], [0.0680, -0.120], [0.0640, -0.112]], this.accentMat, 16, 0.96);
    cuff.position.y = 0.006;
    shoulder.add(cuff);

    const elbow = new THREE.Group();
    elbow.position.y = -0.272;
    shoulder.add(elbow);
    const elbowBall = sphere(0.046, this.skinMat, 1.0, 1.0, 1.0, 12);
    elbow.add(elbowBall);

    const fore = limb(0.049, 0.034, 0.245, this.skinMat, 0.006, 0.3);
    elbow.add(fore);

    // 손목 밴드
    const wristBand = lathe([[0.034, -0.238], [0.037, -0.226], [0.037, -0.206], [0.0335, -0.196]], this.accentMat, 12);
    elbow.add(wristBand);

    const hand = new THREE.Group();
    hand.position.y = -0.252;
    elbow.add(hand);
    // 손바닥 + 그립을 쥔 주먹 — 덩어리 하나로 읽히게
    const palm = sphere(0.041, this.skinMat, 0.9, 1.08, 0.8, 12);
    palm.position.y = -0.020;
    hand.add(palm);
    const fist = sphere(0.033, this.skinMat, 1.06, 1.3, 0.92, 12);
    fist.position.set(0, -0.048, 0.006);
    hand.add(fist);
    const thumb = new THREE.Mesh(new THREE.CapsuleGeometry(0.0135, 0.03, 3, 8), this.skinMat);
    thumb.position.set(-side * 0.028, -0.026, 0.018);
    thumb.rotation.z = side * 0.85;
    thumb.rotation.x = -0.55;
    hand.add(thumb);
    return { shoulder, elbow, hand };
  }

  _makeLeg(side) {
    const hip = new THREE.Group();
    hip.position.set(side * 0.096, 0, 0);

    const thigh = limb(0.079, 0.059, 0.44, this.skinMat, 0.008, 0.3);
    hip.add(thigh);

    // 반바지 통 — 다리를 따라 조금만 움직이도록 별도 그룹에 답니다
    // (밑단을 허벅지보다 넓게 잡아 3인칭 뒷모습에서 안쪽 다리 살이 옆으로 비치지 않게)
    const shortSleeve = new THREE.Group();
    const legShort = lathe([
      [0.086, -0.244], [0.094, -0.238], [0.098, -0.205], [0.100, -0.130], [0.100, -0.075], [0.097, -0.035], [0.090, 0.012],
    ], this.shortsMat, 22, 1.0);
    legShort.position.set(0, -0.02, 0);
    shortSleeve.add(legShort);
    hip.add(shortSleeve);

    const knee = new THREE.Group();
    knee.position.y = -0.44;
    hip.add(knee);
    const kneeBall = sphere(0.056, this.skinMat, 1.0, 0.94, 1.05, 14);
    knee.add(kneeBall);

    // 종아리 — 안쪽은 살짝 불룩, 발목으로 가늘게
    const shin = limb(0.056, 0.036, 0.42, this.skinMat, 0.012, 0.34);
    knee.add(shin);

    // 스포츠 양말 — 종아리 아래쪽을 감싸고 발목까지
    const sock = lathe([[0.0400, -0.428], [0.0440, -0.38], [0.0535, -0.28], [0.0630, -0.16], [0.0645, -0.10]], this.sockMat, 24);
    sock.position.y = 0.0;
    knee.add(sock);
    const sockBand = lathe([[0.0685, -0.132], [0.0705, -0.120], [0.0705, -0.100], [0.0680, -0.090]], this.accentMat, 26);
    knee.add(sockBand);
    const sockLine = lathe([[0.0655, -0.168], [0.0665, -0.160], [0.0665, -0.148], [0.0650, -0.142]], this.accentMat, 26);
    knee.add(sockLine);

    const ankle = new THREE.Group();
    ankle.position.y = -0.42;
    knee.add(ankle);
    const ankleBall = sphere(0.038, this.sockMat, 1.0, 0.95, 1.0, 12);
    ankle.add(ankleBall);

    /* 배드민턴화 — 밑창 + 어퍼(한 덩어리 곡면) + 혀 + 레이스 */
    const sole = new THREE.Mesh(new THREE.CapsuleGeometry(0.032, 0.150, 4, 18), this.soleMat);
    sole.rotation.x = Math.PI / 2;
    sole.scale.set(1.42, 1, 0.44);
    sole.position.set(0, -0.064, 0.038);
    ankle.add(sole);
    // 접지면(고무) — 바닥에 닿는 얇은 판
    const grip = new THREE.Mesh(new THREE.CapsuleGeometry(0.030, 0.148, 4, 16), this.rubberMat);
    grip.rotation.x = Math.PI / 2;
    grip.scale.set(1.44, 1, 0.16);
    grip.position.set(0, -0.078, 0.038);
    ankle.add(grip);

    // 어퍼 — 발등에서 앞코까지 한 번에 흐르는 곡면
    const upper = sphere(0.050, this.shoeMat, 1.26, 0.78, 2.26, 20);
    upper.position.set(0, -0.014, 0.030);
    ankle.add(upper);
    const heelCap = sphere(0.036, this.shoeMat, 1.18, 0.85, 0.95, 12);
    heelCap.position.set(0, -0.030, -0.062);
    ankle.add(heelCap);
    // 혀
    const tongue = new THREE.Mesh(new THREE.BoxGeometry(0.048, 0.010, 0.052), this.shoeMat);
    tongue.position.set(0, 0.008, -0.004);
    tongue.rotation.x = -0.55;
    ankle.add(tongue);
    // 레이스
    for (let i = 0; i < 2; i++) {
      const lace = new THREE.Mesh(new THREE.BoxGeometry(0.042, 0.006, 0.007), this.rubberMat);
      lace.position.set(0, 0.014 - i * 0.004, 0.024 + i * 0.026);
      lace.rotation.x = -0.55;
      ankle.add(lace);
    }
    // 발목 패딩
    const pad = lathe([[0.041, 0.000], [0.046, 0.010], [0.045, 0.020]], this.shoeMat, 16);
    pad.position.z = -0.012;
    ankle.add(pad);

    return { hip, knee, ankle, shortSleeve };
  }

  setRacket(cfg) {
    if (this.racketPivot.children.length) {
      const old = this.racketPivot.children[0];
      this.racketPivot.remove(old);
      old.traverse((o) => {
        if (o.geometry) o.geometry.dispose();
        if (o.material) (Array.isArray(o.material) ? o.material : [o.material]).forEach((m) => { if (m.map) m.map.dispose(); m.dispose(); });
      });
    }
    if (!cfg) return;
    const r = buildRacketModel(cfg);
    // 손이 그립 아래쪽을 쥠 → 그립 중앙으로 이동
    r.group.position.set(0, -0.10, 0);
    // 라켓을 위-앞으로 세워 준비 자세 (아래로 늘어뜨리지 않게)
    r.group.rotation.set(0.55, 0, 0.12);
    r.group.scale.setScalar(1.0);
    this.racketPivot.add(r.group);
    this.racketHead = new THREE.Object3D();
    this.racketHead.position.y = r.headCY;
    r.group.add(this.racketHead);
  }

  /** 스윙 시작 — type: smash|clear|drop|drive|under|serve|serveLong */
  swing(type) {
    this.swingState = { type, t: 0, dur: type === 'smash' ? 0.5 : 0.46, contact: type === 'smash' ? 0.19 : 0.2, hit: false };
    return this.swingState;
  }

  update(dt, s) {
    s = s || {};
    const vx = s.vx || 0, vz = s.vz || 0;
    const speed = s.speed != null ? s.speed : Math.hypot(vx, vz);
    const runK = Math.min(1, speed / 4.0);
    this.phase += dt * (2.2 + runK * 6.4);
    this.idleT += dt;

    // ---- 이동 방향을 몸 기준 앞/옆 성분으로 분해 ----
    const yaw = this.root.rotation.y;
    const fx = Math.sin(yaw), fz = Math.cos(yaw);
    const rxv = -fz, rzv = fx;                     // 몸 기준 오른쪽
    const fwd = vx * fx + vz * fz;
    const side = vx * rxv + vz * rzv;
    const mag = Math.hypot(vx, vz) || 0.0001;
    const fbK = Math.abs(fwd) / mag, lrK = Math.abs(side) / mag;

    // --- 보폭 위상: 실제 이동 거리로 전진(발이 미끄러지지 않게) ---
    const stepLen = 0.52 + 0.26 * runK;
    if (runK > 0.06) this.gait += (speed * dt / stepLen) * Math.PI;
    else this.gait += dt * 1.1;   // 제자리 리듬(발 톡톡)
    const sw = Math.sin(this.gait);

    // --- 스플릿 스텝 / 런지 타이머 ---
    this.split = Math.max(0, this.split - dt);
    this.splitCool = Math.max(0, this.splitCool - dt);
    const sp = this.split > 0 ? Math.sin((1 - this.split / 0.34) * Math.PI) * this.splitPow : 0;
    const lungeTarget = Math.max(0, Math.min(1, s.lunge != null ? s.lunge : 0));
    this.lunge += (lungeTarget - this.lunge) * Math.min(1, dt * (lungeTarget > this.lunge ? 16 : 5));
    const lg = this.lunge;

    // --- 슬라이딩 · 착지 타이머 ---
    const slideTarget = Math.max(0, Math.min(1, s.slide || 0));
    this.slide += (slideTarget - this.slide) * Math.min(1, dt * (slideTarget > this.slide ? 26 : 12));
    const sd = this.slide;
    this.land = Math.max(0, Math.min(1, s.land || 0));

    // --- 몸통 ---
    const bob = Math.abs(sw) * 0.035 * runK + sp * 0.02;
    this.jumpY = s.jump != null ? s.jump : this.jumpY * 0.86;
    const foot = s.foot || null;
    const footLift = foot && foot.kind !== 'idle' && foot.kind !== 'lunge' ? Math.sin(Math.min(1, foot.phase) * Math.PI) * 0.016 * (foot.mag || 0.6) : 0;
    const plantDip = foot ? (foot.plant || 0) * 0.022 : 0;
    this.body.position.y = this.jumpY + bob + sp * 0.03 - sp * 0.045 - lg * 0.16 + footLift - plantDip
      - this.land * 0.05 - sd * 0.30;
    this.body.position.z = lg * 0.34 + sd * 0.10;
    const leanTarget = (s.lean != null ? s.lean : 0) * 0.22 + runK * 0.09 + lg * 0.46 + Math.max(0, fwd) * 0.02
      + (s.restLean || 0) * 0.16 + sd * 0.34 + this.land * 0.10;
    this.lean += (leanTarget - this.lean) * Math.min(1, dt * 9);
    this.body.rotation.x = this.lean;
    this.body.rotation.z = -side * 0.022 - Math.cos(this.gait * 0.5) * 0.025 * runK;

    if (s.faceYaw != null) this.root.rotation.y = s.faceYaw;

    // --- 다리 (앞뒤 스텝 + 옆 스텝 + 런지) ---
    const baseCrouch = (s.crouch || 0) * 0.5 + 0.10 + sp * 0.35 + lg * 0.25;
    const stride = (0.26 + 0.46 * runK) * (0.55 + 0.45 * fbK);
    const lateral = (0.10 + 0.30 * runK) * lrK;
    // 스윙 단계의 발은 들려서 이동
    let liftL = Math.max(0, sw) * (0.05 + 0.10 * runK) + sp * 0.05;
    let liftR = Math.max(0, -sw) * (0.05 + 0.10 * runK) + sp * 0.05;

    let hipL = sw * stride, hipR = -sw * stride;
    let kneeL = Math.max(0, -sw) * (0.45 + 0.75 * runK);
    let kneeR = Math.max(0, sw) * (0.45 + 0.75 * runK);
    let spreadL = 0.02, spreadR = -0.02;

    if (lrK > 0.25) {
      // 옆으로 딛는 스텝 — 스윙하는 발이 옆으로 열립니다
      hipL = sw * stride * 0.35;
      hipR = -sw * stride * 0.35;
      spreadL = 0.02 + lateral * Math.max(0, sw) * 1.4;
      spreadR = -0.02 - lateral * Math.max(0, -sw) * 1.4;
      kneeL += lateral * Math.max(0, sw) * 0.6;
      kneeR += lateral * Math.max(0, -sw) * 0.6;
    }

    // 슬라이딩 — 앞발을 길게 뻗어 바닥을 미끄러지고, 반대 무릎은 접어 깔고 앉습니다
    if (sd > 0.01) {
      hipR = hipR * (1 - sd) + 1.06 * sd;
      kneeR = kneeR * (1 - sd) + 0.22 * sd;
      hipL = hipL * (1 - sd) + (-0.62) * sd;
      kneeL = kneeL * (1 - sd) + 1.42 * sd;
      spreadR = spreadR * (1 - sd) + (-0.08) * sd;
      spreadL = spreadL * (1 - sd) + 0.26 * sd;
      liftR = liftR * (1 - sd) * 0.4;
      liftL = liftL * (1 - sd) * 0.2;
    }

    // 런지 — 라켓 손 쪽 발을 앞으로 길게, 반대 발은 뒤로
    if (lg > 0.01) {
      hipR = hipR * (1 - lg) + 1.05 * lg;
      kneeR = kneeR * (1 - lg) + 0.16 * lg;
      hipL = hipL * (1 - lg) + (-0.72) * lg;
      kneeL = kneeL * (1 - lg) + 0.85 * lg;
      spreadL = spreadL * (1 - lg) + 0.16 * lg;
      spreadR = spreadR * (1 - lg) + (-0.16) * lg;
    }

    // ---- 실제 스텝: 사이드 스텝 · 크로스 스텝 · 리커버리 발걸음 ----
    if (foot && foot.kind !== 'idle') {
      const ph = Math.min(1, foot.phase || 0);
      const swingFoot = Math.sin(ph * Math.PI);      // 발을 들었다 내려놓는 호
      const lateralDir = Math.sign(foot.dx || 0);
      if (foot.kind === 'side' && Math.abs(foot.dx) > 0.15) {
        const d = lateralDir || 1;
        // 사이드 스텝 — 리드 발이 열리고 트레일 발이 따라옵니다 (발이 옆으로 교차하지 않음)
        hipL = hipL * 0.25 + 0.02;
        hipR = hipR * 0.25 + 0.02;
        const leadL = d > 0 ? 1 : 0.15;
        spreadL = 0.02 + (0.12 + 0.2 * swingFoot) * (d > 0 ? leadL : 1 - leadL);
        spreadR = -0.02 - (0.12 + 0.2 * swingFoot) * (d > 0 ? 1 - leadL : leadL);
        kneeL += 0.18 * swingFoot * (d > 0 ? leadL : 1 - leadL);
        kneeR += 0.18 * swingFoot * (d > 0 ? 1 - leadL : leadL);
        liftL += swingFoot * 0.03 * (d > 0 ? leadL : 1 - leadL);
        liftR += swingFoot * 0.03 * (d > 0 ? 1 - leadL : leadL);
      } else if (foot.kind === 'back') {
        // 뒤로 돌아서는 크로스 스텝 — 한 발이 뒤로 교차하며 회전
        const cross = Math.sin(ph * Math.PI);
        hipR = hipR * 0.4 - 0.34 * cross;
        hipL = hipL * 0.4 + 0.22 * cross;
        spreadR = -0.02 - 0.14 * cross;
        spreadL = 0.02 + 0.1 * cross;
        kneeR += 0.3 * cross;
        liftR += 0.035 * cross;
      } else if (foot.kind === 'chase' || foot.kind === 'recover') {
        // 전후 스텝 — 걸어가듯 한 발씩
        const c = Math.cos(ph * Math.PI * 2);
        const s2 = Math.sin(ph * Math.PI * 2);
        hipL = hipL * 0.55 + 0.12 * c;
        hipR = hipR * 0.55 - 0.12 * c;
        liftL += Math.max(0, s2) * 0.035;
        liftR += Math.max(0, -s2) * 0.035;
      } else if (foot.kind === 'lunge') {
        hipR = 0.72; kneeR = 0.3; hipL = -0.42; kneeL = 0.62;
        spreadL = 0.1; spreadR = -0.1;
        liftR = Math.max(0, 0.25 - ph) * 0.1;
      }
    }

    // 관절 목표 → 부드러운 보간 (스텝이 바뀌는 순간 다리가 튀지 않게)
    const ps = this._pose;
    const pk = Math.min(1, dt * 26);
    ps.hl += ((hipL - baseCrouch * 0.32) - ps.hl) * pk;
    ps.hr += ((hipR - baseCrouch * 0.32) - ps.hr) * pk;
    ps.kl += ((kneeL + baseCrouch * 1.05) - ps.kl) * pk;
    ps.kr += ((kneeR + baseCrouch * 1.05) - ps.kr) * pk;
    ps.sl += ((spreadL + baseCrouch * 0.10 + (s.legSpread || 0)) - ps.sl) * pk;
    ps.sr += ((spreadR - baseCrouch * 0.10 - (s.legSpread || 0)) - ps.sr) * pk;

    // 준비 자세 — 무릎을 굽혀 앉고 발을 살짝 벌립니다
    this.legL.hip.rotation.x = ps.hl;
    this.legR.hip.rotation.x = ps.hr;
    this.legL.knee.rotation.x = ps.kl;
    this.legR.knee.rotation.x = ps.kr;
    this.legL.hip.rotation.z = ps.sl;
    this.legR.hip.rotation.z = ps.sr;
    // 반바지 통은 다리 회전의 일부만 따라가 허벅지가 밖으로 새지 않게
    const sho = (v) => -v * 0.86;   // 다리 회전을 반바지가 더 따라가 허벅지가 새지 않게
    this.legL.shortSleeve.rotation.x = sho(this.legL.hip.rotation.x);
    this.legR.shortSleeve.rotation.x = sho(this.legR.hip.rotation.x);
    this.legL.shortSleeve.rotation.z = -this.legL.hip.rotation.z * 0.45;
    this.legR.shortSleeve.rotation.z = -this.legR.hip.rotation.z * 0.45;
    // 무릎을 굽힌 만큼 골반을 낮춰 발이 땅에서 뜨지 않게
    this.hips.position.y = 0.96 - baseCrouch * 0.16 - (ps.kl + ps.kr) * 0.035 - sd * 0.22 + this.land * 0.05;

    // 발(신발) 들기 — 양발이 번갈아 떨어져 실제로 딛는 느낌
    this.legL.ankle.position.y = this._legBase.l + liftL * 0.9;
    this.legR.ankle.position.y = this._legBase.r + liftR * 0.9;
    this.legL.ankle.rotation.x = -this.legL.knee.rotation.x * 0.45;
    this.legR.ankle.rotation.x = -this.legR.knee.rotation.x * 0.45;

    // 왼팔(월드 +x) — 반대팔로 균형 (어깨 밖으로 자연스럽게)
    this.armR.shoulder.rotation.x = -sw * stride * 0.9 + lg * 0.25 - 0.18;
    this.armR.shoulder.rotation.z = 0.12 - sp * 0.35 - lg * 0.5;
    this.armR.elbow.rotation.x = -0.45 - runK * 0.25 - lg * 0.3;
    // 서브 준비 — 셔틀을 든 반대손을 가슴 앞으로 들어 올립니다
    if (s.serveHold) {
      const k = Math.min(1, dt * 10);
      this.armR.shoulder.rotation.x += (-0.95 - this.armR.shoulder.rotation.x) * k;
      this.armR.shoulder.rotation.z += (0.05 - this.armR.shoulder.rotation.z) * k;
      this.armR.elbow.rotation.x += (-0.95 - this.armR.elbow.rotation.x) * k;
    }

    // ---- 휴식: 물 마시기 / 수건으로 땀 닦기 ----
    if (this.restA && !this.swingState) {
      const r = this.restA;
      r.t += dt;
      const k = Math.min(1, r.t / r.dur);
      const rise = Math.min(1, k / 0.28);
      const fall = k > 0.74 ? Math.min(1, (k - 0.74) / 0.26) : 0;
      const lift = Math.max(0, rise - fall);
      if (r.kind === 'drink') {
        this.armR.shoulder.rotation.x = -0.18 - lift * 1.72;
        this.armR.shoulder.rotation.z = 0.12 - lift * 0.62;
        this.armR.elbow.rotation.x = -0.45 - lift * 1.5;
        this.bottleProp.rotation.x = -1.05 * lift;
        this.head.rotation.x = -0.24 * lift;
        this.restLean = 0.25 * lift;
      } else {
        // 이마를 팔뚝/수건으로 훑는 동작
        const sweep = Math.sin(Math.max(0, Math.min(1, (k - 0.18) / 0.6)) * Math.PI);
        this.armR.shoulder.rotation.x = -0.18 - lift * 1.6;
        this.armR.shoulder.rotation.z = 0.12 + sweep * 0.62 * r.side;
        this.armR.elbow.rotation.x = -0.45 - lift * 1.62;
        this.towelProp.rotation.z = (sweep - 0.5) * 0.5 * r.side;
        this.head.rotation.x = 0.06 + lift * 0.14;
        this.restLean = 0.2 * lift;
      }
      if (k >= 1) {
        this.restA = null;
        this.bottleProp.visible = false;
        this.towelProp.visible = false;
        this.head.rotation.x = 0;
        this.restLean = 0;
      }
    }

    // 오른팔(월드 -x) — 라켓 든 채
    let sx = -0.45, sz = -0.18, ex = -0.8;
    if (!this.swingState) {
      sx = -0.34 + Math.sin(this.phase * 0.9) * 0.05;
      sz = -0.18;
      ex = -0.8;
    } else {
      const st = this.swingState;
      st.t += dt;
      const p = Math.min(1, st.t / st.dur);
      const key = st.type;
      if (key === 'smash') {
        // 뒤로 크게 → 머리 위 → 내리꽂기
        if (p < 0.3) { const k = p / 0.3; sx = -0.55 - k * 2.1; sz = -0.85 - k * 0.5; ex = -1.15 - k * 0.9; }
        else if (p < 0.5) { const k = (p - 0.3) / 0.2; sx = -2.65 + k * 2.9; sz = -1.35 + k * 2.0; ex = -2.05 + k * 1.7; }
        else { const k = (p - 0.5) / 0.5; sx = 0.25 + k * 0.5; sz = 0.65 + k * 0.5; ex = -0.35 + k * 0.3; }
      } else if (key === 'clear' || key === 'serveLong') {
        if (p < 0.35) { const k = p / 0.35; sx = -0.55 - k * 1.7; sz = -0.85 + k * 0.2; ex = -1.15 - k * 0.7; }
        else if (p < 0.62) { const k = (p - 0.35) / 0.27; sx = -2.25 + k * 2.3; sz = -0.65 + k * 1.1; ex = -1.85 + k * 1.25; }
        else { const k = (p - 0.62) / 0.38; sx = 0.05 + k * 0.3; sz = 0.45 + k * 0.55; ex = -0.6 + k * 0.2; }
      } else if (key === 'drop') {
        if (p < 0.35) { const k = p / 0.35; sx = -0.55 - k * 1.3; sz = -0.85; ex = -1.15 - k * 0.5; }
        else if (p < 0.62) { const k = (p - 0.35) / 0.27; sx = -1.85 + k * 1.5; sz = -0.85 + k * 1.2; ex = -1.65 + k * 0.9; }
        else { const k = (p - 0.62) / 0.38; sx = -0.35 + k * 0.2; sz = 0.35 + k * 0.2; ex = -0.75 + k * 0.15; }
      } else if (key === 'under' || key === 'lift' || key === 'serve') {
        if (p < 0.4) { const k = p / 0.4; sx = 0.55 + k * 0.7; sz = -0.4; ex = -0.5 - k * 0.4; }
        else if (p < 0.68) { const k = (p - 0.4) / 0.28; sx = 1.25 - k * 1.9; sz = -0.4 - k * 0.5; ex = -0.9 + k * 0.1; }
        else { const k = (p - 0.68) / 0.32; sx = -0.65 + k * 0.1; sz = -0.9 + k * 0.3; ex = -0.8 + k * 0.1; }
      } else if (key === 'drive' || key === 'push' || key === 'hairpin' || key === 'kill') {
        if (p < 0.35) { const k = p / 0.35; sx = -0.3 - k * 0.6; sz = -0.3 + k * 0.3; ex = -1.4 - k * 0.3; }
        else { const k = (p - 0.35) / 0.65; sx = -0.9 + k * 1.1; sz = 0 + k * 0.9; ex = -1.7 + k * 0.5; }
      }
      if (p >= 1) this.swingState = null;
    }
    // 슬라이딩 동안 반대팔을 바닥 쪽으로 뻗어 균형을 잡습니다
    if (sd > 0.02) {
      this.armR.shoulder.rotation.x += ((-0.18 - sd * 0.75) - this.armR.shoulder.rotation.x) * Math.min(1, dt * 18);
      this.armR.shoulder.rotation.z += ((0.12 + sd * 0.55) - this.armR.shoulder.rotation.z) * Math.min(1, dt * 18);
    }
    // 라켓 팔은 반대쪽(-x)이라 좌우 회전(z)만 부호를 뒤집어 미러링합니다
    this.armL.shoulder.rotation.x += (sx - this.armL.shoulder.rotation.x) * Math.min(1, dt * 26);
    this.armL.shoulder.rotation.z += (-sz - this.armL.shoulder.rotation.z) * Math.min(1, dt * 26);
    this.armL.elbow.rotation.x += (ex - this.armL.elbow.rotation.x) * Math.min(1, dt * 22);

    // 몸통은 팔 스윙을 살짝 따라갑니다 (어깨만 도는 인형 느낌 방지)
    const twistTarget = -this.armL.shoulder.rotation.x * 0.055;
    this.torso.rotation.y += (twistTarget - this.torso.rotation.y) * Math.min(1, dt * 10);
    this.head.rotation.y += (-this.torso.rotation.y * 0.55 - this.head.rotation.y) * Math.min(1, dt * 10);

    // 발소리 — 실제 딛는 박자에 맞춰
    if (runK > 0.22 && this.onFootstep) {
      const step = Math.floor(this.gait / Math.PI);
      if (step !== this.footstep) { this.footstep = step; this.onFootstep(runK); }
    }
  }
}
