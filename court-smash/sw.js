/* ============================================================
 * sw.js — 코트 스매시 COURT SMASH 독립 앱(court-smash) 오프라인 Service Worker (v1.28.59)
 *   · 앱 셸(HTML·압축 CSS·번들 JS·three·아이콘·manifest)을 버전 캐시에 미리 담아
 *     비행기 모드에서도 새로고침으로 바로 실행되게 합니다.
 *   · 캐시 접두사는 독립 앱 전용 'court-smash-standalone-' — 같은 오리진의
 *     다른 앱(badminton-rally-3d) 캐시는 건드리지 않습니다.
 *   · 외부 요청(온라인 대전 시그널링 등)과 API 경로는 가로채지 않습니다.
 * ============================================================ */
const VERSION = '1.28.59';
const CACHE_PREFIX = 'court-smash-standalone-';
const CACHE = CACHE_PREFIX + 'v' + VERSION;

/* 앱 셸 — index.html 이 실제로 불러오는 같은 출처 정적 파일 전부(배포본은 압축된 min 파일) */
const SHELL = [
  './',
  './index.html',
  './privacy.html',
  './manifest.webmanifest',
  './css/style.min.css?v=' + VERSION,
  './vendor/three.module.min.js?v=' + VERSION,
  './js/app.min.js?v=' + VERSION,
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/icon-maskable-512.png',
  './icons/apple-touch-icon.png',
  './assets/keyart-splash.jpg',
  './assets/lobby-bg.jpg',
];

/* 가로채면 안 되는 요청 — 1:1 온라인 대전의 시그널링·외부 API */
function passthrough(url) {
  if (url.origin !== self.location.origin) return true;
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
    /* 이 앱의 이전 버전 캐시만 삭제 — 같은 오리진의 다른 앱 캐시(court-smash-v*, smash-rally-3d-*)는 유지 */
    await Promise.all(keys
      .filter((k) => k !== CACHE && k.indexOf(CACHE_PREFIX) === 0)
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
  if (passthrough(url)) return;

  /* 화면 이동(새로고침 포함) — 네트워크 우선, 오프라인/실패 시 캐시 폴백 */
  if (req.mode === 'navigate') {
    e.respondWith((async () => {
      const cache = await caches.open(CACHE);
      const url = new URL(req.url);
      const scopePath = new URL(self.registration.scope).pathname;
      const rel = url.pathname.indexOf(scopePath) === 0 ? url.pathname.slice(scopePath.length) : '';
      try {
        const net = await fetch(req, { cache: 'no-store' });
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
