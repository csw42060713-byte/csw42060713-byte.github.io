/* ============================================================
 * viewer.js — 코트 스매시 고퀄 3D 라켓 360° 뷰어 (v1.28.52)
 *   · 상자에서 라켓 스킨을 새로 뽑았거나 가방에서 라켓을 눌렀을 때 엽니다.
 *   · 경기장(#scene)은 잠시 숨기고, 단일 3D 라켓 하나에만 조명·환경 반사(PBR/env)·
 *     거트 질감·그립 텍스처를 몰아 360° 드래그 회전·확대 감상합니다.
 *   · 이 모듈은 뷰어가 열려 있는 동안에만 rAF 를 돌립니다 — 경기 중에는 프레임 영향 0.
 * ============================================================ */
import * as THREE from 'three';
import { buildRacketModel } from './racket.js?v=1.28.53';
import { RARITY, BODIES, SLOTS, partName, partColor, partColor2, partRow } from './config.js?v=1.28.53';

const RARITY_LABEL = { c: '일반', r: '레어', e: '에픽', l: '레전드' };

/* 스튜디오 환경맵 — 어두운 네이비/코트 그린 그라데이션 + 소프트박스 3개(흰·라임·블루)를
 * 적도 원통(equirect) 텍스처로 그려 PMREM 으로 굽습니다. 금속 프레임에 반사광이 살아납니다. */
function makeStudioEquirect() {
  const w = 1024, h = 512;
  const cv = document.createElement('canvas');
  cv.width = w; cv.height = h;
  const g = cv.getContext('2d');
  const bg = g.createLinearGradient(0, 0, 0, h);
  bg.addColorStop(0, '#0a1728');
  bg.addColorStop(0.45, '#0c2a2a');
  bg.addColorStop(0.62, '#123a30');
  bg.addColorStop(1, '#050d10');
  g.fillStyle = bg; g.fillRect(0, 0, w, h);
  // 위쪽 천장 조명 띠
  const ceil = g.createLinearGradient(0, 0, 0, h * 0.2);
  ceil.addColorStop(0, 'rgba(190,225,255,0.42)');
  ceil.addColorStop(1, 'rgba(190,225,255,0)');
  g.fillStyle = ceil; g.fillRect(0, 0, w, h * 0.2);
  // 소프트박스(세로 기둥 모양) — 흰 키 / 라임 림 / 하늘 림
  const bar = (x, bw, col, a) => {
    const gr = g.createLinearGradient(x - bw, 0, x + bw, 0);
    gr.addColorStop(0, 'rgba(0,0,0,0)');
    gr.addColorStop(0.5, col.replace('ALPHA', String(a)));
    gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr;
    g.fillRect(x - bw, h * 0.16, bw * 2, h * 0.5);
  };
  bar(w * 0.22, 70, 'rgba(255,255,255,ALPHA)', 0.95);
  bar(w * 0.5, 52, 'rgba(214,255,110,ALPHA)', 0.72);
  bar(w * 0.78, 60, 'rgba(120,205,255,ALPHA)', 0.8);
  // 바닥 반사(초록 코트빛)
  const fl = g.createLinearGradient(0, h * 0.62, 0, h);
  fl.addColorStop(0, 'rgba(0,0,0,0)');
  fl.addColorStop(0.5, 'rgba(40,120,90,0.32)');
  fl.addColorStop(1, 'rgba(6,14,16,0.9)');
  g.fillStyle = fl; g.fillRect(0, h * 0.62, w, h * 0.38);
  const tex = new THREE.CanvasTexture(cv);
  tex.mapping = THREE.EquirectangularReflectionMapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export class RacketViewer {
  constructor(opts) {
    opts = opts || {};
    this.cb = opts;
    this.open = false;
    this.spin = true;
    this.yaw = 0; this.pitch = 0; this.zoom = 1;
    this._vel = 0;
    this._raf = 0;
    this._last = 0;
    this._info = null;
    this._ptrs = new Map();
    this._pinch = 0;
    this._build();
  }

  _build() {
    const root = document.createElement('div');
    root.id = 'racket-viewer';
    root.className = 'overlay rv-overlay hidden';
    root.setAttribute('aria-hidden', 'true');
    root.innerHTML =
      '<div class="rv-bg" aria-hidden="true"></div>' +
      '<canvas id="rv-canvas" aria-label="3D 라켓 360도 뷰어"></canvas>' +
      '<div class="rv-top">' +
        '<div class="rv-title"><span class="rv-rarity" id="rv-rarity">레어</span><b id="rv-name">라켓</b><span class="rv-emoji" id="rv-emoji"></span></div>' +
        '<button class="rv-close" id="rv-close" aria-label="뷰어 닫기">✕</button>' +
      '</div>' +
      '<p class="rv-desc" id="rv-desc"></p>' +
      '<div class="rv-parts" id="rv-parts"></div>' +
      '<div class="rv-hint" id="rv-hint">드래그로 360° 회전 · 손가락 벌리기(휠)로 확대</div>' +
      '<div class="rv-actions">' +
        '<button class="rv-btn" id="rv-spin" aria-pressed="true">⟳ 자동 회전</button>' +
        '<button class="rv-btn" id="rv-reset">↺ 시점 초기화</button>' +
        '<button class="rv-btn rv-equip hidden" id="rv-equip">장착하기</button>' +
      '</div>';
    document.body.appendChild(root);
    this.root = root;
    this.canvas = root.querySelector('#rv-canvas');
    root.querySelector('#rv-close').addEventListener('click', () => this.close());
    root.querySelector('#rv-spin').addEventListener('click', () => { this.spin = !this.spin; this._syncSpin(); });
    root.querySelector('#rv-reset').addEventListener('click', () => { this.yaw = 0; this.pitch = 0; this.zoom = 1; this._vel = 0; });
    root.querySelector('#rv-equip').addEventListener('click', () => this._equip());
    root.addEventListener('click', (e) => { if (e.target === root || e.target.classList.contains('rv-bg')) this.close(); });
    this._bindPointer();
  }

  _bindPointer() {
    const cv = this.canvas;
    cv.addEventListener('pointerdown', (e) => {
      try { cv.setPointerCapture(e.pointerId); } catch (err) { /* 무시 */ }
      this._ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY });
      this._vel = 0;
      if (this._ptrs.size === 2) this._pinch = this._pinchDist();
    });
    cv.addEventListener('pointermove', (e) => {
      const p = this._ptrs.get(e.pointerId);
      if (!p) return;
      const dx = e.clientX - p.x, dy = e.clientY - p.y;
      p.x = e.clientX; p.y = e.clientY;
      if (this._ptrs.size === 1) {
        this.yaw += dx * 0.011;
        this.pitch = Math.max(-0.9, Math.min(0.9, this.pitch + dy * 0.008));
        this._vel = dx * 0.011;
      } else if (this._ptrs.size === 2) {
        const d = this._pinchDist();
        if (this._pinch > 0 && d > 0) this.zoom = Math.max(0.72, Math.min(1.9, this.zoom * (d / this._pinch)));
        this._pinch = d;
      }
    });
    const up = (e) => { this._ptrs.delete(e.pointerId); if (this._ptrs.size < 2) this._pinch = 0; };
    cv.addEventListener('pointerup', up);
    cv.addEventListener('pointercancel', up);
    cv.addEventListener('wheel', (e) => {
      e.preventDefault();
      this.zoom = Math.max(0.72, Math.min(1.9, this.zoom * (e.deltaY > 0 ? 0.92 : 1.08)));
    }, { passive: false });
    cv.addEventListener('dblclick', () => { this.yaw = 0; this.pitch = 0; this.zoom = 1; });
  }
  _pinchDist() {
    const a = [...this._ptrs.values()];
    if (a.length < 2) return 0;
    return Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y);
  }

  _initGL() {
    if (this.renderer) return;
    const renderer = new THREE.WebGLRenderer({ canvas: this.canvas, antialias: true, alpha: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.18;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer = renderer;
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(30, 1, 0.05, 20);
    this.camera.position.set(0, 0.0, 1.92);
    this.camera.lookAt(0, -0.01, 0);
    // ---- 조명: 키 + 좌우 림 + 헤드 스포트 + 위쪽 필 ----
    this.scene.add(new THREE.HemisphereLight(0xdff1ff, 0x08140f, 0.75));
    const key = new THREE.DirectionalLight(0xffffff, 2.6); key.position.set(1.2, 1.5, 1.8); this.scene.add(key);
    const rimL = new THREE.DirectionalLight(0xc6f24e, 2.0); rimL.position.set(-1.5, 0.7, -1.3); this.scene.add(rimL);
    const rimR = new THREE.DirectionalLight(0x6fc8ff, 1.8); rimR.position.set(1.6, -0.1, -1.1); this.scene.add(rimR);
    const top = new THREE.PointLight(0xffffff, 2.2, 6); top.position.set(0, 1.0, 0.9); this.scene.add(top);
    // ---- 환경 반사(PBR) — 스튜디오 equirect → PMREM ----
    try {
      const eq = makeStudioEquirect();
      const pmrem = new THREE.PMREMGenerator(renderer);
      this._env = pmrem.fromEquirectangular(eq).texture;
      this.scene.environment = this._env;
      eq.dispose(); pmrem.dispose();
    } catch (e) { this._env = null; }
    // ---- 무대: 받침 링 + 바닥 글로우 ----
    this.pivot = new THREE.Group();
    this.scene.add(this.pivot);
    const ringMat = new THREE.MeshBasicMaterial({ color: 0xc6f24e, transparent: true, opacity: 0.28, depthWrite: false, side: THREE.DoubleSide });
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.17, 0.19, 64), ringMat);
    ring.rotation.x = -Math.PI / 2; ring.position.y = -0.36;
    this.scene.add(ring);
    const glowCv = document.createElement('canvas'); glowCv.width = 128; glowCv.height = 128;
    const gg = glowCv.getContext('2d');
    const rg = gg.createRadialGradient(64, 64, 4, 64, 64, 64);
    rg.addColorStop(0, 'rgba(198,242,78,0.5)'); rg.addColorStop(0.5, 'rgba(60,180,140,0.2)'); rg.addColorStop(1, 'rgba(0,0,0,0)');
    gg.fillStyle = rg; gg.fillRect(0, 0, 128, 128);
    const glowTex = new THREE.CanvasTexture(glowCv);
    const glow = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.9), new THREE.MeshBasicMaterial({ map: glowTex, transparent: true, opacity: 0.7, depthWrite: false, blending: THREE.AdditiveBlending }));
    glow.rotation.x = -Math.PI / 2; glow.position.y = -0.362;
    this.scene.add(glow);
    this._ring = ring; this._glow = glow;
  }

  _clearModel() {
    if (!this.model) return;
    this.pivot.remove(this.model.group);
    this.model.group.traverse((o) => {
      if (o.isMesh) {
        if (o.geometry) o.geometry.dispose();
        const mats = Array.isArray(o.material) ? o.material : [o.material];
        mats.forEach((m) => {
          if (!m) return;
          ['map', 'emissiveMap', 'alphaMap'].forEach((k) => { if (m[k] && m[k].dispose && m[k].isTexture) m[k].dispose(); });
          m.dispose();
        });
      }
    });
    this.model = null;
  }

  /** 뷰어 열기 — info: { name, rarity, emoji, desc, skinId, owned, equipped, partsHint, cfg } */
  openWith(info) {
    this._initGL();
    this._clearModel();
    const cfg = Object.assign({ body: 'power77', frame: 'matte', string: 'lime', grip: 'black', stencil: 'none', charm: 'none', effect: 'none', initial: '' }, info.cfg || {});
    const model = buildRacketModel(cfg);
    model.group.traverse((o) => {
      if (!o.isMesh || !o.material) return;
      const mats = Array.isArray(o.material) ? o.material : [o.material];
      mats.forEach((m) => { if (m && m.isMeshStandardMaterial) { m.envMapIntensity = Math.max(m.envMapIntensity || 1, 1.25); m.needsUpdate = true; } });
    });
    /* 라켓 중심을 원점에 — 그립 끝(0) ~ 헤드 끝(0.676) */
    model.group.position.set(0, -0.338, 0);
    const holder = new THREE.Group();
    holder.add(model.group);
    this.pivot.add(holder);
    this.model = model;
    this._info = info;
    const rk = this._info.rarity || 'c';
    const rarityCol = (RARITY[rk] || {}).color || '#9aa6b0';
    this.root.style.setProperty('--rv-r', rarityCol);
    this.root.style.setProperty('--rv-c', info.color || rarityCol);
    this.root.style.setProperty('--rv-c2', info.color2 || rarityCol);
    this.root.querySelector('#rv-rarity').textContent = RARITY_LABEL[rk] || '일반';
    this.root.querySelector('#rv-name').textContent = info.name || '내 라켓';
    this.root.querySelector('#rv-emoji').textContent = info.emoji || '';
    this.root.querySelector('#rv-desc').textContent = info.desc || '';
    /* 구성 파츠 칩 */
    const parts = this.root.querySelector('#rv-parts');
    parts.innerHTML = '';
    const chips = [];
    const bodyName = (BODIES[cfg.body] || {}).name || '';
    if (bodyName) chips.push(['바디', bodyName]);
    SLOTS.forEach((slot) => {
      const id = cfg[slot];
      if (!id || id === 'none') return;
      const nm = partName(slot, id);
      if (nm) chips.push([{ frame: '프레임', string: '거트', grip: '그립', stencil: '스텐실', charm: '참', effect: '효과' }[slot] || slot, nm]);
    });
    chips.forEach(([k, v]) => {
      const c = document.createElement('span');
      c.className = 'rv-chip';
      c.innerHTML = '<em>' + k + '</em><b>' + v + '</b>';
      parts.appendChild(c);
    });
    const eq = this.root.querySelector('#rv-equip');
    const showEquip = !!info.skinId && !!this.cb.onEquip && info.owned && !info.equipped;
    eq.classList.toggle('hidden', !showEquip);
    eq.textContent = '장착하기';
    this.root.querySelector('#rv-hint').textContent = info.owned
      ? '드래그로 360° 회전 · 손가락 벌리기(휠)로 확대'
      : '🔒 아직 없는 스킨 — 상자에서 획득하면 장착할 수 있어요 · 드래그로 360° 회전';
    this.root.classList.toggle('locked', !info.owned);
    this.root.classList.remove('hidden');
    this.root.setAttribute('aria-hidden', 'false');
    document.getElementById('app').classList.add('viewer-on');
    if (!this.open) {
      this.open = true;
      this.yaw = (info.yaw != null ? info.yaw : -0.35); this.pitch = 0.06; this.zoom = 1; this._vel = 0;
      this.spin = info.spin !== false;
      this._syncSpin();
      this._resize();
      this._last = performance.now();
      const loop = (now) => {
        if (!this.open) return;
        this._raf = requestAnimationFrame(loop);
        this._frame(now);
      };
      this._raf = requestAnimationFrame(loop);
    } else this._syncSpin();
    return this.state();
  }

  _syncSpin() {
    const b = this.root.querySelector('#rv-spin');
    b.classList.toggle('on', this.spin);
    b.setAttribute('aria-pressed', this.spin ? 'true' : 'false');
  }

  _resize() {
    if (!this.renderer) return;
    const w = this.root.clientWidth || window.innerWidth;
    const h = this.root.clientHeight || window.innerHeight;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.renderer.setPixelRatio(dpr);
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / Math.max(1, h);
    this.camera.updateProjectionMatrix();
  }

  _frame(now) {
    const dt = Math.min(0.05, Math.max(0, (now - this._last) / 1000));
    this._last = now;
    if (this._ptrs.size === 0) {
      if (Math.abs(this._vel) > 0.0002) { this.yaw += this._vel; this._vel *= Math.pow(0.02, dt); }
      else if (this.spin) this.yaw += dt * 0.55;
    }
    this.pivot.rotation.y = this.yaw;
    this.pivot.rotation.x = this.pitch;
    this.pivot.scale.setScalar(this.zoom);
    if (this._ring) this._ring.rotation.z += dt * 0.4;
    this.renderer.render(this.scene, this.camera);
  }

  /** 한 프레임 즉시 렌더(검증·캡처용) */
  renderOnce() {
    if (!this.renderer || !this.open) return false;
    this._resize();
    this.pivot.rotation.y = this.yaw;
    this.pivot.rotation.x = this.pitch;
    this.pivot.scale.setScalar(this.zoom);
    this.renderer.render(this.scene, this.camera);
    return true;
  }

  setView(yaw, pitch, zoom) {
    if (yaw != null) this.yaw = yaw;
    if (pitch != null) this.pitch = pitch;
    if (zoom != null) this.zoom = Math.max(0.72, Math.min(1.9, zoom));
    this.renderOnce();
  }

  close() {
    if (!this.open) return false;
    this.open = false;
    if (this._raf) { cancelAnimationFrame(this._raf); this._raf = 0; }
    this.root.classList.add('hidden');
    this.root.setAttribute('aria-hidden', 'true');
    document.getElementById('app').classList.remove('viewer-on');
    this._clearModel();
    if (this.renderer) this.renderer.clear();
    if (this.cb.onClose) { try { this.cb.onClose(); } catch (e) { /* 무시 */ } }
    return true;
  }

  _equip() {
    if (!this._info || !this._info.skinId || !this.cb.onEquip) return;
    if (!this._info.owned) return;
    this.cb.onEquip(this._info.skinId);
    this._info.equipped = true;
    this.root.querySelector('#rv-equip').classList.add('hidden');
  }

  /** 검증용 상태 */
  state() {
    let meshes = 0, tris = 0;
    if (this.model && this.model.group) {
      this.model.group.traverse((o) => {
        if (o.isMesh && o.geometry) {
          meshes++;
          const g = o.geometry;
          tris += g.index ? g.index.count / 3 : ((g.attributes.position && g.attributes.position.count) || 0) / 3;
        }
      });
    }
    let calls = 0;
    try { calls = this.renderer ? this.renderer.info.render.calls : 0; } catch (e) { /* 무시 */ }
    return {
      open: this.open, name: this._info ? this._info.name : null, skinId: this._info ? this._info.skinId || null : null,
      rarity: this._info ? this._info.rarity : null, owned: this._info ? !!this._info.owned : null,
      equipped: this._info ? !!this._info.equipped : null,
      yaw: +this.yaw.toFixed(3), pitch: +this.pitch.toFixed(3), zoom: +this.zoom.toFixed(3), spin: this.spin,
      meshes, tris: Math.round(tris), calls, hasEnv: !!this._env,
      canvas: { w: this.canvas.width, h: this.canvas.height },
      appViewerOn: document.getElementById('app').classList.contains('viewer-on'),
      sceneHidden: (() => { const c = document.getElementById('scene'); return c ? getComputedStyle(c).visibility === 'hidden' : null; })(),
    };
  }
}
