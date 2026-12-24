"""v1.28.26 — 실제 rAF 루프 프레임 타임 실측(일반 · CDP CPU 4x 스로틀) + DOM 리플로우 카운트.

  python3 test/_frames12826.py [root=badmin-rally-3d 폴더] [tag] [rate=1,4]
"""
import json
import statistics
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9378
ROOT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else P.ROOT
TAG = sys.argv[2] if len(sys.argv) > 2 else 'after'
RATES = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else [1, 4]

import http.server, socketserver, threading, functools

SAMPLER = """() => {
  window.__ft = []; window.__last = null; window.__stop = false;
  const loop = () => {
    const now = performance.now();
    if (window.__last != null) window.__ft.push(now - window.__last);
    window.__last = now;
    if (!window.__stop) requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
}"""


def stats(a):
    s = sorted(a)
    q = lambda p: round(s[min(len(s) - 1, int(p * len(s)))], 1)
    return {'n': len(s), 'p50': q(0.5), 'p95': q(0.95), 'p99': q(0.99), 'max': round(s[-1], 1), 'mean': round(sum(s) / len(s), 1),
            'gt20': sum(1 for x in a if x > 20), 'gt33': sum(1 for x in a if x > 33.3), 'gt50': sum(1 for x in a if x > 50)}


def main():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    out = {'root': ROOT, 'tag': TAG, 'rows': {}}
    with sync_playwright() as p:
        p_ = P  # reuse launcher settings
        br = p_.launch(p) if False else None
        # 스로틀마다 새 브라우저 세션
        for rate in RATES:
            b = p.chromium.launch(executable_path=P.EXE, env=dict(__import__('os').environ, LD_LIBRARY_PATH=P.LIB),
                                  args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
            ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.25, is_mobile=True, has_touch=True, locale='ko-KR')
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            cdp = ctx.new_cdp_session(pg)
            cdp.send('Emulation.setCPUThrottlingRate', {'rate': rate})
            cdp.send('Performance.enable')
            pg.goto('http://127.0.0.1:%d/index.html?nc=%s%d' % (PORT, TAG, rate), wait_until='load')
            pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=60000)
            pg.wait_for_timeout(600)
            pg.evaluate("() => { window.__SR.start({ diff: 'mid', view: '3p' }); }")
            pg.wait_for_timeout(800)
            m0 = {m['name']: m['value'] for m in cdp.send('Performance.getMetrics')['metrics']}
            pg.evaluate(SAMPLER)
            pg.wait_for_timeout(5000)
            pg.evaluate("() => { window.__stop = true; }")
            ft = pg.evaluate("() => window.__ft")
            m1 = {m['name']: m['value'] for m in cdp.send('Performance.getMetrics')['metrics']}
            st = stats(ft)
            st['layoutCount'] = m1.get('LayoutCount', 0) - m0.get('LayoutCount', 0)
            st['layoutDur_ms'] = round((m1.get('LayoutDuration', 0) - m0.get('LayoutDuration', 0)) * 1000, 1)
            st['recalcStyle'] = m1.get('RecalcStyleCount', 0) - m0.get('RecalcStyleCount', 0)
            st['scriptDur_ms'] = round((m1.get('ScriptDuration', 0) - m0.get('ScriptDuration', 0)) * 1000, 1)
            st['taskDur_ms'] = round((m1.get('TaskDuration', 0) - m0.get('TaskDuration', 0)) * 1000, 1)
            st['jsHeapKB'] = round((m1.get('JSHeapUsedSize', 0)) / 1024, 0)
            st['pace'] = pg.evaluate("() => { const S = window.__SR; return { dpr: S.G.dpr, shadowOff: !!S.G.shadowOff, view: S.G.view, phase: S.G.phase }; }")
            st['errs'] = errs[:3]
            out['rows']['cpu%d' % rate] = st
            b.close()
    print(json.dumps(out, ensure_ascii=False))
    json.dump(out, open('/workspace/downloads/v12826-frames-%s.json' % TAG, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
