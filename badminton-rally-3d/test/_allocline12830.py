"""v1.28.30 — 힙 할당 라인 단위 진단(CDP HeapProfiler positionTicks).

  python3 test/_allocline12830.py [frames]
"""
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9375
TICKBENCH = open('/workspace/work/badminton-rally-3d/badminton-rally-3d/test/_perf12821.py').read().split('TICKBENCH = r"""')[1].split('"""')[0]


def main():
    nframes = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    only = sys.argv[2] if len(sys.argv) > 2 else 'athlete.js'
    with sync_playwright() as p:
        P.serve(PORT)
        br = P.launch(p)
        ctx = br.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.25,
                             is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
        pg = ctx.new_page()
        pg.goto('http://127.0.0.1:%d/?test=1&nc=allocline' % PORT, wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(1.2); }")
        cdp = ctx.new_cdp_session(pg)
        cdp.send('HeapProfiler.enable')
        cdp.send('HeapProfiler.startSampling', {'samplingInterval': 512, 'includeObjectsCollectedByMajorGC': True, 'includeObjectsCollectedByMinorGC': True})
        pg.evaluate(TICKBENCH, nframes)
        prof = cdp.send('HeapProfiler.stopSampling')
        po = prof.get('profile', prof)
        rows = {}
        tot = 0
        stack = [po.get('head')]
        while stack:
            nd = stack.pop()
            if not nd:
                continue
            for ch in nd.get('children', []) or []:
                stack.append(ch)
            cf = nd.get('callFrame', {})
            url = (cf.get('url') or '').split('/')[-1].split('?')[0]
            fn = cf.get('functionName') or '(anon)'
            sz = nd.get('selfSize', 0)
            tot += sz
            if url != only:
                continue
            pts = nd.get('positionTicks') or []
            if pts and sz:
                tt = sum(p.get('ticks', 0) for p in pts) or 1
                for pt in pts:
                    k = (fn, pt.get('line', 0))
                    rows[k] = rows.get(k, 0) + sz * pt.get('ticks', 0) / tt
            else:
                k = (fn, cf.get('lineNumber', -1) + 1)
                rows[k] = rows.get(k, 0) + sz
        print('total KB/frame %.1f  (frames %d)' % (tot / 1024.0 / nframes, nframes))
        for (fn, ln), v in sorted(rows.items(), key=lambda kv: -kv[1])[:30]:
            print('%8.2f KB/f  %s @ athlete.js:%s' % (v / 1024.0 / nframes, fn, ln))
        br.close()


if __name__ == '__main__':
    main()
