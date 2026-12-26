import sys, os
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
PORT=9379
flags = sys.argv[1:]
with sync_playwright() as p:
    P.serve(PORT); br = P.launch(p)
    ctx = br.new_context(viewport={'width':390,'height':844}, device_scale_factor=1.25, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.goto('http://127.0.0.1:%d/?test=1&nc=probeF' % PORT, wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(1.2); }")
    cdp = ctx.new_cdp_session(pg); cdp.send('HeapProfiler.enable')
    pg.evaluate("""() => {
      const b = window.__SR.body();
      window.__st = { speed: 0, vx: 0, vz: 0, faceYaw: 0, ready: 1, crouch: 0.34, prep: 0, foot: { kind: 'idle', phase: 1, dx: 0, dz: 0, alt: 0, mag: 0, plant: 0 }, gaze: null };
      window.__b0 = (n) => { for (let i = 0; i < n; i++) b.update(1/60, window.__st); };
    }""")
    def sample(label, n=240):
        pg.evaluate("(n) => { window.__b0(Math.round(n/2)); }", n)
        cdp.send('HeapProfiler.startSampling', {'samplingInterval': 256, 'includeObjectsCollectedByMajorGC': True, 'includeObjectsCollectedByMinorGC': True})
        pg.evaluate("(n) => { window.__b0(n); }", n)
        prof = cdp.send('HeapProfiler.stopSampling')['profile']
        stack=[prof['head']]; rows={}; tot=0
        while stack:
            nd=stack.pop()
            for ch in nd.get('children',[]) or []: stack.append(ch)
            cf=nd.get('callFrame',{}); url=(cf.get('url') or '').split('/')[-1].split('?')[0]
            k='%s @ %s:%d' % (cf.get('functionName') or '(anon)', url, cf.get('lineNumber',-1)+1)
            rows[k]=rows.get(k,0)+nd.get('selfSize',0); tot+=nd.get('selfSize',0)
        print('%-10s %.1f KB/frame | %s' % (label, tot/1024.0/n, ' · '.join('%s %.1f' % (k.split(' @ ')[0], v/1024.0/n) for k,v in sorted(rows.items(), key=lambda kv:-kv[1])[:6])))
    for f in flags:
        if f != 'none': pg.evaluate("(f) => { window[f] = 1; }", f)
        sample(f)
    br.close()
