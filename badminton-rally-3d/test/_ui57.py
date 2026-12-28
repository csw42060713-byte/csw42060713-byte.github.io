# -*- coding: utf-8 -*-
"""v1.28.57 — 전 화면 텍스트 클리핑 점검용 캡처 + 오버플로/겹침 실측."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
PORT = 9472
P.serve(PORT)
OUT = '/workspace/work/scratch57/ui57'
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/?test=1&nc=57ui' % PORT
STATE = """(() => { const k='courtsmash.save.v1'; let s={}; try { s = JSON.parse(localStorage.getItem(k)||'{}'); } catch(e) {}
  s.trophy = 520; s.coins = 1280; s.keys = 1;
  s.chests = { slots: [{type:'rare', state:'unlocking', endsAt: Date.now()+74000}, {type:'epic', state:'locked', endsAt:0}, {type:'wood', state:'ready', endsAt:0}, null], unlocking: 0, opened: 3 };
  localStorage.setItem(k, JSON.stringify(s)); })()"""
with sync_playwright() as p:
    br = P.launch(p)
    for w, h in ((390, 844), (320, 568)):
        ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.add_init_script(STATE)
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE, wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        try:
            pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=9000)
        except Exception:
            pass
        pg.wait_for_timeout(700)
        pg.screenshot(path=OUT + '/menu-%d.png' % w)
        # 상자 슬롯 텍스트 rect
        r = pg.evaluate("""() => Array.from(document.querySelectorAll('#chest-row .chest-slot')).map((b) => {
          const bb = b.getBoundingClientRect();
          const out = { text: b.innerText.replace(/\\n/g,'|'), r: [bb.x|0, bb.y|0, bb.width|0, bb.height|0], kids: [] };
          b.querySelectorAll('small,em,.cs-key').forEach((e) => { const q = e.getBoundingClientRect(); const cs = getComputedStyle(e);
            out.kids.push({ t: e.textContent, r: [(q.left-bb.left)|0,(q.top-bb.top)|0, q.width|0, q.height|0], fs: cs.fontSize, ov: e.scrollWidth > e.clientWidth + 1, clip: (q.bottom > bb.bottom - 1 || q.right > bb.right + 1 || q.left < bb.left - 1) }); });
          return out; })""")
        print(w, json.dumps(r, ensure_ascii=False))
        print(w, 'errs', errs[:3])
        ctx.close()
    br.close()
