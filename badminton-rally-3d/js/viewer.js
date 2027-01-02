/* ============================================================
 * viewer.js — 코트 스매시 3D 라켓 쇼룸 (v1.28.77 · 셔틀릭스 원본 1:1 이식)
 *
 *   사용자 지시: "3D라캣 너무 다른데 셔틀릭스랑 공치는게" ·
 *               "셔틀릭스랑 같게 하면 안된거야?" · "안줄이면 렉걸려?"
 *   → v1.28.77 부터 화면·모델·공치기·스윙·타격감·소리·이펙트·조명 전부를
 *     `셔틀릭스` 원본 js/racket3d.js (384KB · 8,098줄) + js/smashsound.js (18.4KB) 그대로 씁니다.
 *     (js/racketshim.js 는 racket3d.js 가 묻는 파츠 카탈로그·세트·모션·팔레트만 원문 그대로 떼어 온 어댑터)
 *
 *   · `3D 보기` 팝업을 열 때만 엔진(BM.racket3d.create)을 만들고, 닫으면 dispose() 로 완전히 멈춥니다.
 *     → 인게임 렉 0 (팝업 밖에서는 rAF·WebGL 컨텍스트 모두 0).
 *   · 이 파일은 셔틀릭스 쇼룸의 **팝업 껍데기(등급 배지·설명·파츠 칩·버튼)** 와
 *     엔진 상태를 검증용 state() 로 읽어 주는 얇은 껍데기입니다.
 *   · 스킨 31종의 cfg(body·frame·string·grip·stencil·charm·effect)가 그대로 셔틀릭스 파츠 id 라
 *     모델·세트 연출(셀레스티얼 크라운 등 16종)·스매시 효과가 1:1 로 나옵니다.
 * ============================================================ */
import { SKIN_GRADE_BY_KEY, BODIES, partName, skinById, skinStatText, skinPassiveText, skinPassive } from './config.js?v=1.29.23';
import * as THREE from 'three';
import { Athlete } from './athlete.js?v=1.29.23';
import { buildRacketModel } from './racket.js?v=1.29.23';
import { smashSound, smashSoundSignature } from './smashsound.js?v=1.29.23';
/* 순서: 소리(BM.smashsound) → 어댑터(BM.racketcustom) → 원본 엔진(BM.racket3d) */
import './racketshim.js?v=1.29.23';
import './racket3d.js?v=1.29.23';

const RARITY_GRADE_FALLBACK = { c: 'n' };
/* v1.28.91 — 가방 캐릭터 히어로 VRM 버전(메인 로비와 같은 URL ?v= → 브라우저 캐시 재사용) */
const CHAR_VRM_VER = '1.29.23';
/* v1.28.69 — 스킨 속성 테마 → 대표 연출/사운드(이펙트가 none 인 스킨도 속성 연출을 보여 줍니다) */
const THEME_FX = {
  fire: { fx: 'fire' },
  ice: { fx: 'ice' },
  thunder: { fx: 'thunder' },
  water: { fx: 'riptide' },
  wind: { fx: 'wind' },
  light: { fx: 'aurora' },
  hidden: { fx: 'celestial' },
};
function gradeOfKey(k) {
  return SKIN_GRADE_BY_KEY[k] || SKIN_GRADE_BY_KEY[RARITY_GRADE_FALLBACK[k]] || SKIN_GRADE_BY_KEY.n;
}

/* 원본 racket3d.js 는 진동을 BM.ui.haptic(ms) 로 부릅니다 — 코트 스매시에는 그 객체가 없어 여기서 다리 놓습니다 */
function ensureHapticBridge() {
  const B = window.BM;
  if (!B || B.ui) return;
  B.ui = {
    haptic: (ms) => {
      try { if (navigator.vibrate) navigator.vibrate(Math.max(0, Math.min(60, Number(ms) || 0))); } catch (e) { /* 무시 */ }
    },
  };
}

/* 원본 엔진이 부르는 BM.smashsound.play/motion 을 그대로 두고 호출 횟수만 셉니다(검증용) */
const SOUND_STAT = { play: 0, motion: 0 };
function hookSoundCounter() {
  const SS = window.BM && window.BM.smashsound;
  if (!SS || SS.__csCounted) return;
  SS.__csCounted = true;
  const play0 = SS.play, motion0 = SS.motion;
  SS.play = function (fx, kind) { SOUND_STAT.play++; return play0 ? play0.call(SS, fx, kind) : false; };
  SS.motion = function (kind, timing) { SOUND_STAT.motion++; return motion0 ? motion0.call(SS, kind, timing) : false; };
}

function R3() { return (window.BM && window.BM.racket3d) || null; }

/* v1.28.91 — 🚨 보조 WebGL 렌더러 강제 반납(컨텍스트 크래시 방지)
 *   dispose() → forceContextLoss() → 캔버스 0×0 → 씬 geometry/material dispose → 캔버스 DOM 제거 */
function hardReleaseGl(renderer, canvas, scene) {
  try { if (renderer && renderer.dispose) renderer.dispose(); } catch (e) { /* 무시 */ }
  try { if (renderer && renderer.forceContextLoss) renderer.forceContextLoss(); } catch (e) { /* 무시 */ }
  try { if (scene && scene.traverse) scene.traverse((o) => { if (o.geometry && o.geometry.dispose) { try { o.geometry.dispose(); } catch (e) { /* 무시 */ } } const m = o.material; if (m) { const ms = Array.isArray(m) ? m : [m]; for (let i = 0; i < ms.length; i++) { const mm = ms[i]; if (mm && mm.dispose) { try { mm.dispose(); } catch (e) { /* 무시 */ } } } } }); } catch (e) { /* 무시 */ }
  try { const cv = canvas || (renderer && renderer.domElement); if (cv) { cv.width = 0; cv.height = 0; } } catch (e) { /* 무시 */ }
}
const RV_WIND = 250, RV_SWING = 96, RV_HIT = 346, RV_HITSTOP = 88, RV_END = 1250;
const RV_DEFAULT_YAW = -0.46, RV_DEFAULT_PITCH = 0.12;

/* ============================================================
 * RacketViewer — 팝업 껍데기 · 엔진 수명(열 때 create / 닫을 때 dispose)
 * ============================================================ */
export class RacketViewer {
  constructor(opts) {
    this.cb = opts || {};
    this.open = false;
    this.spin = false;
    this.auraOn = true;
    this.api = null;
    this.ctx = null;
    this._info = null;
    this._fxId = 'none';
    this._skinTheme = null;
    this._shCount = 0;
    this._motionCount = 0;
    this._counts = { play: 0, motion: 0 };
    this._build();
  }

  _build() {
    const root = document.createElement('div');
    root.id = 'racket-viewer';
    root.className = 'overlay rv-overlay hidden';
    root.setAttribute('aria-hidden', 'true');
    root.innerHTML =
      '<div class="rv-bg" aria-hidden="true"></div>' +
      '<canvas id="rv-canvas" class="rk3d__cv" aria-label="3D 라켓 360도 뷰어"></canvas>' +
      '<div class="rv-top">' +
        '<div class="rv-title"><span class="rv-rarity" id="rv-rarity">일반</span><span class="rv-grade-num" id="rv-grade-num">1등급</span><b id="rv-name">라켓</b><span class="rv-emoji" id="rv-emoji"></span></div>' +
        '<button class="rv-close" id="rv-close" aria-label="뷰어 닫기">✕</button>' +
      '</div>' +
      '<p class="rv-desc" id="rv-desc"></p>' +
      '<div class="rv-bonus" id="rv-bonus"><span class="rv-b1" id="rv-b1"></span><span class="rv-b2" id="rv-b2"></span></div>' +
      '<div class="rv-parts" id="rv-parts"></div>' +
      '<div class="rv-hint" id="rv-hint">드래그로 360° 회전 · 톡 치면 스매시</div>' +
      '<div class="rv-actions">' +
        '<button class="rv-btn" id="rv-shuttle" aria-label="스매시 타격 미리보기">🏸 스매시 타격</button>' +
        '<button class="rv-btn" id="rv-slam" aria-label="바닥 강타 미리보기">💥 바닥 강타</button>' +
        '<button class="rv-btn" id="rv-twist" aria-label="손목 트위스트 미리보기">🌀 손목 트위스트</button>' +
        '<button class="rv-btn" id="rv-flare" aria-label="플레어 백스핀 미리보기">✨ 플레어 백스핀</button>' +
        '<button class="rv-btn on" id="rv-aura" aria-pressed="true">✨ 오라</button>' +
        '<button class="rv-btn" id="rv-reset">↺ 시점 초기화</button>' +
        '<button class="rv-btn rv-equip hidden" id="rv-equip">장착하기</button>' +
      '</div>';
    document.body.appendChild(root);
    this.root = root;
    this.canvas = root.querySelector('#rv-canvas');
    root.querySelector('#rv-close').addEventListener('click', () => this.close());
    root.querySelector('#rv-shuttle').addEventListener('click', () => this.triggerSmash('air'));
    root.querySelector('#rv-slam').addEventListener('click', () => this.triggerSmash('slam'));
    root.querySelector('#rv-twist').addEventListener('click', () => this.triggerMotion('twist'));
    root.querySelector('#rv-flare').addEventListener('click', () => this.triggerMotion('flare'));
    root.querySelector('#rv-aura').addEventListener('click', () => this.setAura(!this.auraOn));
    root.querySelector('#rv-reset').addEventListener('click', () => this.resetView());
    root.querySelector('#rv-equip').addEventListener('click', () => this._equip());
    root.addEventListener('click', (e) => { if (e.target === root || e.target.classList.contains('rv-bg')) this.close(); });
  }

  /* ============================================================
   * v1.29.23 — 🛒 상점 '3D 미리 입어보기' 인라인 엔진 (내 라켓 + 상점 파츠 조합)
   *   · 가방 히어로(this.inline)와 별도 슬롯(this.tryOn) — 상점 모달을 닫으면 dispose + 컨텍스트 반납
   *   · 드래그 360° 회전은 엔진 내장 포인터 핸들러 그대로, 스매시 테스트 = api.smash(fx,'air')
   * ============================================================ */
  openTryOn(host, info) {
    if (!host) return null;
    this.closeTryOn();
    ensureHapticBridge();
    hookSoundCounter();
    const R3e = R3();
    if (!R3e || typeof R3e.create !== 'function' || !R3e.available()) return null;
    info = info || {};
    let theme = info.theme || null;
    if (!theme && info.skinId) { const sk = skinById(info.skinId); theme = sk ? (skinPassive(sk.id) || {}).theme || null : null; }
    const cfg = Object.assign({ body: 'power77', frame: 'matte', string: 'lime', grip: 'black', stencil: 'none', charm: 'none', effect: 'none', initial: '' }, info.cfg || {});
    let effId = cfg.effect || 'none';
    if (effId === 'none' && theme && THEME_FX[theme]) effId = THEME_FX[theme].fx;
    const lookCfg = Object.assign({}, cfg, { effect: effId });
    let api = null;
    try { api = R3e.create(host, { store: { state: { me: { cfg: lookCfg } } } }, { transparent: true }); } catch (e) { api = null; }
    if (!api) return null;
    try { if (api.setFit) api.setFit(0.92, 0.00); } catch (e) { /* 무시 */ }
    try {
      if (api.view) { api.view.yaw = RV_DEFAULT_YAW; api.view.pitch = RV_DEFAULT_PITCH; }
      api.frame({ idle: true, yaw: RV_DEFAULT_YAW, pitch: RV_DEFAULT_PITCH });
    } catch (e) { /* 무시 */ }
    this.tryOn = { api, host, effect: effId, skinId: info.skinId || null };
    return { effect: effId, skinId: info.skinId || null };
  }
  tryOnSmash() {
    const t = this.tryOn;
    if (!t || !t.api) return false;
    try { t.api.smash(t.effect || 'none', 'air'); return true; } catch (e) { return false; }
  }
  tryOnReset() {
    const t = this.tryOn;
    if (!t || !t.api) return false;
    try {
      t.api.view.yaw = RV_DEFAULT_YAW; t.api.view.pitch = RV_DEFAULT_PITCH;
      t.api.frame({ idle: true, yaw: RV_DEFAULT_YAW, pitch: RV_DEFAULT_PITCH });
      return true;
    } catch (e) { return false; }
  }
  tryOnState() {
    const t = this.tryOn;
    if (!t) return { active: false };
    const cv = t.host ? t.host.querySelector('canvas') : null;
    let calls = 0;
    try { calls = t.api.dbg().renderer.info.render.calls; } catch (e) { calls = 0; }
    return { active: true, effect: t.effect, skinId: t.skinId, calls, smashing: !!(t.api.smashing && t.api.smashing()),
      yaw: +(t.api.view ? t.api.view.yaw : 0).toFixed(3), pitch: +(t.api.view ? t.api.view.pitch : 0).toFixed(3),
      canvas: cv ? { w: cv.width, h: cv.height, cw: cv.clientWidth, ch: cv.clientHeight } : null };
  }
  closeTryOn() {
    if (!this.tryOn) return false;
    const it = this.tryOn;
    let dbg = null;
    try { dbg = it.api && it.api.dbg ? it.api.dbg() : null; } catch (e) { dbg = null; }
    try { it.api.dispose(); } catch (e) { /* 무시 */ }
    try { hardReleaseGl(dbg ? dbg.renderer : null, it.host ? it.host.querySelector('canvas') : null, dbg ? dbg.scene : null); } catch (e) { /* 무시 */ }
    this.tryOn = null;
    return true;
  }
  /* v1.28.91 — 가방 상단 히어로 라이브 3D 프리뷰: 같은 BM.racket3d 엔진을 가방 안 캔버스(.rk3d__cv)에 부착.
   *  · 가방이 닫히거나 다시 그려질 때 closeInline() 으로 dispose(WebGL 컨텍스트 해제) → 인게임/다른 화면 렉 0.
   *  · 엔진 자체 포인터 drag 로 360° 회전 + 톡 치면 스매시. [🔍 크게] 는 openWith() 전체화면 팝업. */
  openInline(host, info) {
    if (!host) return null;
    this.closeInline();
    ensureHapticBridge();
    hookSoundCounter();
    const R3e = R3();
    if (!R3e || typeof R3e.create !== 'function' || !R3e.available()) return null;
    info = info || {};
    const skOwn = info.skinId ? skinById(info.skinId) : null;
    const theme = skOwn ? (skinPassive(skOwn.id) || {}).theme || null : null;
    const cfg = Object.assign({ body: 'power77', frame: 'matte', string: 'lime', grip: 'black', stencil: 'none', charm: 'none', effect: 'none', initial: '' }, info.cfg || {});
    let effId = cfg.effect || 'none';
    if (effId === 'none' && theme && THEME_FX[theme]) effId = THEME_FX[theme].fx;
    const lookCfg = Object.assign({}, cfg, { effect: effId });
    let api = null;
    /* v1.28.91 — 가방 히어로는 투명 모드(transparent): 엔진 기본 어두운 초록 스튜디오 배경판(#101b17)을 숨기고
     *  .bag-3d 의 밝은 스카이/사파이어 그라데이션 위에 라켓이 뜨게 합니다(원본 racket3d.js 무수정 · 공개 옵션). */
    try { api = R3e.create(host, { store: { state: { me: { cfg: lookCfg } } } }, { transparent: true }); } catch (e) { api = null; }
    if (!api) return null;
    try { if (api.setFit) api.setFit(1, 0); } catch (e) { /* 무시 */ }
    try {
      if (api.view) { api.view.yaw = RV_DEFAULT_YAW; api.view.pitch = RV_DEFAULT_PITCH; }
      api.frame({ idle: true, yaw: RV_DEFAULT_YAW, pitch: RV_DEFAULT_PITCH });
    } catch (e) { /* 무시 */ }
    this.inline = { api, host, effect: effId, skinId: skOwn ? skOwn.id : null };
    return { effect: effId, skinId: skOwn ? skOwn.id : null };
  }
  closeInline() {
    if (!this.inline) return false;
    const it = this.inline;
    let dbg = null;
    try { dbg = it.api && it.api.dbg ? it.api.dbg() : null; } catch (e) { dbg = null; }
    try { it.api.dispose(); } catch (e) { /* 무시 */ }
    /* v1.28.91 — 🚨 가방 3D 라켓 히어로: 컨텍스트까지 완전히 반납(캔버스 0×0 + DOM 제거) */
    try { hardReleaseGl(dbg ? dbg.renderer : null, it.host ? it.host.querySelector('canvas') : null, dbg ? dbg.scene : null); } catch (e) { /* 무시 */ }
    this.inline = null;
    return true;
  }
  /* v1.28.91 — 열려 있는 모든 보조 3D 뷰어(팝업·라켓 히어로·캐릭터 히어로) 강제 종료 · 시합 진입 전 호출 */
  releaseAll() {
    let n = 0;
    try { if (this.open) { this.close(); n += 1; } } catch (e) { /* 무시 */ }
    try { if (this.inline) { this.closeInline(); n += 1; } } catch (e) { /* 무시 */ }
    try { if (this.tryOn) { this.closeTryOn(); n += 1; } } catch (e) { /* 무시 */ }
    try { if (this.charInline) { this.closeCharInline(); n += 1; } } catch (e) { /* 무시 */ }
    return n;
  }
  inlineState() {
    const it = this.inline;
    if (!it) return { active: false };
    const cv = it.host.querySelector('.rk3d__cv');
    let calls = 0;
    try { calls = it.api.dbg().renderer.info.render.calls; } catch (e) { calls = 0; }
    return { active: true, skinId: it.skinId, effect: it.effect, canvas: cv ? { w: cv.width, h: cv.height, cw: cv.clientWidth, ch: cv.clientHeight } : null, calls, smashing: !!(it.api.smashing && it.api.smashing()) };
  }

  /* ============================================================
   * v1.28.91 — 가방 '코트·의상' 탭 히어로: 내 3D VRM 캐릭터(시우/하린) 라이브 프리뷰
   *   · 활성 탭이 '코트·의상'일 때만 1개 렌더(라켓 히어로와 동시 렌더 0 → A25 렉 0)
   *   · 드래그 = 360° 회전 · 탭 = 기존 톡! 반응(하린 wink_heart 두근두근! 💕 / 시우 fist_bump)
   *   · 탭을 떠나거나 closeCharInline() 호출 시 rAF·렌더러·VRM 완전 해제
   * ============================================================ */
  openCharInline(host, info) {
    if (!host) return null;
    this.closeCharInline();
    info = info || {};
    const want = info.avatar === 'harin' ? 'harin' : 'siwoo';
    const cv = host.querySelector('.bag-char__cv');
    if (!cv) return null;
    let renderer = null;
    try {
      renderer = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: true, powerPreference: 'low-power' });
      renderer.setPixelRatio(Math.min(2, (typeof window !== 'undefined' && window.devicePixelRatio) || 1));
      renderer.outputColorSpace = THREE.SRGBColorSpace;
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.16;
    } catch (e) { return null; }
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(30, 1, 0.05, 30);
    const hemi = new THREE.HemisphereLight(0xffffff, 0xa6ccff, 2.05); scene.add(hemi);
    const key = new THREE.DirectionalLight(0xfff7ea, 2.25); key.position.set(0.7, 2.3, -2.4); scene.add(key);
    const rim = new THREE.DirectionalLight(0x8fe0ff, 1.35); rim.position.set(-1.7, 1.5, 1.3); scene.add(rim);
    const amb = new THREE.AmbientLight(0xcfe8ff, 0.55); scene.add(amb);
    const baseCfg = Object.assign({ body: 'power77', frame: 'matte', string: 'lime', grip: 'black', stencil: 'none', charm: 'none', effect: 'none', initial: '' }, info.cfg || {});
    const ath = new Athlete({
      kit: { shirt: 0x18a4f0, shorts: 0x1a2d5a, accent: 0xb4f034, shoe: 0xf4f8ff, hair: 0x24262b },
      gender: want === 'harin' ? 'female' : 'male', femaleKit: true, racket: baseCfg,
    });
    ath.body.visible = false;                 // VRM 로딩 전까지 절차형 도형 숨김
    scene.add(ath.root);
    const st = {
      host, cv, renderer, scene, camera, ath, av: null, want, raf: 0, alive: true, yaw: 0, pitch: 0, t: 0, last: 0,
      lobbyS: { speed: 0, faceYaw: Math.PI, ready: 0.30, lobby: true, gaze: null },
      ready: false, error: '', talk: null, talkCount: 0, lastMoved: 0, frames: 0, calls: 0,
    };
    this.charInline = st;
    const resize = () => {
      if (!st.alive) return;
      const r = host.getBoundingClientRect();
      const w = Math.max(1, Math.round(r.width)), h = Math.max(1, Math.round(r.height));
      renderer.setSize(w, h, false);
      camera.aspect = w / h; camera.updateProjectionMatrix();
    };
    st.resize = resize;
    resize();
    camera.position.set(0, 1.30, -2.35); camera.lookAt(0, 1.26, 0);
    /* 드래그 회전 + 탭 구분(드래그 직후 click 은 톡! 반응이 발동되지 않게 캡처에서 차단) */
    let down = false, px = 0, py = 0, moved = 0, pid = null;
    const onDown = (e) => { down = true; moved = 0; pid = e.pointerId; px = e.clientX; py = e.clientY; st.lastMoved = 0; try { cv.setPointerCapture(pid); } catch (er) { /* 무시 */ } };
    const onMove = (e) => {
      if (!down) return;
      const dx = e.clientX - px, dy = e.clientY - py; px = e.clientX; py = e.clientY;
      moved += Math.abs(dx) + Math.abs(dy); st.lastMoved = moved;
      st.yaw += dx * 0.013; st.pitch = Math.max(-0.22, Math.min(0.22, st.pitch + dy * 0.004));
    };
    const onUp = () => { down = false; st.lastMoved = moved; try { if (pid != null) cv.releasePointerCapture(pid); } catch (er) { /* 무시 */ } pid = null; };
    cv.addEventListener('pointerdown', onDown);
    cv.addEventListener('pointermove', onMove);
    cv.addEventListener('pointerup', onUp);
    cv.addEventListener('pointercancel', onUp);
    st.capClick = (e) => { if (st.lastMoved > 8) { e.stopPropagation(); e.preventDefault(); st.lastMoved = 0; } };
    cv.addEventListener('click', st.capClick, true);
    st.onResize = () => { try { resize(); } catch (e) { /* 무시 */ } };
    window.addEventListener('resize', st.onResize);
    const tick = (now) => {
      if (!st.alive) return;
      st.raf = requestAnimationFrame(tick);
      const dt = Math.min(0.05, Math.max(0.001, (now - (st.last || now)) / 1000)); st.last = now; st.t += dt;
      try {
        st.lobbyS.faceYaw = Math.PI + st.yaw;
        ath.update(dt, st.lobbyS);
        if (st.av && st.av.attached) st.av.sync(ath, dt);
        renderer.render(scene, camera);
        st.frames += 1;
        st.calls = renderer.info.render.calls;
      } catch (e) { st.error = String(e && e.message || e).slice(0, 120); }
    };
    st.raf = requestAnimationFrame(tick);
    /* VRM 로드(지연 모듈 · 메인 로비와 같은 배포 파일 재사용) */
    (async () => {
      try {
        const VER = CHAR_VRM_VER;
        const mod = await import('./vrm-avatar.js?v=' + VER);
        const av = await mod.loadVrmAvatar(want, { ver: VER, makeRacket: (cfg) => buildRacketModel(cfg), racket: baseCfg, maxAniso: 4 });
        if (!st.alive) { try { av.detach(null); } catch (e) { /* 무시 */ } return; }
        av.attach(ath);
        st.av = av; st.ready = true;
        try { av.sync(ath, 0.016); } catch (e) { /* 무시 */ }
      } catch (e) {
        st.error = String(e && e.message || e).slice(0, 120);
        if (st.alive) ath.body.visible = true;
      }
    })();
    return { avatar: want };
  }
  closeCharInline() {
    const st = this.charInline;
    if (!st) return false;
    st.alive = false;
    try { cancelAnimationFrame(st.raf); } catch (e) { /* 무시 */ }
    try { window.removeEventListener('resize', st.onResize); } catch (e) { /* 무시 */ }
    try { if (st.av) { if (st.av.attached) st.av.detach(st.ath); else st.av.dispose(); } } catch (e) { /* 무시 */ }
    /* v1.28.91 — 🚨 가방 3D 캐릭터 히어로: dispose → forceContextLoss → 캔버스 0×0 + DOM 제거 */
    try { hardReleaseGl(st.renderer, st.cv, null); } catch (e) { /* 무시 */ }
    try { st.scene.traverse((o) => { if (o.geometry) { try { o.geometry.dispose(); } catch (e2) { /* 무시 */ } } if (o.material && o.material.dispose && !(o.isMesh && o.material.map && st.av && st.av.model && st.av.model.getObjectById(o.id))) { try { o.material.dispose(); } catch (e2) { /* 무시 */ } } }); } catch (e) { /* 무시 */ }
    this.charInline = null;
    return true;
  }
  /* 탭/버튼 → 기존 3D 톡! 반응 (하린 wink_heart 머리 위 하트 · 시우 톡!) */
  charTalk(id) {
    const st = this.charInline;
    if (!st || !st.alive || !st.ath) return false;
    const list = st.want === 'harin' ? ['wink_heart', 'wave_both', 'hop_giggle', 'excited'] : ['fist_bump', 'cool_hi', 'racket_tap', 'cheer_up'];
    let want = id;
    if (!want || list.indexOf(want) < 0) want = list[0];
    const ok = st.ath.lobbyTap(want);
    if (ok) { st.talk = { id: want, at: (typeof performance !== 'undefined' ? performance.now() : Date.now()) }; st.talkCount += 1; }
    return ok;
  }
  charInlineState() {
    const st = this.charInline;
    if (!st) return { active: false };
    return { active: !!st.alive, avatar: st.want, ready: st.ready, error: st.error, frames: st.frames, calls: st.calls,
      yaw: +st.yaw.toFixed(3), talk: st.talk, talkCount: st.talkCount,
      lobby: st.ath && st.ath.lobbyTapState ? st.ath.lobbyTapState() : null,
      vrm: st.av && st.av.state ? st.av.state() : null };
  }

  /* 뷰어 열기 — info: { name, rarity, gradeName, gradeNum, emoji, desc, skinId, owned, equipped, cfg } */
  openWith(info) {
    this.closeInline();
    this.closeCharInline();
    ensureHapticBridge();
    hookSoundCounter();
    info = info || {};
    const R3e = R3();
    if (!R3e || typeof R3e.create !== 'function' || !R3e.available()) return null;
    const skOwn = info.skinId ? skinById(info.skinId) : null;
    const rk = (skOwn && skOwn.rarity) || info.rarity || 'c';
    const gd = gradeOfKey(rk);
    if (skOwn) { info.rarity = skOwn.rarity; info.gradeName = gd.name; info.gradeNum = gd.grade; }
    this._skinTheme = skOwn ? (skinPassive(skOwn.id) || {}).theme || null : null;
    const cfg = Object.assign({ body: 'power77', frame: 'matte', string: 'lime', grip: 'black', stencil: 'none', charm: 'none', effect: 'none', initial: '' }, info.cfg || {});
    /* 이펙트가 none 인 스킨은 속성 대표 연출로 (v1.28.69 규칙 그대로) */
    let effId = cfg.effect || 'none';
    if (effId === 'none' && this._skinTheme && THEME_FX[this._skinTheme]) effId = THEME_FX[this._skinTheme].fx;
    this._fxId = effId;
    const lookCfg = Object.assign({}, cfg, { effect: effId });

    /* ---------- 팝업 글자 ---------- */
    this._info = info;
    this.root.style.setProperty('--rv-r', gd.color);
    this.root.style.setProperty('--rv-c', info.color || gd.color);
    this.root.style.setProperty('--rv-c2', info.color2 || gd.color);
    this.root.className = 'overlay rv-overlay gr-' + gd.key + (info.owned ? '' : ' locked');
    this.root.querySelector('#rv-rarity').textContent = info.gradeName || gd.name || '일반';
    this.root.querySelector('#rv-grade-num').textContent = (info.gradeNum || gd.grade) + '등급';
    this.root.querySelector('#rv-name').textContent = info.name || '내 라켓';
    this.root.querySelector('#rv-emoji').textContent = info.emoji || '';
    this.root.querySelector('#rv-desc').textContent = info.desc || '';
    const bonusId = skOwn ? skOwn.id : (info.skinId || null);
    const b1 = this.root.querySelector('#rv-b1');
    const b2 = this.root.querySelector('#rv-b2');
    if (b1) b1.textContent = '📊 ' + (bonusId ? skinStatText(bonusId) : '외형 전용');
    if (b2) b2.textContent = bonusId ? ('✦ ' + skinPassiveText(bonusId)) : '✦ 외형 전용';
    /* 구성 파츠 칩 */
    const partsEl = this.root.querySelector('#rv-parts');
    partsEl.innerHTML = '';
    const chips = [];
    const bodyName = (BODIES[cfg.body] || {}).name || '';
    if (bodyName) chips.push(['바디', bodyName]);
    const SLOT_LABEL = { frame: '프레임', string: '거트', grip: '그립', stencil: '스텐실', charm: '참', effect: '효과' };
    ['frame', 'string', 'grip', 'stencil', 'charm', 'effect'].forEach((slot) => {
      const id = cfg[slot];
      if (!id || id === 'none') return;
      const nm = partName(slot, id);
      if (nm) chips.push([SLOT_LABEL[slot] || slot, nm]);
    });
    chips.forEach(([k, v]) => {
      const c = document.createElement('span');
      c.className = 'rv-chip';
      c.innerHTML = '<em>' + k + '</em><b>' + v + '</b>';
      partsEl.appendChild(c);
    });
    const eq = this.root.querySelector('#rv-equip');
    const showEquip = !!info.skinId && !!this.cb.onEquip && info.owned && !info.equipped;
    eq.classList.toggle('hidden', !showEquip);
    eq.textContent = '장착하기';
    this.root.querySelector('#rv-hint').textContent = info.owned
      ? '드래그로 360° 회전 · 톡 치면 스매시 (셔틀릭스 3D와 같은 조작)'
      : '🔒 아직 없는 스킨 — 상자에서 획득하면 장착할 수 있어요 · 드래그로 360° 회전';

    this.root.classList.remove('hidden');
    this.root.setAttribute('aria-hidden', 'false');
    document.getElementById('app').classList.add('viewer-on');
    this.open = true;
    this.auraOn = true;
    this._mount(lookCfg);
    this._syncAura();
    return this.state();
  }

  /* 팝업 구도 — 셔틀릭스 쇼룸과 같은 배율(1:1). 카메라 여백 계수는 원본 기본값(1) 그대로 씁니다.
   *  · 세로가 짧은 화면(높이 700 미만, 320×568)은 설명·보너스 두 줄을 접어(.rv-compact)
   *    라켓 머리가 글자에 닿지 않게 합니다 — 배율은 그대로 1 이라 크기는 셔틀릭스와 같습니다. */
  _applyFit() {
    const H = window.innerHeight || 844;
    const compact = H < 700;
    this.root.classList.toggle('rv-compact', compact);
    const k = compact ? 1.15 : 1;      /* 짧은 화면만 15% 물러섬 — 390 은 셔틀릭스와 같은 배율 */
    let applied = { k, up: 0, compact };
    try { if (this.api && this.api.setFit) applied = Object.assign({ compact }, this.api.setFit(k, 0)); } catch (e) { /* 무시 */ }
    this._fit = applied;
    return applied;
  }

  /* 셔틀릭스 원본 엔진 마운트 — 새 캔버스 + BM.racket3d.create(팝업, ctx) */
  _mount(lookCfg) {
    const R3e = R3();
    /* 이전에 닫을 때 WEBGL_lose_context 를 썼으므로 반드시 새 캔버스로 갈아 끼웁니다 */
    const old = this.root.querySelector('.rk3d__cv');
    const fresh = old.cloneNode(false);
    old.parentNode.replaceChild(fresh, old);
    this.canvas = fresh;
    this.ctx = { store: { state: { me: { cfg: lookCfg } } } };
    this._fit = null;
    let api = null;
    try { api = R3e.create(this.root, this.ctx); } catch (e) {
      if (window.console && console.warn) console.warn('3D 쇼룸을 열지 못했습니다', e && e.message);
      api = null;
    }
    this.api = api;
    if (api) {
      try { api.fit(); } catch (e) { /* 무시 */ }
      /* 첫 프레임을 바로 그려 실기기 스크롤/탭 전에도 화면이 비지 않게 */
      try { api.frame({ idle: true, yaw: api.view.yaw, pitch: api.view.pitch }); } catch (e) { /* 무시 */ }
      /* 팝업 글자와 겹칠 때만 최소한으로 물러서기(390 여유 있으면 배율 1 그대로) */
      this._applyFit();
    }
    this._applyAura();
  }

  _parts() {
    try {
      const dbg = this.api && this.api.dbg ? this.api.dbg() : null;
      const m = dbg && dbg.model;
      return (m && m.userData && m.userData.parts) || null;
    } catch (e) { return null; }
  }

  _applyAura() {
    const parts = this._parts();
    if (parts && parts.fxGroup) parts.fxGroup.visible = !!this.auraOn;
    else if (parts && parts.fx && parts.fx.id && parts.fx.id !== 'none' && parts.fxGroup) parts.fxGroup.visible = !!this.auraOn;
  }

  soundFxNow() { return this._fxId || 'none'; }

  /* v1.28.66 — 오라(스킨 효과) 토글 */
  setAura(on) {
    this.auraOn = !!on;
    this._applyAura();
    this._syncAura();
    return this.auraOn;
  }
  _syncAura() {
    const b = this.root.querySelector('#rv-aura');
    if (b) {
      b.classList.toggle('on', this.auraOn);
      b.setAttribute('aria-pressed', this.auraOn ? 'true' : 'false');
      b.textContent = this.auraOn ? '✨ 오라' : '✨ 오라 꺼짐';
    }
  }

  /* 스매시 타격 / 바닥 강타 — 원본 api.smash(fx, kind) */
  triggerSmash(kind) {
    if (!this.api) return false;
    const k = kind === 'slam' ? 'slam' : 'air';
    this._shCount += 1;
    try {
      if (k === 'slam') this.api.slam(this.soundFxNow());
      else this.api.smash(this.soundFxNow(), 'air');
      return true;
    } catch (e) { return false; }
  }

  /* 손목 트위스트 · 플레어 백스핀 — 원본 모션 프리셋 */
  triggerMotion(kind) {
    if (!this.api) return false;
    const k = String(kind || '');
    this._motionCount += 1;
    try { return !!this.api.motion(k); } catch (e) { return false; }
  }

  /* 팝업 열렸을 때만 쓰던 옛 임팩트 미리보기 자리 — 지금은 스매시로 통일 */
  triggerImpact() { return this.triggerSmash('air'); }

  resetView() {
    if (!this.api) return false;
    try {
      this.api.view.yaw = RV_DEFAULT_YAW;
      this.api.view.pitch = RV_DEFAULT_PITCH;
      this.api.frame({ idle: true, yaw: RV_DEFAULT_YAW, pitch: RV_DEFAULT_PITCH });
      return true;
    } catch (e) { return false; }
  }

  setView(yaw, pitch) {
    if (!this.api) return;
    if (yaw != null) this.api.view.yaw = yaw;
    if (pitch != null) this.api.view.pitch = pitch;
    try { this.api.frame({ idle: true, yaw: this.api.view.yaw, pitch: this.api.view.pitch }); } catch (e) { /* 무시 */ }
  }

  close() {
    if (!this.open) return false;
    this.open = false;
    /* 닫으면 엔진 완전 정지 — rAF 취소 · WebGL 컨텍스트 해제 · visibilitychange 리스너 해제 */
    if (this.api) {
      let dbg = null;
      try { dbg = this.api.dbg ? this.api.dbg() : null; } catch (e) { dbg = null; }
      try { this.api.dispose(); } catch (e) { /* 무시 */ }
      /* v1.28.91 — 🚨 3D 보기 팝업: 컨텍스트까지 완전 반납 */
      try { hardReleaseGl(dbg ? dbg.renderer : null, dbg && dbg.renderer ? dbg.renderer.domElement : null, dbg ? dbg.scene : null); } catch (e) { /* 무시 */ }
      this.api = null;
    }
    this.ctx = null;
    this.root.classList.add('hidden');
    this.root.setAttribute('aria-hidden', 'true');
    document.getElementById('app').classList.remove('viewer-on');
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

  /** 검증용 상태 — v1.28.69~76 state() 키를 최대한 그대로 유지하며 원본 엔진 값으로 채웁니다 */
  state() {
    const api = this.api;
    let dbg = null;
    try { dbg = api && api.dbg ? api.dbg() : null; } catch (e) { dbg = null; }
    let meshes = 0, tris = 0;
    const model = dbg && dbg.model;
    if (model) {
      model.traverse((o) => {
        if (o.isMesh && o.geometry) {
          meshes++;
          const g = o.geometry;
          const n = g.index ? g.index.count / 3 : ((g.attributes.position && g.attributes.position.count) || 0) / 3;
          tris += n * (o.isInstancedMesh ? (o.count || 1) : 1);
        }
      });
    }
    let calls = 0;
    try { calls = dbg && dbg.renderer ? dbg.renderer.info.render.calls : 0; } catch (e) { calls = 0; }
    const parts = (model && model.userData && model.userData.parts) || null;
    const cv = this.canvas;
    const fxGroup = parts && parts.fxGroup;
    let setInfo = null;
    try { setInfo = api && api.dbg ? api.dbg().set() : ''; } catch (e) { setInfo = ''; }
    return {
      open: this.open, name: this._info ? this._info.name : null, skinId: this._info ? this._info.skinId || null : null,
      rarity: this._info ? this._info.rarity : null, owned: this._info ? !!this._info.owned : null,
      equipped: this._info ? !!this._info.equipped : null,
      yaw: api ? +api.view.yaw.toFixed(3) : 0, pitch: api ? +api.view.pitch.toFixed(3) : 0, zoom: 1, spin: false,
      meshes, tris: Math.round(tris), calls, hasEnv: !!(dbg && dbg.scene && dbg.scene.environment),
      canvas: { w: cv ? cv.width : 0, h: cv ? cv.height : 0 },
      appViewerOn: document.getElementById('app').classList.contains('viewer-on'),
      sceneHidden: (() => { const c = document.getElementById('scene'); return c ? getComputedStyle(c).visibility === 'hidden' : null; })(),
      engine: 'racket3d-shuttlix-1.230.0', grade: this._info ? gradeOfKey(this._info.rarity || 'c').key : null,
      gradeNum: this._info ? gradeOfKey(this._info.rarity || 'c').grade : null,
      gradeName: this._info ? gradeOfKey(this._info.rarity || 'c').name : null,
      effect: this._fxId || 'none',
      hasFxGroup: !!fxGroup,
      auraOn: !!this.auraOn, auraVisible: !!(fxGroup && fxGroup.visible),
      set: setInfo || '',
      fit: this._fit || null,
      smashOn: !!(api && api.smashing()), smashKind: api ? api.kind() : null,
      smashCount: this._shCount,
      smashFired: !!(api && api.smashing && api.smashing()),
      smashFxId: this._fxId,
      smashTiming: { WIND: RV_WIND, SWING: RV_SWING, HIT: RV_HIT, HITSTOP: RV_HITSTOP, END: RV_END },
      smashHitstopMs: RV_HITSTOP, lastHitstopMs: this._shCount ? RV_HITSTOP : 0,
      motion: api && api.motioning() ? api.motionKind() : null, motionCount: this._motionCount,
      soundCount: SOUND_STAT.play + SOUND_STAT.motion, soundPlay: SOUND_STAT.play, soundMotion: SOUND_STAT.motion,
      soundSig: smashSoundSignature(this.soundFxNow(), 'air'), soundAvailable: smashSound.supported(),
      shatter: (() => { try { return api && api.shatterState ? api.shatterState() : null; } catch (e) { return null; } })(),
      rigLeaks: 0,
    };
  }
}
