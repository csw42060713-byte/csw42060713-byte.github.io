# -*- coding: utf-8 -*-
"""v1.28.83 — 부팅 CPU 프로파일(CDP Profiler)로 19초 롱태스크 정체 함수 찾기"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9536
URL_LOCAL = 'http://127.0.0.1:%d/?nc=cpup' % PORT
P.serve(PORT)
URL = sys.argv[1] if len(sys.argv) > 1 else URL_LOCAL
IF_LOCAL = URL.startswith('http://127.0.0.1')
OUT = '/workspace/work/scratch83'

with sync_playwright() as p:
    br = P.launch(p)
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    cdp = ctx.new_cdp_session(pg)
    cdp.send('Profiler.enable')
    cdp.send('Profiler.setSamplingInterval', {'interval': 2000})
    cdp.send('Profiler.start')
    t0 = time.time()
    try:
        pg.goto(URL, wait_until='commit', timeout=60000)
    except Exception as ex:
        print('goto err', ex)
    time.sleep(28)
    prof = cdp.send('Profiler.stop')['profile']
    nodes = {n['id']: n for n in prof['nodes']}
    self_t = {}
    dt = prof['timeDeltas']; samples = prof['samples']
    for sid, d in zip(samples, dt):
        n = nodes.get(sid)
        if not n: continue
        cf = n['callFrame']
        key = (cf.get('functionName') or '(anon)') + ' @ ' + str(cf.get('url', ''))[-60:] + ':' + str(cf.get('lineNumber'))
        self_t[key] = self_t.get(key, 0) + d
    top = sorted(self_t.items(), key=lambda x: -x[1])[:25]
    print('TOTAL samples (ms):', round(sum(dt) / 1000.0))
    for k, v in top:
        print('%8.1f ms  %s' % (v / 1000.0, k))
    try:
        print('state:', pg.evaluate("() => ({b: !!window.__SR_BOOTED, v: window.__SR && window.__SR.vrmState ? window.__SR.vrmState().status : null})"))
    except Exception as ex:
        print('eval state err', str(ex)[:100])
    ctx.close(); br.close()
