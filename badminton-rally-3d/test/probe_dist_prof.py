# -*- coding: utf-8 -*-
"""v1.28.83 — dist 부팅 롱태스크 CPU 프로파일 (정체 함수 특정)"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9541
DIST = sys.argv[1] if len(sys.argv) > 1 else '/workspace/work/court-smash-dist'
import socketserver, threading, http.server
socketserver.TCPServer.allow_reuse_address = True
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
httpd = socketserver.TCPServer(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIST, **k))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/?nc=dp1' % PORT

with sync_playwright() as p:
    br = P.launch(p)
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    cdp = ctx.new_cdp_session(pg)
    cdp.send('Profiler.enable')
    cdp.send('Profiler.setSamplingInterval', {'interval': 1000})
    cdp.send('Profiler.start')
    pg.goto(URL, wait_until='commit', timeout=60000)
    time.sleep(14.0)
    t1 = time.time()
    try:
        prof = cdp.send('Profiler.stop')['profile']
        print('profiler stop blocked %.1fs' % (time.time() - t1))
        nodes = {n['id']: n for n in prof['nodes']}
        self_t = {}
        for sid, d in zip(prof['samples'], prof['timeDeltas']):
            n = nodes.get(sid)
            if not n: continue
            cf = n['callFrame']
            key = (cf.get('functionName') or '(anon)') + ' @ ' + str(cf.get('url', '')).split('/')[-1][:40] + ':' + str(cf.get('lineNumber')) + ':' + str(cf.get('columnNumber'))
            self_t[key] = self_t.get(key, 0) + d
        print('TOTAL ms:', round(sum(prof['timeDeltas']) / 1000.0))
        for k, v in sorted(self_t.items(), key=lambda x: -x[1])[:25]:
            print('%8.1f ms  %s' % (v / 1000.0, k))
        # 부모 체인 정보도: 가장 오래 걸린 노드 스택
        parent = {}
        for n in prof['nodes']:
            for c in n.get('children', []):
                parent[c] = n['id']
        top = max(self_t.items(), key=lambda x: x[1])[0]
        for sid, d in sorted(zip(prof['samples'], prof['timeDeltas']), key=lambda x: -x[1])[:1]:
            cur = sid
            for _ in range(14):
                n = nodes.get(cur); 
                if not n: break
                cf = n['callFrame']
                print('  stack:', (cf.get('functionName') or '(anon)'), str(cf.get('url', '')).split('/')[-1][:40], cf.get('lineNumber'), cf.get('columnNumber'))
                cur = parent.get(cur, 0)
    except Exception as ex:
        print('prof err', str(ex)[:200])
    ctx.close(); br.close()
