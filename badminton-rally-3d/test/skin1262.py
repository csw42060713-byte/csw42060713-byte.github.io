"""v1.26.2 — 코트 스킨(체육관·해변·나이트 네온) 캡처·검증

  python3 test/skin1262.py [tag]
  - 스킨 전환 → 메뉴/경기(3p·1p·고공) 캡처, 콘솔 오류, 드로우콜
  - 320×568 메뉴 오버플로, 경기 설정 시트 스킨 카드
  - localStorage 유지(새로고침 후 스킨 복원)
"""
import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9118
OUT = '/workspace/downloads'
TAG = sys.argv[1] if len(sys.argv) > 1 else 'now'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'

socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                               lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

report = {'skins': {}, 'errors': [], 'layout': {}, 'persist': {}}

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                    args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                          '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                                  is_mobile=True, has_touch=True, locale='ko-KR')
        page = ctx.new_page()
        errs = []
        page.on('pageerror', lambda e: errs.append(str(e)))
        page.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)
        page.goto('http://127.0.0.1:%d/?test=1&nc=1262' % PORT, wait_until='load')
        page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        page.wait_for_timeout(800)

        # 0) 부팅 상태
        report['boot'] = page.evaluate("() => window.__SR.courtSkin()")

        for skin in ('gym', 'beach', 'neon'):
            got = page.evaluate("(id) => window.__SR.courtSkin(id)", skin)
            page.evaluate("() => window.__SR.toMenu()")
            page.wait_for_timeout(420)
            page.screenshot(path=os.path.join(OUT, 'v1262-%s-menu-%s.png' % (TAG, skin)))
            # 시작 화면 상단 칩
            chip = page.evaluate("() => { const a=document.querySelector('#m-court-name'), b=document.querySelector('#m-court-ico'); return {name: a && a.textContent, ico: b && b.textContent}; }")
            # 경기 화면 3인칭
            page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(2.2); }")
            page.wait_for_timeout(320)
            page.screenshot(path=os.path.join(OUT, 'v1262-%s-play3p-%s.png' % (TAG, skin)))
            perf = page.evaluate("() => window.__SR.perf()")
            # 1인칭
            page.evaluate("() => { window.__SR.view('1p'); window.__SR.step(0.4); }")
            page.wait_for_timeout(260)
            page.screenshot(path=os.path.join(OUT, 'v1262-%s-play1p-%s.png' % (TAG, skin)))
            page.evaluate("() => window.__SR.view('3p')")
            # 고공 클리어 — 셔틀콕이 밝은 배경 위에 있을 때 시인성
            page.evaluate("""() => {
              const S = window.__SR;
              document.querySelector('#hud').classList.add('hidden');
              S.setupRally({ x: 0.1, y: 3.4, z: 0.6, vx: 0, vy: 0.2, vz: 3.2, px: 0.0, pz: -2.7 });
            }""")
            page.evaluate("() => { const P = window.__SR.state().p; window.__SR.camAt(P.x, 1.15, P.z - 3.4, 0.1, 3.0, 3.4, 52); }")
            page.screenshot(path=os.path.join(OUT, 'v1262-%s-high-%s.png' % (TAG, skin)))
            page.evaluate("() => document.querySelector('#hud').classList.remove('hidden')")
            report['skins'][skin] = {'set': got, 'chip': chip, 'perf': perf}
            page.evaluate("() => window.__SR.toMenu()")
            page.wait_for_timeout(240)

        # 설정 시트(스킨 카드) 캡처
        page.evaluate("() => { document.querySelector('#m-settings').click(); }")
        page.wait_for_timeout(360)
        page.screenshot(path=os.path.join(OUT, 'v1262-%s-setup.png' % TAG))
        report['setup'] = page.evaluate("""() => {
          const box = document.querySelector('#skin-group');
          const opts = box ? [...box.querySelectorAll('[data-skin]')] : [];
          const r = document.querySelector('#setup .overlay-card').getBoundingClientRect();
          return { count: opts.length, ids: opts.map(o => o.dataset.skin), on: (box.querySelector('.skin-opt.on')||{}).dataset ?
            box.querySelector('.skin-opt.on').dataset.skin : null,
            card: { y: +r.y.toFixed(0), h: +r.height.toFixed(0), scrollH: document.querySelector('#setup .overlay-card').scrollHeight,
                    vh: window.innerHeight } };
        }""")
        # 스킨 카드 탭 → 전환 + 토스트
        page.evaluate("() => { document.querySelector('[data-skin=\\\"beach\\\"]').click(); }")
        page.wait_for_timeout(300)
        report['tapBeach'] = page.evaluate("() => window.__SR.courtSkin()")
        page.screenshot(path=os.path.join(OUT, 'v1262-%s-setup-beach.png' % TAG))
        page.evaluate("() => document.querySelector('#setup-close').click()")
        page.wait_for_timeout(200)

        # 320×568 오버플로
        page.set_viewport_size({'width': 320, 'height': 568})
        page.evaluate("() => window.__SR.toMenu()")
        page.wait_for_timeout(500)
        page.screenshot(path=os.path.join(OUT, 'v1262-%s-menu-320.png' % TAG))
        report['layout']['320'] = page.evaluate("""() => {
          const d = document.documentElement, b = document.body;
          const btns = ['#start-btn', '.m-actions', '#m-court', '#m-settings'].map(k => {
            const e = document.querySelector(k); if (!e) return [k, null];
            const r = e.getBoundingClientRect(); return [k, { y: +r.y.toFixed(0), h: +r.height.toFixed(0), bottom: +r.bottom.toFixed(0), w: +r.width.toFixed(0) }];
          });
          return { docOverflow: Math.max(d.scrollWidth - d.clientWidth, d.scrollHeight - d.clientHeight),
                   bodyOverflow: Math.max(b.scrollWidth - window.innerWidth, b.scrollHeight - window.innerHeight),
                   items: btns, menuH: document.querySelector('#menu').getBoundingClientRect().height };
        }""")
        page.evaluate("() => { document.querySelector('#m-settings').click(); }")
        page.wait_for_timeout(300)
        page.screenshot(path=os.path.join(OUT, 'v1262-%s-setup-320.png' % TAG))
        page.evaluate("() => document.querySelector('#setup-close').click()")

        # 유지(localStorage) — 새로고침 후에도 해변
        page.set_viewport_size({'width': 390, 'height': 844})
        page.reload(wait_until='load')
        page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        page.wait_for_timeout(900)
        report['persist'] = page.evaluate("() => ({ now: window.__SR.courtSkin(), ls: JSON.parse(localStorage.getItem('smashrally3d.save.v1')||'{}').settings })")
        page.screenshot(path=os.path.join(OUT, 'v1262-%s-reload-%s.png' % (TAG, report['persist'].get('now', {}).get('skin') if isinstance(report['persist'].get('now'), dict) else 'x')))
        report['errors'] = errs[:10]
        ctx.close()
        browser.close()

run()
print(json.dumps(report, ensure_ascii=False, indent=1))
with open(os.path.join(OUT, 'v1262-%s-report.json' % TAG), 'w') as f:
    json.dump(report, f, ensure_ascii=False, indent=1)
