# -*- coding: utf-8 -*-
"""v1.28.83 — SW 업그레이드(v1.28.81 -> v1.28.82) 재방문 충돌 재현 테스트
   OLD(1.28.81 dist)로 방문해 SW 캐시 설치 → 서버를 NEW(1.28.82 dist)로 교체 → reload(1차, 2차) 관찰
"""
import json, os, sys, time, socketserver, threading, http.server
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9544
OLD = '/workspace/work/tmp_oldcm/court-smash'
NEW = '/workspace/work/court-smash-dist'
STATE = {'dir': OLD}

socketserver.ThreadingTCPServer.allow_reuse_address = True
class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def __init__(self, *a, **k):
        super().__init__(*a, directory=STATE['dir'], **k)
httpd = Srv(('127.0.0.1', PORT), Q)
threading.Thread(target=httpd.serve_forever, daemon=True).start()

URL = 'http://127.0.0.1:%d/' % PORT
INIT = "window.__LT=[]; try{new PerformanceObserver(l=>{for(const e of l.getEntries()) window.__LT.push([Math.round(e.startTime),Math.round(e.duration)])}).observe({entryTypes:['longtask']})}catch(e){}"

def probe(pg, tag):
    t0 = time.time()
    errs = []
    pg.on('console', lambda m: errs.append('console: ' + m.text[:160]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
    try:
        pg.reload(wait_until='commit', timeout=60000)
    except Exception as ex:
        print(tag, 'reload err', str(ex)[:120])
    # 30초까지 1초마다 상태
    st = None
    for i in range(40):
        time.sleep(1.0)
        try:
            st = pg.evaluate("""() => ({now: Math.round(performance.now()), b: !!window.__SR_BOOTED, w: !!window.__SR_WARM_DONE,
                 sp: !!(window.__SPLASH && (window.__SPLASH.closed || window.__SPLASH.hidden)), v: window.__SR && window.__SR.vrmState ? window.__SR.vrmState().status : null,
                 ctl: !!(navigator.serviceWorker && navigator.serviceWorker.controller), sbt: document.querySelectorAll('.sbt-top').length,
                 lt: (window.__LT || []).slice(-3)})""")
        except Exception as ex:
            st = {'err': str(ex)[:100]}
        if isinstance(st, dict) and st.get('sp') and st.get('v') in ('ready', 'error'):
            break
    print(tag, round(time.time() - t0, 1), json.dumps(st))
    print(tag, 'ERRS', errs[:5])
    return st, errs

with sync_playwright() as p:
    br = P.launch(p)
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    ctx.add_init_script(INIT)
    pg = ctx.new_page()
    pg.goto(URL, wait_until='commit', timeout=60000)
    # SW 설치·활성 대기
    for i in range(60):
        time.sleep(1.0)
        try:
            sw = pg.evaluate("async () => { const r = await navigator.serviceWorker.getRegistrations(); const c = navigator.serviceWorker.controller; const ks = await caches.keys(); return { n: r.length, active: r[0] && r[0].active ? r[0].active.scriptURL : null, ctl: !!c, keys: ks }; }")
        except Exception as ex:
            sw = {'err': str(ex)[:80]}
        if isinstance(sw, dict) and sw.get('ctl'):
            break
    print('OLD visited; SW:', json.dumps(sw))
    # 서버를 NEW 로 교체 (배포 시뮬레이션)
    STATE['dir'] = NEW
    print('--- deploy NEW, reload #1')
    probe(pg, 'R1')
    print('--- reload #2')
    probe(pg, 'R2')
    try:
        sw2 = pg.evaluate("async () => { const r = await navigator.serviceWorker.getRegistrations(); const ks = await caches.keys(); return { active: r[0] && r[0].active ? r[0].active.scriptURL : null, keys: ks }; }")
        print('SW after:', json.dumps(sw2))
    except Exception as ex:
        print('sw2 err', ex)
    ctx.close(); br.close()
