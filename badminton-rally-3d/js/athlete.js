/* ============================================================
 * athlete.js — 선수 3D 모델(풋워크 · 준비자세 · 스윙 · 점프 스매시 · 런지)
 *  상대 AI 와 3인칭 내 캐릭터가 같은 리그를 씁니다.
 * ============================================================ */
import * as THREE from 'three';
import { buildRacketModel } from './racket.js';

const SKIN = 0xd9a87f;

function mat(color, opt) {
  return new THREE.MeshStandardMaterial(Object.assign({ color, roughness: 0.72, metalness: 0.03 }, opt || {}));
}

function limb(r0, r1, len, material) {
  const m = new THREE.Mesh(new THREE.CapsuleGeometry((r0 + r1) / 2, Math.max(0.01, len - (r0 + r1)), 4, 8), material);
  m.position.y = -len / 2;
  m.castShadow = true;
  return m;
}

export class Athlete {
  constructor(opts) {
    opts = opts || {};
    const kit = opts.kit || {};
    this.skinMat = mat(kit.skin || SKIN, { roughness: 0.62 });
    this.shirtMat = mat(kit.shirt || 0x1c6fd6, { roughness: 0.66 });
    this.shortsMat = mat(kit.shorts || 0x14161c, { roughness: 0.7 });
    this.shoeMat = mat(kit.shoe || 0xf2f5f2, { roughness: 0.5 });
    this.hairMat = mat(kit.hair || 0x17120f, { roughness: 0.85 });
    this.accentMat = mat(kit.accent || 0xd6ff4f, { roughness: 0.55 });

    this.root = new THREE.Group();
    this.body = new THREE.Group();
    this.root.add(this.body);

    // 골반
    this.hips = new THREE.Group();
    this.hips.position.y = 0.94;
    this.body.add(this.hips);

    const pelvis = new THREE.Mesh(new THREE.BoxGeometry(0.30, 0.18, 0.20), this.shortsMat);
    pelvis.position.y = 0.02;
    pelvis.castShadow = true;
    this.hips.add(pelvis);

    // 몸통
    this.torso = new THREE.Group();
    this.torso.position.y = 0.06;
    this.hips.add(this.torso);
    const chest = new THREE.Mesh(new THREE.CapsuleGeometry(0.135, 0.22, 5, 10), this.shirtMat);
    chest.scale.set(1.28, 1, 0.78);
    chest.position.y = 0.30;
    chest.castShadow = true;
    this.torso.add(chest);
    const collar = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.10, 0.05, 10), this.accentMat);
    collar.position.y = 0.52;
    this.torso.add(collar);

    // 머리
    this.head = new THREE.Group();
    this.head.position.y = 0.56;
    this.torso.add(this.head);
    const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.05, 0.09, 8), this.skinMat);
    neck.position.y = 0.03;
    this.head.add(neck);
    const skull = new THREE.Mesh(new THREE.SphereGeometry(0.108, 16, 14), this.skinMat);
    skull.position.y = 0.14;
    skull.scale.set(0.95, 1.08, 1);
    skull.castShadow = true;
    this.head.add(skull);
    const hair = new THREE.Mesh(new THREE.SphereGeometry(0.112, 14, 10, 0, Math.PI * 2, 0, Math.PI * 0.62), this.hairMat);
    hair.position.y = 0.155;
    hair.scale.set(0.98, 1.02, 1.02);
    this.head.add(hair);

    // 팔
    this.armL = this._makeArm(-1);
    this.armR = this._makeArm(1);
    this.torso.add(this.armL.shoulder, this.armR.shoulder);

    // 다리
    this.legL = this._makeLeg(-1);
    this.legR = this._makeLeg(1);
    this.hips.add(this.legL.hip, this.legR.hip);

    // 라켓 (오른손)
    this.racketPivot = new THREE.Group();
    this.armR.hand.add(this.racketPivot);
    this.setRacket(opts.racket);

    // 그림자
    this.phase = 0;
    this.jumpY = 0;
    this.swingState = null;
    this.lean = 0;
    this.footstep = 0;
    this.onFootstep = opts.onFootstep || null;
  }

  _makeArm(side) {
    const shoulder = new THREE.Group();
    shoulder.position.set(side * 0.175, 0.44, 0);
    const upper = limb(0.055, 0.048, 0.28, this.skinMat);
    upper.name = 'upperArm';
    shoulder.add(upper);
    const elbow = new THREE.Group();
    elbow.position.y = -0.28;
    shoulder.add(elbow);
    const fore = limb(0.048, 0.042, 0.26, this.skinMat);
    elbow.add(fore);
    const hand = new THREE.Group();
    hand.position.y = -0.26;
    elbow.add(hand);
    const handMesh = new THREE.Mesh(new THREE.SphereGeometry(0.045, 10, 8), this.skinMat);
    handMesh.scale.set(1, 1.15, 0.8);
    hand.add(handMesh);
    // 소매
    const sleeve = new THREE.Mesh(new THREE.CylinderGeometry(0.062, 0.058, 0.12, 10), this.shirtMat);
    sleeve.position.y = -0.05;
    shoulder.add(sleeve);
    return { shoulder, elbow, hand };
  }

  _makeLeg(side) {
    const hip = new THREE.Group();
    hip.position.set(side * 0.095, 0, 0);
    const thigh = limb(0.075, 0.062, 0.44, this.skinMat);
    hip.add(thigh);
    const knee = new THREE.Group();
    knee.position.y = -0.44;
    hip.add(knee);
    const shin = limb(0.06, 0.048, 0.42, this.skinMat);
    knee.add(shin);
    // 스타킹
    const sock = new THREE.Mesh(new THREE.CylinderGeometry(0.056, 0.05, 0.18, 10), this.accentMat);
    sock.position.y = -0.30;
    knee.add(sock);
    const ankle = new THREE.Group();
    ankle.position.y = -0.44;
    knee.add(ankle);
    const shoe = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.075, 0.24), this.shoeMat);
    shoe.position.set(0, -0.02, 0.045);
    shoe.castShadow = true;
    ankle.add(shoe);
    return { hip, knee, ankle };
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
    r.group.rotation.set(-2.35, 0, 0.12);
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
    const speed = s.speed || 0;
    const runK = Math.min(1, speed / 3.4);
    this.phase += dt * (2.2 + runK * 6.4);

    // 달리기/준비 자세
    const sw = Math.sin(this.phase), cw = Math.cos(this.phase);
    const bob = Math.abs(sw) * 0.045 * runK;
    this.jumpY = s.jump != null ? s.jump : this.jumpY * 0.86;
    this.body.position.y = this.jumpY + bob;
    // 몸 기울기 (이동 방향으로 살짝)
    const leanTarget = (s.lean != null ? s.lean : 0) * 0.22 + runK * 0.08;
    this.lean += (leanTarget - this.lean) * Math.min(1, dt * 8);
    this.body.rotation.x = this.lean;
    this.body.rotation.z = -Math.cos(this.phase * 0.5) * 0.03 * runK;

    if (s.faceYaw != null) this.root.rotation.y = s.faceYaw;

    // 다리
    const stride = (0.34 + runK * 0.5) * runK;
    this.legL.hip.rotation.x = sw * stride - (s.crouch || 0) * 0.5;
    this.legR.hip.rotation.x = -sw * stride - (s.crouch || 0) * 0.5;
    this.legL.knee.rotation.x = Math.max(0, -sw) * (0.5 + runK * 0.8) + (s.crouch || 0) * 1.0;
    this.legR.knee.rotation.x = Math.max(0, sw) * (0.5 + runK * 0.8) + (s.crouch || 0) * 1.0;
    if (s.legSpread) {
      this.legL.hip.rotation.z = s.legSpread;
      this.legR.hip.rotation.z = -s.legSpread;
    } else {
      this.legL.hip.rotation.z *= 0.9;
      this.legR.hip.rotation.z *= 0.9;
    }

    // 팔 기본
    this.armL.shoulder.rotation.x = -sw * stride * 0.8;
    this.armL.shoulder.rotation.z = 0.28;
    this.armL.elbow.rotation.x = -0.5 - runK * 0.3;

    // 오른팔 — 라켓 든 채
    let sx = -0.45, sz = -0.55, ex = -1.0;
    if (!this.swingState) {
      sx = -0.35 + Math.sin(this.phase * 0.9) * 0.05;
      sz = -0.6;
      ex = -1.25;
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
      } else if (key === 'under' || key === 'serve') {
        if (p < 0.4) { const k = p / 0.4; sx = 0.55 + k * 0.7; sz = -0.4; ex = -0.5 - k * 0.4; }
        else if (p < 0.68) { const k = (p - 0.4) / 0.28; sx = 1.25 - k * 1.9; sz = -0.4 - k * 0.5; ex = -0.9 + k * 0.1; }
        else { const k = (p - 0.68) / 0.32; sx = -0.65 + k * 0.1; sz = -0.9 + k * 0.3; ex = -0.8 + k * 0.1; }
      } else if (key === 'drive') {
        if (p < 0.35) { const k = p / 0.35; sx = -0.3 - k * 0.6; sz = -0.3 + k * 0.3; ex = -1.4 - k * 0.3; }
        else { const k = (p - 0.35) / 0.65; sx = -0.9 + k * 1.1; sz = 0 + k * 0.9; ex = -1.7 + k * 0.5; }
      }
      if (p >= 1) this.swingState = null;
    }
    this.armR.shoulder.rotation.x += (sx - this.armR.shoulder.rotation.x) * Math.min(1, dt * 26);
    this.armR.shoulder.rotation.z += (sz - this.armR.shoulder.rotation.z) * Math.min(1, dt * 26);
    this.armR.elbow.rotation.x += (ex - this.armR.elbow.rotation.x) * Math.min(1, dt * 22);

    // 발소리
    if (runK > 0.25 && this.onFootstep) {
      const step = Math.floor(this.phase / Math.PI);
      if (step !== this.footstep) { this.footstep = step; this.onFootstep(runK); }
    }
  }
}
