"""v1.28.30 — 할당 출처 격리: athlete 프로토타입 메서드를 잠시 비활성화하고 총 할당량 비교."""
import sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
PORT = 9378
TICKBENCH = open('/workspace/work/badminton-rally-3d/badminton-rally-3d/test/_perf12821.py').read().split('TICKBENCH = r"""')[1].split('"""')[0]

def total_kb(ctx, pg, n=150):
    cdp = ctx.new_cdp_session(pg)
    cdp.send('HeapProfiler.enable')
    cdp.send('HeapProfiler.startSampling', {'samplingInterval': 1024, 'includeObjectsCollectedByMajorGC': True, 'includeObjectsCollectedByMinorGC': True})
    pg.evaluate(TICKBENCH, n)
    prof = cdp.send('HeapProfiler.stopSampling')
    cdp.detach()
    po = prof.get('profile', prof)
    tot = 0; rows = {}
    stack = [po.get('head')]
    while stack:
        nd = stack.pop()
        if not nd: continue
        for ch in nd.get('children', []) or []: stack.append(ch)
        cf = nd.get('callFrame', {}); sz = nd.get('selfSize', 0); tot += sz
        if sz:
            k = '%s @ %s:%d' % (cf.get('functionName') or '(anon)', (cf.get('url') or '').split('/')[-1].split('?')[0], cf.get('lineNumber', -1) + 1)
            rows[k] = rows.get(k, 0) + sz
    return tot / 1024.0 / n, sorted(rows.items(), key=lambda kv: -kv[1])[:6]

with sync_playwright() as p:
    P.serve(PORT); br = P.launch(p)
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.25, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.goto('http://127.0.0.1:%d/?test=1&nc=iso' % PORT, wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(1.2); }")
    base, rows = total_kb(ctx, pg)
    print('BASE %.2f KB/f' % base); [print('   %6.1f  %s' % (v/1024.0/150, k)) for k, v in rows]
    # 웜업 후 각 메서드 비활성화
    for name in ('_groundSoles',):
        pg.evaluate("""(nm) => { const S = window.__SR; const A = Object.getPrototypeOf(S.body()); if (!A.__orig) A.__orig = {};
            if (!A.__orig[nm]) A.__orig[nm] = A[nm]; const o = A.__orig[nm];
            if (nm === '_groundSoles') A[nm] = function(){};
            else if (nm === '_feet') A[nm] = function(){};
            else if (nm === '_pinFeet') A[nm] = function(){};
            else if (nm === '_swingPose') A[nm] = function(){ return {}; };
        }""", name)
        kb, rows = total_kb(ctx, pg)
        print('without %-12s %.2f KB/f (delta %+.2f)' % (name, kb, kb - base))
        print('   top:', ' | '.join('%s %.1f' % (k.split(' @ ')[0], v/1024.0/150) for k, v in rows[:4]))
        pg.evaluate("(nm) => { const A = Object.getPrototypeOf(window.__SR.body()); A[nm] = A.__orig[nm]; }", name)
    br.close()
