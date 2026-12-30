/* ============================================================
 * restview.js — 1인칭 휴식 연출 (스포츠 물병 · 수건을 든 손이 화면에 올라옴)
 *  v1.28.80 — 물 마시기 전면 개선 (사용자: "물마실때 힌색 잔상이 생기고 실제 물마시는것처럼 하고")
 *   · 흰 플라스틱 반투명(투명 정렬 잔상·백색 하이라이트) 제거 → 불투명 스포츠 물병(시안 바디 + 화이트 라벨 + 네이비 캡)
 *   · 실제 마시듯: 손이 병을 들어 입(화면 아래 중앙)까지 올리고, 병을 젖히며 고개를 젖힌 채 '꿀꺽 꿀꺽'(3번 삼킴 보브)
 *   · 수건도 흰 대형 판(화면을 가로지르던 흰 번쩍임) → 작고 차분한 뮤트 톤 타월로 얼굴 옆만 닦게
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

    /* ---- 스포츠 물병 (불투명 · 투명 정렬/흰 잔상 0) ---- */
    this.bottle = new THREE.Group();
    const bottleBody = new THREE.MeshStandardMaterial({ color: 0x2fb4ea, roughness: 0.34, metalness: 0.08 });
    const bottleBodyDark = new THREE.MeshStandardMaterial({ color: 0x1a7fc4, roughness: 0.4, metalness: 0.08 });
    const labelWhite = new THREE.MeshStandardMaterial({ color: 0xf2f8fd, roughness: 0.55 });
    const capMat = new THREE.MeshStandardMaterial({ color: 0x123a66, roughness: 0.5 });
    const body = new THREE.Mesh(new THREE.CylinderGeometry(0.031, 0.031, 0.15, 16), bottleBody);
    body.position.y = -0.085;
    this.bottle.add(body);
    const lower = new THREE.Mesh(new THREE.CylinderGeometry(0.0315, 0.0315, 0.035, 16), bottleBodyDark);
    lower.position.y = -0.145;
    this.bottle.add(lower);
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.032, 0.048, 16), labelWhite);
    band.position.y = -0.085;
    this.bottle.add(band);
    const shoulder = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.031, 0.03, 16), bottleBody);
    shoulder.position.y = 0.003;
    this.bottle.add(shoulder);
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.019, 0.019, 0.028, 12), capMat);
    cap.position.y = 0.03;
    this.bottle.add(cap);
    this.bottle.visible = false;
    this.group.add(this.bottle);

    /* ---- 수건 (뮤트 화이트-시안 · 작게) ---- */
    this.towel = new THREE.Group();
    const towelMat = new THREE.MeshStandardMaterial({ color: 0xdbe9f1, roughness: 0.95 });
    const cloth = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.024, 0.11), towelMat);
    cloth.position.set(0, -0.02, -0.03);
    this.towel.add(cloth);
    const trim = new THREE.Mesh(new THREE.BoxGeometry(0.154, 0.02, 0.022),
      new THREE.MeshStandardMaterial({ color: 0x2f8f5a, roughness: 0.9 }));
    trim.position.set(0, -0.02, 0.06);
    this.towel.add(trim);
    this.towel.visible = false;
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

  /** v1.28.80 — 물 마시기 단계: 0..1 진행 k → { lift(0..1), gulp(삼킴 보브), tilt(병 젖힘) } */
  drinkPhase(k) {
    const rise = Math.min(1, k / 0.26);
    const fall = k > 0.76 ? Math.min(1, (k - 0.76) / 0.24) : 0;
    const lift = Math.max(0, rise - fall);
    const hold = Math.max(0, Math.min(1, (k - 0.26) / 0.10)) * Math.max(0, Math.min(1, (0.76 - k) / 0.10));
    const gulp = hold * Math.abs(Math.sin(Math.max(0, k - 0.30) * Math.PI * 9));
    return { lift, hold, gulp, tilt: lift * 0.95 + gulp * 0.14 };
  }

  update(dt) {
    if (!this.a) return 0;
    const a = this.a;
    a.t += dt;
    const k = Math.min(1, a.t / a.dur);
    const rise = Math.min(1, k / 0.26);
    const fall = k > 0.76 ? Math.min(1, (k - 0.76) / 0.24) : 0;
    const lift = Math.max(0, rise - fall);
    const bob = Math.sin(a.t * 2.6) * 0.004;

    let hx, hy, hz, tilt;
    if (a.kind === 'drink') {
      const dp = this.drinkPhase(k);
      /* 손이 화면 아래 오른쪽에서 입(화면 아래 중앙)까지 올라오며 병을 쥐고, 젖혀서 마십니다 */
      hx = 0.20 - 0.085 * dp.lift;
      hy = -0.58 + dp.lift * 0.375 - dp.gulp * 0.012 + bob;
      hz = -0.74 - dp.lift * 0.06;
      tilt = -1.12 * dp.lift;
      this.bottle.rotation.x = -1.28 * dp.lift - dp.gulp * 0.20;
      this.bottle.rotation.z = 0.14 * dp.lift;
    } else {
      const sweep = Math.sin(Math.max(0, Math.min(1, (k - 0.16) / 0.62)) * Math.PI);
      hx = 0.23 - sweep * 0.13;
      hy = -0.58 + lift * 0.36 + bob;
      hz = -0.72 - lift * 0.05;
      tilt = 0.32 * lift;
      this.towel.rotation.z = (sweep - 0.5) * 0.55;
      this.towel.rotation.y = -0.26 * sweep;
    }
    this.hand.position.set(hx, hy, hz);
    this.hand.rotation.x = tilt * 0.5;
    /* 물병은 손 가운데(쥔 위치)에 — 병 몸통이 손 위로 올라와 입 쪽으로 기울어집니다 */
    this.bottle.position.set(hx + 0.004, hy + 0.03, hz - 0.012);
    this.towel.position.set(hx + 0.01, hy + 0.01, hz - 0.05);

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
