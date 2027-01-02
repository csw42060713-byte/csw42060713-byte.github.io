/* ============================================================
 * vrm-avatar.js — v1.28.76 경량 VRM 1.0 아바타 어댑터 (시우 · 하린)
 *   · 사용자가 만든 3D 캐릭터(minteoni.vrm → 시우 / harin.vrm → 하린)를
 *     가방에서 "선택한 순간에만" 지연 로딩합니다. 기본 남/여 선수 플레이 시
 *     이 파일과 GLTFLoader 는 단 한 바이트도 내려받지 않습니다(main.js 가 동적 import).
 *   · 외부 @pixiv/three-vrm 풀 패키지 없이, VRMC_vrm.humanoid 본 매핑만으로
 *     기존 athlete.js 의 포즈 상태(idle·run·ready·swing·smash·under·serve·emote·victory)를
 *     VRM 본 회전으로 그대로 리타게팅합니다. (Athlete 는 그대로 두고 몸만 숨김 → 물리·타이밍 100% 보존)
 *   · 라켓: 게임의 실제 buildRacketModel(cfg) 을 rightHand 본에 부착 → 현재 장착 라켓 스킨 그대로.
 *   · 표정: VRM expressions 프리셋(blink · happy · surprised · relaxed) 4종 블렌드셰이프.
 *   · 로딩 실패/오프라인: 호출한 쪽(main.js)이 조용히 기본 선수로 폴백하도록 예외를 던집니다.
 * ============================================================ */
import * as THREE from 'three';
import { GLTFLoader } from '../vendor/GLTFLoader.js';

export const VRM_DEFS = {
  siwoo: { id: 'siwoo', name: '시우', en: 'Siwoo', url: './assets/vrm/siwoo.vrm', gender: 'male', thumb: './assets/vrm/siwoo-thumb.jpg' },
  harin: { id: 'harin', name: '하린', en: 'Harin', url: './assets/vrm/harin.vrm', gender: 'female', thumb: './assets/vrm/harin-thumb.jpg' },
  /* v1.29.27 — 👑 보스 5인방 고유 VRM (보스전 입장/대기 시점에만 해당 1명을 지연 로딩 · 로비 첫 부팅 0바이트)
   *  ⚠️ 파일명 ≠ 표시 이름 — 승우 님 최종 확정 매핑 그대로입니다.
   *   slot 0 네트 마스터 예린   ← yerin.vrm   → boss_yerin.vrm   (동물귀 후드)
   *   slot 1 철벽 리시버 아영   ← ayoung.vrm  → boss_ayoung.vrm  (레드+골드 트윈테일)
   *   slot 2 스매시 헌터 유키   ← seonwoo.vrm → boss_yuki.vrm    (검은 장발+네이비 재킷)
   *   slot 3 코트 지배자 세아   ← boss5_h.vrm → boss_seah.vrm    (핑크 후드+고양이 귀)
   *   slot 4 전설 챔피언 선우   ← yuki.vrm    → boss_seonwoo.vrm (흑발+빨간 눈)
   *  · 각 VRM 은 1024px(얼굴·눈)/640px(의상) WebP 내장 텍스처 + 표정 4종 유지로 3.0~3.5MB 로 압축했습니다. */
  boss_yerin: { id: 'boss_yerin', name: '예린', en: 'Yerin', url: './assets/vrm/boss_yerin.vrm', gender: 'female', boss: true, slot: 0, thumb: './assets/boss_yerin.webp' },
  boss_ayoung: { id: 'boss_ayoung', name: '아영', en: 'Ayoung', url: './assets/vrm/boss_ayoung.vrm', gender: 'female', boss: true, slot: 1, thumb: './assets/boss_ayoung.webp' },
  boss_yuki: { id: 'boss_yuki', name: '유키', en: 'Yuki', url: './assets/vrm/boss_yuki.vrm', gender: 'female', boss: true, slot: 2, thumb: './assets/boss_yuki.webp' },
  boss_seah: { id: 'boss_seah', name: '세아', en: 'Seah', url: './assets/vrm/boss_seah.vrm', gender: 'female', boss: true, slot: 3, thumb: './assets/boss_seah.webp' },
  boss_seonwoo: { id: 'boss_seonwoo', name: '선우', en: 'Seonwoo', url: './assets/vrm/boss_seonwoo.vrm', gender: 'male', boss: true, slot: 4, thumb: './assets/boss_seonwoo.webp' },
};
export const PLAYER_VRM_IDS = ['siwoo', 'harin'];
export const BOSS_VRM_IDS = ['boss_yerin', 'boss_ayoung', 'boss_yuki', 'boss_seah', 'boss_seonwoo'];
export const VRM_IDS = PLAYER_VRM_IDS.concat(BOSS_VRM_IDS);
export function isVrmId(id) { return Object.prototype.hasOwnProperty.call(VRM_DEFS, id); }
export function isBossVrmId(id) { return BOSS_VRM_IDS.indexOf(id) >= 0; }
export function vrmDef(id) { return VRM_DEFS[id] || null; }

/* ---------------- 리타게팅 상수 ----------------
 * Athlete 관절의 로컬 축 = 캐릭터 공간(정면 +Z, 오른쪽 -X) 기준이고 모든 관절의 휴식 회전은 항등입니다.
 * VRoid VRM 의 휴식 자세는 T-포즈(팔이 ±X 옆으로)라서, 팔만 "T-포즈 옆방향 → 팔 자연스러운 아래(-Y)" 로
 * 미리 돌려 두는 보정 C 를 곱한 뒤 Athlete 델타 회전을 얹습니다.
 *   · Athlete armL(side -1, 월드 -X) = 라켓을 쥔 오른손  → VRM rightUpperArm/LowerArm/Hand
 *   · Athlete legL(side -1) = 라켓 쪽 오른다리           → VRM rightUpperLeg/LowerLeg/Foot
 */
const Y_DOWN = new THREE.Vector3(0, -1, 0);
const C_RIGHT = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(-1, 0, 0), Y_DOWN);   // (-1,0,0) → (0,-1,0)
const C_LEFT = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(1, 0, 0), Y_DOWN);     // ( 1,0,0) → (0,-1,0)
const C_RIGHT_INV = C_RIGHT.clone().invert();
const Q_ID = new THREE.Quaternion();

/* VRM humanBone 이름 → Athlete 관절 키(computeAth) + 팔 보정 */
const JOINT_MAP = [
  ['hips', 'hips', null],
  /* v1.28.76 — 척추 곡선(골반→척추→흉추→어깨): torso 회전을 spine 55% + chest 45% 로 나눠
   *  한 관절에 몰리지 않고 실제 등허리처럼 부드럽게 휘며 어깨로 이어지게 합니다. */
  ['spine', 'torso', 'S'],
  ['chest', 'torso', 'C'],
  ['head', 'head', null],
  ['rightUpperArm', 'rShoulder', 'R'],
  ['rightLowerArm', 'rElbow', 'R'],
  ['rightHand', 'rHand', 'R'],
  ['leftUpperArm', 'lShoulder', 'L'],
  ['leftLowerArm', 'lElbow', 'L'],
  ['leftHand', 'lHand', 'L'],
  ['rightUpperLeg', 'rHip', null],
  ['rightLowerLeg', 'rKnee', null],
  ['rightFoot', 'rFoot', null],
  ['leftUpperLeg', 'lHip', null],
  ['leftLowerLeg', 'lKnee', null],
  ['leftFoot', 'lFoot', null],
];

function blankAq() {
  return {
    hips: new THREE.Quaternion(), torso: new THREE.Quaternion(), head: new THREE.Quaternion(),
    rShoulder: new THREE.Quaternion(), rElbow: new THREE.Quaternion(), rHand: new THREE.Quaternion(),
    lShoulder: new THREE.Quaternion(), lElbow: new THREE.Quaternion(), lHand: new THREE.Quaternion(),
    rHip: new THREE.Quaternion(), rKnee: new THREE.Quaternion(), rFoot: new THREE.Quaternion(),
    lHip: new THREE.Quaternion(), lKnee: new THREE.Quaternion(), lFoot: new THREE.Quaternion(),
  };
}

/* Athlete 관절의 캐릭터 공간 누적 회전 (휴식 = 전부 항등이므로 로컬 회전을 그대로 곱해 내려갑니다) */
function computeAth(ath, out) {
  out.hips.copy(ath.hips.quaternion);
  out.torso.multiplyQuaternions(out.hips, ath.torso.quaternion);
  out.head.multiplyQuaternions(out.torso, ath.head.quaternion);
  out.rShoulder.multiplyQuaternions(out.torso, ath.armL.shoulder.quaternion);
  out.rElbow.multiplyQuaternions(out.rShoulder, ath.armL.elbow.quaternion);
  out.rHand.multiplyQuaternions(out.rElbow, ath.armL.hand.quaternion);
  out.lShoulder.multiplyQuaternions(out.torso, ath.armR.shoulder.quaternion);
  out.lElbow.multiplyQuaternions(out.lShoulder, ath.armR.elbow.quaternion);
  out.lHand.multiplyQuaternions(out.lElbow, ath.armR.hand.quaternion);
  out.rHip.multiplyQuaternions(out.hips, ath.legL.hip.quaternion);
  out.rKnee.multiplyQuaternions(out.rHip, ath.legL.knee.quaternion);
  out.rFoot.multiplyQuaternions(out.rKnee, ath.legL.ankle.quaternion);
  out.lHip.multiplyQuaternions(out.hips, ath.legR.hip.quaternion);
  out.lKnee.multiplyQuaternions(out.lHip, ath.legR.knee.quaternion);
  out.lFoot.multiplyQuaternions(out.lKnee, ath.legR.ankle.quaternion);
}

function disposeObj(root) {
  if (!root) return;
  root.traverse((o) => {
    if (o.geometry) o.geometry.dispose();
    if (o.material) (Array.isArray(o.material) ? o.material : [o.material]).forEach((m) => {
      if (m.map) m.map.dispose();
      m.dispose();
    });
  });
}

/* v1.28.76 — 텍스처 평균 밝기(0..1) — 밝은 옷감(하린 민트 후드)과 어두운 옷감(시우 네이비)을 구분해 톤을 다르게 내립니다 */
function texAvgLum(map) {
  try {
    const img = map && map.image;
    if (!img || !img.width) return 0.5;
    const c = document.createElement('canvas'); c.width = 8; c.height = 8;
    const g = c.getContext('2d'); g.drawImage(img, 0, 0, 8, 8);
    const d = g.getImageData(0, 0, 8, 8).data;
    let s = 0, n = 0;
    for (let i = 0; i < d.length; i += 4) {
      if (d[i + 3] > 128) { s += (0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2]) / 255; n += 1; }
    }
    return n ? s / n : 0.5;
  } catch (e) { return 0.5; }
}

/* v1.28.76 — 셀 톤(3단 그라데이션) 램프: 애니 원화 느낌을 유지하면서 몸·옷감에 조명 명암을 살립니다 */
let _toonRamp = null;
function toonRamp() {
  if (_toonRamp) return _toonRamp;
  const data = new Uint8Array([104, 162, 220, 255]);
  const tex = new THREE.DataTexture(data, 4, 1, THREE.RedFormat);
  tex.minFilter = THREE.NearestFilter; tex.magFilter = THREE.NearestFilter;
  tex.generateMipmaps = false;
  tex.needsUpdate = true;
  _toonRamp = tex;
  return tex;
}

/* v1.28.76 — AI 라이벌 틴트용 텍스처 재채색:
 *  원본 픽셀의 휘도(명암·주름·이음새)를 유지한 채 대상 색 계열로 다시 칠합니다.
 *   · 상의(Tops)      → 크림슨 #d93b44
 *   · 하의(Bottoms)   → 다크 차콜 #1f2229
 *   · 신발(Shoes)     → 다크 차콜 #2b2f38
 *  (지도 톤만 바꾸는 대신 휘도→색 램프로 칠해 시우의 네이비·하린의 민트 둘 다 선명한 크림슨이 됩니다) */
const RIVAL_TINT = { tops: '#d93b44', bottoms: '#1f2229', shoes: '#2b2f38' };
/* v1.28.76 — 얼굴 피부(Face_00_SKIN) 따뜻한 살구빛 톤:
 *  ACES 톤매핑(노출 1.20)에서 밝은 원화 피부가 흰 밀랍처럼 창백하게 떠 보이던 것을
 *  몸 피부 Toon(#ba9b8b)·체육관 조명 톤에 어울리게 보정합니다.
 *  눈·눈썹·입(Eye/Brow/Eyeline/Mouth) 원화 장식은 건드리지 않습니다. */
const FACE_SKIN_TINT = '#e0b49a';
const _recolorCache = new Map();
/* v1.28.91 — GPU 컨텍스트 복구 후 2D 캔버스 내용 소실 대비: 재채색 캔버스 텍스처 재그리기 목록 */
const _recolorReg = [];
function _recolorPaint(c, img, hex) {
  const w = img.width, h = img.height;
  if (c.width !== w || c.height !== h) { c.width = w; c.height = h; }
  const g = c.getContext('2d');
  g.clearRect(0, 0, w, h);
  g.drawImage(img, 0, 0, w, h);
  const im = g.getImageData(0, 0, w, h); const d = im.data;
  const tr = parseInt(hex.slice(1, 3), 16), tg = parseInt(hex.slice(3, 5), 16), tb = parseInt(hex.slice(5, 7), 16);
  for (let i = 0; i < d.length; i += 4) {
    if (d[i + 3] === 0) continue;
    const L = (0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2]) / 255;      // 원본 휘도 0..1
    const k = 0.42 + Math.min(1, L * 1.30) * 0.38;                               // 어두운 주름은 남기고 밝은 면은 색이 살게(과노출 방지 — 최대 0.80)
    d[i] = Math.min(255, Math.round(tr * k)); d[i + 1] = Math.min(255, Math.round(tg * k)); d[i + 2] = Math.min(255, Math.round(tb * k));
  }
  g.putImageData(im, 0, 0);
}
/** v1.28.91 — GPU 복구 시 재채색 캔버스 텍스처(하린 상의·하의·신발)를 다시 그립니다. */
/** v1.28.91 — 검증용: 재채색 캔버스 텍스처(의상) 상태 — GPU 복구 후 빈 캔버스(blank)가 남지 않았는지 확인 */
/** v1.28.91 — 검증용: 재채색 캔버스 텍스처(의상) 상태 — 전체 캔버스를 샘플링해 빈 캔버스(blank)가 남았는지 확인 */
export function vrmRecolorStats() {
  const out = { total: _recolorReg.length, blank: 0, list: [] };
  for (let i = 0; i < _recolorReg.length; i++) {
    const r = _recolorReg[i];
    let st = null;
    try {
      const c = r.tex.image;
      const g = c.getContext('2d');
      const w = c.width, h = c.height;
      const d = g.getImageData(0, 0, w, h).data;
      const stride = Math.max(1, Math.floor(w * h / 4096));
      let a = 0, n = 0, op = 0, rr = 0, gg = 0, bb = 0;
      for (let idx = 0; idx < w * h; idx += stride) {
        const k = idx * 4;
        a += d[k + 3]; n++;
        if (d[k + 3] > 16) { op++; rr += d[k]; gg += d[k + 1]; bb += d[k + 2]; }
      }
      const cov = op / Math.max(1, n);
      st = { hex: r.hex, w: w, h: h, cov: +cov.toFixed(3), a: Math.round(a / Math.max(1, n)), mean: op ? Math.round((rr + gg + bb) / (3 * op)) : 0,
        r: op ? Math.round(rr / op) : 0, g: op ? Math.round(gg / op) : 0, b: op ? Math.round(bb / op) : 0 };
      if (st.cov < 0.02 || st.mean < 6) out.blank += 1;
    } catch (e) { st = { err: String(e && e.message || e) }; }
    out.list.push(st);
  }
  return out;
}
export function repaintVrmCanvasTextures() {
  let n = 0;
  for (let i = 0; i < _recolorReg.length; i++) {
    const r = _recolorReg[i];
    try {
      const img = r.img;
      if (!img || !img.width) continue;
      _recolorPaint(r.tex.image, img, r.hex);
      r.tex.needsUpdate = true;
      n += 1;
    } catch (e) { /* 무시 */ }
  }
  return n;
}
function recolorTex(map, hex, key) {
  if (!map || !map.image || !map.image.width) return null;
  const ck = (map.uuid || '') + '|' + key;
  if (_recolorCache.has(ck)) return _recolorCache.get(ck);
  try {
    const img = map.image;
    const w = img.width, h = img.height;
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    _recolorPaint(c, img, hex);
    const tex = new THREE.CanvasTexture(c);
    tex.flipY = map.flipY; tex.wrapS = map.wrapS; tex.wrapT = map.wrapT;
    tex.colorSpace = map.colorSpace; tex.anisotropy = map.anisotropy || 1;
    tex.minFilter = map.minFilter; tex.magFilter = map.magFilter;
    tex.needsUpdate = true;
    _recolorCache.set(ck, tex);
    _recolorReg.push({ tex: tex, img: img, hex: hex });
    return tex;
  } catch (e) { return null; }
}

export class VrmAvatar {
  constructor(gltf, def, opts) {
    opts = opts || {};
    this.def = def;
    this.opts = opts;
    /* v1.28.83 — 얼굴·눈 텍스처 비등방성 필터 상한(호출한 쪽이 renderer 최대값을 넘김, 최대 8) */
    this.maxAniso = Math.max(1, Math.min(8, opts.maxAniso || 8));
    this.model = gltf.scene;
    this.parser = gltf.parser;
    this.holder = new THREE.Group();
    this.holder.name = 'vrm-avatar-' + def.id;
    this.holder.add(this.model);

    /* ---- humanBones 매핑 (GLTFLoader associations: 노드 인덱스 → Object3D) ---- */
    const vrm = this.parser.json.extensions.VRMC_vrm;
    const hb = (vrm && vrm.humanoid && vrm.humanoid.humanBones) || {};
    const nodeToObj = new Map();
    this.parser.associations.forEach((v, k) => { if (v && v.nodes !== undefined) nodeToObj.set(v.nodes, k); });
    this.bones = {};
    for (const [name] of JOINT_MAP) {
      const h = hb[name];
      this.bones[name] = h ? (nodeToObj.get(h.node) || null) : null;
    }
    this.missing = JOINT_MAP.filter(([n]) => !this.bones[n]).map(([n]) => n);

    /* ---- 휴식 자세 월드 회전 + 스케일(골반 높이 0.96m 에 맞춤) ---- */
    this.model.updateMatrixWorld(true);
    this.restWorld = new Map();
    this.model.traverse((o) => {
      if (o.isBone) {
        const q = new THREE.Quaternion();
        o.getWorldQuaternion(q);
        this.restWorld.set(o, q);
      }
    });
    const hipsBone = this.bones.hips;
    const hp = new THREE.Vector3();
    if (hipsBone) hipsBone.getWorldPosition(hp);
    this.hipsRestY = Math.max(0.5, hp.y || 1.0);
    this.scale = 0.96 / this.hipsRestY;
    /* v1.28.76 — 로비 프레이밍용: 머리 본 → 머리끝(머리카락) 높이를 휴식 자세 바운드로 실측 */
    try {
      const bb = new THREE.Box3().setFromObject(this.model);
      const hr = new THREE.Vector3();
      if (this.bones.head) this.bones.head.getWorldPosition(hr);
      this.headTopOffset = Math.max(0.15, Math.min(0.32, bb.max.y - hr.y));
    } catch (e) { this.headTopOffset = 0.225; }

    /* ---- 머티리얼·메시 정리 ---- */
    this.meshes = [];
    this.faces = [];
    this.mats = { toon: 0, face: 0, faceSkin: 0, faceSkinTint: FACE_SKIN_TINT, skinTonals: [], rival: null };
    const isRival = !!opts.rival;
    this.model.traverse((o) => {
      if (!o.isMesh) return;
      o.frustumCulled = false;            // 스키닝 메시 컬링 튐 방지
      o.castShadow = true;
      o.receiveShadow = false;
      const m = o.material;
      if (m) {
        /* v1.28.76 — 시우·하린 과노출/다리 톤 보정 + 옷감 입체감:
         *  KHR_materials_unlit(MeshBasicMaterial)은 원화 색이 그대로 나와 체육관 조명에서 피부·민트 후드가
         *  하얗게 날아갔습니다. 얼굴·눈·눈썹·입(작은 장식)은 또렷한 원화 톤을 유지하고,
         *  몸·옷감·머리·신발은 3단 셀 톤(Toon)으로 바꿔 조명 반응·명암을 살리고 피부는 따뜻하게 내립니다. */
        const nm = String(m.name || '');
        const isFace = /Face|Eye|Brow|Eyeline|Mouth/i.test(nm);
        if (m.isMeshBasicMaterial && !isFace) {
          const isSkin = /SKIN/i.test(nm);
          const isHair = /HAIR/i.test(nm);
          const isTops = /Tops/i.test(nm);
          const isBottoms = /Bottoms/i.test(nm);
          const isShoes = /Shoes/i.test(nm);
          const lum = isSkin || isHair ? 0.5 : texAvgLum(m.map);
          /* v1.28.76 — AI 라이벌: 상의 크림슨 · 하의/신발 다크 차콜 재채색(원본 휘도 유지) */
          let rivalRole = '';
          let mapUse = m.map || null;
          if (isRival && isTops) { rivalRole = 'tops'; mapUse = recolorTex(m.map, RIVAL_TINT.tops, 'rival-tops') || mapUse; }
          else if (isRival && (isBottoms || isShoes)) {
            rivalRole = isBottoms ? 'bottoms' : 'shoes';
            mapUse = recolorTex(m.map, RIVAL_TINT[rivalRole], 'rival-' + rivalRole) || mapUse;
          }
          const tm = new THREE.MeshToonMaterial({
            name: nm,
            map: mapUse,
            gradientMap: toonRamp(),
            alphaTest: m.alphaTest || 0,
            transparent: !!m.transparent,
            opacity: m.opacity == null ? 1 : m.opacity,
            side: m.side,
          });
          let tint = 0;
          if (rivalRole) { tint = 0xffffff; tm.color.setHex(0xffffff); }        // 재채색 텍스처 색을 그대로 사용
          else if (isSkin) { tint = 0xba9b8b; tm.color.setHex(tint); }          // 따뜻한 피부톤(과노출 제거 — 체육관 조명에서도 자연스러운 살색)
          else if (isHair) { tint = 0xdcd2cc; tm.color.setHex(tint); }
          else if (lum > 0.58) { tint = 0x7c8073; tm.color.setRGB(0.19, 0.205, 0.17); } // 밝은 옷감(하린 민트 후드) — 날아가지 않게 톤다운
          else { tint = 0xbcc2c7; tm.color.setRGB(0.74, 0.76, 0.78); }                   // 어두운 옷감(시우 네이비 등)
          if (tm.transparent) tm.depthWrite = false;
          tm.toneMapped = true;
          o.material = tm;
          this.mats.toon += 1;
          this.mats.skinTonals.push({ name: nm, skin: isSkin, toon: true, lum: +lum.toFixed(2),
            color: '#' + tm.color.getHexString(), hex: tint, rival: rivalRole || undefined });
          if (rivalRole) {
            if (!this.mats.rival) this.mats.rival = { on: true, tops: RIVAL_TINT.tops, dark: RIVAL_TINT.bottoms, roles: [] };
            this.mats.rival.roles.push({ name: nm, role: rivalRole, hex: RIVAL_TINT[rivalRole], recolored: mapUse !== (m.map || null) });
          }
          m.map = null;
          m.dispose();
        } else if (m.isMeshBasicMaterial) {
          /* 얼굴·눈·눈썹·입 — 원화 색 유지(약한 톤다운만).
           * v1.28.76 — Face_00_SKIN(얼굴 피부)은 따뜻한 살구빛(#e0b49a)으로: 라이벌 빨간 후드·체육관 조명에서
           *  창백하게 떠 보이던 얼굴을 몸 피부(#ba9b8b)와 어우러지게. 눈·눈썹·입은 기존 0.92 톤다운만 유지. */
          m.toneMapped = true;
          if (isFace && /SKIN/i.test(nm)) {
            m.color.set(FACE_SKIN_TINT);          // setHex 는 숫자만 받음 — 문자열은 set() (sRGB→linear 변환)
            this.mats.faceSkin += 1;
          } else if (/Eye/i.test(nm)) {
            /* v1.28.83 — 눈동자·하이라이트·흰자는 원화 색을 그대로(어둡게 하지 않음) → 눈이 또렷·선명 */
          } else {
            m.color.multiplyScalar(0.92);
          }
          if (m.transparent) { m.depthWrite = false; }
          m.needsUpdate = true;
          this.mats.face += 1;
        } else {
          m.toneMapped = true;
          m.needsUpdate = true;
        }
      }
      /* v1.28.83 — 얼굴·눈 텍스처 선명도: sRGB 색공간 + 비등방성 필터(최대 8x) + 트라이리니어 밉맵 */
      const mmArr = Array.isArray(o.material) ? o.material : (o.material ? [o.material] : []);
      for (let mi = 0; mi < mmArr.length; mi++) {
        const mm = mmArr[mi];
        for (const tk of ['map', 'emissiveMap']) {
          const tx = mm[tk];
          if (tx && tx.isTexture) {
            tx.colorSpace = THREE.SRGBColorSpace;
            tx.anisotropy = this.maxAniso;
            tx.generateMipmaps = true;
            tx.minFilter = THREE.LinearMipmapLinearFilter;
            tx.magFilter = THREE.LinearFilter;
            tx.needsUpdate = true;
          }
        }
      }
      this.meshes.push(o);
      if (o.morphTargetDictionary) {
        const d = o.morphTargetDictionary;
        if (d.Fcl_EYE_Close !== undefined || d.Fcl_ALL_Joy !== undefined) {
          this.faces.push({ mesh: o, dict: d });
        }
      }
    });

    /* ---- 본 순회용 사전 계산 (부모 우선 순서 = traverse pre-order) ---- */
    this.nodes = [];
    const idx = new Map();
    this.model.traverse((o) => {
      if (o === this.model) return;
      idx.set(o, this.nodes.length);
      this.nodes.push(o);
    });
    this.parentIdx = this.nodes.map((o) => (o.parent === this.model ? -1 : idx.get(o.parent)));
    this.mapInfo = new Array(this.nodes.length).fill(null);
    for (const [vrmName, joint, armSide] of JOINT_MAP) {
      const b = this.bones[vrmName];
      if (!b) continue;
      const i = idx.get(b);
      if (i === undefined) continue;
      this.mapInfo[i] = {
        joint, mode: armSide === 'S' ? 'spine' : (armSide === 'C' ? 'chest' : null),
        C: armSide === 'R' ? C_RIGHT : (armSide === 'L' ? C_LEFT : null),
      };
    }
    this.wq = this.nodes.map(() => new THREE.Quaternion());
    this.aq = blankAq();

    /* v1.28.83 — 라켓 그립 파지(grip curl): 오른손 손가락 본(Index·Middle·Ring·Little·Thumb 1·2·3)을
     *  손바닥 안쪽으로 말아 쥐어 라켓 손잡이를 "손에 꽉 쥔" 모습으로 만듭니다.
     *  (실기기 제보: "캐릭이 라캣을 제대로 안잡고 있고" — 손가락이 펴진 채 라켓이 손에 얹혀만 있었습니다)
     *  · 손바닥 굽힘 방향 N = normalize(cross(손끝 방향 F, 손허리 선 K)) — VRoid T-포즈(손바닥 아래) 기준
     *  · 각 관절의 굽힘 축 = normalize(cross(그 관절의 손끝 방향, N)) 을 관절 로컬 축으로 바꿔 미리 곱해 둡니다 */
    this.curlMap = new Map();
    /* v1.28.91 — 양손 손가락 포즈 맵(그립·주먹·브이·둥근손·편안·활짝). 오른손=라켓 그립, 왼손=빈손 귀여운 포즈 */
    this.handCurl = { R: {}, L: {} };
    this.fingerSide = new Map();
    try {
      const bwAll = { R: {}, L: {} };
      this.model.traverse((o) => {
        if (!o.isBone) return;
        const nm = o.name || '';
        const m = nm.match(/(?:^|_|[^a-z])([LR])[_ ]?(Index|Middle|Ring|Little|Thumb)([123])(?:$|_|\b)/) || nm.match(/(right|left)(Index|Middle|Ring|Little|Thumb)(Proximal|Intermediate|Distal|1|2|3)/i);
        if (!m) return;
        const side = /^(r|right)$/i.test(m[1]) ? 'R' : 'L';
        const digit = m[2].charAt(0).toUpperCase() + m[2].slice(1).toLowerCase();
        const segRaw = m[3];
        const seg = (/1|Prox/i.test(segRaw)) ? 1 : ((/2|Inter/i.test(segRaw)) ? 2 : 3);
        if (!bwAll[side][digit]) bwAll[side][digit] = [null, null, null];
        bwAll[side][digit][seg - 1] = o;
      });
      this._fingerChains = bwAll.R;
      const wp = (b) => { const v = new THREE.Vector3(); b.getWorldPosition(v); return v; };
      /* [Index, Middle, Ring, Little, Thumb] 관절 3개 굽힘(rad) */
      const SETS = {
        grip:    { Index: [1.02, 1.22, 0.80], Middle: [1.06, 1.26, 0.84], Ring: [1.08, 1.28, 0.86], Little: [1.10, 1.30, 0.88], Thumb: [0.42, 0.55, 0.50] },
        fist:    { Index: [1.05, 1.25, 0.85], Middle: [1.08, 1.28, 0.88], Ring: [1.10, 1.30, 0.90], Little: [1.12, 1.32, 0.92], Thumb: [0.50, 0.65, 0.55] },
        soft:    { Index: [0.50, 0.65, 0.50], Middle: [0.52, 0.68, 0.52], Ring: [0.55, 0.72, 0.55], Little: [0.58, 0.75, 0.58], Thumb: [0.20, 0.28, 0.22] },
        relaxed: { Index: [0.26, 0.38, 0.30], Middle: [0.28, 0.40, 0.32], Ring: [0.30, 0.42, 0.34], Little: [0.33, 0.45, 0.36], Thumb: [0.10, 0.16, 0.12] },
        open:    { Index: [0.10, 0.16, 0.12], Middle: [0.10, 0.16, 0.12], Ring: [0.12, 0.18, 0.14], Little: [0.14, 0.20, 0.16], Thumb: [0.06, 0.10, 0.08] },
        peace:   { Index: [0.04, 0.08, 0.05], Middle: [0.04, 0.08, 0.05], Ring: [0.95, 1.15, 0.82], Little: [0.98, 1.18, 0.85], Thumb: [0.55, 0.70, 0.55] },
      };
      for (const side of ['R', 'L']) {
        const bw = bwAll[side];
        const hb = side === 'R' ? this.bones.rightHand : this.bones.leftHand;
        const m1 = bw.Middle && bw.Middle[0], i1 = bw.Index && bw.Index[0], l1 = bw.Little && bw.Little[0];
        if (!hb || !m1 || !i1 || !l1) continue;
        const w0 = wp(hb), pm1 = wp(m1), pi1 = wp(i1), pl1 = wp(l1);
        const F0 = pm1.clone().sub(w0).normalize();
        const K0 = pl1.clone().sub(pi1).normalize();
        const N0 = new THREE.Vector3().crossVectors(F0, K0).normalize();
        if (side === 'R') this._palmN = N0.clone();
        const axes = [];
        for (const digit of Object.keys(bw)) {
          const chain = bw[digit];
          for (let s = 0; s < 3; s++) {
            const b = chain[s]; if (!b) continue;
            const nb = chain[s + 1];
            let fd;
            if (nb) fd = wp(nb).sub(wp(b)).normalize();
            else if (s > 0 && chain[s - 1]) fd = wp(b).sub(wp(chain[s - 1])).normalize();
            else continue;
            const axisW = new THREE.Vector3().crossVectors(fd, N0);
            if (axisW.lengthSq() < 1e-8) continue;
            axisW.normalize();
            const rw = (this.restWorld.get(b) || Q_ID).clone().invert();
            const axisL = axisW.clone().applyQuaternion(rw).normalize();
            axes.push({ b, digit, s, axisL });
          }
        }
        for (const setName of Object.keys(SETS)) {
          const ANG = SETS[setName];
          const map = new Map();
          for (const ax of axes) {
            const a = ANG[ax.digit] ? ANG[ax.digit][ax.s] : 0;
            map.set(ax.b, ax.b.quaternion.clone().multiply(new THREE.Quaternion().setFromAxisAngle(ax.axisL, a)));
          }
          this.handCurl[side][setName] = map;
        }
        for (const b of this.handCurl[side].relaxed.keys()) this.fingerSide.set(b, side);
      }
      this.curlMap = (this.handCurl.R && this.handCurl.R.grip) || new Map();
    } catch (e) { /* 손가락 파지 계산 실패는 아바타 동작을 막지 않음 */ }


    /* v1.28.83 — 그립 해부학: 손가락을 말아 쥔 자세에서 네 손가락(집게·중지·약지·새끼) 둘째 관절의 중심 =
     *  라켓 손잡이가 지나야 할 자리. 손허리 선(집게→새끼) = 손잡이 축.
     *  라켓을 이 점·축에 맞춰 배치해 "손에 꽉 쥔" 모습으로 만듭니다(실기기 제보: 라켓을 제대로 안 잡고 있음). */
    this.gripAnat = null;
    try {
      const bw = this._fingerChains || {};
      const digits4 = ['Index', 'Middle', 'Ring', 'Little'];
      const chains = digits4.map((d) => bw[d] || []);
      if (chains.every((c) => c[0] && c[1] && c[2]) && this.bones.rightHand && this.curlMap.size >= 12) {
        const saved = [];
        this.curlMap.forEach((q, b) => { saved.push([b, b.quaternion.clone()]); b.quaternion.copy(q); });
        this.model.updateMatrixWorld(true);
        const WP = (b) => { const v = new THREE.Vector3(); b.getWorldPosition(v); return v; };
        /* 말아 쥔 손가락 3관절(손허리·중간·끝) 12점을 지나는 원(카사 피팅) = 주먹 구멍(라켓 손잡이가 들어갈 자리)
         *  · 손잡이 축 = 네 손가락 말림 축의 평균(평면이 서로 조금 달라도 공통 평면으로 감기게) */
        const sumAxis = new THREE.Vector3();
        for (let i = 0; i < 4; i++) {
          const p1 = WP(chains[i][0]), p2 = WP(chains[i][1]);
          const fd = p2.clone().sub(p1).normalize();
          const ax = new THREE.Vector3().crossVectors(fd, this._palmN || new THREE.Vector3(0, -1, 0));
          if (ax.lengthSq() > 1e-8) sumAxis.add(ax.normalize());
        }
        if (sumAxis.lengthSq() < 1e-8) sumAxis.copy(this._palmN || new THREE.Vector3(0, -1, 0));
        const axisW = sumAxis.normalize();
        const pts3 = [];
        for (let i = 0; i < 4; i++) for (let k = 0; k < 3; k++) pts3.push(WP(chains[i][k]));
        const c0 = new THREE.Vector3();
        pts3.forEach((p) => c0.add(p));
        c0.multiplyScalar(1 / pts3.length);
        const u = new THREE.Vector3(1, 0, 0).cross(axisW);
        if (u.lengthSq() < 0.01) u.set(0, 1, 0).cross(axisW);
        u.normalize();
        const v = new THREE.Vector3().crossVectors(axisW, u).normalize();
        let Sxx = 0, Sxy = 0, Syy = 0, Sx = 0, Sy = 0, Sxz = 0, Syz = 0, Sz = 0, n = 0;
        for (const p of pts3) {
          const d = p.clone().sub(c0); const x = d.dot(u), y = d.dot(v); const z = x * x + y * y;
          Sxx += x * x; Sxy += x * y; Syy += y * y; Sx += x; Sy += y; Sxz += x * z; Syz += y * z; Sz += z; n += 1;
        }
        const A3 = [[Sxx, Sxy, Sx, Sxz], [Sxy, Syy, Sy, Syz], [Sx, Sy, n, Sz]];
        for (let i = 0; i < 3; i++) {
          let piv = i;
          for (let r = i + 1; r < 3; r++) if (Math.abs(A3[r][i]) > Math.abs(A3[piv][i])) piv = r;
          const tmp = A3[i]; A3[i] = A3[piv]; A3[piv] = tmp;
          const dv = A3[i][i] || 1e-9;
          for (let c = i; c < 4; c++) A3[i][c] /= dv;
          for (let r = 0; r < 3; r++) { if (r === i) continue; const f = A3[r][i]; for (let c = i; c < 4; c++) A3[r][c] -= f * A3[i][c]; }
        }
        const cx = A3[0][3] / 2, cy = A3[1][3] / 2;
        const center = c0.clone().addScaledVector(u, cx).addScaledVector(v, cy);
        const radii = pts3.map((p) => { const d = p.clone().sub(center); const al = d.dot(axisW); return Math.sqrt(Math.max(0, d.lengthSq() - al * al)); });
        const wh = WP(this.bones.rightHand);
        saved.forEach(([b, q]) => { b.quaternion.copy(q); });
        this.model.updateMatrixWorld(true);
        this.gripAnat = { center: center.clone(), axisW: axisW.clone(), wrist: wh.clone(),
          radius: +(radii.reduce((a, b) => a + b, 0) / radii.length).toFixed(4),
          rMin: +Math.min(...radii).toFixed(4), rMax: +Math.max(...radii).toFixed(4) };
      }
    } catch (e) { this.gripAnat = null; }

    /* v1.28.76 — 몸 쏠림(Lean & Bank) 동역학 상태: 루트 이동 속도·가속도를 캐릭터 기준으로 추적 */
    this._hasPrev = false;
    this._prevX = 0; this._prevZ = 0;
    this._vR = 0; this._vF = 0;       // 스무딩된 오른쪽/앞 속도 (m/s)
    this._aR = 0; this._aF = 0;       // 스무딩된 오른쪽/앞 가속도 (m/s²)
    this._roll = 0; this._pitch = 0;  // 스무딩된 몸 기울기 (rad)
    this._qExtra = new THREE.Quaternion();
    this._qTmp = new THREE.Quaternion();
    this._eTmp = new THREE.Euler();

    /* ---- 표정 상태 ---- */
    this.blinkNext = 3.2 + Math.random() * 3.0;   /* v1.28.91 — 깜빡임은 드물게(4.5~7.7초 간격) · 1회 0.085초 */
    this.blinkT = -1;
    this.happy = 0;
    this.smile = 0;      /* v1.28.91 — 눈 뜬 미소(Fcl_ALL_Fun) */
    this.joy = 0;        /* v1.28.91 — 입꼬리만 살짝(ALL_Joy 소량) */
    this.surprised = 0;
    this.relaxed = 0;

    this.racket = null;
    this.racketHead = null;
    this.racketDetached = false;
    this.attached = false;
    this.ready = true;
    /* v1.28.83 — 로드 완료 후 투명→표시 페이드인(실기기 제보: 라이벌이 도형에서 VRM 으로 툭 바뀌던 깜빡임) */
    this._fade = null;
    this._fadeMats = null;
  }

  /* v1.28.83 — 부착 직후 0→1 투명도 페이드인(짧게 0.20~0.22초) */
  startFade(dur) {
    if (!this._fadeMats) {
      const seen = new Set();
      this._fadeMats = [];
      for (let i = 0; i < this.meshes.length; i++) {
        const mt = this.meshes[i].material;
        if (!mt || seen.has(mt)) continue;
        seen.add(mt);
        this._fadeMats.push({ m: mt, opacity: mt.opacity == null ? 1 : mt.opacity, transparent: !!mt.transparent, depthWrite: !!mt.depthWrite });
      }
    }
    this._fade = { t: 0, dur: Math.max(0.05, dur || 0.22) };
    for (let i = 0; i < this._fadeMats.length; i++) {
      const fm = this._fadeMats[i];
      fm.m.transparent = true; fm.m.opacity = 0; fm.m.depthWrite = false; fm.m.needsUpdate = true;
    }
  }

  /* 현재 장착 라켓(buildRacketModel cfg)을 rightHand 그립에 부착 */
  setRacket(cfg) {
    if (this.racket) {
      if (this.racket.parent) this.racket.parent.remove(this.racket);
      disposeObj(this.racket);
      this.racket = null; this.racketHead = null;
    }
    if (!cfg || !this.opts.makeRacket || !this.bones.rightHand) return;
    let r;
    try { r = this.opts.makeRacket(cfg); } catch (e) { return; }
    if (!r || !r.group) return;
    const gripLen = r.body && r.body.gripLen ? r.body.gripLen : 0.198;
    const hand = this.bones.rightHand;
    const rest = this.restWorld.get(hand) || Q_ID;
    const restInv = rest.clone().invert();
    let p, q;
    const ga = this.gripAnat;
    if (ga) {
      /* v1.28.83 — 손 해부 기준 배치: 말아 쥔 네 둘째 관절의 중심(그립 중심)에 손잡이 지점(로컬 (0, t0·L, 0))을 맞추고
       *  손잡이 축을 손허리 선(집게→새끼)에 정렬. 기존 GRIP_TILT 자세(Q_a)에서 최소 회전(짧은 호)으로 축만 맞춰
       *  라켓 면 방향은 그대로 유지합니다. (VRM 모델은 미터 단위 그대로라 스케일 보정 없음) */
      const Q_a = new THREE.Quaternion().setFromEuler(new THREE.Euler(1.15, 0, 0.10));
      const oldShaftW = new THREE.Vector3(0, 1, 0).applyQuaternion(Q_a);
      const axis = ga.axisW.clone();
      if (axis.dot(oldShaftW) < 0) axis.negate();            // 라켓 헤드가 향하던 쪽(집게 손가락 쪽) 유지
      const qAlign = new THREE.Quaternion().setFromUnitVectors(oldShaftW, axis);
      const Qw = qAlign.clone().multiply(Q_a);
      q = restInv.clone().multiply(Qw);
      const t0 = 0.18;
      const cLocal = ga.center.clone().sub(ga.wrist).applyQuaternion(restInv);
      p = cLocal.clone().sub(new THREE.Vector3(0, t0 * gripLen, 0).applyQuaternion(q));
    } else {
      /* 기존: Athlete 손 로컬 → VRM rightHand 로컬 */
      const GRIP_TILT = new THREE.Euler(1.15, 0, 0.10);
      const gripCenter = new THREE.Vector3(0, gripLen / 2, 0).applyEuler(GRIP_TILT);
      const shaftDir = new THREE.Vector3(0, 1, 0).applyEuler(GRIP_TILT);
      const fist = new THREE.Vector3(0, -0.048, 0.006);
      const Q_a = new THREE.Quaternion().setFromEuler(GRIP_TILT);
      const P_a = fist.clone().addScaledVector(shaftDir, gripLen * 0.28).sub(gripCenter);
      p = P_a.applyQuaternion(C_RIGHT_INV).applyQuaternion(restInv);
      q = restInv.clone().multiply(C_RIGHT_INV).multiply(Q_a);
    }
    r.group.position.copy(p);
    r.group.quaternion.copy(q);
    r.group.scale.setScalar(1);
    hand.add(r.group);
    this.racket = r.group;
    /* 스윙 리본·검증용 궤적 좌표(라켓 헤드는 그립 로컬 +Y = r.headCY) */
    this.racketHead = new THREE.Object3D();
    this.racketHead.position.y = r.headCY || 0.62;
    r.group.add(this.racketHead);
  }

  /* v1.29.24 — 절차형 몸통(body.visible=false)이 숨겨져도 실제 VRM 손에 물병·수건·트로피가 보이게
   *  같은 모양의 프록시(지오메트리·재질 공유)를 ath.root 에 두고 매 프레임 Athlete 소품의 월드 변환을 복사합니다. */
  _attachProps(ath) {
    if (this.props || !ath) return;
    const mk = (src) => {
      if (!src) return null;
      let c = null;
      try { c = src.clone(true); } catch (e) { return null; }
      c.visible = false; c.matrixAutoUpdate = true;
      ath.root.add(c);
      return c;
    };
    this.props = { bottle: mk(ath.bottleProp), towel: mk(ath.towelProp), trophy: mk(ath.trophyProp) };
    this._pInv = new THREE.Matrix4();
    this._pM = new THREE.Matrix4();
  }
  _syncProps(ath) {
    const ps = this.props;
    if (!ps || !ath) return;
    if (!this._pInv) { this._pInv = new THREE.Matrix4(); this._pM = new THREE.Matrix4(); }
    const rootW = ath.root.matrixWorld;
    this._pInv.copy(rootW).invert();
    const list = [['bottle', ath.bottleProp], ['towel', ath.towelProp], ['trophy', ath.trophyProp]];
    for (let i = 0; i < list.length; i++) {
      const dst = ps[list[i][0]], src = list[i][1];
      if (!dst || !src) continue;
      src.updateWorldMatrix(true, false);
      this._pM.multiplyMatrices(this._pInv, src.matrixWorld);
      this._pM.decompose(dst.position, dst.quaternion, dst.scale);
      dst.visible = !!src.visible;
    }
  }

  /* playerBody.root 에 부착 + 절차형 몸통 숨김 */
  attach(ath) {
    if (this.attached) return;
    ath.root.add(this.holder);
    ath.body.visible = false;
    this.attached = true;
    this._attachProps(ath);
  }

  /* 분리 → 절차형 몸통 복원 + GPU 자원 해제 */
  detach(ath) {
    if (this.props) {
      const ps = this.props;
      Object.keys(ps).forEach((k) => { const p = ps[k]; if (p && p.parent) p.parent.remove(p); });
      this.props = null;
    }
    if (this.attached) {
      if (this.holder.parent) this.holder.parent.remove(this.holder);
      if (ath) ath.body.visible = true;
      this.attached = false;
    }
    if (this.racket) {
      if (this.racket.parent) this.racket.parent.remove(this.racket);
      disposeObj(this.racket);
      this.racket = null;
    }
    this.dispose();
  }

  dispose() {
    disposeObj(this.model);
  }

  /* 매 프레임: Athlete.update 끝에서 호출 (ath, dt) */
  sync(ath, dt) {
    if (!this.attached) return;
    dt = dt || 0.016;
    const h = this.holder;

    /* v1.28.83 — 페이드인 진행(0→1). 끝나면 원래 불투명·transparent·depthWrite 복원 */
    if (this._fade) {
      const f = this._fade; f.t += dt;
      const k = Math.max(0, Math.min(1, f.t / f.dur));
      const e = k * k * (3 - 2 * k);
      for (let i = 0; i < this._fadeMats.length; i++) this._fadeMats[i].m.opacity = this._fadeMats[i].opacity * e;
      if (k >= 1) {
        for (let i = 0; i < this._fadeMats.length; i++) {
          const fm = this._fadeMats[i];
          fm.m.opacity = fm.opacity; fm.m.transparent = fm.transparent; fm.m.depthWrite = fm.depthWrite; fm.m.needsUpdate = true;
        }
        this._fade = null;
      }
    }

    /* ---------------- v1.28.76 몸 쏠림(Lean & Bank) ----------------
     *  Athlete 의 lean 은 주로 몸 전체 35% + 척추 65% 로 나뉘는데, VRM 은 키·비율이 달라
     *  옆 이동(사이드 스텝·대각선)과 급정지/방향 전환의 관성까지 움직임이 더 살아 보이도록
     *  루트의 실제 이동 속도·가속도를 캐릭터 기준(오른쪽/앞)으로 읽어 기울기를 보강합니다.
     *   · 이동 중: 가속·속도 방향으로 몸이 기우는 roll(좌우) · 달리면 앞으로 pitch
     *   · 급정지·방향 전환: 감속 가속도의 반대쪽으로 관성 브레이크 기울기
     *   · 골반(컨테이너) 55% + 척추/흉추(_qExtra) 60% 로 나눠 "골반은 수직에 가깝고 가슴이 기움" */
    const rx = ath.root.position.x, rz = ath.root.position.z;
    const yaw = ath.root.rotation.y || 0;
    if (dt > 0) {
      const kl = 1 - Math.exp(-11 * dt);
      let rollT = 0, pitchT = 0;
      if (!this._hasPrev) { this._prevX = rx; this._prevZ = rz; this._hasPrev = true; }
      const dx = rx - this._prevX, dz = rz - this._prevZ;
      const jump = Math.hypot(dx, dz);
      this._prevX = rx; this._prevZ = rz;
      if (jump > Math.max(0.6, dt * 10)) {
        /* 서브 위치 재배치·리셋 같은 순간이동: 속도/가속도 초기화(헛 기울기 방지) */
        this._vR = 0; this._vF = 0; this._aR = 0; this._aF = 0;
      } else {
        const invDt = 1 / dt;
        const vx = dx * invDt, vz = dz * invDt;
        const fx = Math.sin(yaw), fz = Math.cos(yaw);           // 앞 = (sin, cos), 오른쪽 = (-cos, sin)
        const vRight = vx * (-fz) + vz * fx;
        const vFwd = vx * fx + vz * fz;
        const kv = 1 - Math.exp(-14 * dt), ka = 1 - Math.exp(-8 * dt);
        const prevR = this._vR, prevF = this._vF;
        this._vR += (vRight - this._vR) * kv;
        this._vF += (vFwd - this._vF) * kv;
        const aR = Math.max(-16, Math.min(16, (this._vR - prevR) * invDt));
        const aF = Math.max(-16, Math.min(16, (this._vF - prevF) * invDt));
        this._aR += (aR - this._aR) * ka;
        this._aF += (aF - this._aF) * ka;
        /* roll + = 오른쪽으로 기움, pitch + = 앞으로 숙임 */
        rollT = Math.max(-0.17, Math.min(0.17, this._vR * 0.050 + this._aR * 0.022));   // v1.28.76 — 극단 뱅크 클램프(0.22→0.17)
        pitchT = Math.max(-0.15, Math.min(0.17, this._vF * 0.030 + this._aF * 0.020));
      }
      this._roll += (rollT - this._roll) * kl;
      this._pitch += (pitchT - this._pitch) * kl;
    }

    /* ---------------- v1.28.76 스윙 체중 이동(Kinetic Chain) 보강 ----------------
     *  Athlete 스윙 리듬(0~0.30 테이크백에 뒷발 체중 → 0.38~0.62 밀어내기·힙턴 → 팔로우스루)에
     *  맞춰 VRM 에서는 낮게 앉음·뒤→앞 무게중심·상체 아치/전방 기울기를 추가로 얹습니다.
     *  (골반→척추→흉추→어깨 회전 자체는 Athlete 관절 델타를 그대로 받아 타이밍이 일치) */
    let shLoad = 0, shPush = 0, shSide = 1;
    const sw = ath.swingState;
    if (sw && sw.t != null && sw.dur) {
      const p = Math.max(0, Math.min(1, sw.t / sw.dur));
      const e3 = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
      const big = sw.type === 'smash' || sw.type === 'jumpSmash' || sw.type === 'clear' || sw.type === 'drop'
        || sw.type === 'jumpCut' || sw.type === 'kill' || sw.type === 'crossDrop' || sw.type === 'jumpDrop';
      const wS = big ? 1 : 0.35;
      const ld = p < 0.30 ? e3(p / 0.30) : (p < 0.36 ? 1 : Math.max(0, 1 - e3((p - 0.36) / 0.14)));
      const ps = p < 0.38 ? 0 : (p < 0.62 ? e3((p - 0.38) / 0.24) : (p < 0.82 ? 1 : Math.max(0, 1 - e3((p - 0.82) / 0.18))));
      shLoad = ld * wS; shPush = ps * wS;
      if (sw.backhand) shSide = -1;
      if (ath._wtLoad) shLoad = Math.max(shLoad, ath._wtLoad);
      if (ath._wtPush) shPush = Math.max(shPush, ath._wtPush);
    }
    /* v1.28.83 — 샷별 몸통 차별화(스매시 크런치·클리어 아치·드롭 감속·헤어핀 크라우치)를 VRM 상체에도 반영 */
    const sv = ath._swVar;
    if (sv) { shLoad = Math.max(shLoad, sv.load * 1.05); shPush = Math.max(shPush, sv.push * 1.0 + sv.follow * 0.22); }

    /* 몸통 컨테이너: 몸 홉/점프(body.position.y) + 골반 높이(hips.position.y - 0.96) + 무게중심 이동 + 기울기 */
    h.position.set(
      ath.hips.position.x,
      ath.body.position.y + (ath.hips.position.y - 0.96) - 0.018 * shLoad + 0.010 * shPush,
      ath.body.position.z + ath.hips.position.z - 0.012 * shLoad + 0.014 * shPush
    );
    /* v1.28.76 — 이중 뱅크 제거: v1.28.76부터 Athlete 자체가 bank(몸통 0.55·가슴 0.60)를 기울이고
     *  다리 IK 가 몸 기울기를 보정합니다. VRM 홀더에 같은 roll/pitch 를 한 번 더 얹으면(0.55·0.50)
     *  다리까지 함께 돌아가 발이 밀리고 극단적 뱅크에서 다리가 과도하게 벌어졌습니다(v12872-siwoo-lean).
     *  홀더는 Athlete 몸통 회전을 그대로 따르고(다리 정합), 추가 기울기는 상체(척추·흉추)에만 작게 얹습니다. */
    h.rotation.set(
      ath.body.rotation.x + this._pitch * 0.10,
      ath.body.rotation.y || 0,
      ath.body.rotation.z + this._roll * 0.08
    );

    /* 상체(척추·흉추) 추가 기울기: 스윙 로딩 아치(라켓 쪽 뒤로) + 임팩트 앞 기울기 + 뱅크 잔향(작게) */
    const wx = this._pitch * 0.12 + 0.10 * shPush - 0.05 * shLoad + (sv ? 0.16 * sv.crunch : 0);
    const wz = this._roll * 0.14 + 0.085 * shLoad * shSide - 0.035 * shPush * shSide;
    this._qExtra.setFromEuler(this._eTmp.set(wx, 0, wz, 'XYZ'));

    /* v1.28.91 — 양손 손가락 포즈 선택: 오른손=라켓 그립(기본) · 왼손=편안히 살짝 오므린 귀여운 손.
     *  톡! 반응에서는 브이(peace)·주먹(fist)·둥근손(soft)·활짝(open) — 오른손도 라켓을 숨긴 순간엔 둥근/활짝 손 */
    const laId = ath.lobbyA ? ath.lobbyA.id : '';
    let poseL = 'relaxed', poseR = 'grip';
    if (laId === 'wink_heart') { poseL = 'open'; poseR = 'open'; }
    else if (laId === 'wave_both') { poseL = 'open'; poseR = 'open'; }
    else if (laId === 'hop_giggle') { poseL = 'peace'; poseR = 'grip'; }
    else if (laId === 'excited') { poseL = 'soft'; poseR = 'grip'; }
    else if (laId === 'fist_bump' || laId === 'cheer_up') { poseL = 'fist'; poseR = 'grip'; }
    else if (laId === 'cool_hi') { poseL = 'open'; poseR = 'grip'; }
    else if (ath.restA) { poseL = 'fist'; poseR = 'grip'; }   /* v1.29.24 — 물병·수건을 쥔 손(왼손)은 주먹으로 */
    else if (ath.victA || ath.emoteA || (ath.reactA && ath.reactA.kind === 'win')) { poseL = 'fist'; poseR = 'grip'; }
    this._fingerPose = { L: poseL, R: poseR };
    const fk = Math.min(1, dt * 18);

    computeAth(ath, this.aq);
    const n = this.nodes.length;
    for (let i = 0; i < n; i++) {
      const o = this.nodes[i];
      const p = this.parentIdx[i];
      const pw = p < 0 ? Q_ID : this.wq[p];
      const info = this.mapInfo[i];
      if (info) {
        const w = this.wq[i];
        if (info.mode === 'spine') {
          /* 척추: torso 회전의 55% + 추가 기울기 */
          this._qTmp.copy(Q_ID).slerp(this.aq.torso, 0.55);
          w.multiplyQuaternions(this._qExtra, this._qTmp).multiply(this.restWorld.get(o));
        } else if (info.mode === 'chest') {
          /* 흉추: torso 회전 100% 까지 마저 채워(국소 = 나머지 45%) + 추가 기울기 → 어깨·팔로 연결 */
          w.multiplyQuaternions(this._qExtra, this.aq.torso).multiply(this.restWorld.get(o));
        } else if (info.C) {
          w.multiplyQuaternions(this.aq[info.joint], info.C).multiply(this.restWorld.get(o));
        } else {
          w.multiplyQuaternions(this.aq[info.joint], this.restWorld.get(o));
        }
        o.quaternion.copy(pw).invert().multiply(w);
      } else {
        const fside = this.fingerSide && this.fingerSide.get(o);
        if (fside) {
          const tgt = this.handCurl[fside] && this.handCurl[fside][this._fingerPose[fside]];
          const q = tgt && tgt.get(o);
          if (q) o.quaternion.slerp(q, fk);     /* v1.28.91 — 손가락을 부드럽게 말아/펴기 */
        }
        this.wq[i].multiplyQuaternions(pw, o.quaternion);
      }
    }

    /* 라켓: 승리 세리머니로 손을 떠난 상태면 VRM 라켓을 숨기고(절차형 쪽 월드 라켓이 보임) 평소엔 보이기 */
    if (this.racket) {
      const ag = ath.racketGroup;
      const detached = !!(ag && ag.parent !== ath.racketPivot);
      this.racket.visible = !detached && !ath.racketHidden;   /* v1.28.83 — 하린 손하트 순간 라켓 숨김 */
      this.racketDetached = detached;
    }

    /* ---- 표정: 깜빡임(0.085초·드물게) · 밝은 미소(눈 뜬 Fcl_ALL_Fun + 입꼬리만 살짝 ALL_Joy) ----
     *  v1.28.91 — VRoid 'ALL_Joy' 는 눈을 감은 ^^ 웃음이라 로비 기본/톡!에서 눈이 반쯤 감긴 졸린 얼굴로 보였습니다.
     *  이제 눈을 뜬 'ALL_Fun'(미소)이 기본이고, ALL_Joy 는 입꼬리를 살짝 올리는 소량(0.04~0.12)만 섞습니다. */
    const BLINK_DUR = 0.085;
    this.blinkNext -= dt;
    if (this.blinkT >= 0) {
      this.blinkT += dt;
      if (this.blinkT > BLINK_DUR) { this.blinkT = -1; this.blinkNext = 4.5 + Math.random() * 3.2; }
    } else if (this.blinkNext <= 0) {
      this.blinkT = 0; this.blinkNext = 4.5 + Math.random() * 3.2;
    }
    let blink = 0;
    if (this.blinkT >= 0) {
      const u = this.blinkT / BLINK_DUR;
      blink = u < 0.4 ? u / 0.4 : Math.max(0, (1 - u) / 0.6);
    }
    const lobbyK = Math.max(0, Math.min(1, ath.lobbySmile || 0));
    const bigA = ((ath.reactA && ath.reactA.kind === 'win') || ath.emoteA || ath.victA) ? 1 : 0;
    const laOn = ath.lobbyA ? 1 : 0;
    const smileT = bigA ? 1.0 : Math.min(1, 0.58 + lobbyK * 0.45 + laOn * 0.22);
    const joyT = bigA ? 0.16 : (laOn ? 0.10 : 0.04);
    const sadT = (ath.reactA && ath.reactA.kind === 'lose') ? 1 : 0;
    const relaxT = ath.restA ? 1 : 0;
    const k = Math.min(1, dt * 9);
    this.smile += (smileT - this.smile) * k;
    this.joy += (joyT - this.joy) * k;
    this.happy = this.smile;
    this.surprised += (sadT - this.surprised) * k;
    this.relaxed += (relaxT - this.relaxed) * k;
    for (let i = 0; i < this.faces.length; i++) {
      const f = this.faces[i];
      const inf = f.mesh.morphTargetInfluences;
      if (!inf) continue;
      const d = f.dict;
      if (d.Fcl_EYE_Close !== undefined) inf[d.Fcl_EYE_Close] = blink;
      if (d.Fcl_ALL_Fun !== undefined) inf[d.Fcl_ALL_Fun] = Math.min(1, this.smile + this.relaxed * 0.15);
      if (d.Fcl_ALL_Joy !== undefined) inf[d.Fcl_ALL_Joy] = Math.max(0, this.joy);
      if (d.Fcl_ALL_Surprised !== undefined) inf[d.Fcl_ALL_Surprised] = this.surprised * 0.75;
    }
    /* v1.29.24 — 물병·수건·트로피 프록시를 Athlete 소품 위치·회전에 맞춤 */
    this._syncProps(ath);
  }

  /* v1.28.76 — 로비 카메라 프레이밍용 실제 VRM 앵커(월드 좌표).
   *  절차형 Athlete 앵커는 VRM 과 키·비율이 달라(하린이 12% 작게/위로 뜸) 중앙 쇼케이스가 들쭉날쭉했습니다.
   *  머리끝(머리 본 + 실측 머리 높이)·발(루트 y=0)·골반·가슴·라켓끝을 실제 본에서 꺼내 menuFrame 에 넘깁니다. */
  menuAnchors() {
    const wp = (b, dy) => { const p = new THREE.Vector3(); if (b) b.getWorldPosition(p); if (dy) p.y += dy; return p; };
    const headTop = wp(this.bones.head, this.headTopOffset || 0.225);
    const hips = wp(this.bones.hips, 0);
    const chest = this.bones.chest ? wp(this.bones.chest, 0) : (this.bones.spine ? wp(this.bones.spine, 0) : hips.clone());
    const rackTop = this.racketHead ? wp(this.racketHead, 0.10) : headTop.clone();
    const top = rackTop.y > headTop.y ? rackTop : headTop;
    const foot = new THREE.Vector3(hips.x, 0, hips.z);
    const root = this.holder.parent;
    if (root) { foot.x = root.position.x; foot.z = root.position.z; }
    return { top, headTop, rackTop, foot, hip: hips, chest };
  }

  /* 검증용 요약 */
  state() {
    const pos = (b) => { if (!b) return null; const v = new THREE.Vector3(); b.getWorldPosition(v); return [+v.x.toFixed(3), +v.y.toFixed(3), +v.z.toFixed(3)]; };
    return {
      id: this.def.id, name: this.def.name, rival: !!this.opts.rival, boss: !!this.def.boss, attached: this.attached, scale: +this.scale.toFixed(3),
      missing: this.missing, meshes: this.meshes.length, faces: this.faces.length,
      racket: !!this.racket, racketVisible: !!(this.racket && this.racket.visible), racketDetached: this.racketDetached,
      /* v1.29.27 — 물병·수건·트로피 프록시(절차형 몸통이 숨겨져도 VRM 손에 보이는 소품) */
      props: this.props ? { bottle: !!(this.props.bottle), towel: !!(this.props.towel), trophy: !!(this.props.trophy),
        bottleVis: !!(this.props.bottle && this.props.bottle.visible), towelVis: !!(this.props.towel && this.props.towel.visible), trophyVis: !!(this.props.trophy && this.props.trophy.visible),
        bottleParent: !!(this.props.bottle && this.props.bottle.parent), towelParent: !!(this.props.towel && this.props.towel.parent) } : null,
      textures: (() => { const set = new Set(); let maxDim = 0; let webp = 0;
        try { this.meshes.forEach((o) => { const m = o.material; if (m && m.map && m.map.isTexture && !set.has(m.map)) { set.add(m.map); const im = m.map.image || {}; maxDim = Math.max(maxDim, im.width || 0, im.height || 0); } }); } catch (e) { /* 무시 */ }
        return { n: set.size, maxDim: maxDim, webp: webp }; })(),
      hand: pos(this.bones.rightHand), leftHand: pos(this.bones.leftHand), head: pos(this.bones.head), hips: pos(this.bones.hips),
      fingers: this.curlMap ? this.curlMap.size : 0,
      footL: pos(this.bones.leftFoot), footR: pos(this.bones.rightFoot),
      racketHead: pos(this.racketHead),
      holder: [this.holder.position.x, this.holder.position.y, this.holder.position.z].map((v) => +v.toFixed(3)),
      blink: this.blinkT >= 0, happy: +this.happy.toFixed(2), smile: +this.smile.toFixed(2), joy: +this.joy.toFixed(2),
      fingerPose: this._fingerPose || null, fingerBones: this.fingerSide ? this.fingerSide.size : 0,
      roll: +this._roll.toFixed(3), pitch: +this._pitch.toFixed(3), vR: +this._vR.toFixed(2), vF: +this._vF.toFixed(2),
      headTopOffset: +((this.headTopOffset || 0.225)).toFixed(3),
      mats: { toon: this.mats.toon, face: this.mats.face, faceSkin: this.mats.faceSkin, faceSkinTint: this.mats.faceSkinTint, skinTonals: this.mats.skinTonals, rival: this.mats.rival },
    };
  }
}

export async function loadVrmAvatar(id, opts) {
  opts = opts || {};
  const def = VRM_DEFS[id];
  if (!def) throw new Error('unknown vrm avatar: ' + id);
  const loader = new GLTFLoader();
  const url = def.url + '?v=' + encodeURIComponent(opts.ver || '1.28.76');
  const gltf = await new Promise((resolve, reject) => {
    let settled = false;
    const timer = setTimeout(() => { if (!settled) { settled = true; reject(new Error('vrm load timeout')); } }, 30000);
    loader.load(url, (g) => {
      if (settled) return;
      settled = true; clearTimeout(timer); resolve(g);
    }, undefined, (e) => {
      if (settled) return;
      settled = true; clearTimeout(timer); reject(e || new Error('vrm load failed'));
    });
  });
  const av = new VrmAvatar(gltf, def, opts);
  if (opts.racket) av.setRacket(opts.racket);
  return av;
}
