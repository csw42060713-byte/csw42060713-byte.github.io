# -*- coding: utf-8 -*-
"""v1.28.37 빠른 확인용 프로브 — 배지 가독성/잘림 · 가이드 아크 · 샷별 임팩트/궤적/타구음.

  python3 test/_probe12837.py
"""
import json
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
from PIL import Image

ROOT = P.ROOT
OUT = ROOT + '/downloads'
PORT = 9417


def lum(rgb):
    def f(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(rgb[0]) + 0.7152 * f(rgb[1]) + 0.0722 * f(rgb[2])


def contrast(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def rgb(s):
    s = s.strip()
    if s.startswith('#'):
        s = s[1:]
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
    nums = s[s.index('(') + 1:s.index(')')].split(',')[:3]
    return tuple(int(float(n)) for n in nums)


with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    errs = []
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.5, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto('http://127.0.0.1:%d/?test=1&nc=p37' % PORT, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(300)

    # ---------- 1. 스킨창 배지 ----------
    pg.evaluate("""() => {
      const S = window.__SR, sv = S.save;
      sv.coins = 2000; sv.owned = { frame: ['matte'], string: ['lime'], grip: ['black'], stencil: ['none'], charm: ['none'], effect: ['none'] };
      sv.bodies = ['power77']; sv.racket = { body: 'power77', frame: 'matte', string: 'lime', grip: 'black', stencil: 'none', charm: 'none', effect: 'none', initial: '' };
      S.ui.closeShop(); S.ui.openShop('frame'); S.render();
    }""")
    pg.wait_for_timeout(400)
    # 두 번째 카드까지 보이게 스크롤(프레임 탭: 매트블랙·스텔스카본·아크화이트·로열네이비·파이어레드·오닉스티타늄…)
    pg.evaluate("() => { const b = document.querySelector('#shop .shop-body'); if (b) b.scrollTop = 260; }")
    pg.wait_for_timeout(200)
    badges = pg.evaluate("""() => {
      const items = [...document.querySelectorAll('#shop .shop-item')];
      const out = [];
      for (const card of items) {
        const bd = card.querySelector('.si-badge'); if (!bd) continue;
        const r = bd.getBoundingClientRect(), cr = card.getBoundingClientRect();
        const cs = getComputedStyle(bd);
        const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
        const top = document.elementFromPoint(cx, cy);
        out.push({ name: (card.querySelector('.si-name') || {}).textContent, cls: bd.className, text: bd.textContent,
          color: cs.color, bg: cs.backgroundColor, z: cs.zIndex, fs: cs.fontSize,
          clipR: +(cr.right - r.right).toFixed(1), clipT: +(r.top - cr.top).toFixed(1), clipB: +(cr.bottom - r.bottom).toFixed(1),
          inCard: r.left >= cr.left - 0.5 && r.right <= cr.right + 0.5 && r.top >= cr.top - 0.5 && r.bottom <= cr.bottom + 0.5,
          w: +r.width.toFixed(1), h: +r.height.toFixed(1), topEl: top ? (top.className || top.tagName) : null, onBadge: top === bd });
      }
      const body = document.querySelector('#shop .shop-body').getBoundingClientRect();
      return { list: out, bodyTop: body.top, bodyBottom: body.bottom };
    }""")
    print('BADGES', json.dumps(badges, ensure_ascii=False))
    for it in badges['list']:
        cr = contrast(rgb(it['color']), rgb(it['bg']))
        print('  badge', it['name'], it['text'], 'contrast %.2f' % cr, 'inCard', it['inCard'], 'onBadge', it['onBadge'], it['w'], it['h'])
    pg.screenshot(path=OUT + '/probe12837-badges.png')
    pg.evaluate("() => window.__SR.ui.closeShop()")

    # ---------- 2. 가이드 아크 ----------
    arc = pg.evaluate("""() => {
      const S = window.__SR;
      S.start({ diff: 'mid', view: '3p' }); S.step(0.3);
      S.setupRally({ x: 0.6, y: 3.6, z: 2.0, vx: -0.4, vy: 1.5, vz: -5.2, from: 'ai', shots: 3, px: 0.2, pz: -2.6 });
      S.G.guide.on = true; S.G.guideLive = -1e9;
      for (let i = 0; i < 40; i++) S.tick(1 / 60);
      const on = { guide: S.guide(), arc: S.guideArc() };
      S.render();
      return on;
    }""")
    print('ARC ON', json.dumps(arc, ensure_ascii=False))
    pg.screenshot(path=OUT + '/probe12837-arc-3p.png')
    off = pg.evaluate("""() => {
      const S = window.__SR;
      S.G.guide.on = false;
      for (let i = 0; i < 3; i++) S.tick(1 / 60);
      return { arc: S.guideArc() };
    }""")
    print('ARC OFF', json.dumps(off, ensure_ascii=False))

    # ---------- 3. 샷별 임팩트/궤적 ----------
    SW = {
        'front': {'x': 0.2, 'y': 0.95, 'z': -1.25, 'vx': 0, 'vy': -0.4, 'vz': -0.9, 'from': 'ai', 'shots': 1, 'px': 0.2, 'pz': -1.2},
        'rear': {'x': 0.2, 'y': 1.55, 'z': -4.35, 'vx': 0, 'vy': -0.4, 'vz': -0.9, 'from': 'ai', 'shots': 1, 'px': 0.2, 'pz': -4.5},
        'def': {'x': 0.3, 'y': 1.15, 'z': -3.2, 'vx': 0, 'vy': -1.0, 'vz': -5.5, 'from': 'ai', 'shots': 1, 'px': 0.3, 'pz': -3.0},
    }

    def swipe(setup, length, steps, per, direction='up', start=(300, 600)):
        pg.evaluate("(o) => { const S = window.__SR; S.setupRally(o); window.__SR.G.lastShotInfo = null; }", setup)
        for _ in range(140):
            r = pg.evaluate("() => { const S = window.__SR; S.tick(1/60); const r = S.reach(); return r ? {ok: !!r.ok} : null; }")
            if r and r['ok']:
                break
        dx, dy = {'up': (0, -1), 'down': (0, 1), 'flat': (1, 0)}[direction]
        sx, sy = start
        pg.mouse.move(sx, sy)
        pg.mouse.down()
        for i in range(1, steps + 1):
            pg.mouse.move(sx + dx * length * i / steps, sy + dy * length * i / steps, steps=1)
            if i < steps and per > 0:
                pg.wait_for_timeout(per)
        pg.mouse.up()
        return pg.evaluate("""() => { const S = window.__SR; let shot = null;
          for (let i = 0; i < 30; i++) { S.tick(1 / 60); if (S.G.lastShotInfo && !shot) { shot = true; break; } }
          return { type: S.G.lastShotType, fx: S.shotFx() }; }""")

    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'rookie', view: '3p' }); S.step(0.4); document.querySelectorAll('#hud,.hud').forEach(e => e.style.display = 'none'); }")
    for nm, args in [('hairpin', (SW['front'], 90, 10, 25, 'up')), ('drop', (SW['rear'], 90, 10, 25, 'up')), ('clear', (SW['rear'], 400, 3, 0, 'up')),
                     ('cut', (SW['def'], 90, 10, 25, 'up')), ('smash', (SW['rear'], 400, 3, 0, 'down'))]:
        pg.evaluate("() => { const S = window.__SR; S.G.lastShotType = 'smash'; S.G.lastHit = 'ai'; }")
        r = swipe(*args)
        print('SHOT', nm, json.dumps(r, ensure_ascii=False))

    print('ERRS', errs[:5])
    b.close()
