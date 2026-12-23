import sys, json
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

P.serve(9347)
with sync_playwright() as p:
    b = P.launch(p)
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
    pg = ctx.new_page()
    pg.goto('http://127.0.0.1:9347/?test=1&nc=perf15', wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(400)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.5); }")
    print('game perf', pg.evaluate("() => window.__SR.perf()"))
    st = pg.evaluate("() => window.__SR.sceneStats()")
    print('sceneStats meshes/inst/verts', st['meshes'], st['inst'], st['verts'], st.get('groups') and [(g['key'][:40], g['n'], g['v']) for g in st['groups'][:8]])
    r = pg.evaluate("""() => { const S = window.__SR; const t0 = performance.now(); for (let i=0;i<30;i++) S.tick(1/60); const t1 = performance.now(); for (let i=0;i<30;i++) S.render(); const t2 = performance.now(); return { tickMs: +((t1-t0)/30).toFixed(2), renderMs: +((t2-t1)/30).toFixed(2) }; }""")
    print('timing', r)
    print('lights', pg.evaluate("""() => { const S = window.__SR; let L={}; const sc = S.body().root.parent; sc.traverse(o=>{ if(o.isLight) L[o.type]=(L[o.type]||0)+1; }); return L; }"""))
    print('casters', pg.evaluate("""() => { const S = window.__SR; const out={}; const sc = S.body().root.parent; sc.traverse(o=>{ if(o.isMesh && o.castShadow){ let k = o.name || 'unnamed'; const m=o.material; k = (o.userData.merged?'merged:':(o.userData.noMerge?'keep:':'')) + (m&&m.name||'') + '|' + (m&&m.color?m.color.getHexString():''); out[k]=(out[k]||0)+1; } }); return out; }"""))
    print('camera', pg.evaluate("() => { const c = window.__SR.body().root.parent; return null; }"))
    b.close()
