/* ============================================================
 * restview.js — 1인칭 휴식 연출 (물병 · 수건을 든 손이 화면에 올라옴)
 *  카메라에 붙어 있어 시선을 따라가고, 3인칭에서는 숨깁니다.
 * ============================================================ */
import * as THREE from 'three';

const UP = new THREE.Vector3(0, 1, 0);

export class RestView {
  constructor(camera) {
    this.camera = camera;
    this.group = new THREE.Group();
    this.group.visible = false;
    camera.add(this.group);

    this.skin = new THREE.MeshStandardMaterial({ color: 0xe0b48c, roughness: 0.62 });
    this.sleeveMat = new THREE.MeshStandardMaterial({ color: 0x1f6fd0, roughness: 0.7 });

    this.hand = new THREE.Mesh(new THREE.SphereGeometry(0.038, 14, 12), this.skin);
    this.hand.scale.set(1.05, 1.2, 0.9);
    this.group.add(this.hand);

    this.fore = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.036, 1, 12), this.skin);
    this.fore.visible = false;
    this.group.add(this.fore);
    this.sleeve = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.045, 1, 12), this.sleeveMat);
    this.sleeve.visible = false;
    this.group.add(this.sleeve);

    // 물병
    this.bottle = new THREE.Group();
    const plastic = new THREE.MeshStandardMaterial({ color: 0xbfe9ff, roughness: 0.26, metalness: 0.04, transparent: true, opacity: 0.72 });
    const body = new THREE.Mesh(new THREE.CylinderGeometry(0.031, 0.031, 0.17, 16), plastic);
    body.position.y = -0.09;
    this.bottle.add(body);
    const water = new THREE.Mesh(new THREE.CylinderGeometry(0.027, 0.027, 0.09, 12),
      new THREE.MeshStandardMaterial({ color: 0x59c6ff, roughness: 0.18, transparent: true, opacity: 0.85 }));
    water.position.y = -0.115;
    this.bottle.add(water);
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.019, 0.019, 0.03, 12),
      new THREE.MeshStandardMaterial({ color: 0x1f6fd0, roughness: 0.5 }));
    cap.position.y = 0.006;
    this.bottle.add(cap);
    this.group.add(this.bottle);

    // 수건
    this.towel = new THREE.Group();
    const towelMat = new THREE.MeshStandardMaterial({ color: 0xf4f6ef, roughness: 0.95 });
    const cloth = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.032, 0.16), towelMat);
    cloth.position.set(0, -0.02, -0.03);
    this.towel.add(cloth);
    const trim = new THREE.Mesh(new THREE.BoxGeometry(0.224, 0.026, 0.028),
      new THREE.MeshStandardMaterial({ color: 0x2f8f5a, roughness: 0.9 }));
    trim.position.set(0, -0.02, 0.06);
    this.towel.add(trim);
    this.group.add(this.towel);

    this.elbow = new THREE.Vector3(0.3, -0.44, -0.86);
    this._dir = new THREE.Vector3();
    this.a = null;   // { kind, t, dur }
  }

  play(kind) {
    const k = kind === 'wipe' ? 'wipe' : 'drink';
    this.a = { kind: k, t: 0, dur: k === 'drink' ? 2.7 : 2.2 };
    this.bottle.visible = k === 'drink';
    this.towel.visible = k === 'wipe';
    this.group.visible = true;
  }

  hide() {
    this.a = null;
    this.group.visible = false;
  }

  /** 남은 시간 비율(0..1) — 카메라 숨 고르기에도 씁니다 */
  get active() { return !!this.a; }

  update(dt) {
    if (!this.a) return 0;
    const a = this.a;
    a.t += dt;
    const k = Math.min(1, a.t / a.dur);
    const rise = Math.min(1, k / 0.3);
    const fall = k > 0.72 ? Math.min(1, (k - 0.72) / 0.28) : 0;
    const lift = Math.max(0, rise - fall);
    const bob = Math.sin(a.t * 2.6) * 0.004;

    let hx, hy, hz, tilt;
    if (a.kind === 'drink') {
      hx = 0.15 - 0.03 * lift;
      hy = -0.56 + lift * 0.3 + bob;
      hz = -0.72 - lift * 0.08;
      tilt = -1.15 * lift;
      this.bottle.rotation.x = -1.0 * lift;
      this.bottle.rotation.z = 0.1 * lift;
    } else {
      const sweep = Math.sin(Math.max(0, Math.min(1, (k - 0.16) / 0.62)) * Math.PI);
      hx = 0.2 - sweep * 0.26;
      hy = -0.56 + lift * 0.34 + bob;
      hz = -0.72 - lift * 0.06;
      tilt = 0.35 * lift;
      this.towel.rotation.z = (sweep - 0.5) * 0.7;
      this.towel.rotation.y = -0.3 * sweep;
    }
    this.hand.position.set(hx, hy, hz);
    this.hand.rotation.x = tilt * 0.5;
    // 물병·수건은 손 '앞(카메라 쪽)'으로 내밀어 손에 가려지지 않게 — 손에 쥔 모습
    this.bottle.position.set(hx + 0.012, hy + 0.075, hz - 0.045);
    this.towel.position.set(hx + 0.01, hy + 0.01, hz - 0.055);

    // 팔뚝 — 팔꿈치에서 손까지
    const handPos = this.hand.position;
    const mid = this.elbow.clone().lerp(handPos, 0.5);
    this._dir.copy(handPos).sub(this.elbow);
    const len = this._dir.length();
    this._dir.normalize();
    this.fore.position.copy(mid);
    this.fore.scale.set(1, len * 0.9, 1);
    this.fore.quaternion.setFromUnitVectors(UP, this._dir);
    const sl = this.elbow.clone().lerp(handPos, 0.2);
    this.sleeve.position.copy(sl);
    this.sleeve.scale.set(1, len * 0.42, 1);
    this.sleeve.quaternion.setFromUnitVectors(UP, this._dir);

    if (k >= 1) {
      this.hide();
      return 0;
    }
    return Math.max(0, Math.min(1, lift));
  }
}
