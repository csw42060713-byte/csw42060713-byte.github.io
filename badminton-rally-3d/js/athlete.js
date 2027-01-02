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
import { buildRacketModel } from './racket.js?v=1.29.28';
import { registerCanvasRepaint } from './canvasreg.js?v=1.29.28';

const SKIN = 0xb56341;   /* v1.28.57 — 밝은 경기장 조명(과노출) 아래에서 건강한 웜 피치로 보이도록 톤 보정 */
/* v1.21 — 접지 보정용 임시 벡터(매 프레임 재사용) */
const _ankW = new THREE.Vector3();
const _tossV = new THREE.Vector3();
/* v1.28.8 — 최종 발 고정(IK 핀)용 임시 벡터·쿼터니언(매 프레임 재사용) */
const _pinHip = new THREE.Vector3();
const _pinD = new THREE.Vector3();
const _pinQ = new THREE.Quaternion();
/* v1.28.10 — 신발 밑창 실제 접지 보정용 임시 쿼터니언·벡터(매 프레임 재사용) */
const _soleQ = new THREE.Quaternion();
const _soleDir = new THREE.Vector3();
/* v1.28.26 — _swingPose 옵션 버퍼(매 프레임 재사용) */
const _swPo = { backhand: false, fake: null, cross: false };
/* v1.28.23 — 매 호출마다 만들던 보간·이징 클로저를 모듈 상수로 옮김(프레임당 GC 할당 감소) */
const _e0a = (t) => t * t * (3 - 2 * t);
const _e0c01 = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
const _lrp = (a, b, k) => a + (b - a) * k;
const _c01 = (v) => Math.max(0, Math.min(1, v));
/* 발 좌표 변환 풀: _feet 안에서 W(lx,lz) 대신 재사용 객체를 돌려쓴다(호출 수 < 32, 보관 < 8회) */
const _wPool = [];
let _wPoolI = 0;
function _footW(lx, lz, rx, rz, cy, sy) {
  let o = _wPool[_wPoolI];
  if (!o) o = _wPool[_wPoolI] = { x: 0, z: 0 };
  _wPoolI = (_wPoolI + 1) & 31;
  o.x = rx + lx * cy + lz * sy; o.z = rz - lx * sy + lz * cy;
  return o;
}
/* v1.28.30 — 매 프레임 새로 만들던 클로저·객체 리터럴(GC 할당)을 모듈 함수로 옮김.
 *  _feet 안의 W/homeOf/initFeet/startSwing/footAir/distHome/solve 와
 *  update 안의 mix/exOf/extOf/dropOf/shear 가 매 프레임 할당되던 부분입니다. */
function _extOf(h, k, sp) {
  return (0.44 * Math.cos(h) + 0.42 * Math.cos(h + k)) * Math.cos(sp * 0.92);
}
function _dropOf(e, cap, extMax, k) {
  return Math.min(cap, Math.max(0, extMax - e)) * k;
}
function _shearShort(grp, hip) {
  /* 반바지 통 — 다리 뼈대(고관절)의 회전 순서·값·위치를 그대로 따라갑니다.
   *  (v1.17 다리 회전 따라가기 · v1.28.8 ZYX 동축·위치 추적) */
  const hipRot = hip.rotation;
  grp.matrixAutoUpdate = true;
  grp.rotation.order = hipRot.order;
  grp.rotation.set(hipRot.x, 0, hipRot.z);
  grp.position.set(hip.position.x, hip.position.y, hip.position.z);
  grp.scale.set(1, 1.08 + 0.10 * Math.min(1, Math.abs(hipRot.x)), 1);
}
/* 홈 발 자리(기본 스탠스) — 프레임 상수는 인스턴스 버퍼(fc)를 읽습니다. */
function _homeOfW(key, fc) {
  const side = key === 'L' ? -1 : 1;
  const lg = key === 'L' ? 0.40 : -0.34;
  const lf = fc.lgK * (1 - 0.9 * fc.recovK) * lg;
  /* v1.28.52 — 수비 준비·사이드 수비 발 자리(실제 경기·코칭 영상 참고).
   *  · 수비 준비: 라켓 쪽 발(L)을 2cm 뒤·반대발을 2cm 앞에 둔 평행 와이드 스탠스.
   *  · 사이드 수비: 나가는 쪽 발(isLead)을 옆으로 크게(0.38m) + 살짝 앞(0.10m) 디디고,
   *    남는 발은 반대쪽에 두어 다리를 낮고 길게 편 사이드 런지가 됩니다. */
  const isLead = side === fc.leadSign;
  /* v1.29.27 — 풀 리치 사이드 런지(사진 3): 리드 발 옆 0.32 · 뒷발(안쪽) 옆 0.17 → 두 발 간격 ≈ 1.25m,
   *  뒷다리는 거의 일직선 신전 · 골반은 약 0.50m. */
  const sdLat = fc.sdK > 0 ? (isLead ? fc.leadSign * 0.35 : -fc.leadSign * 0.02) * fc.sdK : 0;
  const sdFwd = fc.sdK > 0 ? (isLead ? 0.12 : -0.02) * fc.sdK : 0;
  const dfFwd = fc.defK * (key === 'L' ? -0.02 : 0.02);
  /* v1.28.80 — 로비 포즈: 시우는 한쪽 발 살짝 빼고(natural), 하린은 살짝 모은 귀여운 스탠스 */
  const lobbyFwd = fc.lobbyK > 0 ? fc.lobbyK * (fc.female
    ? (key === 'L' ? -0.020 : 0.045)
    : (key === 'L' ? 0.085 : -0.035)) : 0;
  const fwd = fc.stag + dfFwd + sdFwd + fc.serveK * (key === 'L' ? 0.21 : -0.19) + fc.recvK * (key === 'L' ? -0.24 : 0.18)
    + lf * fc.cosL
    + fc.underK * (key === 'L' ? 0.30 : -0.26)
    + lobbyFwd;
  return _footW(side * (fc.baseHalf + 0.02 * fc.recvK + 0.02 * fc.lgK + 0.015 * fc.underK) + sdLat + lf * fc.sinL, fwd,
    fc.rootX, fc.rootZ, fc.cy, fc.sy);
}
/* 발 스윙 시작 — 옵션 객체 대신 위치 인자 */
function _startStep(st, key, tx, tz, dur, hold, lift, ankY, ease) {
  const f = st[key];
  f.fx = f.x; f.fz = f.z;
  f.tx = tx; f.tz = tz;
  f.dur = Math.max(0.08, dur || 0.14);
  f.lift = lift == null ? 0.05 : lift;
  f.ankY = ankY == null ? f.ankY : ankY;
  f.hold = hold == null ? 0.84 : hold;
  f.ease = ease || '';
  f.swing = 1;
  st.last = key;
}

/* ============================================================
 * v1.28.80 — 로비 캐릭터 톡! 반응 목록 (시우=남 4종 · 하린=여 4종)
 *   사용자: "누를때마다 인게임 감정버튼 표현하기 어때?" · "여자 남자 나눠서" · "인게임에서만 되는것도 있고"
 *           · "여자하트도 만들자" · "캐릭터들 포즈 귀엽고 자연스럽게"
 *   · 로비 전용(무료 기본 인사·포즈) — 인게임 전용 도발(물 마시며 씩 웃기·하품·라켓 기타 등)과
 *     승리 세리머니(라켓 던지기 등)는 로비에서 절대 나오지 않습니다.
 *   · 하린 '깜찍 윙크'는 머리 위 핑크 하트 💕 팝업 + 두 손 하트 + 활짝 웃음(hearts: true).
 * ============================================================ */
export const LOBBY_TAP_SIWOO = [
  /* v1.28.91 — 실시간 rAF 톡! 지속 보강: 진입 0.14초 → 피크 유지 1.2초 이상 → 복귀 0.35초 */
  { id: 'fist_bump', name: '주먹 불끈', icon: '✊', line: '한 판 가자!', dur: 1.80 },
  { id: 'cool_hi', name: '쿨한 손인사', icon: '😎', line: '어, 왔어?', dur: 1.80 },
  { id: 'racket_tap', name: '라켓 톡톡', icon: '🏸', line: '가볍게 톡!', dur: 1.90 },
  { id: 'cheer_up', name: '파이팅', icon: '🔥', line: '파이팅!', dur: 1.80 },
];
export const LOBBY_TAP_HARIN = [
  { id: 'wave_both', name: '양손 살랑', icon: '👋', line: '안녕하세요!', dur: 1.80 },
  { id: 'hop_giggle', name: '총총 점프', icon: '🐰', line: '히히 신나!', dur: 1.80 },
  { id: 'wink_heart', name: '깜찍 윙크', icon: '💕', line: '두근두근!', dur: 1.95, hearts: true },
  { id: 'excited', name: '신난 포즈', icon: '✨', line: '좋았어!', dur: 1.85 },
];
export function lobbyTapList(female) { return female ? LOBBY_TAP_HARIN : LOBBY_TAP_SIWOO; }
/** v1.28.80 — 인게임 전용 감정표현/세리머니는 로비 톡! 목록에 없습니다(검증용 합집합) */
export const LOBBY_TAP_IDS = LOBBY_TAP_SIWOO.map((x) => x.id).concat(LOBBY_TAP_HARIN.map((x) => x.id));

function mat(color, opt) {
  return new THREE.MeshStandardMaterial(Object.assign({ color, roughness: 0.72, metalness: 0.03 }, opt || {}));
}

/* 라테 곡면 — 점 목록을 y축으로 회전시켜 매끈한 실루엣을 만듭니다
   (점은 y 오름차순으로 정리해야 법선이 바깥을 향합니다) */
function lathe(profile, material, segs, zScale, yRot, zfn) {
  const sorted = profile.slice().sort((a, b) => a[1] - b[1]);
  const pts = sorted.map((p) => new THREE.Vector2(Math.max(0.0002, p[0]), p[1]));
  const g = new THREE.LatheGeometry(pts, segs || 20);
  // 이음새(phi=0)를 정면이 아닌 옆으로 돌려 얼굴 한가운데 선이 보이지 않게
  g.rotateY(yRot == null ? Math.PI / 2 : yRot);
  // 회전 뒤에 앞뒤(z)만 눌러야 가로로 넓고 앞뒤로 얇은 사람 실루엣이 됩니다
  //  (v1.11) zfn 을 주면 높이마다 앞뒤 두께를 따로 줄일 수 있습니다 — 골반 밑단을
  //  다리 통 속으로 감춰 반바지가 치마처럼 퍼져 보이지 않게 할 때 사용합니다
  if (zfn) {
    const pos = g.attributes.position;
    for (let i = 0; i < pos.count; i++) pos.setZ(i, pos.getZ(i) * zfn(pos.getY(i)));
    pos.needsUpdate = true;
  } else if (zScale) g.scale(1, 1, zScale);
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

/* ============================================================
 * v1.28.57 — 고해상도 CanvasTexture(얼굴 512² · 유니폼 1024²) + 밀착 스포츠 헤어
 *  · 밝은 경기장 조명(ACES · hemi 1.38 · key 2.32 · 노출 1.2) 아래에서도
 *    과노출 없이 진하고 선명한 색이 유지되도록 캔버스 색을 HSL 로 보정해 그립니다.
 * ============================================================ */
function hexHsl(hex) {
  const r = ((hex >> 16) & 255) / 255, g = ((hex >> 8) & 255) / 255, b = (hex & 255) / 255;
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b);
  let h = 0, s = 0; const l = (mx + mn) / 2;
  if (mx !== mn) {
    const d = mx - mn;
    s = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn);
    if (mx === r) h = (g - b) / d + (g < b ? 6 : 0);
    else if (mx === g) h = (b - r) / d + 2;
    else h = (r - g) / d + 4;
    h /= 6;
  }
  return [h, s, l];
}
function hslHex(h, s, l) {
  h = ((h % 1) + 1) % 1; s = Math.max(0, Math.min(1, s)); l = Math.max(0, Math.min(1, l));
  const q = l < 0.5 ? l * (1 + s) : l + s - l * s;
  const p = 2 * l - q;
  const f = (t) => { t = ((t % 1) + 1) % 1; if (t < 1 / 6) return p + (q - p) * 6 * t; if (t < 0.5) return q; if (t < 2 / 3) return p + (q - p) * (2 / 3 - t) * 6; return p; };
  const to = (v) => Math.round(Math.max(0, Math.min(1, v)) * 255);
  return (to(f(h + 1 / 3)) << 16) | (to(f(h)) << 8) | to(f(h - 1 / 3));
}
function toneHex(hex, dS, dL) {
  const c = hexHsl(hex);
  return hslHex(c[0], c[1] + (dS || 0), c[2] + (dL || 0));
}
/* v1.28.57 — 선형(linear) RGB 곱으로 색을 깊게 만듭니다 — 강한 경기장 조명 아래에서도
 *  유니폼 색이 허옇게 물 빠지지 않도록 캔버스·단색 재질 색을 일관되게 보정합니다. */
function deepHex(hex, kr, kg, kb) {
  const f = (v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
  const g = (v) => { v = Math.max(0, Math.min(1, v)); const s = v <= 0.0031308 ? 12.92 * v : 1.055 * Math.pow(v, 1 / 2.4) - 0.055; return Math.round(Math.max(0, Math.min(1, s)) * 255); };
  return (g(f((hex >> 16) & 255) * kr) << 16) | (g(f((hex >> 8) & 255) * kg) << 8) | g(f(hex & 255) * kb);
}
function rgbCss(hex, a) {
  const r = (hex >> 16) & 255, g = (hex >> 8) & 255, b = hex & 255;
  return a == null ? 'rgb(' + r + ',' + g + ',' + b + ')' : 'rgba(' + r + ',' + g + ',' + b + ',' + a + ')';
}
/* v1.28.57 — 여자 캐릭터 키트(키아트 오른쪽 선수: 딥 네이비 + 민트 #1fd1b8 · 매트 다크 브라운 포니테일) */
const FEMALE_KIT = { shirt: 0x16264c, shorts: 0x101c3a, accent: 0x1fd1b8, hair: 0x2c1b12, sock: 0xf1fbf8, shoe: 0xffffff };
/* v1.28.57 — 라임 포인트 공통 톤(3D 재질·캔버스 텍스처가 같은 진하기로 렌더되도록 한 곳에서 보정) */
function accentTone(hex) { return deepHex(hex, 0.27, 0.74, 0.35); }
function accentToneD(hex) { return deepHex(hex, 0.20, 0.56, 0.22); }

/* v1.28.57 — 두상 프로파일(아래→위). v1.28.57 — 턱 밑 평평함을 없애고 아래턱을 둥글게(0.020 → 완만한 턱 곡선) */
const HEAD_PROFILE = [
  [0.002, 0.020],
  [0.014, 0.0235],
  [0.027, 0.030],
  [0.041, 0.041],
  [0.054, 0.056],
  [0.067, 0.078],
  [0.079, 0.100],
  [0.089, 0.124],
  [0.095, 0.147],
  [0.096, 0.168],
  [0.093, 0.189],
  [0.086, 0.209],
  [0.073, 0.227],
  [0.052, 0.243],
  [0.025, 0.254],
  [0.002, 0.258],
];
const HEAD_Y0 = 0.020, HEAD_Y1 = 0.258;
const FACE_HALF = 1.12;    /* 얼굴 텍스처가 펼쳐지는 정면 기준 좌우 반각(rad ≈ 64°) */
/* v1.28.57 — 유니폼 몸통 프로파일(아래→위). V넥·요크를 몸통 반지름에 맞춰 그릴 때도 사용 */
const CHEST_PROFILE = [
  [0.070, -0.126], [0.088, -0.100], [0.128, -0.072], [0.136, -0.010], [0.138, 0.07], [0.136, 0.15],
  [0.146, 0.23], [0.164, 0.31], [0.180, 0.380], [0.186, 0.428], [0.160, 0.474], [0.105, 0.515],
  [0.078, 0.545], [0.040, 0.572], [0.002, 0.568],
];
function chestRadius(y) {
  const P = CHEST_PROFILE;
  if (y <= P[0][1]) return P[0][0];
  for (let i = 1; i < P.length; i++) {
    if (P[i][1] < P[i - 1][1]) break;
    if (y <= P[i][1]) {
      const a = P[i - 1], b = P[i];
      return a[0] + (b[0] - a[0]) * ((y - a[1]) / Math.max(1e-6, b[1] - a[1]));
    }
  }
  return P[P.length - 1][0];
}
function headRadius(y) {
  const P = HEAD_PROFILE;
  if (y <= P[0][1]) return P[0][0];
  for (let i = 1; i < P.length; i++) {
    if (y <= P[i][1]) {
      const a = P[i - 1], b = P[i];
      const t = (y - a[1]) / Math.max(1e-6, b[1] - a[1]);
      return a[0] + (b[0] - a[0]) * t;
    }
  }
  return P[P.length - 1][0];
}

/* v1.28.57 — 자연스러운 헤어라인: [|방위각|(rad, 0=정면·π=뒤통수), 머리카락 시작 높이] */
const HAIRLINE = [
  [0.00, 0.204],
  [0.25, 0.202],
  [0.55, 0.194],
  [0.85, 0.180],
  [1.08, 0.163],
  [1.18, 0.146],
  [1.26, 0.124],
  [1.36, 0.116],
  [1.46, 0.128],
  [1.54, 0.152],
  [1.66, 0.160],
  [1.80, 0.150],
  [1.92, 0.118],
  [2.10, 0.100],
  [2.40, 0.084],
  [2.75, 0.078],
  [Math.PI, 0.075],
];
function hairlineY(a) {
  const T = HAIRLINE;
  if (a <= T[0][0]) return T[0][1];
  for (let i = 1; i < T.length; i++) {
    if (a <= T[i][0]) {
      const p = T[i - 1], q = T[i];
      const t = (a - p[0]) / (q[0] - p[0]);
      const e = t * t * (3 - 2 * t);
      return p[1] + (q[1] - p[1]) * e;
    }
  }
  return T[T.length - 1][1];
}

/* v1.28.57 — 헤어 셸(두상을 살짝 크게 감싸는 매끄러운 헤어 캡) 표면 위의 점.
 *  헤어라인에서 정수리로 갈수록 두께(볼륨)가 자연스럽게 커집니다. */
function hairShellPoint(az, y) {
  const hl = hairlineY(Math.abs(az));
  const s = Math.max(0, Math.min(1, (y - hl) / Math.max(0.02, 0.256 - hl)));
  const vol = 0.003 + 0.0125 * Math.pow(Math.min(1, s * 2.2), 0.8);
  const r = headRadius(Math.max(HEAD_Y0, Math.min(0.256, y))) + vol;
  const zs = 0.90 + 0.012 * s;
  return [r * Math.sin(az), y, r * zs * Math.cos(az)];
}

/* v1.28.57 — 헤어 셸 지오메트리: 방위각×헤어라인→정수리 격자 + 둥근 정수리 돔. 이음새는 뒤통수.
 *  v1.28.57 — 정수리 꼭짓점 뾰족한 봉우리 제거: 헤어라인→정수리 경계(Y_DOME 0.243)에서
 *  반지름 R_DOME(두상 0.052 + 볼륨 0.0155 = 0.0675) 위로 반타원 돔(높이 0.0295 · 꼭대기 0.2725)을
 *  이어 붙여 넓고 완만한 머리 숏컷 볼륨으로 마감합니다. (이전: 반지름 0.0285 돔이 띄엄띄엄 솟아 뿔처럼 보임) */
function buildHairShell() {
  const SEG = 80, ROWS = 12;
  const Y_DOME = 0.243, R_DOME = 0.0675, ZS_DOME = 0.912, H_DOME = 0.0295;
  /* 돔 행 [cosθ(반지름 계수), sinθ(높이 계수)] — 22.5° · 45° · 67.5° · 89° */
  const CAP = [[0.92388, 0.38268], [0.70711, 0.70711], [0.38268, 0.92388], [0.01745, 0.99985]];
  const ALL = ROWS + CAP.length - 1;   // 0..ROWS-1 = 헤어라인→정수리 경계, ROWS..ALL = 둥근 돔
  const pos = [], idx = [];
  const col = ALL + 1;
  for (let i = 0; i <= SEG; i++) {
    const az = -Math.PI + (i / SEG) * Math.PI * 2;
    const hl = hairlineY(Math.abs(az));
    for (let j = 0; j <= ALL; j++) {
      if (j < ROWS) {
        const s = j / (ROWS - 1);
        const y = hl + (Y_DOME - hl) * s;
        const p = hairShellPoint(az, y);
        pos.push(p[0], p[1], p[2]);
        continue;
      }
      const cap = CAP[j - ROWS];
      const rr = R_DOME * cap[0];
      const yy = j === ALL ? Y_DOME + H_DOME : Y_DOME + H_DOME * cap[1];
      pos.push(rr * Math.sin(az), yy, rr * ZS_DOME * Math.cos(az));
    }
  }
  for (let i = 0; i < SEG; i++) {
    for (let j = 0; j < ALL; j++) {
      const a0 = i * col + j, a1 = (i + 1) * col + j, b0 = a0 + 1, b1 = a1 + 1;
      idx.push(a0, a1, b1, a0, b1, b0);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  // 뒤통수 이음새 법선 스무딩
  const nrm = geo.attributes.normal;
  for (let j = 0; j <= ALL; j++) {
    const i0 = j, i1 = SEG * col + j;
    let nx = nrm.getX(i0) + nrm.getX(i1), ny = nrm.getY(i0) + nrm.getY(i1), nz = nrm.getZ(i0) + nrm.getZ(i1);
    const L = Math.hypot(nx, ny, nz) || 1;
    nx /= L; ny /= L; nz /= L;
    nrm.setXYZ(i0, nx, ny, nz); nrm.setXYZ(i1, nx, ny, nz);
  }
  geo.computeBoundingSphere();
  return geo;
}

/* v1.28.60 — 여자 캐릭터 포니테일: 구슬 3~5개를 쌓은 경단 모양을 버리고,
 *  머리끈에서 매끈하게 흘러내려 아래로 갈수록 날렵하게 좁아지는 단일 곡선 테이퍼 메쉬.
 *  Catmull-Rom 곡선을 따라 원형 단면(좌우로 살짝 납작)을 쓸어 올립니다 — 한 덩어리(1 드로우콜). */
function buildPonytailGeometry() {
  const curve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0, 0.014, 0.002),
    new THREE.Vector3(0, -0.014, -0.030),
    new THREE.Vector3(0, -0.062, -0.058),
    new THREE.Vector3(0, -0.122, -0.067),
    new THREE.Vector3(0, -0.184, -0.055),
    new THREE.Vector3(0, -0.238, -0.032),
    new THREE.Vector3(0, -0.276, -0.006),
  ], false, 'catmullrom', 0.5);
  const ROWS = 32, RAD = 16;
  /* 단면 반지름 프로필 — 머리끈 아래에서 살짝 퍼졌다가(0.046) 끝(0.0014)으로 뾰족하게 모입니다 */
  const PROFILE = [0.020, 0.036, 0.044, 0.046, 0.044, 0.039, 0.032, 0.024, 0.0145, 0.0062, 0.0014];
  const pos = [], idx = [];
  const P = new THREE.Vector3(), T = new THREE.Vector3(), N = new THREE.Vector3();
  const side = new THREE.Vector3(1, 0, 0);
  for (let r = 0; r <= ROWS; r++) {
    const t = r / ROWS;
    curve.getPoint(t, P);
    curve.getTangent(t, T).normalize();
    N.crossVectors(side, T).normalize();
    const f = t * (PROFILE.length - 1);
    const i0 = Math.min(PROFILE.length - 2, Math.floor(f));
    const k = f - i0;
    const rad = PROFILE[i0] + (PROFILE[i0 + 1] - PROFILE[i0]) * (k * k * (3 - 2 * k));
    for (let j = 0; j <= RAD; j++) {
      const a = (j / RAD) * Math.PI * 2;
      const cx = Math.cos(a) * rad * 0.90;
      const cy = Math.sin(a) * rad;
      pos.push(P.x + side.x * cx + N.x * cy, P.y + side.y * cx + N.y * cy, P.z + side.z * cx + N.z * cy);
    }
  }
  for (let r = 0; r < ROWS; r++) {
    for (let j = 0; j < RAD; j++) {
      const a = r * (RAD + 1) + j, b = (r + 1) * (RAD + 1) + j;
      idx.push(a, b, b + 1, a, b + 1, a + 1);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  geo.computeBoundingSphere();
  return geo;
}

/* v1.28.57 — 납작한 곡면 머리카락 가닥(타원체)을 두피 표면에 밀착·겹쳐 배치 */
let _lockSphere = null;
const _lockV = { ta: null, tu: null, n: null, fl: null, wd: null, m: null };
function placeLock(group, material, az, y, fAz, fUp, hLen, hWid, hThk, embed) {
  if (!_lockSphere) _lockSphere = new THREE.SphereGeometry(1, 14, 10);
  const e = 0.02;
  const p = hairShellPoint(az, y);
  const pa = hairShellPoint(az + e, y);
  const pb = hairShellPoint(az, Math.min(0.254, y + e));
  const pc = hairShellPoint(az, Math.max(0.02, y - e));
  const ta = new THREE.Vector3(pa[0] - p[0], pa[1] - p[1], pa[2] - p[2]).normalize();
  const tu = new THREE.Vector3(pb[0] - pc[0], pb[1] - pc[1], pb[2] - pc[2]).normalize();
  const n = new THREE.Vector3().crossVectors(ta, tu).normalize();
  const fl = new THREE.Vector3().addScaledVector(ta, fAz).addScaledVector(tu, fUp);
  if (fl.lengthSq() < 1e-6) fl.copy(ta);
  fl.normalize();
  const wd = new THREE.Vector3().crossVectors(n, fl).normalize();
  const m = new THREE.Mesh(_lockSphere, material);
  m.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(fl, wd, n));
  const off = embed == null ? 0.0045 : embed;
  m.position.set(p[0] - n.x * off, p[1] - n.y * off, p[2] - n.z * off);
  m.scale.set(hLen, hWid, hThk);
  m.castShadow = false; m.receiveShadow = false;
  group.add(m);
  return m;
}

/* v1.28.57 — 2D 캔버스 → CanvasTexture 도우미
 *  v1.28.91 — GPU 컨텍스트 복구 후 캔버스 내용 소실 대비: 마지막 그리기 함수를 기억해 재페인트 등록 */
function makeCanvasTex(size, draw) {
  const canvas = document.createElement('canvas');
  canvas.width = size; canvas.height = size;
  const ctx = canvas.getContext('2d');
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  let lastDraw = draw;
  const o = { canvas, ctx, tex, redraw(fn) { lastDraw = fn; ctx.clearRect(0, 0, size, size); fn(ctx, size); tex.needsUpdate = true; } };
  registerCanvasRepaint(() => { ctx.clearRect(0, 0, size, size); lastDraw(ctx, size); tex.needsUpdate = true; });
  draw(ctx, size);
  return o;
}

/* ============================================================
 * v1.28.57 — 얼굴 텍스처(512×512): 순하고 밝은 호감형 스포츠 캐릭터
 *  · 크고 둥근 눈(세로로 키운 아몬드형) + 흰자 위/아래를 거의 채우는 큰 홍채(눈 세로의 86%)
 *  · 따뜻한 다크브라운 그라데이션 홍채 · 큰 하이라이트 2점(큰 원 + 작은 원) → 초롱초롱한 눈빛
 *  · 부드러운 아치형 윗속눈썹(치켜올린 눈꼬리 윙 제거) · 완만한 미소형 눈썹
 *  · 턱에서 살짝 올린 입 위치 · 날카로운 이빨 선 없는 부드럽고 밝은 미소
 *  · 은은하고 건강한 피치 홍조 · 부드럽게 다듬은 콧날 음영
 * ============================================================ */
function drawFace(g, o) {
  o = o || {};
  const S = 512;
  const rival = !!o.rival;
  const female = !!o.female;   // v1.28.57 — 여자 캐릭터 얼굴: 속눈썹·밝은 눈빛·자연스러운 홍조·미소
  const skin = o.skin != null ? o.skin : SKIN;
  const hair = o.hair != null ? o.hair : 0x1e1c1e;
  const base = toneHex(skin, -0.02, 0.06);   /* 얼굴은 수직면이라 살짝 밝게 — 목·팔과 같은 톤으로 보이게 */
  const light = toneHex(base, -0.04, 0.08);
  const shade = toneHex(base, 0.13, -0.11);
  const deep = toneHex(base, 0.17, -0.22);
  const blush = 0xc9775a;
  const browCol = toneHex(hair, 0.05, 0.055);
  const CY = (y) => (HEAD_Y1 - y) / (HEAD_Y1 - HEAD_Y0) * S;
  const CX = (x, y) => {
    const rr = Math.max(0.01, headRadius(Math.max(HEAD_Y0, Math.min(HEAD_Y1, y))));
    return S / 2 + Math.asin(Math.max(-1, Math.min(1, x / rr))) * (S / (2 * FACE_HALF));
  };
  const grad = (x0, y0, r0, r1, stops) => {
    const gr = g.createRadialGradient(x0, y0, r0, x0, y0, r1);
    stops.forEach((st) => gr.addColorStop(st[0], st[1]));
    return gr;
  };

  // 1) 피부 바탕 — 건강한 웜 피치 톤
  g.fillStyle = rgbCss(base);
  g.fillRect(0, 0, S, S);

  // 2) 입체 음영 — 정면은 밝고 옆은 부드럽게 (v1.28.57: 가장자리·턱 음영을 옅게)
  let lg = g.createLinearGradient(0, 0, S, 0);
  lg.addColorStop(0, rgbCss(shade, 0.55)); lg.addColorStop(0.16, rgbCss(shade, 0));
  lg.addColorStop(0.84, rgbCss(shade, 0)); lg.addColorStop(1, rgbCss(shade, 0.55));
  g.fillStyle = lg; g.fillRect(0, 0, S, S);
  // 이마·미간 하이라이트
  g.fillStyle = grad(256, 196, 6, 128, [[0, rgbCss(light, 0.58)], [1, rgbCss(light, 0)]]);
  g.fillRect(0, 50, S, 260);
  // 볼 홍조 — 은은하고 건강한 피치 (살짝 더 또렷하게 · 부드러운 3단 그라데이션)
  [-1, 1].forEach((sd) => {
    const bx = CX(sd * 0.050, 0.102), by = CY(0.102);
    g.fillStyle = grad(bx, by, 2, 52, [[0, rgbCss(blush, 0.40)], [0.55, rgbCss(blush, 0.16)], [1, rgbCss(blush, 0)]]);
    g.beginPath(); g.arc(bx, by, 52, 0, 7); g.fill();
    /* v1.28.57 — 여자 캐릭터: 자연스러운 홍조 한 겹 더(넓고 부드럽게) */
    if (female) {
      g.fillStyle = grad(bx, by, 2, 64, [[0, rgbCss(blush, 0.22)], [0.6, rgbCss(blush, 0.08)], [1, rgbCss(blush, 0)]]);
      g.beginPath(); g.arc(bx, by, 64, 0, 7); g.fill();
    }
  });
  // 턱선·아랫면 음영 — 부드럽게 (평평한 짙은 그늘 제거)
  lg = g.createLinearGradient(0, CY(0.075), 0, S);
  lg.addColorStop(0, rgbCss(shade, 0)); lg.addColorStop(1, rgbCss(deep, 0.30));
  g.fillStyle = lg; g.fillRect(0, CY(0.075), S, S - CY(0.075));
  // 헤어라인 아래 옅은 그늘
  g.fillStyle = grad(256, 108, 16, 180, [[0, rgbCss(deep, 0.22)], [1, rgbCss(deep, 0)]]);
  g.fillRect(0, 0, S, 220);
  // 둥근 턱 끝 은은한 하이라이트
  g.fillStyle = grad(256, CY(0.050), 2, 40, [[0, rgbCss(light, 0.22)], [1, rgbCss(light, 0)]]);
  g.beginPath(); g.ellipse(256, CY(0.050), 34, 20, 0, 0, 7); g.fill();

  // 3) 눈 — 크고 둥글고 순한 눈매
  [-1, 1].forEach((sd) => {
    const ex = CX(sd * 0.0315, 0.134), ey = CY(0.134);
    const ix = ex - sd * 44, ox = ex + sd * 48;
    const iy = ey + 4, oy = ey + 1;
    // 흰자(둥근 아몬드형) — 윗눈꺼풀 완만한 아치 · 아랫눈꺼풀 둥근 곡선
    g.beginPath();
    g.moveTo(ix, iy);
    g.bezierCurveTo(ix + sd * 12, ey - 32, ox - sd * 14, ey - 32, ox, oy);
    g.bezierCurveTo(ox - sd * 12, ey + 27, ix + sd * 14, ey + 29, ix, iy);
    g.closePath();
    g.fillStyle = '#fbf8f3'; g.fill();
    g.save(); g.clip();
    // 윗눈꺼풀 그림자 — 옅게
    g.fillStyle = 'rgba(92,58,42,0.14)';
    g.fillRect(Math.min(ix, ox) - 10, ey - 34, Math.abs(ox - ix) + 20, 12);
    // 홍채 — 눈 세로(약 45px)의 86%를 채우는 큰 원(반지름 19.5 · 지름 39px)
    const irx = ex + sd * 0.5, iry = ey - 0.8, ir = 19.5;
    const ig = g.createLinearGradient(irx, iry - ir, irx, iry + ir);
    ig.addColorStop(0, '#24120a'); ig.addColorStop(0.42, '#4a2812'); ig.addColorStop(0.78, '#8a4d20'); ig.addColorStop(1, '#b96f2e');
    g.fillStyle = ig; g.beginPath(); g.arc(irx, iry, ir, 0, 7); g.fill();
    // 홍채 테두리(진한 브라운 링)
    g.strokeStyle = '#1b0e08'; g.lineWidth = 2.4;
    g.beginPath(); g.arc(irx, iry, ir - 1.2, 0, 7); g.stroke();
    // 동공
    g.fillStyle = '#0d0705'; g.beginPath(); g.arc(irx, iry + 0.5, 8.6, 0, 7); g.fill();
    // 아래쪽 은은한 호박빛 반사(따뜻한 생기)
    g.strokeStyle = 'rgba(226,150,70,0.42)'; g.lineWidth = 2.6; g.lineCap = 'round';
    g.beginPath(); g.arc(irx, iry, ir - 5.2, Math.PI * 0.22, Math.PI * 0.78); g.stroke();
    // 하이라이트 2점 — 큰 원 + 작은 원, 초롱초롱한 눈빛
    g.fillStyle = '#ffffff';
    g.beginPath(); g.arc(irx - sd * 7.0, iry - 7.8, 6.4, 0, 7); g.fill();
    g.beginPath(); g.arc(irx + sd * 6.8, iry + 7.6, 3.2, 0, 7); g.fill();
    g.restore();
    // 부드러운 아치형 윗속눈썹 라인(치켜올린 눈꼬리 윙 없음)
    g.strokeStyle = '#241814'; g.lineCap = 'round'; g.lineJoin = 'round';
    g.lineWidth = 5.2;
    g.beginPath();
    g.moveTo(ix + sd * 1, iy - 0.5);
    g.bezierCurveTo(ix + sd * 12, ey - 34, ox - sd * 14, ey - 34, ox + sd * 1, oy - 0.5);
    g.stroke();
    /* v1.28.57 — 여자 캐릭터: 부드러운 윗속눈썹 + 바깥 눈꼬리 속눈썹 3가닥(또렷하지만 과하지 않게) */
    if (female) {
      g.strokeStyle = '#241814'; g.lineWidth = 2.6; g.lineCap = 'round';
      for (let k = 0; k < 3; k++) {
        const t0 = 0.50 + k * 0.17;
        const bx = ix + (ox - ix) * t0, by = ey - 26 + k * 3 + (k === 0 ? -4 : 0);
        g.beginPath(); g.moveTo(bx, by);
        g.quadraticCurveTo(bx + sd * 6, by - 6, bx + sd * (12 - k * 2.5), by - (11 - k * 2.5));
        g.stroke();
      }
    }
    // 아래 속눈썹 — 가늘고 부드럽게
    g.strokeStyle = 'rgba(70,42,30,0.40)'; g.lineWidth = 1.9;
    g.beginPath();
    g.moveTo(ox - sd * 3, oy + 5);
    g.bezierCurveTo(ox - sd * 12, ey + 27, ix + sd * 14, ey + 29, ix + sd * 3, iy + 1);
    g.stroke();
    // 눈꺼풀 주름 — 옅게
    g.strokeStyle = rgbCss(shade, 0.30); g.lineWidth = 1.8;
    g.beginPath();
    g.moveTo(ix + sd * 9, ey - 27);
    g.quadraticCurveTo(ex + sd * 2, ey - 38, ox - sd * 7, ey - 26);
    g.stroke();
  });

  // 4) 눈썹 — 완만한 미소형 아치, 부드러운 두께(각진 꺾임 제거 — 안쪽은 가늘게, 가운데 아치에서 살짝 두껍고 꼬리로 갈수록 가늘게)
  [-1, 1].forEach((sd) => {
    const y0 = rival ? 0.1588 : 0.1592, y1 = rival ? 0.1626 : 0.1632, y2 = rival ? 0.1602 : 0.1600;
    const p0x = CX(sd * 0.0125, y0), p0y = CY(y0);
    const p1x = CX(sd * 0.0310, y1), p1y = CY(y1);
    const p2x = CX(sd * 0.0505, y2), p2y = CY(y2);
    const th0 = 7.4, th1 = 8.8, th2 = 2.2;
    /* v1.28.57 — 여자 캐릭터: 눈썹 아치 중심선을 기준으로 세로만 0.76배 → 부드럽고 얇은 눈썹(남자 두께 불변) */
    g.save();
    if (female) { g.translate(0, p1y); g.scale(1, 0.76); g.translate(0, -p1y); }
    g.beginPath();
    g.moveTo(p0x - sd * 2, p0y - th0 * 0.5);
    g.quadraticCurveTo(p1x, p1y - th1 * 0.95, p2x + sd * 4, p2y - th2 * 0.4);
    g.lineTo(p2x + sd * 4, p2y + th2 * 0.6);
    g.quadraticCurveTo(p1x, p1y + th1 * 0.78, p0x - sd * 1, p0y + th0 * 0.56);
    g.closePath();
    g.fillStyle = rgbCss(browCol, 0.90); g.fill();
    g.restore();
  });

  // 5) 코 — 은은하게 부드러운 콧날 음영
  const nx = 256, ny = CY(0.107);
  g.fillStyle = grad(nx - 4, ny - 26, 1, 28, [[0, rgbCss(light, 0.42)], [1, rgbCss(light, 0)]]);
  g.beginPath(); g.ellipse(nx - 4, ny - 26, 10, 30, 0, 0, 7); g.fill();
  g.fillStyle = grad(nx + 18, ny - 10, 1, 20, [[0, rgbCss(shade, 0.36)], [1, rgbCss(shade, 0)]]);
  g.beginPath(); g.ellipse(nx + 18, ny - 10, 11, 26, 0, 0, 7); g.fill();
  g.fillStyle = grad(nx, ny + 15, 2, 26, [[0, rgbCss(deep, 0.34)], [1, rgbCss(deep, 0)]]);
  g.beginPath(); g.ellipse(nx, ny + 15, 28, 9, 0, 0, 7); g.fill();
  g.fillStyle = rgbCss(deep, 0.28);
  g.beginPath(); g.ellipse(nx - 20, ny + 6, 4.2, 2.6, 0.3, 0, 7); g.fill();
  g.beginPath(); g.ellipse(nx + 20, ny + 6, 4.2, 2.6, -0.3, 0, 7); g.fill();

  // 6) 입 — 턱에서 살짝 올린 위치(0.082) · 부드럽고 밝은 미소
  const my = CY(0.082), mx = 256;
  if (!rival) {
    const mL = CX(-0.0235, 0.082), mR = CX(0.0235, 0.082);
    // 입 안(따뜻한 로즈브라운) — 둥근 미소 곡선
    g.beginPath();
    g.moveTo(mL, my - 7);
    g.quadraticCurveTo(mx, my + 9, mR, my - 7);
    g.quadraticCurveTo(mx, my + 38, mL, my - 7);
    g.closePath();
    g.fillStyle = female ? '#a65a5c' : '#8a4a40'; g.fill();
    g.save(); g.clip();
    // 치아 — 날카로운 선·세로 홈 없이 부드럽게 둥근 흰 띠
    g.fillStyle = '#fdf8ef';
    g.beginPath();
    g.moveTo(mL - 4, my - 14); g.lineTo(mR + 4, my - 14); g.lineTo(mR + 4, my - 2);
    g.quadraticCurveTo(mx, my + 26, mL - 4, my - 2); g.closePath(); g.fill();
    // 윗입술 아래 은은한 그늘
    g.fillStyle = 'rgba(120,70,55,0.15)';
    g.fillRect(mL - 4, my - 14, mR - mL + 8, 8);
    g.restore();
    // 입술 테두리 — 부드러운 로즈브라운(여자 캐릭터는 살짝 로지한 립 톤)
    g.strokeStyle = female ? '#b0565c' : '#8a4a3e'; g.lineWidth = female ? 3.4 : 3.0; g.lineJoin = 'round'; g.lineCap = 'round';
    g.beginPath();
    g.moveTo(mL, my - 7);
    g.quadraticCurveTo(mx, my + 9, mR, my - 7);
    g.quadraticCurveTo(mx, my + 38, mL, my - 7);
    g.stroke();
    // 아랫입술 하이라이트
    g.fillStyle = grad(mx, my + 22, 1, 24, [[0, rgbCss(light, 0.5)], [1, rgbCss(light, 0)]]);
    g.beginPath(); g.ellipse(mx, my + 22, 30, 8, 0, 0, 7); g.fill();
    // 입꼬리 부드러운 볼륨
    g.fillStyle = rgbCss(deep, 0.22);
    g.beginPath(); g.arc(mL - 1, my - 7, 2.6, 0, 7); g.fill();
    g.beginPath(); g.arc(mR + 1, my - 7, 2.6, 0, 7); g.fill();
  } else {
    // 라이벌 — 살짝 올라간 다문 입매(무섭지 않은 쿨하고 깔끔한 경쟁자)
    const mL = CX(-0.0215, 0.082), mR = CX(0.0215, 0.082);
    g.strokeStyle = '#7a3c32'; g.lineWidth = 3.6; g.lineCap = 'round';
    g.beginPath(); g.moveTo(mL, my - 3); g.quadraticCurveTo(mx, my + 8, mR, my - 3); g.stroke();
    g.strokeStyle = rgbCss(shade, 0.35); g.lineWidth = 2.2;
    g.beginPath(); g.moveTo(mL + 16, my + 12); g.quadraticCurveTo(mx, my + 18, mR - 16, my + 12); g.stroke();
    g.fillStyle = grad(mx, my + 24, 1, 20, [[0, rgbCss(light, 0.40)], [1, rgbCss(light, 0)]]);
    g.beginPath(); g.ellipse(mx, my + 24, 26, 7, 0, 0, 7); g.fill();
  }
  // 턱 밑 옅은 그늘
  g.fillStyle = grad(mx, CY(0.042), 2, 30, [[0, rgbCss(deep, 0.22)], [1, rgbCss(deep, 0)]]);
  g.beginPath(); g.ellipse(mx, CY(0.042), 34, 12, 0, 0, 7); g.fill();
  /* v1.28.57 — 검증용 얼굴 스펙(텍스처 캔버스에 기록): 눈 세로 45px 중 홍채 지름 39px(86.7%) · 입 위치 0.082 */
  if (g.canvas) g.canvas.__faceSpec = { rival: rival, female: female, eyeH: 45, irisR: 19.5, irisD: 39, irisFill: 0.867, irisY: +(CY(0.134) - 0.8).toFixed(2), blink: 0, mouthY: 0.082, browTh: female ? [5.6, 6.6, 1.7] : [7.4, 8.8, 2.2] };
}

/* ============================================================
 * v1.28.57 — 유니폼 텍스처(1024×1024): V넥 칼라 · 어깨 배색 · 옆선 라임/네이비 · 등번호
 *  라테 둘레(u: 0.75=정면 · 0.25=뒤 · 0/1=+x 옆선 이음새)와 높이(v: 밑단→목)에 맞춰
 *  직접 그려 넣어 몸통 곡면에 빈틈없이 붙습니다(떠 있던 3D 막대 제거).
 * ============================================================ */
/* ============================================================
 * v1.28.57 — 여자 캐릭터 유니폼 텍스처(1024²): 딥 네이비 + 민트(#1fd1b8) 배색
 *  · 민트 V넥 파이핑 · 어깨 민트 라인 · 옆구리 민트 사선 커브 · 밑단 민트 밴드 · 흰 등번호
 * ============================================================ */
function drawJerseyFemale(g, S, o) {
  const W = S, H = S;
  const Y_TOP = 0.568, Y_HEM = -0.126, SPAN = Y_TOP - Y_HEM;
  const cy = (y) => (Y_TOP - y) / SPAN * H;
  const degX = (d) => 768 + d * (W / 360);
  const shirt = o.shirt != null ? o.shirt : FEMALE_KIT.shirt, accentHex = o.accent != null ? o.accent : FEMALE_KIT.accent;
  /* 조명(밝은 경기장) 아래에서도 딥 네이비·민트가 선명하게 보이도록 선형 곱으로 보정 */
  const base = deepHex(shirt, 0.26, 0.30, 0.55);
  const baseD = deepHex(shirt, 0.24, 0.26, 0.46);
  const yoke = deepHex(shirt, 0.22, 0.24, 0.42);
  const trim = deepHex(shirt, 0.20, 0.16, 0.30);
  const accent = deepHex(accentHex, 0.18, 0.78, 0.74);
  const accentD = deepHex(accentHex, 0.12, 0.62, 0.58);

  g.fillStyle = rgbCss(base); g.fillRect(0, 0, W, H);

  const pattern = () => {
    // 1) 어깨 요크(짙은 네이비) + 민트 파이핑
    const yokeY = (d) => 0.432 + 0.034 * Math.abs(Math.sin(d * Math.PI / 180));
    g.beginPath();
    g.moveTo(degX(-180), 0);
    for (let d = -180; d <= 180; d += 3) g.lineTo(degX(d), cy(yokeY(d)));
    g.lineTo(degX(180), 0); g.closePath();
    g.fillStyle = rgbCss(yoke); g.fill();
    g.beginPath();
    for (let d = -180; d <= 180; d += 3) { const X = degX(d), Y = cy(yokeY(d)); if (d === -180) g.moveTo(X, Y); else g.lineTo(X, Y); }
    g.strokeStyle = rgbCss(accent); g.lineWidth = 6; g.stroke();

    // 2) 옆구리 민트 사선 패널 (±90° 방향에서 아래로 갈수록 앞으로 휘는 커브)
    [-1, 1].forEach((sd) => {
      g.beginPath();
      g.moveTo(degX(sd * 96), cy(0.42));
      g.quadraticCurveTo(degX(sd * 104), cy(0.14), degX(sd * 66), cy(-0.094));
      g.lineTo(degX(sd * 44), cy(-0.094));
      g.quadraticCurveTo(degX(sd * 84), cy(0.14), degX(sd * 76), cy(0.42));
      g.closePath();
      g.fillStyle = rgbCss(accent); g.fill();
      g.strokeStyle = rgbCss(accentD); g.lineWidth = 3; g.stroke();
    });

    // 3) V넥 — 민트 트림 + 흰 파이핑(여성 컷: 살짝 넓은 브이)
    const degAtX = (x, y) => Math.asin(Math.max(-1, Math.min(1, x / Math.max(0.02, chestRadius(y))))) * 180 / Math.PI;
    const vEdge = (xTop, yTop, xTip, yTip) => {
      const pts = [];
      for (let i = 0; i <= 10; i++) { const t = i / 10, y = yTop + (yTip - yTop) * t, x = xTop + (xTip - xTop) * t; pts.push([degX(degAtX(x, y)), cy(y)]); }
      return pts;
    };
    const vy0 = 0.540, vTip = 0.418, vIn = 0.472;
    const oL = vEdge(-0.070, vy0, 0, vTip), oR = vEdge(0.070, vy0, 0, vTip);
    const iL = vEdge(-0.046, vy0, 0, vIn), iR = vEdge(0.046, vy0, 0, vIn);
    g.beginPath();
    oL.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]));
    for (let i = oR.length - 1; i >= 0; i--) g.lineTo(oR[i][0], oR[i][1]);
    g.closePath(); g.fillStyle = rgbCss(trim); g.fill();
    g.beginPath();
    iL.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]));
    for (let i = iR.length - 1; i >= 0; i--) g.lineTo(iR[i][0], iR[i][1]);
    g.closePath(); g.fillStyle = rgbCss(baseD); g.fill();
    g.lineJoin = 'round'; g.lineCap = 'round';
    g.strokeStyle = rgbCss(accent); g.lineWidth = 9;
    g.beginPath();
    iL.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]));
    for (let i = iR.length - 1; i >= 0; i--) g.lineTo(iR[i][0], iR[i][1]);
    g.stroke();
    g.strokeStyle = 'rgba(255,255,255,0.85)'; g.lineWidth = 3;
    g.beginPath();
    iL.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]));
    for (let i = iR.length - 1; i >= 0; i--) g.lineTo(iR[i][0], iR[i][1]);
    g.stroke();

    // 4) 가슴 민트 얇은 라인(로고 자리)
    g.fillStyle = rgbCss(accent); g.fillRect(degX(-27), cy(0.352), 54 * (W / 360), 5);
    g.fillStyle = rgbCss(accentD); g.fillRect(degX(-27), cy(0.342), 34 * (W / 360), 3);

    // 5) 등번호 (뒤통수 = deg 180 → degX(-180) 자리)
    g.save();
    g.font = '900 236px system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.lineWidth = 14; g.strokeStyle = rgbCss(trim, 0.94); g.lineJoin = 'round';
    g.strokeText(String(o.number == null ? 7 : o.number), degX(-180), cy(0.315));
    g.fillStyle = 'rgba(255,255,255,0.96)';
    g.fillText(String(o.number == null ? 7 : o.number), degX(-180), cy(0.315));
    g.restore();
  };
  g.save(); pattern(); g.restore();
  g.save(); g.translate(-W, 0); pattern(); g.restore();

  // 밑단 트림(민트 밴드)
  g.fillStyle = rgbCss(trim);
  g.fillRect(0, cy(-0.094), W, H - cy(-0.094) + 2);
  g.fillStyle = rgbCss(accent);
  g.fillRect(0, cy(-0.088), W, 8);
}

function drawJersey(g, S, o) {
  if (o && o.female) return drawJerseyFemale(g, S, o);
  const W = S, H = S;
  const Y_TOP = 0.568, Y_HEM = -0.126, SPAN = Y_TOP - Y_HEM;
  const cy = (y) => (Y_TOP - y) / SPAN * H;
  const degX = (d) => 768 + d * (W / 360);
  const shirt = o.shirt, accentHex = o.accent;
  /* v1.28.57 — 강한 조명 보정: 렌더 후 진하고 선명한 스카이블루(#0c7ee0)+라임(#a6e820)이 되도록
   *  선형 곱으로 깊게 보정한 색으로 캔버스를 그립니다. */
  const base = deepHex(shirt, 0.35, 0.28, 0.95);
  const baseD = deepHex(shirt, 0.35, 0.24, 0.78);
  const yoke = deepHex(shirt, 0.30, 0.17, 0.60);
  const trim = deepHex(shirt, 0.25, 0.08, 0.30);
  const accent = accentTone(accentHex);
  const accentD = accentToneD(accentHex);

  g.fillStyle = rgbCss(base); g.fillRect(0, 0, W, H);

  const pattern = () => {
    // 1) 어깨 요크(짙은 로열 블루 배색) + 라임 파이핑
    const yokeY = (d) => 0.424 + 0.030 * Math.abs(Math.sin(d * Math.PI / 180));
    g.beginPath();
    g.moveTo(degX(-180), 0);
    for (let d = -180; d <= 180; d += 3) g.lineTo(degX(d), cy(yokeY(d)));
    g.lineTo(degX(180), 0); g.closePath();
    g.fillStyle = rgbCss(yoke); g.fill();
    g.beginPath();
    for (let d = -180; d <= 180; d += 3) {
      const X = degX(d), Y = cy(yokeY(d));
      if (d === -180) g.moveTo(X, Y); else g.lineTo(X, Y);
    }
    g.strokeStyle = rgbCss(accent); g.lineWidth = 5; g.stroke();

    // 2) 옆선 네이비 패널 + 라임 스트라이프 (±90°) — 바닥 밴드 위부터 겨드랑이까지
    const yTop = 0.452, yBot = -0.094;
    const hh = cy(yBot) - cy(yTop);
    [-1, 1].forEach((sd) => {
      const d0 = sd * 77, d1 = sd * 103;
      const x0 = Math.min(degX(d0), degX(d1)), wN = Math.abs(degX(d1) - degX(d0));
      g.fillStyle = rgbCss(yoke); g.fillRect(x0, cy(yTop), wN, hh);
      const s0 = sd * 85, s1 = sd * 95;
      const sx0 = Math.min(degX(s0), degX(s1)), wS = Math.abs(degX(s1) - degX(s0));
      g.fillStyle = rgbCss(accent); g.fillRect(sx0, cy(yTop), wS, hh);
      // 스트라이프 가장자리 짙은 라인
      g.fillStyle = rgbCss(accentD);
      g.fillRect(sx0 - 2, cy(yTop), 2, hh); g.fillRect(sx0 + wS, cy(yTop), 2, hh);
    });

    // 3) V넥 칼라 — 네이비 트림 + 라임 파이핑 (몸통 반지름에 맞춰 실제 x 폭 기준으로 연결)
    const degAtX = (x, y) => Math.asin(Math.max(-1, Math.min(1, x / Math.max(0.02, chestRadius(y))))) * 180 / Math.PI;
    const vEdge = (xTop, yTop, xTip, yTip) => {
      const pts = [];
      for (let i = 0; i <= 10; i++) {
        const t = i / 10, y = yTop + (yTip - yTop) * t, x = xTop + (xTip - xTop) * t;
        pts.push([degX(degAtX(x, y)), cy(y)]);
      }
      return pts;
    };
    const vy0 = 0.536, vTip = 0.432, vIn = 0.478;
    const oL = vEdge(-0.064, vy0, 0, vTip), oR = vEdge(0.064, vy0, 0, vTip);
    const iL = vEdge(-0.044, vy0, 0, vIn), iR = vEdge(0.044, vy0, 0, vIn);
    g.beginPath();
    oL.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]));
    for (let i = oR.length - 1; i >= 0; i--) g.lineTo(oR[i][0], oR[i][1]);
    g.closePath();
    g.fillStyle = rgbCss(trim); g.fill();
    g.beginPath();
    iL.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]));
    for (let i = iR.length - 1; i >= 0; i--) g.lineTo(iR[i][0], iR[i][1]);
    g.closePath();
    g.fillStyle = rgbCss(baseD); g.fill();
    g.strokeStyle = rgbCss(accent); g.lineWidth = 7; g.lineJoin = 'round'; g.lineCap = 'round';
    g.beginPath();
    iL.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]));
    for (let i = iR.length - 1; i >= 0; i--) g.lineTo(iR[i][0], iR[i][1]);
    g.stroke();

    // 4) 가슴 옆 사선 라임 스우시 (키아트 유니폼의 사이드 커브) — 아래로 갈수록 뾰족하게
    [-1, 1].forEach((sd) => {
      g.beginPath();
      g.moveTo(degX(sd * 78), cy(0.385));
      g.quadraticCurveTo(degX(sd * 56), cy(0.24), degX(sd * 33), cy(0.105));
      g.quadraticCurveTo(degX(sd * 47), cy(0.245), degX(sd * 69), cy(0.385));
      g.closePath();
      g.fillStyle = rgbCss(accent); g.fill();
    });

    // 5) 등번호 (뒤통수 = deg 180 → 잘못된 쪽 deg -180 자리에 그립니다)
    g.save();
    g.font = '900 236px system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.lineWidth = 14; g.strokeStyle = rgbCss(trim, 0.92); g.lineJoin = 'round';
    g.strokeText(String(o.number == null ? 7 : o.number), degX(-180), cy(0.315));
    g.fillStyle = 'rgba(255,255,255,0.95)';
    g.fillText(String(o.number == null ? 7 : o.number), degX(-180), cy(0.315));
    g.restore();
  };
  g.save(); pattern(); g.restore();
  g.save(); g.translate(-W, 0); pattern(); g.restore();

  // 밑단 트림 (둘레 전체)
  g.fillStyle = rgbCss(trim);
  g.fillRect(0, cy(-0.094), W, H - cy(-0.094) + 2);
  g.fillStyle = rgbCss(accent);
  g.fillRect(0, cy(-0.088), W, 4);
}

const OH_POSE = {
  /* v1.28.21 — 스매시 자세 전면 교정(뒷모습·실제 오버헤드 실루엣):
   *  A 테이크백: 라켓 어깨를 뒤로 감고(elbow out·sy -0.65) 손은 오른 어깨 뒤·위,
   *    라켓 헤드는 등 뒤로 깊게 (-0.43, 1.88, -0.71) — 뒤에서 봐도 라켓이 등 뒤로 처짐
   *  D 라켓 드롭: 팔꿈치가 어깨 위로 먼저 올라오고(1.51) 라켓 헤드는 등 뒤 아래(1.32)
   *  H 정타: 오른 어깨 위 앞에서 팔을 거의 펴고, 전완 회내로 라켓 헤드가 앞으로 기움
   *    (2.14 · 앞 0.60) — 뒤에서 봐도 세로 ‘거수경례’가 아니라 오른쪽 대각선
   *  F 팔로스루: 몸통을 대각선으로 가로질러 왼쪽 허리 쪽으로 감아 내려옴 */
  smash: {
    /* v1.28.57 — 스매시 정석 4단계(트로피 ㄴ자 → 등 뒤 라켓 드롭 → 전완 회내 임팩트 → 대각선 팔로우스루)
     *  A(p 0.30 트로피 ㄴ자): 팔꿈치를 어깨 높이로 옆·뒤에 들고(외전 90°) 전완을 수직으로 세워
     *    라켓 헤드가 머리 위·뒤(y≈1.80)에 서는 ㄴ자 실루엣 — 비라켓 팔은 셔틀을 가리키며 조준.
     *  D(p 0.44 등 뒤 드롭): 팔꿈치가 어깨 위로 먼저 올라가고(외회전) 라켓 헤드가 등 뒤 아래로
     *    깊게 떨어짐(실측 헤드 y≈1.0 · 뒤 z≈-0.45 — 3/4·측면에서 라켓이 등 뒤로 내려간 실루엣).
     *  H(p 0.60 임팩트): 팔꿈치를 최고 타점으로 펴며 전완·손목이 안쪽으로 회전(회내 roll +1.37→-1.70)
     *    하며 채찍처럼 내리꽂음.
     *  F(p 0.80 팔로우스루): 몸 왼쪽 아래로 대각선으로 감아 내려 착지·복귀. */
    t1: 0.30, t2: 0.44, hit: 0.60, fEnd: 0.80,
    A: { sx: -1.57, sz: 1.50, ex: -1.50, wr: 1.40, roll: 2.10, sy: 0.35 },
    D: { sx: -2.90, sz: 0.30, ex: -2.10, wr: 1.20, roll: 0.60, sy: -0.80 },   /* v1.29.27 — 라켓헤드를 등 뒤 아래(y≈1.04·뒤 −0.51)로 깊게 떨굼(사진 ④ 트로피/라켓 드롭) */
    /* v1.28.36 — 정타 팔을 머리 위 수직(12:30~1시)으로 세웁니다(실제 프로 영상 기준).
     *  v1.28.28의 sz 1.16·sy 0.46은 어깨→손이 수직에서 40° 밖에 벌어져 스틱처럼 옆으로 뻗었습니다
     *  (뒷모습 실측 상완 외측 42°·어깨→손 38°). 이제 어깨 안쪽돌림(sy 1.12)을 임팩트 직전에 크게
     *  풀어 상완 외측 ~12°·전완 ~13°·팔꿈치 폄 160~170°, 손이 어깨 위 0.49m(라켓 헤드 ~2.9m)에 섭니다.
     *  D(sy -0.80)→H(sy 1.12) 구간이 실제 스매시의 어깨 안쪽돌림 파워원이 됩니다. */
    /* v1.28.57 — 임팩트 손목·회내: v1.28.57의 roll -1.70 은 정타 순간 라켓 면 법선이 옆(-x)을 향해
     *  공이 옆으로 날아가는 듯 보였습니다(실측 p 0.60 법선 (-0.93, 0.27, 0.25) → 면이 네트와 직각).
     *  D(roll +1.37)에서 H(roll -0.25)까지 약 93° 회내하며 정타 순간 면이 정면(-0.13,-0.43,0.90)을
     *  향하고, 라켓 헤드는 손 위·앞(y 2.04 · 앞 0.87)에 옵니다. */
    H: { sx: -2.95, sz: 0.42, ex: 0.09, wr: 1.85, roll: -0.25, sy: 0.30 },
    F: { sx: -0.30, sz: -0.50, ex: -1.06, wr: 1.39, roll: 0.11, sy: 0.51 },
    /* v1.28.24 — 백핸드 스매시(A/H): 몸이 +43° 선회한 상태 기준 — 로드는 어깨·팔꿈치를 세워
     *  라켓을 머리 위 왼쪽에 들고, 임팩트는 팔꿈치 선행 + 35° 굽힘의 사선(수직 '전구 갈기' 제거). */
    /* v1.28.45 — 백핸드 스매시 정타: 수직 막대(팔꿈치 24°·Δz −0.05m) → 팔꿈치 37° 굽힘
     *  + 손목을 세워 라켓이 앞 0.10m 로 기운 사선 타점. */
    bh: {
      H: { sx: -2.69, sz: -0.50, ex: -0.68, wr: 2.25, roll: 0.55, sy: -0.55 },
    },
  },
  jumpSmash: {
    /* v1.28.57 — 점프 스매시도 같은 4단계(트로피 ㄴ자 → 등 뒤 드롭 → 회내 임팩트 → 팔로우스루) */
    t1: 0.30, t2: 0.44, hit: 0.60, fEnd: 0.80,
    A: { sx: -1.57, sz: 1.50, ex: -1.50, wr: 1.40, roll: 2.10, sy: 0.35 },
    D: { sx: -2.90, sz: 0.30, ex: -2.10, wr: 1.20, roll: 0.60, sy: -0.80 },   /* v1.29.27 — 라켓헤드를 등 뒤 아래(y≈1.04·뒤 −0.51)로 깊게 떨굼(사진 ④ 트로피/라켓 드롭) */
    /* v1.28.36 — 점프 스매시 정타도 스매시와 같은 수직 오버헤드(상완 12°·전완 13°, 손 어깨 위 0.49m).
     *  v1.28.57 — 손목·회내는 스매시 H 와 동일(정타 순간 면이 정면). */
    H: { sx: -2.95, sz: 0.42, ex: 0.09, wr: 1.85, roll: -0.25, sy: 0.30 },
    F: { sx: -0.30, sz: -0.50, ex: -1.06, wr: 1.39, roll: 0.11, sy: 0.51 },
  },
  clear: {
    t1: 0.30, t2: 0.42, hit: 0.62, fEnd: 0.82,
    A: { sx: -2.22, sz: 0.75, ex: -1.37, wr: 1.86, roll: 0.70, sy: -0.41 },
    D: { sx: -3.05, sz: 0.28, ex: -1.83, wr: 1.17, roll: 1.32, sy: -0.88 },
    /* v1.28.36 — 클리어 정타도 옆벌어짐(상완 42°)을 없애 수직에서 외측 ~18°로 세웁니다.
     * v1.28.45 — 정타 순간 팔꿈치가 굽고(27°) 손목이 젖혀져 라켓 헤드가 손 뒤 0.20m 에
     *  처지던 것을 펴고(6°) 앞-위 0.15m 로 이어지게 교정(3인칭에서 라켓이 머리 위를
     *  가로질러 얼굴을 가리던 실루엣 제거). 실측 손-라켓 Δz −0.20 → +0.15m. */
    H: { sx: -2.95, sz: 0.42, ex: -0.05, wr: 1.76, roll: -1.30, sy: 0.36 },
    F: { sx: -0.94, sz: -0.60, ex: -1.50, wr: 1.32, roll: -0.93, sy: 0.22 },
    /* v1.28.24 — 백핸드 클리어(A/H): 몸이 왼쪽으로 선회한 상태 기준(팔꿈치 선행·사선 타점).
     * v1.28.45 — 정타 사선화: 손목을 세워 라켓 헤드가 손 위 수직(Δz +0.04m)에서
     *  앞 0.12m 로 기울게(팔꿈치 37° 굽힘 유지). */
    bh: {
      H: { sx: -2.55, sz: -0.55, ex: -0.68, wr: 2.08, roll: 0.42, sy: -0.34 },
    },
  },
  drop: {
    t1: 0.28, t2: 0.40, hit: 0.60, fEnd: 0.80,
    A: { sx: -2.11, sz: 0.96, ex: -1.32, wr: 1.53, roll: 1.33, sy: -0.28 },
    D: { sx: -3.05, sz: 0.34, ex: -1.93, wr: 1.47, roll: 0.69, sy: -0.95 },
    /* v1.28.36 — 드롭 정타도 옆벌어짐 제거(상완 외측 ~18°).
     * v1.28.45 — 드롭 정타도 팔을 펴고(27°→9°) 라켓 헤드를 손 앞 0.06m 로
     *  (이전 Δz −0.14m — 손 뒤로 젖혀져 수직 막대처럼 보이던 것 교정). */
    H: { sx: -3.00, sz: 0.40, ex: -0.10, wr: 1.72, roll: -1.15, sy: 0.42 },
    F: { sx: -0.49, sz: 0.11, ex: -1.65, wr: 1.19, roll: 0.49, sy: 0.41 },
  },
};
/* v1.28.24 — 백핸드 전용 오버헤드 자세(OH_POSE[key].bh) 병합 테이블(모듈 로드 시 1회) */
const BH_POSE = {};
for (const k0 in OH_POSE) {
  if (OH_POSE[k0].bh) BH_POSE[k0] = Object.assign({}, OH_POSE[k0], OH_POSE[k0].bh);
}
const SW_S0 = { sx: -0.72, sz: 0.10, ex: -1.00, wr: 0.04, roll: 0.06, sy: -0.32 };
const SW_R0 = { sx: -0.72, sz: 0.10, ex: -1.00, wr: 0.04, roll: 0.06, sy: -0.32 };
/* v1.28.83 — 샷별 몸통·무게중심 프로필(실기기 제보: "움직이는게 다 같아"):
 *  스매시·점프 스매시 = 깊은 로드(뒤로 젖힘) → 강한 전경 크런치 + 긴 팔로우
 *  클리어 = 아치형 로드 → 완만한 전경 + 길게 뻗는 팔로우(체중 앞발 이동)
 *  드롭 = 작은 로드 → 임팩트 직전 감속(팔로우 짧음)
 *  킬(공죽이기) = 짧은 로드 + 날카로운 크런치 · 드라이브/푸시 = 적은 상하 이동 + 빠른 수평 채찍
 *  헤어핀/네트 = 무릎 깊은 크라우치 + 상체 전경(런지) */
const SW_VAR = {
  smash:     { crouch: 0.055, dip: 0.022, crunch: 0.075, follow: 0.055, arch: 0.035, twist: 1.15 },
  jumpSmash: { crouch: 0.030, dip: 0.010, crunch: 0.085, follow: 0.060, arch: 0.045, twist: 1.15 },
  clear:     { crouch: 0.042, dip: 0.016, crunch: 0.035, follow: 0.048, arch: 0.065, twist: 0.95 },
  drop:      { crouch: 0.026, dip: 0.010, crunch: 0.020, follow: 0.012, arch: 0.032, twist: 0.75 },
  kill:      { crouch: 0.026, dip: 0.016, crunch: 0.058, follow: 0.032, arch: 0.026, twist: 1.00 },
  drive:     { crouch: 0.020, dip: 0.015, crunch: 0.046, follow: 0.032, arch: 0.010, twist: 0.60, spine: 0.100, spineFollow: 0.030, spineArch: 0.035 },
  push:      { crouch: 0.015, dip: 0.010, crunch: 0.032, follow: 0.022, arch: 0.008, twist: 0.45 },
  hairpin:   { crouch: 0.072, dip: 0.032, crunch: 0.062, follow: 0.018, arch: 0.008, twist: 0.30 },
  net:       { crouch: 0.072, dip: 0.032, crunch: 0.062, follow: 0.018, arch: 0.008, twist: 0.30 },
  crossHairpin: { crouch: 0.072, dip: 0.032, crunch: 0.062, follow: 0.018, arch: 0.008, twist: 0.30 },
  lift:      { crouch: 0.060, dip: 0.026, crunch: 0.050, follow: 0.022, arch: 0.010, twist: 0.35 },
  under:     { crouch: 0.060, dip: 0.026, crunch: 0.050, follow: 0.022, arch: 0.010, twist: 0.35 },
  serve:     { crouch: 0.020, dip: 0.012, crunch: 0.024, follow: 0.018, arch: 0.016, twist: 0.50 },
  serveLong: { crouch: 0.042, dip: 0.016, crunch: 0.035, follow: 0.048, arch: 0.065, twist: 0.95 },
  crossDrop: { crouch: 0.026, dip: 0.010, crunch: 0.020, follow: 0.012, arch: 0.032, twist: 0.75 },
  jumpDrop:  { crouch: 0.026, dip: 0.010, crunch: 0.020, follow: 0.012, arch: 0.032, twist: 0.75 },
  jumpCut:   { crouch: 0.026, dip: 0.016, crunch: 0.058, follow: 0.032, arch: 0.026, twist: 1.00 },
};

/* v1.28.57 — 같은 머티리얼끼리 작은 가닥 메시를 한 덩어리로 합칩니다(스파이키 헤어 21개 → 2드로우콜) */
function mergeByMaterial(group) {
  if (!group || group.children.length < 2) return;
  group.updateMatrixWorld(true);
  const buckets = new Map();
  group.children.forEach((o) => {
    if (!o.isMesh || !o.geometry || !o.material || Array.isArray(o.material)) return;
    if (!buckets.has(o.material)) buckets.set(o.material, []);
    buckets.get(o.material).push(o);
  });
  const inv = new THREE.Matrix4().copy(group.matrixWorld).invert();
  buckets.forEach((items, mat) => {
    if (items.length < 2) return;
    let total = 0; const parts = [];
    const m4 = new THREE.Matrix4();
    items.forEach((o) => {
      o.updateMatrixWorld(true);
      const g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone();
      m4.multiplyMatrices(inv, o.matrixWorld);
      g.applyMatrix4(m4);
      parts.push(g); total += g.attributes.position.count;
    });
    const P = new Float32Array(total * 3), N = new Float32Array(total * 3);
    let off = 0;
    parts.forEach((g) => {
      P.set(g.attributes.position.array, off * 3);
      if (g.attributes.normal) N.set(g.attributes.normal.array, off * 3);
      off += g.attributes.position.count;
      g.dispose();
    });
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(P, 3));
    geo.setAttribute('normal', new THREE.BufferAttribute(N, 3));
    geo.computeBoundingSphere();
    const mesh = new THREE.Mesh(geo, mat);
    mesh.castShadow = false;
    items.forEach((o) => { group.remove(o); if (o.geometry) o.geometry.dispose(); });
    group.add(mesh);
  });
}

/* v1.29.24 — 휴식(물 마시기·수건 닦기) 목표 자세표 [sx, sy, sz, ex, hx, hz, bz]
 *  0 = 팔 내린 기본 / 1 = 동작 완료 자세 (검증용 r.tuneD · r.tuneW 로 실측 튜닝) */
const REST_POSE = {
  drink0: [-0.10, 0.02, 0.12, -0.44, 0.02, 0.02, 0.00],
  drink1: [-1.533, -0.271, -0.054, -2.231, 0.378, -0.059, -0.243],
  wipe0: [-0.10, 0.02, 0.12, -0.44, 0.02, 0.02, 0.00],
  wipe1: [-1.676, -0.549, 1.037, -2.261, 0.328, 0.108, 0.297],
};
export class Athlete {
  constructor(opts) {
    opts = opts || {};
    let kit = opts.kit || {};
    /* v1.28.57 — 성별(남/여). 여자: 매트 다크 브라운 포니테일 · 딥 네이비+민트 유니폼 · 플레어 스커트 */
    this.gender = opts.gender === 'female' ? 'female' : 'male';
    this._isFemale = this.gender === 'female';
    this.femaleKit = !!opts.femaleKit;      // 내 캐릭터 전용: 여자 선택 시 네이비+민트 키트(FEMALE_KIT) 사용
    /* v1.28.57 — 키트 기본 색(얼굴·유니폼 캔버스 텍스처를 다시 그릴 때 사용) */
    this.isRival = !!kit.rival;
    this.kitColors = {
      shirt: kit.shirt != null ? kit.shirt : 0x1c6fd6,
      accent: kit.accent != null ? kit.accent : 0xd6ff4f,
      hair: kit.hair != null ? kit.hair : 0x17120f,
      skin: kit.skin != null ? kit.skin : SKIN,
    };
    this._lastKit = kit;
    if (this._isFemale && this.femaleKit) {
      Object.assign(this.kitColors, FEMALE_KIT);
      kit = Object.assign({}, kit, FEMALE_KIT);
    }
    this.number = kit.number == null ? 7 : kit.number;
    this.skinMat = mat(this.kitColors.skin, { roughness: 0.50, metalness: 0 });
    /* v1.28.36 — 그래픽 현실감: 유니폼은 스포츠 저지 특유의 약한 광택(roughness 0.64 · metalness 0.04) */
    this.shirtMat = mat(this.kitColors.shirt, { roughness: 0.64, metalness: 0.04 });
    this.shirtDark = mat(new THREE.Color(this.kitColors.shirt).multiplyScalar(0.72).getHex(), { roughness: 0.8 });
    this.shortsMat = mat(kit.shorts || 0x14161c, { roughness: 0.68, metalness: 0.03 });
    this.shoeMat = mat(kit.shoe || 0xf6f7f4, { roughness: 0.36, metalness: 0.04 });
    this.soleMat = mat(0xe2e6e0, { roughness: 0.58 });
    this.rubberMat = mat(this._accTone(this.kitColors.accent), { roughness: 0.55 });
    /* v1.28.57 — 매트한 다크 차콜-브라운 스포츠 헤어(하이라이트 과다 · 회색빛 제거) */
    this.hairMat = mat(this.kitColors.hair, { roughness: 0.92, metalness: 0 });
    /* v1.28.57 — 3D 라임 포인트(소매 커프·칼라 라인·손목·양말·허리 밴드)도 텍스처의 라임과 같은 진한 톤으로 */
    this.accentMat = mat(this._accTone(this.kitColors.accent), { roughness: 0.5 });
    this.bandMat = mat(this._accToneD(new THREE.Color(this.kitColors.accent).multiplyScalar(0.86).getHex()), { roughness: 0.8 });
    this.hairHiMat = mat(new THREE.Color(this.kitColors.hair).lerp(new THREE.Color(0x3a322c), 0.42).getHex(), { roughness: 0.88, metalness: 0 });
    this.sockMat = mat(kit.sock || 0xf6f8f5, { roughness: 0.74 });

    /* v1.28.57 — 고해상도 CanvasTexture: 얼굴(512²) · 유니폼(1024²) — 3D 점·막대 얼굴/가슴선 전면 교체 */
    this.faceTx = makeCanvasTex(512, (g) => drawFace(g, { rival: this.isRival, skin: this.kitColors.skin, hair: this.kitColors.hair, female: this._isFemale }));
    this.faceMat = new THREE.MeshStandardMaterial({ map: this.faceTx.tex, roughness: 0.62, metalness: 0 });
    this.jerseyTx = makeCanvasTex(1024, (g) => drawJersey(g, 1024, { shirt: this.kitColors.shirt, accent: this.kitColors.accent, number: this.number, female: this._isFemale }));
    this.shirtTexMat = new THREE.MeshStandardMaterial({ map: this.jerseyTx.tex, roughness: 0.72, metalness: 0 });
    /* 소매·승모근은 유니폼 텍스처의 바탕/요크 색과 같은 단색(면 이음새가 어긋나 보이지 않게) */
    this.shirtSolidMat = mat(deepHex(this.kitColors.shirt, 0.35, 0.28, 0.95), { roughness: 0.72, metalness: 0 });
    this.shirtYokeMat = mat(deepHex(this.kitColors.shirt, 0.30, 0.17, 0.60), { roughness: 0.74, metalness: 0 });

    this.root = new THREE.Group();
    this.body = new THREE.Group();
    this.root.add(this.body);

    /* ---------------- 골반 · 반바지 ---------------- */
    this.hips = new THREE.Group();
    this.hips.position.y = 0.96;
    this.body.add(this.hips);

    // 허리 밴드 — 유니폼 밑단을 덮어 '허리가 뜬' 느낌을 없앱니다
    /* v1.28.60 — 허리 상단 테두리(개방 림)를 유니폼 안쪽으로 감아 넣습니다.
     *  전에는 윗단 반지름(0.148~0.159)이 셔츠 허리(≈0.136)보다 커서, 뒤·옆 실루엣에서
     *  허리선 양옆으로 뾰족한 삼각형 모서리가 튀어나왔습니다. 윗단을 0.096~0.100 으로
     *  좁혀 셔츠 안에 완전히 묻히게 하고, 아래 허리 둘레는 그대로 유지합니다. */
    const waistBand = lathe([[0.100, 0.060], [0.118, 0.050], [0.144, 0.034], [0.154, 0.016], [0.154, 0.0], [0.148, -0.02]], this.shortsMat, 22, 0.66);
    this.hips.add(waistBand);
    const waistLine = lathe([[0.150, 0.004], [0.158, 0.016], [0.146, 0.032], [0.118, 0.046], [0.096, 0.056]], this.accentMat, 24, 0.68);
    this.hips.add(waistLine);

    // 엉덩이 — 반바지 위통(v1.11 재설계)
    //  밑단은 다리 통 속으로 말려 들어가게 하고, 높이가 내려갈수록 앞뒤 두께를 줄여
    //  밑단 테두리가 통 밖으로 삐져나와 '치마 자락'처럼 보이던 부분을 없앴습니다.
    const seat = lathe([
      /* v1.28.66 — 측면 힙 실루엣 정돈: 셔츠 밑단(-0.09) 아래에서 0.148 → 0.188 로 완만하게 퍼지고,
       *  아래(-0.10)로는 다리 통(0.086)과 두께가 맞아떨어지게 좁혀 '공처럼 불룩' 튀던 각진 단을 없앴습니다.
       *  (드로우콜 증가 0 · 아래쪽 프로파일 점·z 배율만 미세 조정, 윗단 감춤 값은 v1.28.60 그대로) */
      [0.070, -0.116], [0.112, -0.112], [0.140, -0.104], [0.148, -0.096],
      [0.150, -0.080], [0.158, -0.055], [0.176, -0.028],
      [0.188, 0.000], [0.181, 0.026], [0.158, 0.040], [0.124, 0.052], [0.098, 0.064],   // v1.28.60 — 윗단을 셔츠 안으로 감음(허리 옆 튀어나온 모서리 제거)
    ], this.shortsMat, 28, null, null, (y) => 0.66 + y * 0.95);
    /* v1.28.36 — 그림자 아크네(자글거리는 격자 반점) 제거: 어두운 반바지 안쪽 패널·좌석은 그림자를 받지 않습니다
     *  (가랑이 패널이 몸통·허벅지 그림자와 겹치며 뒤에서 격자 무늬처럼 보이던 그래픽 깨짐 수정) */
    seat.receiveShadow = false;
    seat.userData.noRecv = true;   // v1.28.36 — 생성자 끝 일괄 receiveShadow=true 에서 제외
    this.hips.add(seat);

    // 가랑이 — 두 통 사이와 회음부를 막는 안쪽 패널.
    //  납작한 반구로 통이 닿지 않는 가운데를 채워, 뒤에서 반바지 속(셔츠)이 비치지 않게 합니다.
    const gusset = sphere(0.150, this.shortsMat, 1.0, 0.56, 0.55, 18);
    gusset.position.set(0, -0.088, 0);
    gusset.castShadow = false;
    gusset.receiveShadow = false;
    gusset.userData.noRecv = true;
    this.hips.add(gusset);

    /* v1.28.57 — 여자 캐릭터: 플레어 스포츠 스커트(허리 밴드 → 밑단 플레어) + 민트 밑단 라인.
     *  반바지 통(legShort)은 속바지로 남겨 두어 다리를 들어도 비치지 않습니다.
     *  v1.28.60 — 치마 윗단(0.150, y 0.060)이 셔츠 허리(≈0.136) 밖으로 튀어나와 뒤·옆에서
     *  뾰족한 삼각형 모서리처럼 보이던 것을, 윗단을 0.096 으로 좁혀 셔츠 안에 감아 넣어
     *  허리에서 매끄럽게 이어지게 했습니다(아래 플레어 실루엣은 그대로). */
    const skirt = lathe([
      [0.096, 0.064], [0.120, 0.052], [0.160, 0.040], [0.184, 0.026], [0.194, 0.000], [0.196, -0.034], [0.207, -0.094],
      [0.222, -0.154], [0.236, -0.210], [0.241, -0.236], [0.233, -0.243],
    ], this.shortsMat, 32, 0.80);
    skirt.visible = false;
    this.hips.add(skirt);
    this.skirt = skirt;
    const skirtHem = lathe([[0.2380, -0.240], [0.2395, -0.224], [0.2350, -0.196]], this.accentMat, 32, 0.80);
    skirtHem.castShadow = false;
    skirtHem.visible = false;
    this.hips.add(skirtHem);
    this.skirtHem = skirtHem;

    // (반바지 통은 _makeLeg 에서 골반(this.hips) 아래에 붙입니다)

    /* ---------------- 몸통 · 유니폼 ---------------- */
    this.torso = new THREE.Group();
    this.torso.position.y = 0.04;
    this.hips.add(this.torso);

    const chestProfile = CHEST_PROFILE;
    /* v1.28.57 — 상의 본체: 고해상도 CanvasTexture(1024²)로 V넥 칼라·어깨 배색·옆선·등번호를
     *  곡면에 직접 그려 넣습니다(몸통 밖으로 떠 있던 3D 라임 막대·셰브런·등번호 판 제거). */
    const chest = lathe(chestProfile, this.shirtTexMat, 40, 0.64);
    {
      // 라테 UV(둘레 u · 점 인덱스 v)의 v 를 실제 높이 기준으로 재매핑 — 캔버스 세로 = 몸통 높이
      const geo = chest.geometry;
      const pos = geo.attributes.position, uv = geo.attributes.uv;
      for (let i = 0; i < pos.count; i++) {
        const y = pos.getY(i);
        const v = Math.max(0, Math.min(1, (y + 0.126) / (0.568 + 0.126)));
        uv.setXY(i, uv.getX(i), v);
      }
      uv.needsUpdate = true;
    }
    this.torso.add(chest);

    // 깃 — 어두운 카라 + 얇은 포인트 라인 (목 둘레만 3D 링으로 남김)
    const collar = lathe([[0.066, 0.532], [0.075, 0.540], [0.074, 0.556], [0.068, 0.564]], this.shirtYokeMat, 22, 0.8);
    collar.castShadow = false;
    this.torso.add(collar);
    const collarLine = lathe([[0.0755, 0.540], [0.0780, 0.545], [0.0765, 0.551]], this.accentMat, 22, 0.8);
    collarLine.castShadow = false;
    this.torso.add(collarLine);

    // 승모근 — 목과 어깨 사이를 채워 목이 붕 뜨지 않게(어깨 요크 색과 일치)
    const trap = sphere(0.085, this.shirtYokeMat, 1.55, 0.52, 0.85, 14);
    trap.position.set(0, 0.505, -0.01);
    this.torso.add(trap);

    /* ---------------- 머리 ---------------- */
    this.head = new THREE.Group();
    this.head.position.y = 0.545;
    this.torso.add(this.head);

    /* v1.28.57 — 목 기둥 슬림화(최대 반지름 0.049 → 0.0385) + 위쪽으로 갈수록 완만하게 좁아져
     *  턱 아래에서 목이 턱을 삼키지 않도록(턱선이 목 위로 또렷하게) */
    const neck = lathe([[0.037, -0.040], [0.0385, -0.005], [0.0385, 0.022], [0.0375, 0.044], [0.032, 0.060], [0.020, 0.070], [0.006, 0.076], [0.002, 0.077]], this.skinMat, 18);
    this.head.add(neck);

    /* 머리통 — v1.28.57: 턱선을 살짝 샤프하게 다듬은 두상 + 고해상도 얼굴 CanvasTexture(512²).
     *  작은 3D 점·막대 메시(눈·눈썹·입)는 전부 제거하고 텍스처로만 그립니다. */
    const skull = lathe(HEAD_PROFILE, this.faceMat, 64, 0.9);
    skull.castShadow = false;
    {
      // 라테 UV(둘레 전체 0..1)를 얼굴 정면 ±FACE_HALF 구간에 512px 을 몰아주도록 재매핑
      //  (뒤통수·옆머리는 같은 피부색으로 클램프 — 이음새는 머리카락이 덮음)
      const geo = skull.geometry;
      const pos = geo.attributes.position, uv = geo.attributes.uv;
      for (let i = 0; i < pos.count; i++) {
        const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
        const beta = Math.atan2(x, z / 0.9);            // 정면(+z) 기준 좌우 각
        const u = Math.max(0.002, Math.min(0.998, 0.5 + beta / (2 * FACE_HALF)));
        const v = Math.max(0, Math.min(1, (y - HEAD_Y0) / (HEAD_Y1 - HEAD_Y0)));
        uv.setXY(i, u, v);
      }
      uv.needsUpdate = true;
    }
    this.head.add(skull);
    // 뒤통수 살짝 — 납작해 보이지 않게(헤어 셸 안에 안전하게 묻히도록 살짝만)
    const occiput = sphere(0.082, this.skinMat, 1.0, 0.9, 0.95, 16);
    occiput.position.set(0, 0.155, -0.014);
    occiput.castShadow = false;
    this.head.add(occiput);
    // 귀 — 눈엿선 아래·턱선 위에 자연스럽게, 새 헤어(구레나룻·귀 위 라인)와 일체감 있게
    [-1, 1].forEach((side) => {
      const ear = sphere(0.022, this.skinMat, 0.40, 1.0, 0.70, 12);
      ear.position.set(side * 0.091, 0.128, 0.002);
      ear.castShadow = false;
      this.head.add(ear);
    });
    // 코 — 옆모습 실루엣용 작은 3D 콧날(텍스처의 콧날 음영과 이어짐) — v1.28.57 정면 돌출을 살짝 부드럽게
    const nose = sphere(0.0058, this.skinMat, 0.90, 1.0, 1.0, 10);
    nose.position.set(0, 0.108, 0.0705);
    nose.castShadow = false;
    this.head.add(nose);

    /* 헤어 — v1.28.57: 뿔/콘 전면 제거. 두상을 매끄럽게 감싸는 밀착형 스포츠 숏컷.
     *  · 헤어 셸: 뒤통수·옆머리·구레나룻까지 한 장의 매끄러운 곡면으로 덮는 헤어 캡
     *  · 가닥: 납작한 곡면 타원체를 두피에 밀착·겹쳐 케이함 없이 자연스러운 결을 만듭니다 */
    const hairG = new THREE.Group();
    this.head.add(hairG);
    const hairShell = new THREE.Mesh(buildHairShell(), this.hairMat);
    hairShell.castShadow = false; hairShell.receiveShadow = false;
    hairG.add(hairShell);
    // [az(정면0·+뒤), y, 흐름 방향(방위각, 위), 반길이, 반넓이, 반두께, 하이라이트]
    const locks = [
      // 앞머리 — 이마 위를 옆으로 쓸어 넘기는 겹친 가닥(얇고 넓적하게 밀착)
      [-0.66, 0.212, 0.90, -0.42, 0.052, 0.021, 0.0065, false],
      [-0.33, 0.216, 0.95, -0.30, 0.058, 0.022, 0.0070, true],
      [0.00, 0.218, 0.97, -0.26, 0.062, 0.023, 0.0070, false],
      [0.33, 0.216, 0.95, -0.30, 0.058, 0.022, 0.0070, true],
      [0.66, 0.210, 0.90, -0.42, 0.052, 0.021, 0.0065, false],
      // 정수리 위 — 옆으로 쓸어 넘긴 납작한 가닥(매끄러운 실루엣)
      [-0.78, 0.226, 0.85, 0.26, 0.050, 0.021, 0.0050, false],
      [-0.16, 0.234, 0.92, 0.22, 0.056, 0.022, 0.0050, true],
      [0.46, 0.228, 0.88, 0.24, 0.050, 0.021, 0.0050, false],
      // 옆머리 귀 위 — 작게
      [-1.30, 0.190, 0.55, 0.82, 0.040, 0.017, 0.0050, false],
      [1.30, 0.190, 0.55, 0.82, 0.040, 0.017, 0.0050, true],
      // 뒷머리·뒷목
      [2.45, 0.206, 0.15, 0.98, 0.044, 0.021, 0.0060, false],
      [-2.45, 0.206, 0.15, 0.98, 0.044, 0.021, 0.0060, true],
      [Math.PI, 0.208, 0.00, 1.00, 0.046, 0.022, 0.0060, false],
      [-2.62, 0.128, 0.10, -0.95, 0.036, 0.018, 0.0055, false],
      [2.62, 0.128, 0.10, -0.95, 0.036, 0.018, 0.0055, true],
      [Math.PI, 0.124, 0.00, -1.00, 0.038, 0.019, 0.0055, false],
    ];
    locks.forEach((L) => placeLock(hairG, L[7] ? this.hairHiMat : this.hairMat, L[0], L[1], L[2], L[3], L[4], L[5], L[6], 0.003));
    mergeByMaterial(hairG);   // 헤어 셸+가닥 → 헤어/하이라이트 2드로우콜로 병합
    this.hairG = hairG;

    /* v1.28.57 — 여자 캐릭터 헤어: 같은 매트한 헤어 셸 + 앞머리·옆머리 가닥 + 뒤통수 포니테일(흔들림) + 민트 머리끈 */
    const hairF = new THREE.Group();
    this.head.add(hairF);
    const femShell = new THREE.Mesh(buildHairShell(), this.hairMat);
    femShell.castShadow = false; femShell.receiveShadow = false;
    hairF.add(femShell);
    const femLocks = [
      [-0.66, 0.212, 0.90, -0.42, 0.052, 0.021, 0.0065, false],
      [-0.33, 0.216, 0.95, -0.30, 0.058, 0.022, 0.0070, true],
      [0.00, 0.218, 0.97, -0.26, 0.062, 0.023, 0.0070, false],
      [0.33, 0.216, 0.95, -0.30, 0.058, 0.022, 0.0070, true],
      [0.66, 0.210, 0.90, -0.42, 0.052, 0.021, 0.0065, false],
      [-1.30, 0.190, 0.55, 0.82, 0.040, 0.017, 0.0050, false],
      [1.30, 0.190, 0.55, 0.82, 0.040, 0.017, 0.0050, true],
      [-1.62, 0.150, 0.25, 0.30, 0.046, 0.024, 0.0060, false],
      [1.62, 0.150, 0.25, 0.30, 0.046, 0.024, 0.0060, true],
    ];
    femLocks.forEach((L) => placeLock(hairF, L[7] ? this.hairHiMat : this.hairMat, L[0], L[1], L[2], L[3], L[4], L[5], L[6], 0.003));
    mergeByMaterial(hairF);
    this.hairF = hairF;
    const pony = new THREE.Group();
    pony.position.set(0, 0.205, -0.070);
    this.head.add(pony);
    {
      /* v1.28.60 — 매끈한 단일 곡선 포니테일(구슬 경단 제거) */
      const tail = new THREE.Mesh(buildPonytailGeometry(), this.hairMat);
      tail.castShadow = false; tail.receiveShadow = false;
      pony.add(tail);
      /* 머리끈(민트 포인트) */
      const tie = new THREE.Mesh(new THREE.TorusGeometry(0.036, 0.0085, 8, 18), this.accentMat);
      tie.position.set(0, 0.012, -0.030); tie.rotation.x = 1.22; tie.castShadow = false;
      pony.add(tie);
    }
    this.pony = pony;    /* v1.28.60 — pony.tail = 단일 테이퍼 곡선 메쉬(포니테일) */
    this.ponyTail = pony.children[0];
    this.hairF.visible = this._isFemale;
    this.pony.visible = this._isFemale;
    this.hairG.visible = !this._isFemale;
    this.skirt.visible = this._isFemale;
    this.skirtHem.visible = this._isFemale;

    /* ---------------- 팔 ---------------- */
    this.armL = this._makeArm(-1);
    this.armR = this._makeArm(1);
    this.torso.add(this.armL.shoulder, this.armR.shoulder);

    /* ---------------- 휴식 소품 (250mL 스포츠 물병 · 폴딩 스포츠 타월) ----------------
     * v1.29.24 — 실기기 제보("물이랑 수건이 있지도않아" · "수건은 이쁘게 만들어줘" · "실제 하는것처럼") 재작업
     *  · 250mL 스포츠 물병(17cm): 반투명 아이스 블루 바디 + 안쪽 물 수위(62%) + 화이트 라벨 띠
     *    + 민트·네이비 포인트 라인 + 네이비 캡 + 화이트 스포츠 주둥이.
     *    손에 '망치 그립'처럼 X축으로 쥐고(캡 = 엄지 쪽 -X) rotation.z 로 기울여 마십니다.
     *  · 폴딩 스포츠 타월: 딱딱한 흰 네모 박스 → 둥근 3겹 접힘(캡슐 레이어) + 화이트/크림 원단
     *    + 민트·네이비 스트라이프 띠가 감긴 폭신한 타월. 손 안쪽(-X)으로 펼쳐 들고 이마를 닦습니다. */
    const iceMat = new THREE.MeshStandardMaterial({ color: 0x8fdcf5, roughness: 0.2, metalness: 0.04, transparent: true, opacity: 0.6, depthWrite: false });
    const waterMat = new THREE.MeshStandardMaterial({ color: 0x1f97d6, roughness: 0.22, metalness: 0.02 });
    const labelMat = new THREE.MeshStandardMaterial({ color: 0xf5fbff, roughness: 0.62 });
    const mintMat = new THREE.MeshStandardMaterial({ color: 0x3fe0c0, roughness: 0.55 });
    const navyMat = new THREE.MeshStandardMaterial({ color: 0x123a66, roughness: 0.48 });
    const spoutMat = new THREE.MeshStandardMaterial({ color: 0xf7fbff, roughness: 0.4 });
    this.bottleProp = new THREE.Group();
    this.bottleProp.position.set(0, -0.050, 0.034);
    const bG = new THREE.Group();              /* 세로 물병(+Y = 캡) → rotation.z=+90° 로 캡이 -X(엄지 쪽) */
    bG.rotation.z = Math.PI / 2;
    this.bottleProp.add(bG);
    {
      const addB = (geo, mat, y) => { const m = new THREE.Mesh(geo, mat); m.position.y = y; m.castShadow = true; bG.add(m); return m; };
      /* 본체(스퀴즈 바디) -0.065 ~ +0.040 · 아래 0.029 → 위 0.032 */
      addB(new THREE.CylinderGeometry(0.032, 0.029, 0.105, 18), iceMat, -0.0125);
      /* 안쪽 물 수위(약 62%) — 불투명 딥 블루라 수위가 또렷 */
      addB(new THREE.CylinderGeometry(0.0262, 0.024, 0.062, 16), waterMat, -0.031);
      /* 화이트 라벨 띠 + 민트 포인트 라인 + 네이비 얇은 라인 */
      addB(new THREE.CylinderGeometry(0.0326, 0.0326, 0.040, 18), labelMat, -0.010);
      addB(new THREE.CylinderGeometry(0.0330, 0.0330, 0.007, 18), mintMat, 0.006);
      addB(new THREE.CylinderGeometry(0.0328, 0.0328, 0.004, 18), navyMat, -0.026);
      /* 어깨(원뿔) → 목 → 캡(네이비 + 화이트 링) → 스포츠 주둥이(화이트 + 민트 링) */
      addB(new THREE.CylinderGeometry(0.021, 0.032, 0.020, 18), iceMat, 0.050);
      addB(new THREE.CylinderGeometry(0.0195, 0.0205, 0.010, 16), spoutMat, 0.064);
      addB(new THREE.CylinderGeometry(0.0242, 0.0242, 0.005, 16), spoutMat, 0.070);
      addB(new THREE.CylinderGeometry(0.0235, 0.0235, 0.024, 16), navyMat, 0.079);
      addB(new THREE.CylinderGeometry(0.0122, 0.0122, 0.005, 14), mintMat, 0.093);
      addB(new THREE.CylinderGeometry(0.0105, 0.0135, 0.016, 14), spoutMat, 0.099);
    }
    this.bottleProp.visible = false;
    this.armR.hand.add(this.bottleProp);

    /* 폴딩 스포츠 타월 — 둥근 3겹 접힘 + 스트라이프 밴드 */
    const towelCream = new THREE.MeshStandardMaterial({ color: 0xfbf7ec, roughness: 1.0, metalness: 0 });
    const towelShade = new THREE.MeshStandardMaterial({ color: 0xe7dfcb, roughness: 1.0, metalness: 0 });
    const towelMint = new THREE.MeshStandardMaterial({ color: 0x3fd9bd, roughness: 0.95 });
    const towelNavy = new THREE.MeshStandardMaterial({ color: 0x1b3a66, roughness: 0.95 });
    this.towelProp = new THREE.Group();
    this.towelProp.position.set(0, -0.050, 0.030);
    {
      const tG = new THREE.Group();
      this.towelProp.add(tG);
      /* 한 겹 = Z(가로 폭)로 눕힌 캡슐 → 둥근 모서리·폭신한 두께 */
      const layer = (mat, r, len, sxK, syK, szK, x, y, z) => {
        const m = new THREE.Mesh(new THREE.CapsuleGeometry(r, len, 5, 14), mat);
        m.rotation.x = Math.PI / 2;
        m.scale.set(sxK, syK, szK);
        m.position.set(x, y, z);
        m.castShadow = true;
        tG.add(m);
        return m;
      };
      layer(towelShade, 0.0118, 0.070, 3.25, 0.80, 1.10, 0.007, -0.0185, 0);   /* 아래 겹(살짝 그늘) */
      layer(towelCream, 0.0128, 0.076, 3.40, 0.80, 1.12, 0.000, 0.0000, 0);    /* 가운데 겹 */
      layer(towelCream, 0.0120, 0.072, 3.30, 0.78, 1.10, -0.005, 0.0185, 0);   /* 위 겹(살짝 어긋난 접힘) */
      /* 스트라이프 밴드 — 3겹을 감싸는 민트·네이비 띠 */
      layer(towelMint, 0.0205, 0.068, 0.44, 1.46, 1.18, 0.012, 0.000, 0);
      layer(towelNavy, 0.0205, 0.068, 0.30, 1.47, 1.19, 0.022, 0.000, 0);
      /* 접힌 끝 주름(살짝 말린 롤) */
      layer(towelCream, 0.0105, 0.070, 0.9, 0.9, 1.12, -0.040, 0.002, 0);
      /* 손에서 수건이 세로로(얼굴에 대는 면이 정면을 향하도록) — 두께=Z · 높이=Y · 폭=X */
      tG.rotation.x = Math.PI / 2;
      tG.scale.setScalar(1.2);
      tG.position.set(-0.050, -0.010, 0.004);
    }
    this.towelProp.visible = false;
    this.armR.hand.add(this.towelProp);
    this.restA = null;

    /* v1.28.70 — 감정표현·승리 세리머니 소품: 작은 트로피(감정표현 '트로피 닦기') · 라켓 투척 상태 */
    this.trophyProp = new THREE.Group();
    const goldMat = new THREE.MeshStandardMaterial({ color: 0xf2c14e, roughness: 0.22, metalness: 0.85 });
    const tCup = new THREE.Mesh(new THREE.CylinderGeometry(0.052, 0.026, 0.085, 12), goldMat);
    tCup.position.y = 0.02; this.trophyProp.add(tCup);
    const tStem = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.014, 0.06, 8), goldMat);
    tStem.position.y = -0.05; this.trophyProp.add(tStem);
    const tBase = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.022, 0.075), new THREE.MeshStandardMaterial({ color: 0x2a1a10, roughness: 0.55 }));
    tBase.position.y = -0.088; this.trophyProp.add(tBase);
    this.trophyProp.visible = false;
    this.armR.hand.add(this.trophyProp);
    this.emoteA = null;
    this.victA = null;
    this.tossA = null;
    /* v1.28.80 — 로비 전용 귀여운 대기 포즈 + 톡! 반응(시우/하린 남·여 분리) */
    this.lobbyA = null;      // { id, t, dur, seed }
    this.lobbyK = 0;         // 로비 대기 포즈 블렌드 0..1
    this.lobbySmile = 0;     // 로비 미소(VRM Fcl_ALL_Joy 블렌드)
    this.racketGroup = null;
    this._rkLocalPos = null; this._rkLocalQuat = null;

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
    /* v1.28.76 — 이동 뱅크·스윙 후 착지 복원 상태 */
    this.bank = 0; this.pitchDyn = 0; this._swRec = 0; this._swPrev = null;
    this._pvR = null; this._pvF = null; this._bankT = 0; this._pitchDynT = 0;
    this.footstep = 0;
    this.onFootstep = opts.onFootstep || null;
    this.gait = 0;         // 이동 거리로 돌아가는 보폭 위상(미끄러짐 방지)
    this.footAct = 0;      // v1.21 — 한 걸음 애니메이션이 켜져 있는 정도(0..1, 스무딩)
    this._plant = 0;       // v1.21 — 접지 보정(발목 월드 높이) 누적값
    this.stepCount = 0;
    this.idleT = Math.random() * 3;
    this.split = 0;        // 스플릿 스텝 타이머
    this.splitCool = 0;
    this.splitPow = 1;
    /* v1.29.27 — 🦶 방향성 스플릿(상대 타구 방향 월드 단위벡터) · 6코너 풋워크 상태 */
    this.splitDirX = 0; this.splitDirZ = 0; this.splitLean = 0;
    this.cornerFront = 0;  // -1 전위 포핸드(x-) · +1 전위 백핸드(x+) · 0 없음
    this.chinaK = 0;       // 후위 포핸드 차이나 점프(양발 도약→양발 동시 착지) 0..1
    this.rhK = 0;          // 후위 백핸드 라운드 더 헤드(비라켓발 미니 점프 피벗) 0..1
    this.lunge = 0;        // 앞발 런지(0..1)
    this.slide = 0;        // 슬라이딩 자세(0..1)
    this.land = 0;         // 착지 스쿼시(0..1)
    /* v1.16 — 실전 풋워크 디테일 상태
     *  scT  : 오버헤드 스윙 시작 후 경과(초). -1이면 가위차기 없음
     *  scKick: 0 없음 · 0.5 클리어/드롭 스텝스루 · 1 스매시 가위차기
     *  ankYL/ankYR: 발끝이 향하는 각(스무딩) · sideK/sideDir: 좌우 사이드 런지
     *  frontK: 네트 앞 낮은 준비자세 */
    this.scT = -1; this.scDur = 0.5; this.scKick = 0;
    this.ankYL = 0; this.ankYR = 0;
    this.sideK = 0; this.sideDir = 0;
    this.frontK = 0;
    /* v1.17 — 단식 수비 자세(defK). 상대 공격 타구가 내 코트 중·후위로 빠르게
     *  넘어오면 일반 준비자세보다 훨씬 넓고 낮게 앉아 라켓을 몸 앞에 세웁니다. */
    this.defK = 0; this.readyK = 0; this.racketYaw = 0;
    /* v1.28.62 — 오버헤드 스매시 준비(높은 공이 머리 위로 올 때 ㄴ자 트로피 자세로 전환). 0..1 */
    this.overK = 0;
    /* v1.18 — 사이드 수비(좌우로 빠지는 수비) 자세. 상대 스매시·빠른 드라이브가
     *  내 몸 옆으로 올 때 골반을 더 낮추고, 나가는 쪽 다리를 옆으로 크게 벌려
     *  무릎을 굽히며 앉습니다. sideDefDir: +1 라켓 쪽(포핸드), -1 백핸드 쪽 */
    this.sideDef = 0; this.sideDefDir = 0; this.sideDefHigh = 0; this.sideLunge = 0;
    this.hipsX = 0;        // 런지 때 골반이 앞발 쪽으로 실리는 이동
    // 관절 목표값을 그대로 꽂으면 스텝이 바뀔 때 다리가 튀므로 한 번 걸러 부드럽게 잇습니다
    this._pose = { hl: 0, hr: 0, kl: 0, kr: 0, sl: 0, sr: 0 };
    this._armTarget = { sx: -0.34, sz: -0.18, ex: -0.8 };
    // v1.8.1 — 스프링 상태(관성·오버슈트)와 척추/골반 분리 상태
    this._sp = {};
    this.runK = 0; this.pelvis = 0; this.spine = 0;
    this._a0 = 0.42; this._b0 = 0.18; this._hipY = 0.96; this.swingAfter = 0;
    /* v1.27.1 — 스윙 자세 계산용 재사용 버퍼(매 프레임 객체 할당 제거) */
    this._swPose = { sx: 0, sz: 0, ex: 0, wr: 0, roll: 0, sy: 0, byw: 0 };
    this._swElb = { sx: 0, sz: 0, ex: 0, wr: 0, roll: 0, sy: 0, byw: 0 };
    this._swWri = { sx: 0, sz: 0, ex: 0, wr: 0, roll: 0, sy: 0, byw: 0 };
    this.baseStance = 0.16;
    this._legBase = { l: this.legL.ankle.position.y, r: this.legR.ankle.position.y };
    /* v1.19 — 자연스러움을 위한 새 관절축
     *  turnL/R : 고관절 바깥돌림(발끝 방향). 이제까지 다리는 앞뒤(x)·옆(z)으로만
     *            움직여 두 발이 항상 정면을 봤습니다(인형처럼).
     *  kneeYL/R: 정강이 비틀림(무릎이 발끝과 같은 방향을 지키게)
     *  heelL/R: 뒤꿈치 들림(발끝으로 디디는 뒷발·끌리는 발)
     *  spineL  : 척추 옆굽힘(사이드 수비·런지에서 몸통이 옆으로 기웁니다)
     *  coil    : 골반선 대비 어깨선 비틀림(코일링)  */
    this.turnL = 0; this.turnR = 0; this.kneeYL = 0; this.kneeYR = 0;
    this.heelL = 0; this.heelR = 0; this.spineL = 0; this.coil = 0;
    this.gazeYaw = 0; this.gazePitch = 0;
    this.armYaw = 0; this.armRYaw = 0; this.shoulderBrace = 0; this.serveK = 0;
    /* v1.25 — 서브 리시브 기본 자세(0..1). 상대가 서브할 때 왼발 앞 엇갈린 스탠스로
     *  무릎을 낮추고 라켓을 네트 높이 앞에 세운 실제 리시브 자세를 만듭니다. */
    this.recvK = 0;
    this.headTilt = 0;
    /* v1.22 — 실제 풋워크(IK) 상태: 두 발을 코트에 심고 다리를 2관절 IK로 풉니다. */
    const mkFoot = () => ({ x: 0, z: 0, y: 0.10, swing: 0, fx: 0, fz: 0, tx: 0, tz: 0, lift: 0, dur: 0.14, ankY: 0, hip: 0, knee: 0, spread: 0 });
    this.ik = { init: false, px: 0, pz: 0, phase: 0, last: '', dirX: 0, dirZ: 1, w: 0, hipY: 0.96, L: mkFoot(), R: mkFoot() };
    /* v1.28.10 — 자세(포즈)↔IK 전환 블렌딩 가중치(1 = IK). 점프·가위차기·런지 뒤 복귀 스텝이
     *  시작되는 순간 IK 가중치(w)가 한 컷에 뛰어 무릎이 24~36° 꺾이던 끊김을 부드럽게 잇습니다. */
    this.ikMix = 1;
    /* v1.28.36 — 서브 재배치(포인트→서브) 뒤 정착 남은 시간(초). 이 동안 다리 관절이
     *  한 프레임에 9°(60Hz 기준) 넘게 꺾이지 않도록 제한하고 발걸음 판단을 쉬게 합니다. */
    this.settleT = 0;
    /* v1.28.19 — 리커버리 스텝 중 런지 포즈 억제 가중치(0..1, 30/s 상승 · 6/s 하강) */
    this.recovK = 0;
    this._pinPlantedL = false; this._pinPlantedR = false;   // v1.28.20 — _pinFeet 지지발 여부(_groundSoles 접지 보정)
    this._soleLowL = 0; this._soleLowR = 0;   // v1.28.19 — _groundSoles 가 잰 밑창 최저 높이(코트 기준)
    this._solePts = null;      // v1.28.10 — 신발 밑창 후보 정점(발목 로컬, 지연 생성)
    /* v1.28.30 — _feet 프레임 상수 스크래치(매 프레임 재사용) */
    this._fc = { baseHalf: 0, recvK: 0, serveK: 0, stag: 0, lgK: 0, recovK: 1, cosL: 1, sinL: 0, underK: 0, rootX: 0, rootZ: 0, cy: 1, sy: 0,
      defK: 0, sdK: 0, leadSign: -1 };

    // 그림자는 각 파츠가 스스로 켭니다(머리·머리카락은 얼굴에 그늘이 지지 않게 끔)
    /* v1.28.19 — 그림자 패스 경량화: 그림자 맵은 1024² 한 장이고, castShadow 메시 하나가
     *  곧 그림자 드로우콜 하나입니다. 머리·얼굴·머리카락·귀·눈·머리띠처럼 실루엣에
     *  영향이 없는 작은 부품은 castShadow 를 끕니다(두 선수 합쳐 그림자 드로우콜 절반 이하). */
    this.head.traverse((o) => { if (o.isMesh) o.castShadow = false; });
    this.root.traverse((o) => { if (o.isMesh && !o.userData.noRecv) o.receiveShadow = true; });   // v1.28.36 — noRecv(반바지 안쪽) 제외
  }

  /* v1.28.57 — 여자 캐릭터(네이비+민트) 포인트 색 보정: 민트는 라임용 accentTone(0.27/0.74/0.35)과 다르게
   *  파랑을 살려야 해서 전용 톤을 씁니다. */
  _accTone(hex) { return (this._isFemale && this.femaleKit) ? deepHex(hex, 0.20, 0.80, 0.76) : accentTone(hex); }
  _accToneD(hex) { return (this._isFemale && this.femaleKit) ? deepHex(hex, 0.14, 0.62, 0.58) : accentToneD(hex); }

  /** 유니폼 색 교체 — 상대 스타일(수비·공격·네트·올라운드)과 내 급수(v1.8: D조→체전급)에 맞춰 키트를 바꿉니다 */
  setKit(kit) {
    if (!kit) return;
    this._lastKit = kit;
    const female = this._isFemale === true;
    /* v1.28.57 — 내 캐릭터가 여자면 급수 색과 무관하게 키아트 여자 유니폼(딥 네이비+민트)을 씁니다.
     *  AI 여자 선수는 각 스타일의 기존 키트 색을 그대로 유지합니다. */
    if (female && this.femaleKit) kit = Object.assign({}, kit, FEMALE_KIT);
    const col = (hex, mul) => new THREE.Color(hex).multiplyScalar(mul || 1).getHex();
    const kc = this.kitColors;
    let redrawJersey = false, redrawFace = false;
    if (kit.shirt != null) {
      kc.shirt = kit.shirt;
      this.shirtMat.color.setHex(kit.shirt);
      this.shirtDark.color.setHex(col(kit.shirt, 0.72));
      this.shirtSolidMat.color.setHex(female && this.femaleKit ? deepHex(kit.shirt, 0.26, 0.30, 0.55) : deepHex(kit.shirt, 0.35, 0.28, 0.95));
      this.shirtYokeMat.color.setHex(female && this.femaleKit ? deepHex(kit.shirt, 0.22, 0.24, 0.42) : deepHex(kit.shirt, 0.30, 0.17, 0.60));
      redrawJersey = true;
    }
    if (kit.shorts != null) this.shortsMat.color.setHex(kit.shorts);
    if (kit.accent != null) {
      kc.accent = kit.accent;
      this.accentMat.color.setHex(this._accTone(kit.accent));
      this.rubberMat.color.setHex(this._accTone(kit.accent));
      this.bandMat.color.setHex(this._accToneD(col(kit.accent, 0.86)));
      redrawJersey = true;
    }
    if (kit.hair != null) {
      kc.hair = kit.hair;
      this.hairMat.color.setHex(kit.hair);
      this.hairHiMat.color.setHex(new THREE.Color(kit.hair).lerp(new THREE.Color(female ? 0x4a3020 : 0x3a322c), 0.42).getHex());
      redrawFace = true;
    }
    if (kit.skin != null) {
      kc.skin = kit.skin;
      this.skinMat.color.setHex(kit.skin);
      redrawFace = true;
    }
    if (kit.shoe != null) this.shoeMat.color.setHex(kit.shoe);
    if (kit.sock != null) this.sockMat.color.setHex(kit.sock);
    /* v1.28.57 — 색이 바뀌면 고해상도 얼굴·유니폼 CanvasTexture 도 다시 그립니다 */
    if (redrawJersey) this.jerseyTx.redraw((g, S) => drawJersey(g, S, { shirt: kc.shirt, accent: kc.accent, number: this.number, female: this._isFemale === true }));
    if (redrawFace) this.faceTx.redraw((g, S) => drawFace(g, { rival: this.isRival, skin: kc.skin, hair: kc.hair, female: this._isFemale === true }));
  }

  /** v1.28.57 — 남/여 캐릭터 전환: 포니테일·스커트·얼굴/유니폼 텍스처·키트 색을 즉시 바꿉니다. */
  setGender(g) {
    const fem = g === 'female';
    if (fem === (this._isFemale === true)) return;
    this._isFemale = fem;
    this.gender = fem ? 'female' : 'male';
    if (this.hairG) this.hairG.visible = !fem;
    if (this.hairF) this.hairF.visible = fem;
    if (this.pony) this.pony.visible = fem;
    if (this.skirt) this.skirt.visible = fem;
    if (this.skirtHem) this.skirtHem.visible = fem;
    /* 기본(급수/AI 스타일) 키트를 다시 적용 → 여자면 FEMALE_KIT·여성 텍스처로 다시 그려집니다 */
    if (this._lastKit) this.setKit(this._lastKit);
    const kc = this.kitColors;
    this.jerseyTx.redraw((g, S) => drawJersey(g, S, { shirt: kc.shirt, accent: kc.accent, number: this.number, female: fem }));
    this.faceTx.redraw((g, S) => drawFace(g, { rival: this.isRival, skin: kc.skin, hair: kc.hair, female: fem }));
  }

  /** 스플릿 스텝 — 상대가 칠 때 톡 튀어 준비하는 동작
   *  v1.29.27 — (dx, dz)를 주면 '방향성 스플릿': 그 방향(타구 코너)으로 체중을 실어 기울입니다. */
  splitStep(power, dx, dz) {
    if (this.splitCool > 0) return;
    this.split = 0.34;
    this.splitCool = 0.55;
    this.splitPow = power == null ? 1 : power;
    const dl = Math.hypot(dx || 0, dz || 0);
    if (dl > 0.01) { this.splitDirX = (dx || 0) / dl; this.splitDirZ = (dz || 0) / dl; }
    else { this.splitDirX = 0; this.splitDirZ = 0; }
    if (this.onFootstep) this.onFootstep(0.45);
  }

  /** 득점/실점 리액션 — 실제 경기처럼 짧게 (0.9~1.05초) */
  react(kind) {
    if (this.swingState) return false;
    const k = kind === 'lose' ? 'lose' : 'win';
    this.reactA = { kind: k, t: 0, dur: k === 'win' ? 0.95 : 1.05, seed: Math.random() };
    return true;
  }

  reactActive() { return !!this.reactA; }

  /** 휴식 모션 — 물 마시기 / 수건으로 땀 닦기 */
  rest(kind) {
    if (this.swingState) return false;
    if (this.reactA) return false;               // 득점 리액션 중에는 물병을 꺼내지 않습니다
    const k = kind === 'wipe' ? 'wipe' : 'drink';
    this.restA = { kind: k, t: 0, dur: k === 'drink' ? 2.8 : 2.3, side: Math.random() < 0.5 ? 1 : -1 };
    this.bottleProp.visible = k === 'drink';
    this.towelProp.visible = k === 'wipe';
    return true;
  }

  restActive() { return !!this.restA; }

  /* ---------------- v1.28.70 — 🎭 감정표현 · 🏆 승리 세리머니 모션 ---------------- */
  emote(id) {
    const DUR = { fist: 1.25, smirk_sip: 1.7, guitar: 1.7, yawn: 1.7, salute: 1.9, polish_trophy: 1.9 };
    if (!(id in DUR)) return false;
    if (this.victA) return false;
    if (id !== 'fist' && this.swingState) return false;
    this.reactA = null;
    if (this.restA) { this.restA = null; this.bottleProp.visible = false; this.towelProp.visible = false; }
    this.emoteA = { id, t: 0, dur: DUR[id], seed: Math.random() };
    if (id === 'smirk_sip') this.bottleProp.visible = true;
    if (id === 'polish_trophy') this.trophyProp.visible = true;
    return true;
  }
  emoteActive() { return !!this.emoteA; }
  victory(id) {
    const DUR = { floor_roar: 2.2, knee_roar: 2.2, racket_toss: 2.2 };
    if (!(id in DUR)) return false;
    this._restoreRacket();
    this.emoteA = null; this.reactA = null; this.restA = null; this.swingState = null;
    this.bottleProp.visible = false; this.towelProp.visible = false; this.trophyProp.visible = false;
    this.victA = { id, t: 0, dur: DUR[id], seed: Math.random() };
    this.tossA = null;
    return true;
  }
  victoryActive() { return !!this.victA; }
  /* v1.28.80 — 로비 캐릭터 톡! 반응 시작 (남=시우 / 여=하린 전용 목록만 허용 · 인게임 감정표현 ID는 거절) */
  lobbyTap(id) {
    const list = lobbyTapList(this._isFemale === true);
    const def = list.find((x) => x.id === id);
    if (!def) return false;
    this.lobbyA = { id: def.id, t: 1e-4, dur: def.dur, seed: Math.random() };
    return true;
  }
  lobbyTapState() {
    const a = this.lobbyA;
    const list = lobbyTapList(this._isFemale === true);
    return { active: !!a, id: a ? a.id : null, t: a ? +a.t.toFixed(2) : 0, dur: a ? a.dur : 0,
      list: list.map((x) => x.id), lobbyK: +this.lobbyK.toFixed(2), smile: +this.lobbySmile.toFixed(2) };
  }
  /* v1.28.80 — 로비 대기 포즈 + 톡! 반응 오버레이(rxA 포맷)
   * v1.28.83 — 근본 수정(실기기 캡처 눈검증): 그 전까지는 라켓팔 z 부호가 반대라
   *  (lz + = 몸 안쪽 가로지름) 라켓이 허벅지·몸통을 관통하고, 반응 포즈도 손이 몸 뒤·배 앞에 묻혔습니다.
   *  무대 좌표(정면 +Z · 왼쪽 +X · 위 +Y)로 관절을 다시 풀었습니다:
   *   · 어깨 x: − = 앞/위로 들기, + = 뒤로  ·  라켓팔 z(lz): − = 몸 바깥(오른쪽), + = 몸 안쪽
   *   · 균형팔 z(rz): + = 몸 바깥(왼쪽)  ·  팔꿈치 x(le/re): − = 굽힘
   *   · 손목 x(lw): 라켓 샤프트를 앞/뒤로 젖힘(수직 세우기 ≈ −1.4) · 손목 y(ly): 샤프트 방향(안/밖) 회전
   *   · 손목 z(lroll): 라켓 면 회전(정면으로 돌리기 ≈ −1.3)
   *   · rsy = 균형(왼)팔 어깨 수평 — 좌우 대칭 포즈(손하트·양팔 V 등)용
   *  기본 대기: 시우·하린 모두 오른팔을 몸 바깥으로 살짝 떼고 라켓을 오른쪽 옆구리~어깨 바깥에 세워 듭니다
   *   (손·라켓이 몸통·허벅지에서 바깥, 얼굴·목 가림 0).
   *  톡! 8종은 1초 만에 구분되는 실루엣:
   *   · 하린: 두근두근=양팔 하트(팔꿈치 바깥·양손 가슴 앞 중앙·라켓 숨김+핑크 하트) · 양손 살랑=양팔 어깨 위로 번쩍 번갈아 흔들기(라켓 숨김)
   *           총총 점프=양팔 V 점프 · 신난 포즈=오른손(라켓) 하늘로 번쩍+왼손 허리
   *   · 시우: 주먹 불끈=두 주먹 어깨 앞으로 끌어올려 불끈 · 쿨한 손인사=왼손 관자놀이 옆 흔들기(라켓은 옆에 세움)
   *           라켓 톡톡=라켓을 앞에 세워 헤드를 톡톡 · 파이팅=두 주먹 가슴 앞 위로 힘차게 끌어올림 */
  _lobbyPose(dt, female, t) {
    const br = Math.sin(t * 1.7);            // 부드러운 어깨 호흡(세로 바운스 없음)
    let o;
    /* v1.28.91 — 로비 기본 자세: 몸통·머리 정면 0°(어깨·눈 좌우 대칭) · 턱 당김 0 · 고개는 3° 정도 귀엽게만 기울임 */
    if (!female) {
      /* 시우 — 오른팔을 몸 바깥으로 살짝 떼어 라켓을 오른쪽 옆구리~어깨 바깥에 세워 든다(관통 0·얼굴 가림 0) */
      o = { lx: 0.05 + 0.015 * br, sy: 0.0, lz: -0.32, le: -0.60 - 0.015 * br, lw: -1.40, ly: -0.30, lroll: -1.30,
        rx: 0.03, rsy: 0.0, rz: 0.20, re: -0.35 - 0.02 * br, rhand: 0,
        head: 0.0, headZ: 0.03 + 0.010 * br, torso: 0.0, torsoZ: 0.0, body: 0 };
    } else {
      /* 하린 — 같은 원형: 라켓을 오른쪽 옆구리~어깨 바깥에 세워 들고 후드·얼굴이 시원하게 보임 */
      const tilt = Math.sin(t * 0.9) * 0.03;
      o = { lx: 0.05 + 0.015 * br, sy: 0.0, lz: -0.30, le: -0.60 - 0.015 * br, lw: -1.40, ly: -0.30, lroll: -1.30,
        rx: 0.03, rsy: 0.0, rz: 0.20, re: -0.35 - 0.02 * br, rhand: 0,
        head: 0.0, headZ: 0.05 + tilt + 0.008 * br, torso: 0.0, torsoZ: 0.0, body: 0 };
    }
    if (this.lobbyA) {
      const e = this.lobbyA;
      e.t += dt;
      const k = Math.min(1, e.t / e.dur);
      /* v1.28.91 — 실시간 rAF 재점검 반영(절대 시간 곡선): 빠른 진입 0.14초 → 피크 유지(dur−0.49초, 전 종목 ≥1.2초) → 부드러운 복귀 0.35초.
       *  비율 곡선(k/0.14·k>0.80)은 1.4초 반응에서 피크 유지가 0.7초뿐이라 다른 자세에 묻혀 실시간 톡!이 짧게 느껴졌습니다. */
      const inK = Math.min(1, e.t / 0.14);
      const holdEnd = Math.max(0.34, e.dur - 0.35);
      const outK = e.t > holdEnd ? Math.min(1, (e.t - holdEnd) / 0.35) : 0;
      const w = Math.max(0, inK - outK);
      const R = this._lobbyAct(e, k, w);
      if (R) for (const key in o) if (R[key] != null) o[key] = o[key] * (1 - w) + R[key] * w;
      if (k >= 1) this.lobbyA = null;
    }
    /* v1.28.83 — 하린 손하트(두근두근!)·양손 살랑 동안은 라켓을 잠시 숨겨 실루엣이 100% 보이게 — 반응이 끝나면 원래대로 */
    const hideRk = !!(this.lobbyA && (this.lobbyA.id === 'wink_heart' || this.lobbyA.id === 'wave_both'));
    if (hideRk && !this._lobbyRkHidden) { this._lobbyRkHidden = true; if (this.racketGroup) this.racketGroup.visible = false; }
    else if (!hideRk && this._lobbyRkHidden) { this._lobbyRkHidden = false; if (this.racketGroup) this.racketGroup.visible = true; }
    this.racketHidden = !!this._lobbyRkHidden;
    return o;
  }
  _lobbyAct(e, k, w) {
    switch (e.id) {
      /* ---------------- 시우 4종 ---------------- */
      case 'fist_bump': {        // 시우 — 두 주먹을 어깨 앞으로 확실히 끌어올려 불끈(라켓은 오른손에서 오른쪽 위로 세워 얼굴 가림 0)
        const p = 0.5 + 0.5 * Math.sin(Math.min(1, k * 1.25) * Math.PI * 2 - Math.PI / 2);
        const pull = Math.max(0, Math.min(1, p));
        return { lx: -0.516 - pull * 0.08, sy: 0.045, lz: -0.342, le: -1.677 + pull * 0.16, lw: 0.978, ly: -0.760, lroll: 0.0,
          rx: -0.516 - pull * 0.08, rsy: -0.045, rz: 0.342, re: -1.677 + pull * 0.16, rhand: 0.978,
          head: -0.05 - pull * 0.03, headZ: 0.02, torso: -0.04, torsoZ: 0.01, body: 0.010 * pull };
      }
      case 'cool_hi': {          // 시우 — 왼손을 관자놀이 옆에 올려 가볍게 흔들고 여유롭게 고개 끄덕(오른손 라켓은 옆에 세워 둠)
        const wv = Math.sin(e.t * 8.2);
        const nod = Math.sin(Math.min(1, k * 1.7) * Math.PI);
        return { lx: 0.05, sy: 0.0, lz: -0.32, le: -0.60, lw: -1.40, ly: -0.30, lroll: -1.30,
          rx: -1.437 + wv * 0.05, rsy: -0.033, rz: 0.809 + wv * 0.16, re: -1.76, rhand: 0.0,
          head: 0.03 + 0.07 * nod, headZ: 0.07 + wv * 0.02, torso: 0.0, torsoZ: 0.03, body: 0 };
      }
      case 'racket_tap': {       // 시우 — 라켓을 몸 앞 오른쪽에 세우고 손목으로 라켓 헤드를 톡톡 두 번 튕김(헤드가 얼굴 옆·앞에서 또렷)
        const tap = Math.abs(Math.sin(k * Math.PI * 3));
        return { lx: 0.052, sy: 0.457, lz: -0.414, le: -1.296 - tap * 0.05, lw: -0.499 + tap * 0.30, ly: -0.861, lroll: 0.0,
          rx: 0.03, rsy: 0.0, rz: 0.20, re: -0.35, rhand: 0,
          head: 0.12 + tap * 0.03, headZ: 0.03, torso: 0.03, torsoZ: 0.0, body: 0.006 * tap };
      }
      case 'cheer_up': {         // 시우 — 두 주먹을 가슴 앞 위로 힘차게 끌어올리는 파이팅(라켓은 어깨 뒤 위쪽)
        const p = 0.5 - 0.5 * Math.cos(Math.min(1, k * 1.15) * Math.PI * 2);
        const up = Math.max(0, Math.min(1, p));
        return { lx: -0.890 - up * 0.14, sy: -0.111, lz: -0.386, le: -2.029 + up * 0.14, lw: -0.016, ly: -0.829, lroll: 0.0,
          rx: -0.890 - up * 0.14, rsy: 0.111, rz: 0.386, re: -2.029 + up * 0.14, rhand: -0.016,
          head: -0.07 - up * 0.03, headZ: 0.02, torso: -0.05, torsoZ: 0.0, body: 0.014 * up };
      }
      /* ---------------- 하린 4종 ---------------- */
      case 'wink_heart': {       // v1.28.91 — 와이드 오버헤드 하트(사용자 "하트가 이상한데?" 교정): 어깨를 크게 올리고(어깨 x −1.04 · z ∓2.33 · y ±0.81) 팔꿈치를 좌우 바깥(≈±0.22m) 정면 앞·눈썹 높이로 벌린 뒤, 아래팔은 정수리 위 중앙으로 모아 펼친 두 손끝이 머리 위에서 콕 만남(라켓 숨김 · 핑크 하트 💕)
        const sw = Math.sin(e.t * 6.2);
        const beat = Math.max(0, Math.sin(Math.min(1, k * 1.3) * Math.PI));
        return { lx: -1.038, sy: 0.814, lz: -2.332 + sw * 0.015, le: -1.375 - beat * 0.05, lw: 0.10, ly: 0.0, lroll: 0.0,
          rx: -1.038, rsy: -0.814, rz: 2.332 - sw * 0.015, re: -1.375 - beat * 0.05, rhand: 0.10,
          head: -0.03, headZ: 0.09 + sw * 0.015, torso: 0.0, torsoZ: 0.02, body: 0.012 * beat };
      }
      case 'wave_both': {        // 하린 — 양팔을 어깨 높이 위로 번쩍 올려 좌우로 살랑살랑 흔드는 손인사(라켓 숨김)
        const a = Math.sin(e.t * 9.0);
        return { lx: -1.186, sy: 0.162, lz: -1.390 + a * 0.14, le: -1.682 - a * 0.07, lw: -0.910, ly: -0.126 + a * 0.20, lroll: 0.0,
          rx: -1.186, rsy: -0.162, rz: 1.390 + a * 0.14, re: -1.682 - a * 0.07, rhand: -0.910,
          head: -0.02, headZ: 0.13 + a * 0.04, torso: 0.0, torsoZ: 0.04 + a * 0.02, body: 0 };
      }
      case 'hop_giggle': {       // 하린 — 무릎 살짝 굽혔다 톡 튀어 오르며 양팔 V자로 크게 벌림
        const hop = Math.abs(Math.sin(k * Math.PI * 3));
        const upK = Math.min(1, k / 0.12);
        return { lx: -2.30 - hop * 0.06, sy: 0.06, lz: -0.46 - hop * 0.08, le: -0.32, lw: 0.34, ly: 0.10, lroll: 0.14,
          rx: -2.30 - hop * 0.06, rsy: 0.0, rz: 0.46 + hop * 0.08, re: -0.32, rhand: 0.30,
          head: -0.08 * upK, headZ: 0.10 + hop * 0.03, torso: -0.03 * upK, torsoZ: 0.02, body: 0.075 * hop };
      }
      case 'excited': {          // 하린 — 왼손은 허리에, 오른손 라켓은 하늘로 번쩍 + 고개 갸웃·통통 리듬
        const bnc = Math.abs(Math.sin(e.t * 8.0));
        return { lx: -2.35 - bnc * 0.04, sy: 0.05, lz: -0.55, le: -0.45, lw: 0.80, ly: 0.20, lroll: 0.14,
          rx: 0.787, rsy: -0.712, rz: 0.852, re: -1.374, rhand: 0.0,
          head: 0.02, headZ: 0.16 + bnc * 0.03, torso: -0.02, torsoZ: 0.05, body: 0.018 * bnc };
      }
      default: return null;
    }
  }
  _restoreRacket() {
    const g = this.racketGroup;
    if (!g) return false;
    const inHand = g.parent === this.racketPivot;
    if (inHand) return false;
    if (g.parent) g.parent.remove(g);
    g.position.copy(this._rkLocalPos);
    g.quaternion.copy(this._rkLocalQuat);
    this.racketPivot.add(g);
    this.tossA = null;
    return true;
  }
  /* 승리 세리머니 도중 라켓을 손에서 분리(월드로 옮김) */
  _detachRacket() {
    const g = this.racketGroup;
    if (!g || g.parent !== this.racketPivot) return null;
    const sceneRoot = this.root.parent || this.root;
    g.updateWorldMatrix(true, false);
    const wp = new THREE.Vector3(), wq = new THREE.Quaternion(), ws = new THREE.Vector3();
    g.matrixWorld.decompose(wp, wq, ws);
    this.racketPivot.remove(g);
    g.position.copy(wp); g.quaternion.copy(wq); g.scale.copy(ws);
    sceneRoot.add(g);
    return { wp, wq };
  }
  /* v1.28.70 — 라켓 던지기·바닥 배치 진행(매 프레임 끝에서 호출) */
  _updateToss(dt) {
    const g = this.racketGroup;
    if (!g || !this.victA) return;
    const v = this.victA;
    const id = v.id;
    if (id !== 'racket_toss' && id !== 'floor_roar') return;
    if (!this.tossA) this.tossA = { phase: 'wait', t: 0 };
    const T = this.tossA;
    if (T.phase === 'wait') {
      const detachAt = id === 'racket_toss' ? 0.24 : 0.16;
      if (v.t >= detachAt) {
        const d = this._detachRacket();
        if (d) {
          T.phase = id === 'racket_toss' ? 'air' : 'floor';
          T.t = 0;
          T.p0 = d.wp.clone();
          T.q0 = d.wq.clone();
          T.flight = Math.max(0.4, v.dur - detachAt - 0.72);
          T.f0 = id === 'racket_toss' ? 6.35 : 0;
          T.spinAxis = new THREE.Vector3(0, 0, 1);
          if (id === 'floor_roar') {
            /* 바닥에 내려놓기 — 선수 루트 기준 옆·앞 바닥에 눕힘 */
            const root = this.root;
            root.add(g);
            g.position.set(-0.62, 0.035, 0.26);
            g.rotation.set(Math.PI / 2, 0.55, 0.22);
            g.scale.setScalar(1);
          }
          T.t = 0;
        }
      }
      return;
    }
    T.t += dt;
    if (T.phase === 'air') {
      const u = Math.min(1, T.t / T.flight);
      const tt = T.t;
      g.position.set(T.p0.x + 0.05 * u, T.p0.y + T.f0 * tt - 4.9 * tt * tt, T.p0.z);
      const q = new THREE.Quaternion().setFromAxisAngle(T.spinAxis, -u * Math.PI * 4);
      g.quaternion.copy(q).multiply(T.q0);
      if (u >= 1) {
        /* 다시 손으로 캐치 */
        const sceneRoot = g.parent;
        if (sceneRoot) sceneRoot.remove(g);
        g.position.copy(this._rkLocalPos);
        g.quaternion.copy(this._rkLocalQuat);
        g.scale.setScalar(1);
        this.racketPivot.add(g);
        T.phase = 'caught';
      }
    }
  }
  tossState() {
    const g = this.racketGroup;
    if (!g) return null;
    g.getWorldPosition(_tossV);
    return {
      active: !!(this.victA && (this.victA.id === 'racket_toss' || this.victA.id === 'floor_roar')),
      id: this.victA ? this.victA.id : null,
      phase: this.tossA ? this.tossA.phase : 'none',
      detached: g.parent !== this.racketPivot,
      y: +_tossV.y.toFixed(3), x: +_tossV.x.toFixed(3), z: +_tossV.z.toFixed(3),
      t: this.victA ? +this.victA.t.toFixed(2) : 0,
    };
  }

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
      [0.062, 0.000], [0.052, 0.022], [0.032, 0.034], [0.002, 0.038]], this.shirtYokeMat, 18, 0.97);
    sleeve.position.y = 0.005;
    sleeve.castShadow = false;
    shoulder.add(sleeve);
    const cuff = lathe([[0.0660, -0.148], [0.0680, -0.138], [0.0680, -0.120], [0.0640, -0.112]], this.accentMat, 16, 0.96);
    cuff.position.y = 0.006;
    cuff.castShadow = false;
    shoulder.add(cuff);

    const elbow = new THREE.Group();
    elbow.position.y = -0.272;
    shoulder.add(elbow);
    const elbowBall = sphere(0.046, this.skinMat, 1.0, 1.0, 1.0, 12);
    elbowBall.castShadow = false;
    elbow.add(elbowBall);

    const fore = limb(0.049, 0.034, 0.245, this.skinMat, 0.006, 0.3);
    elbow.add(fore);

    // 손목 밴드
    const wristBand = lathe([[0.034, -0.240], [0.0378, -0.228], [0.0378, -0.214], [0.0338, -0.206]], this.accentMat, 12);
    wristBand.castShadow = false;
    elbow.add(wristBand);
    /* v1.28.57 — 투톤 리스트밴드: 라임 밴드 위에 유니폼 색 얇은 띠 */
    const wristBand2 = lathe([[0.0338, -0.206], [0.0376, -0.200], [0.0372, -0.188], [0.0332, -0.182]], this.shirtMat, 12);
    wristBand2.castShadow = false;
    elbow.add(wristBand2);

    const hand = new THREE.Group();
    hand.position.y = -0.252;
    elbow.add(hand);
    // 손바닥 + 그립을 쥔 주먹 — 덩어리 하나로 읽히게
    const palm = sphere(0.041, this.skinMat, 0.9, 1.08, 0.8, 12);
    palm.position.y = -0.020;
    palm.castShadow = false;
    hand.add(palm);
    const fist = sphere(0.033, this.skinMat, 1.06, 1.3, 0.92, 12);
    fist.position.set(0, -0.048, 0.006);
    fist.castShadow = false;
    hand.add(fist);
    const thumb = new THREE.Mesh(new THREE.CapsuleGeometry(0.0135, 0.03, 3, 8), this.skinMat);
    thumb.position.set(-side * 0.028, -0.026, 0.018);
    thumb.rotation.z = side * 0.85;
    thumb.rotation.x = -0.55;
    thumb.castShadow = false;
    hand.add(thumb);
    return { shoulder, elbow, hand };
  }

  /* v1.26.2 검증용 — 어느 다리가 라켓 쪽인지 눈으로 확인하는 표식.
   *  legL(코드상 -x) = 빨간 표식 'L', legR(+x) = 파란 표식 'R'. 기본은 숨김(게임 영향 없음). */
  setLegDebug(on) {
    if (!this._legDbg) {
      const mk = (hex, text) => {
        const g = new THREE.Group();
        const ball = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 10),
          new THREE.MeshBasicMaterial({ color: hex, depthTest: false }));
        ball.position.y = 0.11;
        ball.renderOrder = 999;
        g.add(ball);
        const c = document.createElement('canvas');
        c.width = 64; c.height = 64;
        const x = c.getContext('2d');
        x.fillStyle = 'rgba(255,255,255,0.95)';
        x.beginPath(); x.arc(32, 32, 29, 0, Math.PI * 2); x.fill();
        x.strokeStyle = '#111'; x.lineWidth = 4; x.stroke();
        x.fillStyle = '#111'; x.font = '900 44px sans-serif';
        x.textAlign = 'center'; x.textBaseline = 'middle';
        x.fillText(text, 32, 34);
        const tex = new THREE.CanvasTexture(c);
        tex.colorSpace = THREE.SRGBColorSpace;
        const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: false }));
        sp.scale.set(0.17, 0.17, 1);
        sp.position.y = 0.30;
        sp.renderOrder = 1000;
        g.add(sp);
        return g;
      };
      this._legDbg = [mk(0xff2d2d, 'L'), mk(0x2d6bff, 'R')];
      this.legL.ankle.add(this._legDbg[0]);
      this.legR.ankle.add(this._legDbg[1]);
    }
    this._legDbg.forEach((g) => { g.visible = !!on; });
    const w = (o) => { const v = new THREE.Vector3(); o.getWorldPosition(v); return v; };
    const aL = w(this.legL.ankle), aR = w(this.legR.ankle);
    const hL = w(this.armL.hand);
    const R = this.root;
    return {
      legL: [+(aL.x - R.position.x).toFixed(3), +aL.y.toFixed(3), +(aL.z - R.position.z).toFixed(3)],
      legR: [+(aR.x - R.position.x).toFixed(3), +aR.y.toFixed(3), +(aR.z - R.position.z).toFixed(3)],
      handL: [+(hL.x - R.position.x).toFixed(3), +hL.y.toFixed(3), +(hL.z - R.position.z).toFixed(3)],
      faceYaw: +(R.rotation.y).toFixed(3),
    };
  }

  _makeLeg(side) {
    const hip = new THREE.Group();
    hip.position.set(side * 0.096, 0, 0);

    const thigh = limb(0.070, 0.059, 0.44, this.skinMat, 0.006, 0.3);
    hip.add(thigh);

    // 반바지 통 — 다리 뼈대가 기울면 밑단만 옆/앞으로 밀리는 '전단(shear)'으로 따라갑니다
    //  v1.11 — 통을 다리와 같이 회전시키면 밑단이 비스듬히 잘려 치마 자락처럼 보이고,
    //  회전을 안 주면 다리를 들 때 허벅지가 뚫고 나옵니다. 전단은 단면을 수평으로 둔 채
    //  통 전체를 다리 쪽으로 밀어 두 문제를 동시에 없앱니다.
    const shortSleeve = new THREE.Group();
    shortSleeve.position.set(side * 0.096, 0, 0);
    shortSleeve.matrixAutoUpdate = false;
    shortSleeve.matrix.makeTranslation(side * 0.096, 0, 0);
    /* v1.28.10 — 밑단 실루엣 점검: 26각 → 40각(밑단 말림 림까지 매끈하게).
     *  드로우콜 변화 0 · 렌더 삼각형 84,578 → 85,586(+1,008, +1.2%, 섀도 패스 포함).
     *  근접 캡처에서 보이던 밑단 림의 각진 톱니를 완화(원거리 인게임 카메라 차이 없음). */
    /* v1.28.29 — 통 윗부분을 안쪽으로 오므린 돔으로 마감합니다.
     *  전에는 통이 고관절 위 +0.028까지 같은 굵기(0.094)로 올라가, 다리를 뒤로 젖히면
     *  (점프 스매시 로드 hip +0.52rad) 뒤쪽 윗 모서리가 좌석 위로 각지게 튀어나왔습니다.
     *  윗단을 고관절 안쪽(반지름 0.034)으로 모아 회전해도 좌석·허리 밴드 안에 머물게 합니다. */
    const legShort = lathe([
      [0.068, -0.246], [0.077, -0.252], [0.084, -0.247],   // 밑단을 살짝 말아 올린 천 두께
      [0.086, -0.236], [0.088, -0.198], [0.089, -0.158],
      [0.090, -0.118], [0.091, -0.070], [0.090, -0.026],
      [0.084, -0.002], [0.062, 0.018], [0.034, 0.030],
    ], this.shortsMat, 40, 0.95);
    legShort.receiveShadow = false;   // v1.28.36 — 반바지 통 안쪽 그림자 아크네 방지
    legShort.userData.noRecv = true;
    shortSleeve.add(legShort);
    this.hips.add(shortSleeve);

    const knee = new THREE.Group();
    knee.position.y = -0.44;
    hip.add(knee);
    const kneeBall = sphere(0.056, this.skinMat, 1.0, 0.94, 1.05, 14);
    kneeBall.castShadow = false;
    knee.add(kneeBall);

    // 종아리 — 안쪽은 살짝 불룩, 발목으로 가늘게
    const shin = limb(0.056, 0.036, 0.42, this.skinMat, 0.012, 0.34);
    knee.add(shin);

    // 스포츠 양말 — 종아리 아래쪽을 감싸고 발목까지
    const sock = lathe([[0.0400, -0.428], [0.0440, -0.38], [0.0535, -0.28], [0.0630, -0.16], [0.0645, -0.10]], this.sockMat, 24);
    sock.position.y = 0.0;
    sock.castShadow = false;
    knee.add(sock);
    const sockBand = lathe([[0.0685, -0.132], [0.0705, -0.120], [0.0705, -0.100], [0.0680, -0.090]], this.shirtMat, 26);
    sockBand.castShadow = false;
    knee.add(sockBand);
    const sockLine = lathe([[0.0655, -0.168], [0.0665, -0.160], [0.0665, -0.148], [0.0650, -0.142]], this.accentMat, 26);
    sockLine.castShadow = false;
    knee.add(sockLine);

    const ankle = new THREE.Group();
    ankle.position.y = -0.42;
    knee.add(ankle);
    const ankleBall = sphere(0.038, this.sockMat, 1.0, 0.95, 1.0, 12);
    ankleBall.castShadow = false;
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
    const heelCap = sphere(0.036, this.shirtMat, 1.18, 0.85, 0.95, 12);
    heelCap.position.set(0, -0.030, -0.062);
    ankle.add(heelCap);
    // 혀
    const tongue = new THREE.Mesh(new THREE.BoxGeometry(0.048, 0.010, 0.052), this.shoeMat);
    tongue.position.set(0, 0.008, -0.004);
    tongue.rotation.x = -0.55;
    tongue.castShadow = false;
    ankle.add(tongue);
    // 레이스
    for (let i = 0; i < 2; i++) {
      const lace = new THREE.Mesh(new THREE.BoxGeometry(0.042, 0.006, 0.007), this.rubberMat);
      lace.position.set(0, 0.014 - i * 0.004, 0.024 + i * 0.026);
      lace.rotation.x = -0.55;
      lace.castShadow = false;
      ankle.add(lace);
    }
    // 발목 패딩
    const pad = lathe([[0.041, 0.000], [0.046, 0.010], [0.045, 0.020]], this.shoeMat, 16);
    pad.position.z = -0.012;
    pad.castShadow = false;
    ankle.add(pad);

    return { hip, knee, ankle, shortSleeve };
  }

  setRacket(cfg) {
    /* v1.28.70 — 투척·바닥 배치 중 새 라켓을 끼우면 먼저 원래 손으로 돌려놓습니다 */
    this._restoreRacket();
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
    /* v1.13.1 — 그립이 손을 관통하도록 오프셋을 계산합니다.
     *  예전에는 라켓을 손목(hand 원점) 기준으로 -0.10m 내리고 66° 기울였는데,
     *  그러면 그립 축이 주먹에서 4~5cm 비껴가 손과 라켓 사이가 떠 보였습니다
     *  (특히 득점 리액션처럼 라켓이 머리 위로 올라가 실루엣이 드러날 때).
     *  그립 축 위에 주먹 중심을 앉히고, 주먹이 그립 아래 1/3을 쥐게 합니다. */
    const GRIP_TILT = new THREE.Euler(1.15, 0, 0.10);
    const gripLen = r.body && r.body.gripLen ? r.body.gripLen : 0.198;
    const gripCenter = new THREE.Vector3(0, gripLen / 2, 0).applyEuler(GRIP_TILT);
    const shaftDir = new THREE.Vector3(0, 1, 0).applyEuler(GRIP_TILT);
    const fist = new THREE.Vector3(0, -0.048, 0.006);          // 손 로컬 주먹 중심
    r.group.position.copy(fist).addScaledVector(shaftDir, gripLen * 0.28).sub(gripCenter);
    // 라켓을 위-앞으로 세워 준비 자세 (아래로 늘어뜨리지 않게)
    r.group.rotation.copy(GRIP_TILT);
    r.group.scale.setScalar(1.0);
    this.racketPivot.add(r.group);
    /* v1.28.70 — 승리 세리머니(라켓 던지기·바닥 배치)용 원래 로컬 배치 기억 */
    this.racketGroup = r.group;
    this._rkLocalPos = r.group.position.clone();
    this._rkLocalQuat = r.group.quaternion.clone();
    this.racketHead = new THREE.Object3D();
    this.racketHead.position.y = r.headCY;
    r.group.add(this.racketHead);
  }

  /** 스윙 시작 — type: smash|clear|drop|drive|push|hairpin|kill|under|serve|serveLong
   *  opt.fake      {kind, side} 실전 페이크 — 초반은 fakeSide로 치는 척 테이크백
   *  opt.backhand  true면 몸을 가로지르는 백핸드 스윙
   */
  swing(type, opt) {
    opt = opt || {};
    const fake = opt.fake ? { kind: opt.fake.kind || 'cross', side: opt.fake.side || 1 } : null;
    /* v1.26.1 — 점프 스매시는 체공(약 0.9초)에 맞춰 스윙을 조금 길게 잡습니다.
     *  그래야 로딩(라켓 등 뒤) → 교차 → 임팩트가 공중에서 다 보입니다. */
    const dur = fake ? 0.54 : (type === 'jumpSmash' ? 0.56 : type === 'jumpCut' ? 0.52 : (type === 'smash' ? 0.5 : 0.46));
    /* v1.28.91 — [스윙 싱크] 구질별 "라켓 헤드가 공을 통과하는 임팩트 프레임"의 정규화 포즈 값 hitP.
     *  (아래 _swingPose 단계 상수와 일치: 오버헤드 0.60 · 드라이브 0.52 · 푸시 0.52 · 헤어핀 0.46 · 킬 0.48 · 언더/리프트 0.58 · 서브 0.62)
     *  opt.impactAt(초)이 주어지면 "지금부터 impactAt 초 뒤 = 임팩트 프레임"이 되도록 시간을 구간별로 매핑합니다.
     *  → 셔틀 발사·타구음·히트 플래시가 일어나는 바로 그 순간에 라켓 헤드가 공 위치에 닿습니다(뒤늦게 스윙하던 버그 수정). */
    const hitP = (type === 'drive') ? 0.52 : (type === 'push') ? 0.52 : (type === 'hairpin' || type === 'net') ? 0.46
      : (type === 'kill') ? 0.48 : (type === 'under' || type === 'lift') ? 0.58 : (type === 'serve' || type === 'serveLong') ? 0.62 : 0.60;
    const ia = opt.impactAt;
    const impactAt = (typeof ia === 'number' && isFinite(ia) && ia > 0) ? Math.max(0.035, Math.min(dur * 0.88, ia)) : 0;
    this.swingState = {
      type, t: 0, dur, hitP, impactAt,
      contact: type === 'smash' ? 0.19 : 0.2,
      hit: false, fake, backhand: !!opt.backhand,
      /* v1.29.27 — 🦶 후위 백핸드(라운드 더 헤드): 비라켓발 미니 점프 피벗 + 가위차기 교차 착지 */
      rh: !!opt.rh, cornerFront: opt.cornerFront || 0,
      /* v1.28.2 — 크로스 샷(크로스 드롭·크로스 헤어핀)은 같은 구질이라도 몸을 더 비틀고
       *  라켓 면을 대각으로 열어 반대 코트로 보냅니다. */
      cross: !!(opt.cross || type === 'crossDrop' || type === 'crossHairpin'),
    };
    this.swingAfter = 0.34;      // 팔로우스루 → 낮고 넓은 준비 자세로 흘러내리는 시간
    /* v1.16 — 오버헤드 스매시는 가위차기, 클리어·드롭은 짧은 스텝스루
     *  (실제 선수도 스매시는 발을 바꿔 착지하고, 클리어·드롭은 오른발을 앞으로
     *   한 걸음 디디며 따라 들어옵니다 — 발놀림 크기만 다릅니다) */
    const OVER = type === 'smash' || type === 'jumpSmash' || type === 'clear' || type === 'serveLong'
      || type === 'drop' || type === 'crossDrop' || type === 'jumpDrop' || type === 'jumpCut';
    this.scT = OVER ? 0 : -1;
    /* v1.29.24 — _scWasAir: 이 가위차기가 점프 스매시·점프 컷(공중에서 시작한 가위차기)인지.
     *  지면 스매시의 런지 홉(bodyJump)·점프와 구분하기 위해 공기 높이가 아니라 스윙 종류로 정합니다. */
    this._scWasAir = (type === 'jumpSmash' || type === 'jumpCut'); this._scLd = -1;
    this.scDur = dur;
    this.scKick = (type === 'smash' || type === 'jumpSmash') ? 1
      : (type === 'jumpCut' ? 0.7 : (OVER ? 0.5 : 0));
    return this.swingState;
  }

  /* ============================================================
   *  프레임 업데이트 — v1.8.1
   *  · 준비자세: 무릎·고관절을 실제로 낮추고 상체(척추)를 12~15° 숙인 선수 자세
   *  · 골반 ↔ 흉추 분리: 걸을 때 골반이 먼저 돌고 상체가 반 박자 늦게 따라옵니다
   *  · 스프링 감쇠: 가속·급정지·런지 착지에서 관성(오버슈트) 후 부드럽게 정착
   *  · 팔 체인 시차: 어깨 → 팔꿈치 → 손목 순서로 늦게 따라와 채찍처럼 풀립니다
   * ============================================================ */
  _spr(key, target, freq, zeta, dt) {
    let st = this._sp[key];
    if (!st) st = this._sp[key] = { v: target, d: 0, t: target };
    st.t = target;
    const w = 2 * Math.PI * Math.max(0.5, freq);
    // 명시적 오일러는 w·h 가 커지면 폭주합니다 — 단계를 잘게 나눠 항상 안정 구간에서 적분
    const n = Math.max(1, Math.ceil((w * dt) / 0.22));
    const h = dt / n;
    for (let i = 0; i < n; i++) {
      const acc = w * w * (target - st.v) - 2 * zeta * w * st.d;
      st.d += acc * h;
      if (st.d > 40) st.d = 40; else if (st.d < -40) st.d = -40;
      st.v += st.d * h;
    }
    return st.v;
  }

  _springV(key) { const st = this._sp[key]; return st ? st.d : 0; }

  /** 스윙 궤적 — 관절마다 조금씩 늦게 따라오도록 위상(p)을 밀어서 부릅니다.
   *  v1.14 — 구질마다 어깨·팔꿈치·손목과 라켓 면(roll)이 확실히 다릅니다.
   *   · 스매시: 머리 위로 젖혔다가 강한 손목 회내(면을 아래로)로 내리꽂기
   *   · 클리어: 큰 팔로우스루, 손목은 덜 꺾임 (높게 멀리)
   *   · 드롭: 오버헤드지만 면을 열고 살짝 놓듯, 팔로우스루 짧음
   *   · 드라이브: 옆으로 눕힌 수평 스윙, 팔꿈치 높고 손목 납작
   *   · 푸시: 팔꿈치부터 짧게 뻗는 펀치, 손목 스냅 작음
   *   · 헤어핀/네트: 낮게 앉아 라켓 면을 열고 떠받치듯 부드럽게
   *   · 공죽이기: 높은 타점에서 손목만 채찍처럼(회내 -1.05) 내리침
   *   · 언더/리프트/서브: 낮은 데서 위로, 손목 회외(면을 위로)
   *  · backhand — 어깨 옆각을 반전하고 팔꿈치를 더 접어 몸을 가로지릅니다.
   *  · fake — 초반(fakeSide)으로 치는 척 테이크백하다가 임팩트 직전에 손목·면을 틀어 꺾습니다.
   */
  _swingPose(key, p, o, out) {
    o = o || {};
    const res = out || {};
    /* v1.28.2 — 크로스 여부를 키 재매핑 전에 기억합니다(아래에서 면·손목 편향에 사용). */
    const crossSwing = !!o.cross;
    /* ============================================================
     * v1.27.1 — 오버헤드(스매시·점프 스매시·클리어·드롭) 5단계 실제 경기 궤적
     *  ① 테이크백 (0~t1): 어깨를 뒤로 크게 열고(몸통 코일) 라켓 어깨를 들며
     *     라켓 헤드를 머리 뒤·위로 — 비라켓 팔은 셔틀을 가리키며 균형
     *  ② 라켓 드롭 (t1~t2): 팔꿈치가 먼저 앞·위로 나오고 라켓 헤드는 등 뒤로 깊게 떨어짐
     *  ③ 가속 → 임팩트 (t2~hit): 팔꿈치를 펴며 어깨 안쪽돌림 + 손목 회내로
     *     몸 앞·머리 위 최고 타점에서 내리꽂음 (골반→어깨 힙턴, 체중은 앞발로)
     *  ④ 팔로우스루 (hit~fEnd): 몸 왼쪽 아래로 감어 내려옴
     *  ⑤ 리커버리 (fEnd~1): 라켓을 다시 준비 자세로 흘리듯 올림
     *  스윙 시간(0.46~0.56초)을 탄 타이밍: 테이크백 끝 0.30 · 임팩트 0.60.
     * ============================================================ */
    if (key === 'jumpCut') key = 'kill';
    else if (key === 'crossDrop' || key === 'jumpDrop') key = 'drop';
    else if (key === 'crossHairpin' || key === 'net') key = 'hairpin';
    else if (key === 'serveLong') key = 'clear';
    if (OH_POSE[key]) {
      const cfg = (o.backhand && BH_POSE[key]) ? BH_POSE[key] : OH_POSE[key];
      const e0 = _e0a;
      const L = _lrp;
      p = Math.max(0, Math.min(1, p));
      /* v1.27.1 — 시작·종료를 실제 준비자세(ready) 값과 같게 두어 스윙 시작·직후 복귀에
       *  관절이 튀지 않고 끊김 없이 이어집니다. (상수는 모듈 스코프로 옮겨 매 프레임 할당 제거) */
      const S0 = SW_S0;
      const R0 = SW_R0;
      let a, b, k;
      if (p < cfg.t1) { a = S0; b = cfg.A; k = e0(p / cfg.t1); }
      else if (p < cfg.t2) { a = cfg.A; b = cfg.D; k = e0((p - cfg.t1) / (cfg.t2 - cfg.t1)); }
      else if (p < cfg.hit) {
        a = cfg.D; b = cfg.H;
        /* v1.28.19 — 스매시 다운스윙은 처음엔 라켓을 뒤에 두고 끝에서 폭발적으로 감아 올림(채찍)
         *  e0^1.5 곡선으로 가속도가 커지고, 엘보·손목 시차(smWhip)와 함께 채찍질이 보입니다. */
        const tk = (p - cfg.t2) / (cfg.hit - cfg.t2);
        k = (key === 'smash' || key === 'jumpSmash') ? Math.pow(e0(tk), 1.5) : e0(tk);
      }
      else if (p < cfg.fEnd) { a = cfg.H; b = cfg.F; k = e0((p - cfg.hit) / (cfg.fEnd - cfg.hit)); }
      else { a = cfg.F; b = R0; k = e0((p - cfg.fEnd) / (1 - cfg.fEnd)); }
      let sx = L(a.sx, b.sx, k), sz = L(a.sz, b.sz, k), ex = L(a.ex, b.ex, k);
      let wr = L(a.wr, b.wr, k), roll = L(a.roll, b.roll, k), sy = L(a.sy, b.sy, k);
      /* v1.28.6 — 백핸드 스매시 팔꿈치 스냅: 드롭(D)→임팩트(H) 구간에서 팔꿈치를 늦게까지
       *  접어 두었다가 가속 구간 끝에 빠르게 펴칩니다(e0^1.6 — 스냅이 또렷해집니다). */
      if (o.backhand && key === 'smash' && p >= cfg.t2 && p < cfg.hit) {
        const kk = e0((p - cfg.t2) / (cfg.hit - cfg.t2));
        ex = L(cfg.D.ex, cfg.H.ex, Math.pow(kk, 1.6));
      }
      /* 손목 yaw(라켓 면 방향) — 테이크백에서 면을 열고, 드롭에서 최대로 젖혔다가
       *  임팩트에서 회내로 닿히며, 팔로우스루·리커버리에서 준비 자세 쪽으로 돌아옵니다. */
      const byA = 0.30;
      const byT = Math.min(1, (cfg.t2 - cfg.t1) / 0.12);
      let byw;
      if (p < cfg.t1) byw = L(-0.35, byA, e0(p / cfg.t1));
      else if (p < cfg.t2) byw = L(byA, byA + 0.15 * byT, e0((p - cfg.t1) / (cfg.t2 - cfg.t1)));
      else if (p < cfg.hit) byw = L(byA + 0.15 * byT, -0.05, e0((p - cfg.t2) / (cfg.hit - cfg.t2)));
      else if (p < cfg.fEnd) byw = L(-0.05, -0.18, e0((p - cfg.hit) / (cfg.fEnd - cfg.hit)));
      else byw = L(-0.18, -0.35, e0((p - cfg.fEnd) / (1 - cfg.fEnd)));
      if (o.backhand) {
        /* v1.28.5 — 백핸드 오버헤드: 엄지 받침(손목 roll·yaw 반전)에 더해 팔꿈치를 과하게
         *  접지 않습니다(최대 93°). 라켓 면이 엄지 쪽을 향하도록 byw 를 살짝 더 엽니다. */
        sz = -sz * 0.85;
        ex = Math.max(-1.62, ex * 0.86 - 0.04);
        sx -= 0.09;
        roll = -roll + 0.10;
        sy = -sy;
        byw = -byw + 0.16;
      }
      /* v1.28.2 — 크로스 드롭: 임팩트에서 손목을 대각으로 열어(byw·roll) 라켓 면이
       *  크로스 코트를 향하고, 팔이 몸 반대쪽으로 살짝 건네지며 마무리됩니다.
       *  일반 드롭(같은 방향)과 자세만 봐도 구분됩니다. */
      if (crossSwing) {
        const cw = Math.min(1, p / 0.62) * (p < 0.74 ? 1 : Math.max(0, 1 - (p - 0.74) / 0.26));
        byw -= 0.34 * cw;
        roll += 0.18 * cw;
        sz += 0.12 * cw;
        sy += 0.10 * cw;
      }
      /* v1.28.6 — 백핸드 드롭: ① 손목 젖힘을 완화해 부드럽게 감속(스냅 과함 방지)
       *  ② 임팩트 구간에서 라켓 면(roll·byw)을 미리 세워 흔들림 없이 유지
       *  ③ 팔로우스루는 손목을 풀어 라켓 헤드를 더 낮게 내립니다. (모두 연속 가중치) */
      if (o.backhand && key === 'drop' && !o.fake) {
        const wSet = Math.min(1, Math.max(0, (p - 0.10) / 0.34))
          * (p < 0.70 ? 1 : Math.max(0, 1 - (p - 0.70) / 0.22));
        wr = wr * (1 - 0.16 * wSet) - 0.08 * wSet;
        roll = roll * (1 - 0.22 * wSet) + 0.30 * 0.22 * wSet;
        byw += 0.05 * wSet;
        const wFol = Math.max(0, Math.min(1, (p - 0.60) / 0.14))
          * (p < 0.84 ? 1 : Math.max(0, 1 - (p - 0.84) / 0.16));
        wr += 0.24 * wFol;
        ex -= 0.12 * wFol;
        sx += 0.24 * wFol;
      }
      res.sx = sx; res.sz = sz; res.ex = ex; res.wr = wr; res.roll = roll; res.sy = sy; res.byw = byw;
      return res;
    }
    /* v1.27.1 — 포핸드 드라이브: 테이크백(라켓 머리를 오른 어깨 뒤·위로) → 팔꿈치 선행 →
     *  수평 스윙 임팩트(몸 앞·허리 위, 손목 평면) → 왼쪽으로 감는 팔로우스루 → 준비자세 복귀.
     *  예전에는 테이크백에서 라켓 헤드가 얼굴 앞을 지나 시야를 가렸습니다. */
    if (key === 'drive') {
      const e0 = _e0c01;
      const L = _lrp;
      p = Math.max(0, Math.min(1, p));
      const S0 = { sx: -0.72, sz: 0.10, ex: -1.00, wr: 0.04, roll: 0.06, sy: -0.32, byw: -0.35 };
      const A = { sx: -2.10, sz: 0.85, ex: -1.15, wr: 0.45, roll: 1.10, sy: 0.10, byw: -0.10 };
      /* v1.29.24 — 드라이브 임팩트 팔 높이: 어깨선(hand y 1.25m)에 걸쳐 뻗던 팔을 가슴 높이로
       *  내렸습니다(sx −1.90→−1.60 · wr 1.70→1.00): hand y 1.25→1.11m · 띄켓 헤드 1.37→1.33m
       *  (가슴~어깨 사이에서 수평으로 밀어내는 실제 드라이브 자세, 몸 앞 1.05m). */
      const H = { sx: -1.68, sz: 0.20, ex: -0.30, wr: 0.95, roll: -1.00, sy: 0.80, byw: -0.20 };
      const F = { sx: -1.36, sz: -0.85, ex: -0.05, wr: 1.10, roll: 1.15, sy: -0.55, byw: -0.25 };
      let a, b, k;
      if (p < 0.30) { a = S0; b = A; k = e0(p / 0.30); }
      else if (p < 0.52) { a = A; b = H; k = e0((p - 0.30) / 0.22); }
      else if (p < 0.72) { a = H; b = F; k = e0((p - 0.52) / 0.20); }
      else { a = F; b = S0; k = e0((p - 0.72) / 0.28); }
      const r = res;
      r.sx = L(a.sx, b.sx, k); r.sz = L(a.sz, b.sz, k); r.ex = L(a.ex, b.ex, k); r.wr = L(a.wr, b.wr, k); r.roll = L(a.roll, b.roll, k); r.sy = L(a.sy, b.sy, k); r.byw = L(a.byw, b.byw, k);
      if (o.backhand) { r.sz = -r.sz * 0.85; r.ex -= 0.18; r.sx -= 0.09; r.roll = -r.roll; r.sy = -r.sy; r.byw = -r.byw; }
      if (o.fake) {
        const side = o.fake.side || 1;
        const w = p < 0.30 ? 1 : Math.max(0, 1 - (p - 0.30) / 0.10);
        if (w > 0) { r.sx = r.sx * (1 - w) + (-1.82) * w; r.sz = r.sz * (1 - w) + (0.66 * side) * w; r.ex = r.ex * (1 - w) + (-1.52) * w; r.wr = r.wr * (1 - w) + 0.58 * w; r.roll = r.roll * (1 - w) + (0.62 * side) * w; }
      }
      return r;
    }
    /* 아래 구질(푸시·헤어핀·킬·서브·언더/리프트)이 쓰는 공통 보간 */
    p = Math.max(0, Math.min(1, p));
    const ease = _e0a;
    const S = (a, b, t) => a + (b - a) * _e0a(Math.max(0, Math.min(1, t)));
    let sx = -0.72, sz = -0.30, ex = -1.02, wr = 0.10, roll = 0, sy = 0;
    let byw = null;
    if (key === 'push') {
      // 팔꿈치부터 짧게 뻗는 펀치 — 팔로우스루가 작아 상대가 늦습니다
      if (p < 0.30) { const k = ease(p / 0.30); sx = S(-0.55, -1.15, k); sz = S(-0.30, 0.22, k); ex = S(-1.20, -1.85, k); wr = S(0.1, 0.30, k); roll = S(0.05, 0.30, k); }
      else if (p < 0.52) { const k = ease((p - 0.30) / 0.22); sx = S(-1.15, -1.18, k); sz = S(0.22, -0.12, k); ex = S(-1.85, -0.42, k); wr = S(0.30, -0.15, k); roll = S(0.30, -0.10, k); }
      else { const k = ease((p - 0.52) / 0.48); sx = S(-1.18, -0.95, k); sz = S(-0.12, -0.45, k); ex = S(-0.42, -0.78, k); wr = S(-0.15, 0.10, k); roll = S(-0.10, 0.05, k); }
    } else if (key === 'hairpin') {
      /* v1.26.2 — 네트 앞 헤어핀/네트샷: 전위 런지에서 라켓을 낮게 내밀어
       *  코트 면 위(net 높이 근처)에서 면을 열고 떠받칩니다.
       *  (v1.26.1까지는 팔이 위로 들려 라켓 헤드가 1.8m까지 올라가 네트샷으로 보이지 않았습니다)
       *  실측 접촉 자세: 손 y 0.93m · 라켓 헤드 y 1.10m · 앞 0.74m */
      if (p < 0.30) { const k = ease(p / 0.30); sx = S(-0.55, -0.15, k); sz = S(-0.30, 0.10, k); ex = S(-0.95, -1.45, k); wr = S(0.10, 0.35, k); roll = S(0.10, 0.55, k); }
      else if (p < 0.46) { const k = ease((p - 0.30) / 0.16); sx = S(-0.15, -0.30, k); sz = S(0.10, -0.05, k); ex = S(-1.45, -0.80, k); wr = S(0.35, 0.76, k); roll = S(0.55, 0.00, k); }
      else if (p < 0.70) { const k = ease((p - 0.46) / 0.24); sx = S(-0.30, -0.55, k); sz = S(-0.05, -0.15, k); ex = S(-0.80, -0.95, k); wr = S(0.76, 0.55, k); roll = S(0.00, 0.10, k); }
      else { const k = ease((p - 0.70) / 0.30); sx = S(-0.55, -0.55, k); sz = S(-0.15, -0.30, k); ex = S(-0.95, -0.95, k); wr = S(0.55, 0.10, k); roll = S(0.10, 0.10, k); }
    } else if (key === 'kill') {
      // 높은 타점에서 손목만 채찍처럼 — 회내 -1.05로 면을 세워 내리칩니다
      if (p < 0.28) { const k = ease(p / 0.28); sx = S(-0.55, -2.10, k); sz = S(-0.35, 0.45, k); ex = S(-0.95, -1.35, k); wr = S(0.1, 0.60, k); roll = S(0.10, 0.50, k); }
      else if (p < 0.48) { const k = ease((p - 0.28) / 0.20); sx = S(-2.10, -1.45, k); sz = S(0.45, 0.15, k); ex = S(-1.35, -0.55, k); wr = S(0.60, -1.05, k); roll = S(0.50, -0.88, k); }
      else { const k = ease((p - 0.48) / 0.52); sx = S(-1.45, 0.10, k); sz = S(0.15, 0.30, k); ex = S(-0.55, -0.60, k); wr = S(-1.05, -0.35, k); roll = S(-0.88, -0.20, k); }
    } else if (key === 'serve') {
      /* v1.26.0 — 백핸드 숏서브 스윙. 내려간 라켓 면(헤드가 그립 손목보다 23cm 아래)에서
       *  짧게 뒤로 빼며 손목을 세웠다가, 면을 아래에서 앞·위로 가볍게 톡 밀어 올립니다.
       *  시작값은 v1.26.0 서브 준비 자세와 같게 두어 자세에서 스윙으로 끊김 없이 이어집니다. */
      if (p < 0.34) { const k = ease(p / 0.34); sx = S(0.25, 0.33, k); sz = S(0.65, 0.68, k); ex = S(-1.60, -1.55, k); wr = S(1.40, 1.36, k); roll = S(-1.90, -1.90, k); }
      else if (p < 0.62) { const k = ease((p - 0.34) / 0.28); sx = S(0.33, 0.25, k); sz = S(0.68, 0.60, k); ex = S(-1.55, -1.82, k); wr = S(1.36, 1.40, k); roll = S(-1.90, -1.88, k); }
      else { const k = ease((p - 0.62) / 0.38); sx = S(0.25, 0.21, k); sz = S(0.60, 0.59, k); ex = S(-1.82, -1.68, k); wr = S(1.40, 1.34, k); roll = S(-1.88, -1.84, k); }
      byw = -0.45 - 0.10 * Math.sin(p * Math.PI);
    } else if (key === 'under' || key === 'lift') {
      /* v1.28.5 — 언더/리프트: 낮게 내린 라켓 헤드가 뒤에서 앞·위로 떠받치고,
       *  팔꿈치가 먼저 올라온 뒤 손목이 반 박자 늦게 풀려 팔로우스루에서 높이 마무리됩니다.
       *  ① 0~0.38 뒤로 빼며 손목을 젖힘 ② 0.38~0.58 팔꿈치→손목 차례로 펴 임팩트
       *  ③ 0.58~0.84 팔꿈치가 위로 이어지고 손목이 회외하며 라켓이 앞·위로 솟음
       *  ④ 0.84~1 준비 자세로 내려옵니다. */
      const big = key === 'lift' ? 1 : 0;
      if (p < 0.38) {
        const k = ease(p / 0.38);
        sx = S(-0.30, 0.26 + 0.14 * big, k); sz = S(-0.30, -0.28, k); ex = S(-0.90, -0.58, k);
        wr = S(0.10, 0.46, k); roll = S(0.00, -0.38, k);
      } else if (p < 0.58) {
        const k = ease((p - 0.38) / 0.20);
        sx = S(0.26 + 0.14 * big, -0.68, k); sz = S(-0.28, -0.40, k); ex = S(-0.58, -0.16 - 0.10 * big, k);
        wr = S(0.46, -0.28, k); roll = S(-0.38, 0.12, k);
      } else if (p < 0.84) {
        const k = ease((p - 0.58) / 0.26);
        sx = S(-0.68, -1.42 - 0.12 * big, k); sz = S(-0.40, -0.34, k); ex = S(-0.16 - 0.10 * big, -0.34, k);
        wr = S(-0.28, 0.36, k); roll = S(0.12, 0.38, k);
      } else {
        const k = ease((p - 0.84) / 0.16);
        sx = S(-1.42 - 0.12 * big, -0.72, k); sz = S(-0.34, -0.30, k); ex = S(-0.34, -0.90, k);
        wr = S(0.36, 0.10, k); roll = S(0.38, 0.10, k);
      }
    }
    /* v1.19 — 어깨 바깥돌림/안쪽돌림(sy). 수평으로 팔을 가로지르는 축이라
     *  드라이브·푸시·백핸드에서 라켓이 몸 앞을 지나가고, 언더·서브에서는
     *  살짝 열린 채 떠받칩니다. 위상에 따라 연속으로 변합니다. */
    if (key === 'drive') sy = 0.70 * p - 0.35;
    else if (key === 'push') sy = 0.36 * p - 0.10;
    else if (key === 'hairpin') sy = 0.22 * Math.sin(p * Math.PI);
    else if (key === 'kill') sy = 0.30 * p - 0.05;
    else if (key === 'under' || key === 'lift') sy = 0.16 * Math.sin(p * Math.PI);
    /* v1.26.0 — 백핸드 숏서브는 어깨를 안쪽으로 돌린 채(손목이 배 앞) 면을 아래로 내립니다.
     *  스윙 내내 sy 를 준비 자세 값으로 고정해 면 방향이 흔들리지 않게 합니다. */
    else if (key === 'serve') sy = -0.30;
    /* ---- v1.28.2 크로스 헤어핀: 라켓 면을 대각으로 돌려(byw) 공을 옆으로 긋고,
     *  임팩트 뒤에 손목이 크로스 쪽으로 풀립니다. 같은 방향 헤어핀과 손목·면이 다릅니다. ---- */
    if (crossSwing && key === 'hairpin') {
      const cw = Math.min(1, p / 0.46) * (p < 0.62 ? 1 : Math.max(0, 1 - (p - 0.62) / 0.38));
      roll -= 0.15 * cw;
      sz -= 0.06 * cw;
      sy -= 0.14 * cw;
      byw = -0.18 - 0.42 * cw;
    }
    /* ---- 실전 페이크 — 초반 0.12~0.16초는 fakeSide로 치는 척 ---- */
    if (o.fake) {
      const side = o.fake.side || 1;
      const w = p < 0.30 ? 1 : Math.max(0, 1 - (p - 0.30) / 0.10);
      if (w > 0) {
        const tx = -1.82 - 0.30 * Math.min(1, p / 0.34);   // 머리 뒤로 세운 테이크백
        const tz = 0.66 * side;                             // 초기 스와이프 방향 쪽으로 라켓
        sx = sx * (1 - w) + tx * w;
        sz = sz * (1 - w) + tz * w;
        ex = ex * (1 - w) + (-1.52) * w;
        wr = wr * (1 - w) + (0.58) * w;
        roll = roll * (1 - w) + (0.62 * side) * w;
      }
    }
    /* ---- 백핸드 — 몸을 가로질러 칩니다 ---- */
    if (o.backhand) {
      sz = -sz * 0.85;
      ex -= 0.18;
      sx -= 0.09;
      roll = -roll;
      sy = -sy - 0.15;
      /* v1.28.5 — 백핸드 언더/리프트: 엄지 받침은 손목을 바깥으로 세워(roll·byw) 라켓의
       *  엄지 쪽 면이 셔틀을 향하게 합니다. 팔꿈치는 과하게 접지 않습니다. */
      if (key === 'under' || key === 'lift') {
        ex = Math.max(-1.45, ex);
        roll += 0.18;
        byw = (byw == null ? 0 : byw) + 0.26;
      }
    }
    res.sx = sx; res.sz = sz; res.ex = ex; res.wr = wr; res.roll = roll; res.sy = sy; res.byw = byw;
    return res;
  }

  /* ============================================================
   * v1.22 — 실제 배드민턴 풋워크
   *  · 이동 거리만큼 걸음 위상을 돌려 왼발·오른발이 '한 발씩' 번갈아 디딥니다.
   *  · 디딘 발은 월드 좌표에 심겨 있어 몸이 지나가도 미끄러지지 않습니다.
   *  · 사이드 샤세는 발이 교차하지 않고(리드발 → 따라발), 백 스텝은 살짝 크로스,
   *    앞으로는 라켓발이 먼저 나가고, 정지하면 기본 스탠스로 되돌리는 잔발을 밟습니다.
   *  · 발 위치(월드)에서 두 다리 관절을 2관절 IK로 역산합니다.
   * ============================================================ */
  /* v1.28.30 — _feet 안 클로저를 메서드로 옮김(매 프레임 클로저 할당 제거) */
  _initFeet() {
    const st = this.ik, fc = this._fc;
    const hl = _homeOfW('L', fc), hr = _homeOfW('R', fc);
    const fL = st.L, fR = st.R;
    fL.x = hl.x; fL.z = hl.z; fL.y = 0.10; fL.swing = 0; fL.ankY = -0.10;
    fR.x = hr.x; fR.z = hr.z; fR.y = 0.10; fR.swing = 0; fR.ankY = 0.10;
    st.phase = 0; st.last = ''; st.px = fc.rootX; st.pz = fc.rootZ; st.init = true;
    /* v1.28.79 — 이 IK 발 목표가 어느 루트 위치·방향에서 심어졌는지 기록 */
    st.hx = fc.rootX; st.hz = fc.rootZ; st.yaw = this.root.rotation.y || 0; st.tp = 0;
  }

  /* v1.28.36 — 포인트 종료 → 서브 시작 재배치 순간의 무릎 스냅 제거.
   *  placeForServe 가 루트를 서브/리시브 자리로 순간이동시킬 때 이전 랠리의 IK 발 목표·
   *  스윙·리액션·런지 잔재가 그대로 남아, 첫 2~3프레임에 다리 관절이 30~55°/f 로 튀었습니다
   *  (60Hz 실측 v1.28.33: hipR.z 35.3 / kneeL 29.4 → 21.7 → 13.1°/f).
   *  여기서 새 스탠스(서브 serveK=1 · 리시브 recvK=1)의 홈 자리에 두 발을 다시 심고,
   *  다리 관절은 settleT 동안 _pinFeet·ps 두 경로 모두 9°/f 이하로만 이동시켜
   *  약 0.2초 안에 정착하게 합니다. */
  resetForServe(isRecv) {
    this.swingState = null;
    this.reactA = null;
    this.emoteA = null; this.victA = null; this._restoreRacket();
    this.bottleProp.visible = false; this.towelProp.visible = false; this.trophyProp.visible = false;
    this.split = 0; this.splitCool = 0;
    this.lunge = 0; this.slide = 0; this.land = 0;
    this.scT = -1; this.scKick = 0; this._scWasAir = false; this._scLd = -1;
    this.splitDirX = 0; this.splitDirZ = 0; this.splitLean = 0; this.cornerFront = 0; this.chinaK = 0; this.rhK = 0;
    this.recovK = 0; this.ikMix = 1;
    this.defK = 0; this.sideDef = 0; this.sideDefDir = 0; this.sideDefHigh = 0; this.sideK = 0; this.sideLunge = 0; this.frontK = 0;
    this.overK = 0;
    this.readyK = 0; this.hipsX = 0; this.swingAfter = 0;
    this._undK = 0; this._heelRoll = 0; this._lgPrev = null;
    this._jp = null;   // v1.28.62 — 서브 재배치 후 관절 스냅 제한 기준 초기화
    this._chCap = null; this.ikAnkL = null; this.ikAnkR = null;
    this._pinPlantedL = false; this._pinPlantedR = false;
    this._pinDrop = 0; this._plant = 0;
    this.ik.dirX = 0; this.ik.dirZ = 1; this.ik.phase = 0; this.ik.last = ''; this.ik.chSt = '';
    this.ik.idleT = 0;
    /* 새 스탠스의 최종 가중치로 홈 발 자리를 계산해 두 발을 바로 심습니다.
     *  (serveK/recvK 자체는 기존처럼 부드럽게 차오릅니다 — 상체·골반 높이는 그 흐름을 따름) */
    const fc = this._fc;
    const yaw = this.root.rotation.y;
    fc.baseHalf = 0.225;
    fc.serveK = isRecv ? 0 : 1;
    fc.recvK = isRecv ? 1 : 0;
    fc.stag = 0.05; fc.lgK = 0; fc.recovK = 0; fc.cosL = 1; fc.sinL = 0; fc.underK = 0;
    fc.defK = 0; fc.sdK = 0; fc.leadSign = -1;
    fc.rootX = this.root.position.x; fc.rootZ = this.root.position.z;
    fc.cy = Math.cos(yaw); fc.sy = Math.sin(yaw);
    this._initFeet();
    this.settleT = 0.30;
  }

  _solveLeg(st, key, rootX, rootZ, cy, sy, hipYw, hipShift, hipZ) {
    const f = st[key];
    const side = key === 'L' ? -1 : 1;
    const hw = _footW(side * 0.096 + hipShift, hipZ, rootX, rootZ, cy, sy);
    const tx = f.x - hw.x, tz = f.z - hw.z;
    const lx = tx * cy - tz * sy, lz = tx * sy + tz * cy;
    const ty = Math.max(0.12, hipYw - f.y);
    const h = Math.hypot(lx, lz);
    f.h = h;                                   // v1.28.6 — 샤세 최소 무릎 굽힘 캡 계산용
    let d = Math.hypot(lx, lz, ty);
    if (!isFinite(d) || d < 0.2) d = 0.2;
    d = Math.min(0.845, d);
    const ypl = Math.hypot(lx, ty);
    const alpha = Math.atan2(lz, ypl);
    const cosB = Math.max(-1, Math.min(1, (0.44 * 0.44 + d * d - 0.42 * 0.42) / (2 * 0.44 * d)));
    const beta = Math.acos(cosB);
    const t = alpha + beta;
    const kneeZ = 0.44 * Math.sin(t), kneeY = 0.44 * Math.cos(t);
    const sAng = Math.atan2(lz - kneeZ, Math.max(0.01, ypl - kneeY));
    f.hip = -t;
    f.knee = Math.max(0, Math.min(2.2, t - sAng));
    /* v1.28.8 — 옆벌림 각의 정확한 역해: Rz(z)·Rx(x) 에서 z = atan2(lx, 수직성분).
     *  기존 atan2(lx, ypl) 은 ypl(좌우+수직 길이)을 밑변으로 쓴 근사라,
     *  다리를 옆으로 크게 벌린 샤세에서 발이 목표 옆으로 2~3cm 밀렸습니다. */
    f.spread = Math.atan2(lx, ty);          // hip.rotation.z (음수 = 로컬 -x)
    return h;
  }

  _feet(dt, s, speed) {
    const st = this.ik;
    const rootX = this.root.position.x, rootZ = this.root.position.z;
    const yaw = this.root.rotation.y;
    const cy = Math.cos(yaw), sy = Math.sin(yaw);
    const clamp01 = _c01;
    /* v1.28.2 — 준비·수비 스탠스를 실제 선수처럼 발 간격을 어깨보다 조금 넓게(0.39 → 0.45m).
     *  기준 영상의 선수는 두 발을 어깨 밖으로 벌리고 무게중심을 낮게 깔고 기다립니다. */
    /* v1.28.52 — 수비 스탠스: 어깨 1.5배 이상 와이드(약 0.71m) + 사이드 수비는 나가는 발을 더 크게.
     *  달리며 옆으로 샤세하는 중(speed)에는 런지 자리를 접고(발이 몸과 함께 미끄러지지 않게)
     *  멈춰 디딘 순간에만 사이드 런지 자리를 씁니다. */
    const defK51 = clamp01(s.defend || 0);
    const sdK51 = clamp01(s.sideDef || 0) * clamp01(1 - Math.max(0, speed - 0.35) / 2.2);
    const sdDirSig = (s.sideDefDir || 0) >= 0 ? 1 : -1;      // +1 포핸드(월드 -x) / -1 백핸드(+x)
    const lobbyLegK = clamp01(this.lobbyK || 0);
    const femaleK = this._isFemale === true ? 1 : 0;
    /* v1.28.80 — 로비 스탠스: 편안한 어깨너비(시우) / 살짝 모은 귀여운 스탠스(하린) */
    const baseHalf = 0.225 + 0.13 * defK51 + 0.075 * clamp01(s.sideDef || 0)   // v1.28.57 — 0.045→0.075(뒷다리 길게 뻗는 사이드 스탠스)
      + 0.05 * (this.split > 0 ? Math.sin((1 - this.split / 0.34) * Math.PI) * this.splitPow : 0)
      - lobbyLegK * (0.035 + 0.015 * femaleK);
    const serveK = clamp01(this.serveK || 0);
    /* v1.25 — 리시브 스탠스: 비라켓 발(R) 앞 0.18m · 라켓 발(L) 뒤 -0.24m로 엇갈려 섭니다. */
    const recvK = clamp01(this.recvK || 0) * (1 - serveK);
    /* v1.25 — 런지 스탠스. 런지 자세를 '발을 코트에 심은 채(IK)' 만들기 위해
     *  기본 자리 자체를 런지 모양으로 옮깁니다: 라켓 발(L) 앞 0.34m · 반대 발(R) 뒤 -0.30m.
     *  (자세 각도로만 만들면 몸이 움질 때 발이 몸에 붙어 미끄러집니다) */
    const lgK = clamp01((s.lunge || 0) * 1.15) * (1 - clamp01(s.slide || 0) * 2);
    /* v1.28.19 — 중앙 복귀(recover) 스텝 동안 런지 포즈를 눌러 코트에 심은 발(IK)이
     *  이끌게 하는 가중치(0..1 · 상승 30/s · 하강 6/s). 복귀 스텝 속도(≈1.6m/s)가 기존
     *  포즈 전환 기준(2.2m/s) 아래라 몸이 돌아가는 동안 포즈 발이 몸과 함께
     *  3~5cm/프레임(2.8~3.0m/s) 미끄러졌습니다. */
    const recovStep = (s.foot && s.foot.kind === 'recover') ? 1 : 0;
    /* v1.28.50 — 복귀 진입 시 런지 포즈가 남아 있는 시간을 줄입니다(상승 30→90/s).
     *  포즈 잔여가 발을 끌고 가는 프레임(21~28f 유출 4~5cm/f)을 없애기 위해, 복귀 첫
     *  프레임에 lungePose 를 급히 걷어 IK 로 인계합니다(포즈가 주도하는 런지 진입은 무변경). */
    this.recovK += (recovStep - this.recovK) * (1 - Math.exp(-(recovStep > this.recovK ? 90 : 6) * dt));
    this.recovK = Math.max(0, this.recovK);
    /* v1.28.6 — 대각 런지: 마지막 이동 방향의 좌우 성분만큼 런지 스탠스를 돌려
     *  앞발이 순수 정면이 아니라 셔틀 쪽 대각(전방+측면)으로 나가게 합니다. */
    const _lDirX = st.dirX || 0, _lDirZ = st.dirZ || 0;
    const _lldx0 = _lDirX * cy - _lDirZ * sy, _lldz0 = _lDirX * sy + _lDirZ * cy;
    const _lungeTurnRaw = (lgK > 0.02 && _lldz0 > 0.10)
      ? Math.max(-0.55, Math.min(0.55, Math.atan2(_lldx0, Math.max(0.30, _lldz0)) * 0.80)) : 0;
    st.lungeTurn = (st.lungeTurn || 0) + (_lungeTurnRaw - (st.lungeTurn || 0)) * (1 - Math.exp(-6 * dt));
    const lungeTurn = st.lungeTurn;
    const cosL = Math.cos(lungeTurn), sinL = Math.sin(lungeTurn);
    /* v1.28.5 — 언더클리어/리프트: 낮게 쪼그려 앉는 런지. 라켓발(L)을 앞으로 내딛고
     *  반대발(R)은 뒤로 빼 체중을 앞발에 싣습니다(가중치는 update 가 스윙 위상으로 계산). */
    const underK = clamp01(this._undK || 0);
    const stag = 0.05 * clamp01(s.ready == null ? 1 : s.ready) * (1 - Math.min(1, speed / 1.7)) * (1 - 0.6 * lobbyLegK);
    /* v1.28.30 — 프레임 상수를 재사용 버퍼에 담아 클로저 없이 홈 자리를 계산합니다.
     *  (v1.25.1 백핸드 숏서브 스탠스 · v1.28.19 복귀 스텝 런지 스탠스 해제 규칙은 그대로) */
    const fc = this._fc;
    fc.baseHalf = baseHalf; fc.recvK = recvK; fc.serveK = serveK; fc.stag = stag; fc.lgK = lgK;
    fc.recovK = this.recovK; fc.cosL = cosL; fc.sinL = sinL; fc.underK = underK;
    fc.defK = defK51; fc.sdK = sdK51; fc.leadSign = -sdDirSig;
    fc.lobbyK = lobbyLegK; fc.female = femaleK;
    fc.rootX = rootX; fc.rootZ = rootZ; fc.cy = cy; fc.sy = sy;
    /* v1.28.79 — 다리 X자 꼬임 수정: IK 발 목표(st.L/st.R)는 월드 좌표에 심겨 있는데
     *  루트가 순간이동(시합 시작·메뉴 복귀)하거나 방향이 크게 꺾이면(로비 정면 MENU_FACE_YAW ≈ π+0.14,
     *  인게임 0) 옛 발 목표가 몸의 반대편에 남아 좌/우 고관절 벌림(spread)의 부호가 뒤집혔습니다.
     *  → 왼다리가 오른쪽으로, 오른다리가 왼쪽으로 꺾여 X자로 교차(시우·하린 VRM 로비·인게임 실측).
     *  · 루트가 한 프레임에 0.9m 넘게 움직임(순간이동) → 새 자리 홈 스탠스로 재심기
     *  · 거의 멈춰 있는데(yaw < 0.6rad) 루트 yaw 가 0.6rad 넘게 꺾임(메뉴↔시합 전환) → 재심기
     *  (이동 중 방향 전환은 bodyYaw 가 부드럽게 따라와 걸음 IK 가 그대로 이어집니다) */
    if (!st.init) this._initFeet();
    else {
      const mx = (st.L.x + st.R.x) / 2, mz = (st.L.z + st.R.z) / 2;
      const hdx = rootX - (st.hx == null ? rootX : st.hx), hdz = rootZ - (st.hz == null ? rootZ : st.hz);
      const tele = Math.hypot(hdx, hdz) > 0.9;
      const dyaw = Math.abs(Math.atan2(Math.sin(yaw - (st.yaw || 0)), Math.cos(yaw - (st.yaw || 0))));
      if (!isFinite(mx) || !isFinite(mz) || Math.hypot(rootX - mx, rootZ - mz) > 1.35 || tele
        || (dyaw > 0.6 && speed < 0.5)) {
        this._initFeet();
        if (tele || dyaw > 0.6) {
          st.tp = (st.tp || 0) + 1;   /* v1.28.79 — 검증용: 순간이동·급회전 재심기 횟수 */
          /* 재심기 순간 다리가 한 프레임에 튀지 않게 기존 정착 리미터(9°/f)로 0.22s 부드럽게 */
          this.settleT = Math.max(this.settleT || 0, 0.22);
        }
      }
    }
    st.hx = rootX; st.hz = rootZ; st.yaw = yaw;
    // 걸음 위상 — 실제 이동 거리로 돕니다(발이 미끄러지지 않는 속도)
    let trav = Math.hypot(rootX - st.px, rootZ - st.pz);
    if (!isFinite(trav) || trav > 1.5) trav = 0;
    st.px = rootX; st.pz = rootZ;
    const stepLen = 0.56 + 0.26 * Math.min(1, speed / 4.5);
    st.phase = Math.min(4, st.phase + trav / stepLen);
    // 순간 속도는 걸음마다 출렁이므로(한 걸음 안에서 0→최대) 평균 속도로 보폭을 예측합니다
    st.spdS = (st.spdS || 0) + (speed - (st.spdS || 0)) * (1 - Math.exp(-10 * dt));
    const spdS = st.spdS;

    // 이동 방향(월드, 정규화) — 멈추면 마지막 방향을 유지합니다
    const vx = s.vx || 0, vz = s.vz || 0;
    const vLen = Math.hypot(vx, vz);
    if (vLen > 0.35 && isFinite(vx) && isFinite(vz)) {
      const kk = 1 - Math.exp(-10 * dt);
      st.dirX += (vx / vLen - st.dirX) * kk;
      st.dirZ += (vz / vLen - st.dirZ) * kk;
    }
    const dl = Math.hypot(st.dirX, st.dirZ) || 1;
    const dx = st.dirX / dl, dz = st.dirZ / dl;
    const ldx = dx * cy - dz * sy;          // 몸 기준 좌우(로컬 +x = legR 쪽)
    const ldz = dx * sy + dz * cy;          // 몸 기준 앞뒤(+ 앞)
    const latK = Math.abs(ldx);
    const backK = Math.max(0, -ldz);

    /* v1.28.6 — 사이드 샤세는 한 발이 땅에 닿는 순간(hold 구간)부터 다음 발을 바로
     *  띄웁니다. 예전에는 swing 타이머가 0 이 될 때까지(Hold 구간 포함) 다른 발을
     *  못 띄워, 4~4.5m/s 이동에서 따라발이 몸 뒤로 0.5m 이상 끌려가다 무리였고
     *  무릎이 펴졌습니다(실측 21°). 공중에 있는 발이 있을 때만 막습니다. */
    const swinging = (latK > 0.62 && speed > 0.35)
      ? ((st.L.swing > 0 && (1 - st.L.swing) < (st.L.hold || 1)) || (st.R.swing > 0 && (1 - st.R.swing) < (st.R.hold || 1)))
      : (st.L.swing > 0 || st.R.swing > 0);

    // 다음 걸음 — 발이 기본 자리에서 벗어난 만큼 한 발씩 교대(사이드 샤세는 리드→따라발)로 내딛습니다
    /* v1.28.36 — 서브 재배치 정착 구간(settleT)에는 발을 새 홈에 그대로 둡니다(가중치가
     *  차오르는 동안 홈이 조금씩 움직여 잔발이 튀는 것을 막음). */
    if (!swinging && !(this.settleT > 0) && !(recovStep && this.ikMix < 0.999)) {
      let hT = _homeOfW('L', fc);
      const dL = Math.hypot(st.L.x - hT.x, st.L.z - hT.z);
      hT = _homeOfW('R', fc);
      const dR = Math.hypot(st.R.x - hT.x, st.R.z - hT.z);
      /* v1.28.50 — 중앙 복귀(recover) 중에는 샤세(게걸음)를 잠시 닫고 짧은 복귀 걸음으로
       *  돌아옵니다: 복귀 첫 프레임에 샤세 리드 스텝(0.4~0.49m)+골반 캡이 한꺼번에 걸려
       *  무릎이 23~30°/f 튀었습니다. 복귀 중에는 사다리꼴 이징의 짧은 한 걸음(≤0.5m)으로.
       *  (옆으로 달리는 샤세 자체는 이동 중(recov 아님)에 기존대로) */
      const recovNow = !!(s.foot && s.foot.kind === 'recover');
      const isChasse = latK > 0.62 && speed > 0.35 && !recovNow;

      if (isChasse) {
        // ---- 사이드 샤세(게걸음): 리드발이 먼저 열리고, 따라발이 교차 없이 따라붙음 ----
        const leadKey = ldx >= 0 ? 'R' : 'L';
        const trailKey = leadKey === 'R' ? 'L' : 'R';
        const leadSide = leadKey === 'L' ? -1 : 1;
        const trailSide = -leadSide;
        const leadF = st[leadKey], trailF = st[trailKey];
        // 진행 방향 기준 두 발 사이의 거리(양수면 리드발이 진행 방향 앞)
        const leadGap = (leadF.x - trailF.x) * dx + (leadF.z - trailF.z) * dz;
        hT = _homeOfW(leadKey, fc); const dLead = Math.hypot(st[leadKey].x - hT.x, st[leadKey].z - hT.z);
        hT = _homeOfW(trailKey, fc); const dTrail = Math.hypot(st[trailKey].x - hT.x, st[trailKey].z - hT.z);
        /* v1.28.76 — 고속 샤세에서 스텝 시간을 줄여(0.085→0.060 하한) 발이 몸 뒤로 밀리기 전에 다음 발을 디딥니다 */
        /* v1.29.24 — 🦶 샤세 스텝을 천천히·크게: 0.06s·hold 0.44(공중 2프레임에 0.5m 이동 → 무릎 14°/f 클램프)를
         *  0.10~0.13s·hold 0.80~0.84(공중 6~7프레임)로 늘려 한 프레임 발 이동을 절반 이하로 낮춥니다. */
        const dur = Math.max(0.085, Math.min(0.150, 0.36 / Math.max(0.8, spdS)));

        // 리드발 → 따라발 → 리드발 … 교대(한 발이 땅에 닿는 순간 다음 발을 띄웁니다)
        /* v1.28.6 — 속도 4~4.5m/s 샤세에서 따라발이 몸 뒤로 끌려가며 무릎이 펴지던
         *  문제(21°)를 막기 위해 리드/따라 순서를 흔들리지 않게 잡고, 두 발 모두
         *  몸 앞쪽에 일찍 착지시킵니다. */
        const wantTrail = st.last === leadKey;
        let chSt = '';
        if (wantTrail) {
          // 따라발은 리드발을 절대 넘지 않고, 리드발 안쪽 0.26~0.38m 위치까지만 붙는다
          const hTrail = _homeOfW(trailKey, fc);
          const maxProg = ((leadF.x - hTrail.x) * dx + (leadF.z - hTrail.z) * dz) - 0.26;
          /* v1.28.5 — 샤세 보폭을 줄여(0.50→0.40) 무릎 굽힘을 유지하고, 발이 먼저
           *  자리에 닿아(hold 0.72) 딛는 구간이 28% 남게 합니다.
           *  v1.28.6 — 이동 속도만큼 앞쪽으로 당겨 따라발이 몸 뒤로 끌리지 않게 합니다. */
          const wantProg = Math.min(0.36, Math.max(0.14, spdS * dur * 0.95));
          /* v1.28.76 — 리드발이 가까워 maxProg 가 0 이 되더라도 따라발이 최소 0.10m 는 붙게(샤세 교대 유지) */
          const prog = Math.min(wantProg, Math.max(maxProg, 0.10));
          if (prog > 0.05) {
            /* v1.28.6 — 따라발을 빠르게 당겨(0.60배 시간, hold 0.48) 몸이 앞서가기 전에 심음. */
            /* v1.29.24 — 공중 구간을 0.90배 시간·hold 0.86 + 사다리꼴 이징으로 완만하게(피크 1.50→1.22배). */
            _startStep(st, trailKey, hTrail.x + dx * prog, hTrail.z + dz * prog,
              Math.max(0.080, dur * 0.90), 0.86,
              0.040 + 0.016 * Math.min(1, speed / 4.5), trailSide * 0.16, 'trap');
            chSt = 'T';
          }
        }
        /* 따라발이 리드발에 너무 붙어 설 자리가 없으면(걸음 전환 순간) 리드발을 엽니다. */
        if (!chSt && (dLead > 0.14 || speed > 0.8)) {
          const catchUp = Math.max(0, Math.min(0.35, dLead - 0.26)) * 0.45;
          /* v1.28.6 — 리드발을 속도에 맞춰 앞쪽에 디디되, 기본 옆 간격(0.225m)까지
           *  더해지므로 앞 오프셋을 0.54로 묶어 다리가 닿지 않게 펴지지 않도록 합니다. */
          /* v1.28.8 — 발이 IK 목표에 정확히 닿게 되면서(최종 발 고정 패스) 리드발 목표를
           *  조금 줄입니다. 0.54m 는 발이 목표에 못 미치던 시절의 보정값이라
           *  정확히 닿으면 최대 보폭이 0.88m·스윙 중 무릎이 펴졌습니다(0.40 → 0.78~0.84m). */
          let ahead = Math.min(0.38, 0.16 + spdS * dur * 0.95 + catchUp * 0.50);
          const base = _footW(leadSide * baseHalf, 0, rootX, rootZ, cy, sy);
          /* v1.28.76 — 스텝 각도 클램프: 리드발이 따라발에서 0.72m 넘게 벌어지지 않게 ahead 제한(최소 0.16 유지) */
          /* v1.29.24 — 따라발이 살짝 뒤에 있어도 리드발이 앞으로 열 수 있게 한계 0.72-baseHalf → 0.78m(합계 기준). */
          const trailBehindN = Math.max(0, (rootX - trailF.x) * dx + (rootZ - trailF.z) * dz);
          const maxAhead = Math.max(0.18, 0.78 - trailBehindN);
          if (ahead > maxAhead) ahead = maxAhead;
          _startStep(st, leadKey, base.x + dx * ahead, base.z + dz * ahead,
            dur, 0.86,
            0.046 + 0.016 * Math.min(1, speed / 4.5),
            Math.max(-0.62, Math.min(0.62, Math.atan2(ldx, ldz) * 0.48 + leadSide * 0.10)), 'trap');
          chSt = 'L';
        }
        st.chSt = chSt; st.leadKey = leadKey;
      } else {
        /* 급방향 전환·가속으로 발이 0.88m 이상 뒤처졌을 때만 즉시 몸 밑으로 당김 */
        const farKey = dL > 0.88 ? 'L' : (dR > 0.88 ? 'R' : null);
        if (farKey && speed > 0.20) {
          const side = farKey === 'L' ? -1 : 1;
          const hFar = _homeOfW(farKey, fc);
          _startStep(st, farKey, hFar.x, hFar.z, 0.13, 0.84, 0.055,
            Math.max(-0.55, Math.min(0.55, Math.atan2(ldx, ldz) * 0.42 + side * 0.10)), '');
        } else {
          let key;
          if (st.last === 'L') key = 'R';
          else if (st.last === 'R') key = 'L';
          else key = dL >= dR ? 'L' : 'R';
          let d = key === 'L' ? dL : dR;
          const otherD = key === 'L' ? dR : dL;
          if (otherD - d > 0.24) { key = key === 'L' ? 'R' : 'L'; d = otherD; }
          const recov = !!(s.foot && s.foot.kind === 'recover');
          /* v1.28.50 — 복귀 중에는 디딤을 조금 일찍(홈에서 0.25→0.20m): 발이 너무 멀어져
           *  무릎이 거의 펴진(0.436rad) 상태에서 다음 걸음을 들면 무릎이 15.8°/f 튑니다(frontLunge 65f). */
          if (speed > 0.30 && d > (recov ? 0.20 : 0.25)) {
            const side = key === 'L' ? -1 : 1;
            /* v1.28.14 — 홈 리커버리 스텝(recover)은 고정된 홈으로 돌아가며 멈추므로
             *  이동 방향으로 0.84m 까지 앞서 디디던 기본 보폭을 쓰면 마지막 스텝이
             *  몸 뒤에 너무 멀리 착지해 무릎이 펴집니다(11°). 리커버리에서는 짧게 디딥니다. */
            const dur = Math.max(0.105, 0.165 - 0.045 * Math.min(1, spdS / 5.5)) * (recov ? 0.85 : 1);
            const catchUp = Math.max(0, Math.min(0.35, d - 0.30)) * 0.45;
            /* v1.28.19 — 리커버리 스텝은 몸 바로 밑에 짧게 디뎌(0.16m) 빠르게 교대합니다.
             *  기존 0.34m 는 포즈가 주도하던 시절 값이라 IK 로 발을 심으면 한 발이
             *  디딘 채 몸이 0.5m 넘게 멀어져 다음 발걸음 순간 다리가 닿지 못하고
             *  무릎이 펴졌습니다(실측 0.19rad). */
            /* v1.28.25 — 복귀 스텝은 몸 바로 밑(0.08m 앞)에 디뎌 한 걸음 이동 거리를 줄입니다
             *  (0.16 → 0.08: 첫 복귀 걸음 무릎 스냅 완화 시도, 부작용 확인 후 채택 여부 결정). */
            const ahead = recov
              ? Math.min(0.08, 0.04 + spdS * dur * 0.22 + catchUp * 0.12)
              : Math.min(0.84, 0.16 + spdS * dur * 1.30 + catchUp);
            const half = baseHalf * 0.84;
            /* v1.29.27 — 🦶 전위 코너 런지 후 '역순 백스텝 복귀': 뒤로 물러설 때는 발을 몸 안쪽으로
             *  살짝 교차시키며(뒤꿈치 들고 발끝으로 밀기) 발끝을 조금 더 열어 디딥니다. */
            const backRec = recov && !!(s.foot && s.foot.back);
            const cross = (backK > 0.5 ? -0.06 * side : 0) + (backRec ? -0.09 * side : 0);
            const base = _footW(side * half + cross, 0, rootX, rootZ, cy, sy);
            let tgx = base.x + dx * ahead, tgz = base.z + dz * ahead;
            /* v1.28.19 — 리커버리 스텝은 한 걸음에 끌어올 거리를 0.55m 로 묶습니다.
             *  런지 앞발처럼 몸에서 멀리 심긴 발을 한 호에 1m 가까이 끌어오면
             *  무릎이 20°/프레임 튀고 착지 순간 다리가 펴졌습니다(실측 0.29rad). */
            /* v1.28.20 — 복귀 한 걸음 상한 0.55 → 0.50m: 한 프레임에 발이 지나가는
             *  거리를 줄여 29f 무릎 스냅을 낮춥니다(목표 자리는 그대로 0.16m 앞). */
            let durR = dur;
            if (recov) {
              const f0 = st[key];
              const jd = Math.hypot(tgx - f0.x, tgz - f0.z);
              /* v1.28.50 — 복귀 한 걸음 한도 0.50→0.38m: 복귀 첫 걸음(0.456m)이 발을
               *  한 프레임에 4~9cm 옮겨 무릎이 19~21°/f 튀었습니다. 짧게 여러 걸음으로. */
              if (jd > 0.38) {
                const kk = 0.38 / jd;
                tgx = f0.x + (tgx - f0.x) * kk;
                tgz = f0.z + (tgz - f0.z) * kk;
              }
            }
            const of = st[key === 'L' ? 'R' : 'L'];
            const gap = Math.hypot(tgx - of.x, tgz - of.z);
            if (gap < 0.15) {
              const px = -dz, pz = dx;
              const sgn = (tgx - of.x) * px + (tgz - of.z) * pz >= 0 ? 1 : -1;
              const push = (0.15 - gap) + 0.02;
              tgx += px * sgn * push; tgz += pz * sgn * push;
            }
            /* v1.28.20 — 복귀 스텝: 공중 구간을 98%로 늘려 이동 시간을 조금 더 확보하고,
             *  리프트 높이도 0.72배(≈4.5cm)로 낮춰 발이 툭 차오르지 않게 합니다. */
            _startStep(st, key, tgx, tgz, durR, recov ? 0.98 : 0.84,
              (0.052 + 0.036 * Math.min(1, speed / 4.5)) * (recov ? 0.72 : 1),
              Math.max(-0.55, Math.min(0.55, Math.atan2(ldx, ldz) * 0.42 + side * 0.10 + (backRec ? side * 0.12 : 0))),
              'trap');
          }
        }
      }
    }
    // 서 있을 때: 홈(기본 스탠스)에서 벗어난 발을 작은 스텝으로 되돌립니다
    if (!swinging && !(this.settleT > 0) && speed < 0.32 && !(s.lunge > 0.12) && !(s.slide > 0.02)) {
      st.idleT = (st.idleT || 0) + dt;
      /* v1.29.24 — 언더클리어·리프트 스윙 중에는 잔발 간격을 0.16 → 0.11초로 당깁니다
       *  (스윙 0.46초 안에 앞발 내딛기 → 복귀 잔발이 이어지도록. 실측으로 채택 판단). */
      const idleGap = (this.swingState && (this.swingState.type === 'under' || this.swingState.type === 'lift')) ? 0.11 : 0.16;
      if (st.idleT > idleGap) {
        for (let ki = 0; ki < 2; ki++) {
          const key = ki === 0 ? 'L' : 'R';
          const f = st[key], h = _homeOfW(key, fc);
          if (Math.hypot(f.x - h.x, f.z - h.z) > 0.135) {
            st.idleT = 0;
            /* v1.28.6 — 런지 중 발을 되돌릴 때도 대각 방향으로 발끝을 맞춥니다. */
            let aIdle = (key === 'L' ? -1 : 1) * 0.10;
            if (lgK > 0.05) aIdle = key === 'L' ? (lungeTurn * 1.12 - 0.05) : (lungeTurn * 0.55 + 0.30);
            /* v1.28.52 — 수비·사이드 수비 자리로 옮기는 잔발은 조금 천천히(무릎 스냅 방지) */
            const defStepDur = 0.13 + 0.14 * Math.max(defK51, sdK51);
            const defStepLift = 0.022 + 0.012 * sdK51;
            _startStep(st, key, h.x, h.z, defStepDur, 0.84, defStepLift, aIdle, 'trap');
            break;
          }
        }
      }
    }

    // 발 스윙 진행 — 들었다 놓는 호(arc). v1.28.5: hold 구간 뒤에는 발을 땅에 심고 몸만 지나갑니다.
    for (let ki = 0; ki < 2; ki++) {
      const key = ki === 0 ? 'L' : 'R';
      const f = st[key];
      if (f.swing > 0) {
        f.swing -= dt / f.dur;
        const p = 1 - Math.max(0, Math.min(1, f.swing));
        const hold = f.hold || 1;
        const pm = Math.min(1, p / hold);
        /* v1.28.20 — 복귀 스텝은 속도 피크가 낮은 사다리꼴 이징(가속 18%·등속·감속 18%)을
         *  써서, 같은 스윙 시간(같은 걸음 박자) 안에서 한 프레임 최대 이동과 첫 프레임
         *  이동을 낮춥니다(스무스스텝 피크 1.50 → 1.22). */
        let e;
        if (f.ease === 'trap') {
          const r = 0.18, k = 1 - r;
          e = pm < r ? (pm * pm) / (2 * r * k)
            : (pm > k ? 1 - ((1 - pm) * (1 - pm)) / (2 * r * k) : (pm - 0.5 * r) / k);
        } else {
          e = pm * pm * (3 - 2 * pm);
        }
        f.x = f.fx + (f.tx - f.fx) * e;
        f.z = f.fz + (f.tz - f.fz) * e;
        /* v1.28.20 — 리프트 곡선은 v1.28.19의 sin(π·pm) 그대로 두되(첫 프레임에 밑창이
         *  1.8cm 위로 떠 접지 미끄러짐 판정을 피할 만큼), 복귀 스텝의 리프트 높이를 낮추고
         *  사다리꼴 이징과 함께 29f 무릎 스냅을 낮춥니다. */
        const la = Math.sin(Math.PI * pm);
        f.y = 0.10 + (p < hold ? la * f.lift : 0);
        if (f.swing <= 0) {
          f.x = f.tx; f.z = f.tz; f.y = 0.10; f.swing = 0;
          st.landPulse = 1;                     // v1.28.5 — 딛는 순간의 살짝 가라앉는 충격
        }
      } else f.y = 0.10;
    }

    // ---- 두 다리 IK ----
    const hipYw = (this.body.position.y || 0) + this._hipY;
    const hipShift = this.hips.position.x || 0;
    const hipZ = this.hips.position.z || 0;
    const L1 = 0.44, L2 = 0.42, REACH = 0.845;
    const hLk = this._solveLeg(st, 'L', rootX, rootZ, cy, sy, hipYw, hipShift, hipZ);
    const hRk = this._solveLeg(st, 'R', rootX, rootZ, cy, sy, hipYw, hipShift, hipZ);
    const maxH = hLk > hRk ? hLk : hRk;
    /* v1.28.6 — 사이드 샤세 최대 보폭 순간에도 양 무릎이 펴지지 않게(최소 굽힘 유지).
     *  다리 IK 는 목표 발이 멀어지면 무릎을 펴 거리를 맞춥니다(d→REACH 0.845 에서 굽힘 ≈21°).
     *  발 자리는 그대로 두고, 수평 거리 h 에 대해 KMIN 굽힘을 지키는 골반 높이 상한(chasseCap)을
     *  계산해 그만큼 골반을 더 앉힙니다. 발은 IK 목표(y 0.10) 그대로라 코트 관통은 없습니다. */
    let hCh = _homeOfW('L', fc);
    const chL = Math.hypot(st.L.x - hCh.x, st.L.z - hCh.z);
    hCh = _homeOfW('R', fc);
    const chR = Math.hypot(st.R.x - hCh.x, st.R.z - hCh.z);
    const isChasseNow = latK > 0.62 && !recovStep && (speed > 0.35 || chL > 0.18 || chR > 0.18);
    if (isChasseNow) {
      const KMIN = 0.60;                         // 최소 무릎 굽힘 ≈34.4°
      const dLim2 = L1 * L1 + L2 * L2 + 2 * L1 * L2 * Math.cos(KMIN);
      let capNow = 0.998;
      for (let ki = 0; ki < 2; ki++) {
        const hh = (ki === 0 ? st.L.h : st.R.h) || 0;
        const cap = 0.10 + Math.sqrt(Math.max(0.04, dLim2 - hh * hh));
        if (cap < capNow) capNow = cap;
      }
      /* 상한은 즉시 내려가되 하강 속도를 제한(1.9m/s — 무릎이 따라 굽지 못해
       *  발이 코트를 잠깐 파고드는 것 방지)하고, 풀릴 때는 천천히(0.9 m/s) 올립니다. */
      const prevCap = this._chCap == null ? capNow : this._chCap;
      this._chCap = capNow < prevCap
        ? Math.max(capNow, prevCap - 1.9 * dt)
        : Math.min(capNow, prevCap + 0.9 * dt);
    } else {
      this._chCap = 0.998;
    }
    st.cap = isChasseNow ? this._chCap : 0;
    st.chasse = isChasseNow ? 1 : 0;
    // 골반 높이 — 두 발이 모두 닿는 높이(가장 먼 발 기준). 사이드 샤세·스텝에서 살짝 가라앉습니다.
    /* v1.28.5 — 샤세에서 골반을 더 앉혀(0.032→0.058) 무릎 굽힘이 펴지지 않게 하고,
     *  발이 디딜 때마다 짧게 가라앉는 충격(landPulse)을 더합니다. */
    st.landPulse = Math.max(0, (st.landPulse || 0) - dt / 0.13);
    const chasseDrop = latK > 0.62 ? 0.060 * Math.min(1, speed / 2.0) * latK : 0;
    /* v1.28.2 — 준비·수비에서 골반을 실제로 앉힙니다(무게중심 하강).
     *  v1.28.2까지는 두 발이 닿는 최대 높이에 골반을 두어 다리가 거의 펴진 채였고
     *  (실측 hipY 0.935 · 무릎 0.37rad) 선수가 '곧게 서 있는' 것처럼 보였습니다.
     *  이제 준비자세에서 골반을 4cm 더 낮춰 무릎이 자연히 굽고(관절 IK가 계산),
     *  기다리는 동안 호흡에 맞춘 1.4cm 바운스로 탄력이 생깁니다(발은 코트에 심은 채). */
    const standReady = clamp01(s.ready == null ? 1 : s.ready) * (1 - Math.min(1, speed / 1.7));
    /* v1.28.31 — 호흡 바운스(1.4cm)는 거의 멈췄을 때만. 복귀 스텝(속도 0.6~1.2m/s)에서도
     *  남아 있던 바운스가 idleT 위상에 따라 첫 걸음 무릎 스냅을 ±1.2°/f 흔들었습니다
     *  (verify-v12820 4.6 diagFwdR/L 11.6~13.9°/f 변동의 원인). */
    const bobK = standReady * (1 - 0.6 * clamp01(s.defend || 0)) * Math.max(0, 1 - speed / 0.55) * (1 - clamp01(this.lobbyK || 0));   // v1.28.80 — 로비는 골반 바운스 0
    /* v1.28.52 — 수비 준비(defK)·사이드 수비(sdK51)는 골반을 실제 선수 높이까지 내립니다.
     *  · 수비 준비: hipY ≈ 0.63~0.66m(무릎 약 90°) — 허벅지·정강이·무릎이 함께 굽는 앉은 자세.
     *  · 사이드 수비: 나가는 발이 멀어 maxH 가 커지면서 골반이 바닥(약 0.53m)까지 내려가고,
     *    나가는 무릎은 깊게 굽고 남는 다리는 길게 펴집니다.
     *  하강량은 스무딩된 defK/sideDef(전 프레임 값)로 계산해 한 프레임에 골반이 푹 꺼지지 않게 합니다(무릎 스냅 방지). */
    const defSm = Math.max(defK51, this.defK || 0);
    const sdSm = Math.max(sdK51, Math.min(1, this.sideDef || 0) * clamp01(1 - Math.max(0, speed - 0.35) / 2.2));
    const hipT = Math.min(0.998, 0.10 + Math.sqrt(Math.max(0.10, REACH * REACH - maxH * maxH)) - 0.02 * defK51 - chasseDrop
      - 0.055 * clamp01(this.recvK || 0) - 0.095 * lgK
      /* v1.28.27 — 준비·수비 스탠스 실전 높이: 골반을 4.3cm 더 낮춰 무릎을 굽히고(낮은 중심) */
      - 0.105 * standReady * (1 - 0.55 * (this.overK || 0)) - 0.020 * bobK * (0.5 + 0.5 * Math.sin(this.idleT * 5.0)) - 0.007 * bobK * (0.5 + 0.5 * Math.sin(this.idleT * 7.8 + 0.9))
      - 0.012 * (st.landPulse || 0)
      - 0.150 * underK
      - 0.03 * (this.split > 0 ? Math.sin((1 - this.split / 0.34) * Math.PI) * this.splitPow : 0)
      - 0.19 * defSm + 0.02 * sdSm);   // v1.28.57 — 사이드 수비 골반 높이: 앉는 자세 → 리드 무릎 80~95° 런지
    /* v1.29.27 — 풀 리치 사이드 런지 골반 높이 ≈ 0.50m(사진 3: 아주 낮게 깔림 · 뒷다리 신전) */
    const hipMin = 0.74 - 0.24 * defSm - 0.030 * sdSm - 0.11 * underK;
    st.hipY = isChasseNow ? Math.max(0.62, Math.min(hipT, this._chCap)) : Math.max(hipMin, hipT);

    // 자세 가중치 — 슬라이딩·점프·가위차기·깊은 런지에서는 기존 포즈를 우선합니다
    let w = 1;
    w *= 1 - Math.min(1, clamp01(s.slide || 0) * 2.2);
    w *= 1 - Math.min(1, Math.max(0, (s.jump || 0) - 0.06) / 0.24);
    /* v1.28.36 — 가위차기 중 IK(걸음) 억제를 스윙 중에만 유지하고, 스윙이 끝난 뒤 움직이면
     *  (복귀 첫 걸음) IK 걸음으로 이어 받습니다. 제자리에 서 있으면 착지 스탠스를 유지합니다.
     *  v1.28.36b — 스윙 종료 첫 프레임에 IK 가중치가 0.12→1.0 으로 한컷에 튀어 무릎이 18~22°/f
     *  꺾이던 스냅 제거: 스윙 종료 뒤에는 가위차기 착지 스탠스가 풀리는 구간(k 1.22~1.77)에 맞춰
     *  IK 를 smoothstep 으로 천천히 되돌려 놓습니다(스윙→걷기 전환 부드럽게). */
    if (this.scT >= 0) {
      if (this.swingState) w *= 0.12;
      else {
        /* v1.29.24 — 점프 스매시 착지 잔향 구간: 착지 시각(_scLd) 기준 0.10초 잔향 → 0.30초 복귀에 맞춰
         *  IK 가중치를 되돌립니다(지면 스매시·클리어는 기존 k 1.22~1.77 그대로). */
        const rm = Math.max(0.12, Math.min(1, (speed - 0.90) / 0.50));
        const bb = (this._scWasAir && this._scLd >= 0)
          ? Math.max(0, Math.min(1, (this.scT - this._scLd - 0.10) / 0.34))
          : Math.max(0, Math.min(1, (this.scT / Math.max(0.2, this.scDur) - 1.22) / (this.scKick >= 0.7 ? 0.66 : 0.55)));
        w *= 0.12 + (rm - 0.12) * (bb * bb * (3 - 2 * bb));
      }
    }
    /* v1.25 — 런지 가중치: 도달·정지 순간(빠르기 2.2m/s 이하)에는 런지 자세(포즈)가 깊게 보이고,
     *  전속으로 달리는 중에는 코트에 삼은 발(IK)이 이끌게 나눕니다.
     *  포즈를 항상 100%로 덮으면 움직일 때 발이 몸에 붙어 미끄러집니다(측정 140mm/프레임). */
    const lungeIK = clamp01((s.lunge || 0) * 1.5);
    const rcp = 1 - this.recovK;
    const lungePose = lungeIK * clamp01(1 - Math.max(0, speed - 2.2) / 1.6) * rcp;
    w *= 1 - 0.86 * lungePose - 0.12 * lungeIK * rcp;
    if (s.legTest2) w = 0;
    st.w = Math.max(0, Math.min(1, w));
    st.ldx = ldx; st.ldz = ldz; st.speed = speed;
    st.underK = underK;
    return st;
  }

  /* v1.28.10 — 신발 밑창 후보 정점(발목 로컬). 발목 아래(y<-0.03) 권역의 정점만 모아
   *  매 프레임 이 점들 중 월드 최저 y 를 구합니다(신발 메시 전체 순회는 한 번만). */
  _soleCandidates() {
    if (this._solePts) return this._solePts;
    const collect = (leg) => {
      const pts = [];
      for (const c of leg.ankle.children) {
        if (!c.isMesh || !c.geometry || !c.geometry.attributes.position) continue;
        c.updateMatrix();
        const pa = c.geometry.attributes.position;
        for (let i = 0; i < pa.count; i++) {
          const x = pa.getX(i), y = pa.getY(i), z = pa.getZ(i);
          // c.matrix 적용(위치·회전·스케일)
          const e = c.matrix.elements;
          const wy = e[1] * x + e[5] * y + e[9] * z + e[13];
          if (wy < -0.030) {
            pts.push(e[0] * x + e[4] * y + e[8] * z + e[12], wy, e[2] * x + e[6] * y + e[10] * z + e[14]);
          }
        }
      }
      return pts;
    };
    this._solePts = { L: collect(this.legL), R: collect(this.legR) };
    return this._solePts;
  }

  /* v1.28.10 — 신발이 코트(y=0)를 파고들면 그 발목만 수직으로 올려 밑창 최저점을 코트에
   *  맞춥니다. 발목은 정강이(무릎 그룹) 자식이므로, 무릎 회전의 역방향으로 월드 +Y 를
   *  옮긴 방향으로 ankle.position 을 이동해 정확히 수직 이동시킵니다. */
  _groundSoles() {
    const pts = this._solePts || this._soleCandidates();
    const ry = this.root.position.y || 0;
    /* v1.28.30 — for-of 배열 리터럴·getWorldQuaternion(decompose) 경로 제거:
     *  무릎 월드 회전 행렬의 둘째 행(정강이 축의 월드 y 성분)을 그대로 읽어
     *  '월드 +Y 를 무릎 역회전한 방향'을 구합니다(정규 회전이라 수학적으로 동일). */
    for (let k = 0; k < 2; k++) {
      const leg = k === 0 ? this.legL : this.legR;
      leg.ankle.updateWorldMatrix(true, false);
      const em = leg.ankle.matrixWorld.elements;
      const arr = k === 0 ? pts.L : pts.R;
      let low = 1e9;
      for (let i = 0; i < arr.length; i += 3) {
        const y = em[1] * arr[i] + em[5] * arr[i + 1] + em[9] * arr[i + 2] + em[13];
        if (y < low) low = y;
      }
      low -= ry;
      const planted = k === 0 ? this._pinPlantedL : this._pinPlantedR;
      if (low < -0.0005 || (low > 0.0002 && low < 0.030 && planted)) {
        /* low < -0.0005: 신발이 코트를 파고든 만큼 발목을 위로 올림(v1.28.19)
         * low > 0.0002: IK 가 심은 지지발이 발목 기울기로 1~3cm 뜬 만큼 내림(v1.28.20) */
        leg.knee.updateWorldMatrix(true, false);
        const ke = leg.knee.matrixWorld.elements;
        _soleDir.set(ke[1], ke[5], ke[9]);
        const l2 = _soleDir.lengthSq() || 1;
        leg.ankle.position.addScaledVector(_soleDir, (-low) / l2);
        leg.ankle.updateWorldMatrix(false, false);
        low = 0;
      }
      if (k === 0) this._soleLowL = low; else this._soleLowR = low;
    }
  }

  /* v1.28.8 — 최종 발 고정(IK 핀). 몸통 기울기·골반 회전·고관절 z 오프셋·접지 보정이
   *  모두 끝난 뒤 실제 고관절 세계 위치에서 IK 를 다시 풀어 발목을 목표 발 자리에
   *  정확히 맞춥니다. 고관절 회전은 ZYX(Rz·Ry·Rx)이므로 Ry=0(비틀림은 정강이 쪽)일 때
   *  Rz(옆벌림)·Rx(앞뒤 굽힘)의 평면 2관절 해석이 정확히 맞습니다. */
  _pinFeet(dt, sd) {
    const st = this.ik;
    if (!st || !st.init) return;
    this.hips.updateWorldMatrix(true, true);
    this.hips.getWorldQuaternion(_pinQ).invert();
    const rootY = this.root.position.y || 0;
    const L1 = 0.44;
    /* v1.28.8 — 실제 고관절–발 거리로 샤세 무릎 굽힘 하한(KMIN)을 보장합니다.
     *  발이 목표에 정확히 닿게 되면서 발이 골반에서 더 멀어져
     *  (기존 캡은 어긋난 기준점의 h 로 계산) 무릎이 펴질 수 있어,
     *  필요한 만큼만 골반을 더 앉힙니다(하강 6.0m/s · 상승 0.9m/s). */
    let drop = 0, dropReach = 0, dropFast = true;
    {
      const KMIN = 0.60;
      for (let ki = 0; ki < 2; ki++) {
        const key = ki === 0 ? 'L' : 'R';
        const f = ki === 0 ? st.L : st.R;
        const leg = ki === 0 ? this.legL : this.legR;
        const lift0 = Math.max(0, Math.min(0.12, f.y - 0.10));
        const L2 = 0.42 - lift0;
        leg.hip.getWorldPosition(_pinHip);
        const dx = f.x - _pinHip.x, dy = rootY + f.y - _pinHip.y, dz = f.z - _pinHip.z;
        const d2 = dx * dx + dy * dy + dz * dz;
        if (st.chasse) {
          const dLim2 = L1 * L1 + L2 * L2 + 2 * L1 * L2 * Math.cos(KMIN);
          if (d2 > dLim2) {
            const disc = dy * dy - (d2 - dLim2);
            if (disc > 0) {
              const need = -dy - Math.sqrt(disc);
              if (need > drop) drop = need;
            }
          }
        }
        /* v1.28.20 — 발이 최대 신장에 걸려 목표에 닿지 못하면 지지발은 밑창이 2~3cm 뜨고
         *  (복귀 정착 83~85f) 든 발은 무릎이 과신전(0.29rad)됩니다. 무릎 0.36rad 을 남기는
         *  다리 길이(든 발은 정강이가 그만큼 짧음)로 닿을 만큼만 골반을 낮춥니다(최대 6cm). */
        {
          const R = Math.sqrt(L1 * L1 + L2 * L2 + 2 * L1 * L2 * Math.cos(0.36));
          const h2 = dx * dx + dz * dz;
          if (d2 > R * R && h2 < R * R) {
            const ty = _pinHip.y - (rootY + f.y);
            const need = ty - Math.sqrt(R * R - h2);
            if (need > dropReach) dropReach = need;
          }
        }
      }
      const dRch = Math.min(0.06, dropReach);
      dropFast = drop >= dRch;
      drop = Math.min(0.16, Math.max(drop, dRch));
      /* v1.28.50 — 최대 신장(dropReach)로 인한 골반 하강은 천천히(1.6m/s):
       *  런지 뒤발이 멀리 남은 채 IK 가 잡는 순간 6m/s(한 프레임 5.3cm)로 떨어져
       *  반대쪽 런지 발 무릎이 20°/f 튀었습니다(diagFwdL 23f). 샤세 KMIN 하강은 기존 6m/s 유지. */
    }
    const prevDrop = this._pinDrop || 0;
    const drUp = dropFast ? 6.0 : 1.6;
    this._pinDrop = drop > prevDrop ? Math.min(drop, prevDrop + drUp * dt) : Math.max(drop, prevDrop - 0.9 * dt);
    if (this._pinDrop > 1e-4) {
      this.hips.position.y -= this._pinDrop;
      this.hips.updateWorldMatrix(true, true);
    }
    for (let ki = 0; ki < 2; ki++) {
      const key = ki === 0 ? 'L' : 'R';
      const f = ki === 0 ? st.L : st.R;
      const leg = ki === 0 ? this.legL : this.legR;
      const lift = Math.max(0, Math.min(0.12, f.y - 0.10));
      const L2 = 0.42 - lift;                    // 공중 발은 발목 오프셋만큼 정강이가 짧습니다
      leg.hip.getWorldPosition(_pinHip);
      _pinD.set(f.x, rootY + f.y, f.z).sub(_pinHip).applyQuaternion(_pinQ);
      const lx = _pinD.x, ty = -_pinD.y, lz = _pinD.z;
      let d = Math.hypot(lx, ty, lz);
      if (!isFinite(d) || d < 0.2) d = 0.2;
      /* _feet IK 와 같은 최대 길이(REACH 0.845) — 닿지 않는 목표에서는 다리를
       *  완전히 페지 않고 기존처럼 무릎을 살짝 남깁니다(기존 0.36rad 이상). */
      d = Math.min(0.845, L1 + L2 - 0.004, d);
      const ypl = Math.hypot(lx, ty);
      const alpha = Math.atan2(lz, ypl);
      const cosB = Math.max(-1, Math.min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)));
      const beta = Math.acos(cosB);
      const t = alpha + beta;
      const kneeZ = L1 * Math.sin(t), kneeY = L1 * Math.cos(t);
      const sAng = Math.atan2(lz - kneeZ, Math.max(0.01, ypl - kneeY));
      const hip = -t;
      const knee = Math.max(0, Math.min(2.2, t - sAng));
      const spread = Math.atan2(lx, ty);
      const oldSum = leg.hip.rotation.x + leg.knee.rotation.x;
      /* v1.28.36 — 서브 재배치 정착 구간에는 실제 적용 각도가 한 프레임에 9°(0.157rad@60Hz)
       *  넘게 변하지 않도록 제한합니다. (이전 프레임에 적용된 각도에서 출발) */
      let hj = hip, kn = knee, sp = spread;
      if (this.settleT > 0) {
        /* 프레임 시작 시점(직전 프레임에 실제로 적용된 각도 = ps) 기준으로 변위를 캡 —
         *  ps 경로와 _pinFeet 경로가 겹쳐 두 배로 움직이지 않게 한 기준을 씁니다. */
        const o = this._st0;
        const cap = 9 * 0.0174533 * 60 * dt;
        const rH = o ? (key === 'L' ? o.hl : o.hr) : leg.hip.rotation.x;
        const rK = o ? (key === 'L' ? o.kl : o.kr) : leg.knee.rotation.x;
        const rS = o ? -(key === 'L' ? o.sl : o.sr) : leg.hip.rotation.z;
        const dH = hj - rH; hj = rH + (dH > cap ? cap : (dH < -cap ? -cap : dH));
        const dK = kn - rK; kn = rK + (dK > cap ? cap : (dK < -cap ? -cap : dK));
        const dS = sp - rS; sp = rS + (dS > cap ? cap : (dS < -cap ? -cap : dS));
      }
      leg.hip.rotation.order = 'ZYX';
      leg.hip.rotation.x = hj;
      leg.hip.rotation.y = 0;
      leg.hip.rotation.z = sp;
      leg.knee.rotation.x = kn;
      const ps = this._pose;
      if (key === 'L') { ps.hl = hj; ps.kl = kn; ps.sl = -sp; this._pinPlantedL = lift <= 0.0005; }
      else { ps.hr = hj; ps.kr = kn; ps.sr = -sp; this._pinPlantedR = lift <= 0.0005; }
      _shearShort(leg.shortSleeve, leg.hip);
      const raw = key === 'L' ? this._ankRawL : this._ankRawR;
      if (raw != null) {
        let raw2 = Math.max(-0.85, Math.min(0.85, raw - ((hj + kn) - oldSum) * 0.92));
        const kSd = 1 - 0.55 * (sd || 0);
        leg.ankle.rotation.x = raw2 * kSd;
        /* v1.28.50 — 공중에 있든 발(lift>0)이 무릎을 굽히며 발끝이 처지면 앞코가 밑창보다
         *  7.5cm 아래로 내려와 수평 이동 중 바닥을 스쳤습니다(복귀 스텝 프레임당 9cm '미끄러짐' 집계).
         *  실제 월드 발끝 기울기를 재서 살짝 발끝 아래(-0.06rad)로 거의 수평이 되게 발목만 보정합니다. */
        if (lift > 0.0005) {
          leg.ankle.updateWorldMatrix(true, false);
          const tyw = leg.ankle.matrixWorld.elements[9];
          const cur = Math.asin(Math.max(-1, Math.min(1, tyw)));
          raw2 = Math.max(-0.85, Math.min(0.85, raw2 + (cur + 0.06) / kSd));
          leg.ankle.rotation.x = raw2 * kSd;
        }
      }
      leg.ankle.rotation.z = -leg.hip.rotation.z * 0.70 * (1 - 0.35 * (sd || 0));
    }
  }

  /* v1.28.14 — 포즈 구간(런지·가위차기)의 IK 목표를 실제 렌더된 발 위치로 추적합니다.
   *  포즈가 주도하는 동안 걸음 IK 목표(st.L/st.R)는 따로 놀아 실제 발과 18~23cm 어긋났고,
   *  복귀 진입 때 ikM 이 0→1 로 차오르며 발이 목표로 끌려가면서 양발이 4~7cm 동시에 떴습니다.
   *  IK 가 아직 지배적이지 않은 접지 프레임에서 목표를 현재 발목의 세계 좌표·높이로 맞춰 두면
   *  전환 순간 발이 제자리에서 자연스럽게 IK 로 이어집니다(이후 한 발씩 교대 스텝). */
  _syncIKFeet() {
    const st = this.ik;
    if (!st || !st.init) return;
    for (let ki = 0; ki < 2; ki++) {
      const leg = ki === 0 ? this.legL : this.legR;
      leg.ankle.getWorldPosition(_ankW);
      const f = ki === 0 ? st.L : st.R;
      f.x = _ankW.x; f.z = _ankW.z; f.y = _ankW.y;
      f.fx = f.x; f.fz = f.z; f.tx = f.x; f.tz = f.z;
      f.swing = 0;
    }
    st.px = this.root.position.x; st.pz = this.root.position.z;
  }

  update(dt, s) {
    s = s || {};
    dt = Math.min(0.05, Math.max(0.0001, dt));
    const vx = s.vx || 0, vz = s.vz || 0;
    const speed = s.speed != null ? s.speed : Math.hypot(vx, vz);
    this.idleT += dt;
    if (this.settleT > 0) this.settleT = Math.max(0, this.settleT - dt);
    /* v1.28.80 — 로비 전용 대기 포즈/톡! 블렌드(인게임에서는 0) */
    const lobbyIn = (s.lobby && !this.victA && !this.emoteA && !this.reactA) ? 1 : 0;
    this.lobbyK += (lobbyIn - this.lobbyK) * (1 - Math.exp(-7 * dt));
    const lobbyK = this.lobbyK;
    const lobbySmileT = this.lobbyK * (this._isFemale === true ? 0.58 : 0.34);
    this.lobbySmile += (lobbySmileT - this.lobbySmile) * (1 - Math.exp(-6 * dt));
    if (!s.lobby) {
      this.lobbyA = null;
      if (this._lobbyRkHidden) { this._lobbyRkHidden = false; if (this.racketGroup) this.racketGroup.visible = true; }
      this.racketHidden = false;
    }

    /* ---------------- v1.12 득점 · 실점 리액션 ----------------
     *  실제 경기처럼 짧고 자연스럽게: 득점은 라켓을 들어 올리며 주먹을 불끈,
     *  실점은 고개를 숙이고 허리에 손을 짚습니다. 다음 서브까지 1.35초라 0.95~1.05초 안에 끝냅니다.
     *  (평소 자세 위에 덧씌우지 않고 목표값을 갈아끼워, 스윙·준비자세와 싸우지 않게 했습니다) */
    let rxA = null;
    if (this.reactA) {
      const r = this.reactA;
      r.t += dt;
      const k = Math.min(1, r.t / r.dur);
      const inK = Math.min(1, k / 0.09);
      const outK = k > 0.60 ? Math.min(1, (k - 0.60) / 0.40) : 0;
      const w = Math.max(0, inK - outK);
      const pump = Math.sin(Math.min(1, k / 0.5) * Math.PI);         // 0 → 1 → 0
      rxA = r.kind === 'win'
        ? {
            w,
            lx: -2.84 - pump * 0.06, lz: 0.02, le: -0.30 - pump * 0.08,      // 라켓을 머리 위로
            lw: 1.70 + pump * 0.18,                                           // 손목을 펴 라켓을 하늘로 세움
            rx: -1.05 - pump * 0.30, rz: 0.66 - pump * 0.10, re: -2.10 + pump * 0.55,
            head: -0.24 - pump * 0.08, torso: -0.10 + pump * 0.05, body: pump * 0.05,
          }
        : {
            w,
            lx: 0.10, lz: -0.10, le: -0.14, lw: 0.18,                    // 라켓은 손에 늘어뜨림
            rx: 0.34, rz: 0.34, re: -1.65,                               // 허리에 손
            head: 0.46, torso: 0.16, body: -0.026,
          };
      if (k >= 1) { this.reactA = null; rxA = null; }
    }

    /* ---------------- v1.28.70 🎭 감정표현 · 🏆 승리 세리머니 오버레이 ----------------
     *  rxA 와 같은 목표값 포맷(w·라켓팔·균형팔·머리·척추·몸높이)에 덧붙임 필드(lroll·ly·sy·rhand·headZ·torsoZ)를 얹습니다.
     *  ovA 가 있으면 이번 프레임 rxA 로 덮어써 기존 득점/실점 리액션과 같은 경로로 반영됩니다. */
    let ovA = null;
    if (this.victA) {
      const v = this.victA; v.t += dt;
      const k = Math.min(1, v.t / v.dur);
      const inK = Math.min(1, k / 0.08);
      const outK = k > 0.88 ? Math.min(1, (k - 0.88) / 0.12) : 0;
      const w = Math.max(0, inK - outK);
      const pump = Math.sin(Math.min(1, k / 0.5) * Math.PI);
      if (v.id === 'floor_roar') {
        const beat = Math.abs(Math.sin(v.t * 7.5)) * Math.min(1, k / 0.2);
        ovA = { w, lx: -2.45 - pump * 0.2, lz: 0.25, le: -0.68 - pump * 0.15, lw: 1.25, lroll: 0.1, sy: -0.05,
          rx: -1.10 - pump * 0.25, rz: 0.72 + beat * 0.08, re: -1.95 + pump * 0.3,
          head: -0.34 - pump * 0.10, torso: -0.16 + pump * 0.06, body: -0.14 + beat * 0.035 };
      } else if (v.id === 'knee_roar') {
        const raise = Math.min(1, k / 0.25) * (k > 0.85 ? Math.max(0, 1 - (k - 0.85) / 0.15) : 1);
        ovA = { w, lx: 0.20 - raise * 0.30, lz: raise * 1.15, le: -0.25, lw: 0.25, lroll: 0.0, sy: 0.0,
          rx: -0.10 - raise * 0.15, rz: 0.05 + raise * 1.10, re: -0.25,
          head: -0.30 * raise, headZ: Math.sin(v.t * 3.2) * 0.08, torso: -0.12, body: -0.34 * raise + 0.02 * Math.abs(Math.sin(v.t * 5)) };
      } else {
        /* racket_toss — 0.24s 에 라켓이 손을 떠나 1.24s 동안 회전 상승 → 다시 손으로 */
        const pump2 = k > 0.68 ? Math.sin(Math.min(1, (k - 0.68) / 0.30) * Math.PI) : 0;
        ovA = { w, lx: -2.72 - pump2 * 0.08, lz: 0.05, le: -0.28 - pump2 * 0.15, lw: 1.45 + pump2 * 0.2, lroll: 0.1, sy: -0.10,
          rx: -0.80 - pump2 * 0.25, rz: 0.62, re: -1.90 + pump2 * 0.3,
          head: -0.30 - pump2 * 0.08, torso: -0.12 + pump2 * 0.05, body: pump2 * 0.05 + 0.02 * Math.sin(v.t * 9) };
      }
      if (k >= 1) { this.victA = null; ovA = null; this._restoreRacket(); }
    } else if (this.emoteA) {
      const e = this.emoteA; e.t += dt;
      const k = Math.min(1, e.t / e.dur);
      const inK = Math.min(1, k / 0.12);
      const outK = k > 0.84 ? Math.min(1, (k - 0.84) / 0.16) : 0;
      const w = Math.max(0, inK - outK);
      if (e.id === 'fist') {
        const pump = 0.5 + 0.5 * Math.sin(Math.min(1, k * 2.4) * Math.PI * 2);
        ovA = { w, lx: -2.78 - pump * 0.08, lz: 0.04, le: -0.40 - pump * 0.10, lw: 1.55 + pump * 0.15, lroll: 0.1,
          rx: -0.70 - pump * 0.18, rz: 0.62, re: -1.95, head: -0.10 - pump * 0.05, torso: -0.04, body: pump * 0.035 };
      } else if (e.id === 'smirk_sip') {
        /* v1.28.80 — 실제로 물을 마시는 것처럼: 병을 입가로 올려 젖히고 꿀꺽(고개 젖힘 + smirk) */
        const lift = Math.sin(Math.min(1, k / 0.30) * Math.PI * 0.5) * (k > 0.72 ? Math.max(0, 1 - (k - 0.72) / 0.28) : 1);
        const gulp = Math.max(0, Math.min(1, (k - 0.28) / 0.08)) * Math.max(0, Math.min(1, (0.72 - k) / 0.08)) * Math.abs(Math.sin(Math.max(0, k - 0.30) * Math.PI * 8));
        /* v1.29.24 — 물병 축이 손 X(엄지 쪽)로 바뀜 → rotation.z 로 기울여 마심 */
        this.bottleProp.rotation.z = lift * 0.88 - gulp * 0.10;
        this.bottleProp.rotation.x = 0;
        ovA = { w, lx: 0.16, lz: -0.06, le: -0.16, lw: 0.22, lroll: 0,
          rx: -0.08 - lift * 0.94 - gulp * 0.035, rz: 0.10 + lift * 0.20, re: -0.42 - lift * 1.72 - gulp * 0.06, rhand: 0.24 * lift,
          head: -0.36 * lift - gulp * 0.05, headZ: 0.16 * lift, torso: 0.02, torsoZ: 0.05 * lift, body: 0.01 };
      } else if (e.id === 'guitar') {
        const strum = Math.sin(e.t * 15);
        ovA = { w, lx: -0.95, lz: 0.42, le: -1.35, lw: 0.55, lroll: 1.25, ly: 0.35, sy: 0.30,
          rx: -0.62 + strum * 0.22, rz: 0.55, re: -1.35 + strum * 0.35, rhand: strum * 0.5,
          head: 0.10 + strum * 0.06, torso: 0.08, torsoZ: 0.10 + strum * 0.03, body: 0.02 * Math.abs(strum) };
      } else if (e.id === 'yawn') {
        const lift = Math.sin(Math.min(1, k / 0.25) * Math.PI * 0.5) * (k > 0.72 ? Math.max(0, 1 - (k - 0.72) / 0.28) : 1);
        const wave = k > 0.55 ? Math.sin(Math.min(1, (k - 0.55) / 0.45) * Math.PI) : 0;
        ovA = { w, lx: 0.10 + wave * 0.25, lz: -0.10 - wave * 0.5, le: -0.20, lw: 0.2, lroll: 0,
          rx: -0.55 - lift * 1.30 + wave * 0.3, rz: 0.10 - lift * 0.45 - wave * 0.5, re: -0.50 - lift * 1.75, rhand: -0.35 * lift,
          head: -0.34 * lift, headZ: 0.10 * lift, torso: -0.08 * lift, body: 0.01 };
      } else if (e.id === 'salute') {
        const wipe = k < 0.46 ? Math.sin((k / 0.46) * Math.PI * 2) * 0.14 : 0;
        const hold = k >= 0.40 ? Math.min(1, (k - 0.40) / 0.12) : 0;
        const upK = Math.max(Math.min(1, k / 0.14), hold);
        ovA = { w, lx: 0.08, lz: -0.08, le: -0.18, lw: 0.22, lroll: 0,
          rx: -0.20 - upK * 1.62, rz: 0.12 - upK * 0.58 + wipe * 0.5, re: -0.50 - upK * 1.45 - wipe, rhand: -0.25 * upK,
          head: -0.08 * hold, headZ: 0.05 * hold, torso: -0.06 * upK, body: 0.02 };
      } else if (e.id === 'polish_trophy') {
        const rub = Math.sin(e.t * 11), rub2 = Math.cos(e.t * 11);
        this.trophyProp.rotation.z = rub * 0.18;
        this.trophyProp.rotation.y = e.t * 2.2;
        ovA = { w, lx: -1.18 + rub * 0.14, lz: 0.16 + rub2 * 0.10, le: -1.20, lw: 0.30, lroll: 0.4,
          rx: -1.02, rz: 0.26, re: -1.22, rhand: 0.25, head: 0.12, torso: 0.06, body: 0.015 };
      }
      if (k >= 1) {
        this.emoteA = null; ovA = null;
        this.bottleProp.visible = false; this.bottleProp.rotation.set(0, 0, 0);
        this.trophyProp.visible = false; this.trophyProp.rotation.set(0, 0, 0);
      }
    }
    if (ovA) { ovA.direct = true; rxA = ovA; }
    /* v1.28.80 — 로비 대기 포즈 · 톡! 반응(시우/하린 남·여 분리): 인게임 리액션/감정표현이 없을 때만 */
    if (this.lobbyK > 0.01 && !rxA) {
      const lv = this._lobbyPose(dt, this._isFemale === true, this.idleT);
      lv.w = this.lobbyK; lv.direct = true;
      rxA = lv;
    }

    // ---- 몸 기준 앞/옆 성분 ----
    const yaw = this.root.rotation.y;
    const fx = Math.sin(yaw), fz = Math.cos(yaw);
    const rxv = -fz, rzv = fx;                       // 몸 기준 오른쪽
    const fwd = vx * fx + vz * fz;
    const side = vx * rxv + vz * rzv;
    /* v1.28.76 — 이동 뱅크(가속 기울기 + 급정지 반대 브레이크): 절차형 남/여 선수도
     *  실제 이동 속도·가속도를 몸 기준 오른쪽/앞으로 읽어 기울기를 보강합니다.
     *   · 이동 중: 가속·속도 방향으로 roll(좌우) · 달리면 앞으로 pitch
     *   · 급정지·방향 전환: 감속 가속도의 반대쪽으로 관성 브레이크 기울기 */
    {
      const dtB = dt > 0.0002 ? dt : 0.016;
      const rxp = this.root.position.x, rzp = this.root.position.z;
      if (this._prx == null) { this._prx = rxp; this._prz = rzp; this._bvR = 0; this._bvF = 0; this._baR = 0; this._baF = 0; }
      const dxb = rxp - this._prx, dzb = rzp - this._prz;
      this._prx = rxp; this._prz = rzp;
      if (Math.hypot(dxb, dzb) > Math.max(0.6, dtB * 10)) {
        /* 순간이동·재배치: 속도/가속도 리셋(헛 기울기 방지) */
        this._bvR = 0; this._bvF = 0; this._baR = 0; this._baF = 0;
      } else {
        const vRr = (dxb * rxv + dzb * rzv) / dtB, vFr = (dxb * fx + dzb * fz) / dtB;
        const kv = 1 - Math.exp(-14 * dtB), ka = 1 - Math.exp(-8 * dtB);
        const pvR = this._bvR, pvF = this._bvF;
        this._bvR += (vRr - this._bvR) * kv;
        this._bvF += (vFr - this._bvF) * kv;
        const aRb = Math.max(-16, Math.min(16, (this._bvR - pvR) / dtB));
        const aFb = Math.max(-16, Math.min(16, (this._bvF - pvF) / dtB));
        this._baR += (aRb - this._baR) * ka;
        this._baF += (aFb - this._baF) * ka;
      }
      /* roll + = 오른쪽으로 기움, pitch + = 앞으로 숙임 (VRM 쏠림과 같은 공식) */
      /* v1.28.76 — 극단 뱅크 클램프 0.22→0.17: 5m/s 사이드 이동에서 몸이 20° 가까이 기울며 다리가 과도하게 벌어지던 것 완화 */
      this._bankT = Math.max(-0.17, Math.min(0.17, this._bvR * 0.050 + this._baR * 0.022));
      this._pitchDynT = Math.max(-0.15, Math.min(0.17, this._bvF * 0.030 + this._baF * 0.020));
    }
    this.bank = this._spr('bank', this._bankT, 11, 0.9, dt);
    this.pitchDyn = this._spr('pitchDyn', this._pitchDynT, 11, 0.9, dt);
    const mag = Math.hypot(vx, vz) || 0.0001;
    const fbK = Math.abs(fwd) / mag, lrK = Math.abs(side) / mag;
    const backK = fwd < 0 ? Math.min(1, -fwd / mag) : 0;

    // ---- 이동 세기 (가속·감속 스프링 — 살짝 오버슈트) ----
    const runT = Math.min(1, speed / 3.6);
    this.runK = this._spr('run', runT, 3.0, 0.62, dt);
    const runK = Math.max(0, Math.min(1.2, this.runK));
    const still = Math.max(0, 1 - speed / 1.1);
    /* v1.28.31 — 대기 호흡·무게 이동은 거의 멈췄을 때만(0.55m/s 이하에서 서서히).
     *  복귀 스텝(0.3~0.6m/s)에서도 남아 있던 호흡 위상 항이 무릎 스냅을 ±2°/f 흔들었습니다. */
    const calm = Math.max(0, 1 - speed / 0.55);

    // ---- 보폭 위상: 실제 이동 거리로 돌려 발이 미끄러지지 않게 ----
    /* v1.21 — 이번 프레임의 걸음 디테일(s.foot)을 먼저 읽습니다.
     *  플레이어는 이동을 '한 걸음씩' 끊어 딛기 때문에(main.js 스텝 모델),
     *  걸음 애니메이션이 도는 동안 연속 보폭 위상을 눌러 두지 않으면
     *  다리가 한 걸음에 두 번 흔들려 통통 튀는 것처럼 보입니다. */
    const foot = s.foot || null;
    /* v1.28.62 — 오버헤드 준비(overK): 높은 공이 머리 위에 오면 낮은 수비 자세를 풀고
     *  오버헤드 트로피 자세로 섭니다. _feet·underK 보다 먼저 계산합니다. */
    const overT = Math.max(0, Math.min(1, s.overhead || 0));
    this.overK += (overT - this.overK) * (1 - Math.exp(-(overT > this.overK ? 15 : 8) * dt));
    this.overK = Math.max(0, Math.min(1, this.overK));
    const overK = this.overK;
    /* v1.28.5 — 언더클리어/리프트 가중치(0→1→0). _feet 보다 먼저 계산해
     *  낮게 쪼그려 앉는 런지 스탠스와 골반 높이를 발 자리에 반영합니다. */
    let undK = 0;
    if (this.swingState && !this.swingState.fake) {
      const tyU = this.swingState.type;
      if (tyU === 'under' || tyU === 'lift') {
        const pu = Math.min(1, this.swingState.t / this.swingState.dur);
        const upU = pu < 0.30 ? pu / 0.30 : 1;
        const dnU = pu > 0.72 ? Math.max(0, 1 - (pu - 0.72) / 0.26) : 1;
        undK = Math.max(0, Math.min(1, upU * dnU)) * (tyU === 'lift' ? 0.92 : 1);
      }
    }
    /* v1.28.62 — 스매시·점프 스매시 준비/스윙 중에는 언더 자세(underK)를 절대 쓰지 않습니다.
     *  (실기기 제보: "스매시 때릴건데 언더 자세로 있고") 오버헤드 준비 가중치로도 억제. */
    if (this.swingState && (this.swingState.type === 'smash' || this.swingState.type === 'jumpSmash')) undK = 0;
    undK *= (1 - Math.min(1, overK));
    this._undK = undK;
    const gait = this._feet(dt, s, speed);
    const ikW = gait ? gait.w : 0;
    /* v1.28.76 — IK→포즈(런지·가위차기) 진입 2~3프레임 스무딩:
     *  직전 라운드까지는 ikW 가 1→0.02 로 수직 하강하는 순간 ikMix 도 한 프레임에 그대로 떨어져,
     *  대각선 추격(샤세 IK) 도중 런지로 넘어가는 프레임에 무릎·고관절이 23~27°/f 튀었습니다
     *  (직전 라운드 QA: 대각선 추격→런지 진입 26.9°/f). 이제 하강도 45/s(프레임당 53% · 약 3프레임)로
     *  이어 내려 IK 걸음에서 포즈(런지)로 부드럽게 인계합니다. 포즈→IK 상승(복귀)은 기존 그대로. */
    if (ikW <= this.ikMix) {
      /* v1.28.76 — IK→포즈(런지·가위차기) 진입 순간 표시: 이어서 스냅 리미터가 부드럽게 감속 */
      if (this.ikMix >= 0.6 && ikW < 0.6) this._ikDropT = 0;
      if (ikW < this.ikMix - 1e-4) {
        this.ikMix += (ikW - this.ikMix) * (1 - Math.exp(-45 * dt));
        if (this.ikMix - ikW < 0.006) this.ikMix = ikW;     // 잔여가 미세하면 즉시 정착
      } else this.ikMix = ikW;
    } else {
      /* v1.28.50 — 런지 착지→중앙 복귀(recover)의 포즈→IK 인계는 빠르게(24→55/s):
       *  블렌딩이 길어지는 동안 포즈가 흔드는 발을 따라가며 접지 발이 미끄러졌습니다
       *  (21~28f 19.6cm). 인계를 3프레임으로 줄여 발이 제자리로 고정되게 합니다. */
      const kIk = (foot && foot.kind === 'recover') ? 55 : 24;
      this.ikMix += (ikW - this.ikMix) * (1 - Math.exp(-kIk * dt));
    }
    const ikM = Math.max(0, Math.min(1, this.ikMix));
    const footMag = foot && foot.kind !== 'idle' ? Math.max(0.35, Math.min(1, foot.mag == null ? 1 : foot.mag)) : 0;
    this.footAct += (footMag - this.footAct) * (1 - Math.exp(-18 * dt));
    const footAct = this.footAct;
    const stepLen = 0.42 + 0.24 * runK;
    if (speed > 0.12) this.gait += (speed * dt / stepLen) * Math.PI;
    else this.gait += dt * 1.05;
    const sw = Math.sin(this.gait);
    const cg = Math.cos(this.gait);
    const swingL = Math.max(0, -cg), swingR = Math.max(0, cg);   // 발이 공중인 반주기

    // ---- 스플릿 스텝 / 런지 / 슬라이드 / 착지 타이머 ----
    this.split = Math.max(0, this.split - dt);
    this.splitCool = Math.max(0, this.splitCool - dt);
    const sp = this.split > 0 ? Math.sin((1 - this.split / 0.34) * Math.PI) * this.splitPow : 0;
    /* v1.29.27 — 🦶 방향성 스플릿: 타구 방향의 몸 기준 좌우 성분(로컬 +x = 비라켓 쪽).
     *  spLean > 0 이면 비라켓 쪽(+x)으로, < 0 이면 라켓 쪽(-x)으로 체중을 싣고 기웁니다. */
    const spLx = (this.splitDirX || 0) * fz - (this.splitDirZ || 0) * fx;
    const spLean = sp * spLx;
    this.splitLean = spLean;
    const lungeTarget = Math.max(0, Math.min(1, s.lunge != null ? s.lunge : 0));
    this.lunge += (lungeTarget - this.lunge) * (1 - Math.exp(-(lungeTarget > this.lunge ? 17 : 5.5) * dt));
    const lg = this.lunge;
    /* v1.28.6 — 런지 진입 훅: 런지가 빠르게 차오르는 순간 앞발은 뒤꿈치부터 닿아(발끝 들림)
     *  곧 발바닥을 롤처럼 펼쳐 내립니다. */
    {
      const r0 = this._lgPrev == null ? lg : this._lgPrev;
      const lgRate = dt > 0 ? (lg - r0) / dt : 0;
      this._lgPrev = lg;
      const hsT = lgRate > 0.2 ? Math.min(0.18, lgRate * 0.035) : 0;
      const h0 = this._heelRoll || 0;
      this._heelRoll = h0 + (hsT - h0) * (1 - Math.exp(-(hsT > h0 ? 30 : 7.5) * dt));
    }
    const slideTarget = Math.max(0, Math.min(1, s.slide || 0));
    /* v1.20 — 진입 16/s: 다리가 골반보다 먼저 접혀 발이 코트를 6cm 파고들던 구간을 없앴습니다 */
    this.slide += (slideTarget - this.slide) * (1 - Math.exp(-(slideTarget > this.slide ? 16 : 12) * dt));
    const sd = this.slide;
    this.land = Math.max(0, Math.min(1, s.land || 0));
    const landK = this.land;
    /* v1.28.37 — 착지 충격(0~1): 점프 높이·하강 속도에 따라 무릎·허리 흡입 깊이를 비례시킴 */
    const landImp = Math.max(0.3, Math.min(1, s.landImpact == null ? 1 : s.landImpact));
    const readyIn = s.ready == null ? 1 : Math.max(0, Math.min(1, s.ready));
    const crouchIn = Math.max(0, Math.min(1.2, s.crouch || 0));
    // v1.16 — 전위(네트 앞) 자세: 상대 코트가 아니라 내 코트 앞쪽에 서 있을 때
    //  무릎을 더 앉기고 라켓을 앞에 세웁니다(즉시 푸시/헤어핀). main.js 가 코트 위치로 계산해 넘깁니다.
    const frontT = Math.max(0, Math.min(1, s.front || 0));
    this.frontK += (frontT - this.frontK) * (1 - Math.exp(-6 * dt));
    const frontK = this.frontK;
    /* v1.19 — 서브 자세. 실제 선수는 몸을 옆으로 돌리고(비라켓 어깨가 네트 쪽),
     *  비라켓 발을 앞에 두고 서틀을 든 채 라켓을 뒤·아래에 둡니다.
     *  v1.18까지는 정면으로 선 채 두 팔을 앞에 든 '경례' 자세에 가까웠습니다. */
    const serveInT = s.serveHold ? 1 : 0;
    this.serveK += (serveInT - this.serveK) * (1 - Math.exp(-7 * dt));
    const serveK = this.serveK;
    /* v1.25 — 서브를 받는 쪽(리시버)의 기본 자세. 서브 자세와 겹치지 않게
     *  서브 중일 때는 0으로 눌러 두고, 상대 서브 대기에서만 켭니다. */
    const recvInT = Math.max(0, Math.min(1, s.recv || 0)) * (1 - serveInT);
    this.recvK += (recvInT - this.recvK) * (1 - Math.exp(-(recvInT > this.recvK ? 10 : 6.5) * dt));
    const recvK = this.recvK;
    /* v1.17 — 단식 수비 자세. 상대 스매시·빠른 드롭·공격적 드라이브/클리어가
     *  내 코트 중·후위로 빠르게 넘어올 때 넓고 낮게 앉습니다.
     *  올라갈 때는 빠르게(0.14초) 내려갈 때는 여유 있게 풀립니다. */
    const defT = Math.max(0, Math.min(1, s.defend || 0));
    this.defK += (defT - this.defK) * (1 - Math.exp(-(defT > this.defK ? 12 : (4.5 + 14 * overT)) * dt));
    const defK = this.defK;
    /* v1.18 — 사이드 수비 자세(좌우). 수비 중 셔틀이 몸 옆으로 떨어지거나
     *  옆으로 빠르게 이동할 때만 켜집니다(0..1). 방향은 라켓 쪽 +1 / 백핸드 -1. */
    const sdIn = Math.max(0, Math.min(1, s.sideDef || 0)) * Math.max(0, Math.min(1, defT * 1.6));
    this.sideDef += (sdIn - this.sideDef) * (1 - Math.exp(-(sdIn > this.sideDef ? 16 : 7) * dt));
    const sideDef = this.sideDef;
    const sdvT = Math.max(-1, Math.min(1, s.sideDefDir != null ? s.sideDefDir : 0));
    /* 방향은 자세가 켜져 있는 동안에는 마지막 값을 유지합니다(셔틀에 가까이 간 순간
     *  방향이 0으로 풀려 자세가 풀리는 것을 막습니다). */
    if (sdvT !== 0) this.sideDefDir += (sdvT - this.sideDefDir) * (1 - Math.exp(-11 * dt));
    else if (sdIn < 0.02) this.sideDefDir *= 1 - Math.min(1, 6 * dt);
    const sDir = this.sideDefDir;
    /* v1.29.28 — 사이드 수비 라켓 높이 연동(0=낮은 허리~아랫가슴 수비 · 1=진짜 높은 공이라 팔을 올림) */
    const sdhIn = Math.max(0, Math.min(1, s.sideDefHigh || 0));
    this.sideDefHigh += (sdhIn - this.sideDefHigh) * (1 - Math.exp(-10 * dt));
    /* v1.29.27 — 🦶 6코너 풋워크 상태 스무딩: 전위 코너 런지(±1) · 차이나 점프 · 라운드 더 헤드 */
    const cfIn = Math.max(-1, Math.min(1, s.cornerFront || 0));
    this.cornerFront += (cfIn - this.cornerFront) * (1 - Math.exp(-10 * dt));
    const cfK = this.cornerFront;
    const cjIn = Math.max(0, Math.min(1, s.jumpTwoFoot || 0));
    this.chinaK += (cjIn - this.chinaK) * (1 - Math.exp(-(cjIn > this.chinaK ? 18 : 8) * dt));
    const chinaK = this.chinaK;
    const rhNow = !!(this.swingState && this.swingState.rh);
    this.rhK += ((rhNow ? 1 : 0) - this.rhK) * (1 - Math.exp(-(rhNow ? 20 : 9) * dt));
    this.readyK = Math.max(0, Math.min(1, s.ready == null ? 1 : s.ready));
    const readyK = this.readyK;

    // ---- 점프(도약 준비 → 체공 → 착지) ----
    const jumpH = s.jump != null ? s.jump : this.jumpY * 0.86;
    this.jumpY = jumpH;
    const windIn = s.jumpWind || 0;                 // 도약 직전 웅크림 0..1
    const airK = Math.max(0, Math.min(1, jumpH / 0.55));
    const riseK = Math.max(-1, Math.min(1, (s.jumpVy || 0) / 3.4));   // + 상승 / - 하강

    /* ---------------- 준비자세 각도 ----------------
     *  a0 = 허벅지가 앞으로 숙은 각, b0 = 정강이가 앞으로 기운 각
     *  무릎 굽힘 = a0 + b0, 골반 높이는 두 다리 신장에서 역산합니다. */
    const lt = s.legTest || null;                    // v1.17 검증용 자세 실측 훅
    const dA = lt && lt.a != null ? lt.a : 0.38;
    const dB = lt && lt.b != null ? lt.b : 0.31;
    /* v1.19 — 오버헤드 스윙의 다리 신전.
     *  실제 선수는 로딩에서 앉았다가 임팩트에서 무릎을 펴며 타점을 올립니다.
     *  v1.18은 스윙 중에도 준비자세 무릎(약 63°)을 그대로 유지해 타점이 낮았습니다. */
    let extT = 0, loadT = 0;
    if (this.swingState) {
      const st0 = this.swingState;
      const p0 = Math.min(1, st0.t / st0.dur);
      const over0 = st0.type === 'smash' || st0.type === 'jumpSmash' || st0.type === 'clear'
        || st0.type === 'drop' || st0.type === 'serveLong' || st0.type === 'jumpCut';
      if (over0 && !st0.fake) {
        /* v1.27.1 — 0~0.30 앉는 로딩 → 0.30~0.60 무릎을 펴며 타점 상승 → 임팩트 후 완화 */
        loadT = p0 < 0.30 ? Math.sin(Math.min(1, p0 / 0.30) * Math.PI * 0.5) : Math.max(0, 1 - (p0 - 0.30) / 0.30);
        extT = p0 < 0.30 ? 0 : (p0 < 0.60 ? Math.sin(Math.min(1, (p0 - 0.30) / 0.30) * Math.PI * 0.5) : Math.max(0, 1 - (p0 - 0.60) / 0.36));
      }
    }
    const aT = (0.30 + 0.30 * crouchIn + 0.34 * lg + 0.19 * landK * landImp + 0.10 * sp + 0.10 * windIn
      + 0.16 * frontK + 0.26 * readyK * (1 - defK) * (1 - 0.65 * overK) + dA * defK + 0.14 * loadT - 0.16 * extT + 0.08 * overK)
      * (0.72 + 0.28 * readyIn) + 0.10 * readyIn;
    const bT = (0.10 + 0.16 * crouchIn + 0.26 * lg + 0.30 * landK * landImp + 0.06 * sp + 0.06 * windIn
      + 0.12 * frontK + 0.22 * readyK * (1 - defK) * (1 - 0.65 * overK) + dB * defK + 0.08 * loadT - 0.08 * extT + 0.04 * overK)
      * (0.72 + 0.28 * readyIn);
    this._a0 = this._spr('a0', aT, 4.2, 0.72, dt);
    this._b0 = this._spr('b0', bT, 4.2, 0.72, dt);
    const a0 = this._a0, b0 = this._b0;

    // ---- 스윙 중 체중 이동 (테이크백은 뒤로 → 임팩트는 앞으로 쏠림) ----
    //  몸통이 공 뒤에 실려야 스매시/클리어가 '손목만 튕기는' 느낌에서 벗어납니다.
    let wShift = 0;
    if (this.swingState) {
      const stw = this.swingState;
      const pw = Math.min(1, stw.t / stw.dur);
      const big = stw.type === 'smash' || stw.type === 'clear' || stw.type === 'drop'
        || stw.type === 'jumpSmash' || stw.type === 'jumpCut';
      if (big) {
        /* v1.27.1 — 실제 스윙 리듬: 0~0.30 테이크백(체중 뒤) → 0.30~0.60 가속·체중 앞 이동 →
         *  임팩트(0.60)에서 앞발로 완전히 실림 → 팔로우스루·리커버리 */
        /* v1.29.24 — 0.30 경계 연속화: 기존에는 0.30 직전 −0.45 → 직후 +0.45 로 0.9 만큼
         *  튀어(몸·접지 발이 한 프레임에 7~8cm 순간이동) 가위차기 로드→가속 전환에서 발이 미끄러졌습니다.
         *  로드 끝(−0.45)에서 연속으로 출발해 0.62 에서 +1.0 에 닿도록 기울기만 바꿉니다. */
        wShift = pw < 0.30
          ? -0.45 * Math.sin((pw / 0.30) * Math.PI * 0.5)
          : -0.45 + 1.45 * Math.min(1, (pw - 0.30) / 0.32);
      }
      this._wRel = wShift;
    } else if (Math.abs(this._wRel || 0) > 0.004) {
      /* v1.29.24 — 스윙 종료 직후 체중 이동(1.0)을 한 프레임에 0 으로 끊지 않고 지수 감쇠(8/s)로 풀어
       *  몸·접지 발이 뒤로 8~9cm 튀지 않게 합니다(끝난 뒤 0.3초 남짓 자연 복귀). */
      this._wRel *= Math.exp(-8 * dt);
      if (Math.abs(this._wRel) <= 0.004) this._wRel = 0;
      wShift = this._wRel;
    } else this._wRel = 0;
    const wFwd = Math.max(0, wShift), wBack = Math.max(0, -wShift);
    /* v1.28.62 — 스탠딩 오버헤드 스매시 체중 이동 시퀀스(사용자: "스매시 뒤발에 중심이 갔다가 발바뀌는거
     *  구현해봐 몸까지 써서 때려야 치는맛이있지"):
     *   ① 로딩(0~0.30) 뒷발(오른발=legL)에 체중 + 골반/몸통 35~45° 우측 코킹(ㄴ자 트로피)
     *   ② 임팩트(0.36~0.62) 뒷발 밀어내기(신전·힙 상승) → 골반 선행(힙턴) → 몸통 → 어깨 → 전완 회내
     *   ③ 팔로우스루(0.60~) 오른발이 앞으로 넘어와 교차 착지(scTl 0→1, 스텝스루)
     *  jumpSmash(공중 가위차기)는 기존 곡선을 그대로 둡니다. */
    let wtLoad = 0, wtPush = 0;
    if (this.swingState && !this.swingState.fake) {
      /* v1.28.76 — 체중 이동을 모든 오버해드 빅 스윙으로 확장: 스매시 1.0 · 클리어/드롭/점프 커트 0.55
       *  (백핸드 스매시는 기존처럼 0 · 점프 스매시는 공중이라 제외) */
      const wt = this.swingState.type;
      const wtW = wt === 'smash' && !this.swingState.backhand ? 1.0
        : (wt === 'clear' || wt === 'drop' || wt === 'crossDrop' || wt === 'jumpCut' || wt === 'jumpDrop') ? 0.55 : 0;
      if (wtW > 0) {
        const pw2 = Math.min(1, this.swingState.t / this.swingState.dur);
        wtLoad = wtW * (pw2 < 0.30 ? _e0c01(pw2 / 0.30) : (pw2 < 0.36 ? 1 : Math.max(0, 1 - _e0c01((pw2 - 0.36) / 0.14))));
        wtPush = wtW * (pw2 < 0.38 ? 0 : (pw2 < 0.62 ? _e0c01((pw2 - 0.38) / 0.24) : (pw2 < 0.80 ? 1 : Math.max(0, 1 - _e0c01((pw2 - 0.80) / 0.20)))));
      }
    }
    this._wtLoad = wtLoad; this._wtPush = wtPush;
    /* v1.28.83 — 샷별 몸통 프로필 포락선(로드 → 임팩트 전경 → 팔로우) */
    let swVar = null;
    if (this.swingState && !this.swingState.fake) {
      const stY = this.swingState;
      const keyY = stY.type;
      const P = SW_VAR[keyY];
      if (P) {
        const pY = Math.max(0, Math.min(1, stY.t / stY.dur));
        const eY = _e0c01;
        const lK = pY < 0.30 ? eY(pY / 0.30) : (pY < 0.36 ? 1 : Math.max(0, 1 - eY((pY - 0.36) / 0.14)));
        const pK = pY < 0.38 ? 0 : (pY < 0.62 ? eY((pY - 0.38) / 0.24) : (pY < 0.80 ? 1 : Math.max(0, 1 - eY((pY - 0.80) / 0.20))));
        const fK = pY < 0.62 ? 0 : (pY < 0.84 ? eY((pY - 0.62) / 0.22) : Math.max(0, 1 - eY((pY - 0.84) / 0.16)));
        swVar = { key: keyY, load: lK, push: pK, follow: fK,
          dip: P.crouch * lK + P.dip * pK,
          crunch: P.crunch * pK + P.follow * fK - P.arch * lK,
          /* v1.29.24 — 드라이브 몸통 전경 연동: 로드에서 살짝 젖히고(arch) 임팩트에서 배를
           *  당기며 전진(crunch) → 팔로우스루에서 더 숙여 공을 따라 보냅니다. */
          spine: (P.spine || 0) * pK + (P.spineFollow || 0) * fK - (P.spineArch || 0) * lK,
          twist: P.twist, backhand: !!stY.backhand };
      }
    }
    this._swVar = swVar;
    /* v1.28.76 — 스윙 종료 감지 → 착지 복원 settle 트리거 */
    if (this._swPrev && !this.swingState && this._swPrev !== 'fake') {
      const pt = this._swPrev;
      if (pt === 'smash' || pt === 'clear' || pt === 'drop' || pt === 'jumpSmash' || pt === 'jumpCut' || pt === 'serveLong') this._swRec = 1;
    }
    this._swPrev = this.swingState ? (this.swingState.fake ? 'fake' : this.swingState.type) : null;
    /* v1.28.5 — 하이클리어: 임팩트(0.62) 이후 오른발(라켓발)에서 왼발(앞발)로 체중이
     *  실리며 몸이 앞으로 한 걸음 따라 들어갑니다(0.56~0.80 상승, 0.80~1.0 복귀). */
    let wFollow = 0;
    if (this.swingState && this.swingState.type === 'clear' && !this.swingState.fake) {
      const pwf = Math.min(1, this.swingState.t / this.swingState.dur);
      const aF = Math.max(0, Math.min(1, (pwf - 0.56) / 0.14));
      const bF = Math.max(0, Math.min(1, (pwf - 0.80) / 0.20));
      wFollow = Math.sin(aF * Math.PI * 0.5) * (1 - bF);
    }

    /* ---------------- v1.16 스매시 가위차기(scissor kick) 타임라인
     *  실제 스매시 풋워크: 오른발이 뒤(로딩) → 작은 점프와 함께 두 다리가 가위처럼
     *  바뀌어 오른발이 앞으로 착지하고 왼발은 뒤로 빠집니다. 착지의 앞뒤 충격을
     *  그대로 실어야 다음 스텝(블록 대비 전진)으로 이어집니다. */
    let scSig = 0, scAmp = 0, scHop = 0, scDip = 0, scCross = 0, scEcho = 0;
    if (this.scT >= 0) {
      this.scT += dt;
      const k = this.scT / Math.max(0.2, this.scDur);
      const e2 = _e0a;
      /* v1.26.2 — 가위차기 타임라인을 스윙 4단계에 맞춰 앞당겼습니다.
       *  v1.26.1은 교차가 임팩트(0.40) 뒤인 0.40~0.72에서 일어나, 공을 때린 뒤에야
       *  다리가 바뀌었습니다(사용자: "스매시 때릴때 발이 반대로 바뀌고").
       *  이제 테이크백·라켓 드롭(0~0.30) 동안 오른발(라켓 쪽) 뒤 → 가속 구간(0.30~0.40)에서
       *  두 다리가 허공에서 교차 → 임팩트 직후(0.40~0.66) 오른발 앞 착지로 이어집니다. */
      if (k < 0.34) {
        // 로딩 — 오른발(라켓 쪽) 뒤, 왼발 앞, 체중은 뒤로
        /* v1.28.22 — 가위차기 로딩 가중치를 smoothstep 으로(0.16→0.24): 스윙 첫 프레임에
         *  고관절이 16.6°/f 로 튀던 것을 부드럽게 이어 올립니다. */
        scSig = 1; scAmp = e2(Math.min(1, k / 0.24));
      } else if (k < 0.38) {
        // 테이크백 유지 — 라켓 드롭 동안 체중이 뒤에 남습니다
        scSig = 1; scAmp = 1;
      } else if (k < 0.50) {
        // 교차 — 가속과 함께 오른발이 앞으로, 왼발이 뒤로 (임팩트 전에 완료)
        const t = (k - 0.38) / 0.12;
        scSig = 1 - 2 * e2(t); scAmp = 1;
        scHop = Math.sin(t * Math.PI) * 0.028;
        scCross = Math.sin(t * Math.PI);
      } else if (k < 0.84) {
        // 착지 — 오른발 앞 착지, 왼발은 뒤에서 끌리며 균형
        const t = (k - 0.50) / 0.34;
        scSig = -1; scAmp = 1;
        scDip = Math.sin(Math.min(1, t / 0.4) * Math.PI * 0.5) * Math.max(0, 1 - Math.max(0, t - 0.6) / 0.4);
      } else {
        /* v1.28.36 — 가위차기 착지 자세(오른발 앞·왼발 뒤)를 스윙이 끝난 뒤에도 유지합니다.
         *  v1.28.36는 k=0.84에서 바로 준비자세로 되돌려 임팩트 0.1초 뒤 발바꿈이 지워졌습니다
         *  (사용자: "발바뀌는 스매시로"). 이제 · 점프 스매시는 공중에 있는 동안 유지 → 착지 후
         *  0.1초 더 버티고 · 서서 치는 스매시도 스윙 종료 뒤 0.1초까지 착지 스탠스를 유지한 다음
         *  k 1.22~1.77(약 0.28초)에 걸쳐 준비자세로 부드럽게 풀립니다. */
        if (this.scKick >= 0.7) {
          if (airK > 0.18) {
            scSig = -1; scAmp = 1; this._scLd = -1;
            if (k > 2.4) this.scT = -1;
          } else if (this._scWasAir) {
            /* v1.29.24 — 점프 스매시 착지 직후 0.10초 '교차 잔향': 착지 자세로 받아낸 뒤
             *  다리를 한 번 가볍게 교차 쪽으로 스치듯 되돌아왔다가(scEcho 0→1→0),
             *  그다음 0.34초에 걸쳐 준비 자세로 풀립니다(착지 → 준비 자세 전환을 끊김 없이).
             *  airK 0.05~0.18(아직 발이 코트 위 0~10cm)에서는 착지 자세를 그대로 버팀니다. */
            if (airK > 0.05) {
              scSig = -1; scAmp = 1;
            } else {
            if (this._scLd == null || this._scLd < 0) this._scLd = this.scT;
            const lt = this.scT - this._scLd;
            const ECHO = 0.10;
            if (lt < ECHO) {
              const e = Math.sin((lt / ECHO) * Math.PI);
              scSig = -1 + 0.05 * e;
              scAmp = 1;
              scEcho = e;
            } else {
              const t = Math.max(0, Math.min(1, (lt - ECHO) / 0.34));
              const e3 = e2(t);
              scSig = -(1 - e3); scAmp = 1 - e3;
            }
            if (lt > ECHO + 0.36) this.scT = -1;
            }
          } else {
            /* v1.29.24 — 스매시 착지 자세 풀림 창을 0.55→0.66(끝 k 1.88)으로 늘리고 종료를 k 1.94 로:
             *  뒷발(R) 관절 스무딩이 준비 자세로 다 풀리는 프레임(k 1.80 부근)까지 릴리스 홉이
             *  발을 2~5cm 띄워 두어 착지 직후 3.36cm/f 뒷발 미끄러짐을 없앱니다. */
            const t = Math.max(0, Math.min(1, (k - 1.22) / 0.66));
            const e3 = e2(t);
            scSig = -(1 - e3); scAmp = 1 - e3;
            if (k > 1.94) this.scT = -1;
          }
        } else {
          const t = Math.min(1, (k - 0.84) / 0.16);
          scSig = -(1 - e2(t)); scAmp = 1 - e2(t);
          if (k > 1.8) this.scT = -1;
        }
      }
    }
    const scW = Math.min(1, scAmp * this.scKick);
    const scTl = Math.max(0, Math.min(1, (1 - scSig) / 2));   // 0 로딩 · 1 착지
    this._scTl = scTl; this._scW = scW; this._scHop = 0; this._scHopLoad = 0; this._relHop = 0;

    // ---- 다리 기본값(준비자세) ----
    let hipL = -a0, hipR = -a0;                 // 음수 = 허벅지 앞으로
    let kneeL = a0 + b0, kneeR = a0 + b0;       // 양수 = 무릎 굽힘
    let spreadL = 0.20 + 0.12 * readyK * (1 - defK) + 0.34 * defK + 0.06 * frontK, spreadR = -0.20 - 0.12 * readyK * (1 - defK) - 0.34 * defK - 0.06 * frontK;   // 낮고 넓은 와이드 스탠스 (v1.10 — 한 뼘 더 넓게, v1.17 수비는 더 넓게)
    if (lt && lt.spread != null) { spreadL += (lt.spread) * defK; spreadR -= (lt.spread) * defK; }
    let ankYL = -0.16 * defK, ankYR = 0.16 * defK;   // v1.16 발끝 방향 · v1.17 수비는 발끝을 살짝 바깥으로

    /* v1.17 — 서 있을 때(준비·수비)는 보폭/발 들기 위상을 멈춥니다.
     *  예전에는 가만히 있어도 보폭 위상이 돌아 한쪽 무릎이 19°, 발이 3cm씩
     *  들려 수비 자세가 비대칭으로 보였습니다(실제 선수는 양발을 붙이고 기다립니다). */
    /* v1.21 — 보폭 위상 게이트(gaitK) 수식을 바로잡았습니다.
     *  v1.20은 `1 - min(1, speed/0.9)`로 뒤집혀 있어 달릴 때(speed ≥ 0.9) 오히려
     *  gaitK가 0이 되었고, 정상 주행의 보폭·무릎 들기·발 들기가 전부 사라져
     *  다리가 굳은 채 미끄러졌습니다(플레이어·AI 공통).
     *  이제 서 있을 때 0, 움직이면 속도에 비례해 켜지고, 한 걸음 애니메이션이
     *  도는 동안에는 25%만 남겨 두 걸음이 겹치지 않게 합니다. */
    const moveK = Math.max(0, Math.min(1, (speed - 0.06) / 0.62));
    const gaitK = moveK * (1 - 0.75 * footAct);
    // ---- 보폭 ----
    //  v1.14 — 앞뒤 이동이 아니면 보폭을 거의 쓰지 않습니다(옆 이동은 사이드 셔플로)
    const gaitAmp = (1 - 0.55 * backK) * (0.16 + 0.84 * fbK);
    const stride = (0.17 + 0.40 * runK) * gaitAmp;
    const lateral = (0.08 + 0.26 * runK) * lrK;
    hipL += sw * stride * gaitK;
    hipR -= sw * stride * gaitK;
    kneeL += swingL * (0.34 + 0.62 * runK) * gaitK;
    kneeR += swingR * (0.34 + 0.62 * runK) * gaitK;
    /* v1.21 — 발 들림을 낮췄습니다(0.028~0.113 → 0.010~0.040m).
     *  실제 선수는 중심을 낮게 유지한 채 발이 코트를 스치듯 옮깁니다. */
    let liftL = swingL * (0.010 + 0.030 * runK) * gaitK;
    let liftR = swingR * (0.010 + 0.030 * runK) * gaitK;

    /* v1.21 — 한 걸음 애니메이션(foot.kind)이 켜져 있으면 연속 사이드 셔플은 쉽니다.
     *  (v1.20은 두 블록이 같은 다리의 hip·knee·spread·발끝을 동시에 덮어써
     *   다리가 겹쳐 흔들렸습니다) */
    if (lrK > 0.25 && footAct < 0.15) {
      // ---- 사이드 셔플(게걸음) ----
      //  실제 배드민턴처럼 발이 교차하지 않습니다: 진행 방향 발이 먼저 열리고,
      //  반대 발이 반 박자 늦게 따라붙습니니다. 무릎은 낮게 유지합니다.
      const leadR = side > 0;                          // 몸 기준 오른쪽(+z 회전)으로 이동
      const ph = this.gait * 0.5;
      const outA = Math.max(0, Math.sin(ph));         // 진행 방향 발이 열리는 반주기
      const inA = Math.max(0, Math.sin(ph + Math.PI * 0.5));
      // v1.16 — 넓게 나가는 순간에는 옆 런지처럼 무릎을 더 앉기고, 뒤에 남는 발은
      //  발끝을 바깥으로 돌려 끌립니다(발목이 안쪽으로 꺾이지 않게).
      ankYL = leadR ? -0.08 * lateral : -0.30 * lateral;
      ankYR = leadR ? 0.30 * lateral : 0.08 * lateral;
      hipL = hipL * 0.55 - a0 * 0.42;
      hipR = hipR * 0.55 - a0 * 0.42;
      const open = 0.10 + lateral * 1.15;
      const follow = 0.04 + lateral * 0.55;
      if (leadR) {
        spreadR -= (open * (0.35 + 0.65 * outA));
        spreadL += (follow * (0.35 + 0.65 * inA));
        liftR += outA * 0.016 + inA * 0.005;
        kneeR += outA * 0.10 + inA * 0.05;
        kneeL += inA * 0.07;
      } else {
        spreadL += (open * (0.35 + 0.65 * outA));
        spreadR -= (follow * (0.35 + 0.65 * inA));
        liftL += outA * 0.016 + inA * 0.005;
        kneeL += outA * 0.10 + inA * 0.05;
        kneeR += inA * 0.07;
      }
      // 셔플은 체중이 낮게 깔립니다
      kneeL += 0.09 * lrK; kneeR += 0.09 * lrK;
    }

    // ---- 슬라이딩(사이드 런지): 나가는 쪽 다리를 옆으로 깊게 굽히고 반대 다리는
    //  옆으로 뻗어 안쪽·발등이 코트를 스치며 끌리는 자세 (v1.18 재설계)
    //  실제 경기: 골반이 크게 내려가고, 앞(나가는 쪽) 무릎은 발끝 방향을 지키며,
    //  뒤쪽 다리는 무릎을 약간 굽힌 채 발끝이 바깥으로 끌립니다.
    let slideArm = 0;        // 라켓 팔이 뻗는 방향(+1 라켓 쪽 / -1 반대)
    if (sd > 0.01) {
      const leadL = (s.slideLead != null ? s.slideLead : -1) <= 0;   // true면 라켓 쪽(왼쪽 legL)이 나감
      const t = sd;
      // 나가는 쪽 다리 — 옆으로 깊게 벗고 무릎을 굽혀 앉습니다(실측: 발이 코트에 닿는 각)
      /* v1.19 — 실제 사이드 런지는 '나가는 다리에 몸이 앉는' 자세입니다.
       *  v1.18은 두 다리가 거의 편 채 옆으로 벌어져 옆차기처럼 보였습니다. */
      /* v1.20 — 끌리는 발 접지: 골반을 0.55 → 0.44m 로 낮추고 나가는 무릎을 더 접어
       *  (옆으로 뻗은 다리의 수직 신장이 모자라 발이 0.25m 떠 있던 문제) 두 발이 모두
       *  코트에 닿게 했습니다. 실측 lead 0.077m · trail 0.105m (2026-12-10). */
      const leadHip = -1.30;
      const leadKnee = 2.50;
      const leadSpread = 0.40;
      // 끌리는 쪽 다리 — 길게 뻗어 안쪽·발등이 코트를 스치고 발끝이 바깥으로
      const trailHip = 0.02;
      const trailKnee = 0.05;
      const trailSpread = 1.10;
      if (leadL) {
        hipL = hipL * (1 - t) + leadHip * t; kneeL = kneeL * (1 - t) + leadKnee * t;
        spreadL = spreadL * (1 - t) + leadSpread * t;
        hipR = hipR * (1 - t) + trailHip * t; kneeR = kneeR * (1 - t) + trailKnee * t;
        spreadR = spreadR * (1 - t) + (-trailSpread) * t;
      } else {
        hipR = hipR * (1 - t) + leadHip * t; kneeR = kneeR * (1 - t) + leadKnee * t;
        spreadR = spreadR * (1 - t) + (-leadSpread) * t;
        hipL = hipL * (1 - t) + trailHip * t; kneeL = kneeL * (1 - t) + trailKnee * t;
        spreadL = spreadL * (1 - t) + trailSpread * t;
      }
      liftR = liftR * (1 - t) * 0.35;
      liftL = liftL * (1 - t) * 0.35;
      // 나가는 발은 바닥에 평평히, 끌리는 발은 발끝을 바깥으로 돌려 옆면이 끌립니다
      ankYL = ankYL * (1 - t) + (leadL ? -0.22 : 0.62) * t;
      ankYR = ankYR * (1 - t) + (leadL ? 0.62 : 0.22) * t;
      slideArm = leadL ? 1 : -1;
    }

    // ---- 런지: 라켓 쪽 발을 앞으로 내딛고 반대 발은 뒤로 뻗습니다 ----
    if (lg > 0.01) {
      // v1.14 — 앞발(라켓 쪽)은 길게 뻗고 무릎을 낮추며, 뒷발은 발끝으로 뒤를 짚어
      //  몸을 지탱합니다(실제 런지). 다음 리커버리 스텝과 이어지도록 깊이를 조금 키웠습니다.
      // v1.16 — 앞발(오른발)은 발끝을 셔틀 쪽으로 두고 무릎을 깊게 굽히며,
      //  뒷발(왼발)은 뒤에서 발끝으로 짚고 뒤꿈치가 뜹니다. 골반도 앞발 쪽으로 실립니다.
      /* v1.25 — 실제 선수 런지를 더 또렷하게: 앞 무릎을 발끝 위로 더 깊게 굽히고
       *  (1.10 → 1.26) 뒷다리는 무릎을 펴 길게 뻗어 발끝·발등이 코트를 끕니다.
       *  골반은 앞발 쪽으로 더 싫리고, 앞뒤 발 간격도 벌려 대기 자세와 구분됩니다. */
      hipL = hipL * (1 - lg) + (-0.86) * lg;
      kneeL = kneeL * (1 - lg) + 1.26 * lg;
      hipR = hipR * (1 - lg) + 0.72 * lg;
      kneeR = kneeR * (1 - lg) + 0.26 * lg;
      spreadL = spreadL * (1 - lg) + 0.16 * lg;
      spreadR = spreadR * (1 - lg) + (-0.16) * lg;
      liftR = liftR * (1 - lg);        // 뒷발은 들어올리지 않고 발끝으로 짚기
      liftL = liftL * (1 - lg);
      ankYL = -0.08 * lg;              // 앞발은 정면(셔틀 쪽)
      ankYR = 0.62 * lg;               // 뒷발은 바깥으로 돌려 끌림
      /* v1.29.27 — 🦶 전위 코너 런지: 앞발(라켓발) 발끝을 셔틀 쪽으로 열어(포핸드 -x / 백핸드 +x)
       *  뒤꿈치→발끝 롤(_heelRoll) 위에 토(out)을 얹고 상체를 세워 중심을 잡습니다. */
      const cfL = Math.abs(cfK) * lg;
      if (cfL > 0.005) {
        const cs = cfK < 0 ? -1 : 1;
        ankYL += cs * 0.22 * cfL;
      }
      this.hipsX = -0.12 * lg;         // 골반이 앞발 쪽으로 (월드 -x = 라켓 쪽)
      /* v1.18 — 네트 앞 런지: 앞(라켓 쪽) 무릎을 발끝 위에 세우고, 뒷다리는
       *  길게 펴 뒤꿈치가 들립니다(실제 넷 런지). 상체는 앞발 위에 머물고
       *  라켓은 네트 테이프 높이로 나갑니다. */
      if (frontK > 0.02) {
        /* v1.19 — 네트 런지는 앞발이 골반보다 앞으로 나가고, 앞 무릎이 발끝 위에
         *  옵니다(예전 -0.52/0.92는 무릎이 뒤로 접혀 발이 골반 밑에 머물렀습니다). */
        const fw = Math.min(1, frontK);
        hipL = hipL * (1 - fw) + (-1.02) * fw;
        kneeL = kneeL * (1 - fw) + 0.86 * fw;
        hipR = hipR * (1 - fw) + 0.78 * fw;
        kneeR = kneeR * (1 - fw) + 0.18 * fw;
        liftL *= (1 - 0.5 * fw);
      }
    } else if (!(sideDef > 0.01)) {
      this.hipsX *= 1 - Math.min(1, 9 * dt);
    }
    /* v1.28.52 — 사이드 수비: 골반이 나가는 쪽으로 실립니다(사이드 런지).
     *  달리며 옆으로 샤세하는 중에는 골반이동을 접습니다(발이 몸과 함께 미끄러지지 않게). */
    if (sideDef > 0.01) {
      const sdSig = (s.sideDefDir || 0) >= 0 ? 1 : -1;
      this.hipsX = -0.12 * (lg > 0.01 ? lg : 0) - sdSig * 0.30 * sideDef * (1 - Math.min(1, Math.max(0, speed - 0.35) / 2.2));   // v1.28.57 — 0.36→0.30(뒷다리 무릎이 풀리지 않게)
    }
    /* v1.29.27 — 🦶 방향성 스플릿: 타구 쪽으로 골반 체중을 먼저 싣습니다(첫 발 방향을 만듬) */
    if (sp > 0.02) this.hipsX += 0.05 * spLean;

    // ---- 실제 스텝: 사이드 스텝 · 크로스 스텝 · 리커버리 발걸음 ----
    //  (foot 은 위에서 읽었습니다 — v1.21)
    let stepDrop = 0;      // v1.21 — 이번 걸음에서 짧은 다리를 코트에 붙이는 정도
    // 사이드 스텝이 끝나면 옆 런지 자세도 함께 폴립니다
    if (!(foot && foot.kind === 'side')) this.sideK *= 1 - Math.min(1, 7 * dt);
    // v1.16 — 슬라이딩 중에는 보폭 자세가 슬라이딩 다리를 덮어쓰지 않게 합니다
    //  (다리가 갑자기 펴지면 발이 코트 아래로 묻힙니다)
    if (foot && foot.kind !== 'idle' && sd < 0.45) {
      const ph = Math.min(1, foot.phase || 0);
      const arc = Math.sin(ph * Math.PI);            // 발을 들었다 내려놓는 호
      const land2 = Math.max(0, 1 - Math.abs(ph - 0.68) / 0.32);   // 딛는 순간
      if (foot.kind === 'side' && Math.abs(foot.dx) > 0.15) {
        /* v1.21 — 사이드 샤세(게걸음): 발이 교차하지 않고, 진행 방향 발이 먼저 열리고
         *  반대 발이 반 박자 늦게 따라붙습니다. 스탠스 폭과 골반 높이를 유지한 채
         *  두 발만 번갈아 살짝 들어 옮겨, 미끄러지는 달리기가 아니라 '스텝'으로 보입니다.
         *  (v1.20은 한 걸음마다 스탠스를 0.45rad 씩 열었다 닫아 골반이 오르내리고
         *   짧아진 쪽 발이 10~15cm 떠 깡총거리는 것처럼 보였습니다) */
        const d = Math.sign(foot.dx) || 1;
        const leadL = d > 0 ? 1 : 0;                 // 진행 방향 쪽 발이 먼저 열립니다
        this.sideDir = d;
        this.sideK += ((0.35 + 0.45 * arc) - this.sideK) * (1 - Math.exp(-14 * dt));
        hipL = hipL * 0.40 - a0 * 0.60;
        hipR = hipR * 0.40 - a0 * 0.60;
        // 열린 스탠스 유지 — 폭이 거의 고정되어 골반이 들썩이지 않습니다
        spreadL = 0.20 + (leadL ? 0.15 : 0.05);
        spreadR = -0.20 - (leadL ? 0.05 : 0.15);
        // 나가는 발은 살짝 들었다 놓고, 따라오는 발은 뒤꿈치만 스치듯
        if (leadL) {
          liftL += 0.010 * arc; kneeL += 0.04 + 0.03 * arc;
          kneeR += 0.08 * arc; liftR += 0.005 * arc;
        } else {
          liftR += 0.010 * arc; kneeR += 0.04 + 0.03 * arc;
          kneeL += 0.08 * arc; liftL += 0.005 * arc;
        }
        // 무겕은 항상 발끝 방향 — 나가는 발은 셔틀 쪽, 남는 발은 바깥
        ankYL = leadL ? -0.30 : -0.06;
        ankYR = leadL ? 0.06 : 0.30;
        hipL += (leadL ? 0.10 : -0.10) * arc;
        hipR += (leadL ? -0.10 : 0.10) * arc;
        stepDrop = 0.7;
      } else if (foot.kind === 'back') {
        /* v1.21 — 뒤로 물러서는 크로스(백) 스텝. 몸은 네트를 본 채 골반만 열고,
         *  뒤로 가는 다리는 무릎을 펴며 '뻗어' 발이 코트를 밀고 나갑니다.
         *  (v1.20은 무릎을 접어 발뒤꿈치가 24cm 떠 깡총 뛰는 것처럼 보였습니다) */
        hipR = hipR * 0.30 + 0.34 * arc;
        hipL = hipL * 0.50 - 0.20 * arc;
        spreadR = -0.20 - 0.08 * arc;
        spreadL = 0.20 + 0.05 * arc;
        kneeR = kneeR * (1 - arc) + 0.66 * arc;
        kneeL += 0.06 * arc;
        liftR += 0.010 * arc;
        stepDrop = 0.6;
      } else if (foot.kind === 'recover' && foot.back) {
        /* v1.29.27 — 🦶 전위 코너 런지 후 '역순 백스텝 복귀': 몸은 네트를 본 채 뒷다리(비라켓발)로 밀고
         *  물러섭니다(백 스텝) — 뒤꿈치 들고 발끝으로 밀며, 착지 발끝은 살짝 열어 중심 안정. */
        hipR = hipR * 0.30 + 0.34 * arc;
        hipL = hipL * 0.50 - 0.20 * arc;
        spreadR = -0.20 - 0.08 * arc;
        spreadL = 0.20 + 0.05 * arc;
        kneeR = kneeR * (1 - arc) + 0.66 * arc;
        kneeL += 0.06 * arc;
        liftR += 0.010 * arc;
        ankYR = ankYR * (1 - arc) + 0.22 * arc;
        ankYL = ankYL * (1 - arc) + (-0.16) * arc;
        stepDrop = 0.6;
      } else if (foot.kind === 'chase' || foot.kind === 'recover') {
        /* v1.21 — 한 걸음 = 보폭 '반 주기'이고, 걸음마다 앞으로 나가는 다리가
         *  번갈아 바뀝니다(foot.alt). v1.20은 한 걸음 안에서 두 다리가 한 번씩
         *  앞뒤로 다녀(2π) 걸음마다 다리 각도가 튀어 '깡총'처럼 보였습니다. */
        const a2 = (foot.alt || 0) % 2 ? 1 : -1;
        const c2 = Math.cos(ph * Math.PI);          // 1 → -1 (걸음 시작 → 끝)
        const s2 = Math.sin(ph * Math.PI);          // 들었다 놓는 호
        const amp = foot.kind === 'recover' ? 0.13 : 0.17;
        hipL = hipL * 0.62 + amp * a2 * c2;
        hipR = hipR * 0.62 - amp * a2 * c2;
        if (a2 > 0) {
          kneeL += s2 * 0.15; liftL += s2 * 0.012;
          kneeR += s2 * 0.04;
        } else {
          kneeR += s2 * 0.15; liftR += s2 * 0.012;
          kneeL += s2 * 0.04;
        }
        stepDrop = 0.5;
      } else if (foot.kind === 'lunge') {
        hipL = -0.62 - 0.28 * arc;
        kneeL = 0.46 + 0.5 * arc;
        hipR = 0.44 + 0.16 * arc;
        kneeR = 0.16 + 0.14 * arc;
        spreadL = 0.17; spreadR = -0.20;
        liftL = Math.max(0, 0.3 - ph) * 0.022;
      } else if (foot.kind === 'pivot') {
        // 급방향 전환 — 안쪽 발이 땅을 박고 바깥 발이 짧게 열리며 몸이 돌아섭니다
        const d = Math.sign(foot.dx) || 1;
        const lead = d > 0 ? 'L' : 'R';
        hipL = hipL * 0.40 - a0 * 0.60;
        hipR = hipR * 0.40 - a0 * 0.60;
        kneeL += 0.22 * arc; kneeR += 0.22 * arc;
        spreadL = 0.20 + 0.06 * arc; spreadR = -0.20 - 0.06 * arc;
        liftL += (lead === 'L' ? 0.020 : 0.007) * arc;
        liftR += (lead === 'R' ? 0.020 : 0.007) * arc;
      }
    }

    /* ---------------- v1.28.52 사이드 수비 다리(포즈 경로 — IK 가 꺼진 순간) ----------------
     *  실제 사이드 수비(코칭 영상): 나가는 쪽 다리는 옆으로 크게 벌려 무릎을 깊게 굽히고
     *  (무릎 약 1.5rad), 반대쪽 다리는 옆으로 길게 뻗어 무릎을 거의 펴 받칩니다.
     *  골반은 나가는 쪽으로 실리고(별도 hipsX), 상체는 앞으로 숙입니다. */
    if (sideDef > 0.01) {
      /* v1.29.27 — 풀 리치 사이드 수비 런지(사진 3 · 포핸드 기준 / 백핸드 X축 미러)
       *  · 바깥쪽 앞발(lead): 무릎 89°(1.55rad) 깊은 굽힘 · 옆벌림 0.84 · 발끝은 셔틀 쪽
       *  · 안쪽 뒷발(trail): 무릎 거의 0(0.06rad) 완전 신전 · 옆벌림 1.13 → 발 안쪽 엣지로 지지
       *  · 두 다리 신장이 같아(ext ≈ 0.42) 골반이 ~0.50m 로 낮게 깔리며 바닥 관통 0 */
      const w = Math.min(1, sideDef);
      const d = sDir >= 0 ? 1 : -1;            // +1 라켓 쪽(포핸드)
      const leadL = d > 0;                      // legL 이 라켓 쪽 다리
      hipL += ((leadL ? -1.05 : -0.28) - hipL) * w; kneeL += ((leadL ? 1.55 : 0.06) - kneeL) * w;
      spreadL += ((leadL ? 0.84 : 1.13) - spreadL) * w;
      hipR += ((leadL ? -0.28 : -1.05) - hipR) * w; kneeR += ((leadL ? 0.06 : 1.55) - kneeR) * w;
      spreadR += ((leadL ? -1.13 : -0.84) - spreadR) * w;
      ankYL += ((leadL ? -0.14 : 0.42) - ankYL) * w; ankYR += ((leadL ? 0.42 : -0.14) - ankYR) * w;
    }

    /* v1.25.1 — 백핸드 숏서브 스탠스: 라켓 발(legL)을 살짝 앞에(무릎 0.44),
     *  비라켓 발(legR)은 뒤에 두고 뒤꿈치를 살짝 세웁니다. 실제 백핸드 서브는
     *  라켓 쪽 어깨·발이 네트를 향해 서고 체중은 앞발에 실립니다.
     *  (v1.25까지는 포핸드 서브처럼 비라켓 발이 앞이었습니다) */
    if (serveK > 0.01) {
      const w = Math.min(1, serveK);
      hipL = hipL * (1 - w) + (-0.32) * w; kneeL = kneeL * (1 - w) + 0.44 * w;   // 앞(라켓)발
      hipR = hipR * (1 - w) + (0.18) * w; kneeR = kneeR * (1 - w) + 0.26 * w;    // 뒤(비라켓)발
      spreadL = spreadL * (1 - w) + (-0.06) * w; spreadR = spreadR * (1 - w) + 0.12 * w;
      liftL = liftL * (1 - w); liftR = liftR * (1 - w);
      ankYL = ankYL * (1 - w) + (0.05) * w;    // 앞발은 네트 쪽
      ankYR = ankYR * (1 - w) + (-0.28) * w;   // 뒷발은 바깥으로
    }
    /* v1.25 — 서브 리시브 기본 자세. 비라켓 발(legR)을 앞에, 라켓 발(legL)을 뒤에 두고
     *  무릎을 낮게 앉혀 앞발에 체중을 싣습니다(뒷발 뒤꿈치는 살짝 뜨고). */
    if (recvK > 0.01) {
      const w = Math.min(1, recvK);
      hipR = hipR * (1 - w) + (-0.52) * w; kneeR = kneeR * (1 - w) + 0.66 * w;
      hipL = hipL * (1 - w) + (0.34) * w; kneeL = kneeL * (1 - w) + 0.46 * w;
      spreadL = spreadL * (1 - w) + 0.22 * w; spreadR = spreadR * (1 - w) + (-0.19) * w;
      liftL = liftL * (1 - w); liftR = liftR * (1 - w);
      ankYL = ankYL * (1 - w) + (-0.26) * w;   // 뒤(라켓)발은 바깥으로
      ankYR = ankYR * (1 - w) + (0.05) * w;    // 앞발은 네트 쪽
    }
    // ---- 스윙 체중 이동: 앞발(라켓 반대발)을 디디고 뒷발을 끌며 몸이 네트 쪽으로 ----
    if (wShift !== 0) {
      hipR += -0.30 * wFwd + 0.10 * wBack;
      kneeR += 0.14 * wFwd;
      hipL += 0.20 * wFwd - 0.10 * wBack;
      kneeL += 0.04 * wFwd;
      liftR = liftR * (1 - 0.85 * wFwd);
    }
    /* v1.28.62 — 스탠딩 스매시 체중 이동: ① 로딩에 뒷발(legL) 무릎에 체중을 싣고
     *  앞발(legR)은 가볍게 고관절을 접어 체중을 기다립니다 → ② 뒷발을 밀어내며(신전)
     *  골반이 앞으로 나가고 앞발이 무게를 받습니다. */
    if (wtLoad > 0.01) {
      hipL += 0.10 * wtLoad; kneeL += 0.14 * wtLoad;
      hipR += -0.05 * wtLoad; kneeR += 0.05 * wtLoad;
    }
    if (wtPush > 0.01) {
      hipL += -0.10 * wtPush; kneeL += -0.12 * wtPush;
      hipR += 0.08 * wtPush; kneeR += 0.08 * wtPush;
    }
    /* v1.28.5 — 하이클리어 임팩트 후 체중 전방 이동(오른발→왼발): 앞발(왼발, legR)에
     *  무게가 실리며 무릎이 받아 주고, 오른발(legL)은 뒤꿈치가 들려 따라 들어옵니다. */
    if (wFollow > 0.01) {
      hipR += -0.12 * wFollow;
      kneeR += 0.10 * wFollow;
      hipL += 0.06 * wFollow;
      kneeL += 0.05 * wFollow;
    }

    // ---- v1.16 가위차기 다리 목표 ----
    /* v1.26.1 — 점프 스매시는 '공중에서 다리가 실제로 바뀌는' 가위차기로.
     *  v1.26까지는 아래 가위차기 목표를 점프 스매시 폼(jSw) 블록이 다시 덮어써서
     *  공중에서 다리가 교차하지 않고 오그라든 모양(hipL +0.62 · hipR -1.18)이 됐습니다.
     *  이제 공중(airK)에서는 가위차기 값을 크게 잡아 오른발(레그L)이 앞으로,
     *  왼발(레그R)이 뒤로 확실히 넘어가고, jSw 폼은 그 위에 얹기만 합니다. */
    const jType = this.swingState && (this.swingState.type === 'jumpSmash' || this.swingState.type === 'jumpCut');
    const airSc = jType ? Math.max(0, Math.min(1, (airK - 0.10) / 0.45)) : 0;
    if (scW > 0.002) {
      const w = scW;
      /* 바닥 스매시(기존 v1.16 감각 유지): 오른다리(라켓 쪽) 로딩 +0.52(뒤) → 착지 -0.85(앞) */
      /* v1.28.24 — 로드(scTl 0)에서 뒷다리(라켓 쪽) 무릎을 굽혀 체중을 싣고 앞다리도 살짝 굽힌
       *  반측면 스탠스(예전엔 앞다리 무릎이 거의 펴져 있었습니다). */
      /* v1.28.36 — 실제 가위차기(발바뀜) 관절값(실제 프로 영상·운동역학 문헌 기준):
       *  · 로딩(scTl 0): 오른다리(라켓)를 뒤로 빼 무릎을 굽혀 뒤꿈치를 엉덩이 쪽으로(hip +0.50 · knee 1.02),
       *    왼다리는 앞으로 들어올려 무릎 굽힘(hip -0.70 · knee 1.10) — 두 다리 모두 굽혀 '뻣뻣한 가위' 제거.
       *  · 착지(scTl 1): 오른다리가 앞으로(hip -0.80 · knee 1.04, 무릎 굽혀 충격 흡수),
       *    왼다리는 뒤로 빠져 무릎 굽고 뒤꿈치가 들림(hip +0.42 · knee 0.88).
       *  · 측면 벌림을 줄여(0.12/0.14) 두 다리가 진행 방향(앞뒤)으로 교차해 보이게 합니다. */
      /* v1.29.24 — 지면 오버헤드(스매시·클리어) 가위차기 실루엣 보강:
       *  · 로딩: 라켓 쪽 다리(legL)를 뒤로 차올리며 무릎을 더 접고(hip +0.50→+0.58 · knee 1.02→1.18,
       *    뒤꿈치 차올림 heelL), 앞다리(legR) 무릎을 더 높이 끌어올립니다(−0.70→−0.80 · 1.10→1.22).
       *  · 착지: 앞에 내려앉는 legL 무릎을 조금 더 굽혀 받고(1.04→1.10), 뒷다리 legR 은 0.72 로 뒤로 빠짐. */
      let tHipL = 0.58 - 1.38 * scTl, tKneeL = 1.18 - 0.08 * scTl;
      let tHipR = -0.80 + 1.10 * scTl, tKneeR = 1.27 - 0.50 * scTl;   // v1.29.24 — 로드 앞무릎 1.22→1.27(스텝 홉의 골반 상승만큼 IK 블렌딩이 자세를 덜어낸 보상·실루엣 피크 유지)
      let tSpreadL = 0.10 + 0.04 * scTl, tSpreadR = -0.13 - 0.05 * scTl;
      if (airSc > 0.01) {
        /* 공중 가위 — 로딩: 오른발 뒤로(무릎 굽혀 뒤꿈치 엉덩이 쪽) · 왼무릎 앞으로 들어올림
         *          교차: 허공에서 두 무릎 더 접어(tuck) 가위처럼 지나감
         *          착지: 오른발이 앞에 먼저 내려앉고 왼발은 뒤로 차이며 빠짐 */
        /* v1.29.24 — 공중 가위차기 실루엣 보강(기준 영상 비교 2차):
         *  · 로드(scTl 0): 라켓 쪽 다리(legL)를 뒤로 차올리며 무릎을 깊게 접어 '뒤꿈치 차기'
         *    (hip +0.56 · knee 1.48 — v1.29.24까지 knee 1.05라 정강이가 수평으로 뻗어 밋밋했습니다),
         *    반대 무릎은 더 높이 끌어올립니다(hip -1.02 · knee 1.36).
         *  · 착지(scTl 1): 앞에 내려앉는 라켓 쪽 다리가 무릎을 더 굽혀 받아내고(knee 1.14),
         *    뒤로 빠지는 다리는 뻗으며 뒤꿈치가 들립니다(hip +0.30 · knee 0.70). */
        const aHipL = 0.56 - 1.36 * scTl;
        const aKneeL = 1.48 - 0.34 * scTl;
        const aHipR = -1.02 + 1.32 * scTl;
        const aKneeR = 1.36 - 0.66 * scTl;
        const aSpreadL = 0.10 + 0.03 * scTl;
        const aSpreadR = -0.13 - 0.04 * scTl;
        tHipL = tHipL * (1 - airSc) + aHipL * airSc;
        tKneeL = tKneeL * (1 - airSc) + aKneeL * airSc;
        tHipR = tHipR * (1 - airSc) + aHipR * airSc;
        tKneeR = tKneeR * (1 - airSc) + aKneeR * airSc;
        tSpreadL = tSpreadL * (1 - airSc) + aSpreadL * airSc;
        tSpreadR = tSpreadR * (1 - airSc) + aSpreadR * airSc;
      }
      /* v1.29.27 — 🦶 후위 포핸드 코너 '차이나 점프': 양발 도약 → 양발 동시 착지(가위차기 대신 두 무릎 나란히 흡수).
       *  가위차기 목표(지면·공중 airSc 블렌딩 뒤)를 덮어써서 공중에서도 두 다리가 대칭으로 접혔다 펴집니다. */
      const cj = Math.max(0, Math.min(1, chinaK)) * w;
      if (cj > 0.002) {
        const cHip = -0.40 - 0.16 * scTl, cKnee = 0.80 + 0.34 * scTl + 0.35 * airSc;
        tHipL = tHipL * (1 - cj) + cHip * cj; tKneeL = tKneeL * (1 - cj) + cKnee * cj;
        tHipR = tHipR * (1 - cj) + cHip * cj; tKneeR = tKneeR * (1 - cj) + cKnee * cj;
        tSpreadL = tSpreadL * (1 - cj) + 0.24 * cj; tSpreadR = tSpreadR * (1 - cj) + (-0.24) * cj;
      }
      // 오른다리(라켓 쪽): 로딩 뒤 → 교차 → 착지 앞
      hipL = hipL * (1 - w) + tHipL * w;
      kneeL = kneeL * (1 - w) + tKneeL * w;
      // 왼다리(비라켓): 로딩 앞(무릎 들어올림) → 착지 뒤로 펴며 발끝으로 끌림
      hipR = hipR * (1 - w) + tHipR * w;
      kneeR = kneeR * (1 - w) + tKneeR * w;
      // 착지는 어깨보다 넓게, 뒷발은 발끝으로 끌리며 들립니다
      spreadL = spreadL * (1 - w) + tSpreadL * w;
      spreadR = spreadR * (1 - w) + tSpreadR * w;
      liftL = Math.max(liftL * (1 - w * 0.6), scCross * 0.050 * w);
      liftR = Math.max(liftR * (1 - w * 0.6), scCross * 0.075 * w);
      /* v1.29.24 — 가위차기 로드 '스텝 홉': 스윙 시작 → 로드 완성(스윙 0~0.24 · scTl 0) 동안 라켓 쪽 발이 뒤로
       *  ~65cm(클리어 ~36cm), 앞발도 골반 이동으로 ~17cm 를 끌려갑니다. 포즈가 지면에 붙은 채 이동해 발이
       *  프레임당 9~12cm 미끄러지던 것을, 스플릿 스텝처럼 몸이 살짝 뜨며 스텝을 옮기는 동작으로 바꿉니다:
       *  로드 램프(0→1)에 비례해 5.2cm 까지 떠오르고 교차(scTl 0→1)에서 기존 스위치 홉(scHop)에 이어집니다.
       *  공중 가위차기(airSc·jumpSmash)는 그대로. */
      const scRamp = Math.min(1, (w / Math.max(0.05, this.scKick)) * 1.25);
      const kSc = this.scT >= 0 ? this.scT / Math.max(0.2, this.scDur) : 9;
      const hopFade = kSc <= 0.50 ? 1 : Math.max(0, 1 - (kSc - 0.50) / 0.16);
      const scHopLoad = (1 - airSc) * (airK < 0.06 ? 1 : 0) * scRamp * hopFade * 0.070;
      if (scHopLoad > scHop) scHop = scHopLoad;
      this._scHop = scHop; this._scHopLoad = scHopLoad;
      ankYL = ankYL * (1 - w) + (-0.30 + 0.20 * scTl) * w;   // 로딩은 뒤꿈치 바깥, 착지는 앞발 정면
      ankYR = ankYR * (1 - w) + (0.25 + 0.41 * scTl) * w;    // 착지한 뒤발은 바깥으로 끌림
      if (cj > 0.002) {
        /* v1.29.27 — 차이나 점프 착지: 양발 발끝을 살짝 열어(±0.20rad ≈ 11°) 무게중심 안정 */
        ankYL = ankYL * (1 - cj) + (-0.20) * cj;
        ankYR = ankYR * (1 - cj) + (0.20) * cj;
      }
      /* v1.29.27 — 🦶 후위 백핸드(라운드 더 헤드) 가위차기: 로딩에서 비라켓발(legR) 미니 점프 피벗 */
      const rhW = this.rhK * w * (1 - scTl);
      if (rhW > 0.002) {
        liftR = Math.max(liftR, 0.045 * rhW);
        kneeR += 0.12 * rhW;
        ankYR += 0.24 * rhW;
      }
      // 교차 순간에는 무릎을 접어 발이 서로 스치지 않고 허공을 지나게(공중은 더 크게)
      /* v1.28.36 — 교차 순간 무릎을 더 접어(tuck) 두 발이 허공에서 가위처럼 교차합니다(0.22/0.28 → 0.36/0.40). */
      const crossK = scCross * w * (1 + airSc * 0.85);
      kneeL += crossK * 0.36;
      kneeR += crossK * 0.40;
      /* v1.29.24 — 공중 교차 순간 두 다리를 진행 방향 한 줄로 모읍니다(벌림 70% 닫기):
       *  뒤에서 보는 3인칭 카메라에서도 두 다리가 가위처럼 X자로 지나가는 실루엣이 읽힙니다. */
      /* v1.29.24 — 지면 가위차기에도 교차 순간 벌림 닫힘을 55% 적용해 X자 교차가 읽히게 */
      const lineK = scCross * w * Math.max(airSc, 0.55 * (1 - airSc));
      if (lineK > 0.002) {
        spreadL *= 1 - 0.70 * lineK;
        spreadR *= 1 - 0.70 * lineK;
      }
      /* v1.29.24 — 점프 스매시 착지 직후 교차 잔향(0.10s): 벌림을 살짝 닫고 무릎을 아주 조금 접어
       *  교차 여운이 남았다가 준비 자세로 풀립니다. */
      const echoK = scEcho * w;
      if (echoK > 0.002) {
        kneeL += 0.05 * echoK; kneeR += 0.03 * echoK;
        spreadL *= 1 - 0.18 * echoK; spreadR *= 1 - 0.18 * echoK;
      }
      /* v1.28.6 — 백핸드 스매시 착지 균형: 착지하며 무릎으로 충격을 받아 주고(더 앉음)
       *  스탠스를 살짝 넓혀 몸이 한쪽으로 쏠리지 않게 합니다. */
      if (this.swingState && this.swingState.backhand
        && (this.swingState.type === 'smash' || this.swingState.type === 'jumpSmash')) {
        kneeL += 0.12 * scTl * w; kneeR += 0.09 * scTl * w;
        spreadL += 0.05 * scTl * w; spreadR -= 0.05 * scTl * w;
      }
    }

    /* v1.29.24 — 가위차기 '릴리스 미니 홉': 착지 자세가 준비 자세로 풀리는 구간(스텝스루 k 0.84~ · 스매시 k 1.22~)에
     *  앞발이 코트에 붙은 채 30cm 가깝게 뒤로 끌려(클리어 실측 7.5cm/f · 런지 후 스매시 6.5cm/f) 미끄러졌습니다.
     *  실제 풋워크처럼 몸이 가볍게 뜬 채 발을 옮기고 새 자리에 내려앉도록 작은 홉(빠른 이탈 → 유지 → 착지)을 넣습니다.
     *  포즈가 풀리기 시작해 멈출 때까지 발이 코트를 스치지 않습니다. 공중 가위차기·점프 스매시 착지 잔향(_scWasAir)은 그대로. */
    /* v1.29.24 — bodyHop 꼬리 인계: 런지 임팩트 홉(bodyHop)이 끝나기 직전 airK 0.09~0.12 두 프레임에서
     *  발이 코트를 스치며(대각 가위차기 5.20cm/f) 0.04 미만이 돼야 발을 들던 것을, airK < 0.16 까지
     *  릴리스 홉을 먼저 켜고 `_plant` 가 같은 목표(발목 0.100+H)로 이어받게 합니다(아래 _plant 인계 게이트).
     *  홉 진폭 H 는 0 에서 출발하므로 root(bodyHop)가 내려앉는 동안 절대 높이가 H 로 매끄럽게 넘어갑니다. */
    if (this.scT >= 0 && !this._scWasAir && this.scKick > 0.05 && airK < 0.16) {
      const kRel = this.scT / Math.max(0.2, this.scDur);
      const relWin = this.scKick >= 0.7 ? 1.22 : 0.84;
      const relSpan = this.scKick >= 0.7 ? 0.66 : 0.44;
      const uRel = (kRel - relWin) / relSpan;
      if (uRel > 0 && uRel < 1) {
        const rUp = Math.min(1, uRel / 0.18);
        const rDn = Math.max(0, (uRel - 0.74) / 0.26);
        const scHopRel = Math.sin(rUp * Math.PI * 0.5) * Math.cos(rDn * Math.PI * 0.5) * 0.075;
        if (scHopRel > this._scHop) this._scHop = scHopRel;
        if (scHopRel > this._scHopLoad) this._scHopLoad = scHopRel;
        this._relHop = scHopRel;
      }
    }


    /* v1.17 — 수비 타격: 깊게 앉은 수비 자세에서 공을 받아낼 때는 무릎을 살짝
     *  펴며 몸을 앞으로 밀어(블록·리프트) 공에 힘을 전달하고, 곧 다시 앉습니다. */
    let defPush = 0;
    if (this.swingState && defK > 0.15 && !this.swingState.fake) {
      const pw2 = Math.min(1, this.swingState.t / this.swingState.dur);
      defPush = Math.sin(Math.min(1, pw2 / 0.8) * Math.PI) * defK;
      kneeL -= 0.14 * defPush; kneeR -= 0.14 * defPush;
    }

    // ---- 점프 스매시 폼: 허리를 활처럼 젖혔다가 내리꽂으며 무릎을 뒤로 접습니다 ----
    const jSw = this.swingState && (this.swingState.type === 'jumpSmash' || this.swingState.type === 'jumpCut');
    let jArch = 0;
    if (jSw && airK > 0.12) {
      const sp2 = Math.min(1, this.swingState.t / this.swingState.dur);
      /* v1.27.1 — 로딩(0~0.30)에서 가슴을 젖히고, 가속·임팩트(0.30~0.60)에 일어서며
       *  팔로우스루에서 앞으로 살짝 숙습니다. 예전(0.9rad)처럼 몸을 활처럼 크게 꺾으면
       *  공중에서 중심이 무너져 보여서 젖힘을 0.42rad 로 줄였습니다. */
      jArch = sp2 < 0.30 ? Math.sin(Math.min(1, sp2 / 0.30) * Math.PI * 0.5) * 0.42
        : Math.max(0, 1 - (sp2 - 0.30) / 0.30) * 0.42;
      /* v1.26.1 — 공중 다리는 가위차기(scW)가 이끌게 하고, 이 블록은 그 위에
       *  살짝만 얹습니다. (v1.26까지는 여기서 다리 목표를 통째로 덮어써 가위차기가
       *  보이지 않았습니다 — 사용자: "발바꾸면서 때리게") */
      const tuckJ = (airK * (1 - Math.min(1, sp2 * 1.15)) * 1.0 + airK * 0.35) * 0.78;
      /* v1.28.22 — 스윙 시작 직후(첫 16%)에는 웅크림 자세를 부드럽게 켭니다: 예전엔 스윙 첫
       *  프레임에 다리 목표가 1.35rad 튀어 고관절이 16.6°/f 로 꺾였습니다. */
      const tuckIn = Math.min(1, sp2 / 0.16);
      const tuckW = Math.min(1, tuckJ * 1.25) * (1 - Math.min(1, scW * 1.15)) * (tuckIn * tuckIn * (3 - 2 * tuckIn));
      if (tuckW > 0.002) {
        hipL = hipL * (1 - tuckW) + 0.62 * tuckW;
        kneeL = kneeL * (1 - tuckW) + 0.42 * tuckW;
        hipR = hipR * (1 - tuckW) + (-1.18) * tuckW;
        kneeR = kneeR * (1 - tuckW) + 1.32 * tuckW;
        spreadL += 0.02 * tuckW; spreadR -= 0.04 * tuckW;
        liftL += 0.02 * tuckW; liftR += 0.05 * tuckW;
      }
    }

    // ---- 점프: 웅크림 → 솟구칠 때 다리를 뻗고, 최고점에서 다리를 살짝 접습니다 ----
    if (windIn > 0.01) {
      kneeL += 0.34 * windIn; kneeR += 0.34 * windIn;
      hipL -= 0.20 * windIn; hipR -= 0.20 * windIn;
      spreadL += 0.04 * windIn; spreadR -= 0.04 * windIn;
    }
    if (airK > 0.01 && scW < 0.30) {
      const tuck = airK * (0.55 + 0.45 * Math.max(0, 1 - Math.abs(riseK)));
      kneeL += 0.30 * tuck; kneeR += 0.26 * tuck;
      hipL += 0.10 * tuck; hipR += 0.08 * tuck;
      liftL += 0.05 * airK; liftR += 0.05 * airK;
    }
    if (landK > 0.01) {
      kneeL += 0.30 * landK; kneeR += 0.30 * landK;
      spreadL += 0.05 * landK; spreadR -= 0.05 * landK;
    }
    /* v1.28.36 — 디버그 스칼라(할당 0) */
    this.dbg = this.dbg || {};
    this.dbg.wShift = +wShift.toFixed(3); this.dbg.landK = +landK.toFixed(3); this.dbg.airK = +airK.toFixed(3);
    this.dbg.scW = +scW.toFixed(3); this.dbg.scTl = +scTl.toFixed(3); this.dbg.defK = +defK.toFixed(3); this.dbg.readyK = +readyK.toFixed(3);
    this.dbg.recovK = +(this.recovK || 0).toFixed(3); this.dbg.frontK = +frontK.toFixed(3); this.dbg.crouchIn = +crouchIn.toFixed(3);
    /* ---- 스플릿 스텝 (v1.21 — 공중으로 튀지 않는 '낮게 앉는' 준비) ----
     *  상대가 칠 때 발은 코트에 둔 체 무릎만 살짝 풀어(0.05rad) 스탠스를 넓힙니다.
     *  v1.20은 여기서 발바닥을 1.2cm 띄우고 몸도 2cm 올려 통통 튀었습니다. */
    if (sp > 0.02) {
      spreadL += 0.055 * sp;
      spreadR -= 0.055 * sp;
      kneeL += 0.05 * sp;
      kneeR += 0.05 * sp;
    }

    /* v1.17 — 수비 자세는 무릎에 가벼운 탄성을 두고(스플릿 스텝 준비),
     *  가만히 있을 때만 아주 작게 오르내립니다(실제 선수의 리듬).
     *  v1.21 — 골반이 들썩이지 않도록 폭을 0.020 → 0.007rad 로 줄였습니다. */
    if (defK > 0.05 && speed < 0.5 && airK < 0.05) {
      const pulse = Math.sin(this.idleT * 8.2) * 0.007 * defK;
      kneeL += pulse; kneeR += pulse;
    }

    // ---- 관절 스무딩(스텝이 바뀌는 순간 다리가 튀지 않게) ----
    /* v1.18 검증용 — 다리 관절값을 직접 고정해 실측(poseLab legTest2). 게임 동작에는 영향 없음. */
    /* v1.22 — 실제 풋워크: 월드에 심은 두 발에서 역산한 다리 각도로 덮어씁니다.
     *  (디딘 발은 고정 → 몸이 지나가며 다리가 뻗고, 반대발이 들려 앞으로 나갑니다) */
    if (ikM > 0.002) {
      /* v1.29.24 — 가위차기 로드 스텝 홉 중에는 잔여 걸음 IK(gait, ikM 0.12)와의 각도 블렌딩을 줄입니다:
       *  몸이 뜬 만큼 IK 걸음이 다리를 펴게 계산돼 로드 실루엣(앞무레 kneeR)을 0.05rad 당겼습니다. */
      const scHopK = this._scHopLoad > 0.001 ? Math.min(1, this._scHopLoad / 0.052) : 0;
      const w = ikM * (1 - scHopK), w0 = 1 - w;
      hipL = hipL * w0 + gait.L.hip * w; kneeL = kneeL * w0 + gait.L.knee * w; spreadL = spreadL * w0 + (-gait.L.spread) * w;
      hipR = hipR * w0 + gait.R.hip * w; kneeR = kneeR * w0 + gait.R.knee * w; spreadR = spreadR * w0 + (-gait.R.spread) * w;
      liftL = 0; liftR = 0; stepDrop = 0;
      // 발끝 방향 — 딛는 발은 진행 방향, 남는 발은 살짝 바깥
      this.ikAnkL = (this.ikAnkL == null ? 0 : this.ikAnkL) * w0 + gait.L.ankY * w;
      this.ikAnkR = (this.ikAnkR == null ? 0 : this.ikAnkR) * w0 + gait.R.ankY * w;
    } else {
      this.ikAnkL = null; this.ikAnkR = null;
    }
    if (s.legTest2) {
      const t2 = s.legTest2;
      if (t2.hl != null) hipL = t2.hl; if (t2.kl != null) kneeL = t2.kl;
      if (t2.sl != null) spreadL = t2.sl; if (t2.hr != null) hipR = t2.hr;
      if (t2.kr != null) kneeR = t2.kr; if (t2.sr != null) spreadR = t2.sr;
      if (t2.hipY != null) this._hipYOverride = t2.hipY;
    } else this._hipYOverride = null;
    /* v1.28.19 — 런지 무릎 하한. 런지 진입은 포즈(뒷무릎 0.19~0.35rad)와 IK(최대 신장
     *  0.36rad) 사이를 블렌딩하는데, 두 값이 모두 낮아 그 사이 프레임의 무릎이
     *  0.30rad(17°)까지 펴졌습니다(diagFwdL 16~17f). 바닥에 발이 닿은 런지 구간에서만
     *  무릎 굽힘 하한을 0.40rad(23°)로 두어 과신전·딱딱한 다리를 막습니다. */
    const lungeFloor = (!s.legTest2 && airK < 0.04 && scW < 0.02 && sd < 0.05 && lg > 0.12)
      ? Math.min(0.40, 0.40 * lg / 0.30) : 0;
    /* v1.21 — 양발 접지: 두 다리 수직 신장 차이가 크면(넓은 사이드 스탠스·백스텝)
     *  긴 쪽 무릎을 조금 더 굽혀 길이를 맞춥니다. 그만큼 골반이 낮아져 두 발이
     *  모두 코트에 붙습니다. (v1.20까지는 짧은 쪽 발을 ankle 오프셋으로 끌어
     *  내렸는데, 정강이와 신발 사이가 벌어지고 발이 10~25cm 떠 깡총 뛰는 것처럼 보였습니다)
     *  목표값 단계에서 맞추고(관절 스무딩이 부드럽게 이어 줌) 급한 전환은 막습니다. */
    /* v1.28.36 — 점프 스매시·가위차기로 공중에 있을 때는 '양발 접지 높이 맞춤'을 건너뜁니다.
     *  공중에서는 코트에 붙일 발이 없는데 긴 쪽 무릎을 +0.5rad 까지 더 굽혀, 도약 중 무릎 접힘(tuck)과
     *  가위차기 각도를 어그러뜨렸습니다. 접지 프레임(airK<0.08)에서는 기존 그대로 맞춥니다. */
    if (!s.legTest2 && ikM < 0.5 && airK < 0.08) {
      const e0L = _extOf(hipL, kneeL, spreadL), e0R = _extOf(hipR, kneeR, spreadR);
      if (Math.abs(e0L - e0R) > 0.03) {
        const longL = e0L > e0R;
        const target = Math.min(e0L, e0R) + 0.025;
        const h = longL ? hipL : hipR;
        let k = longL ? kneeL : kneeR;
        for (let i = 0; i < 4; i++) {
          const e = _extOf(h, k, longL ? spreadL : spreadR);
          if (e <= target) break;
          const s2 = Math.sin(h + k);
          if (s2 < 0.10) break;
          k = Math.min((longL ? kneeL : kneeR) + 0.5, k + (e - target) / (0.42 * s2));
        }
        if (longL) kneeL = k; else kneeR = k;
      }
    }
    const ps = this._pose;
    /* v1.28.6 — 샤세 IK 중에는 다리 관절 스무딩을 빠르게(17→26/s) 해
     *  골반을 내리는 순간 무릎이 늦게 굽어 발이 코트를 파고들며 접지 보정이
     *  골반을 다시 밀어 올리는 현상을 줄입니다. */
    const pk = 1 - Math.exp(-((gait && gait.chasse) ? 26 : 17) * dt);
    /* v1.28.36 — 서브 재배치 정착 구간: 프레임 시작 각도(=_pinFeet 이 지난 프레임에 적용한 값)를
     *  스냅샷해 두고, ps·_pinFeet 두 경로 모두 이 기준에서 9°/f 이하로만 벗어나게 제한 */
    if (this.settleT > 0) {
      const o = this._st0 || (this._st0 = { hl: 0, hr: 0, kl: 0, kr: 0, sl: 0, sr: 0 });
      o.hl = ps.hl; o.hr = ps.hr; o.kl = ps.kl; o.kr = ps.kr; o.sl = ps.sl; o.sr = ps.sr;
    }
    const p0hl = ps.hl, p0hr = ps.hr, p0kl = ps.kl, p0kr = ps.kr, p0sl = ps.sl, p0sr = ps.sr;
    ps.hl += (hipL - ps.hl) * pk;
    ps.hr += (hipR - ps.hr) * pk;
    ps.kl += (kneeL - ps.kl) * pk;
    ps.kr += (kneeR - ps.kr) * pk;
    ps.sl += (spreadL - ps.sl) * pk;
    ps.sr += (spreadR - ps.sr) * pk;
    /* v1.28.36 — 서브 재배치 정착 구간: 포즈 경로(ikM<0.9)로 적용될 때도 이번 프레임
     *  이동량을 9°/f 이하로 제한(프레임 시작값 기준 변위를 캡) */
    if (this.settleT > 0) {
      const cap = 9 * 0.0174533 * 60 * dt;
      let d;
      d = ps.hl - p0hl; if (d > cap) ps.hl = p0hl + cap; else if (d < -cap) ps.hl = p0hl - cap;
      d = ps.hr - p0hr; if (d > cap) ps.hr = p0hr + cap; else if (d < -cap) ps.hr = p0hr - cap;
      d = ps.kl - p0kl; if (d > cap) ps.kl = p0kl + cap; else if (d < -cap) ps.kl = p0kl - cap;
      d = ps.kr - p0kr; if (d > cap) ps.kr = p0kr + cap; else if (d < -cap) ps.kr = p0kr - cap;
      d = ps.sl - p0sl; if (d > cap) ps.sl = p0sl + cap; else if (d < -cap) ps.sl = p0sl - cap;
      d = ps.sr - p0sr; if (d > cap) ps.sr = p0sr + cap; else if (d < -cap) ps.sr = p0sr - cap;
    }
    if (lungeFloor > 0) {
      if (ps.kl < lungeFloor) ps.kl = lungeFloor;
      if (ps.kr < lungeFloor) ps.kr = lungeFloor;
    }

    /* v1.28.6 — IK 가 지배하는 순간(걸음·샤세)에는 다리 회전 순서를 ZYX 로 두어
     *  옆벌림(z) → 앞뒤 굽힘(x) 순서가 IK 해석과 일치하게 합니다. 기존 XYZ 에서는
     *  두 회전이 섞여 발이 IK 목표에서 최대 4~7cm 밀려 미끄러졌습니다(샤세 실측).
     *  자세(포즈) 위주 동작은 기존 XYZ 그대로여서 교정된 자세는 유지됩니다. */
    const hipOrder = (ikW > 0.9 && ikM > 0.9 && !s.legTest2) ? 'ZYX' : 'XYZ';
    this.legL.hip.rotation.order = hipOrder;
    this.legR.hip.rotation.order = hipOrder;
    this.legL.hip.rotation.x = ps.hl;
    this.legR.hip.rotation.x = ps.hr;
    const klL = ps.kl, klR = ps.kr;
    const eL = _extOf(ps.hl, klL, ps.sl), eR = _extOf(ps.hr, klR, ps.sr);
    this.legL.knee.rotation.x = klL;
    this.legR.knee.rotation.x = klR;
    // v1.10 — 바깥으로 벌어지는 방향: 왼쪽(-x) 다리는 음수 z 회전이 바깥입니다
    this.legL.hip.rotation.z = -ps.sl;
    this.legR.hip.rotation.z = -ps.sr;
    /* v1.16 — 가위차기 교차 순간에는 오른다리가 왼다리 앞을 지나갑니다.
     *  옆에서 보면 두 다리가 겹쳐 보이므로 골반 기준 앞뒤로 살짝 밀어 교차를 만듭니다. */
    const hipZ = scCross * scW * 0.085;
    /* v1.17 — 수비 자세는 발을 거의 평행(정면)으로 두되 오른발이 1~2cm 뒤.
     *  앞뒤로 크게 벌리면 좌우 스매시에 첫 발이 늦습니다. */
    const stagZ = 0.014 * defK;
    /* v1.18 — 네트 앞에서는 라켓 쪽 발을 살짝 앞으로 디딤(몸이 네트에 가깝게).
     *  수비·일반 준비는 그대로 평행입니다. */
    const frontZ = 0.075 * frontK * (1 - 0.55 * lg) * (1 - 0.6 * defK);
    /* v1.25 — 런지에서는 앞발을 더 앞으로, 뒷발을 더 뒤로 빼 실제 런지처럼
     *  두 발 간격을 벌립니다(몸이 미끄러지지 않게 발은 각자 제자리에 둡니다). */
    const lungeStag = 0.11 * lg * (1 - airK) * (1 - Math.min(1, defK));
    this.legL.hip.position.z = hipZ - stagZ + frontZ + lungeStag;
    this.legR.hip.position.z = -hipZ * 0.35 + stagZ - frontZ * 0.45 - lungeStag * 1.4;

    // 반바지 통 — 다리 뼈대가 기울기를 따라 밑단을 밀어 주는 전단(shear)
    //  (단면은 수평 그대로라 밑단 선이 비스듬히 잘리지 않습니다)
    _shearShort(this.legL.shortSleeve, this.legL.hip);
    _shearShort(this.legR.shortSleeve, this.legR.hip);

    // ---- 골반 높이: 실제 다리 신장에서 역산 (발이 땅에 붙습니다) ----
    //  v1.10 — 다리를 옆으로 벌린 만큼 수직 신장이 줄어드는 것도 반영해 발이 뜨거나 묻히지 않게
    const extL = eL, extR = eR;
    // v1.16 — 두 다리 평균이 아니라 '더 뻗은 다리' 기준으로 골반 높이를 잡습니다.
    //  가위차기·런지처럼 앞뒤 다리 길이가 크게 다를 때 평균을 쓰면
    //  앞발이 땅에 묻히고 뒷발이 공중에 뜽습니다.
    const extMax = Math.max(extL, extR);
    let hipY = 0.100 + extMax;
    hipY -= 0.10 * sd - 0.06 * sd * sd;                 // 슬라이딩은 더 낮게
    hipY += 0.02 * landK;                                // 착지 순간 살짝 가라앉았다
    /* v1.16 — 다리 각도만으로는 가위차기·런지의 '앉은' 느낌이 부족해
     *  골반을 조금 더 낮추고 양 발을 같은 만큼 들어 올려 발은 바닥에 붙입니다. */
    const crouchPose = 0.045 * scW * (1 + 0.6 * scTl) + 0.028 * lg * (1 - airK)
      + 0.03 * this.sideK * (1 - airK) + 0.030 * wtLoad + 0.062 * Math.min(1, sideDef);
    hipY += 0.035 * defK;                 // v1.17 — 깊게 앉는 자세에서 발바닥이 코트에 닿도록
    hipY -= 0.004 * Math.min(1, lg) * (0.35 + 0.65 * Math.min(1, frontK));   // v1.19 — 런지는 실제로 더 깊게
    hipY += -0.08 * sd - 0.01 * sideDef;   // v1.29.27 — 사이드 수비는 골반을 낮게(0.50m) 깔고 뒷다리를 길게 편다
    hipY -= crouchPose * (1 - airK);
    /* v1.18 — 몸통을 아래로 내리는 오프셋(런지·앞자세·착지·도약 웅크림)만큼
     *  골반을 올려 발바닥이 코트를 뚫지 않게 합니다. 예전에는 둘 다 적용돼
     *  슬라이딩·런지에서 발이 10~30cm 코트 아래로 묻혔습니다. */
    const sinkFix = 0.10 * lg + 0.035 * frontK + 0.03 * landK + 0.10 * windIn
      + 0.015 * wFwd + 0.045 * scDip + 0.030 * wtLoad - 0.030 * wtPush;
    hipY += sinkFix * (1 - Math.min(1, airK));
    // v1.22 — IK가 켜져 있으면 두 발이 닿는 높이로 골반을 앉힙니다(걸음마다 살짝 가라앉음)
    if (ikM > 0.002) hipY = hipY * (1 - ikM) + (gait.hipY + (0.10 - 0.10)) * ikM;
    this._hipY = this._spr('hipY', hipY, (gait && gait.chasse) ? 13 : 9, 1.0, dt);   // v1.21 — 임계감쇠(골반 상하 출렁임 제거)
    if (this._hipYOverride != null) this._hipY = this._hipYOverride;
    this.hips.position.y = this._hipY;
    /* v1.19 — 서 있는 동안의 미세한 체중 이동(한 발에 살짝 실렸다 풀림).
     *  v1.28.57 — 스무딩 '뒤에' 매 프레임 더하던 것을 목표값에 넣습니다. 뒤에 더하면
     *  평형 오프셋이 0.006/0.125 = 4.8cm 로 증폭돼(의도 0.6cm) 사이드 수비에서 골반이
     *  좌우로 5cm씩 흔들리며 리드 무릎이 1.36~1.80rad 로 출렁였습니다. */
    const swayK = still * calm * (0.35 + 0.65 * Math.max(readyK, defK)) * (1 - airK) * (1 - Math.min(1, speed));
    const hipSwayX = Math.sin(this.idleT * 0.62) * 0.006 * swayK;
    // 런지 때 골반만 앞발 쪽으로 살짝 이동 — 발이 미끄러지지 않게 어깨까지 같이 갑니다
    this.hips.position.x += ((this.hipsX + hipSwayX) - this.hips.position.x) * (1 - Math.exp(-(sideDef > 0.01 ? 8 : 12) * dt));
    this.hips.position.z = 0.004 * swayK * Math.cos(this.idleT * 0.47) - 0.055 * defK - 0.045 * sideDef - 0.050 * wtLoad + 0.038 * wtPush;   // v1.28.52 수비 힙 힌지 · v1.28.62 스매시 뒤→앞 체중 이동

    // 발(신발) — 무릎 각의 반대로 발목을 펴 발바닥이 바닥을 향하게
    /* v1.16 — 런지·가위차기처럼 앞뒤 다리가 비대칭일 때는 짧아진 쪽 발을
     *  바닥 쪽으로 내려 줍니다(짧은 다리만큼만, 최대 6cm). 걷기에는 적용하지 않습니다. */
    /* v1.19 — 런지·가위차기·사이드처럼 두 다리 길이가 크게 다를 때는
     *  짧아진 쪽 발을 더 내려 코트에 닿게 합니다(v1.18은 4.5cm 상한이라
     *  네트 런지 뒷발이 19cm, 슬라이딩 끌리는 발이 19cm 떠 있었습니다). */
    const stanceK = Math.max(lg, scW, this.sideK, defK, sd, Math.min(1, sideDef));
    const dropCap = 0.045 + 0.16 * Math.max(0, Math.min(1, (stanceK - 0.15) / 0.85));
    const dropK = Math.min(1, lg + scW + this.sideK * 0.55 + defK + sd * 0.8 + sideDef * 0.7 + stepDrop) * (1 - airK);
    // v1.28.30 — dropOf 클로저 → 모듈 함수 _dropOf(e, cap, extMax, k)

    /* v1.20 — 슬라이딩 진입/복귀 순간에는 다리가 골반보다 먼저 움직여 발이 코트를
     *  몇 프레임 파고들었습니다. 그 구간에만 양발을 살짝 띄워 궤적을 이어 줍니다. */
    const sdRate = dt > 0 ? Math.abs(this.slide - (this._sdPrev || 0)) / dt : 0;
    this._sdPrev = this.slide;
    const transLift = Math.min(0.095, sdRate * 0.0105) * (1 - airK);
    const liftCrouch = crouchPose * (1 - airK) + transLift;
    // v1.17 — 짧아진 다리를 내려 보정하되, 발바닥이 코트 아래로 묻히지 않게 폭을 제한합니다
    /* v1.28.10 — 밑창 접지 보정(_groundSoles)이 발목을 수직 이동시키며 ankle.position 의 x·z 도
     *  함께 옮기므로, 매 프레임 발목 로컬 x·z 를 0 으로 되돌립니다(누적 방지). */
    this.legL.ankle.position.x = 0; this.legL.ankle.position.z = 0;
    this.legR.ankle.position.x = 0; this.legR.ankle.position.z = 0;
    /* v1.29.24 — 가위차기 로드 스텝 홉 중에는 '짧아진 다리를 끌어내리는 보정(_dropOf)'을 풀어
     *  뒤꿈치를 차올린 라켓 쪽 발이 바닥에 끌려 내려오지 않게 합니다(홉 높이만큼 띄워 스텝). */
    const scHopOff = this._scHopLoad > 0.001 ? Math.min(1, this._scHopLoad / 0.052) : 0;
    this.legL.ankle.position.y = this._legBase.l + liftL * 0.9 - _dropOf(extL, dropCap, extMax, dropK) * (1 - scHopOff) + liftCrouch;
    this.legR.ankle.position.y = this._legBase.r + liftR * 0.9 - _dropOf(extR, dropCap, extMax, dropK) + liftCrouch;
    /* v1.22 — IK 발: 발목 높이를 IK 목표(코트 + 들림)에 맞춥니다 */
    if (ikM > 0.002) {
      const w = ikM;
      this.legL.ankle.position.y = this.legL.ankle.position.y * (1 - w) + (this._legBase.l + (gait.L.y - 0.10)) * w;
      this.legR.ankle.position.y = this.legR.ankle.position.y * (1 - w) + (this._legBase.r + (gait.R.y - 0.10)) * w;
    }
    const ankL = -(ps.hl + klL) * 0.92 + Math.max(0, -riseK) * 0.25 * airK;
    const ankR = -(ps.hr + klR) * 0.92 + Math.max(0, -riseK) * 0.25 * airK;
    /* v1.19 — 뒤꿈치 들림/발끝 디디기.
     *  실제 선수는 런지의 뒷발, 가위차기 착지의 뒷발, 사이드로 끌리는 발의
     *  뒤꿈치가 떠 있고 발끝(앞꿈치)만 코트를 지탱합니다. 이제까지는 두 발이
     *  항상 평평해서 다리 정렬이 인형처럼 보였습니다. */
    let heelL = 0, heelR = 0;
    heelR += 0.46 * lg * (1 - airK);                       // 런지 뒷발
    heelR += 0.22 * serveK * (1 - airK);                    // v1.25.1 서브 뒷발(발끝으로 디딤)
    heelL += 0.20 * recvK * (1 - airK);                     // v1.25 리시브 뒷발
    heelR += 0.30 * scW * scTl * (1 - airK);               // 가위차기 착지 뒷발
    heelL += 0.26 * scW * (1 - scTl) * (1 - airK);         // v1.29.24 — 가위차기 로딩 뒷발(뒤꿈치 차올림)
    heelR += 0.30 * Math.max(0, sideDef) * (sDir >= 0 ? 1 : 0);   // 사이드 수비에서 남는 발
    heelL += 0.30 * Math.max(0, sideDef) * (sDir < 0 ? 1 : 0);
    if (sd > 0.01) {                                        // 슬라이딩: 끌리는 발
      const leadL2 = (s.slideLead != null ? s.slideLead : -1) <= 0;
      if (leadL2) heelR += 0.78 * sd; else heelL += 0.78 * sd;
    }
    heelL += 0.18 * Math.max(0, scCross) * scW;             // 교차 중 양발
    heelR += 0.18 * Math.max(0, scCross) * scW;
    /* v1.28.2 — 준비자세 탄력: 실제 선수는 뒤꿈치를 살짝 띄우고 앞꿈치에 체중을 두고
     *  기다립니다(발목이 풀린 채). 완전히 평평하게 붙어 있으면 인형처럼 보입니다. */
    const heelStand = Math.max(0, 1 - speed / 1.6) * readyK * (1 - airK) * (1 - 0.30 * defK);
    heelL += 0.085 * heelStand;
    heelR += 0.085 * heelStand;
    /* v1.28.5 — 사이드 샤세: 한 발이 들려 옮겨지는 동안 지지하는 반대발 뒤꿈치가 들려
     *  발끝으로 밀고, 발이 땅에 닿을 때 함께 내려옵니다(발이 스케이트처럼 미끄러지지 않게). */
    const chK = Math.max(0, Math.min(1, (Math.abs(gait.ldx || 0) - 0.55) / 0.35))
      * Math.min(1, speed / 1.6) * (1 - airK);
    if (chK > 0.01) {
      const swL = gait.L.swing || 0, swR = gait.R.swing || 0;
      const pushArc = swL > 0 ? Math.sin(Math.min(1, 1 - swL) * Math.PI)
        : (swR > 0 ? Math.sin(Math.min(1, 1 - swR) * Math.PI) : 0);
      if (swL > 0 && swR <= 0) heelR += 0.30 * chK * (0.35 + 0.65 * pushArc);
      else if (swR > 0 && swL <= 0) heelL += 0.30 * chK * (0.35 + 0.65 * pushArc);
      else if (!swL && !swR) {
        // 두 발이 모두 내려선 순간 — 나가는 쪽(리드발) 뒤꿈치로 짧게 체중을 받습니다
        const leadR = (gait.ldx || 0) >= 0;
        if (leadR) heelR += 0.12 * chK; else heelL += 0.12 * chK;
      }
    }
    heelL += 0.18 * wFollow;                               // v1.28.5 — 하이클리어 후 오른발 뒤꿈치 들림
    this.heelL += (Math.min(0.62, heelL) - this.heelL) * (1 - Math.exp(-16 * dt));
    this.heelR += (Math.min(0.62, heelR) - this.heelR) * (1 - Math.exp(-16 * dt));
    /* v1.19 — 슬라이딩에서도 발목을 살립니다(예전엔 (1-sd)로 0이 되어 끌리는 발이
     *  평평한 채 공중에 떠 있었습니다). */
    const heelRollL = (this._heelRoll || 0) * Math.min(1, lg * 1.4) * (1 - airK);
    this._ankRawL = Math.max(-0.85, Math.min(0.85, ankL + this.heelL - heelRollL));
    this._ankRawR = Math.max(-0.85, Math.min(0.85, ankR + this.heelR));
    this.legL.ankle.rotation.x = this._ankRawL * (1 - 0.55 * sd);
    this.legR.ankle.rotation.x = this._ankRawR * (1 - 0.55 * sd);
    // 발목 롤 — 다리를 벌려도 밑창이 바닥에 평평하게 닿도록 반대로 돌립니다
    this.legL.ankle.rotation.z = -this.legL.hip.rotation.z * 0.70 * (1 - 0.35 * sd);
    this.legR.ankle.rotation.z = -this.legR.hip.rotation.z * 0.70 * (1 - 0.35 * sd);
    /* v1.16 — 발끝 방향. 런지·사이드에서 뒷발은 바깥으로 돌려 끌리고,
     *  앞발은 셔틀을 향합니다. 급하게 꺾이지 않도록 따로 스무딩합니다. */
    const ak = 1 - Math.exp(-14 * dt);
    this.ankYL += (ankYL - this.ankYL) * ak;
    this.ankYR += (ankYR - this.ankYR) * ak;
    if (ikM > 0.002 && this.ikAnkL != null) {
      // v1.22 — 딛는 발끝을 진행 방향으로 (기존 자세 값과 부드럽게 섞습니다)
      this.ankYL += (this.ikAnkL - this.ankYL) * ak * ikM;
      this.ankYR += (this.ikAnkR - this.ankYR) * ak * ikM;
    }
    this.legL.ankle.rotation.y = this.ankYL;
    this.legR.ankle.rotation.y = this.ankYR;
    /* v1.19 — 슬라이딩에서 끌리는 발은 발등이 코트를 향해야 합니다(뒤꿈치를 세우고
     *  발끝으로 스치는 모양). 다른 자세의 발목 값은 건드리지 않습니다. */
    if (sd > 0.02) {
      const leadL2 = (s.slideLead != null ? s.slideLead : -1) <= 0;
      if (leadL2) this.legR.ankle.rotation.x = Math.min(1.15, this.legR.ankle.rotation.x + 0.55 * sd);
      else this.legL.ankle.rotation.x = Math.min(1.15, this.legL.ankle.rotation.x + 0.55 * sd);
    }

    /* v1.19 — 고관절 바깥돌림(발끝 방향)과 무릎 정렬.
     *  · 기본은 발끝을 살짝 바깥(5~7°)으로. 수비·사이드로 갈수록 커집니다.
     *  · 사이드 수비: 나가는 발은 셔틀 쪽을 보고, 남는 발은 크게 바깥으로 돌아
     *    안쪽 무릎이 꺾이지 않습니다(무릎은 항상 발끝 방향).
     *  · 런지/가위차기 뒷발: 엉덩이가 바깥으로 열려 뒤꿈치가 들립니다. */
    let turnL = 0.10 + 0.10 * defK + 0.06 * frontK + 0.10 * Math.max(0, sideDef) + 0.06 * sd;
    let turnR = turnL;
    if (sideDef > 0.01) {
      const d = sDir >= 0 ? 1 : -1;                 // +1 라켓 쪽
      const leadL = d > 0;
      if (leadL) { turnL += -0.16 * sideDef; turnR += 0.26 * sideDef; }
      else { turnR += -0.16 * sideDef; turnL += 0.26 * sideDef; }
    }
    turnR += 0.26 * lg * (1 - airK);                 // 런지 뒷발 엉덩이 열림
    turnR += 0.20 * scW * scTl * (1 - airK);
    this.turnL += (turnL - this.turnL) * (1 - Math.exp(-12 * dt));
    this.turnR += (turnR - this.turnR) * (1 - Math.exp(-12 * dt));
    /* v1.28.8 — 고관절 바깥돌림(다리 축 비틀림)을 고관절 y 회전에서 정강이 비틀림으로
     *  옮깁니다. 고관절 y 회전은 Euler ZYX(Rz·Ry·Rx) 안에서 다리를 옆으로 휘게 만들어
     *  IK 해석(굽힘 x·옆벌림 z)과 어긋났고, 그만큼 발이 목표에서 밀려 미끄러졌습니다.
     *  정강이 비틀림(knee.rotation.y)은 다리 축 둘레 회전이라 발 위치를 바꾸지 않습니다. */
    this.legL.hip.rotation.y = 0;
    this.legR.hip.rotation.y = 0;
    this.legL.knee.rotation.y = this.turnL;
    this.legR.knee.rotation.y = -this.turnR;
    /* 무릎 굽힘 평면은 발끝과 수직을 유지합니다(정강이가 안쪽으로 꺾이지 않게) */
    this.legL.ankle.rotation.order = 'YXZ';
    this.legR.ankle.rotation.order = 'YXZ';

    /* ---------------- 몸통 ---------------- */
    /* v1.21 — 몸통 상하 흔들림을 줄였습니다(보폭 0.028→0.010m, 스플릿 스텝 0.018→0).
     *  실제 선수는 중심 높이가 거의 일정하고 발만 코트를 스칩니다. */
    const bob = Math.abs(sw) * 0.010 * runK * (1 - 0.5 * footAct);
    /* v1.28.80 — 로비에서는 세로 호흡 바운스 제거(발은 바닥 고정 · "붕붕 뜨는 느낌" 제거 · 어깨 호흡만) */
    const breathe = (Math.sin(this.idleT * 2.1) * 0.008 + Math.sin(this.idleT * 0.83) * 0.005) * still * calm * (1 - lobbyK);   // v1.28.52 — 대기 호흡 바운스
    // v1.10 — 임팩트에서 몸이 앞으로 실리며 허리 높이가 살짝 내려갑니다
    this.body.position.y = this.jumpY + bob + breathe - lg * 0.10 - frontK * 0.035
      - landK * 0.03 - sd * 0.05 - windIn * 0.10 - 0.015 * wFwd
      + scHop - scDip * 0.045 - 0.030 * wtLoad + 0.040 * wtPush - 0.026 * (this._swRec || 0)
      - (swVar ? swVar.dip : 0);   /* v1.28.83 — 샷별 크라우치/딥 */
    this.body.position.z = lg * 0.20 + sd * 0.08 + 0.085 * wShift + 0.075 * scW * scTl
      - 0.045 * scW * (1 - scTl) + 0.05 * defPush + 0.055 * wFollow + 0.065 * undK - 0.050 * wtLoad + 0.045 * wtPush;

    // 전체 몸 기울기 — 가속/감속 스프링(오버슈트 후 감쇠)
    const leanT = runK * 0.075 + lg * 0.14 + landK * 0.13 * landImp + backK * -0.06 + 0.055 * wFwd - 0.035 * wBack
      + frontK * 0.05 + 0.05 * scW * scTl - 0.04 * scW * (1 - scTl) + 0.18 * defK - 0.22 * jArch
      - 0.030 * wtLoad + 0.055 * wtPush
      + (swVar ? swVar.crunch : 0)   /* v1.28.83 — 샷별 전경 크런치/아치 */
      + 0.26 * sd + 0.10 * Math.max(0, sideDef)
      + 0.06 * serveK + 0.12 * recvK + 0.12 * wFollow + 0.10 * undK * (1 - 0.6 * Math.min(1, sideDef))
      - 0.08 * Math.min(1, sideDef);   // v1.28.57 — 사이드 수비는 상체를 덜 숙이고 옆으로 기입니다
    this.lean = this._spr('lean', leanT, 2.7, 0.5, dt);
    /* v1.28.76 — 스윙 후 착지 복원(감쇠 settle): 스윙이 끝나는 순간 무게중심이 살짝 가라앉았다 올라오듯 부드럽게 정착 */
    this._swRec = Math.max(0, (this._swRec || 0) - dt * 2.8);
    /* v1.18 — 몸 기울기를 전신에 그대로 주면 몸을 축으로 발이 공중/지하로 돌아갑니다.
     *  실제 선수도 골반은 수직에 가깝고 가슴이 앞으로 숙으므로, 기울기의 35%만
     *  몸 전체에 주고 나머지는 척추(위 torso.rotation.x)로 넘깁니다. */
    this.body.rotation.x = this.lean * 0.35 + this.pitchDyn * 0.50 + 0.045 * this._swRec;
    this.body.rotation.z = -side * 0.020 - Math.cos(this.gait * 0.5) * 0.018 * runK
      - this.sideDir * 0.055 * this.sideK + sDir * 0.05 * sideDef + slideArm * 0.10 * sd
      + this.bank * 0.50;   /* v1.28.76 — 이동 뱅크 · v1.28.76 — 몸통 0.55→0.50(자연스러운 기울기) */

    if (s.faceYaw != null) this.root.rotation.y = s.faceYaw;
    /* v1.17 — 수비 자세에서는 상체를 숙인 만큼 목을 앞으로 내밀어
     *  시선이 셔틀과 상대 라켓에 머물게 합니다(어깨보다 머리가 앞). */
    this.head.position.z = 0.02 * defK;
    this.head.position.y = 0.545 - 0.022 * defK;      // 수비에서는 목을 살짝 숙여 어깨에 앉힘

    // ---- 골반 ↔ 흉추 분리 ----
    //  골반은 걸음에 맞춰 먼저 돌고, 흉추는 반 박자 늦게 따라옵니다.
    //  v1.16 — 스매시 로딩은 골반이 사이드로 돌고(오른 엉덩이 뒤로), 임팩트에서 정면으로 풀립니다
    /* v1.28.21 — 서브 골반: 백핸드 서브에서 몸을 옆으로(라켓 어깨가 네트 쪽) 돌립니다.
     *  예전에는 골반 -0.30·어깨 +0.42가 상쇄되어 월드 어깨선이 5°밖에 안 돌았습니다. */
    const pelvisT = -sw * 0.10 * runK + side * 0.03 - lg * 0.10
      + scW * (-0.40 + 0.52 * scTl) + 0.04 * serveK
      + (this.swingState ? 0 : -0.28 * overK);   // v1.28.62 — 오버헤드 스매시 준비 힙턴(⇄ 우측 코킹 유지)
    this.pelvis = this._spr('pelvis', pelvisT, 3.4, 0.8, dt);
    // (골반 코일은 아래 코일링 계산 뒤에 더해 회전시킵니다)

    /* ---------------- 팔 (왼팔 = 라켓 반대쪽 균형) ----------------
     *  v1.17 — 실제 단식 실루엣에 맞춰 '준비자세'와 '수비자세'를 따로 잡습니다.
     *   · 준비: 비라켓 팔은 힘을 뺀 채 몸 앞·옆에 살짝 대고 손은 허리 높이
     *   · 수비: 팔을 앞·바깥으로 열어 좌우 스매시에 균형을 잡는 자세 */
    const L = _lrp;
    let rsx = -0.34 - runK * 0.18, rsz = 0.30, rex = -0.92, rsyA = 0;   /* v1.28.83 — 균형(왼)팔 어깨 수평(rsy): 대칭 포즈용 */
    rsx += -sw * stride * 0.85 + lg * 0.22;          // 걸음 반대 스윙
    rsz += -sp * 0.30 - lg * 0.42;
    rex += -runK * 0.20 - lg * 0.25;
    // v1.16 — 네트 앞에서는 라켓 팔과 반대 팔을 앞뒤로 열어 균형을 잡고,
    //  스매시 로딩에서는 셔를 가리키듯 왼팔을 위로 듭니다(투구 리듬).
    //  v1.18 — 네트 앞 비라켓 팔은 몸 뒤·옆으로 열어(균형) 라켓 팔과 반대 방향
    rsx += 0.22 * frontK - scW * (1 - scTl) * 0.55;
    rsz += 0.30 * frontK;
    rex += -0.10 * frontK + scW * (1 - scTl) * 0.30;
    // v1.16 — 사이드 런지에서는 반대쪽 팔을 옆으로 열어 균형을 잡습니다
    if (this.sideK > 0.01) {
      rsz += 0.55 * this.sideK; rsx += 0.08 * this.sideK; rex += 0.16 * this.sideK;
    }
    if (s.serveHold) {
      /* v1.26.0 — 비라켓(왼)손으로 셔틀콕 깃털을 쥐고 내려간 라켓 면 바로 위·앞에 댑니다.
       *  라켓 헤드(y≈0.90m · 몸 앞 0.57m)보다 13cm 위, 손끝은 면 바로 앞 →
       *  숏서브는 이 자리에서 손목으로 톡 밀어 넘깁니다. */
      /* v1.26.0 (사용자 피드백) — 왼팔을 길게 뻗어 두지 않고, 라켓 손 높이(1.00m)에
       *  맞춘 1.05m·몸 앞 0.48m 로 살짝 굽혀(전완 137°) 셔틀을 듭니다.
       *  두 손이 몸 앞에서 같은 높이·서로 다른 x 로 놓여 팔이 자연스러운 삼각을 이룹니다. */
      rsx = -0.75; rsz = -0.50; rex = -0.75;
    } else if (!this.swingState) {
      // 준비자세: 어깨에서 살짝 앞으로, 팔꿈치 20~25°만 굽힘
      /* v1.28.2 — 직접 플레이해 보니 준비 자세에서 비라켓(왼)팔이 허리 높이로
       *  늘어져 '서 있는' 자세처럼 보였습니다. 실제 준비 자세처럼 팔을 조금 더
       *  들고(손 높이 1.07→1.18m) 앞으로 내밀어 어깨선을 엽니다. */
      const rK = readyK * (1 - defK);
      /* v1.29.24 — 기준 영상처럼 비라켓(균형) 팔을 몸 옆 35°로 열어 균형을 잡습니다(팔꿈치 살짝 굽힘) */
      rsx = L(rsx, -0.30, rK); rsz = L(rsz, 0.66, rK); rex = L(rex, -0.34, rK);
      // 수비자세: 앞·바깥으로 열어 균형, 손은 배꼽 높이
      rsx = L(rsx, -0.62, defK); rsz = L(rsz, 0.62, defK); rex = L(rex, -0.55, defK);
    } else {
      /* v1.28.45 — 드라이브·푸시 스윙에서 비라켓(왼)팔을 옆·뒤로 열어 몸통 회전을 받쳐 줍니다.
       *  v1.28.44까지는 스윙 내내 기본값(-0.34/0.30/-0.92)에 멈춰 있어 팔이 축 처져 보였습니다.
       *  스윙 진행(p)에 따라 부드럽게 열였다가 스윙 끝에 준비 자세로 돌아옵니다. */
      const tyB = this.swingState.type;
      if (tyB === 'drive' || tyB === 'push') {
        const pB = Math.min(1, this.swingState.t / this.swingState.dur);
        /* v1.29.24 — 드라이브·푸시 반대(왼)팔 복귀 곡선: 기존엔 목표 0.20 을 0.55 에서 겨우 다가서고
         *  0.68 부터 바로 내려가, 실측 피크가 0.17 밖에 안 됐습니다.
         *  이제 0.44 에 도달(목표 0.21 — 16/s 스무딩 지연 보정) → 팔로우스루 끝(0.76)까지 열어 두었다가
         *  → 1.0 까지 단조 감소로 닫고, 스윙 종료 뒤 준비 자세(−0.30)로 지수 수렴합니다. */
        const wB = Math.sin(Math.min(1, pB / 0.44) * Math.PI * 0.5)
          * (pB < 0.76 ? 1 : Math.max(0, 1 - (pB - 0.76) / 0.24));
        rsx = L(rsx, 0.21, wB); rsz = L(rsz, 0.52, wB); rex = L(rex, -0.55, wB);
      }
    }
    /* v1.25 — 리시브 자세: 비라켓 팔을 몸 앞·옆에 열어 균형을 잡습니다(실제 리시브) */
    if (recvK > 0.01) {
      const w = Math.min(1, recvK) * (rxA ? 1 - rxA.w : 1);
      rsx = rsx * (1 - w) + (-0.54) * w;
      rsz = rsz * (1 - w) + (0.46) * w;
      rex = rex * (1 - w) + (-0.64) * w;
    }
    // v1.18 — 점프 스매시 체공: 비라켓 팔은 셔틀을 가리키듯 위·앞으로 들어 회전 균형을 잡고,
    //  타격 뒤에는 몸 앞으로 내려옵니다(투구 동작의 반대팔).
    /* v1.19 — 이 반대팔 리듬을 지상 오버헤드(클리어·스매시·드롭)에도 적용.
     *  실제 선수는 로딩에서 비라켓 팔을 셔틀 쪽으로 들어 어깨선을 열고,
     *  임팩트에서 그 팔을 아래로 당겨 몸통 회전을 완성합니다. */
    const ovType = this.swingState && (this.swingState.type === 'smash' || this.swingState.type === 'clear'
      || this.swingState.type === 'drop' || this.swingState.type === 'jumpSmash'
      || this.swingState.type === 'jumpCut' || this.swingState.type === 'serveLong');
    if (ovType || (jSw && airK > 0.15)) {
      const aw = Math.min(1, Math.max(airK, ovType ? 1 : 0)) * (rxA ? 1 - rxA.w : 1);
      const spA = Math.min(1, this.swingState.t / this.swingState.dur);
      /* v1.27.1 — 비라켓 팔: 테이크백에서 셔틀을 가리키며 위로 들어 어깨선을 열고(균형),
       *  가속~임팩트(0.40~0.60)에서 아래로 당겨져 몸통 회전을 완성합니다(국제 규정: front arm pulls in). */
      const bhL = !!(this.swingState.backhand && (this.swingState.type === 'smash' || this.swingState.type === 'jumpSmash'));
      /* v1.28.19 — 스매시 비라켓(왼)팔: 로드에서 셔틀 쪽 위·앞으로 뻗어 조준(어깨선 열기) →
       *  가속 구간에서 가슴 앞·왼 옆구리로 강하게 당겨 몸통 회전을 가속(투구 동작의 반대팔).
       *  예전에는 로드에서 수평으로만 들어 '손을 내민' 모양이었습니다. */
      const smL = (this.swingState.type === 'smash' || this.swingState.type === 'jumpSmash') && !bhL;
      /* v1.28.21 — 포핸드 오버헤드(스매시·클리어·드롭) 비라켓(왼)팔을 실제처럼
       *  옷쪽 위로 뻘어 셔틀을 가리킵니다. 예전엔 몸통 비틈림(스매시 -44°)을 계산하지 않고
       *  몸통 기준 위·앞으로만 들어, 월드에서는 얼굴 앞을 가로지르거나 머리 뒤에 묻혔습니다.
       *  이제 스매시 로드에서 왼손이 (+0.35, 1.62, +0.26) — 머리 왼쪽 위에서 조준하는
       *  실제 스매시의 'V' 실루엣이 됩니다. 백핸드는 기존 균형 팔을 유지합니다. */
      const fhOv = !this.swingState.backhand && (smL || this.swingState.type === 'clear'
        || this.swingState.type === 'drop' || this.swingState.type === 'serveLong');
      const holdA = fhOv ? (smL ? 0.34 : (this.swingState.type === 'drop' ? 0.36 : 0.40)) : (this.swingState.type === 'drop' ? 0.36 : 0.40);
      let ldSx, ldSz, ldEx, dcSx, dcSz, dcEx;
      if (fhOv) {
        /* v1.28.24 — 몸통 코일이 -66°로 깊어져(몸이 오른쪽을 향함) 왼팔 조준을 그에 맞춰 재탐색:
         *  월드 손 (0.17, 1.66, 0.28) — 머리 왼쪽 위·앞으로 셔틀을 가리키고 팔꿈치는 살짝 굽힘. */
        ldSx = smL ? -3.00 : (this.swingState.type === 'drop' ? -2.96 : -3.00);
        ldSz = smL ? 0.60 : (this.swingState.type === 'drop' ? 0.56 : 0.60);
        ldEx = -0.55;
        dcSx = 0.05; dcSz = 0.16; dcEx = -2.45;        // 가속~임팩트: 가슴 앞으로 당김
      } else {
        ldSx = -1.42; ldSz = 0.52; ldEx = -0.72;
        dcSx = bhL ? 0.24 : 0.30; dcSz = bhL ? 0.78 : 0.55; dcEx = -1.05;
      }
      /* v1.28.21 — 스윙 시작(준비자세 비라켓 팔 -0.38/0.34/-0.52)에서 로드까지 이어 올리고,
       *  그 뒤 가속~임팩트에서 당김(tuck)으로 smoothstep. 예전엔 스윙 첫 프레임에 목표가
       *  가속용 값 (0.05, 0.16, -2.45) 으로 튀어, 왼팔꿈치가 한 프레임에 26~75° 꺾였습니다. */
      const R0x = -0.38, R0z = 0.34, R0e = -0.52;
      let tSx, tSz, tEx;
      if (spA < holdA) {
        const k = Math.sin(Math.min(1, spA / holdA) * Math.PI * 0.5);
        tSx = ldSx * k + R0x * (1 - k); tSz = ldSz * k + R0z * (1 - k); tEx = ldEx * k + R0e * (1 - k);
      } else {
        const kk = Math.min(1, (spA - holdA) / (0.20 + (smL ? 0.02 : 0)));
        const k = kk * kk * (3 - 2 * kk);
        tSx = ldSx * (1 - k) + dcSx * k; tSz = ldSz * (1 - k) + dcSz * k; tEx = ldEx * (1 - k) + dcEx * k;
      }
      /* v1.28.19 — 스매시 팔로스루 후반(0.62→0.82)에는 왼팔을 몸 앞에서 풀어내어
       *  몸 옆·뒤로 흘려보냅니다(라켓 팔과 겹쳐 두 손으로 쥔 것처럼 보이지 않게). */
      const relA = smL ? Math.max(0, Math.min(1, (spA - 0.62) / 0.20)) : 0;
      const aSx = tSx * (1 - relA) + 0.58 * relA;
      const aSz = tSz * (1 - relA) + 0.62 * relA;
      const aEx = tEx * (1 - relA) - 0.30 * relA;
      /* v1.28.21 — 하드 대입 → 지수 접근(개시 26/s): 스윙 시작·전환에서 비라켓 팔이 한 컷에 튀지 않습니다. */
      const kRA = 1 - Math.exp(-26 * dt);
      this.armR.shoulder.rotation.x += ((this.armR.shoulder.rotation.x * (1 - aw) + aSx * aw) - this.armR.shoulder.rotation.x) * kRA;
      this.armR.shoulder.rotation.z += ((this.armR.shoulder.rotation.z * (1 - aw) + aSz * aw) - this.armR.shoulder.rotation.z) * kRA;
      this.armR.elbow.rotation.x += ((this.armR.elbow.rotation.x * (1 - aw) + aEx * aw) - this.armR.elbow.rotation.x) * kRA;
    }
    if (rxA) {                                   // 리액션 — 균형 팔
      rsx = rsx * (1 - rxA.w) + rxA.rx * rxA.w;
      rsz = rsz * (1 - rxA.w) + rxA.rz * rxA.w;
      rex = rex * (1 - rxA.w) + rxA.re * rxA.w;
      /* v1.28.83 — 균형(왼)팔 어깨 수평(rsy): 하린 손하트처럼 좌우 대칭 포즈를 만들기 위해
       *  라켓팔의 sy 와 같은 역할의 어깨 y 회전을 균형 팔에도 허용합니다(기본 0 → 기존 동작 불변). */
      if (rxA.rsy != null) rsyA = L(rsyA, rxA.rsy, rxA.w);
    }
    /* v1.25.1 검증용 — 비라켓 팔 목표값을 직접 넣어 볼 수 있게 합니다.
     *  s.armTestR 이 없으면 게임 동작에는 전혀 영향이 없습니다(poseLab 검증용). */
    if (s.armTestR) {
      const a = s.armTestR;
      if (a.rx != null) rsx = a.rx; if (a.rz != null) rsz = a.rz; if (a.re != null) rex = a.re;
    }
    this.armR.shoulder.rotation.x += (rsx - this.armR.shoulder.rotation.x) * (1 - Math.exp(-16 * dt));
    this.armR.shoulder.rotation.z += (rsz - this.armR.shoulder.rotation.z) * (1 - Math.exp(-16 * dt));
    this.armR.elbow.rotation.x += (rex - this.armR.elbow.rotation.x) * (1 - Math.exp(-13 * dt));
    this.armRYaw += (rsyA - this.armRYaw) * (1 - Math.exp(-15 * dt));
    this.armR.shoulder.rotation.y = this.armRYaw;   /* v1.28.83 — 균형 팔 어깨 수평(rsy) */
    /* v1.28.70 — 감정표현(기타 스트럼 · 경례 · 하품 · 트로피 닦기)에서 비라켓 손 회전 */
    this.armR.hand.rotation.x = rxA ? ((rxA.rhand || 0) * rxA.w) : 0;
    /* v1.16 — 전위·사이드 자세에서는 비라켓 팔을 실제처럼 '옆으로 열어 균형' 잡습니다.
     *  v1.17 — 수비 자세에서도 같은 균형 팔을 유지합니다. */
    const balK = Math.max(frontK, this.sideK, defK) * (rxA ? 1 - rxA.w : 1);
    if (balK > 0.01) {
      const bw = Math.max(0, Math.min(1, balK));
      /* v1.18 — 균형 팔은 수평(1.3rad)까지 들지 않습니다. 실제 선수는 팔을
       *  35~50°로 열고 팔꿈치를 살짝 굽혀 손을 몸 앞·옆에 둡니다.
       *  v1.28.5 — 사이드 샤세에서는 팔을 옆으로 더 활짝 펴(sideK 0.7 → 46°)
       *  반대쪽으로 쏠리는 무게중심을 잡습니다("팔을 벌려 균형"). */
      const tShx = -0.34 - this.sideK * 0.24 - defK * 0.24 - Math.max(0, sideDef) * 0.10;
      const tShz = 0.30 + this.sideK * 0.95 + defK * 0.12 + Math.max(0, sideDef) * 0.16;
      const tEl = -0.50 + this.sideK * 0.42 - defK * 0.12 - Math.max(0, sideDef) * 0.10;
      this.armR.shoulder.rotation.x = this.armR.shoulder.rotation.x * (1 - bw) + tShx * bw;
      this.armR.shoulder.rotation.z = this.armR.shoulder.rotation.z * (1 - bw) + tShz * bw;
      this.armR.elbow.rotation.x = this.armR.elbow.rotation.x * (1 - bw) + tEl * bw;
    }
    /* v1.28.6 — 런지: 비라켓(왼)팔을 뒤·바깥으로 펼쳐 앞으로 쏠리는 무게중심을 잡습니다. */
    if (lg > 0.02) {
      const lw = Math.min(1, lg * 1.15) * (rxA ? 1 - rxA.w : 1);
      this.armR.shoulder.rotation.x = this.armR.shoulder.rotation.x * (1 - lw) + 0.46 * lw;
      this.armR.shoulder.rotation.z = this.armR.shoulder.rotation.z * (1 - lw) + 0.42 * lw;
      this.armR.elbow.rotation.x = this.armR.elbow.rotation.x * (1 - lw) + (-0.46) * lw;
    }
    /* v1.29.27 — 🛡 사이드 수비 풀 리치 런지: 비라켓팔을 반대쪽 뒤로 길게 뻗는 '수평 카운터밸런스'.
     *  기준 사진(전위 스쿼시 런지): 공을 치는 라켓팔이 나가는 쪽 반대편으로 비라켓팔을 어깨 높이로
     *  쭉 펴 등 뒤쪽(+반대쪽)에 둡니다 — 기존에는 가슴 앞에서 팔꿈치를 굽힌 귀형(屛) 자세라
     *  무게중심이 나가는 쪽으로만 쏠려 보였습니다.
     *  · 실측(poseLab, 포핸드 골반 0.519): 어깨(-0.49, 0.91, 0.17) → 손 (-0.09, 0.98, -0.15) · 팔 신전 0.52m
     *  · 백핸드는 좌우 미러(어깨 +0.72, 0.79 → 손 +0.23, 0.87, -0.15)
     *  · 가중치 sideDef(스무딩 16/s) 그대로 → 등장·해제가 부드럽게 이어집니다. */
    const sdArmW = Math.max(0, Math.min(1, sideDef)) * (rxA ? 1 - rxA.w : 1);
    if (sdArmW > 0.001) {
      const sdS = sDir >= 0 ? 1 : -1;
      this.armR.shoulder.rotation.x += (0.06 - this.armR.shoulder.rotation.x) * sdArmW;
      this.armR.shoulder.rotation.z += (sdS * 0.80 - this.armR.shoulder.rotation.z) * sdArmW;
      this.armR.shoulder.rotation.y += (sdS * 1.40 - this.armR.shoulder.rotation.y) * sdArmW;
      this.armR.elbow.rotation.x += (-0.08 - this.armR.elbow.rotation.x) * sdArmW;
    }
    /* v1.28.5 — 언더클리어/리프트: 비라켓(왼)팔을 뒤·바깥으로 펼쳐 무게중심을 잡습니다.
     *  상체가 앞으로 쏠리므로 왼손은 허리 뒤·옆에 두고 팔꿈치를 살짝 굽힙니다. */
    if (undK > 0.02) {
      const uw = Math.min(1, undK);
      this.armR.shoulder.rotation.x = this.armR.shoulder.rotation.x * (1 - uw) + 0.62 * uw;
      this.armR.shoulder.rotation.z = this.armR.shoulder.rotation.z * (1 - uw) + 0.56 * uw;
      this.armR.elbow.rotation.x = this.armR.elbow.rotation.x * (1 - uw) + (-0.36) * uw;
    }
    /* v1.18 — 도약 웅크림에서는 비라켓 팔을 앞·위로 들어 셔틀을 조준합니다. */
    if (windIn > 0.15 && !this.swingState) {
      const ww = Math.min(1, windIn);
      this.armR.shoulder.rotation.x = this.armR.shoulder.rotation.x * (1 - ww) + (-1.15) * ww;
      this.armR.shoulder.rotation.z = this.armR.shoulder.rotation.z * (1 - ww) + 0.26 * ww;
      this.armR.elbow.rotation.x = this.armR.elbow.rotation.x * (1 - ww) + (-0.55) * ww;
    }

    // ---- 휴식: 물 마시기 / 수건으로 땀 닦기 ----
    /* v1.29.24 — 실제 선수처럼 다시 만든 휴식 모션
     *  · drink: 비라켓(왼)손으로 250mL 물병을 입 바로 앞까지 올려(어깨 50° 앞 · 팔꿈치 100° 접기)
     *    고개를 젖힌 채 병을 기울여 '꿀꺽 꿀꺽' 2~3번(고개 각도는 아래 머리 섹션의 restDrinkLift)
     *    — 팔이 V자로 꺾이지 않고, 손·물병이 얼굴 옆에서 또렷하게 보입니다.
     *  · wipe: 수건을 쥔 손을 이마 앞으로 들어 이마 → 관자놀이 → 볼/턱 쪽으로 쓱쓱 두 번
     *    내려 닦는 곡선(목 뒤로 꺾임·머리 관통 0) + 고개를 살짝 숙임. */
    let restDrinkLift = 0, restGulp = 0, restWipeAmt = 0, restSweep = 0;
    if (this.restA && !this.swingState) {
      const r = this.restA;
      r.t += dt;
      const k = Math.min(1, r.t / r.dur);
      const sm3 = (t) => t * t * (3 - 2 * t);
      const rise = Math.min(1, k / 0.24);
      const fall = k > 0.78 ? Math.min(1, (k - 0.78) / 0.22) : 0;
      const lift = Math.max(0, sm3(rise) - sm3(fall));
      if (r.kind === 'drink') {
        const holdK = Math.max(0, Math.min(1, (k - 0.26) / 0.08)) * Math.max(0, Math.min(1, (0.78 - k) / 0.08));
        const gulp = holdK * Math.abs(Math.sin(Math.max(0, k - 0.28) * Math.PI * 9));
        restDrinkLift = lift; restGulp = gulp;
        /* 팔: A0(내림) → A1(물병을 입 앞까지) 보간. [sx,sy,sz,ex,hx,hz,bz] */
        const A0 = REST_POSE.drink0, A1 = r.tuneD || REST_POSE.drink1;
        this.armR.shoulder.rotation.x = A0[0] + (A1[0] - A0[0]) * lift - gulp * 0.03;
        this.armR.shoulder.rotation.y = A0[1] + (A1[1] - A0[1]) * lift;
        this.armR.shoulder.rotation.z = A0[2] + (A1[2] - A0[2]) * lift;
        this.armR.elbow.rotation.x = A0[3] + (A1[3] - A0[3]) * lift - gulp * 0.05;
        this.armR.hand.rotation.x = A0[4] + (A1[4] - A0[4]) * lift;
        this.armR.hand.rotation.z = A0[5] + (A1[5] - A0[5]) * lift;
        this.bottleProp.rotation.z = A0[6] + (A1[6] - A0[6]) * lift + gulp * 0.10;   /* 캡(-X)이 입으로 → 바닥이 위로 기울며 마심 */
        this.bottleProp.rotation.x = 0;
        this.restLean = 0.16 * lift;
      } else {
        const w0 = Math.min(1, k / 0.20);
        const wEnd = k > 0.86 ? Math.max(0, (1 - k) / 0.14) : 1;
        const w = sm3(w0) * wEnd;                                   /* 손을 이마로 올렸다 내리는 가중치 */
        const active = k > 0.20 && k < 0.86 ? Math.min(1, (k - 0.20) / 0.06) * Math.min(1, (0.86 - k) / 0.08) : 0;
        const a01 = (k - 0.20) / 0.66;                             /* 0 → 1 진행(이마 → 볼/턱) */
        const sw = Math.sin(Math.max(0, k - 0.20) * Math.PI * 4) * active;   /* 좌우 스윕 2회 */
        const down = Math.sin(Math.max(0, Math.min(1, a01)) * Math.PI);      /* 내려가는 곡선 */
        restWipeAmt = w; restSweep = sw;
        const W0 = REST_POSE.wipe0, W1 = r.tuneW || REST_POSE.wipe1;
        this.armR.shoulder.rotation.x = W0[0] + (W1[0] - W0[0]) * w - down * 0.13 * w;
        this.armR.shoulder.rotation.y = W0[1] + (W1[1] - W0[1]) * w + sw * 0.24 * w;
        this.armR.shoulder.rotation.z = W0[2] + (W1[2] - W0[2]) * w + sw * 0.15 * w;
        this.armR.elbow.rotation.x = W0[3] + (W1[3] - W0[3]) * w + down * 0.30 * w;
        this.armR.hand.rotation.x = W0[4] + (W1[4] - W0[4]) * w;
        this.armR.hand.rotation.z = W0[5] + (W1[5] - W0[5]) * w;
        this.towelProp.rotation.z = (W1[6] || 0) * w + sw * 0.16 * w;
        this.restLean = 0.12 * w;
      }
      if (k >= 1) {
        this.restA = null;
        this.bottleProp.visible = false;
        this.towelProp.visible = false;
        this.bottleProp.rotation.set(0, 0, 0);
        this.towelProp.rotation.set(0, 0, 0);
        this.armR.hand.rotation.set(0, 0, 0);
        this.restLean = 0;
        restDrinkLift = 0; restGulp = 0; restWipeAmt = 0; restSweep = 0;
      }
    }

    /* ---------------- 라켓 팔 (오른팔, 월드 -x) ---------------- */
    //  기본은 '가슴 앞에 라켓을 세운 준비 자세'
    //  prep(0..1) — 상대 코트에서 공이 올라오면 미리 라켓을 뒤로 세워 둡니다(테이크백)
    const prep = Math.max(0, Math.min(1, s.prep || 0));
    /* v1.27.1 — 스윙 후 '별도 팔로우스루 블렌딩'(aft)을 없앴습니다.
     *  예전에는 스윙이 끝나는 순간 팔이 곧장 +0.34(뒤·아래)로 튀어 준비자세로 돌아가
     *  복귀 동작이 끊겨 보였습니다. 이제 각 구질 궤적이 fEnd~1 구간에서
     *  준비자세로 자연스럽게 되돌아옵니다. */
    const aft = 0;
    const breath2 = Math.sin(this.idleT * 1.8) * 0.035 * calm;
    /* v1.17 — 라켓을 '몸 앞 공간'에 세우는 실제 준비·수비 자세.
     *  · 준비: 오른 손은 오른 허리 옆, 라켓 헤드는 가슴 앞으로 45°
     *  · 수비: 팔꿈치를 몸에 붙이고 손은 배 앞, 헤드는 허리~명치 높이에서
     *    살짝 위를 봅니다(내려오는 스매시를 바로 밑에서 걷어올릴 수 있게)
     *  byw(손목 비틀기)로 라켓 헤드를 몸 앞 가운데로 돌립니다(예전에는 가슴을
     *  가로질러 반대 어깨를 덮었습니다). */
    const rK2 = readyK * (1 - defK);
    let sx = -0.46, sz = -0.30, ex = -0.88, wr = 0.10, byw = 0.0;
    /* v1.19 — 어깨 수평축(안쪽/바깥돌림) 기본값. 준비는 0, 수비는 살짝 감고,
     *  전위는 라켓을 몸 앞 가운데로, 사이드 수비는 나가는 쪽으로 엽니다. */
    let syA = 0.02;
    /* v1.26.1 — 준비자세 라켓을 얼굴 앞이 아니라 라켓 쪽(오른쪽) 어깨 앞으로.
     *  v1.26까지는 손이 몸 가운데(x -0.06m)로 와서 라켓 헤드가 얼굴 바로 앞(y 1.51m)을
     *  가로질렀습니다 — 몸이 비틀어져 보이는 원인 중 하나였습니다.
     *  이제 어깨를 살짝 내리고(sy -0.32) 손목을 바깥으로(byw -0.35) 돌려
     *  라켓 헤드를 오른 어깨 앞(x -0.43m · y 1.54m · 앞 0.34m)에 세웁니다. */
    syA = L(syA, -0.32, rK2);
    syA = L(syA, -0.08, defK);
    if (frontK > 0.01) syA = L(syA, 0.26, Math.min(1, frontK));
    if (sideDef > 0.005) syA = L(syA, (sDir >= 0 ? 0.38 : -0.26), Math.min(1, sideDef));
    if (sd > 0.02) syA = L(syA, (slideArm >= 0 ? 0.34 : -0.24), Math.min(1, sd));
    if (s.serveHold) syA = -0.20;
    sx = L(sx, -0.72, rK2); sz = L(sz, 0.10, rK2); ex = L(ex, -1.00, rK2);
    wr = L(wr, 0.04, rK2); byw = L(byw, -0.35, rK2);
    // 수비자세 — 준비자세 위에 덮어쓥니다 (팔꿈치는 몸 앞, 손·라켓 헤드는 배~무릎 앞 낮게)
    /* v1.28.52 — 실제 수비 준비(코칭 영상): 라켓을 몸 앞 멀리 뻗어 들지 않고 팔꿈치를 몸 옆·앞에
     *  둔 채 손은 배 앞, 라켓 헤드는 무릎~허리 높이로 낮춥니다(내려오는 스매시 바로 밑에서 걷어올림). */
    sx = L(sx, -0.26, defK); sz = L(sz, 0.20, defK); ex = L(ex, -1.14, defK);
    wr = L(wr, -0.10, defK); byw = L(byw, 0.22, defK);
    let rollT = -0.10 + 0.16 * rK2 + 0.60 * defK;            // 라켓 면 회전(손목 회내/회외)
    /* v1.18 — 사이드 수비 라켓: 몸 앞에서 나가는 쪽으로 팔을 뻗습니다.
     *  포핸드는 팔을 옆으로 뻗어 면을 세우고, 백핸드는 몸 앞을 가로질러 뻗습니다.
     *  (실제 수비는 팔을 거의 편 채 공 밑으로 들어가 블록합니다) */
    /* v1.28.57 — 사이드 수비 라켓 팔: 몸 바깥·앞·낮게 길게 뻗습니다(양손 대칭).
     *  · 포핸드(-x): 어깨 -0.94/0.56 · 팔꿈치 -0.18(거의 폄) · 손 (-0.90, 0.62, 0.21) → 라켓 헤드 (-1.29, 0.82, 0.45)
     *  · 백핸드(+x): 몸 앞을 가로질러 어깨 -1.56/-0.70 · 팔꿈치 -0.06 · 손 (0.76, 0.73, 0.32) → 헤드 (1.16, 0.99, 0.47)
     *  v1.28.57은 백핸드 팔이 몸 앞에 숨고(sx -1.05) 라켓 면이 아래를 향해(n -0.83) 3인칭에서 잘 안 보였습니다.
     *  이제 좌우 도달 |x| 1.29 / 1.16 m 로 대칭이고, 면 법선이 앞·위(0, 0.45, 0.89)를 향합니다. */
    if (sideDef > 0.005) {
      const w = Math.min(1, sideDef);
      const d = sDir >= 0 ? 1 : -1;
      const hk = Math.max(0, Math.min(1, this.sideDefHigh || 0));
      /* v1.29.28 — 승우 님 제보("사이드 수비 라켓이 너무 들려있지 않아?"):
       *  · 낮은 타점(hk 0): 라켓 헤드를 어깨선 '아래'(허리~아랫가슴)에 두고 라켓 면을 네트 쪽(+z)으로 세운 블록 자세.
       *    라켓팔은 나가는 쪽 옆·앞으로 뻗되 위로 들지 않습니다(FH sx -0.94 · BH sx -1.56 — v1.28.57 낮은 수비 기준).
       *  · 진짜 높은 공(hk 1): 셔틀이 높게 들어올 때만 팔을 올려 풀 리치(v1.29.27 오버헤드 블록).
       *  · 두 목표를 hk 로 보간 → 낮은 스매시 수비는 낮게, 높은 공은 높게. */
      const lo = d > 0
        ? { sx: -1.24, sz: 0.50, sy: 0.38, ex: -0.16, wr: 0.20, byw: -0.46, roll: 2.00 }
        : { sx: -1.56, sz: -0.70, sy: 0.16, ex: -0.06, wr: 0.40, byw: -0.26, roll: -2.00 };
      const hi = d > 0
        ? { sx: -2.05, sz: 0.22, sy: 0.40, ex: -0.12, wr: 0.15, byw: -0.40, roll: 2.00 }
        : { sx: -1.66, sz: -0.70, sy: 0.16, ex: -0.06, wr: 0.20, byw: -0.26, roll: -2.00 };
      const tg = {
        sx: lo.sx + (hi.sx - lo.sx) * hk, sz: lo.sz + (hi.sz - lo.sz) * hk, sy: lo.sy + (hi.sy - lo.sy) * hk,
        ex: lo.ex + (hi.ex - lo.ex) * hk, wr: lo.wr + (hi.wr - lo.wr) * hk, byw: lo.byw + (hi.byw - lo.byw) * hk,
        roll: lo.roll + (hi.roll - lo.roll) * hk,
      };
      sx = L(sx, tg.sx, w); sz = L(sz, tg.sz, w); syA = L(syA, tg.sy, w); ex = L(ex, tg.ex, w);
      wr = L(wr, tg.wr, w); byw = L(byw, tg.byw, w); rollT = L(rollT, tg.roll, w);
      /* 라켓 면이 네트(+z)쪽을 향하도록 낮은 자세에서 살짝 더 세워 줍니다(검증: 법선 z ≥ 0.4) */
    }
    /* v1.18 — 슬라이딩: 라켓을 나가는 쪽으로 낮게 뻗어 셔틀 밑으로 들어갑니다. */
    if (sd > 0.02) {
      const w = Math.min(1, sd);
      const d = slideArm >= 0 ? 1 : -1;
      const tg = d > 0
        ? { sx: -0.95, sz: 0.52, ex: -0.12, wr: 0.30, byw: -0.22, roll: 0.46 }
        : { sx: -1.02, sz: -0.34, ex: -0.16, wr: 0.26, byw: 0.32, roll: -0.36 };
      sx = L(sx, tg.sx, w); sz = L(sz, tg.sz, w); ex = L(ex, tg.ex, w);
      wr = L(wr, tg.wr, w); byw = L(byw, tg.byw, w); rollT = L(rollT, tg.roll, w);
    }
    /* v1.17 — 수비 자세에서는 큰 테이크백을 하지 않습니다(빠른 공은 그 자리에서
     *  받아냅니다). prep 을 수비 강도만큼 줄여 라켓이 몸 앞에 머물게 합니다. */
    /* v1.29.28 — 사이드 수비 중에는 테이크백(prep)을 꺼서 라켓팔이 위로 들리지 않게 합니다(낮은 블록 자세 유지) */
    const sdGuard = Math.max(0, Math.min(1, sideDef));
    const prepK = prep * (1 - 0.85 * defK) * (1 - 0.92 * sdGuard);
    sx += -breath2 - runK * 0.10 + sp * 0.10 - prepK * 0.78;
    sz += -runK * 0.05 - prepK * 0.30;
    ex += -runK * 0.10 - lg * 0.12 - prepK * 0.52;
    /* v1.16 — 네트 앞(전위) 낮은 준비: 라켓을 가슴~네트 높이 앞에 세우고
     *  면을 살짝 열어 두어 즉시 푸시·헤어핀이 가능하게 합니다.
     *  v1.18 — 실제 네트 앞 자세로 다시 잡았습니다: 라켓 헤드는 네트 테이프 높이,
     *  팔꿈치는 어깨 앞으로 세우고(손목만 내리는 게 아님), 얼굴을 가리지 않게
     *  헤드를 라켓 쪽으로 비켜 몸 앞 공간에 둡니다. */
    if (frontK > 0.01) {
      const fw = Math.min(1, frontK);
      sx = L(sx, -1.26, fw); sz = L(sz, 0.22, fw); ex = L(ex, -0.62, fw);
      wr = L(wr, 0.10, fw); byw = L(byw, -0.10, fw); rollT = L(rollT, 0.30, fw);
      /* 네트 런지에서는 팔꿈치를 펴고 라켓을 네트 쪽으로 내민다(헤어핀·푸시) */
      const fl = Math.min(1, fw * lg * 1.3);
      if (fl > 0.01) {
        sx = L(sx, -1.74, fl); sz = L(sz, 0.10, fl); ex = L(ex, -0.20, fl);
        wr = L(wr, 0.24, fl); rollT = L(rollT, 0.16, fl);
      }
    }
    /* v1.16 — 사이드 수비·드라이브: 포핸드 쪽이면 라켓 팔을 몸 옆으로 길게 뻗고,
     *  백핸드 쪽이면 몸 앞을 가로질러 뻗습니다. */
    /* v1.25 — 런지에서는 라켓팔을 앞으로 내밀어 셔틀을 받습니다.
     *  (실제 전위 런지는 라켓팔을 뻗어 타점을 앞에 두고, 네트 앞이면 더 길게) */
    if (lg > 0.02) {
      const w = Math.min(1, lg) * (1 - Math.min(1, frontK)) * (1 - sdGuard);   /* v1.29.28 — 사이드 수비 자세가 우선 */
      sx = L(sx, -0.92, w); sz = L(sz, 0.16, w); ex = L(ex, -0.52, w);
      wr = L(wr, 0.24, w); rollT = L(rollT, 0.20, w); syA = L(syA, 0.14, w);
    }
    if (this.sideK > 0.01) {
      const sArm = this.sideK;
      if (this.sideDir < 0) {
        sz += 0.95 * sArm; sx += -0.16 * sArm; ex += 0.42 * sArm; wr += 0.14 * sArm;
        rollT += 0.22 * sArm;
      } else {
        sz -= 0.30 * sArm; sx += 0.10 * sArm; ex += 0.55 * sArm; wr += 0.30 * sArm;
        rollT -= 0.30 * sArm;
      }
    }
    if (s.serveHold) {
      /* v1.26.0 — 실제 백핸드 숏서브 준비 자세(프로 선수 실루엣).
       *  · 그립 손(라켓 손목)은 명치 앞 y≈1.13m · 몸 앞 0.20m, 팔꿈치는 살짝 들어
       *    옆으로 벌립니다(어깨 높이).
       *  · 라켓 헤드는 그립 손목보다 23cm 아래(y≈0.90m)로 내려가 27° 하향,
       *    얼굴은 위·앞을 봅니다(셔틀을 떠받는 면). => '라켓 면이 내려간' 자세.
       *  · v1.25.1은 라켓 헤드가 손목보다 25cm 위(가슴 높이)에 떠 있었습니다. */
      const w = Math.min(1, serveK);
      /* v1.26.0 (사용자 피드백) — 오른팔(라켓 팔)이 어깨 높이까지 접혀 올라가 있고
       *  왼팔만 길게 뻗어 양팔이 따로 놀았습니다. 이제
       *   · 팔꿈치를 1.30m → 1.13m 로 내려 어깨 밑에 자연스럽게 걸치고
       *   · 전완~상완 각을 126° → 88° 대신 '수직으로 늘어뜨린 90°' 로 두어 몸 앞에서
       *     여유 있게 굽히며, 손목(1.00m)은 명치 아래·몸 앞 0.29m 에 둡니다.
       *   · 셔틀 든 왼손(1.05m · 몸 앞 0.48m)과 높이 5cm 차이 — 두 팔이 몸 앞에서
       *     자연스러운 삼각을 이룹니다. */
      sx = L(sx, 0.25, w); sz = L(sz, 0.65, w); ex = L(ex, -1.60, w);
      wr = L(wr, 1.40, w); byw = L(byw, -0.45, w); rollT = L(rollT, -1.90, w);
      syA = L(syA, 0.05, w);
    }
    /* v1.25 — 리시브: 라켓을 네트 높이 가슴 앞에 세워 빠른 전진·리프트에 대비합니다.
     *  (어깨는 살짝 열고 손목은 중간, 팔꿈치는 굽혀 몸 가까이 — 실제 리시브) */
    if (recvK > 0.01) {
      const w = Math.min(1, recvK);
      sx = L(sx, -1.00, w); sz = L(sz, 0.20, w); ex = L(ex, -0.88, w);
      wr = L(wr, 0.16, w); byw = L(byw, -0.06, w); rollT = L(rollT, 0.32, w);
      syA = L(syA, 0.18, w);
    }
    /* v1.18 — 점프 스매시 도약 직전(웅크림)에는 라켓을 머리 뒤로 세우는
     *  트로피 자세를 만듭니다(실제 선수가 도약 전에 라켓을 뒤로 감아 둡니다). */
    if (windIn > 0.15 && !this.swingState) {
      const ww = Math.min(1, windIn) * 0.92;
      sx = L(sx, -2.15, ww); sz = L(sz, -0.72, ww); ex = L(ex, -1.62, ww);
      wr = L(wr, 1.28, ww); byw = L(byw, 0.0, ww); rollT = L(rollT, 0.42, ww);
    }
    /* v1.28.62 — 오버헤드 스매시 준비(높은 공이 머리 위로 오면): 낮은 수비·언더 자세를 거두고
     *  라켓을 어깨 높이 옆·뒤로 세운 ㄴ자 트로피 자세를 만듭니다. 스윙이 시작되면 스윙 궤적이 덮어씁니다. */
    if (overK > 0.02 && !this.swingState) {
      /* 스매시 트로피 ㄴ자(p0.30)와 같은 팔 목표: 라켓을 어깨 옆·뒤로 들고 전완을 수직으로 세웁니다. */
      const ow = Math.min(1, overK) * 0.92;
      sx = L(sx, -1.57, ow); sz = L(sz, 1.50, ow); ex = L(ex, -1.50, ow);
      wr = L(wr, 1.40, ow); byw = L(byw, 0.0, ow); rollT = L(rollT, 2.10, ow);
      syA = L(syA, 0.35, ow);
    }
    /* v1.29.24 — 휴식 중 라켓 팔은 허리 옆에서 힘을 뺍니다(물 마시는 동안 라켓을 옆에 자연스럽게 내림) */
    if (this.restA && !this.swingState) {
      const rr = this.restA;
      const rw = Math.min(1, rr.t / 0.30) * (rr.t > rr.dur - 0.34 ? Math.max(0, (rr.dur - rr.t) / 0.34) : 1);
      if (rw > 0.001) {
        sx = L(sx, 0.16, rw); sz = L(sz, -0.30, rw); ex = L(ex, -0.46, rw);
        wr = L(wr, 0.34, rw); rollT = L(rollT, -0.16, rw); byw = L(byw, 0.08, rw); syA = L(syA, 0.04, rw);
      }
    }
    let yawT = byw;
    if (this.swingState) {
      const st = this.swingState;
      st.t += dt;
      /* v1.28.91 — [스윙 싱크] impactAt 이 주어졌으면 임팩트 프레임(포즈 = hitP)이 정확히 그 시각에 오도록
       *  구간별 시간 매핑(백스윙 0→impactAt 이 hitP · 팔로우스루 impactAt→dur 이 hitP→1).
       *  impactAt 이 없으면 기존처럼 선형( t / dur ). */
      let p;
      if (st.impactAt > 0 && st.impactAt < st.dur - 0.02) {
        const hp = st.hitP || 0.6;
        p = st.t <= st.impactAt ? hp * (st.t / st.impactAt) : hp + (1 - hp) * ((st.t - st.impactAt) / (st.dur - st.impactAt));
      } else {
        p = st.t / st.dur;
      }
      p = Math.max(0, Math.min(1, p));
      st.p = p;   /* v1.28.91 — 검증용: 현재 스윙 포즈 파라미터(임팩트 프레임 = hitP) */
      /* v1.28.26 — 스윙 옵션 객체 매 프레임 할당 → 모듈 버퍼 재사용 */
      const po = _swPo; po.backhand = st.backhand; po.fake = st.fake; po.cross = !!st.cross;
      // 키네마틱 체인 — v1.27.1: 팔꿈치가 먼저 앞으로 나오고(elbow leads) 손목은 반 박자 늦게
      // 따라와 채찍처럼 풀립니다.
      const pose = this._swingPose(st.type, p, po, this._swPose);
      /* v1.28.6 — 백핸드 드롭은 손목·팔꿈치 시차를 줄여(0.022→0.012) 채찍질 대신
       *  부드럽게 감속해 떨어뜨립니다. */
      /* v1.28.19 — 스매시 채찍(whip): 가속 구간에서 팔꿈치가 어깨보다 먼저 앞으로 나오고
       *  손목은 한 박자 뒤따라와 정타 직전에 폭발적으로 풀립니다(엘보 +0.026 · 손목 -0.030). */
      const smWhip = (st.type === 'smash' || st.type === 'jumpSmash') && !st.backhand && !st.fake;
      const lagK = (st.type === 'drop' && st.backhand && !st.fake) ? 0.012 : 0.022;
      const elbowPose = this._swingPose(st.type, p + (smWhip ? 0.026 : lagK), po, this._swElb);
      const wristPose = this._swingPose(st.type, p - (smWhip ? 0.030 : lagK), po, this._swWri);
      sx = pose.sx; sz = pose.sz;
      ex = elbowPose.ex; wr = wristPose.wr; rollT = pose.roll; yawT = (pose.byw == null ? 0 : pose.byw);
      if (pose.sy != null) syA = pose.sy;
      /* v1.28.52 — 사이드 수비 스윙(리프트·언더): 상체를 숙인 사이드 런지에서 팔을 옆·앞으로 낮게
       *  뻗어 받아넘깁니다(포핸드는 라켓 쪽으로, 백핸드는 몸 앞을 가로질러). */
      if (sideDef > 0.01 && (st.type === 'lift' || st.type === 'under') && !st.fake) {
        const wS = Math.min(1, sideDef) * Math.sin(Math.min(1, p / 0.62) * Math.PI * 0.5)
          * (p < 0.80 ? 1 : Math.max(0, 1 - (p - 0.80) / 0.20));
        if (sDir >= 0) {
          sx = L(sx, -1.30, wS); sz = L(sz, 0.42, wS); ex = L(ex, -0.20, wS); wr = L(wr, 0.42, wS);
          rollT = L(rollT, 0.44, wS); yawT = L(yawT, -0.16, wS); syA = L(syA, 0.38, wS);
        } else {
          sx = L(sx, -1.02, wS); sz = L(sz, -0.50, wS); ex = L(ex, -0.24, wS); wr = L(wr, 0.40, wS);
          rollT = L(rollT, -0.36, wS); yawT = L(yawT, 0.34, wS); syA = L(syA, -0.26, wS);
        }
      }
      if (p >= 1) this.swingState = null;
    } else if (aft > 0) {
      // 팔로우스루 → 낮고 넓은 와이드 준비 자세로 자연스럽게 흘러내립니다
      sx = sx * (1 - aft) + 0.34 * aft;
      sz = sz * (1 - aft) + 0.52 * aft;
      ex = ex * (1 - aft) + -0.78 * aft;
    }
    if (rxA) {                                   // 리액션 — 라켓 팔
      sx = sx * (1 - rxA.w) + rxA.lx * rxA.w;
      sz = sz * (1 - rxA.w) - rxA.lz * rxA.w;
      ex = ex * (1 - rxA.w) + rxA.le * rxA.w;
      wr = wr * (1 - rxA.w) + (rxA.lw == null ? 0.18 : rxA.lw) * rxA.w;
      /* v1.28.70 — 감정표현·세리머니의 손목 면(lroll)·손목 비틀기(ly)·어깨 수평(sy) */
      if (rxA.lroll != null) rollT = L(rollT, rxA.lroll, rxA.w);
      if (rxA.ly != null) yawT = L(yawT, rxA.ly, rxA.w);
      if (rxA.sy != null) syA = L(syA, rxA.sy, rxA.w);
    }
    // 슬라이딩·런지 중 균형
    if (sd > 0.02) {
      // 슬라이딩: 비라켓 팔은 뒤·옆으로 뻗어 균형을 잡습니다(먼 셔틀에 몸이 쏠리지 않게)
      this.armR.shoulder.rotation.x += ((0.28 + sd * 0.18) - this.armR.shoulder.rotation.x) * (1 - Math.exp(-14 * dt));
      this.armR.shoulder.rotation.z += ((0.10 + sd * 0.42) - this.armR.shoulder.rotation.z) * (1 - Math.exp(-14 * dt));
      this.armR.elbow.rotation.x += ((-0.42 - sd * 0.16) - this.armR.elbow.rotation.x) * (1 - Math.exp(-12 * dt));
    }
    /* v1.17 검증용 — 자세 실측(poseLab)에서 팔 목표값을 직접 넣어 볼 수 있게 합니다.
     *  s.armTest 가 없으면 실제 게임 동작에는 전혀 영향이 없습니다. */
    if (s.armTest) {
      const a = s.armTest;
      if (a.sx != null) sx = a.sx; if (a.sz != null) sz = a.sz;
      if (a.ex != null) ex = a.ex; if (a.wr != null) wr = a.wr;
      if (a.byw != null) yawT = a.byw; if (a.roll != null) rollT = a.roll;
      if (a.sy != null) syA = a.sy;
    }
    // 어깨 → 팔꿈치 → 손목 순서로 시차를 두고 따라옵니다 (끈적한 인형 느낌 제거)
    /* v1.26 검증용 — 라켓 팔 관절값을 직접 넣어 자세를 실측(poseLab armTestL).
     *  s.armTestL 이 없으면 게임 동작에는 전혀 영향이 없습니다. */
    if (s.armTestL) {
      const a = s.armTestL;
      if (a.sx != null) sx = a.sx; if (a.sz != null) sz = a.sz; if (a.ex != null) ex = a.ex;
      if (a.wr != null) wr = a.wr; if (a.roll != null) rollT = a.roll;
      if (a.yaw != null) yawT = a.yaw; if (a.sy != null) syA = a.sy;
      // 실측은 목표값을 바로 쓰도록 스무딩을 건너뜁니다
      this.armL.shoulder.rotation.x = sx;
      this.armL.shoulder.rotation.z = -sz;
      this.armYaw = syA; this.armL.shoulder.rotation.y = syA;
      this.armL.elbow.rotation.x = ex;
      this.armL.hand.rotation.x = wr;
      this.armL.hand.rotation.z = rollT;
      this.racketYaw = yawT; this.armL.hand.rotation.y = yawT;
    }
    /* v1.28.25 — 스윙 종료 직후 팔 스무딩 속도를 한 컷에 떨어뜨리지 않고(~9/s) 약 0.17초에 걸쳐
     *  서서히 낮춥니다(종료 순간 팔·손목 속도가 14.9→2.9°/f 로 뚝 끊기던 것 완화). */
    if (this.swingState) this.aftK = 1;
    else this.aftK = (this.aftK || 0) * Math.exp(-6 * dt);
    const aK = this.aftK;
    const kSh = 1 - Math.exp(-(15 + 11 * aK) * dt);
    const kEl = 1 - Math.exp(-(11 + 9 * aK) * dt);
    const kWr = 1 - Math.exp(-(9 + 21 * aK) * dt);
    this.armL.shoulder.rotation.x += (sx - this.armL.shoulder.rotation.x) * kSh;
    this.armL.shoulder.rotation.z += (-sz - this.armL.shoulder.rotation.z) * kSh;
    /* v1.19 — 어깨 수평돌림은 어깨(x/z)보다 조금 늦게(끈적함 없이) 따라옵니다 */
    const kSy = 1 - Math.exp(-(11 + 9 * aK) * dt);
    this.armYaw += (syA - this.armYaw) * kSy;
    this.armL.shoulder.rotation.y = this.armYaw;
    this.armL.elbow.rotation.x += (ex - this.armL.elbow.rotation.x) * kEl;
    this.armL.hand.rotation.x += (wr - this.armL.hand.rotation.x) * kWr;
    // v1.14 — 라켓 면 돌리기(손목 회내/회외). 구질마다 면 각도가 다르게 보입니다
    this.armL.hand.rotation.z += (rollT - this.armL.hand.rotation.z) * kWr;
    /* v1.17 — 손목 비틀기(yaw). 준비·수비 자세에서 라켓 헤드를 가슴 앞
     *  가운데로 돌려, 예전처럼 몸을 가로질러 반대 어깨를 덮지 않게 합니다. */
    this.racketYaw += (yawT - this.racketYaw) * kWr;
    this.armL.hand.rotation.y = this.racketYaw;

    // ---- 흉추 비틀기 + 머리는 공을 계속 바라봅니다 ----
    /* v1.19 — 어깨선 ↔ 골반선 분리(코일링).
     *  v1.18까지는 상체 회전이 '라켓 팔이 지금 어디 있나'에만 따라붙어
     *  (twistSwing) 정면을 향한 판자 같은 몸통이었습니다. 실제 선수는
     *  · 오버헤드 로딩에서 라켓 어깨를 뒤로 감고(골반은 덜 돌아감),
     *  · 임팩트에서 어깨선이 골반보다 먼저 풀리며,
     *  · 사이드 수비에서는 가슴이 나가는 쪽으로 열리고 옆으로 기웁니다.
     *  이 셋을 따로 계산해 더합니다. */
    let coilT = 0;              // 어깨선 비틀림(라켓 어깨 뒤로 = 음수)
    let sideBendT = 0;          // 척추 옆굽힘(+ = 라켓 쪽으로 기움)
    let pelvisCoil = 0;         // 골반은 어깨보다 덜/반대로
    let smashArch = 0;          // v1.26.2 — 스매시 로딩에서 가슴을 열며 젖히는 척추각(음수 = 뒤로)
    if (this.swingState) {
      const st = this.swingState;
      const p = Math.min(1, st.t / st.dur);
      const ty = st.type;
      const over = ty === 'smash' || ty === 'jumpSmash' || ty === 'clear' || ty === 'drop'
        || ty === 'serveLong' || ty === 'crossDrop' || ty === 'jumpDrop' || ty === 'jumpCut';
      /* v1.26.2 — 스매시·점프 스매시 로딩에서 어깨·상체를 더 뒤로 (사용자: "어깨가 더 뒤로 빠져서
       *  스매시 때리면 좋을거 같아").
       *  v1.26.1은 로딩 곡선이 p=0.40(임팩트)까지 계속 감기다가 그 자리에서 +0.34로 튀어,
       *  로딩 최대 회전이 임팩트 순간에야 나왔고(실측 어깨선 -24°), 그 뒤 스프링이 따라가느라
       *  되감기는 동작이 뭉개졌습니다. 이제  · 테이크백 끝(0.28~0.30)에서 최대로 감고
       *  · 임팩트(0.40)까지 어깨선이 앞으로 감겨 들어오며 · 그 뒤로 부드럽게 풀립니다. */
      /* v1.26.2 — 어깨선 타이밍을 오버헤드 4단계(테이크백 → 드롭 → 임팩트 → 팔로우스루)에 맞춥니다.
       *  · 테이크백 끝(t1)에서 어깨를 최대로 열고(실측 스매시 -40°), 그 뒤로는 임팩트까지 풀립니다.
       *  · 팔로우스루에서 앞으로 조금 더 감긴 뒤(몸통 회전 완성) 0으로 돌아옵니다.
       *  · 국제 규정 연구(X-factor): 골반-흉추 분리가 클수록 셔틀 속도가 큽니다 — 골반은 반대로 0.26rad. */
      const isSmash = ty === 'smash' || ty === 'jumpSmash';
      const e0c = _e0c01;
      if (st.backhand && !st.fake && (over || ty === 'under' || ty === 'lift')) {
        /* v1.28.5 — 백핸드: 테이크백에서 몸통을 백핸드 쪽으로 돌려(등이 네트 쪽을 살짝 향함)
         *  임팩트에서 풀어 주며 어깨선이 정면을 지나 살짝 포핸드 쪽으로 감깁니다. */
        /* v1.28.21 — 백핸드 몸통 선회(뒷모습 교정):
         *  v1.28.20까지는 골반이 어깨와 반대로 돌아(골반 -22°·어깨 +38°) 월드 어깨선이
         *  겨우 +12°밖에 안 돌아, 3인칭 뒤 시점에서 백핸드도 정면 판자처럼 보였습니다.
         *  이제 골반이 어깨와 같은 방향으로 함께 돌아(어깨 +80°·골반 +34° → 월드 어깨 ~+52°)
         *  '몸을 백핸드 쪽으로 돌려 등·옆구리를 보여주는' 실제 백핸드 실루엣이 됩니다. */
        if (ty === 'under' || ty === 'lift') {
          const hitP = 0.58, A = 0.52, B = 0.16;
          if (p < hitP) {
            const k = e0c(p / hitP);
            coilT = A * k; pelvisCoil = 0.16 * k; smashArch = -0.06 * k;
          } else {
            const k = e0c((p - hitP) / 0.42);
            coilT = A - (A + B) * k; pelvisCoil = 0.16 - 0.20 * k; smashArch = -0.06 + 0.06 * k;
          }
        } else {
          const t1 = ty === 'drop' ? 0.28 : 0.30;
          const hitP = ty === 'drop' ? 0.60 : 0.62;
          const A = ty === 'drop' ? 0.62 : 0.80;
          /* v1.28.21 — 백핸드 임팩트에서도 몸이 아직 옆으로 열려 있습니다(등이 네트 쪽을 덜 향한 상태).
           *  예전에는 임팩트에서 어깨가 -0.16rad(포핸드 쪽)까지 넘어가 정면 포핸드처럼 보였습니다. */
          const B = ty === 'drop' ? 0.34 : 0.46;
          if (p < t1) {
            const k = e0c(p / t1);
            coilT = A * k; pelvisCoil = 0.34 * k; smashArch = -0.10 * k;
          } else if (p < hitP) {
            const k = e0c((p - t1) / (hitP - t1));
            coilT = A - (A - B) * k; pelvisCoil = 0.34 - 0.16 * k; smashArch = -0.10 + 0.16 * k;
          } else {
            const k = e0c((p - hitP) / 0.38);
            coilT = B * (1 - k); pelvisCoil = 0.18 * (1 - k); smashArch = 0.06 * (1 - k);
          }
        }
      } else if (isSmash && !st.fake) {
        /* v1.27.1 — 스윙 리듬에 맞춘 어깨 코일링: 테이크백 끝(0.30)에서 가장 크게 열리고,
         *  가속하며 몸통이 먼저 풀리고(힙턴), 임팩트(0.60)에서 어깨가 앞으로 감깁니다. */
        /* v1.28.19 — 어깨 코일(X-factor)과 팔로스루 몸통 회전:
         *  · 0~0.30 테이크백: 어깨를 오른쪽으로 49~53° 감고 골반은 반대로 → 가슴이 활시위처럼 당겨짐
         *  · 0.30~0.62 가속: 골반이 먼저 풀리고(힙턴) 어깨가 임팩트에서 정면을 지나 왼쪽으로 17~20°
         *  · 0.62~0.78 팔로스루: 어깨가 왼쪽으로 35°까지 더 감기며 몸통이 공을 따라 돌아감
         *  · 0.78~1 복귀: 준비자세로 */
        /* v1.28.24 — 테이크백 '활시위' 회전 강화: 어깨 -55°(A 0.96/1.02) + 골반도 같은 방향으로
         *  -20°까지 돌려(예전엔 골반 +0.24로 상쇄) 월드 어깨선이 약 -66°~-72° 열립니다.
         *  뒷모습에서 등번호가 왼쪽으로 치우치고 오른 어깨·옆구리가 네트 반대쪽을 향합니다. */
        const loadEnd = 0.30;
        const hitP = 0.62;
        /* v1.28.62 — 스탠딩 스매시: 골반(힙턴 -0.40 + pelvisCoil 0.02 = -0.38rad ≈ -21.8°) +
         *  몸통 코일(-0.32rad ≈ -18.3°) = 합계 -40.1° 우측 코킹(사용자 요청 35~45°).
         *  임팩트에서는 골반이 먼저 열리고(힙턴) 몸통이 따라 풀리며 어깨 → 전완 회내로 이어집니다.
         *  점프 스매시(공중)는 기존 깊은 활시위 코일을 그대로 둡니다. */
        const standing = ty === 'smash';
        const A = ty === 'jumpSmash' ? 1.20 : (standing ? 0.32 : 1.12);
        const B = ty === 'jumpSmash' ? 0.38 : (standing ? 0.30 : 0.34);
        const PEL0 = standing ? 0.02 : -0.06;       // 로딩 골반 우측 코킹
        const PEL1 = standing ? 0.10 : 0.06;           // 임팩트·팔로우스루 골반 개방
        const archK = ty === 'jumpSmash' ? 0.92 : 1;
        /* v1.28.57 — 등 뒤 드롭(p 0.30~0.44) 동안 상체 코일을 유지하고, 가속·임팩트 구간(0.40~0.62)에
         *  힙턴 → 흉추 회전을 폭발적으로 풀어 줍니다(실제 스매시의 하체→몸통→팔 체인).
         *  v1.28.57은 로딩 끝(0.30)부터 곧바로 풀려 p 0.44에 이미 몸이 열려(-0.28rad) 라켓이
         *  등 뒤로 깊게 떨어지는 실루엣이 사라졌습니다. 이제 0.40까지 코일을 지키다가
         *  0.62 임팩트까지 풀립니다(골반은 0.36부터 선행). */
        const rel0 = 0.40;
        if (p < loadEnd) {
          const k = e0c(p / loadEnd);
          coilT = -A * k;
          pelvisCoil = PEL0 * k;
          smashArch = -0.30 * k * archK;      // 가슴을 열며 뒤로 젖힘(등판 활시위)
          sideBendT += 0.16 * k;                // 로딩에서 상체가 라켓 쪽(오른쪽) 뒤로 기운 아치
        } else if (p < hitP) {
          const k = e0c(Math.max(0, (p - rel0) / (hitP - rel0)));
          coilT = -A + (A + B) * k;
          const kp = e0c(Math.max(0, (p - 0.36) / (hitP - 0.36)));   // 골반 선행(힙턴)
          pelvisCoil = PEL0 + (PEL1 - PEL0) * kp;      // 골반이 먼저 열립니다(힙턴)
          smashArch = (-0.30 + 0.38 * k) * archK;
          sideBendT += 0.16 * (1 - e0c((p - loadEnd) / 0.16)) - 0.17 * e0c((p - 0.42) / 0.20);      // 가속하며 척추가 왼쪽으로 살짝 기움
        } else {
          const k = e0c(Math.min(1, (p - hitP) / 0.16));
          const kr = e0c((p - 0.78) / 0.22);
          coilT = (B + 0.32 * k) * (1 - kr);
          pelvisCoil = PEL1 * (1 - kr);
          smashArch = 0.06 * archK * (1 - kr);
          sideBendT += -0.17 * (1 - e0c((p - hitP) / 0.16)) - 0.10 * k * (1 - kr);
        }
      } else if (over && !st.fake) {
        /* 클리어·드롭도 같은 5단계 리듬 — v1.28.5: 하이클리어는 어깨를 더 크게 감았다가
         *  가슴을 열며 임팩트로 풀립니다(테이크백 어깨 외회전·가슴 열림 강화). */
        /* v1.28.24 — 클리어·드롭도 같은 활시위 회전(어깨 -46~-41° + 골반 같은 방향 -10° → 월드 -51~-56°). */
        const t1 = ty === 'drop' ? 0.28 : 0.30;
        const hitP = ty === 'drop' ? 0.60 : 0.62;
        const A = ty === 'drop' ? 0.82 : 0.92;
        const B = ty === 'drop' ? 0.22 : 0.28;
        const arch = ty === 'drop' ? -0.12 : -0.18;
        if (p < t1) {
          const k = e0c(p / t1);
          coilT = -A * k; pelvisCoil = 0.02 * k; smashArch = arch * k;
        } else if (p < hitP) {
          const k = e0c((p - t1) / (hitP - t1));
          coilT = -A + (A + B) * k; pelvisCoil = 0.02 + 0.06 * k; smashArch = arch + (-arch + 0.16) * k;
        } else {
          const k = e0c((p - hitP) / 0.40);
          coilT = B * (1 - k); pelvisCoil = 0.08 * (1 - k); smashArch = 0.08 * (1 - k);
        }
      } else if (ty === 'drive' || (ty === 'push' && !st.backhand)) {
        const k = Math.min(1, p / 0.5);
        coilT = -0.26 * Math.sin(k * Math.PI * 0.8) + (st.backhand ? 0.18 : 0);
        pelvisCoil = -0.10 * Math.sin(k * Math.PI * 0.8);
      } else if (ty === 'hairpin' || ty === 'net' || ty === 'crossHairpin') {
        coilT = -0.14 * Math.sin(Math.min(1, p / 0.6) * Math.PI);
      }
      /* v1.28.2 — 크로스 샷은 몸통을 더 비틉니다.
       *  임팩트까지 어깨선이 크로스 쪽으로 더 열리고(coilT +), 척추가 옆으로 기울며
       *  골반도 따라 돕니다. 같은 구질의 직선 샷과 자세만 봐도 구분됩니다. */
      if ((ty === 'crossDrop' || ty === 'crossHairpin') && !st.fake) {
        const cw = Math.min(1, p / 0.62) * (p < 0.72 ? 1 : Math.max(0, 1 - (p - 0.72) / 0.28));
        coilT += 0.22 * cw;
        sideBendT += 0.15 * cw;
        pelvisCoil += 0.11 * cw;
      }
    }
    /* v1.28.62 — 오버헤드 준비(스윙 전): 높은 공을 맞이하며 골반·몸통을 오른쪽으로 살짝 감아 두고
     *  가슴을 세웁니다(ㄴ자 트로피 준비). 스윙 로딩에서는 기존 스매시 코일 곡선이 이어받습니다. */
    if (overK > 0.02 && !this.swingState) {
      coilT += -0.34 * overK;
      pelvisCoil += -0.14 * overK;
      smashArch += -0.10 * overK;
    }
    if (sideDef > 0.01) {
      const d = sDir >= 0 ? 1 : -1;
      /* v1.28.57 — 사이드 수비: 골반과 몸통을 함께 셔틀 쪽으로 약 23°(0.40rad: 골반 -0.14 + 흉추 -0.26) 엽니다.
       *  v1.28.57은 골반(+0.10)과 흉추(-0.26)가 반대로 돌아 알몸이 꼬인 채 9°만 열렸습니다. */
      coilT += -0.22 * sideDef * d;         // 가슴이 나가는 쪽으로 열림
      sideBendT += 0.62 * sideDef * d;      // v1.29.27 — 몸통이 나가는 쪽으로 35° 기움(사진 3: 30~40°)
      pelvisCoil += -0.14 * sideDef * d;    // 골반도 같은 방향으로 열림
    }
    /* v1.29.27 — 🦶 방향성 스플릿: 타구 쪽으로 상체를 살짝 기울입니다(sideBend + = 라켓 쪽 -x) */
    if (sp > 0.02) sideBendT += -0.15 * spLean;
    if (sd > 0.01) {
      const d = slideArm >= 0 ? 1 : -1;
      coilT += -0.24 * sd * d;
      sideBendT += 0.40 * sd * d;
    }
    if (frontK > 0.01) {
      coilT += -0.16 * frontK * (0.4 + 0.6 * Math.min(1, lg));
      sideBendT += 0.10 * frontK * (1 - 0.5 * lg);
    }
    /* v1.28.19 — 스매시·점프 스매시는 위 코일 곡선이 체중 이동 회전까지 포함하므로
     *  일반 오버헤드용 보정(-0.18·wFwd)을 더하지 않습니다(예전엔 임팩트에서 어깨 회전이
     *  +0.11rad로 깎여 4.5°밖에 열리지 않았습니다). */
    const _smCoil = this.swingState && (this.swingState.type === 'smash' || this.swingState.type === 'jumpSmash')
      && !this.swingState.backhand && !this.swingState.fake;
    if (wShift !== 0 && !(this.swingState && this.swingState.backhand) && !_smCoil) coilT += -0.18 * wFwd + 0.12 * wBack;
    const twistGait = sw * 0.09 * runK + side * 0.05;
    /* v1.26.1 — 준비자세 몸 비틀림 교정(사용자: "준비자세 몸이 비틀어져있어").
     *  v1.19는 어깨선을 '라켓 팔이 지금 어디 있나'(twistSwing)에 그대로 따라붙게 해서,
     *  라켓을 앞·위로 든 준비·대기(prep) 자세에서 팔 각도만큼 가슴이 돌아가 있었습니다
     *  (실측: prep 7.6°, 리시브 4.8° / 가만히 기다릴 때도 1.5~4.8°).
     *  이제 튜이스트는 스윙·수비스텝에서만 열고, 가만히 서 있는 준비자세는 네트 정면으로
     *  돌려 둡니다. (백핸드 리시브·숏서브·사이드 수비의 의도된 회전은 그대로 유지) */
    /* v1.26.2 — 오버헤드에서는 어깨선을 coilT가 직접 계산하므로, 팔 각도에서 따라오던
     *  옛 근사항(swingTw)은 25%만 남깁니다. (그대로 두면 -0.66rad 감기를 +0.17rad 상쇄해
     *  실제 어깨 회전이 -27°로 깎였습니다) */
    const _ovNow = this.swingState && (this.swingState.type === 'smash' || this.swingState.type === 'jumpSmash'
      || this.swingState.type === 'clear' || this.swingState.type === 'drop'
      || this.swingState.type === 'serveLong' || this.swingState.type === 'crossDrop'
      || this.swingState.type === 'jumpDrop' || this.swingState.type === 'jumpCut');
    const swingTw = this.swingState
      ? (-this.armL.shoulder.rotation.x * 0.05 + this.armL.shoulder.rotation.z * 0.04) * (_ovNow ? 0.25 : 1)
      : 0;
    /* v1.26.2 — 스매시·점프 스매시는 '가만히 서 있는 상태'로 취급하지 않습니다.
     *  v1.26.1의 정지 억제(0.85)가 스매시에도 걸려, 서서 때리는 스매시에서는 어깨 회전이
     *  15%로 줄어 있었습니다(실측 -28° → -7°). 이제 스매시 중에는 억제를 풀어
     *  로딩에서 어깨가 실제로 뒤로 빠집니다. (준비·수비 자세 억제는 그대로 유지) */
    const swType = this.swingState && this.swingState.type;
    const smashSwing = swType === 'smash' || swType === 'jumpSmash'
      || swType === 'clear' || swType === 'drop' || swType === 'serveLong'
      || swType === 'crossDrop' || swType === 'jumpDrop' || swType === 'jumpCut'
      || swType === 'under' || swType === 'lift'
      || !!(this.swingState && this.swingState.backhand);
    const stillK = Math.max(0, Math.min(1, 1 - speed / 1.1))
      * (1 - Math.min(1, Math.max(defK, sideDef, frontK, lg, serveK, recvK, prep * 0.55, overK)))
      * (smashSwing ? 0.12 : 1);
    let twistT = twistGait + swingTw - lg * 0.16 - 0.06 * wFwd + coilT;
    /* 가만히 기다리는 순간에는 어깨선을 정면으로 — 숨쉬는 0.4°만 남깁니다 */
    twistT = twistT * (1 - 0.85 * stillK) + Math.sin(this.idleT * 0.7) * 0.007 * stillK;
    /* v1.25.1 — 백핸드 숏서브 어깨선: 라켓 어깨가 네트 쪽으로 돌아간 +0.42rad.
     *  (v1.25의 -0.60rad는 비라켓 어깨가 네트로 가는 포핸드 서브 자세였습니다) */
    if (serveK > 0.01) twistT = twistT * (1 - serveK) + 0.60 * serveK;
    const towelTwist = this._spr('twist', twistT, 4.6, 0.75, dt);
    this.torso.rotation.y = towelTwist;
    this.coil = coilT;
    this.pelvisCoil = this._spr('pcoil', pelvisCoil, 3.0, 0.8, dt);
    this.hips.rotation.y = this.pelvis + this.pelvisCoil;
    /* v1.27.1 — 오버헤드 스윙(스매시·점프 스매시·클리어·드롭)의 척추 기울기를 단계별로 직접 제어합니다.
     *  예전에는 준비자세의 19° 숙임에 스윙 가중치(ready·rK2·wFwd·jArch·smashArch)가
     *  모두 더해져 임팩트에서 몸이 30° 이상 꺾이고, 활처럼 젖히다가 급히 돌아서
     *  중심이 무너져 보였습니다. 이제 · 테이크백 살짝 젖힘 → 임팩트 거의 곧게 →
     *  팔로우스루에서만 앞으로 숙임 → 준비자세로 복귀. */
    /* v1.28.2 — 준비자세 상체 전경을 실제 선수처럼(약 22°): 허리·골반에서 숙여
     *  무게중심이 앞발 쪽에 실리고, 라켓 팔이 앞에 떠 있게 됩니다. */
    let spineT = 0.09 + 0.25 * readyIn + 0.10 * runK + 0.20 * lg
      + 0.16 * sp + 0.23 * landK * landImp + 0.10 * windIn - 0.05 * backK - 0.82 * jArch + 0.06 * wFwd
      - 0.06 * frontK + 0.06 * scW * scTl - 0.06 * scW * (1 - scTl) + 0.10 * rK2 + 0.36 * defK + 0.06 * sideDef - 0.26 * Math.min(1, sideDef)
      - 0.10 * Math.abs(cfK) * lg   /* v1.29.27 — 전위 코너 런지: 상체를 세워 균형 안정 */
      + 0.16 * recvK - 0.02 * serveK + 0.20 * undK * (1 - 0.6 * Math.min(1, sideDef)) + 0.05 * wFollow
      + (swVar ? swVar.spine : 0)
      + smashArch
      - 0.08 * overK * (this.swingState ? 0 : 1)
      + this.lean * 0.55 + this.pitchDyn * 0.55;
    if (restDrinkLift > 0) spineT = Math.max(0, spineT - 0.07 * restDrinkLift);   // v1.28.80 — 물 마실 때 상체 살짝 젖힘
    const ovSw = this.swingState && (this.swingState.type === 'smash' || this.swingState.type === 'jumpSmash'
      || this.swingState.type === 'clear' || this.swingState.type === 'drop'
      || this.swingState.type === 'serveLong' || this.swingState.type === 'crossDrop'
      || this.swingState.type === 'jumpDrop' || this.swingState.type === 'jumpCut') && !this.swingState.fake;
    if (ovSw) {
      const sp3 = Math.min(1, this.swingState.t / this.swingState.dur);
      const es = _e0c01;
      const readySpine = 0.09 + 0.20 * readyIn + 0.10 * rK2;   // 준비자세 기준값(≈22°)
      const BASE_OV = 0.21;                                     // 스윙 중 기본 척추각(≈12°)
      let sv;
      /* v1.28.19 — 스매시 척추각: 로드에서 가슴을 열며 5° 젖힘 → 가속하며 일어나
       *  정타에서 21° 앞으로 숙임 → 팔로우스루 27° (문헌상 오버헤드 정타 15~25° 구간). */
      const _ovT = this.swingState.type;
      if ((_ovT === 'smash' || _ovT === 'jumpSmash') && !this.swingState.backhand) {
        /* v1.28.21 — 정타 척추각을 21.8°→10.9°로 세웁니다. 실제 스매시 정타는 몸통이
         *  거의 곧게 선(가슴 편) 자세라 팔이 더 높이 뻗고, 팔로우스루에서만 28° 앞으로 숙입니다. */
        /* v1.28.36 — 로딩 척추를 뒤로 더 제힙니다(-0.30→-0.46): 등·허리가 활시위처럼 휘는 아치. */
        if (sp3 < 0.30) sv = -0.46 * es(sp3 / 0.30);
        else if (sp3 < 0.42) sv = -0.46 + 0.04 * es((sp3 - 0.30) / 0.12);
        else if (sp3 < 0.60) sv = -0.42 + 0.48 * es((sp3 - 0.42) / 0.18);
        else if (sp3 < 0.80) sv = 0.06 + 0.28 * es((sp3 - 0.60) / 0.20);
        else sv = 0.34 * (1 - es((sp3 - 0.80) / 0.20)) + (readySpine - BASE_OV) * es((sp3 - 0.80) / 0.20);
      } else if (sp3 < 0.30) sv = -0.13 * es(sp3 / 0.30);                       // 테이크백: 살짝 젖힘
      else if (sp3 < 0.60) sv = -0.13 + 0.15 * es((sp3 - 0.30) / 0.30);  // 가속: 일어서며 임팩트(0.02)
      else if (sp3 < 0.80) sv = 0.02 + 0.20 * es((sp3 - 0.60) / 0.20);   // 팔로우스루: 앞으로 숙임(0.22)
      else sv = 0.22 * (1 - es((sp3 - 0.80) / 0.20)) + (readySpine - BASE_OV) * es((sp3 - 0.80) / 0.20);
      spineT = BASE_OV + sv;
    }
    this.torso.rotation.x = this._spr('spine', spineT, 5.2, 0.8, dt);
    this.torso.rotation.z = -side * 0.035 + Math.sin(this.idleT * 2.1) * 0.004 * still * calm + sideBendT + this.bank * 0.55;   /* v1.28.76 — 가슴·어깨가 골반보다 더 기움 · v1.28.76 0.60→0.55 */
    /* v1.19 — 시선. 이제까지 머리는 늘 정면을 봤습니다(인형 같음).
     *  main.js/ai.js가 셔틀 방향을 '몸 기준 좌우·상하'로 넘겨 주면 목이 그쪽으로
     *  따라가고, 어깨 회전은 목이 일부만 상쇄합니다. 급격한 전환은 제한합니다. */
    if (s.gaze) {
      const gyT = Math.max(-0.95, Math.min(0.95, s.gaze.yaw || 0));
      const gpT = Math.max(-0.60, Math.min(0.55, s.gaze.pitch || 0));
      this.gazeYaw += (gyT - this.gazeYaw) * (1 - Math.exp(-9 * dt));
      this.gazePitch += (gpT - this.gazePitch) * (1 - Math.exp(-7 * dt));
    } else {
      this.gazeYaw *= 1 - Math.min(1, 3 * dt);
      this.gazePitch *= 1 - Math.min(1, 3 * dt);
    }
    /* ---------------- v1.25 머리(목) 움직임 ----------------
     *  실제 선수는 어깨선이 돌아가도 머리는 셔틀을 놓지 않습니다.
     *  · 몸통·허리 회전을 목이 62%만 상쇄해 얼굴이 어깨보다 먼저 셔틀을 향합니다.
     *  · 시선(main.js/ai.js가 넘기는 셔틀 방향)은 목 관절 자연 범위 안에서만 따라갑니다.
     *  · 서브에서는 손에 든 셔틀을 내려보고, 리시브에서는 턱을 살짝 당겨 서버 손을 고정.
     *  · 대기 중에는 호흡에 맞춘 아주 작은 좌우·상하 흔들림(조각상처럼 굳지 않게).
     *  · 급격한 전환에서도 목이 꺾이지 않게 스프링으로 따라갑니다. */
    const headStill = still * (1 - Math.min(1, speed * 1.2)) * (1 - airK);
    let headYawT = -this.torso.rotation.y * 0.62 + this.gazeYaw * 0.80
      + Math.sin(this.idleT * 0.47) * 0.045 * headStill
      + Math.sin(this.idleT * 0.19 + 1.7) * 0.030 * headStill;
    headYawT += -0.10 * serveK + 0.05 * recvK;              // 서브: 든 셔틀 쪽으로 살짝
    /* v1.28.37 — 시선 상하 부호 교정. gazePitch 는 '셔틀이 눈높이(1.42m)보다 높을수록 +' 인데
     *  head.rotation.x 는 +가 고개를 숙이는 방향이라, 예전 `+ gazePitch * 0.72` 는
     *  높이 뜬 공을 볼 때 고개를 숙이고 낮은 공을 볼 때 고개를 들었습니다(실측: 높은 공 fwdY −0.52 · 낮은 공 +0.13).
     *  이제 − 로 반영해 높은 공은 올려다보고 낮은 공은 내려다봅니다. */
    let headPitchT = -this.torso.rotation.x * (0.52 + 0.30 * defK + 0.14 * sideDef)
      - this.lean * 0.28 - this.gazePitch * 0.72
      + Math.sin(this.idleT * 1.16) * 0.022 * headStill;
    headPitchT += 0.20 * serveK;                             // 서브: 손에 든 셔틀을 내려봄
    headPitchT += 0.07 * recvK;                              // 리시브: 턱을 살짝 당김
    /* v1.28.80 — 물 마시기: 고개를 젖혀(위로) 병을 기울이고, 꿀꺽할 때 턱이 살짝 따라 움직입니다 */
    if (restDrinkLift > 0) {
      headPitchT = headPitchT * (1 - restDrinkLift) + (-0.36 - restGulp * 0.05) * restDrinkLift;
      /* v1.29.24 — 인터벌 카메라(라켓 손 쪽 3/4 측면) 쪽으로 얼굴을 살짝 돌려 물병·표정이 보이게 */
      headYawT = headYawT * (1 - restDrinkLift) + (-0.30) * restDrinkLift;
    }
    /* v1.29.24 — 수건 닦기: 고개를 살짝 숙이고 스윕 방향으로 아주 조금 따라 움직임 */
    if (restWipeAmt > 0) {
      headPitchT = headPitchT * (1 - restWipeAmt) + (0.17 + restSweep * 0.02) * restWipeAmt;
      headYawT = headYawT * (1 - restWipeAmt) + (-0.26) * restWipeAmt;
    }
    /* 목 관절 범위 — 고개가 어깨를 넘어 꺾이지 않게 */
    headYawT = Math.max(-0.95, Math.min(0.95, headYawT));
    headPitchT = Math.max(-0.58, Math.min(0.62, headPitchT));
    const kHead = 1 - Math.exp(-(this.swingState ? 13 : 10) * dt);
    this.head.rotation.y += (headYawT - this.head.rotation.y) * kHead;
    this.head.rotation.x += (headPitchT - this.head.rotation.x) * kHead;
    /* 머리 기울기(tilt) — 시선 방향으로 아주 살짝 기울여 자연스럽게 */
    const tiltT = -this.gazeYaw * 0.16 + Math.sin(this.idleT * 0.61) * 0.018 * headStill;
    this.headTilt += (tiltT - this.headTilt) * (1 - Math.exp(-8 * dt));
    this.head.rotation.z = this.headTilt;
    /* v1.28.57 — 여자 캐릭터 포니테일 흔들림: 달릴수록·뛰어오를수록 뒤로 쏠리고 좌우로 살짝 흔들립니다 */
    if (this.pony && this.pony.visible) {
      const ponyT = 0.16 + runK * 0.42 + Math.min(1, (this.jumpY || 0) * 2.2) * 0.35
        + Math.sin(this.idleT * 2.7) * 0.05 + Math.sin(this.idleT * 4.3 + 0.6) * 0.028;
      this.pony.rotation.x += (ponyT - this.pony.rotation.x) * (1 - Math.exp(-9 * dt));
      this.pony.rotation.z = this.head.rotation.z * 0.7 + Math.sin(this.idleT * 1.9) * 0.05 * (1 - 0.5 * runK);
    }
    const headBaseX = this.head.rotation.x;
    const torsoBaseX = this.torso.rotation.x;
    const torsoBaseZ = this.torso.rotation.z;
    const bodyBaseY = this.body.position.y;
    if (rxA) {                                   // 리액션 — 고개·척추·몸 높이
      if (rxA.direct) {
        /* v1.28.70 — 감정표현·승리 세리머니: 매 프레임 누적되지 않게 목표(headPitchT) + 절대 오프셋으로 적용 */
        this.head.rotation.x = headPitchT + rxA.head * rxA.w;
        this.torso.rotation.x = torsoBaseX + rxA.torso * rxA.w;
        this.body.position.y = bodyBaseY + rxA.body * rxA.w;
      } else {
        this.head.rotation.x += rxA.head * rxA.w;
        this.torso.rotation.x += rxA.torso * rxA.w;
        this.body.position.y += rxA.body * rxA.w;
      }
      if (rxA.headZ) this.head.rotation.z += rxA.headZ * rxA.w;
      if (rxA.torsoZ) this.torso.rotation.z = torsoBaseZ + rxA.torsoZ * rxA.w;
    }

    /* v1.21 — 마지막 접지 보정.
     *  다리 각도 공식(0.44cos+0.42cos)은 다리를 옆으로 크게 벌리거나 뒤로 뻗은
     *  자세에서 오차가 생겨, 한 발이 5~10cm 뜨거나 코트를 파고들었습니다.
     *  실제로 렌더될 발목 높이를 재서 더 낮은 발이 코트(발목 0.10m)에 닿도록
     *  골반 높이를 맞춥니다. 한 발은 항상 코트에 닿고, 다른 발은 그 위에 있습니다. */
    /* v1.29.24 — 릴리스 홉 인계 중에는 airK 0.04~0.16(bodyHop 꼬리)에서도 접지 보정을 이어 돌려
     *  발목 절대 높이 목표(0.100 + 홉)를 그대로 유지합니다. */
    if (this._hipYOverride == null && ((airK < 0.04 && this.jumpY < 0.04) || (this._relHop > 0.001 && airK < 0.16))) {
      this.hips.updateWorldMatrix(true, true);
      this.legL.ankle.getWorldPosition(_ankW);
      const yL = _ankW.y - this.root.position.y;
      this.legR.ankle.getWorldPosition(_ankW);
      const yR = _ankW.y - this.root.position.y;
      /* v1.29.24 — 가위차기 스텝 홉(scHop) 구간에는 '밑에 발이 닿는 높이' 목표를 홉만큼 올려,
       *  접지 보정이 몸을 홉 높이만큼만 띄운 상태로 따라가게 합니다(예전에는 홉을 그대로 끌어내려 상쇄). */
      const fix = 0.100 + (this._scHop || 0) - Math.min(yL, yR);
      /* 코트를 파고드는 쪽(양수 fix)은 바로 고치고, 살짝 뜬 쪽은 45ms 동안 부드럽게 내립니다.
       *  (한 프레임에 골반이 2cm씩 튀면 걷는 느낌 대신 깡총처럼 보입니다) */
      const kFix = 1 - Math.exp(-(fix > 0 ? 70 : 22) * dt);
      this._plant += (fix - this._plant) * kFix;
      this.hips.position.y += Math.max(-0.10, Math.min(0.16, this._plant));
    }
    /* v1.28.8 — 최종 발 고정 패스. 위 모든 보정(골반 높이·몸통 기울기·골반 회전·접지
     *  보정)이 끝난 실제 고관절 세계 위치에서 두 다리 IK 를 한 번 더 풉니다.
     *  기존 _feet IK 는 몸통 기울기·골반 회전을 기준점에 넣지 않아, 디딘 발이 목표에서
     *  최대 10cm 어긋난 채 몸이 지나가며 프레임당 4~5cm 미끄러졌습니다. */
    if (ikW >= 0.9 && ikM >= 0.9 && this.jumpY < 0.04 && this._hipYOverride == null) {
      this._pinFeet(dt, sd);
    } else {
      this._pinDrop = (this._pinDrop || 0) * (1 - Math.min(1, 12 * dt));
      this._pinPlantedL = this._pinPlantedR = false;
    }
    /* v1.28.10 — 신발 밑창 실제 접지 보정(가위차기 착지·런지 뒷발·점프 착지).
     *  발목 높이(0.100m)가 같아도 발목이 기울면 신발 앞코/뒤꿈치가 코트를 최대 2.9cm
     *  파고들었습니다. 렌더되는 신발 최저 정점을 재서 코트 아래로 내려간 만큼 그 발목만
     *  수직으로 올립니다(공중의 발을 끌어내리지는 않습니다). */
    if (this._hipYOverride == null) this._groundSoles();
    /* v1.28.19 — 포즈 주도 구간의 실제 밑창 접지(한 발 이상 0~1cm).
     *  런지 진입처럼 포즈로 한 컷 전환될 때, 골반 스프링(9/s)과 _plant(발목 0.10 기준·
     *  뜬 쪽 22/s)이 따라오는 4~5프레임 동안 양발 밑창이 2~3cm 동시에 뜨던 현상을
     *  없앱니다. _groundSoles 가 잰 실제 밑창 최저점이 둘 다 떠 있으면, 더 낮은 쪽이
     *  코트에 닿을 만큼만 골반을 내립니다(상체·다리 전체가 함께 내려가 자세는 유지).
     *  _pinFeet 이 IK 목표에 발을 고정한 구간(ikW·ikM ≥ 0.9)은 건드리지 않습니다. */
    if (this._hipYOverride == null && airK < 0.04 && this.jumpY < 0.04 && sd < 0.05
      && !(ikW >= 0.9 && ikM >= 0.9) && !(this._scHop > 0.004)) {
      const lv = Math.min(this._soleLowL, this._soleLowR);
      if (lv > 0.0015) this.hips.position.y -= Math.min(0.05, lv);
    }
    /* v1.28.14 — IK 가 아직 지배적이지 않은 포즈 순간(런지·가위차기)에는 IK 발 목표를
     *  실제 렌더된 발목 위치로 추적하고, IK 비중이 커지는 순간(ikW ≥ 0.5)부터는 현재
     *  발 자리에서 그대로 걸음 IK 를 이어받습니다(발이 뜨지 않고 한 발씩 교대 스텝).
     *  v1.28.19 — 이어받는 시점을 IK 블렌딩이 실제로 지배적이 되는 때(ikM ≥ 0.9)까지
     *  늦춥니다. ikW 가 먼저 0.5 를 넘어 목표가 일찍 얼면, 블렌딩 도중 발걸음 목표가
     *  실제 발에서 0.5m 이상 앞서고 _pinFeet 진입 순간 발이 한 컷에 튀었습니다
     *  (diagFwdR 42f 0.59m·무릎 56°). 이제 ikM ≥ 0.9(_pinFeet 진입)와 정확히 같은
     *  시점에 현재 발 자리에서 걸음 IK 를 이어받습니다. */
    if (this._hipYOverride == null && ikM < 0.9
      && this.jumpY < 0.04 && airK < 0.04 && sd < 0.05 && !s.legTest2) {
      this._syncIKFeet();
    }

    // ---- 발소리: 실제 딛는 박자에 맞춰 ----
    if (runK > 0.20 && this.onFootstep) {
      const step = Math.floor(this.gait / Math.PI);
      if (step !== this.footstep) { this.footstep = step; this.onFootstep(Math.min(1, runK)); }
    }

    /* ---------------- v1.28.62 — 풋워크 전환 스냅 완화 ----------------
     *  실기기 제보: "스텝이 좀 부드럽지 않고 끊기는 느낌이야".
     *  방향을 바꾸거나 발이 고관절 밑을 지나는 순간, IK(걸음)가 최대 신장 특이점에 닿아
     *  무게중심 옆으로 간 발의 무릎·옆벌림이 한 프레임에 65~71°/f(60Hz 실측) 튀었습니다.
     *  IK 가 지배하는 걸음 구간(ikM>0.5)에서만 최종 다리 관절의 프레임 이동량을
     *  14°/f 로 부드럽게 제한합니다(포즈 주도 스윙·런지·가위차기는 그대로 — 스텝 전환만). */
    {
      /* v1.28.76 — 스냅 리미터 실제 동작:
       *  기존 `maxD = cap * stepBlend + 1e6 * (1 - stepBlend)` (도입 당시~직전 라운드) 는 stepBlend 가 1 미만
       *  (부분 블렌딩·런지 진입·가위차기 진입)이면 상한이 사실상 무한이라 리미터가 전혀 걸리지 않았습니다.
       *  (실측: 부분 블렌딩에서 23~39°/f 스냅). 이제 stepBlend 를 그대로 상한 계수로 써서
       *  모든 블렌딩 구간을 14°/f 이하로 제한합니다.
       *  · 런지 진입 2~3프레임 스무딩: IK→포즈 하강이 시작되면 0.20초 동안 상한 계수를
       *    1→0 으로 부드럽게 풀어(첫 프레임 14°/f → 이후 감속) 한 컷에 꺾이지 않고 이어집니다. */
      let stepBlend = ikM > 0.5 ? Math.min(1, (ikM - 0.5) / 0.4) : (ikM > 0.011 ? 0.30 : 0);
      if (this._ikDropT != null) {
        this._ikDropT += dt;
        if (this._ikDropT < 0.20) stepBlend = Math.max(stepBlend, 1.0 - this._ikDropT / 0.20);
        else this._ikDropT = null;
      }
      const jp = this._jp || (this._jp = { hl: null, hr: null, kl: null, kr: null, sl: null, sr: null });
      const cap = 14 * 0.017453292519943295 * 60 * dt;
      const lim = (obj, prevKey, axis) => {
        const cur = obj.rotation[axis];
        if (stepBlend > 0.01 && jp[prevKey] != null && dt > 0) {
          const maxD = cap * stepBlend;      // v1.28.76 — 부분 블렌딩(0.30~)에도 실제 상한 적용
          let d = cur - jp[prevKey];
          if (d > maxD) d = maxD; else if (d < -maxD) d = -maxD;
          obj.rotation[axis] = jp[prevKey] + d;
        }
        jp[prevKey] = obj.rotation[axis];
      };
      lim(this.legL.hip, 'hl', 'x'); lim(this.legR.hip, 'hr', 'x');
      lim(this.legL.knee, 'kl', 'x'); lim(this.legR.knee, 'kr', 'x');
      lim(this.legL.hip, 'sl', 'z'); lim(this.legR.hip, 'sr', 'z');
    }
    /* v1.29.24 — 스냅 리미터가 다리 관절을 제한한 뒤에는 · 밑창이 다시 코트를 파고들 수 있고
     *  (지면 스매시 로딩 왼발 밑창 −5.0cm 실측) · 반바지 통이 리미터 이전의 고관절 회전을
     *  따라가 허벅지가 반바지 밖으로 크게 비어져 나옵니다(가위차기 교차 87.5→126.8mm).
     *  → 반바지 통을 최종 고관절 회전에 다시 맞추고, 접지 보정을 한 번 더 적용합니다. */
    _shearShort(this.legL.shortSleeve, this.legL.hip);
    _shearShort(this.legR.shortSleeve, this.legR.hip);
    if (this._hipYOverride == null) this._groundSoles();
    /* v1.28.70 — 승리 세리머니 라켓 던지기/바닥 배치 진행 */
    this._updateToss(dt);
    /* v1.28.76 — 지연 로딩 VRM 아바타(시우·하린)가 붙어 있으면 같은 포즈를 VRM 본에 리타게팅 */
    if (this.onAfterUpdate) this.onAfterUpdate(this, dt, s);
  }
}
