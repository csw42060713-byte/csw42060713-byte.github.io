import sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops, ImageStat
import _playlib as P

P.serve(9348)
with sync_playwright() as p:
    b = P.launch(p)
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.0, is_mobile=True, has_touch=True, locale='ko-KR')
    pg = ctx.new_page()
    pg.goto('http://127.0.0.1:9348/?test=1&nc=lightexp', wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(400)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.5); }")
    pg.evaluate("() => { document.querySelectorAll('.hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,#hud,.toast,#toast,.guide,.hint').forEach(e=>{ if(e) e.style.display='none'; }); }")
    pg.evaluate("() => window.__SR.render()")
    pg.screenshot(path=P.ROOT + '/downloads/tmp-light-base.png')
    info = pg.evaluate("""() => { const S = window.__SR; const sc = S.body().root.parent; const out = []; sc.traverse(o => { if (o.isPointLight) out.push({ x: o.position.x, y: o.position.y, z: o.position.z, i: o.intensity, vis: o.visible }); }); return out; }""")
    print('points', info)
    pg.evaluate("""() => { const S = window.__SR; const sc = S.body().root.parent; sc.traverse(o => { if (o.isPointLight && Math.abs(o.position.z) > 10) o.visible = false; if (o.isPointLight && Math.abs(o.position.y - 7.5) < 0.2) o.visible = false; }); }""")
    pg.evaluate("() => window.__SR.render()")
    pg.screenshot(path=P.ROOT + '/downloads/tmp-light-nowash.png')
    a = Image.open(P.ROOT + '/downloads/tmp-light-base.png').convert('RGB')
    c = Image.open(P.ROOT + '/downloads/tmp-light-nowash.png').convert('RGB')
    diff = ImageChops.difference(a, c)
    st = ImageStat.Stat(diff)
    print('diff mean', [round(x, 2) for x in st.mean], 'max', [x[1] for x in st.extrema])
    b.close()
