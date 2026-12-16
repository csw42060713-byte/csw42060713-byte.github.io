"""v1.27.0 디자인 리뉴얼 캡처 — 시작화면·인게임·결과화면·훈련 결과 (390×844 / 320×568)

  python3 test/cap1270.py            # 로컬
  python3 test/cap1270.py --live     # GitHub Pages 라이브 (?nocache=1270)

헤드리스 셸은 requestAnimationFrame 이 멈춰 있어(합성기 없음) 화면이 첫 프레임에 멈춥니다.
그래서 모든 장면은 window.__SR.step(초) 로 직접 프레임을 돌려 캡처합니다.

캡처: downloads/v1270-{menu,ingame,rally,result,result-bottom,result-rematch,trainend}-{390,320}.png
수치: 가로 넘침 / 하단 잘림 / 겹침 / 콘솔 오류
"""
import argparse
import json
import os
import socketserver
import threading
import time
import http.server

from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
OUT = '/workspace/downloads'
PORT = 9110
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')

ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
ap.add_argument('--tag', default='1270')
ap.add_argument('--play', type=float, default=8.0, help='결과 화면 전 봇 플레이 초')
ap.add_argument('--sizes', default='390,320')
args = ap.parse_args()

if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=%s&test=1' % args.tag
else:
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                                   lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    BASE = 'http://127.0.0.1:%d/?test=1&nc=%s' % (PORT, args.tag)

BOT = open(os.path.join(ROOT, 'test', '_bot.js'), encoding='utf-8').read()

METRICS = """() => {
  const r = (s) => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect();
    return { x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height),
             bottom: Math.round(b.bottom), right: Math.round(b.right) }; };
  const vw = innerWidth, vh = innerHeight;
  const vis = (s) => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect();
    return { top: Math.round(b.top), bottom: Math.round(b.bottom), inside: b.top >= -1 && b.bottom <= vh + 1 }; };
  const texts = [...document.querySelectorAll('#menu .m-brand h1, #menu .m-brand p, #menu .cta .pb-main, #menu .cta .pb-sub, #menu .m-tip, #menu .m-foot, #result .res-kicker, #result #res-title, #result .res-score, #result .res-sets, #result .dna-kicker, #result #dna-title')]
    .map((e) => { const cs = getComputedStyle(e); return { sel: (e.id ? '#' + e.id : e.tagName + '.' + (e.className || '')), text: (e.textContent || '').trim().slice(0, 44),
      font: cs.fontFamily.split(',')[0].replace(/"/g, ''), size: cs.fontSize, weight: cs.fontWeight, style: cs.fontStyle }; });
  const overflow = [...document.querySelectorAll('#menu *, #result *')].filter((e) => {
    const b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0 && (b.right > vw + 1 || b.left < -1);
  }).slice(0, 6).map((e) => e.tagName + '.' + (e.className || '') + ' right=' + Math.round(e.getBoundingClientRect().right));
  return { vw, vh, docScrollW: document.documentElement.scrollWidth, docScrollH: document.documentElement.scrollHeight,
    overflow,
    menu: { top: r('.m-top'), id: r('.m-id'), qu: r('#quick-up'), rm: r('#promo-strip'), diff: r('#diff-group'),
      cta: r('#start-btn'), act: r('.m-actions'), foot: r('.m-foot'), body: r('.m-body') },
    menuVis: { cta: vis('#start-btn'), act: vis('.m-actions'), foot: vis('.m-foot'), qu: vis('#quick-up'), rm: vis('#promo-strip') },
    result: { card: r('#result .overlay-card'), hero: r('.res-hero'), title: r('#res-title'), score: r('#res-score'),
      sets: r('#res-sets'), dna: r('#res-dna'), btns: r('#result .ov-btns'), online: r('#res-online'), cardImg: r('#res-card') },
    texts };
}"""

out = {}

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                          args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    sizes = [(390, 844, '390'), (320, 568, '320')]
    sizes = [s for s in sizes if s[2] in args.sizes.split(',')]
    for w, h, tag in sizes:
        errs = []
        c = b.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
        c.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
        pg = c.new_page()
        pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
        pg.on('console', lambda m: errs.append('console ' + m.text) if m.type == 'error' else None)
        pg.goto(BASE, wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.evaluate("() => window.__SR.step(1.8)")      # 로비 카메라·포즈 정착
        pg.wait_for_timeout(250)
        pg.screenshot(path=os.path.join(OUT, 'v%s-menu-%s.png' % (args.tag, tag)))
        m = pg.evaluate(METRICS)
        m['errors'] = errs[:4]
        out['menu-' + tag] = m

        # --- 인게임: 서브 대기 + 시합 시작 콜아웃 ---
        pg.evaluate("() => window.__SR.start({ diff: 'mid', view: '1p' })")
        pg.evaluate("() => window.__SR.step(0.4)")
        pg.wait_for_timeout(200)
        pg.screenshot(path=os.path.join(OUT, 'v%s-ingame-%s.png' % (args.tag, tag)))
        pg.evaluate("() => { const G = window.__SR.G; G.phase = 'serve'; }")
        pg.evaluate("() => { window.__SR.G.serveStart && window.__SR.G.serveStart(); }")

        # --- 랠리 ---
        t0 = time.time()
        while time.time() - t0 < args.play:
            pg.evaluate(BOT, {'n': 1, 'miss': 0.3, 'cap': 2})
            pg.evaluate("() => window.__SR.step(1 / 60)")
        pg.wait_for_timeout(150)
        pg.screenshot(path=os.path.join(OUT, 'v%s-rally-%s.png' % (args.tag, tag)))

        # --- 결과 화면 ---
        pg.evaluate("""() => {
          const G = window.__SR.G;
          G.match.points.me = 11; G.match.points.ai = 7; G.match.winner = 'me';
          G.match.sets = { me: 2, ai: 0 };
          G.match.setHistory = [{ me: 11, ai: 7 }, { me: 11, ai: 9 }];
          G.matchStats.hits = Math.max(G.matchStats.hits, 24);
          G.matchStats.perfect = Math.max(G.matchStats.perfect, 17);
          G.matchStats.rallyBest = Math.max(G.matchStats.rallyBest, 14);
          G.matchStats.winners = Math.max(G.matchStats.winners, 6);
          window.__SR.end();
        }""")
        pg.evaluate("() => window.__SR.step(0.3)")
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(OUT, 'v%s-result-%s.png' % (args.tag, tag)))
        out['result-' + tag] = pg.evaluate(METRICS)
        # 결과 화면 아래쪽(카드 이미지·버튼)
        pg.evaluate("() => { const c = document.querySelector('#result .overlay-card'); c.scrollTop = c.scrollHeight; }")
        pg.wait_for_timeout(350)
        pg.screenshot(path=os.path.join(OUT, 'v%s-result-bottom-%s.png' % (args.tag, tag)))

        # --- 1:1 재대결 안내가 붙은 결과 화면 ---
        pg.evaluate("""() => {
          const O = window.__ONLINE;
          O.state = 'over'; O.willing = { me: false, peer: false }; O._round = 1;
          O._onMsg('rematch', { r: 1 });
        }""")
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT, 'v%s-result-rematch-%s.png' % (args.tag, tag)))
        out['rematch-' + tag] = pg.evaluate("""() => {
          const n = document.getElementById('res-online').getBoundingClientRect();
          const b = document.querySelector('#result .ov-btns').getBoundingClientRect();
          return { noteTop: Math.round(n.top), noteBottom: Math.round(n.bottom), btnsTop: Math.round(b.top),
                   overlap: n.bottom > b.top + 1, text: document.getElementById('res-online').textContent.trim().slice(0, 60) };
        }""")

        # --- 훈련 결과 ---
        pg.evaluate("() => { document.getElementById('result').classList.add('hidden'); window.__SR.train('rookie'); }")
        pg.evaluate("() => window.__SR.step(0.6)")
        pg.evaluate(BOT, {'n': 1, 'miss': 0.2, 'cap': 3})
        pg.evaluate("() => window.__SR.step(0.2)")
        pg.evaluate("() => window.__SR.trainEnd('clear')")
        pg.evaluate("() => window.__SR.step(0.2)")
        pg.wait_for_timeout(450)
        pg.screenshot(path=os.path.join(OUT, 'v%s-trainend-%s.png' % (args.tag, tag)))
        out['trainend-' + tag] = pg.evaluate("() => { const c = document.querySelector('#trainend .overlay-card'); const b = c.getBoundingClientRect(); return { w: Math.round(b.width), h: Math.round(b.height), top: Math.round(b.top), vh: innerHeight }; }")

        out['errors-' + tag] = errs[:6]
        out['frame-' + tag] = pg.evaluate("() => (window.__SR.G.frames || 0) === 0 ? 'static' : 'animating'")
        c.close()
    b.close()

print(json.dumps(out, ensure_ascii=False, indent=1))
