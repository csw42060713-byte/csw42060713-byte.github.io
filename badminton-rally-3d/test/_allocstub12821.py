"""v1.28.26 — 할당 출처 격리: CDP HeapProfiler.startSampling(interval) 로 구간별 총 할당 바이트 비교."""
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9377
TICKBENCH = open('/workspace/work/badminton-rally-3d/badminton-rally-3d/test/_perf12821.py').read().split('TICKBENCH = r"""')[1].split('"""')[0]


def total(prof):
    po = prof.get('profile', prof)
    tot = 0
    stack = [po.get('head')] if po.get('head') else []
    for nd in po.get('nodes', []) or []:
        stack.append(nd)
    rows = {}
    while stack:
        nd = stack.pop()
        if not nd:
            continue
        for ch in nd.get('children', []) or []:
            stack.append(ch)
        cf = nd.get('callFrame', {})
        url = (cf.get('url') or '').split('/')[-1].split('?')[0]
        k = '%s @ %s:%d' % (cf.get('functionName') or '(anon)', url, cf.get('lineNumber', -1) + 1)
        sz = nd.get('selfSize', 0)
        rows[k] = rows.get(k, 0) + sz
        tot += sz
    return tot, sorted(rows.items(), key=lambda kv: -kv[1])[:8]


def main():
    n = 150
    with sync_playwright() as p:
        P.serve(PORT)
        br = P.launch(p)
        ctx = br.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.25, is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
        pg = ctx.new_page()
        pg.goto('http://127.0.0.1:%d/?test=1&nc=stub' % PORT, wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(1.2); }")
        cdp = ctx.new_cdp_session(pg)
        cdp.send('HeapProfiler.enable')

        def measure(js_setup, label):
            pg.evaluate(js_setup)
            cdp.send('HeapProfiler.startSampling', {'samplingInterval': 1024, 'includeObjectsCollectedByMajorGC': True, 'includeObjectsCollectedByMinorGC': True})
            pg.evaluate(TICKBENCH, n)
            prof = cdp.send('HeapProfiler.stopSampling')
            tot, top = total(prof)
            print('%-10s %7.1f KB/frame | %s' % (label, tot / 1024.0 / n, ' · '.join('%s %.1f' % (k.split(' @ ')[0] + '@' + k.split(':')[-1], v / 1024.0 / n) for k, v in top[:5])))
            return tot / 1024.0 / n

        measure("() => {}", 'base')
        measure("() => { const b = window.__SR.body(); b.__gs = b._groundSoles; b._groundSoles = function(){}; }", 'noGS')
        measure("() => { const b = window.__SR.body(); b._groundSoles = b.__gs; b.__pf = b._pinFeet; b._pinFeet = function(){}; }", 'noPF')
        measure("() => { const b = window.__SR.body(); b._pinFeet = b.__pf; }", 'restore')
        br.close()


if __name__ == '__main__':
    main()
