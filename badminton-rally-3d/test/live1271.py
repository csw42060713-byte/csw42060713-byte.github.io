"""v1.27.1 라이브 검증 — GitHub Pages(?nocache=1272) 390×844 · 320×568
  · 버전 v1.27.1 · 콘솔/페이지 오류 0 · 가로 넘침 0 · 서브 착지 유효 박스 · 캡처
"""
import json, os
from playwright.sync_api import sync_playwright

BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=1272&test=1'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
OUT = '/workspace/downloads'

def run(p, w, h):
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = browser.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    page.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    page.goto(BASE, wait_until='load', timeout=60000)
    page.wait_for_function('() => window.__SR_BOOTED === true', timeout=60000)
    page.wait_for_timeout(1000)
    rep = {}
    rep['version'] = page.evaluate("() => document.querySelector('.m-foot span:last-child').textContent")
    rep['menuOverflow'] = page.evaluate("() => ({ sw: document.documentElement.scrollWidth, cw: window.innerWidth })")
    page.screenshot(path=os.path.join(OUT, 'v1271-live-menu-%d.png' % w))
    page.evaluate("() => { window.__SR.start({ diff: 'rookie', view: '3p' }); window.__SR.step(0.4); }")
    page.wait_for_timeout(200)
    rep['ingameOverflow'] = page.evaluate("() => ({ sw: document.documentElement.scrollWidth, cw: window.innerWidth })")
    # 서브 3회: 유효 대각 서비스 박스 안 착지
    serves = page.evaluate("""() => {
      const S = window.__SR, G = S.G, lim = S.serveBoxLim(), out = [];
      S.setDiff('rookie');
      for (let i = 0; i < 3; i++) {
        S.score(i % 2, i % 3);
        S.testServe('me'); S.step(1.2);
        const btn = document.querySelector(i % 2 === 0 ? '#serve-short' : '#serve-long');
        const b = S.bounds();
        btn.click();
        const s = G.sh;
        const r = S.phys.settleShot({ x: s.x, y: s.y, z: s.z }, { vx: s.vx, vy: s.vy, vz: s.vz }, { dt: 1 / 120, maxT: 8 });
        const code = G.match.serveLandingFault(r.landX, r.landZ, 'me');
        out.push({ code, landed: r.landed, hitNet: r.hitNet, tape: r.tape, x: +r.landX.toFixed(2), z: +r.landZ.toFixed(2), bounds: b });
      }
      return out;
    }""")
    rep['serves'] = serves
    page.wait_for_timeout(150)
    page.screenshot(path=os.path.join(OUT, 'v1271-live-ingame-%d.png' % w))
    rep['errors'] = errs[:6]
    ctx.close(); browser.close()
    return rep

with sync_playwright() as p:
    report = {'390x844': run(p, 390, 844), '320x568': run(p, 320, 568)}
print(json.dumps(report, ensure_ascii=False, indent=1))
with open(os.path.join(OUT, 'v1271-live-report.json'), 'w') as f:
    json.dump(report, f, ensure_ascii=False, indent=1)
ok = True
for k, v in report.items():
    good = (v['version'].strip() == 'v1.28.0' and v['errors'] == [] and v['menuOverflow']['sw'] == v['menuOverflow']['cw']
            and v['ingameOverflow']['sw'] == v['ingameOverflow']['cw']
            and all(x['code'] is None and x['landed'] and not x['hitNet'] and not x['tape'] for x in v['serves']))
    print(('PASS ' if good else 'FAIL ') + k)
    ok = ok and good
raise SystemExit(0 if ok else 1)
