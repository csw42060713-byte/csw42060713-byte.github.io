"""v1.28.23 — 힙 할당 샘플링 라인 단위 진단(CDP HeapProfiler.startSampling → positionTicks)."""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9375
TICKBENCH = open('/workspace/work/badminton-rally-3d/badminton-rally-3d/test/_perf12821.py').read().split('TICKBENCH = r"""')[1].split('"""')[0]


def main():
    nframes = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    with sync_playwright() as p:
        P.serve(PORT)
        br = P.launch(p)
        ctx = br.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.25, is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
        pg = ctx.new_page()
        pg.goto('http://127.0.0.1:%d/?test=1&nc=alloc' % PORT, wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(1.2); }")
        cdp = ctx.new_cdp_session(pg)
        cdp.send('HeapProfiler.enable')
        cdp.send('HeapProfiler.startSampling', {'samplingInterval': 1024, 'includeObjectsCollectedByMajorGC': True, 'includeObjectsCollectedByMinorGC': True})
        pg.evaluate(TICKBENCH, nframes)
        prof = cdp.send('HeapProfiler.stopSampling')
        po = prof.get('profile', prof)
        nodes = {}
        def walk(nd):
            nodes[nd['id']] = nd
            for ch in nd.get('children', []) or []:
                walk(ch)
        walk(po['head'])
        agg = {}
        tot = 0
        for nd in nodes.values():
            cf = nd.get('callFrame', {})
            url = (cf.get('url') or '').split('/')[-1].split('?')[0]
            fn = cf.get('functionName') or '(anon)'
            sz = nd.get('selfSize', 0)
            k = '%s @ %s:%d' % (fn, url, cf.get('lineNumber', -1) + 1)
            agg[k] = agg.get(k, 0) + sz
            tot += sz
        rows2 = sorted(agg.items(), key=lambda kv: -kv[1])[:26]
        print('total KB', round(tot / 1024, 1), 'frames', nframes, 'KB/frame', round(tot / 1024 / nframes, 2))
        for k, v in rows2:
            print('%7.1f KB %5.1f%%  %s' % (v / 1024.0, 100.0 * v / max(1, tot), k))
        br.close()


if __name__ == '__main__':
    main()
