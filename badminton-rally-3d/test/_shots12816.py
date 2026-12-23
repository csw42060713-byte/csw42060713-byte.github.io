"""v1.28.16 레이아웃 넘침 점검 + 필수 캡처"""
import http.server, socketserver, threading, os, json
from playwright.sync_api import sync_playwright
ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9197
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')
socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT), lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?test=1' % PORT

OVER = """() => {
  const off = [];
  for (const el of document.querySelectorAll('body *')) {
    const st = getComputedStyle(el); if (st.display === 'none' || st.visibility === 'hidden' || st.opacity === '0') continue;
    const r = el.getBoundingClientRect(); if (r.width <= 0 || r.height <= 0) continue;
    if (r.right > innerWidth + 1 || r.left < -1) off.push({ id: (el.id || (typeof el.className === 'string' ? el.className : '') || el.tagName).slice(0, 30), l: +r.left.toFixed(1), r: +r.right.toFixed(1) });
    if (off.length > 6) break;
  }
  return { sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, off };
}"""

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    for w, h in ((390, 844), (320, 568)):
        ctx = browser.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
        page = ctx.new_page()
        errs = []
        page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        page.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        page.goto(BASE, wait_until='load', timeout=60000)
        page.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        page.wait_for_timeout(700)
        res = {}
        page.evaluate("() => { window.__SR.step(0.08); }")
        page.wait_for_timeout(120)
        res['menu'] = page.evaluate(OVER)
        if w == 390:
            page.screenshot(path=os.path.join(OUT, 'v12816-start-390.png'))
        # 강화 화면
        page.click('#growth-btn'); page.wait_for_timeout(250)
        res['grow'] = page.evaluate(OVER)
        if w == 390:
            page.screenshot(path=os.path.join(OUT, 'v12816-upgrade-390.png'))
        page.click('#grow-back'); page.wait_for_timeout(150)
        # 스킬 모달
        page.click('#growth-btn'); page.wait_for_timeout(150); page.click('#skill-open'); page.wait_for_timeout(200)
        res['skills'] = page.evaluate(OVER)
        page.click('#sk-close'); page.wait_for_timeout(100); page.click('#grow-back'); page.wait_for_timeout(100)
        # 훈련장 모달
        page.click('#train-open'); page.wait_for_timeout(200)
        res['train'] = page.evaluate(OVER)
        if w == 390:
            page.screenshot(path=os.path.join(OUT, 'v12816-train-modal-390.png'))
        page.click('#tr-close'); page.wait_for_timeout(100)
        # 상자 열기 모달
        page.evaluate("() => { const S = window.__SR; S.chests.unlock(0); S.chests.finish(0); }")
        page.wait_for_timeout(150)
        page.click('#chest-row .chest-slot[data-slot="0"]'); page.wait_for_timeout(250)
        res['chestopen'] = page.evaluate(OVER)
        if w == 390:
            page.screenshot(path=os.path.join(OUT, 'v12816-chest-open-390.png'))
        page.click('#chest-ok'); page.wait_for_timeout(150)
        # 결과 창 (승리 + 상자): 11점 단판에서 'me' 11득점
        page.evaluate("""() => { const S = window.__SR; S.rival({ id: 'r1', name: '망포 체육관 신입', tag: 'D조', emoji: '🐣', style: 'defender', diff: 'rookie', reward: 50, line: 'x' });
          S.setTrophy(440); S.step(0.3);
          for (let i = 0; i < 11; i++) { S.award('me', 'IN'); S.step(0.45); }
          S.step(1.4); }""")
        page.wait_for_timeout(400)
        res['result'] = page.evaluate(OVER)
        res['resultShown'] = page.evaluate("() => !document.getElementById('result').classList.contains('hidden')")
        if w == 390:
            page.screenshot(path=os.path.join(OUT, 'v12816-result-390.png'))
            # 상세 펼침
            page.click('#res-detail-toggle'); page.wait_for_timeout(200)
            res['resultDetail'] = page.evaluate(OVER)
            page.screenshot(path=os.path.join(OUT, 'v12816-result-detail-390.png'))
        # 발사기 실행 화면 캡처 (드롭 발사 직후 + 머신이 보이게)
        page.evaluate("() => { const S = window.__SR; S.toMenu(); S.ui.showTrainEnd(false); S.ui.hideResult(); S.feeder.start('drop'); S.step(0.2); }")
        page.evaluate("() => { const S = window.__SR; for (let i = 0; i < 200 && S.feeder.state() && S.feeder.state().launches < 1; i++) S.step(1/60); S.step(0.3); S.ui.hint(''); }")
        page.wait_for_timeout(150)
        res['feeder'] = page.evaluate(OVER)
        if w == 390:
            page.screenshot(path=os.path.join(OUT, 'v12816-feeder-390.png'))
        # 1회 성공시키고 결과 1장까지
        fin = page.evaluate("""() => { const S = window.__SR; S.trainHit(); S.trainHit(); S.trainHit();
          S.feeder.end('quit'); return { k: document.getElementById('te-kicker').textContent, t: document.getElementById('te-title').textContent, g: document.getElementById('te-grid').textContent }; }""")
        page.wait_for_timeout(200)
        res['feederend'] = page.evaluate(OVER)
        if w == 390:
            page.screenshot(path=os.path.join(OUT, 'v12816-feeder-end-390.png'))
        print(w, h, json.dumps({k: (v if k in ('resultShown', 'fin') else {'sw': v['sw'], 'cw': v['cw'], 'off': v['off']}) for k, v in res.items()}, ensure_ascii=False), fin)
        print('errs', errs[:5])

        print('errs', errs[:5])
        ctx.close()
    browser.close()
