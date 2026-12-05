/* ============================================================
 * effects.js — 스매시 임팩트 (셔틀릭스 효과 팔레트 이식)
 *  불꽃 / 얼음 파편 / 번개 / 링 / 꽃잎 — 코트 위에서 실제로 터집니다.
 * ============================================================ */
import * as THREE from 'three';

export const FX_PALETTE = {
  none: { kind: 'ring', core: '#ffffff', hot: '#eaffb0', mid: '#c6f24e', deep: '#7fd8ff', ring: '#c6f24e' },
  speed: { kind: 'ring', core: '#ffffff', hot: '#d6f5ff', mid: '#7fd8ff', deep: '#3f8fd0', ring: '#a9e8ff' },
  spark: { kind: 'thunder', core: '#ffffff', hot: '#d6ecff', mid: '#9fd8ff', deep: '#3f7cf2', ring: '#9fd8ff' },
  blaze: { kind: 'fire', core: '#fff7dc', hot: '#ffd166', mid: '#ff8a2f', deep: '#ff3b2f', ring: '#ffb347' },
  prism: { kind: 'ring', core: '#fffdf0', hot: '#fff2a8', mid: '#f2c14e', deep: '#b8860b', ring: '#ffe98a' },
  fire: { kind: 'fire', core: '#fff7dc', hot: '#ffd166', mid: '#ff8a2f', deep: '#ff3b2f', ring: '#ffb347' },
  ice: { kind: 'ice', core: '#ffffff', hot: '#d8f6ff', mid: '#7fd8ff', deep: '#4aa9ff', ring: '#a9e8ff' },
  thunder: { kind: 'thunder', core: '#ffffff', hot: '#d6ecff', mid: '#7fd8ff', deep: '#3f7cf2', ring: '#9fd8ff' },
  goldbolt: { kind: 'thunder', core: '#fffce0', hot: '#fff2a8', mid: '#ffd84a', deep: '#c99000', ring: '#ffe98a' },
  void: { kind: 'thunder', core: '#f2ecff', hot: '#cbb8ff', mid: '#8f6bff', deep: '#4a2fb0', ring: '#b49aff' },
  wind: { kind: 'ice', core: '#f0fff8', hot: '#b6ffe6', mid: '#45e0b0', deep: '#0f8f68', ring: '#8ff5d2' },
  blossom: { kind: 'fire', core: '#fff6fa', hot: '#ffd3e6', mid: '#ff9ec4', deep: '#c94a7a', ring: '#ffc2da' },
  snow: { kind: 'ice', core: '#ffffff', hot: '#eafaff', mid: '#c6ecff', deep: '#7fb6d9', ring: '#dff3ff' },
  aurora: { kind: 'ring', core: '#f4ffff', hot: '#c6ffe9', mid: '#7ce7d0', deep: '#4f7be0', ring: '#9be7ff' },
  riptide: { kind: 'ring', core: '#f4ffff', hot: '#cdfbff', mid: '#5ff0e6', deep: '#1c8fa8', ring: '#9ff6ee' },
  ember: { kind: 'fire', core: '#fff6e0', hot: '#ffcf8a', mid: '#ff8b3c', deep: '#b8340c', ring: '#ffb066' },
  celestial: { kind: 'ice', core: '#ffffff', hot: '#eaf2ff', mid: '#a9c9ff', deep: '#4a4bb8', ring: '#d9c9ff' },
};
export function fxPalette(id) { return FX_PALETTE[id] || FX_PALETTE.none; }

function radialTex(inner, outer) {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d');
  const grd = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  grd.addColorStop(0, inner);
  grd.addColorStop(0.35, outer);
  grd.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = grd;
  g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

const PARTICLE_N = 60;

export class Effects {
  constructor(scene, camera) {
    this.scene = scene;
    this.camera = camera;

    // 충격 링 (화면을 향하는 빌보드)
    this.ringMat = new THREE.MeshBasicMaterial({
      color: 0xffffff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending,
      depthWrite: false, side: THREE.DoubleSide,
    });
    this.ring = new THREE.Mesh(new THREE.RingGeometry(0.28, 0.34, 48), this.ringMat);
    this.ring.visible = false;
    scene.add(this.ring);

    this.ring2Mat = this.ringMat.clone();
    this.ring2 = new THREE.Mesh(new THREE.RingGeometry(0.5, 0.52, 48), this.ring2Mat);
    this.ring2.visible = false;
    scene.add(this.ring2);

    // 바닥 충격파
    this.groundMat = new THREE.MeshBasicMaterial({
      color: 0xffffff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending,
      depthWrite: false, side: THREE.DoubleSide,
    });
    this.ground = new THREE.Mesh(new THREE.RingGeometry(0.35, 0.5, 40), this.groundMat);
    this.ground.rotation.x = -Math.PI / 2;
    this.ground.visible = false;
    scene.add(this.ground);

    // 섬광
    this.flashMat = new THREE.SpriteMaterial({
      map: radialTex('rgba(255,255,255,1)', 'rgba(255,240,200,0.7)'),
      transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false,
    });
    this.flash = new THREE.Sprite(this.flashMat);
    this.flash.visible = false;
    scene.add(this.flash);

    // 파티클
    const geo = new THREE.BufferGeometry();
    this.pPos = new Float32Array(PARTICLE_N * 3);
    this.pCol = new Float32Array(PARTICLE_N * 3);
    this.pSize = new Float32Array(PARTICLE_N);
    geo.setAttribute('position', new THREE.BufferAttribute(this.pPos, 3));
    geo.setAttribute('color', new THREE.BufferAttribute(this.pCol, 3));
    this.pMat = new THREE.PointsMaterial({
      size: 0.07, map: radialTex('rgba(255,255,255,1)', 'rgba(255,255,255,0.55)'),
      vertexColors: true, transparent: true, opacity: 1, depthWrite: false,
      blending: THREE.AdditiveBlending, sizeAttenuation: true,
    });
    this.points = new THREE.Points(geo, this.pMat);
    this.points.frustumCulled = false;
    this.points.visible = false;
    scene.add(this.points);
    this.parts = [];
    for (let i = 0; i < PARTICLE_N; i++) this.parts.push({ x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, life: 0, col: new THREE.Color() });

    // 궤적 잔상(스매시 방향 표시)
    this.streakMat = new THREE.MeshBasicMaterial({
      color: 0xffffff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending,
      depthWrite: false, side: THREE.DoubleSide,
    });
    this.streak = new THREE.Mesh(new THREE.PlaneGeometry(0.06, 1), this.streakMat);
    this.streak.visible = false;
    scene.add(this.streak);

    this.t = 0;
    this.active = [];
  }

  _spawnParticles(pos, pal, power, kind) {
    const mid = new THREE.Color(pal.mid);
    const hot = new THREE.Color(pal.hot);
    const deep = new THREE.Color(pal.deep);
    for (const p of this.parts) {
      const dir = new THREE.Vector3(Math.random() * 2 - 1, Math.random() * 2 - 1, Math.random() * 2 - 1).normalize();
      const speed = (2.4 + Math.random() * 5.0) * (0.7 + power * 0.5);
      if (kind === 'fire') { dir.y = Math.abs(dir.y) * 0.9 + 0.1; }
      if (kind === 'ice') { dir.multiplyScalar(1.1); }
      if (kind === 'thunder') { dir.set(dir.x * 1.4, dir.y * 1.4, dir.z * 1.4); }
      p.x = pos.x; p.y = pos.y; p.z = pos.z;
      p.vx = dir.x * speed; p.vy = dir.y * speed + (kind === 'fire' ? 1.2 : 0.4); p.vz = dir.z * speed;
      p.life = 0.25 + Math.random() * 0.4;
      p.max = p.life;
      p.col.copy(Math.random() < 0.4 ? hot : (Math.random() < 0.6 ? mid : deep));
      p.size = 0.06;
    }
    this.points.visible = true;
    this.pLife = 0.65;
  }

  smash(pos, effectId, power, dir) {
    const pal = fxPalette(effectId);
    const kind = pal.kind;
    const p = Math.max(0.4, Math.min(1.6, power || 1));
    this.t = 0;
    this.ring.visible = true;
    this.rinfo = { x: pos.x, y: pos.y, z: pos.z, t: 0, dur: 0.36, s0: 0.55, s1: 4.2 * p };
    this.ringMat.color.set(pal.ring);
    this.ringMat.opacity = 1;
    this.ring2.visible = true;
    this.rinfo2 = { x: pos.x, y: pos.y, z: pos.z, t: 0, dur: 0.52, s0: 0.3, s1: 6.4 * p };
    this.ring2Mat.color.set(pal.core);
    this.ring2Mat.opacity = 0.7;

    this.flash.visible = true;
    this.flash.position.copy(pos);
    this.flashMat.color.set(pal.hot);
    this.flashMat.opacity = 0.85;
    this.flash.scale.setScalar(0.85 * p);

    this._spawnParticles(pos, pal, p, kind);

    if (pos.y < 3.6) {
      this.ground.visible = true;
      this.ground.position.set(pos.x, 0.02, pos.z);
      this.gin = { t: 0, dur: 0.7, s0: 0.3, s1: 3.2 * p };
      this.groundMat.color.set(pal.mid);
      this.groundMat.opacity = 0.5;
    }
    // (스매시 방향 빔은 화면에서 빛기둥처럼 보여 사용하지 않습니다)
  }

  dust(pos, color) {
    if (!this.parts) return;
    const pal = { mid: color || '#cfe6d8', hot: '#ffffff', deep: '#8aa79a' };
    this._spawnParticles(pos, pal, 0.5, 'ice');
  }

  update(dt) {
    this.t += dt;
    if (this.ring.visible && this.rinfo) {
      const k = this.rinfo.t / this.rinfo.dur;
      this.rinfo.t += dt;
      const s = this.rinfo.s0 + (this.rinfo.s1 - this.rinfo.s0) * k;
      this.ring.scale.setScalar(s);
      this.ring.position.set(this.rinfo.x, this.rinfo.y, this.rinfo.z);
      this.ring.quaternion.copy(this.camera.quaternion);
      this.ringMat.opacity = Math.max(0, 0.95 * (1 - k));
      if (k >= 1) this.ring.visible = false;
    }
    if (this.ring2.visible && this.rinfo2) {
      const k = this.rinfo2.t / this.rinfo2.dur;
      this.rinfo2.t += dt;
      const s = this.rinfo2.s0 + (this.rinfo2.s1 - this.rinfo2.s0) * k;
      this.ring2.scale.setScalar(s);
      this.ring2.position.set(this.rinfo2.x, this.rinfo2.y, this.rinfo2.z);
      this.ring2.quaternion.copy(this.camera.quaternion);
      this.ring2Mat.opacity = Math.max(0, 0.5 * (1 - k));
      if (k >= 1) this.ring2.visible = false;
    }
    if (this.flash.visible) {
      this.flashMat.opacity *= Math.pow(0.0001, dt);
      this.flash.scale.multiplyScalar(1 + dt * 3.4);
      if (this.flashMat.opacity < 0.02) this.flash.visible = false;
    }
    if (this.ground.visible && this.gin) {
      const k = this.gin.t / this.gin.dur;
      this.gin.t += dt;
      const s = this.gin.s0 + (this.gin.s1 - this.gin.s0) * k;
      this.ground.scale.setScalar(s);
      this.groundMat.opacity = Math.max(0, 0.55 * (1 - k));
      if (k >= 1) this.ground.visible = false;
    }
    if (this.streak.visible && this.stinfo) {
      this.stinfo.t += dt;
      const k = this.stinfo.t / this.stinfo.dur;
      this.streakMat.opacity = Math.max(0, 0.75 * (1 - k));
      this.streak.scale.x = 1 + k * 1.5;
      if (k >= 1) this.streak.visible = false;
    }
    if (this.points.visible) {
      this.pLife -= dt;
      let alive = 0;
      for (let i = 0; i < this.parts.length; i++) {
        const p = this.parts[i];
        if (p.life <= 0) {
          this.pPos[i * 3 + 1] = -999;
          continue;
        }
        p.life -= dt;
        alive++;
        p.vy -= 7.5 * dt;
        p.vx *= 1 - 2.4 * dt;
        p.vz *= 1 - 2.4 * dt;
        p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt;
        if (p.y < 0.02) { p.y = 0.02; p.vy *= -0.35; }
        this.pPos[i * 3] = p.x; this.pPos[i * 3 + 1] = p.y; this.pPos[i * 3 + 2] = p.z;
        const a = Math.max(0, p.life / p.max);
        this.pCol[i * 3] = p.col.r * a;
        this.pCol[i * 3 + 1] = p.col.g * a;
        this.pCol[i * 3 + 2] = p.col.b * a;
      }
      this.points.geometry.attributes.position.needsUpdate = true;
      this.points.geometry.attributes.color.needsUpdate = true;
      if (this.pLife <= 0 || alive === 0) this.points.visible = false;
    }
  }
}

/* ============================================================
 * SkidMarks — 슬라이딩 발자국(코트 바닥 스키드 마크)
 *  미끄러지는 동안 바닥에 옅은 검은 자국을 여러 개 찍고 서서히 지웁니다.
 * ============================================================ */
function skidTex() {
  const c = document.createElement('canvas');
  c.width = 64; c.height = 128;
  const g = c.getContext('2d');
  g.clearRect(0, 0, 64, 128);
  // 가운데가 진하고 가장자리로 흐려지는 두 줄 스키드
  [-13, 13].forEach((dx) => {
    const grd = g.createLinearGradient(0, 0, 0, 128);
    grd.addColorStop(0, 'rgba(255,255,255,0)');
    grd.addColorStop(0.18, 'rgba(255,255,255,0.85)');
    grd.addColorStop(0.82, 'rgba(255,255,255,0.55)');
    grd.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = grd;
    g.beginPath();
    g.ellipse(32 + dx, 64, 5.5, 58, 0, 0, Math.PI * 2);
    g.fill();
  });
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export class SkidMarks {
  constructor(scene, max) {
    this.max = max || 10;
    this.tex = skidTex();
    this.geo = new THREE.PlaneGeometry(0.28, 0.9);
    this.list = [];
    for (let i = 0; i < this.max; i++) {
      const m = new THREE.Mesh(this.geo, new THREE.MeshBasicMaterial({
        map: this.tex, color: 0x05100c, transparent: true, opacity: 0,
        depthWrite: false, side: THREE.DoubleSide,
      }));
      m.rotation.x = -Math.PI / 2;
      m.position.y = 0.014;
      m.visible = false;
      m.renderOrder = 2;
      scene.add(m);
      this.list.push({ m, life: 0, max: 1 });
    }
    this.next = 0;
  }

  /** x,z 위치에 미끄러진 방향(dirX,dirZ)으로 자국 하나 */
  spawn(x, z, dirX, dirZ, strength) {
    const it = this.list[this.next];
    this.next = (this.next + 1) % this.max;
    const ang = Math.atan2(dirX || 0, dirZ || 1);
    it.m.position.set(x, 0.014, z);
    it.m.rotation.set(-Math.PI / 2, 0, -ang);
    it.m.scale.set(0.8 + Math.random() * 0.3, 0.75 + Math.random() * 0.5, 1);
    it.max = 1.4 + Math.random() * 0.6;
    it.life = it.max;
    it.base = 0.36 * (strength == null ? 1 : strength);
    it.m.material.opacity = it.base;
    it.m.visible = true;
  }

  update(dt) {
    for (const it of this.list) {
      if (!it.m.visible) continue;
      it.life -= dt;
      if (it.life <= 0) { it.m.visible = false; it.m.material.opacity = 0; continue; }
      it.m.material.opacity = it.base * Math.min(1, it.life / (it.max * 0.75));
    }
  }

  clear() {
    for (const it of this.list) { it.m.visible = false; it.m.material.opacity = 0; it.life = 0; }
  }
}
