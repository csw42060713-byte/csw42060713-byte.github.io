"""v1.26.1 메뉴 화면 캡처 — 390×844 · 320×568 (업그레이드 칸 · 컴팩트 레벨 바)"""
import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9106
OUT = '/workspace/downloads'
TAG = sys.argv[1] if len(sys.argv) > 1 else 'menu'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

SEED = r"""
() => {
  const key = Object.keys(localStorage).find(k => k.indexOf('smash') >= 0 || k.indexOf('sr') === 0);
  return key || null;
}
"""

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    for (w, h, label, coins, stats) in [(390, 844, '390', 480, {'speed': 7, 'power': 6, 'stamina': 5}),
                                        (320, 568, '320', 480, {'speed': 7, 'power': 6, 'stamina': 5}),
                                        (390, 844, '390-poor', 40, {'speed': 7, 'power': 6, 'stamina': 5})]:
        ctx = browser.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2,
                                  is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
        page = ctx.new_page()
        errs = []
        page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        page.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        page.goto('http://127.0.0.1:%d/?test=1&nc=1261' % PORT, wait_until='load')
        page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        page.wait_for_timeout(500)
        # 저장 슬롯을 찾아 골드·스탯·레벨을 심습니다 (새로고침 없이 메뉴만 다시 그림)
        page.evaluate("""(o) => {
          const S = window.__SR;
          for (const k of Object.keys(localStorage)) {
            try {
              const v = JSON.parse(localStorage.getItem(k));
              if (v && (v.coins != null || v.stats)) {
                v.coins = o.coins; v.stats = o.stats;
                v.profile = Object.assign({}, v.profile, { level: 3, exp: 5 });
                localStorage.setItem(k, JSON.stringify(v));
              }
            } catch (e) {}
          }
        }""", {'coins': coins, 'stats': stats})
        page.reload(wait_until='load')
        page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        page.wait_for_timeout(900)
        page.evaluate("() => { document.querySelectorAll('.screen').forEach(s => s.classList.add('hidden')); document.querySelector('#menu').classList.remove('hidden'); }")
        page.wait_for_timeout(300)
        page.screenshot(path=os.path.join(OUT, '%s-%s.png' % (TAG, label)))
        # 넘침 검사
        info = page.evaluate("""() => {
          const r = (sel) => { const e = document.querySelector(sel); if (!e) return null;
            const b = e.getBoundingClientRect(); return { t: Math.round(b.top), b: Math.round(b.bottom), h: Math.round(b.height), w: Math.round(b.width) }; };
          const qs = ['.m-top', '.m-id', '#quick-up', '#promo-strip', '.m-opp', '#start-btn', '.m-actions'];
          const out = {}; qs.forEach(s => out[s] = r(s));
          out.win = { h: innerHeight, w: innerWidth };
          out.overflow = document.documentElement.scrollHeight - innerHeight;
          return out;
        }""")
        print(label, json.dumps(info, ensure_ascii=False), 'errs', errs[:3])
        # 1탭 강화 동작 확인 (390 정상 케이스에서만)
        if label == '390':
            before = page.evaluate("() => { const S = window.__SR; return S.save.stats.speed; }")
            page.click('#qu-row .qu-card[data-stat="speed"] .qu-btn')
            page.wait_for_timeout(400)
            after = page.evaluate("() => { const S = window.__SR; return { spd: S.save.stats.speed, coins: S.save.coins, btn: document.querySelector('#qu-row .qu-card[data-stat=\\\"speed\\\"] .qu-btn').outerHTML }; }")
            print('tap-upgrade', json.dumps({'before': before, 'after': after}, ensure_ascii=False), file=sys.stderr)
            page.screenshot(path=os.path.join(OUT, 'v1261-menu-390-after-tap.png'))
        ctx.close()
    browser.close()
