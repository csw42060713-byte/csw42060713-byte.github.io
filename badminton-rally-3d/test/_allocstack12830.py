"""v1.28.30 — 할당 상위 노드의 호출 체인과 자식 노드 확인."""
import sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
PORT = 9379
TICKBENCH = open('/workspace/work/badminton-rally-3d/badminton-rally-3d/test/_perf12821.py').read().split('TICKBENCH = r"""')[1].split('"""')[0]
nframes = 120
with sync_playwright() as p:
    P.serve(PORT); br = P.launch(p)
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.25, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.goto('http://127.0.0.1:%d/?test=1&nc=ast' % PORT, wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(1.2); }")
    cdp = ctx.new_cdp_session(pg)
    cdp.send('HeapProfiler.enable')
    cdp.send('HeapProfiler.startSampling', {'samplingInterval': 512, 'includeObjectsCollectedByMajorGC': True, 'includeObjectsCollectedByMinorGC': True})
    pg.evaluate(TICKBENCH, nframes)
    prof = cdp.send('HeapProfiler.stopSampling')
    po = prof.get('profile', prof)
    def nm(nd):
        cf = nd.get('callFrame', {})
        return '%s@%s:%d' % (cf.get('functionName') or '(anon)', (cf.get('url') or '').split('/')[-1].split('?')[0], cf.get('lineNumber', -1) + 1)
    print('=== top nodes (self KB/f) with path ===')
    out = []
    def walk(nd, path):
        cf = nd.get('callFrame', {})
        sz = nd.get('selfSize', 0)
        url = (cf.get('url') or '')
        p2 = path + ([nm(nd)] if ('athlete.js' in url or 'three.module' in url) else [])
        if sz >= 512 * 3:
            out.append((sz, nm(nd), ' < '.join(p2[-4:]), len(nd.get('positionTicks') or [])))
        for ch in nd.get('children', []) or []:
            walk(ch, p2)
    walk(po.get('head'), [])
    out.sort(reverse=True)
    for sz, n, path, np_ in out[:22]:
        print('%7.2f KB/f  %-28s  %s  [ticks %d]' % (sz / 1024.0 / nframes, n, path, np_))
    # _groundSoles 노드의 자식들
    def find(nd, acc):
        cf = nd.get('callFrame', {})
        if cf.get('functionName') == '_groundSoles' and (cf.get('url') or '').endswith('athlete.js'):
            acc.append(nd)
        for ch in nd.get('children', []) or []:
            find(ch, acc)
    acc = []
    find(po.get('head'), acc)
    for nd in acc:
        print('--- _groundSoles node self %.2f KB/f children:' % (nd.get('selfSize', 0) / 1024.0 / nframes))
        for ch in nd.get('children', []) or []:
            print('      child %-34s self %.2f KB/f  ticks %s' % (nm(ch), ch.get('selfSize', 0) / 1024.0 / nframes, (ch.get('positionTicks') or [])[:3]))
    br.close()
