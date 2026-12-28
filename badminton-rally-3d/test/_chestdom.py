import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
PORT = 9473
P.serve(PORT)
STATE = """(() => { const k='courtsmash.save.v1'; let s={}; try { s = JSON.parse(localStorage.getItem(k)||'{}'); } catch(e) {}
  s.trophy = 520; s.coins = 1280; s.keys = 1;
  s.chests = { slots: [{type:'rare', state:'unlocking', endsAt: Date.now()+74000}, {type:'epic', state:'locked', endsAt:0}, {type:'wood', state:'ready', endsAt:0}, null], unlocking: 0, opened: 3 };
  localStorage.setItem(k, JSON.stringify(s)); })()"""
with sync_playwright() as p:
    br = P.launch(p)
    ctx = br.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.add_init_script(STATE)
    pg = ctx.new_page()
    pg.goto('http://127.0.0.1:9473/?test=1&nc=cd', wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try: pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=9000)
    except Exception: pass
    pg.wait_for_timeout(600)
    out = pg.evaluate("""() => { const b = document.querySelector('#chest-row .chest-slot'); const bb = b.getBoundingClientRect();
      const walk = (e, d) => { const q = e.getBoundingClientRect(); const cs = getComputedStyle(e);
        return { tag: e.tagName, cls: e.className && e.className.toString(), text: (e.children.length === 0 ? (e.textContent||'').trim().slice(0,10) : ''),
          r: [+(q.left-bb.left).toFixed(1), +(q.top-bb.top).toFixed(1), +q.width.toFixed(1), +q.height.toFixed(1)],
          pos: cs.position, z: cs.zIndex, fs: cs.fontSize, lh: cs.lineHeight, disp: cs.display, bg: cs.backgroundImage.slice(0,40), br: cs.borderRadius, ov: cs.overflow,
          before: getComputedStyle(e, '::before').content, after: getComputedStyle(e, '::after').content,
          kids: d > 0 ? Array.from(e.children).map((c) => walk(c, d-1)) : [] }; };
      return walk(b, 2); }""")
    print(json.dumps(out, ensure_ascii=False, indent=1)[:4000])
    br.close()
