"""v1.26.2 라이브 검증 — 실제 GitHub Pages URL에서 부팅·콘솔오류·스킨 전환·유지"""
import json, os, sys
from playwright.sync_api import sync_playwright

URL = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=1262'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
OUT = '/workspace/downloads'

report = {}
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)))
    page.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)
    page.goto(URL, wait_until='load', timeout=60000)
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=60000)
    page.wait_for_timeout(1200)
    report['boot'] = page.evaluate("() => window.__SR.courtSkin()")
    report['version'] = page.evaluate("() => document.querySelector('.m-foot span:last-child').textContent")
    shots = {}
    for skin in ('gym', 'beach', 'neon'):
        page.evaluate("(s) => window.__SR.courtSkin(s)", skin)
        page.evaluate("() => window.__SR.toMenu()")
        page.wait_for_timeout(450)
        page.screenshot(path=os.path.join(OUT, 'v1262-live-menu-%s.png' % skin))
        page.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); window.__SR.step(2.0); }")
        page.wait_for_timeout(400)
        page.screenshot(path=os.path.join(OUT, 'v1262-live-play-%s.png' % skin))
        shots[skin] = page.evaluate("() => ({ skin: window.__SR.courtSkin().skin, perf: window.__SR.perf().calls })")
        page.evaluate("() => window.__SR.toMenu()")
        page.wait_for_timeout(200)
    report['skins'] = shots
    # 새로고침 후 유지
    page.reload(wait_until='load')
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=60000)
    page.wait_for_timeout(900)
    report['afterReload'] = page.evaluate("() => window.__SR.courtSkin()")
    page.screenshot(path=os.path.join(OUT, 'v1262-live-reload.png'))
    report['errors'] = errs[:8]
    ctx.close(); browser.close()

print(json.dumps(report, ensure_ascii=False, indent=1))
with open(os.path.join(OUT, 'v1262-live-report.json'), 'w') as f:
    json.dump(report, f, ensure_ascii=False, indent=1)
