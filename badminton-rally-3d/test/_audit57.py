# -*- coding: utf-8 -*-
"""v1.28.57 — 전 화면 텍스트 클리핑/겹침/깨짐 점검 캡처 + 실측.
  python3 test/_audit57.py [390|320]
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
H = 844 if W == 390 else 568
PORT = 9474 + (0 if W == 390 else 1)
P.serve(PORT)
OUT = '/workspace/work/scratch57/ui57'
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/?test=1&nc=57audit' % PORT
STATE = """(() => { const k='courtsmash.save.v1'; let s={}; try { s = JSON.parse(localStorage.getItem(k)||'{}'); } catch(e) {}
  s.trophy = 520; s.coins = 1280; s.keys = 1;
  s.chests = { slots: [{type:'rare', state:'unlocking', endsAt: Date.now()+74000}, {type:'epic', state:'locked', endsAt:0}, {type:'wood', state:'ready', endsAt:0}, null], unlocking: 0, opened: 3 };
  localStorage.setItem(k, JSON.stringify(s)); })()"""

AUDIT = """() => {
  const vis = (el) => { const c = getComputedStyle(el); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) return false; const r = el.getBoundingClientRect(); return r.width > 1 && r.height > 1; };
  const out = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walker.nextNode())) {
    const t = n.textContent.trim(); if (!t) continue;
    const el = n.parentElement; if (!el || !vis(el)) continue;
    { const q = el.getBoundingClientRect(); const hx = q.left + q.width * 0.5, hy = q.top + q.height * 0.5;
      if (hx >= 0 && hy >= 0 && hx < innerWidth && hy < innerHeight) { const h = document.elementFromPoint(hx, hy); if (h && h !== el && !el.contains(h) && !h.contains(el) && !(h.id === 'scene' || h.closest && h.closest('#scene'))) continue; } }
    const range = document.createRange(); range.selectNodeContents(n);
    const rects = Array.from(range.getClientRects()); if (!rects.length) continue;
    const r = rects[0]; const c = getComputedStyle(el);
    let flag = '';
    if (r.right > innerWidth + 1 || r.left < -1) flag += 'OUTX ';
    if (r.bottom > innerHeight + 1 || r.top < -1) flag += 'OUTY ';
    let p = el;
    while (p && p !== document.body) {
      const pc = getComputedStyle(p);
      if (/hidden|clip/.test(pc.overflow + ' ' + pc.overflowX + ' ' + pc.overflowY) && !/auto|scroll/.test(pc.overflow + ' ' + pc.overflowX + ' ' + pc.overflowY)) {
        const pr = p.getBoundingClientRect();
        if (r.right > pr.right + 1.5 || r.left < pr.left - 1.5 || r.bottom > pr.bottom + 1.5 || r.top < pr.top - 1.5) {
          flag += 'CLIP[' + ((p.id || p.className || p.tagName) + '').slice(0, 22) + '] ';
          break;
        }
      }
      p = p.parentElement;
    }
    if (c.wordBreak === 'break-all') flag += 'BRKALL ';
    if (/[\\uFFFD\\u25A1]/.test(t)) flag += 'MOJI ';
    if (c.textOverflow === 'ellipsis' && el.scrollWidth > el.clientWidth + 1) flag += 'ELLIPS ';
    if (flag) out.push({ t: t.slice(0, 26), f: flag.trim(), r: [r.left | 0, r.top | 0, r.width | 0, r.height | 0], fs: c.fontSize });
  }
  // 텍스트 위에 다른 블록(배경 있는 장식 요소)이 덮고 있는지: 텍스트 rect 중심에서 elementFromPoint
  const cover = [];
  for (const e of document.querySelectorAll('small,em,b,span,p,button,label,strong,div')) {
    if (e.children.length > 0) continue;
    const t = (e.textContent || '').trim(); if (!t || t.length > 40) continue;
    if (!vis(e)) continue;
    const r = e.getBoundingClientRect();
    const pts = [[r.left + r.width * 0.5, r.top + r.height * 0.5], [r.left + r.width * 0.25, r.top + r.height * 0.5], [r.left + r.width * 0.75, r.top + r.height * 0.5]];
    let hit = 0;
    for (const [x, y] of pts) {
      if (x < 0 || y < 0 || x > innerWidth || y > innerHeight) continue;
      const h = document.elementFromPoint(x, y);
      if (h && h !== e && !e.contains(h) && !h.contains(e)) hit++;
    }
    if (hit >= 2) { const h = document.elementFromPoint(r.left + r.width * 0.5, r.top + r.height * 0.5);
      if (h && (h.id === 'scene' || (h.closest && h.closest('#scene')))) continue;
      cover.push({ t: t.slice(0, 20), by: h ? ((h.id || h.className || h.tagName) + '').slice(0, 24) : '-' }); }
  }
  // 잘림: overflow hidden/clip 인데 내용이 넘치는 텍스트 요소
  const clip = [];
  for (const e of document.querySelectorAll('*')) {
    const t = (e.textContent || '').trim(); if (!t || t.length > 60) continue; if (!vis(e)) continue;
    const c = getComputedStyle(e);
    if (!/hidden|clip/.test(c.overflow + c.overflowX + c.overflowY)) continue;
    if (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) {
      const q = e.getBoundingClientRect();
      clip.push({ t: t.slice(0, 24), cls: ((e.className || e.tagName) + '').slice(0, 26), sw: e.scrollWidth, cw: e.clientWidth, sh: e.scrollHeight, ch: e.clientHeight });
    }
  }
  return { out: out.slice(0, 24), cover: cover.slice(0, 24), clip: clip.slice(0, 30) };
}"""

with sync_playwright() as p:
    br = P.launch(p)
    ctx = br.new_context(viewport={'width': W, 'height': H}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.add_init_script(STATE)
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE, wait_until='load')
    pg.wait_for_timeout(700)
    pg.screenshot(path='%s/%d-00-splash.png' % (OUT, W))
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=9000)
    except Exception:
        pass
    pg.wait_for_timeout(700)

    def cap(name):
        pg.wait_for_timeout(320)
        r = pg.evaluate(AUDIT)
        pg.screenshot(path='%s/%d-%s.png' % (OUT, W, name))
        print('==', name, 'out=%d cover=%d' % (len(r['out']), len(r['cover'])))
        for o in r['out']:
            print('   OUT', json.dumps(o, ensure_ascii=False))
        for c in r.get('clip', []):
            print('   CLIP', json.dumps(c, ensure_ascii=False))

    cap('01-menu')
    # 트로피 로드 모달
    pg.evaluate("() => { const el = document.getElementById('trophy-strip'); if (el) el.click(); }")
    cap('02-trophyroad')
    pg.evaluate("() => { const ov = document.querySelector('.tro-modal, #trophy-road, #trod'); document.querySelectorAll('.overlay:not(.hidden) .ov-close, .overlay:not(.hidden) .kc-close').forEach((b) => b.click()); document.querySelectorAll('.overlay').forEach((o) => { if (o.id !== 'app') o.classList.add('hidden'); }); }")
    pg.wait_for_timeout(200)
    # 도전 모달
    pg.evaluate("() => { const el = document.getElementById('challenge-btn'); if (el && el.offsetParent !== null) el.click(); }")
    cap('03-challenge')
    pg.evaluate("() => { document.querySelectorAll('.overlay').forEach((o) => { if (o.id !== 'app') o.classList.add('hidden'); }); }")
    # 가방
    pg.evaluate("() => { const el = document.getElementById('bag-tab'); if (el) el.click(); }")
    cap('04-bag')
    pg.evaluate("() => { const b = document.getElementById('bag-body'); if (b) b.scrollTop = 0; }")
    # 스킬 카드 관리
    pg.evaluate("() => { const el = document.querySelector('[data-bag=\"skills\"]'); if (el) el.click(); }")
    cap('05-skills')
    pg.evaluate("() => { document.querySelectorAll('.overlay').forEach((o) => { if (o.id !== 'app') o.classList.add('hidden'); }); const b = document.getElementById('bag-back'); if (b) b.click(); }")
    pg.wait_for_timeout(200)
    # 열쇠·상자
    pg.evaluate("() => { const el = document.getElementById('chest-tab'); if (el) el.click(); }")
    cap('06-keychest')
    pg.evaluate("() => { document.querySelectorAll('.overlay').forEach((o) => { if (o.id !== 'app') o.classList.add('hidden'); }); }")
    # 설정
    pg.evaluate("() => { const el = document.getElementById('m-settings'); if (el) el.click(); }")
    cap('07-settings')
    pg.evaluate("() => { document.querySelectorAll('.overlay').forEach((o) => { if (o.id !== 'app') o.classList.add('hidden'); }); }")
    pg.wait_for_timeout(200)
    # 인게임 HUD
    pg.evaluate("""() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.5); S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show'); S.serve('long'); S.step(0.26); }""")
    cap('08-ingame')
    # 결과 화면: 강제로 경기 종료
    r = pg.evaluate("""() => { const S = window.__SR; try { S.end(true); S.step(0.4); return 'end'; } catch (e) { return 'err ' + e.message; } }""")
    print('  end hook:', r)
    cap('09-result')
    print('errs', errs[:4])
    br.close()
