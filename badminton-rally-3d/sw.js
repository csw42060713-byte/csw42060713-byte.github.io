/* ============================================================
 * sw.js — 코트 스매시 COURT SMASH 오프라인 PWA Service Worker (v1.28.55)
 *   · 앱 셸(HTML·CSS·JS·three·아이콘·manifest)을 버전 캐시에 미리 담아
 *     비행기 모드에서도 새로고침으로 바로 실행되게 합니다.
 *   · 캐시 이름은 배포 버전과 함께 올립니다(package.json version / index.html ?v=).
 *   · 외부 요청(Supabase Realtime 시그널링 등)과 API 경로는 가로채지 않습니다.
 * ============================================================ */
const VERSION = '1.28.55';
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
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/icon-maskable-512.png',
  './icons/apple-touch-icon.png',
  /* v1.28.55 — 키아트 로딩 스플래시 · 밝은 경기장 로비 배경 */
  './assets/keyart-splash.jpg',
  './assets/lobby-bg.jpg',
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
    await Promise.all(keys
      .filter((k) => k.indexOf(CACHE_PREFIX) === 0 && k !== CACHE)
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

  /* 화면 이동(새로고침 포함) — 캐시 우선. index.html 외의 같은 사이트 페이지(privacy.html 등)는
   * 그 페이지를 먼저 찾고(캐시 → 네트워크), 없으면 게임 셸(index.html)로 돌아갑니다. */
  if (req.mode === 'navigate') {
    e.respondWith((async () => {
      const cache = await caches.open(CACHE);
      const url = new URL(req.url);
      const scopePath = new URL(self.registration.scope).pathname;
      const rel = url.pathname.indexOf(scopePath) === 0 ? url.pathname.slice(scopePath.length) : '';
      if (rel && rel !== 'index.html') {
        const own = await cache.match('./' + rel);
        if (own) return own;
        try {
          const net = await fetch(req);
          if (net && net.ok && net.type === 'basic') cache.put('./' + rel, net.clone()).catch(() => {});
          if (net) return net;
        } catch (err) { /* 아래 게임 셸로 */ }
      }
      const shell = await cache.match('./index.html');
      if (shell) return shell;
      try {
        const net = await fetch(req);
        if (net && net.ok) cache.put('./index.html', net.clone()).catch(() => {});
        return net;
      } catch (err) {
        return (await cache.match('./')) || Response.error();
      }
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
