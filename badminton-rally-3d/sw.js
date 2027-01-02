/* ============================================================
 * sw.js — 코트 스매시 COURT SMASH 오프라인 PWA Service Worker (v1.29.25)
 *   · v1.28.91 — 첫 로딩 단축: install 때는 '필수 셸'(HTML·CSS·JS·three·vrm-avatar·스플래시 키아트·manifest)
 *     만 받습니다. 가방 3D 썸네일 34장·상자 6종·비선택 VRM·기타 이미지(lobby-bg·아이콘·privacy)는
 *     페이지가 로비를 연 뒤('cs-lobby-ready' 메시지 / 9초 폴백) 유휴 시간에 백그라운드로 캐시합니다.
 *   · 캐시 이름은 배포 버전과 함께 올립니다(package.json version / index.html ?v=).
 *   · 버전이 바뀌면 skipWaiting() + clients.claim() + 구버전 캐시 즉시 삭제로 바로 교체됩니다.
 *   · 외부 요청(Supabase Realtime 시그널링 등)과 API 경로는 가로채지 않습니다.
 * ============================================================ */
const VERSION = '1.29.25';
const CACHE = 'court-smash-v' + VERSION;
const CACHE_PREFIX = 'court-smash-';

/* 필수 셸 — 첫 화면(스플래시 → 로비)에 지금 당장 필요한 것만 */
const SHELL = [
  './',
  './index.html',
  './manifest.webmanifest',
  './css/style.css?v=' + VERSION,
  './vendor/three.module.js?v=' + VERSION,
  './js/ai.js?v=' + VERSION,
  './js/athlete.js?v=' + VERSION,
  './js/audio.js?v=' + VERSION,
  './js/card.js?v=' + VERSION,
  './js/config.js?v=' + VERSION,
  './js/court.js?v=' + VERSION,
  './js/canvasreg.js?v=' + VERSION,
  './js/effects.js?v=' + VERSION,
  './js/input.js?v=' + VERSION,
  './js/i18n.js?v=' + VERSION,   /* v1.29.24 — 🌐 한국어/English 즉시 번역 엔진 */
  './js/main.js?v=' + VERSION,
  './js/merge.js?v=' + VERSION,
  './js/net.js?v=' + VERSION,
  './js/online.js?v=' + VERSION,
  './js/physics.js?v=' + VERSION,
  './js/progress.js?v=' + VERSION,
  './js/racket.js?v=' + VERSION,
  './js/restview.js?v=' + VERSION,
  './js/rules.js?v=' + VERSION,
  './js/shotmap.js?v=' + VERSION,
  './js/shuttle.js?v=' + VERSION,
  './js/store.js?v=' + VERSION,
  './js/swipetrail.js?v=' + VERSION,
  './js/ui.js?v=' + VERSION,
  './js/viewer.js?v=' + VERSION,
  './js/vrm-avatar.js?v=' + VERSION,
  './vendor/GLTFLoader.js',
  './vendor/BufferGeometryUtils.js',
  /* v1.28.77 — 셔틀릭스 원본 3D 라켓 엔진(racket3d.js · racketshim.js) + 원본 스매시 소리(smashsound.js) — viewer.js 가 정적 import */
  './js/smashsound.js?v=' + VERSION,
  './js/racketshim.js?v=' + VERSION,
  './js/racket3d.js?v=' + VERSION,
  /* v1.28.57 — 키아트 로딩 스플래시 */
  './assets/keyart-splash.jpg',
];

/* v1.28.91 — 뒤로 미룬 자산: 로비가 열린 뒤 유휴 시간에 백그라운드 캐시(첫 방문 대역폭 경합 제거) */
const DEFERRED = [
  './privacy.html',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/icon-maskable-512.png',
  './icons/apple-touch-icon.png',
  './assets/lobby-bg.jpg',
  /* v1.29.24 — 2D 로비 키아트(기본 로비 화면의 주인공 이미지 · index.html 이 첫 화면부터 요청)가 프리캐시 목록에 빠져 있어
   *  첫 설치 직후 오프라인에서 빈 로비가 보이던 누락을 채웁니다(로비가 열린 뒤 백그라운드 캐시) */
  './assets/lobby-keyart-duo.webp?v=' + VERSION,
  './assets/shop-banner-ref.webp',
  './assets/vrm/siwoo-thumb.jpg',
  './assets/vrm/harin-thumb.jpg',
  /* VRM 2종 — 선택 캐릭터는 페이지가 부팅 때 직접 받아 런타임 캐시되므로 여기서는 이미 있는 것은 건너뜁니다 */
  './assets/vrm/siwoo.vrm?v=' + VERSION,
  './assets/vrm/harin.vrm?v=' + VERSION,
  /* v1.29.25 — 👑 보스 5인방 초상화(작은 WebP 5장 ≈ 95KB · 도전 시트·로비 카드·인트로용).
   *  ⚠️ 보스 VRM 5종(assets/vrm/boss_*.vrm, 각 3.0~3.5MB)은 여기 SHELL/DEFERRED 에 넣지 않습니다 —
   *     첫 부팅·일반 로비에서는 0바이트, 해당 보스전(bossIndex 0~4) 입장 순간에만 1명을 받아 런타임 캐시합니다. */
  './assets/boss_yerin.webp',
  './assets/boss_ayoung.webp',
  './assets/boss_yuki.webp',
  './assets/boss_seah.webp',
  './assets/boss_seonwoo.webp',
  /* v1.28.66 — 상자 6종 디자인 #2 아트 */
  './assets/chests/chest-wood.png',
  './assets/chests/chest-rare.png',
  './assets/chests/chest-epic.png',
  './assets/chests/chest-master.png',
  './assets/chests/chest-pro.png',
  './assets/chests/chest-pro-gold.png',
  './assets/fonts/boss-gothic.woff2',   /* v1.28.92 — 보스 등장 배너 고딕 서브셋 */   /* v1.28.91 — 상점 5등급 전설 카드 황금빛 선수 상자 */
  './assets/chests/chest-legend.png',
  /* v1.29.24 — 비매품 프리미엄 등급 박스 3종 원본 크롭 아트(WebP) */
  './assets/chests/box-challenger.webp',
  './assets/chests/box-pro.webp',
  './assets/chests/box-grandmaster.webp',
  /* v1.28.80 — 31종 라켓 3D 썸네일(빌드 시 실제 racket3d.js 로 렌더한 WebP) */
  './assets/rackets/abyss.webp',
  './assets/rackets/aquaRipple.webp',
  './assets/rackets/aurora.webp',
  './assets/rackets/blazeRed.webp',
  './assets/rackets/blizzard.webp',
  './assets/rackets/celestialCrown.webp',
  './assets/rackets/champion.webp',
  './assets/rackets/cherryBlossom.webp',
  './assets/rackets/cobaltGlint.webp',
  './assets/rackets/cobaltSteel.webp',
  './assets/rackets/cobaltWing.webp',
  './assets/rackets/copperForge.webp',
  './assets/rackets/crimsonWing.webp',
  './assets/rackets/cyber.webp',
  './assets/rackets/cyclone.webp',
  './assets/rackets/darkOnyx.webp',
  './assets/rackets/dawnLine.webp',
  './assets/rackets/dewDrop.webp',
  './assets/rackets/emberSpark.webp',
  './assets/rackets/emeraldWing.webp',
  './assets/rackets/flameStripe.webp',
  './assets/rackets/forestPine.webp',
  './assets/rackets/frostBloom.webp',
  './assets/rackets/frostIce.webp',
  './assets/rackets/galeLine.webp',
  './assets/rackets/iceShard.webp',
  './assets/rackets/ivoryPearl.webp',
  './assets/rackets/leafWind.webp',
  './assets/rackets/magmaCore.webp',
  './assets/rackets/moonSilver.webp',
  './assets/rackets/navyMat.webp',
  './assets/rackets/phantom.webp',
  './assets/rackets/phoenix.webp',
  './assets/rackets/roseGlint.webp',
  './assets/rackets/sageMint.webp',
  './assets/rackets/silverFrost.webp',
  './assets/rackets/skyCloud.webp',
  './assets/rackets/slateStorm.webp',
  './assets/rackets/sunsetPeach.webp',
  './assets/rackets/thunderGold.webp',
  './assets/rackets/violetCrest.webp',
  './assets/rackets/warmSand.webp',
  './assets/rackets/waveLine.webp',
  /* v1.29.24 — 3D 파츠 클로즈업 172장(43종 × 4파츠: 프레임·거트·그립·샤프트) — 실제 BM.racket3d 모델 렌더 */
  './assets/parts/abyss_body.webp',
  './assets/parts/abyss_frame.webp',
  './assets/parts/abyss_grip.webp',
  './assets/parts/abyss_string.webp',
  './assets/parts/aquaRipple_body.webp',
  './assets/parts/aquaRipple_frame.webp',
  './assets/parts/aquaRipple_grip.webp',
  './assets/parts/aquaRipple_string.webp',
  './assets/parts/aurora_body.webp',
  './assets/parts/aurora_frame.webp',
  './assets/parts/aurora_grip.webp',
  './assets/parts/aurora_string.webp',
  './assets/parts/blazeRed_body.webp',
  './assets/parts/blazeRed_frame.webp',
  './assets/parts/blazeRed_grip.webp',
  './assets/parts/blazeRed_string.webp',
  './assets/parts/blizzard_body.webp',
  './assets/parts/blizzard_frame.webp',
  './assets/parts/blizzard_grip.webp',
  './assets/parts/blizzard_string.webp',
  './assets/parts/celestialCrown_body.webp',
  './assets/parts/celestialCrown_frame.webp',
  './assets/parts/celestialCrown_grip.webp',
  './assets/parts/celestialCrown_string.webp',
  './assets/parts/champion_body.webp',
  './assets/parts/champion_frame.webp',
  './assets/parts/champion_grip.webp',
  './assets/parts/champion_string.webp',
  './assets/parts/cherryBlossom_body.webp',
  './assets/parts/cherryBlossom_frame.webp',
  './assets/parts/cherryBlossom_grip.webp',
  './assets/parts/cherryBlossom_string.webp',
  './assets/parts/cobaltGlint_body.webp',
  './assets/parts/cobaltGlint_frame.webp',
  './assets/parts/cobaltGlint_grip.webp',
  './assets/parts/cobaltGlint_string.webp',
  './assets/parts/cobaltSteel_body.webp',
  './assets/parts/cobaltSteel_frame.webp',
  './assets/parts/cobaltSteel_grip.webp',
  './assets/parts/cobaltSteel_string.webp',
  './assets/parts/cobaltWing_body.webp',
  './assets/parts/cobaltWing_frame.webp',
  './assets/parts/cobaltWing_grip.webp',
  './assets/parts/cobaltWing_string.webp',
  './assets/parts/copperForge_body.webp',
  './assets/parts/copperForge_frame.webp',
  './assets/parts/copperForge_grip.webp',
  './assets/parts/copperForge_string.webp',
  './assets/parts/crimsonWing_body.webp',
  './assets/parts/crimsonWing_frame.webp',
  './assets/parts/crimsonWing_grip.webp',
  './assets/parts/crimsonWing_string.webp',
  './assets/parts/cyber_body.webp',
  './assets/parts/cyber_frame.webp',
  './assets/parts/cyber_grip.webp',
  './assets/parts/cyber_string.webp',
  './assets/parts/cyclone_body.webp',
  './assets/parts/cyclone_frame.webp',
  './assets/parts/cyclone_grip.webp',
  './assets/parts/cyclone_string.webp',
  './assets/parts/darkOnyx_body.webp',
  './assets/parts/darkOnyx_frame.webp',
  './assets/parts/darkOnyx_grip.webp',
  './assets/parts/darkOnyx_string.webp',
  './assets/parts/dawnLine_body.webp',
  './assets/parts/dawnLine_frame.webp',
  './assets/parts/dawnLine_grip.webp',
  './assets/parts/dawnLine_string.webp',
  './assets/parts/dewDrop_body.webp',
  './assets/parts/dewDrop_frame.webp',
  './assets/parts/dewDrop_grip.webp',
  './assets/parts/dewDrop_string.webp',
  './assets/parts/emberSpark_body.webp',
  './assets/parts/emberSpark_frame.webp',
  './assets/parts/emberSpark_grip.webp',
  './assets/parts/emberSpark_string.webp',
  './assets/parts/emeraldWing_body.webp',
  './assets/parts/emeraldWing_frame.webp',
  './assets/parts/emeraldWing_grip.webp',
  './assets/parts/emeraldWing_string.webp',
  './assets/parts/flameStripe_body.webp',
  './assets/parts/flameStripe_frame.webp',
  './assets/parts/flameStripe_grip.webp',
  './assets/parts/flameStripe_string.webp',
  './assets/parts/forestPine_body.webp',
  './assets/parts/forestPine_frame.webp',
  './assets/parts/forestPine_grip.webp',
  './assets/parts/forestPine_string.webp',
  './assets/parts/frostBloom_body.webp',
  './assets/parts/frostBloom_frame.webp',
  './assets/parts/frostBloom_grip.webp',
  './assets/parts/frostBloom_string.webp',
  './assets/parts/frostIce_body.webp',
  './assets/parts/frostIce_frame.webp',
  './assets/parts/frostIce_grip.webp',
  './assets/parts/frostIce_string.webp',
  './assets/parts/galeLine_body.webp',
  './assets/parts/galeLine_frame.webp',
  './assets/parts/galeLine_grip.webp',
  './assets/parts/galeLine_string.webp',
  './assets/parts/iceShard_body.webp',
  './assets/parts/iceShard_frame.webp',
  './assets/parts/iceShard_grip.webp',
  './assets/parts/iceShard_string.webp',
  './assets/parts/ivoryPearl_body.webp',
  './assets/parts/ivoryPearl_frame.webp',
  './assets/parts/ivoryPearl_grip.webp',
  './assets/parts/ivoryPearl_string.webp',
  './assets/parts/leafWind_body.webp',
  './assets/parts/leafWind_frame.webp',
  './assets/parts/leafWind_grip.webp',
  './assets/parts/leafWind_string.webp',
  './assets/parts/magmaCore_body.webp',
  './assets/parts/magmaCore_frame.webp',
  './assets/parts/magmaCore_grip.webp',
  './assets/parts/magmaCore_string.webp',
  './assets/parts/moonSilver_body.webp',
  './assets/parts/moonSilver_frame.webp',
  './assets/parts/moonSilver_grip.webp',
  './assets/parts/moonSilver_string.webp',
  './assets/parts/navyMat_body.webp',
  './assets/parts/navyMat_frame.webp',
  './assets/parts/navyMat_grip.webp',
  './assets/parts/navyMat_string.webp',
  './assets/parts/phantom_body.webp',
  './assets/parts/phantom_frame.webp',
  './assets/parts/phantom_grip.webp',
  './assets/parts/phantom_string.webp',
  './assets/parts/phoenix_body.webp',
  './assets/parts/phoenix_frame.webp',
  './assets/parts/phoenix_grip.webp',
  './assets/parts/phoenix_string.webp',
  './assets/parts/roseGlint_body.webp',
  './assets/parts/roseGlint_frame.webp',
  './assets/parts/roseGlint_grip.webp',
  './assets/parts/roseGlint_string.webp',
  './assets/parts/sageMint_body.webp',
  './assets/parts/sageMint_frame.webp',
  './assets/parts/sageMint_grip.webp',
  './assets/parts/sageMint_string.webp',
  './assets/parts/silverFrost_body.webp',
  './assets/parts/silverFrost_frame.webp',
  './assets/parts/silverFrost_grip.webp',
  './assets/parts/silverFrost_string.webp',
  './assets/parts/skyCloud_body.webp',
  './assets/parts/skyCloud_frame.webp',
  './assets/parts/skyCloud_grip.webp',
  './assets/parts/skyCloud_string.webp',
  './assets/parts/slateStorm_body.webp',
  './assets/parts/slateStorm_frame.webp',
  './assets/parts/slateStorm_grip.webp',
  './assets/parts/slateStorm_string.webp',
  './assets/parts/sunsetPeach_body.webp',
  './assets/parts/sunsetPeach_frame.webp',
  './assets/parts/sunsetPeach_grip.webp',
  './assets/parts/sunsetPeach_string.webp',
  './assets/parts/thunderGold_body.webp',
  './assets/parts/thunderGold_frame.webp',
  './assets/parts/thunderGold_grip.webp',
  './assets/parts/thunderGold_string.webp',
  './assets/parts/violetCrest_body.webp',
  './assets/parts/violetCrest_frame.webp',
  './assets/parts/violetCrest_grip.webp',
  './assets/parts/violetCrest_string.webp',
  './assets/parts/warmSand_body.webp',
  './assets/parts/warmSand_frame.webp',
  './assets/parts/warmSand_grip.webp',
  './assets/parts/warmSand_string.webp',
  './assets/parts/waveLine_body.webp',
  './assets/parts/waveLine_frame.webp',
  './assets/parts/waveLine_grip.webp',
  './assets/parts/waveLine_string.webp',
  /* v1.28.83 — 실사급 코트 바닥 텍스처(원목 마루 · 녹색 PVC 매트) + 프리셋 3D WebP 썸네일 3종 */
  './assets/textures/gym-wood.webp',
  './assets/textures/bwf-mat.webp',
  './assets/rackets/presetBasic.webp',
  './assets/rackets/presetNeon.webp',
  './assets/rackets/presetChampion.webp',
];

/* 가로채면 안 되는 요청 — 1:1 온라인 대전의 시그널링·외부 API */
function passthrough(url) {
  if (url.origin !== self.location.origin) return true;                 // Supabase(wss/https)·외부 CDN
  if (/supabase/i.test(url.hostname) || /supabase/i.test(url.pathname)) return true;
  if (/^\/(api|realtime|auth|rest|functions)\//i.test(url.pathname)) return true;
  if (url.searchParams.has('realtime')) return true;
  return false;
}

/* v1.28.91 — 비필수 자산 백그라운드 캐시(한 번만): 이미 캐시에 있으면 건너뛰고, 40ms 씩 쉬어갑니다 */
let _deferredStarted = false;
async function warmDeferred(skipList) {
  if (_deferredStarted) return;
  _deferredStarted = true;
  const skip = {};
  (skipList || []).forEach((u) => { skip[u] = true; });
  try {
    const cache = await caches.open(CACHE);
    for (const u of DEFERRED) {
      if (skip[u]) continue;
      try {
        const has = await cache.match(u, { ignoreSearch: true });
        if (has) continue;
        await cache.add(new Request(u));
      } catch (err) { /* 개별 실패는 무시 — 다음 런타임 요청이 채웁니다 */ }
      await new Promise((r) => setTimeout(r, 40));
    }
  } catch (err) { /* 무시 */ }
}
self.addEventListener('message', (e) => {
  const d = e.data || {};
  if (d.type === 'cs-skip') { try { e.waitUntil(self.skipWaiting()); } catch (err) { self.skipWaiting(); } return; }
  if (d.type !== 'cs-lobby-ready') return;
  /* 첫 방문: 페이지가 이미 직접 받은(런타임 캐시 전) 선택 VRM 은 다시 받지 않습니다 */
  const skip = d.skipVrm ? ['./assets/vrm/' + d.skipVrm + '.vrm?v=' + VERSION] : [];
  try { e.waitUntil(warmDeferred(skip)); } catch (err) { warmDeferred(skip); }
});

self.addEventListener('install', (e) => {
  e.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    await Promise.all(SHELL.map(async (u) => {
      try {
        /* ?v= 가 붙은 파일은 버전마다 URL 이 달라 HTTP 캐시를 재사용해도 안전(첫 방문 재다운로드 절약).
         *  버전 없는 파일(index.html·manifest·vendor)만 reload 로 확실히 새로 받습니다. */
        await cache.add(u.indexOf('?v=') >= 0 ? new Request(u) : new Request(u, { cache: 'reload' }));
      } catch (err) {
        /* 한 파일이 실패해도 설치는 계속 — 그 요청은 아래 런타임 캐시가 채웁니다 */
      }
    }));
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', (e) => {
  e.waitUntil((async () => {
    const keys = await caches.keys();
    /* v1.28.57 — 구 서비스 이름 시절 캐시 'smash-rally-3d-*' 까지 함께 삭제.
     *  이전에는 'court-smash-' 접두사만 지워서, 예전 이름의 캐시가 남아 옛 로딩 화면이 보일 수 있었습니다. */
    await Promise.all(keys
      .filter((k) => k !== CACHE && (k.indexOf(CACHE_PREFIX) === 0 || k.indexOf('smash-rally-3d-') === 0))
      .map((k) => caches.delete(k)));
    if (self.registration.navigationPreload) {
      try { await self.registration.navigationPreload.disable(); } catch (err) { /* 무시 */ }
    }
    await self.clients.claim();
    /* 페이지가 'cs-lobby-ready' 를 보내지 못하는 경우(테스트·특수 진입)를 위한 폴백 — 로비가 열릴 시간을 두고 시작 */
    setTimeout(() => { warmDeferred(); }, 9000);
  })());
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (passthrough(url)) return;                                       // 네트워크로 그대로

  /* 화면 이동(새로고침 포함) — v1.28.57: 네트워크 우선(Network-first).
   *  온라인일 때는 항상 서버의 최신 HTML을 받아(HTTP 캐시 우회) 새 버전·새 로딩 화면이 즉시 반영되고,
   *  오프라인/실패 시에만 캐시로 폴백합니다(privacy.html 등 같은 사이트의 다른 페이지 → 게임 셸 → './'). */
  if (req.mode === 'navigate') {
    e.respondWith((async () => {
      const cache = await caches.open(CACHE);
      const url = new URL(req.url);
      const scopePath = new URL(self.registration.scope).pathname;
      const rel = url.pathname.indexOf(scopePath) === 0 ? url.pathname.slice(scopePath.length) : '';
      try {
        const net = await fetch(req, { cache: 'no-store' });   // HTML 은 항상 네트워크에서 최신으로
        if (net && net.ok && net.type === 'basic') {
          if (!rel || rel === 'index.html') cache.put('./index.html', net.clone()).catch(() => {});
          else if (!/\.[a-z0-9]+$/i.test(rel)) cache.put('./' + rel, net.clone()).catch(() => {});
        }
        if (net) return net;
      } catch (err) { /* 오프라인 — 아래 캐시 폴백 */ }
      if (rel && rel !== 'index.html') {
        const own = await cache.match('./' + rel);
        if (own) return own;
      }
      const shell = await cache.match('./index.html');
      if (shell) return shell;
      return (await cache.match('./')) || Response.error();
    })());
    return;
  }

  /* 정적 파일 — 캐시 우선(쿼리 ?v= 무시하고 매칭), 없으면 네트워크 후 캐시 */
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const hit = await cache.match(req, { ignoreSearch: true });
    if (hit) return hit;
    try {
      const net = await fetch(req);
      if (net && net.ok && net.type === 'basic') cache.put(req, net.clone()).catch(() => {});
      return net;
    } catch (err) {
      return Response.error();
    }
  })());
});
