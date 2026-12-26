/* ============================================================
 * shuttle.js — 셔틀콕 3D (코르크 + 깃털 스커트) · 잔상 트레일 · 착지 링
 * ============================================================ */
import * as THREE from 'three';
import { RacketTrail } from './racket.js?v=1.28.35';

/* v1.28.2 — 밝은 네트 테이프·흰 벽을 지날 때 흰 셔틀이 완전히 묻히던 문제:
 *  가운데는 투명하고 가장자리만 어두운 '테두리 링' 텍스처를 셔틀 뒤에 깔아
 *  어떤 배경에서도 윤곽이 남게 합니다(셔틀 자체 색은 그대로). */
function rimSprite() {
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const g = c.getContext('2d');
  const grd = g.createRadialGradient(32, 32, 10, 32, 32, 31);
  grd.addColorStop(0, 'rgba(20,40,55,0)');
  grd.addColorStop(0.62, 'rgba(20,40,55,0)');
  grd.addColorStop(0.82, 'rgba(16,34,48,0.85)');
  grd.addColorStop(1, 'rgba(16,34,48,0)');
  g.fillStyle = grd;
  g.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function glowSprite() {
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const g = c.getContext('2d');
  const grd = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  grd.addColorStop(0, 'rgba(255,255,255,0.9)');
  grd.addColorStop(0.3, 'rgba(255,255,255,0.35)');
  grd.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = grd;
  g.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export class ShuttleView {
  constructor(scene) {
    this.scene = scene;
    this.group = new THREE.Group();

    const corkMat = new THREE.MeshStandardMaterial({ color: 0xf3ead7, roughness: 0.6, metalness: 0.02 });
    const cork = new THREE.Mesh(new THREE.SphereGeometry(0.0135, 12, 10), corkMat);
    cork.position.y = 0.018;
    cork.scale.set(1, 1.06, 1);
    cork.castShadow = true;
    this.group.add(cork);
    // 코르크 밴드
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.0126, 0.0126, 0.006, 12), new THREE.MeshStandardMaterial({ color: 0xd9cfb8, roughness: 0.8 }));
    band.position.y = 0.006;
    this.group.add(band);

    // 깃털 스커트 — 위가 좁고 아래가 넓은 원뿔
    const featherMat = new THREE.MeshStandardMaterial({
      color: 0xffffff, roughness: 0.95, metalness: 0, transparent: true, opacity: 0.92,
      side: THREE.DoubleSide, emissive: 0xffffff, emissiveIntensity: 0.16,
    });
    const skirt = new THREE.Mesh(new THREE.ConeGeometry(0.029, 0.062, 16, 1, true), featherMat);
    skirt.position.y = -0.026;
    skirt.rotation.x = Math.PI;
    this.group.add(skirt);
    // 깃털 결 (얇은 선)
    const ribGeo = new THREE.CylinderGeometry(0.0008, 0.0008, 0.06, 3);
    const ribMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, transparent: true, opacity: 0.55 });
    for (let i = 0; i < 10; i++) {
      const a = (i / 10) * Math.PI * 2;
      const rib = new THREE.Mesh(ribGeo, ribMat);
      rib.position.set(Math.cos(a) * 0.0175, -0.026, Math.sin(a) * 0.0175);
      rib.rotation.z = Math.cos(a) * 0.24;
      rib.rotation.x = -Math.sin(a) * 0.24;
      this.group.add(rib);
    }
    // 깃털 끝 링
    const rim = new THREE.Mesh(
      new THREE.TorusGeometry(0.0285, 0.0016, 4, 20),
      new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.85, emissive: 0xffffff, emissiveIntensity: 0.2 })
    );
    rim.rotation.x = Math.PI / 2;
    rim.position.y = -0.056;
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
    /* v1.28.35 — 낙하지점 링 대비 강화: 기준 영상(Pure Badminton)처럼 밝은 흰-노랑 윤곽을
     *  금색 링 바깥톱니에 한 겹 더해 초록 코트·모래·네온 스킨 어디서나 한눈에 보이게 합니다. */
    this.ringGlowMat = new THREE.MeshBasicMaterial({ color: 0xfff7dc, transparent: true, opacity: 0.85, depthWrite: false, side: THREE.DoubleSide, toneMapped: false });
    this.ringGlow = new THREE.Mesh(new THREE.RingGeometry(0.516, 0.548, 56), this.ringGlowMat);
    this.ringGlow.rotation.x = -Math.PI / 2;
    this.ringGlow.position.y = 0.0122;
    this.ringGlow.visible = false;
    scene.add(this.ringGlow);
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
    this.shade.material.opacity = Math.min(0.62, 0.38 * kk);
    this.shade.scale.setScalar(0.168 * (0.94 + 0.26 * kk));
    if (this.rimRing) this.rimRing.material.opacity = Math.min(0.85, 0.62 * (0.9 + 0.14 * kk));
  }

  /* v1.28.5 — 스킨별 낙하지점 링 대비(해변 1.55 · 체육관/네온 1) */
  setRingBoost(k) {
    this._ringBoost = Math.max(1, Math.min(1.8, k || 1));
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
    const hard = kind === 'smash' || kind === 'jumpSmash' || kind === 'jumpCut' || kind === 'kill';
    const soft = kind === 'drop' || kind === 'net' || kind === 'hairpin' || kind === 'crossDrop'
      || kind === 'crossHairpin' || kind === 'jumpDrop';
    /* v1.28.2 — 궤적 색을 호박색 계열로 올려 밝은 경기장에서도 대비가 남게 합니다. */
    this.trail.setColor(hard ? '#ffab1f' : (soft ? '#ffd873' : '#ffc63a'));
    this.trail.widthScale = hard ? 4.6 : (soft ? 3.2 : 3.6);
    this.trail.mat.opacity = hard ? 0.92 : 0.78;
  }
  hide() {
    this.group.visible = false;
    this.ring.visible = false;
    this.dot.visible = false;
    this.inner.visible = false;
    if (this.ringEdge) this.ringEdge.visible = false;
    if (this.ringEdgeIn) this.ringEdgeIn.visible = false;
    if (this.ringGlow) this.ringGlow.visible = false;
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
      this.trail.maxAge = 0.15 + Math.min(0.24, sp * 0.0062);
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
}
