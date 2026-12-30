/* ============================================================
 * sw.js — 코트 스매시 COURT SMASH 오프라인 PWA Service Worker (v1.28.83)
 *   · 앱 셸(HTML·CSS·JS·three·아이콘·manifest)을 버전 캐시에 미리 담아
 *     비행기 모드에서도 새로고침으로 바로 실행되게 합니다.
 *   · 캐시 이름은 배포 버전과 함께 올립니다(package.json version / index.html ?v=).
 *   · 외부 요청(Supabase Realtime 시그널링 등)과 API 경로는 가로채지 않습니다.
 * ============================================================ */
const VERSION = '1.28.83';
const CACHE = 'court-smash-v' + VERSION;
const CACHE_PREFIX = 'court-smash-';

/* 앱 셸 — index.html 이 실제로 불러오는 같은 출처 정적 파일 전부 */
const SHELL = [
  './',
  './index.html',
  './privacy.html',
  './manifest.webmanifest',
  './css/style.css?v=' + VERSION,
  './vendor/three.module.js?v=' + VERSION,
  './js/ai.js?v=' + VERSION,
  './js/athlete.js?v=' + VERSION,
  './js/audio.js?v=' + VERSION,
  './js/card.js?v=' + VERSION,
  './js/config.js?v=' + VERSION,
  './js/court.js?v=' + VERSION,
  './js/effects.js?v=' + VERSION,
  './js/input.js?v=' + VERSION,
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
  /* v1.28.77 — 셔틀릭스 원본 3D 라켓 엔진(racket3d.js · racketshim.js) + 원본 스매시 소리(smashsound.js) */
  './js/smashsound.js?v=' + VERSION,
  './js/racketshim.js?v=' + VERSION,
  './js/racket3d.js?v=' + VERSION,
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/icon-maskable-512.png',
  './icons/apple-touch-icon.png',
  /* v1.28.57 — 키아트 로딩 스플래시 · 밝은 경기장 로비 배경 */
  './assets/keyart-splash.jpg',
  './assets/lobby-bg.jpg',
  /* v1.28.66 — 상자 6종 디자인 #2 아트 */
  './assets/chests/chest-wood.png',
  './assets/chests/chest-rare.png',
  './assets/chests/chest-epic.png',
  './assets/chests/chest-master.png',
  './assets/chests/chest-pro.png',
  './assets/chests/chest-legend.png',
  /* v1.28.80 — 31종 라켓 3D 썸네일(빌드 시 실제 racket3d.js 로 렌더한 WebP) */
  './assets/rackets/abyss.webp',
  './assets/rackets/aquaRipple.webp',
  './assets/rackets/aurora.webp',
  './assets/rackets/blazeRed.webp',
  './assets/rackets/blizzard.webp',
  './assets/rackets/celestialCrown.webp',
  './assets/rackets/champion.webp',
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
  './assets/rackets/frostBloom.webp',
  './assets/rackets/frostIce.webp',
  './assets/rackets/galeLine.webp',
  './assets/rackets/iceShard.webp',
  './assets/rackets/leafWind.webp',
  './assets/rackets/magmaCore.webp',
  './assets/rackets/moonSilver.webp',
  './assets/rackets/phantom.webp',
  './assets/rackets/phoenix.webp',
  './assets/rackets/skyCloud.webp',
  './assets/rackets/thunderGold.webp',
  './assets/rackets/violetCrest.webp',
  './assets/rackets/waveLine.webp',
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

self.addEventListener('install', (e) => {
  e.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    await Promise.all(SHELL.map(async (u) => {
      try {
        await cache.add(new Request(u, { cache: 'reload' }));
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
