/* ============================================================
 * effects.js — 라켓 임팩트 (내장 스킨 효과 팔레트 + v1.8 확장)
 *
 *  내장 스킨 카탈로그(PARTS.effect)와 스매시 팔레트에 있는
 *  효과 13종(스피드 링·스파크·블레이즈·프리즘·불꽃·얼음·번개·골드 번개·보이드·윈드·
 *  블라썸·스노우·오로라·아쿠아·용암·셀레스티얼)을 게임 타점에서 그대로 터뜨립니다.
 *
 *  · 팔레트(색)는 앱과 같은 값
 *  · 결(shape)은 앱 연출을 따릅니다 — 불꽃(fire) · 얼음 파편(ice) · 번개(thunder) ·
 *    충격 링(ring) · 꽃잎(petal) · 결정(shard) · 스파크(spark)
 *  · 타점에는 충격 링 2겹 + 바닥 충격파 + 섬광 + 파티클/파편/번개가,
 *    셔틀 궤적 방향으로는 빛줄기(streak)와 진행 방향 충격파가 함께 터집니다.
 *  · 라켓 진화 단계(evo)가 높을수록 파편·빛줄기 수와 크기가 커집니다.
 * ============================================================ */
import * as THREE from 'three';

const WHITE = '#ffffff';

/* 앱 팔레트 → 게임 팔레트. shape 이 연출의 결을 정합니다. */
export const FX_PALETTE = {
  none:      { kind: 'ring',    shape: 'ring',    core: '#ffffff', hot: '#eaffb0', mid: '#c6f24e', deep: '#7fd8ff', ring: '#c6f24e' },
  speed:     { kind: 'ring',    shape: 'ring',    core: '#ffffff', hot: '#d6f5ff', mid: '#7fd8ff', deep: '#3f8fd0', ring: '#a9e8ff' },
  spark:     { kind: 'spark',   shape: 'spark',   core: '#ffffff', hot: '#d6ecff', mid: '#9fd8ff', deep: '#3f7cf2', ring: '#9fd8ff' },
  blaze:     { kind: 'fire',    shape: 'fire',    core: '#fff7dc', hot: '#ffd166', mid: '#ff8a2f', deep: '#ff3b2f', ring: '#ffb347' },
  prism:     { kind: 'ring',    shape: 'shard',   core: '#fffdf0', hot: '#fff2a8', mid: '#f2c14e', deep: '#b8860b', ring: '#ffe98a' },
  fire:      { kind: 'fire',    shape: 'fire',    core: '#fff7dc', hot: '#ffd166', mid: '#ff8a2f', deep: '#ff3b2f', ring: '#ffb347' },
  ice:       { kind: 'ice',     shape: 'ice',     core: '#ffffff', hot: '#d8f6ff', mid: '#7fd8ff', deep: '#4aa9ff', ring: '#a9e8ff' },
  thunder:   { kind: 'thunder', shape: 'thunder', core: '#ffffff', hot: '#d6ecff', mid: '#7fd8ff', deep: '#3f7cf2', ring: '#9fd8ff' },
  goldbolt:  { kind: 'thunder', shape: 'thunder', core: '#fffce0', hot: '#fff2a8', mid: '#ffd84a', deep: '#c99000', ring: '#ffe98a' },
  void:      { kind: 'thunder', shape: 'thunder', core: '#f2ecff', hot: '#cbb8ff', mid: '#8f6bff', deep: '#4a2fb0', ring: '#b49aff' },
  wind:      { kind: 'ice',     shape: 'wind',    core: '#f0fff8', hot: '#b6ffe6', mid: '#45e0b0', deep: '#0f8f68', ring: '#8ff5d2' },
  blossom:   { kind: 'fire',    shape: 'petal',   core: '#fff6fa', hot: '#ffd3e6', mid: '#ff9ec4', deep: '#c94a7a', ring: '#ffc2da' },
  snow:      { kind: 'ice',     shape: 'snow',    core: '#ffffff', hot: '#eafaff', mid: '#c6ecff', deep: '#7fb6d9', ring: '#dff3ff' },
  aurora:    { kind: 'ring',    shape: 'aurora',  core: '#f4ffff', hot: '#c6ffe9', mid: '#7ce7d0', deep: '#4f7be0', ring: '#9be7ff' },
  riptide:   { kind: 'ring',    shape: 'ripple',  core: '#f4ffff', hot: '#cdfbff', mid: '#5ff0e6', deep: '#1c8fa8', ring: '#9ff6ee' },
  ember:     { kind: 'fire',    shape: 'ember',   core: '#fff6e0', hot: '#ffcf8a', mid: '#ff8b3c', deep: '#b8340c', ring: '#ffb066' },
  celestial: { kind: 'ice',     shape: 'shard',   core: '#ffffff', hot: '#eaf2ff', mid: '#a9c9ff', deep: '#4a4bb8', ring: '#d9c9ff' },
};
export function fxPalette(id) { return FX_PALETTE[id] || FX_PALETTE.none; }

/* 별 모양 임팩트 텍스처 — 타점에서 터지는 섬광(방사형)” */
function burstTex() {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d');
  const cx = 64, cy = 64;
  const rg = g.createRadialGradient(cx, cy, 0, cx, cy, 64);
  rg.addColorStop(0, 'rgba(255,255,255,1)');
  rg.addColorStop(0.18, 'rgba(255,255,255,0.75)');
  rg.addColorStop(0.45, 'rgba(255,255,255,0.18)');
  rg.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = rg;
  g.fillRect(0, 0, 128, 128);
  // 방사형 빛살 8개
  g.translate(cx, cy);
  for (let i = 0; i < 8; i++) {
    g.save();
    g.rotate((i / 8) * Math.PI * 2);
    const lg = g.createLinearGradient(0, 0, 62, 0);
    lg.addColorStop(0, 'rgba(255,255,255,0.95)');
    lg.addColorStop(0.5, 'rgba(255,255,255,0.34)');
    lg.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = lg;
    g.beginPath();
    g.moveTo(0, -3.0);
    g.lineTo(62, 0);
    g.lineTo(0, 3.0);
    g.closePath();
    g.fill();
    g.restore();
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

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

/* 빛줄기 텍스처 — 가운데가 밝고 양 끝이 사라지는 가로 줄 */
function streakTex() {
  const c = document.createElement('canvas');
  c.width = 128; c.height = 16;
  const g = c.getContext('2d');
  const grd = g.createLinearGradient(0, 0, 128, 0);
  grd.addColorStop(0, 'rgba(255,255,255,0)');
  grd.addColorStop(0.42, 'rgba(255,255,255,0.95)');
  grd.addColorStop(0.62, 'rgba(255,255,255,0.85)');
  grd.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = grd;
  g.fillRect(0, 0, 128, 16);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

const PARTICLE_N = 96;
const SHARD_N = 20;
const BOLT_N = 7;
const STREAK_N = 6;
const UP = new THREE.Vector3(0, 1, 0);
const FWD = new THREE.Vector3(0, 0, 1);

/* v1.26.1 — 이펙트 임시 버퍼(프레임마다 새로 만들지 않도록 재사용) */
const _cMid = new THREE.Color();
const _cHot = new THREE.Color();
const _cDeep = new THREE.Color();
const _cWhite = new THREE.Color(0xffffff);
const _vDir = new THREE.Vector3();

export class Effects {
  constructor(scene, camera) {
    this.scene = scene;
    this.camera = camera;

    /* ---------- 충격 링 (화면을 향하는 빌보드) ---------- */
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

    /* ---------- 진행 방향 충격파 (타구 방향에 수직인 원판) ---------- */
    this.waveMat = new THREE.MeshBasicMaterial({
      color: 0xffffff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending,
      depthWrite: false, side: THREE.DoubleSide,
    });
    this.wave = new THREE.Mesh(new THREE.RingGeometry(0.34, 0.46, 40), this.waveMat);
    this.wave.visible = false;
    scene.add(this.wave);

    /* ---------- 바닥 충격파 ---------- */
    this.groundMat = new THREE.MeshBasicMaterial({
      color: 0xffffff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending,
      depthWrite: false, side: THREE.DoubleSide,
    });
    this.ground = new THREE.Mesh(new THREE.RingGeometry(0.35, 0.5, 40), this.groundMat);
    this.ground.rotation.x = -Math.PI / 2;
    this.ground.visible = false;
    scene.add(this.ground);

    /* ---------- 섬광 ---------- */
    this.flashMat = new THREE.SpriteMaterial({
      map: radialTex('rgba(255,255,255,1)', 'rgba(255,240,200,0.7)'),
      transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false,
    });
    this.flash = new THREE.Sprite(this.flashMat);
    this.flash.visible = false;
    scene.add(this.flash);

    /* ---------- v1.26 — 타구 임팩트 버스트(별 섬광) ----------
     *  기존 링·섬광 위에 방사형 별 섬광을 한 겹 더 얹어 '맞았다'는 느낌을
     *  라켓 컬러( effect 팔레트)에 맞춰 터뜨립니다. */
    this.burstMat = new THREE.SpriteMaterial({
      map: burstTex(), transparent: true, opacity: 0, blending: THREE.AdditiveBlending,
      depthWrite: false, depthTest: false, color: 0xffffff,
    });
    this.burst = new THREE.Sprite(this.burstMat);
    this.burst.visible = false;
    scene.add(this.burst);
    this.binfo = null;

    /* ---------- 파티클 ---------- */
    const geo = new THREE.BufferGeometry();
    this.pPos = new Float32Array(PARTICLE_N * 3);
    this.pCol = new Float32Array(PARTICLE_N * 3);
    geo.setAttribute('position', new THREE.BufferAttribute(this.pPos, 3));
    geo.setAttribute('color', new THREE.BufferAttribute(this.pCol, 3));
    this.pMat = new THREE.PointsMaterial({
      size: 0.075, map: radialTex('rgba(255,255,255,1)', 'rgba(255,255,255,0.55)'),
      vertexColors: true, transparent: true, opacity: 1, depthWrite: false,
      blending: THREE.AdditiveBlending, sizeAttenuation: true,
    });
    this.points = new THREE.Points(geo, this.pMat);
    this.points.frustumCulled = false;
    this.points.visible = false;
    scene.add(this.points);
    this.parts = [];
    for (let i = 0; i < PARTICLE_N; i++) this.parts.push({ x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, life: 0, col: new THREE.Color() });

    /* ---------- 결정 파편 (얼음·프리즘·셀레스티얼) ---------- */
    const shardGeo = new THREE.ConeGeometry(0.035, 0.24, 4);
    this.shards = [];
    for (let i = 0; i < SHARD_N; i++) {
      const m = new THREE.Mesh(shardGeo, new THREE.MeshBasicMaterial({
        color: 0xffffff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false,
      }));
      m.visible = false;
      m.frustumCulled = false;
      scene.add(m);
      this.shards.push({ m, life: 0, max: 1, vx: 0, vy: 0, vz: 0, spin: 0 });
    }

    /* ---------- 번개 줄기 ---------- */
    this.bolts = [];
    for (let i = 0; i < BOLT_N; i++) {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(8 * 3 * 2), 3));
      const m = new THREE.LineSegments(g, new THREE.LineBasicMaterial({
        color: 0xffffff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false,
      }));
      m.visible = false;
      m.frustumCulled = false;
      scene.add(m);
      this.bolts.push({ m, life: 0, max: 1 });
    }

    /* ---------- 빛줄기 (셔틀 궤적 방향) ---------- */
    const streakGeo = new THREE.PlaneGeometry(0.1, 1);
    this.streakTex = streakTex();
    this.streaks = [];
    for (let i = 0; i < STREAK_N; i++) {
      const m = new THREE.Mesh(streakGeo, new THREE.MeshBasicMaterial({
        map: this.streakTex, color: 0xffffff, transparent: true, opacity: 0,
        blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide,
      }));
      m.visible = false;
      m.frustumCulled = false;
      scene.add(m);
      this.streaks.push({ m, life: 0, max: 1, dir: new THREE.Vector3(0, 0, 1), at: new THREE.Vector3(), speed: 1, w: 1 });
    }

    this.t = 0;
  }

  _spawnParticles(pos, pal, power, shape, count) {
    /* v1.26.1 — 타격마다 Color 3개 + Vector3 를 새로 만들던 것을 재사용 버퍼로
     *  (랠리가 길어질 때 GC 스파이크로 프레임이 튀는 원인 중 하나) */
    const mid = _cMid.set(pal.mid);
    const hot = _cHot.set(pal.hot);
    const deep = _cDeep.set(pal.deep);
    const n = Math.min(PARTICLE_N, count || Math.round((shape === 'ember' || shape === 'fire') ? 96 : 78));
    for (let i = 0; i < PARTICLE_N; i++) {
      const p = this.parts[i];
      if (i >= n) { p.life = 0; continue; }
      const dir = _vDir.set(Math.random() * 2 - 1, Math.random() * 2 - 1, Math.random() * 2 - 1).normalize();
      let speed = (2.4 + Math.random() * 5.0) * (0.7 + power * 0.55);
      let lift = 0.4;
      if (shape === 'fire' || shape === 'ember') {
        // 불꽃 — 위로 솟구치며 타들어갑니다
        dir.y = Math.abs(dir.y) * 0.9 + 0.15;
        lift = 1.6; speed *= 1.05;
      } else if (shape === 'ice' || shape === 'snow') {
        dir.multiplyScalar(1.15);
        speed *= 1.1;
      } else if (shape === 'thunder' || shape === 'spark') {
        dir.set(dir.x * 1.6, dir.y * 1.6, dir.z * 1.6);
        speed *= 1.3;
      } else if (shape === 'petal') {
        // 꽃잎 — 바람에 흩날리듯 느리게, 살짝 위로
        dir.y = Math.abs(dir.y) * 0.55 + 0.35;
        lift = 0.15; speed *= 0.62;
      } else if (shape === 'wind' || shape === 'ripple' || shape === 'aurora') {
        dir.y = dir.y * 0.6 + 0.25;
        lift = 0.2; speed *= 0.9;
      }
      p.x = pos.x; p.y = pos.y; p.z = pos.z;
      p.vx = dir.x * speed; p.vy = dir.y * speed + lift; p.vz = dir.z * speed;
      p.life = (shape === 'petal' ? 0.45 : 0.24) + Math.random() * 0.42;
      p.max = p.life;
      p.col.copy(Math.random() < 0.42 ? hot : (Math.random() < 0.62 ? mid : deep));
      if (shape === 'petal' && Math.random() < 0.3) p.col.copy(_cWhite);
      p.grav = shape === 'petal' ? 2.2 : (shape === 'fire' || shape === 'ember' ? -1.2 : 7.5);
      p.swirl = shape === 'petal' ? 1.6 : (shape === 'wind' ? 2.4 : (shape === 'aurora' ? 1.1 : 0));
    }
    this.points.visible = true;
    this.pLife = 0.75;
  }

  /** 결정 파편 — 얼음·프리즘·셀레스티얼에서 방사형으로 튀는 날카로운 조각 */
  _spawnShards(pos, pal, power, count) {
    const cols = [pal.hot, pal.mid, pal.core || WHITE];
    const n = Math.min(SHARD_N, count || 10);
    for (let i = 0; i < SHARD_N; i++) {
      const s = this.shards[i];
      if (i >= n) { s.m.visible = false; s.life = 0; continue; }
      const a = (i / n) * Math.PI * 2 + Math.random() * 0.5;
      const up = (Math.random() - 0.35) * 0.9;
      const sp = (2.6 + Math.random() * 3.4) * (0.8 + power * 0.45);
      s.m.position.copy(pos);
      s.m.scale.setScalar(0.75 + Math.random() * 0.8);
      s.m.material.color.set(cols[i % cols.length]);
      s.m.rotation.set(Math.random() * 3, Math.random() * 3, Math.random() * 3);
      s.vx = Math.cos(a) * sp;
      s.vy = up * sp + 1.1;
      s.vz = Math.sin(a) * sp;
      s.spin = (Math.random() - 0.5) * 14;
      s.max = 0.34 + Math.random() * 0.26;
      s.life = s.max;
      s.m.material.opacity = 0.95;
      s.m.visible = true;
    }
  }

  /** 번개 줄기 — 타점에서 사방으로 갈라지는 지그재그 빛 */
  _spawnBolts(pos, pal, power, count) {
    const n = Math.min(BOLT_N, count || 5);
    const arrPos = new Float32Array(8 * 3 * 2);
    for (let i = 0; i < BOLT_N; i++) {
      const b = this.bolts[i];
      if (i >= n) { b.m.visible = false; b.life = 0; continue; }
      const a = (i / n) * Math.PI * 2 + Math.random() * 0.6;
      const len = (0.9 + Math.random() * 1.5) * (0.85 + power * 0.4);
      const dx = Math.cos(a), dz = Math.sin(a), dy = (Math.random() - 0.3) * 0.5;
      for (let k = 0; k < 8; k++) {
        const t0 = k / 8, t1 = (k + 1) / 8;
        const j = k === 0 ? 0 : 0.16;
        arrPos[k * 6 + 0] = pos.x + dx * len * t0 + (Math.random() - 0.5) * j;
        arrPos[k * 6 + 1] = pos.y + dy * len * t0 + (Math.random() - 0.5) * j;
        arrPos[k * 6 + 2] = pos.z + dz * len * t0 + (Math.random() - 0.5) * j;
        arrPos[k * 6 + 3] = pos.x + dx * len * t1 + (Math.random() - 0.5) * j;
        arrPos[k * 6 + 4] = pos.y + dy * len * t1 + (Math.random() - 0.5) * j;
        arrPos[k * 6 + 5] = pos.z + dz * len * t1 + (Math.random() - 0.5) * j;
      }
      b.m.geometry.attributes.position.array.set(arrPos);
      b.m.geometry.attributes.position.needsUpdate = true;
      b.m.geometry.computeBoundingSphere();
      b.m.material.color.set(i % 2 ? pal.hot : pal.core || WHITE);
      b.m.material.opacity = 0.95;
      b.m.visible = true;
      b.max = 0.16 + Math.random() * 0.12;
      b.life = b.max;
    }
  }

  /** 빛줄기 — 셔틀이 날아가는 방향으로 뻗는 가느다란 빛 (풀에서 돌려 씁니다) */
  _spawnStreaks(pos, pal, power, dir, count, short, lenK) {
    const n = Math.min(STREAK_N, count || 4);
    const d = dir && dir.lengthSq() > 0.0001 ? dir.clone().normalize() : new THREE.Vector3(0, 0.15, 1).normalize();
    this.streakCursor = this.streakCursor || 0;
    for (let k = 0; k < n; k++) {
      const i = this.streakCursor % STREAK_N;
      this.streakCursor++;
      const s = this.streaks[i];
      s.dir.copy(d);
      const spread = 0.12 + Math.random() * 0.26;
      // 타점에서 조금 떨어진 지점에서 시작 — 얼굴·화면 중앙을 가리지 않게
      s.at.copy(pos).addScaledVector(d, 0.35 + Math.random() * 0.55);
      s.at.x += (Math.random() - 0.5) * spread;
      s.at.y += (Math.random() - 0.5) * spread;
      s.at.z += (Math.random() - 0.5) * spread;
      s.speed = (6 + Math.random() * 7) * (0.7 + power * 0.4);
      s.w = 0.3 + Math.random() * 0.35;
      s.max = (short ? 0.07 + Math.random() * 0.05 : 0.09 + Math.random() * 0.06) * (lenK && lenK > 1 ? 1.25 : 1);
      s.life = s.max;
      s.m.position.copy(s.at);
      s.m.quaternion.setFromUnitVectors(FWD, d);
      s.m.scale.set(s.w * (lenK ? 0.8 : 1), (0.45 + power * 0.45) * (lenK || 1), 1);
      s.m.material.color.set(k % 3 === 0 ? (pal.core || WHITE) : pal.hot);
      s.m.material.opacity = 0.55;
      s.m.visible = true;
    }
  }

  /**
   * 임팩트 발동.
   * @param {THREE.Vector3} pos  타점
   * @param {string} effectId    라켓 effect id (PARTS.effect)
   * @param {number} power       세기(0.4~2.2)
   * @param {THREE.Vector3} dir  셔틀이 날아가는 방향
   * @param {object} opts        { evo: 0~3 진화 단계, light: bool }
   */
  smash(pos, effectId, power, dir, opts) {
    const pal = fxPalette(effectId);
    const shape = pal.shape || pal.kind || 'ring';
    const o = opts || {};
    const evo = Math.max(0, Math.min(3, o.evo | 0));
    const p = Math.max(0.4, Math.min(2.2, (power || 1) * (1 + evo * 0.05)));
    // v1.9 — 구질별 임팩트: soft(헤어핀·드롭) · slice(수비 커트) · line(드라이브·푸시) · arc(클리어·리프트) · burst(스매시)
    const style = o.style || 'burst';
    const K = style === 'soft' ? 0.42 : (style === 'slice' ? 0.64 : (style === 'line' ? 0.78 : (style === 'arc' ? 0.92 : 1)));
    /* v1.26 — 1인칭은 타점이 카메라 바로 앞(약 1.4m)이라 링·섬광이 화면을 덮었습니다.
     *  카메라와의 거리에 따라 효과 크기를 줄여 '공을 맞히는 순간'으로 보이게 합니다. */
    const camD = this.camera ? this.camera.position.distanceTo(pos) : 4;
    const closeK = Math.max(0.34, Math.min(1, camD / 2.7));
    this.t = 0;

    /* 1) 화면을 향하는 충격 링 — 스매시는 2겹, 잔손질은 한 겹만 */
    this.ring.visible = true;
    if (style === 'slice') {
      /* v1.28.37 — 수비 커트: 얇고 빠른 한 겹 링(강한 보라-민트 대신 옅은 소프트와 구분되는 선명한 호) */
      this.rinfo = { x: pos.x, y: pos.y, z: pos.z, t: 0, dur: 0.25, s0: 0.30 * closeK, s1: 3.3 * p * (1 + evo * 0.06) * closeK };
      this.ringMat.color.set(pal.ring);
      this.ringMat.opacity = 0.86;
    } else {
      const ringK = style === 'burst' ? 1.16 : 1;
      this.rinfo = { x: pos.x, y: pos.y, z: pos.z, t: 0, dur: style === 'soft' ? 0.2 : 0.34, s0: 0.4 * K * closeK, s1: 4.0 * ringK * p * (1 + evo * 0.06) * K * closeK };
      this.ringMat.color.set(pal.ring);
      this.ringMat.opacity = style === 'soft' ? 0.55 : 1;
    }
    if (style === 'burst' || style === 'arc') {
      this.ring2.visible = true;
      this.rinfo2 = { x: pos.x, y: pos.y, z: pos.z, t: 0, dur: 0.54, s0: 0.22 * closeK, s1: 6.2 * p * (1 + evo * 0.06) * (style === 'burst' ? 1.16 : 0.75) * closeK };
      this.ring2Mat.color.set(pal.core || WHITE);
      this.ring2Mat.opacity = 0.85;
    }

    /* 2) 진행 방향 임팩트 — 구질마다 모양이 다릅니다 */
    if (dir && dir.lengthSq() > 0.0001) {
      const d = dir.clone().normalize();
      if (style !== 'soft') {
        this.wave.visible = true;
        this.wave.position.copy(pos).addScaledVector(d, 0.18);
        this.wave.quaternion.setFromUnitVectors(FWD, d);
        this.winfo = {
          t: 0,
          dur: style === 'line' ? 0.22 : 0.3,
          s0: 0.25 * K,
          s1: (style === 'line' ? 4.2 : (style === 'arc' ? 3.4 : 3.1)) * p * K,
        };
        this.waveMat.color.set(pal.mid);
        this.waveMat.opacity = style === 'line' ? 0.95 : 0.85;
      }
      if (style === 'line') {
        // 드라이브·푸시 — 직선으로 뻗는 날카로운 빛줄기
        this._spawnStreaks(pos, pal, p * 1.15, d, 3 + evo, false, 1.85);
      } else if (style === 'arc') {
        // 클리어·리프트 — 위로 뻗어 나가는 묵직한 호
        const up = d.clone().lerp(UP, 0.55).normalize();
        this._spawnStreaks(pos, pal, p, up, 3 + evo, false, 1.5);
      } else if (style === 'soft') {
        this._spawnStreaks(pos, pal, p * 0.35, d, 1, false, 0.55);
      } else if (style === 'slice') {
        /* v1.28.37 — 커트: 낮게 가로로 깎아내는 얇은 칼날 빛줄기 + 짧은 머리줄기 */
        const sliceD = d.clone(); sliceD.y = Math.max(sliceD.y, 0.10); sliceD.normalize();
        this._spawnStreaks(pos, pal, p * 1.0, sliceD, 3 + evo, false, 1.3);
        this._spawnStreaks(pos, pal, p * 0.5, sliceD, 1, true, 0.8);
      } else {
        this._spawnStreaks(pos, pal, p, d, 2 + evo);
        /* v1.28.37 — 스매시 임팩트 스파크 한 겹 더: 중심에서 하얗게 튀는 핵 빛줄기 */
        this._spawnStreaks(pos, pal, p * 1.25, d, 1, true, 1.9);
        /* v1.28.55 — 스매시·점프스매시 임팩트 강화: 골드-화이트 스파크 한 겹 더 + 길게 뻗는 빛줄기 */
        this._spawnStreaks(pos, pal, p * 1.5, d, 3, true, 2.5);
      }
    }

    /* 4) 섬광 — 잔손질은 옅게 */
    this.flash.visible = true;
    this.flash.position.copy(pos);
    this.flashMat.color.set(pal.hot);
    this.flashMat.opacity = (style === 'soft' ? 0.5 : (style === 'slice' ? 0.74 : 0.9)) * Math.min(1, 0.45 + closeK * 0.7);
    this.flash.scale.setScalar((style === 'soft' ? 0.48 : (style === 'slice' ? 0.62 : 0.96)) * p * (1 + evo * 0.07) * closeK);

    /* 4-b) v1.26 — 방사형 별 섬광(임팩트 버스트) */
    this.burst.visible = true;
    this.burst.position.copy(pos);
    this.burstMat.color.set(style === 'soft' ? pal.hot : (pal.core || WHITE));
    this.burstMat.opacity = (style === 'soft' ? 0.52 : (style === 'slice' ? 0.82 : 0.95)) * Math.min(1, 0.45 + closeK * 0.7);
    this.binfo = {
      t: 0,
      dur: style === 'soft' ? 0.16 : (style === 'slice' ? 0.2 : 0.24),
      s0: (style === 'soft' ? 0.26 : (style === 'slice' ? 0.34 : 0.46)) * p * closeK,
      s1: (style === 'soft' ? 0.78 : (style === 'slice' ? 1.15 : 1.82)) * p * (1 + evo * 0.08) * closeK,
      rot: (Math.random() - 0.5) * 0.9,
    };
    this.burst.scale.setScalar(this.binfo.s0);
    this.burstMat.rotation = this.binfo.rot;

    /* 5) 결에 맞는 파티클 */
    this._spawnParticles(pos, pal, p * (style === 'soft' ? 0.45 : (style === 'slice' ? 0.72 : 1.18)), shape);

    /* 6) 결정 파편 · 번개 · 결에 맞는 추가 연출 */
    if (shape === 'ice' || shape === 'shard' || shape === 'snow') this._spawnShards(pos, pal, p * (style === 'soft' ? 0.4 : 1), (style === 'soft' ? 3 : 8) + evo * 2);
    if (shape === 'thunder' || shape === 'spark') this._spawnBolts(pos, pal, p, style === 'soft' ? 1 : 4 + evo);
    if (shape === 'petal') this._spawnShards(pos, pal, p * 0.6, style === 'soft' ? 4 : 6);          // 꽃잎이 흩날립니다
    if (shape === 'fire' || shape === 'ember') this._spawnStreaks(pos, pal, p * 0.5, UP, style === 'soft' ? 1 : 2, true);  // 짧은 불꽃 혀

    /* 7) 바닥 충격파 — 스매시·높은 타점에서만 묵직하게 */
    if (style === 'burst' && pos.y < 2.4) {
      this.ground.visible = true;
      this.ground.position.set(pos.x, 0.02, pos.z);
      this.gin = { t: 0, dur: 0.68, s0: 0.25, s1: 3.6 * p * (1 + evo * 0.05) };
      this.groundMat.color.set(shape === 'ember' ? pal.deep : pal.mid);
      this.groundMat.opacity = 0.7;
    }
  }

  /** 라켓 오라 발광 — 진화 단계가 오르면 타점 주변에 잔불이 남습니다 */
  aura(pos, color, power) {
    if (!this.parts) return;
    const pal = { mid: color || '#c6f24e', hot: '#ffffff', deep: color || '#c6f24e', core: '#ffffff' };
    this._spawnStreaks(pos, pal, Math.max(0.5, power || 0.6), new THREE.Vector3(0, 0.4, 1), 1);
  }

  dust(pos, color, count) {
    if (!this.parts) return;
    const pal = { mid: color || '#cfe6d8', hot: '#ffffff', deep: '#8aa79a', core: '#ffffff' };
    this._spawnParticles(pos, pal, count ? 0.28 : 0.5, 'ice', count);
  }

  clear() {
    this.ring.visible = false; this.ring2.visible = false; this.wave.visible = false;
    this.ground.visible = false; this.flash.visible = false; this.points.visible = false;
    this.burst.visible = false; this.binfo = null;
    this.shards.forEach((s) => { s.m.visible = false; s.life = 0; });
    this.bolts.forEach((b) => { b.m.visible = false; b.life = 0; });
    this.streaks.forEach((s) => { s.m.visible = false; s.life = 0; });
  }

  update(dt) {
    this.t += dt;
    if (this.ring.visible && this.rinfo) {
      const k = Math.min(1, this.rinfo.t / this.rinfo.dur);
      this.rinfo.t += dt;
      const s = this.rinfo.s0 + (this.rinfo.s1 - this.rinfo.s0) * k;
      this.ring.scale.setScalar(s);
      this.ring.position.set(this.rinfo.x, this.rinfo.y, this.rinfo.z);
      this.ring.quaternion.copy(this.camera.quaternion);
      this.ringMat.opacity = Math.max(0, 0.95 * (1 - k));
      if (k >= 1) this.ring.visible = false;
    }
    if (this.ring2.visible && this.rinfo2) {
      const k = Math.min(1, this.rinfo2.t / this.rinfo2.dur);
      this.rinfo2.t += dt;
      const s = this.rinfo2.s0 + (this.rinfo2.s1 - this.rinfo2.s0) * k;
      this.ring2.scale.setScalar(s);
      this.ring2.position.set(this.rinfo2.x, this.rinfo2.y, this.rinfo2.z);
      this.ring2.quaternion.copy(this.camera.quaternion);
      this.ring2Mat.opacity = Math.max(0, 0.5 * (1 - k));
      if (k >= 1) this.ring2.visible = false;
    }
    if (this.wave.visible && this.winfo) {
      const k = Math.min(1, this.winfo.t / this.winfo.dur);
      this.winfo.t += dt;
      const s = this.winfo.s0 + (this.winfo.s1 - this.winfo.s0) * k;
      this.wave.scale.setScalar(s);
      this.waveMat.opacity = Math.max(0, 0.75 * (1 - k));
      if (k >= 1) this.wave.visible = false;
    }
    if (this.flash.visible) {
      this.flashMat.opacity *= Math.pow(0.0001, dt);
      this.flash.scale.multiplyScalar(1 + dt * 3.4);
      if (this.flashMat.opacity < 0.02) this.flash.visible = false;
    }
    if (this.burst.visible && this.binfo) {
      const k = Math.min(1, this.binfo.t / this.binfo.dur);
      this.binfo.t += dt;
      const s = this.binfo.s0 + (this.binfo.s1 - this.binfo.s0) * (1 - Math.pow(1 - k, 2.2));
      this.burst.scale.setScalar(s);
      this.burstMat.opacity = Math.max(0, 0.95 * (1 - k) * (1 - k));
      this.burstMat.rotation = this.binfo.rot + k * 0.5;
      if (k >= 1) { this.burst.visible = false; this.binfo = null; }
    }
    if (this.ground.visible && this.gin) {
      const k = Math.min(1, this.gin.t / this.gin.dur);
      this.gin.t += dt;
      const s = this.gin.s0 + (this.gin.s1 - this.gin.s0) * k;
      this.ground.scale.setScalar(s);
      this.groundMat.opacity = Math.max(0, 0.55 * (1 - k));
      if (k >= 1) this.ground.visible = false;
    }

    /* 파편 */
    const shArr = this.shards;
    for (let si = 0; si < shArr.length; si++) {
      const s = shArr[si];
      if (!s.m.visible) continue;
      s.life -= dt;
      if (s.life <= 0) { s.m.visible = false; s.m.material.opacity = 0; continue; }
      s.vy -= 12 * dt;
      s.m.position.x += s.vx * dt;
      s.m.position.y += s.vy * dt;
      s.m.position.z += s.vz * dt;
      if (s.m.position.y < 0.03) { s.m.position.y = 0.03; s.vy *= -0.32; s.vx *= 0.7; s.vz *= 0.7; }
      s.m.rotation.x += s.spin * dt;
      s.m.rotation.z += s.spin * 0.7 * dt;
      s.m.material.opacity = Math.max(0, 0.95 * (s.life / s.max));
    }

    /* 번개 */
    const boArr = this.bolts;
    for (let bi = 0; bi < boArr.length; bi++) {
      const b = boArr[bi];
      if (!b.m.visible) continue;
      b.life -= dt;
      if (b.life <= 0) { b.m.visible = false; b.m.material.opacity = 0; continue; }
      b.m.material.opacity = Math.max(0, 0.95 * (b.life / b.max));
    }

    /* 빛줄기 */
    const stArr = this.streaks;
    for (let ti = 0; ti < stArr.length; ti++) {
      const s = stArr[ti];
      if (!s.m.visible) continue;
      s.life -= dt;
      if (s.life <= 0) { s.m.visible = false; s.m.material.opacity = 0; continue; }
      const k = s.life / s.max;
      s.m.position.addScaledVector(s.dir, s.speed * dt);
      s.m.scale.x = s.w * (0.6 + k * 0.8);
      s.m.scale.y = (s.m.scale.y || 1) * (1 + dt * 0.8);
      s.m.material.opacity = Math.max(0, 0.55 * k * k);
    }

    /* 파티클 */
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
        p.vy -= (p.grav == null ? 7.5 : p.grav) * dt;
        p.vx *= 1 - 2.0 * dt;
        p.vz *= 1 - 2.0 * dt;
        if (p.swirl) {
          const a = p.swirl * dt;
          const nx = p.vx * Math.cos(a) - p.vz * Math.sin(a);
          const nz = p.vx * Math.sin(a) + p.vz * Math.cos(a);
          p.vx = nx; p.vz = nz;
        }
        p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt;
        if (p.y < 0.02) { p.y = 0.02; p.vy *= -0.35; }
        this.pPos[i * 3] = p.x; this.pPos[i * 3 + 1] = p.y; this.pPos[i * 3 + 2] = p.z;
        const a2 = Math.max(0, p.life / p.max);
        this.pCol[i * 3] = p.col.r * a2;
        this.pCol[i * 3 + 1] = p.col.g * a2;
        this.pCol[i * 3 + 2] = p.col.b * a2;
      }
      this.points.geometry.attributes.position.needsUpdate = true;
      this.points.geometry.attributes.color.needsUpdate = true;
      if (this.pLife <= 0 || alive === 0) this.points.visible = false;
    }
  }

  /** 검증용 — 지금 살아 있는 임팩트 요소 수 */
  activeCount() {
    let n = 0;
    if (this.ring.visible) n++;
    if (this.ring2.visible) n++;
    if (this.wave.visible) n++;
    if (this.ground.visible) n++;
    if (this.burst.visible) n++;
    if (this.points.visible) n++;
    n += this.shards.filter((s) => s.m.visible).length;
    n += this.bolts.filter((b) => b.m.visible).length;
    n += this.streaks.filter((s) => s.m.visible).length;
    return n;
  }
}

/* ============================================================
 * SpeedTrail — 대시 · 풋워크 잔상 (v1.15)
 *  스피드 스탯이 오를수록 잔상이 진해지고 길어져, 업그레이드가 경기 중에 눈에 보입니다.
 *  발이 딛는 자리에 옅은 빛 자국을 남겨 '미끄러지는' 느낌이 아니라 '발로 차고 나가는' 느낌.
 * ============================================================ */
export class SpeedTrail {
  constructor(scene, max) {
    this.max = max || 9;
    this.list = [];
    this.geo = new THREE.PlaneGeometry(1, 1);
    this.tex = radialTex('rgba(255,255,255,0.95)', 'rgba(255,255,255,0.28)');
    for (let i = 0; i < this.max; i++) {
      const m = new THREE.Mesh(this.geo, new THREE.MeshBasicMaterial({
        map: this.tex, color: 0xffffff, transparent: true, opacity: 0,
        blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide,
      }));
      m.rotation.x = -Math.PI / 2;
      m.visible = false;
      m.renderOrder = 3;
      scene.add(m);
      this.list.push({ m, life: 0, max: 1, base: 0 });
    }
    this.next = 0;
    this.cool = 0;
  }

  /** k: 0~1 (스피드 업그레이드 강도) · color: 16진수 */
  spawn(x, z, vx, vz, k, color) {
    const it = this.list[this.next];
    this.next = (this.next + 1) % this.max;
    const ang = Math.atan2(vx || 0, vz || 1);
    const kk = Math.max(0.05, Math.min(1, k == null ? 0.3 : k));
    it.m.position.set(x, 0.02, z);
    it.m.rotation.set(-Math.PI / 2, 0, -ang);
    it.m.scale.set(0.42 + 0.34 * kk, 0.55 + 0.95 * kk, 1);
    it.m.material.color.setHex(color == null ? 0x7fd8ff : color);
    it.base = 0.10 + 0.26 * kk;
    it.max = 0.20 + 0.16 * kk;
    it.life = it.max;
    it.m.material.opacity = it.base;
    it.m.visible = true;
  }

  update(dt) {
    const list = this.list;
    for (let i = 0; i < list.length; i++) {
      const it = list[i];
      if (!it.m.visible) continue;
      it.life -= dt;
      if (it.life <= 0) { it.m.visible = false; it.m.material.opacity = 0; continue; }
      it.m.material.opacity = it.base * Math.min(1, it.life / (it.max * 0.8));
    }
  }

  clear() {
    for (const it of this.list) { it.m.visible = false; it.m.material.opacity = 0; it.life = 0; }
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
    const list = this.list;
    for (let i = 0; i < list.length; i++) {
      const it = list[i];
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

/* ============================================================
 * SkillAura — 액티브 스킬 시전(충전)·발동 오라 (v1.28)
 *  · charge : 흰·금빛 고리가 안쪽으로 모이며 커집니다 (시전 중)
 *  · active : 스킬 색(질풍=청록 · 불꽃=주황 · 철벽=황금 · 시간=청보라) 오라
 *  플레이어와 상대(온라인 원격 · AI) 양쪽에 하나씩 붙습니다.
 * ============================================================ */
export class SkillAura {
  constructor(scene) {
    this.group = new THREE.Group();
    this.group.visible = false;
    scene.add(this.group);
    const mkMat = () => new THREE.MeshBasicMaterial({
      color: 0xffffff, transparent: true, opacity: 0.6,
      blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide,
    });
    this.ground = new THREE.Mesh(new THREE.RingGeometry(0.42, 0.72, 48), mkMat());
    this.ground.rotation.x = -Math.PI / 2;
    this.ground.position.y = 0.036;
    this.ground.renderOrder = 3;
    this.group.add(this.ground);
    this.ground2 = new THREE.Mesh(new THREE.RingGeometry(0.80, 0.88, 48), mkMat());
    this.ground2.rotation.x = -Math.PI / 2;
    this.ground2.position.y = 0.038;
    this.ground2.renderOrder = 3;
    this.group.add(this.ground2);
    this.halo = new THREE.Mesh(new THREE.TorusGeometry(0.60, 0.028, 8, 44), mkMat());
    this.halo.rotation.x = Math.PI / 2;
    this.halo.position.y = 1.02;
    this.halo.renderOrder = 4;
    this.group.add(this.halo);
    this.mode = null;
  }

  /** x,z 위치에 오라 표시. color: hex string/number, mode: 'charge'|'active' */
  set(x, z, color, mode, frac, time) {
    const c = new THREE.Color(color == null ? 0xffffff : color);
    this.group.visible = true;
    this.mode = mode;
    this.group.position.set(x, 0, z);
    this.ground.material.color.copy(c);
    this.ground2.material.color.copy(c);
    this.halo.material.color.copy(c);
    if (mode === 'charge') {
      const f = Math.max(0, Math.min(1, frac == null ? 0 : frac));
      const pulse = Math.sin((time || 0) * 22) * 0.035;
      this.ground.scale.setScalar(0.55 + f * 0.75 + pulse);
      this.ground2.scale.setScalar(Math.max(0.25, 1.35 - f * 0.85));
      this.halo.scale.setScalar(0.70 + f * 0.42);
      this.ground.material.opacity = 0.34 + f * 0.55;
      this.ground2.material.opacity = 0.22 + (1 - f) * 0.42;
      this.halo.material.opacity = 0.28 + f * 0.58;
      this.halo.rotation.z = (time || 0) * 8.5;
      this.halo.position.y = 0.75 + f * 0.55;
    } else {
      const pulse = 0.88 + Math.sin((time || 0) * 5.2) * 0.10;
      this.ground.scale.setScalar(pulse);
      this.ground2.scale.setScalar(pulse * (1.12 + Math.sin((time || 0) * 3.4) * 0.06));
      this.halo.scale.setScalar(pulse * 1.02);
      this.ground.material.opacity = 0.62;
      this.ground2.material.opacity = 0.42;
      this.halo.material.opacity = 0.58;
      this.halo.rotation.z = (time || 0) * 3.4;
      this.halo.position.y = 1.02;
    }
  }

  hide() {
    this.group.visible = false;
    this.mode = null;
  }
}
