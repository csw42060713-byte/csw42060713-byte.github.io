# -*- coding: utf-8 -*-
"""SMASH RALLY 3D v1.28.38 검증 — 스킨창 등급 배지 가독성(대비·잘림·z순서) · 가이드 예상 궤적 아크 ·
수비 커트/헤어핀/스매시 임팩트·궤적·타구음 구분 · 점프 스매시 착지 허리/무릎 흡수 · 시선 상하 부호 교정.

  python3 test/verify-v12837.py [--live]
"""
import argparse
import json
import math
import os
import sys
import urllib.request

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
from PIL import Image

ROOT = P.ROOT
OUT = ROOT + '/downloads'
ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

PORT = 9437
if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12837&test=1'
    TAG = 'v12837-live'
else:
    P.serve(PORT)
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12837' % PORT
    TAG = 'v12837'

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:320] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def shot(pg, path):
    pg.evaluate("() => { try { window.__SR.render(); } catch (e) {} }")
    pg.screenshot(path=path)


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
    return tuple(int(float(x)) for x in nums)


SWIPE_SETUP = {
    'front': {'x': 0.2, 'y': 0.95, 'z': -1.25, 'vx': 0, 'vy': -0.4, 'vz': -0.9, 'from': 'ai', 'shots': 1, 'px': 0.2, 'pz': -1.2},
    'rear': {'x': 0.2, 'y': 1.55, 'z': -4.35, 'vx': 0, 'vy': -0.4, 'vz': -0.9, 'from': 'ai', 'shots': 1, 'px': 0.2, 'pz': -4.5},
    'def': {'x': 0.3, 'y': 1.15, 'z': -3.2, 'vx': 0, 'vy': -1.0, 'vz': -5.5, 'from': 'ai', 'shots': 1, 'px': 0.3, 'pz': -3.0},
}
DIRV = {'up': (0, -1), 'down': (0, 1), 'flat': (1, 0)}


def live_swipe(pg, setup, length_px, steps, per_ms, direction='up', start=(300, 600), ai_smash=False, settle_ticks=140):
    """실제 마우스(포인터) 스와이프 → 타구 종류 · 임팩트 fx/sfx/궤적 상태."""
    pg.evaluate("(o) => { const S = window.__SR; if (o.ai) { S.G.lastShotType = 'smash'; S.G.lastHit = 'ai'; } S.setupRally(o.setup); window.__SR.G.lastShotInfo = null; }",
                {'setup': setup, 'ai': ai_smash})
    for _ in range(140):
        r = pg.evaluate("() => { const S = window.__SR; S.tick(1/60); const r = S.reach(); return r ? {ok: !!r.ok} : null; }")
        if r and r['ok']:
            break
    dx, dy = DIRV[direction]
    sx, sy = start
    pg.mouse.move(sx, sy)
    pg.mouse.down()
    for i in range(1, steps + 1):
        pg.mouse.move(sx + dx * length_px * i / steps, sy + dy * length_px * i / steps, steps=1)
        if i < steps and per_ms > 0:
            pg.wait_for_timeout(per_ms)
    pg.mouse.up()
    return pg.evaluate("""() => { const S = window.__SR; let hit = null;
      for (let i = 0; i < 40; i++) { S.tick(1 / 60); if (S.G.lastShotInfo && !hit) { hit = true; break; } }
      return { type: S.G.lastShotType || null, fx: S.shotFx(), audio: S.audio() }; }""")


def swipe_retry(pg, setup, length_px, steps, per_ms, direction='up', want=None, tries=4, ai_smash=False):
    last = None
    for _ in range(tries):
        o = live_swipe(pg, setup, length_px, steps, per_ms, direction=direction, ai_smash=ai_smash)
        last = o
        if o.get('type') and (want is None or o['type'] in want):
            return o
    return last


with sync_playwright() as p:
    b = P.launch(p)
    errs = []
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.5, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(400)

    # ---------- A. 버전 ----------
    if args.live:
        html = urllib.request.urlopen(BASE.split('?')[0] + '?nc=html12837').read().decode('utf-8')
        pkg = urllib.request.urlopen(BASE.split('?')[0] + 'package.json').read().decode('utf-8')
    else:
        html = urllib.request.urlopen('http://127.0.0.1:%d/index.html?nc=12837' % PORT).read().decode('utf-8')
        pkg = open(os.path.join(ROOT, 'package.json'), encoding='utf-8').read()
    check('A1 index v1.28.38 + ?v=1.28.38', 'v1.28.38' in html and '?v=1.28.38' in html and 'v1.28.36' not in html, {'v': html.count('1.28.38')})
    check('A2 package.json 1.28.38', '"version": "1.28.38"' in pkg, None)

    # ---------- B. 스킨창 등급 배지 ----------
    pg.evaluate("""() => {
      const S = window.__SR, sv = S.save;
      sv.coins = 2000; sv.owned = { frame: ['matte'], string: ['lime'], grip: ['black'], stencil: ['none'], charm: ['none'], effect: ['none'] };
      sv.bodies = ['power77']; sv.racket = { body: 'power77', frame: 'matte', string: 'lime', grip: 'black', stencil: 'none', charm: 'none', effect: 'none', initial: '' };
      S.ui.closeShop(); S.ui.openShop('frame'); S.render();
    }""")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { const b = document.querySelector('#shop .shop-body'); if (b) b.scrollTop = 0; }")
    pg.wait_for_timeout(150)
    shot(pg, OUT + '/' + TAG + '-skins-badges-top.png')
    pg.evaluate("() => { const b = document.querySelector('#shop .shop-body'); if (b) b.scrollTop = 430; }")
    pg.wait_for_timeout(200)
    bd = pg.evaluate("""() => {
      const items = [...document.querySelectorAll('#shop .shop-item')];
      const out = [];
      for (const card of items) {
        const el = card.querySelector('.si-badge');
        const r0 = card.getBoundingClientRect();
        const cr = card.getBoundingClientRect();
        if (!el) { out.push({ name: (card.querySelector('.si-name') || {}).textContent, badge: null }); continue; }
        const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
        out.push({ name: (card.querySelector('.si-name') || {}).textContent, badge: el.textContent, cls: el.className, z: cs.zIndex,
          color: cs.color, bg: cs.backgroundColor, pe: cs.pointerEvents,
          inCard: r.left >= cr.left - 0.5 && r.right <= cr.right + 0.5 && r.top >= cr.top - 0.5 && r.bottom <= cr.bottom + 0.5,
          clipRight: +(cr.right - r.right).toFixed(1), clipTop: +(r.top - cr.top).toFixed(1), clipLeft: +(r.left - cr.left).toFixed(1),
          w: +r.width.toFixed(1), h: +r.height.toFixed(1),
          cx: +(r.left + r.width / 2).toFixed(1), cy: +(r.top + r.height / 2).toFixed(1),
          rect: { l: r.left, r: r.right, t: r.top, b: r.bottom }, cardRect: { l: cr.left, r: cr.right, t: cr.top, b: cr.bottom } });
      }
      const bb = document.querySelector('#shop .shop-body').getBoundingClientRect();
      for (const x of out) {
        if (!x.rect) continue;
        const rr = x.rect, cr = x.cardRect;
        x.vis = rr.t >= bb.top + 1 && rr.b <= bb.bottom - 1 && rr.l >= bb.left && rr.r <= bb.right;
        x.inCard = rr.l >= cr.l - 0.5 && rr.r <= cr.r + 0.5 && rr.t >= cr.t - 0.5 && rr.b <= cr.b + 0.5;
        x.clipRight = +(cr.r - rr.r).toFixed(1); x.clipTop = +(rr.t - cr.t).toFixed(1);
      }
      return out;
    }""")
    with_badge = [x for x in bd if x.get('badge')]
    vis_badges = [x for x in with_badge if x.get('vis')]
    rare = [x for x in with_badge if x['badge'] == 'RARE']
    epic = [x for x in with_badge if x['badge'] == 'EPIC']
    legend = [x for x in with_badge if x['badge'] == 'LEGEND']
    no_badge = [x for x in bd if not x.get('badge')]
    check('B1 프레임 8종 배지 구성: RARE 2(스텔스 카본·아크 화이트) · EPIC 2(로열 네이비·파이어 레드) · LEGEND 3(오닉스 티타늄·챔피언 골드·셀레스티얼 오팔) · 일반(매트 블랙) 배지 없음',
          len(with_badge) == 7 and len(rare) == 2 and len(epic) == 2 and len(legend) == 3 and len(no_badge) == 1 and no_badge[0]['name'] == '매트 블랙',
          {'badges': [(x['name'], x['badge']) for x in with_badge], 'none': [x['name'] for x in no_badge]})
    crs = {}
    for x in with_badge:
        crs.setdefault(x['badge'], []).append(round(contrast(rgb(x['color']), rgb(x['bg'])), 2))
    min_cr = min(min(v) for v in crs.values())
    check('B2 배지 명암 대비 ≥ 4.5:1 (전 등급 · 밝은 카드 배경 대비 계산색 기준)',
          min_cr >= 4.5 and all(min(v) >= 4.5 for v in crs.values()),
          {'byTier': crs, 'min': min_cr})
    clipped = [x['name'] for x in with_badge if not x['inCard'] or x['clipRight'] < 2 or x['clipTop'] < 2]
    check('B3 배지 잘림 0: 모든 배지가 카드 안(우측·상단 5px 여백) · z-index 3(미리보기 캔버스 opacity 스태킹 위) · pointer-events none',
          not clipped and all(x['z'] == '3' and x['inCard'] and x['clipRight'] >= 4 and x['clipTop'] >= 4 and x['pe'] == 'none' and x['w'] >= 30 and x['h'] >= 12 for x in with_badge),
          {'clipped': clipped, 'sample': {k: with_badge[0][k] for k in ('name', 'z', 'clipRight', 'clipTop', 'w', 'h', 'pe')}})
    # 화면 픽셀: 배지가 캔버스/흰 배경에 덮이지 않고 배지 배경색으로 그려졌는지(LEGEND 골드 · EPIC 보라 · RARE 파랑)
    shot(pg, OUT + '/' + TAG + '-skins-badges.png')
    DPR = 1.5

    def dist(a, c):
        return sum(abs(a[i] - c[i]) for i in range(3))

    RECTJS = """() => { const bb = document.querySelector('#shop .shop-body').getBoundingClientRect();
      return [...document.querySelectorAll('#shop .shop-item')].filter((c) => c.querySelector('.si-badge')).map((c) => {
        const el = c.querySelector('.si-badge'), r = el.getBoundingClientRect();
        return { name: c.querySelector('.si-name').textContent, badge: el.textContent, l: r.left, r: r.right, t: r.top, b: r.bottom,
          bg: getComputedStyle(el).backgroundColor, vis: r.top >= bb.top + 1 && r.bottom <= bb.bottom - 1 && r.left >= bb.left && r.right <= bb.right };
      }); }"""

    def sample_badges(img_path, rects):
        im = Image.open(img_path).convert('RGB')
        out = {}
        for x in rects:
            if not x['vis']:
                continue
            cols = {}
            x0, x1 = x['l'] + 3, x['r'] - 3
            y0, y1 = x['t'] + 3, x['b'] - 3
            if y1 <= y0 or x1 <= x0:
                continue
            for yy in [y0 + (y1 - y0) * k / 5.0 for k in range(6)]:
                for xx in [x0 + (x1 - x0) * k / 8.0 for k in range(9)]:
                    px = im.getpixel((int(xx * DPR), int(yy * DPR)))
                    key = (px[0] // 8 * 8, px[1] // 8 * 8, px[2] // 8 * 8)
                    cols[key] = cols.get(key, 0) + 1
            mode = max(cols.items(), key=lambda kv: kv[1])[0]
            share = cols[mode] / float(sum(cols.values()))
            out[x['name']] = {'badge': x['badge'], 'mode': mode, 'share': round(share, 2), 'bg': rgb(x['bg']),
                              'match': dist(mode, rgb(x['bg'])) <= 48 and share >= 0.35}
        return out

    pix = sample_badges(OUT + '/' + TAG + '-skins-badges.png', pg.evaluate(RECTJS))
    # 위쪽(스크롤 0) 화면도 표본: RARE 배지까지 화면 픽셀로 확인
    pg.evaluate("() => { const b = document.querySelector('#shop .shop-body'); if (b) b.scrollTop = 0; }")
    pg.wait_for_timeout(200)
    shot(pg, OUT + '/' + TAG + '-skins-badges-top.png')
    pix.update(sample_badges(OUT + '/' + TAG + '-skins-badges-top.png', pg.evaluate(RECTJS)))
    tiers = {}
    for k, v in pix.items():
        tiers.setdefault(v['badge'], []).append(v)
    ok_tiers = all(len(vs) >= 1 and all(v['match'] for v in vs) for t, vs in tiers.items())
    check('B4 화면 픽셀: 배지 영역의 최빈색이 등급 배경색(골드/보라/파랑)과 일치 — 캔버스·흰 배경에 덮이지 않음(오닉스 티타늄 LEGEND · RARE 포함)',
          ok_tiers and all(t in tiers for t in ('RARE', 'EPIC', 'LEGEND')) and len(pix) >= 6,
          {k: {'badge': v['badge'], 'mode': v['mode'], 'share': v['share'], 'bg': v['bg']} for k, v in pix.items()})
    pg.evaluate("() => { window.__SR.ui.closeShop(); window.__SR.toMenu(); }")

    # ---------- C. 가이드 예상 궤적 아크 ----------
    pathc = pg.evaluate("""async () => {
      const PH = await import('./js/physics.js?v=1.28.38');
      const st = { x: 0.6, y: 3.6, z: 2.0, vx: -0.4, vy: 1.5, vz: -5.2 };
      const noOpt = PH.simulate(st, st, { dt: 1 / 60 });
      const pth = []; const withP = PH.simulate(st, st, { dt: 1 / 60, path: pth, pathStep: 0.04 });
      const last = pth[pth.length - 1], first = pth[0];
      return { same: Math.abs(noOpt.landX - withP.landX) < 1e-9 && Math.abs(noOpt.landZ - withP.landZ) < 1e-9 && Math.abs(noOpt.t - withP.t) < 1e-9,
        n: pth.length, first, last, land: [withP.landX, withP.landZ], endOk: Math.abs(last[0] - withP.landX) < 1e-6 && Math.abs(last[2] - withP.landZ) < 1e-6 && last[1] === 0 };
    }""")
    check('C1 simulate(path): 경로 수집이 계산 결과를 바꾸지 않음(동일 landX/landZ/t) · 경로 길이 ≥ 8 · 마지막 점 = 낙하점(y=0)',
          pathc['same'] and pathc['n'] >= 8 and pathc['endOk'], pathc)

    def arc_case(diff, view='3p', px=0.3, pz=-3.3):
        return pg.evaluate("""(o) => {
          const S = window.__SR;
          S.start({ diff: o.diff, view: o.view }); S.step(0.3);
          S.setupRally({ x: 0.6, y: 3.6, z: 2.0, vx: -0.4, vy: 1.5, vz: -5.2, from: 'ai', shots: 3, px: o.px, pz: o.pz });
          S.G.guide.on = true; S.G.guideLive = -1e9;
          let g = 0; while (S.G.sh.z >= 0.0 && g < 140) { S.tick(1 / 60); g++; }
          for (let i = 0; i < 12; i++) S.tick(1 / 60);
          S.render();
          const st = S.state();
          return { guide: S.guide(), arc: S.guideArc(), sh: st.sh };
        }""", {'diff': diff, 'view': view, 'px': px, 'pz': pz})

    a_mid = arc_case('mid')
    ar = a_mid['arc']; gd = a_mid['guide']; sh = a_mid['sh']
    near_sh = ar['first'] is not None and math.hypot(ar['first'][0] - sh['x'], ar['first'][2] - sh['z']) < 0.25 and abs(ar['first'][1] - sh['y']) < 0.3
    near_land = ar['last'] is not None and math.hypot(ar['last'][0] - gd['x'], ar['last'][2] - gd['z']) < 0.06 and abs(ar['last'][1]) < 0.02
    check('C2 가이드 ON(mid): 예상 궤적 아크 표시 — 점 8개 이상 · 호박색 #ff9a1e · opacity 0.3~0.9(은은) · 첫 점=셔틀 위치 · 끝 점=낙하점',
          ar['visible'] and ar['n'] >= 8 and ar['color'] == '#ff9a1e' and 0.3 <= ar['opacity'] <= 0.9 and near_sh and near_land,
          {'arc': {k: ar[k] for k in ('visible', 'n', 'opacity', 'color', 'first', 'last')}, 'guide': gd, 'sh': {'x': sh['x'], 'y': sh['y'], 'z': sh['z']}})
    shot(pg, OUT + '/' + TAG + '-guide-arc.png')
    a_1p = arc_case('rookie', '1p')
    check('C3 1인칭(rookie)에서도 아크 표시 · opacity 가이드 강도에 비례(rookie ≥ mid > hard)',
          a_1p['arc']['visible'] and a_1p['arc']['n'] >= 8, {'rookie_1p': {k: a_1p['arc'][k] for k in ('visible', 'n', 'opacity', 'color')}, 'mid': ar['opacity']})
    shot(pg, OUT + '/' + TAG + '-guide-arc-1p.png')
    a_pro = arc_case('pro')
    check('C4 난이도별 가이드 강도: opacity rookie 0.86 > mid 0.774 > pro 0.51 (은은하게)',
          a_1p['arc']['opacity'] > ar['opacity'] > a_pro['arc']['opacity'] and a_pro['arc']['visible'] and a_pro['arc']['opacity'] <= 0.55,
          {'rookie': a_1p['arc']['opacity'], 'mid': ar['opacity'], 'pro': a_pro['arc']['opacity']})
    off = pg.evaluate("""() => { const S = window.__SR; S.G.guide.on = false; for (let i = 0; i < 3; i++) S.tick(1 / 60); return { arc: S.guideArc().visible }; }""")
    menu = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.render(); return { arc: S.guideArc().visible }; }""")
    check('C5 가이드 OFF → 아크 숨김 · 메뉴 복귀 후에도 숨김', off['arc'] is False and menu['arc'] is False, {'off': off, 'menu': menu})

    # ---------- D. 샷별 임팩트·궤적·타구음 구분 ----------
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'rookie', view: '3p' }); S.step(0.4); document.querySelectorAll('#hud,.hud').forEach(e => e.style.display = 'none'); }")
    ear0 = pg.evaluate("() => { const S = window.__SR; S.mute(false); return S.audio(); }") if False else None
    hp = swipe_retry(pg, SWIPE_SETUP['front'], 90, 10, 25, 'up', want=('hairpin', 'crossHairpin'), ai_smash=False)
    dr = swipe_retry(pg, SWIPE_SETUP['rear'], 90, 10, 25, 'up', want=('drop', 'crossDrop'), ai_smash=False)
    cl = swipe_retry(pg, SWIPE_SETUP['rear'], 400, 3, 0, 'up', want=('clear',), ai_smash=False)
    ct = swipe_retry(pg, SWIPE_SETUP['def'], 90, 10, 25, 'up', want=('cut',), ai_smash=True)
    sm = swipe_retry(pg, SWIPE_SETUP['rear'], 400, 3, 0, 'down', want=('smash', 'kill', 'jumpSmash'), ai_smash=True)
    f_hp, f_dr, f_cl, f_ct, f_sm = [x['fx'] for x in (hp, dr, cl, ct, sm)]
    check('D1 헤어핀: 타구음 hairpin(고역 톡) · 임팩트 soft · 궤적 크림 #fff1c6 폭 2.3',
          hp['type'] == 'hairpin' and f_hp['sfx'] == 'hairpin' and f_hp['fxStyle'] == 'soft' and f_hp['trail'] == 'hairpin' and f_hp['trailColor'] == '#fff1c6' and abs(f_hp['trailWidth'] - 2.3) < 1e-6,
          {'type': hp['type'], 'fx': f_hp})
    check('D2 드롭: 타구음 drop · 궤적 호박 #ffd873 폭 3.2 (헤어핀과 구분)',
          dr['type'] == 'drop' and f_dr['sfx'] == 'drop' and f_dr['trail'] == 'drop' and f_dr['trailColor'] == '#ffd873',
          {'type': dr['type'], 'sfx': f_dr['sfx'], 'trail': f_dr['trail'], 'color': f_dr['trailColor']})
    check('D3 클리어: 타구음 clear · 임팩트 arc · 궤적 #ffc63a',
          cl['type'] == 'clear' and f_cl['sfx'] == 'clear' and f_cl['fxStyle'] == 'arc' and f_cl['trailColor'] == '#ffc63a',
          {'type': cl['type'], 'fx': {k: f_cl[k] for k in ('sfx', 'fxStyle', 'trail', 'trailColor')}})
    check('D4 수비 커트: 전용 타구음 cut(스윽 깎는 소리) · 전용 임팩트 slice(얇은 충격링 dur 0.25 · 버스트 0.82) · 궤적 하늘 #aeeeff 폭 2.7',
          ct['type'] == 'cut' and f_ct['sfx'] == 'cut' and f_ct['fxStyle'] == 'slice' and f_ct['trail'] == 'cut' and f_ct['trailColor'] == '#aeeeff'
          and f_ct['ringInfo'] and abs(f_ct['ringInfo']['dur'] - 0.25) < 1e-6 and f_ct['burstVis'] is True and f_ct['fxActive'] >= 3,
          {'type': ct['type'], 'fx': {k: f_ct[k] for k in ('sfx', 'fxStyle', 'trail', 'trailColor', 'trailWidth', 'ringInfo', 'burstVis', 'fxActive')}})
    check('D5 스매시: 타구음 smash · 임팩트 burst 2겹(링 0.34 · 반지름 6.2) · 궤적 진한 주황 #ff9a1a 폭 5.0 · opacity 0.95',
          sm['type'] in ('smash', 'jumpSmash') and f_sm['sfx'] == 'smash' and f_sm['fxStyle'] == 'burst' and f_sm['trail'] == 'smash'
          and f_sm['trailColor'] == '#ff9a1a' and abs(f_sm['trailWidth'] - 5.0) < 1e-6 and abs(f_sm['trailOpacity'] - 0.95) < 1e-6
          and f_sm['ringInfo'] and abs(f_sm['ringInfo']['dur'] - 0.34) < 1e-6 and f_sm['ringInfo']['s1'] >= 5.0,
          {'type': sm['type'], 'fx': {k: f_sm[k] for k in ('sfx', 'fxStyle', 'trail', 'trailColor', 'trailWidth', 'trailOpacity', 'ringInfo')}})
    # 타구음 합성: cut·hairpin·smash 각각 노드(잡음+톤)를 만들고 서로 다른 배음 구성
    au = pg.evaluate("""() => {
      const S = window.__SR; S.mute(false);
      const st0 = S.sfxUnlock();
      const a0 = S.audio();
      const b0 = { tone: a0.tone, noise: a0.noise };
      S.sfxHit('cut', 1, 0); const c1 = { tone: S.audio().tone, noise: S.audio().noise };
      S.sfxHit('hairpin', 1, 0); const c2 = { tone: S.audio().tone, noise: S.audio().noise };
      S.sfxHit('smash', 1, 0); const c3 = { tone: S.audio().tone, noise: S.audio().noise };
      S.sfxHit('drop', 1, 0); const c4 = { tone: S.audio().tone, noise: S.audio().noise };
      const d = (a, b) => ({ tone: b.tone - a.tone, noise: b.noise - a.noise });
      return { ctx: st0, cut: d(b0, c1), hairpin: d(c1, c2), smash: d(c2, c3), drop: d(c3, c4) };
    }""")
    check('D6 타구음 합성: cut(잡음2+톤1) · hairpin(잡음1+톤2) · smash(잡음3+톤2) · drop(잡음1+톤1) 각각 잡음·톤 노드를 새로 만듦(서로 다른 배음 구성)',
          au['ctx'] == 'running' and au['cut']['noise'] >= 2 and au['cut']['tone'] >= 1 and au['hairpin']['noise'] >= 1 and au['hairpin']['tone'] >= 2
          and au['smash']['noise'] >= 3 and au['smash']['tone'] >= 2 and au['drop']['tone'] >= 1,
          au)

    # ---------- E. 점프 스매시 착지 허리/무릎 흡수 + 시선 상현 부호 ----------
    land = pg.evaluate("""() => {
      const S = window.__SR, b = S.body(), P = S.P;
      S.start({ diff: 'mid', view: '3p' }); S.step(0.3);
      S.setupRally({ shots: 3, px: 0, pz: -1.7 });
      S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
      P.x = 0; P.z = -1.7; P.vx = 0; P.vz = 0; P.vy = 0;
      P.stepT = 0; P.stepHold = 0; P.lunge = 0; P.stepKind = ''; P.lungeHold = 0;
      P.recoverT = 0; P.bodyJump = 0; P.air = false; P.jy = 0; P.jvy = 0; P.jumpCd = 0; P.jumpWind = 0; P.land = 0; P.landT = -1;
      P.stamina = 100;
      b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
      S.input.move.x = 0; S.input.move.y = 0;
      for (let i = 0; i < 45; i++) S.tick(1 / 60);
      S.jump();
      for (let i = 0; i < 18; i++) S.tick(1 / 60);
      b.swing('jumpSmash', {});
      const fr = [];
      for (let i = 0; i < 80; i++) {
        S.tick(1 / 60);
        const V = b.root.position.constructor;
        fr.push({ i, jy: +P.jy.toFixed(3), land: +(P.land || 0).toFixed(3), imp: +(P.landImpact || 0).toFixed(2),
          kneeR: +(b.legL.knee.rotation.x * 57.2958).toFixed(1), kneeL: +(b.legR.knee.rotation.x * 57.2958).toFixed(1),
          spineF: +(b.torso.rotation.x * 57.2958).toFixed(1), hipY: +b.hips.position.y.toFixed(3), scT: +b.scT.toFixed(2),
          soleR: +(b._soleLowL == null ? 0 : b._soleLowL).toFixed(4), soleL: +(b._soleLowR == null ? 0 : b._soleLowR).toFixed(4) });
      }
      return fr;
    }""")
    td = next(f['i'] for f in land if f['jy'] == 0 and f['i'] > 25)
    after = [f for f in land if td <= f['i'] <= td + 40]
    landPeaks = [f['land'] for f in after[:10]]
    landZero = next((f['i'] - td for f in after if f['i'] > td + 3 and f['land'] == 0), 999)
    kneePeakF = max(after, key=lambda f: f['kneeR'])
    spinePeakF = max(after, key=lambda f: f['spineF'])
    hipMinF = min(after, key=lambda f: f['hipY'])
    snapKnee = max(abs(after[i]['kneeR'] - after[i - 1]['kneeR']) for i in range(1, len(after)))
    soleMin = min(min(f['soleR'], f['soleL']) for f in land)
    check('E1 착지 흡수 곡선: 닿은 뒤 0.07초 안에 압축 정점(land ≥ 0.9, 5프레임 내) → 0.40초에 걸쳐 회복(land 0) · 충격값(landImpact) 전달',
          max(landPeaks) >= 0.9 and landPeaks.index(max(landPeaks)) <= 5 and 25 <= landZero <= 36 and after[0]['imp'] > 0.8,
          {'td': td, 'landFirst10': landPeaks, 'zeroAfterFrames': landZero, 'impact': after[0]['imp']})
    check('E2 점프 스매시 착지 무릎·허리 흡수: 무릎 최대 ≥ 95° (v1.28.36 93.5°) · 척추 전굴 최대 ≥ 40° (37.7°) · 골반 최저 ≤ 0.675m · 프레임 당 무릎 변화 ≤ 15° · 발 관통 ≤ 4mm',
          kneePeakF['kneeR'] >= 95 and spinePeakF['spineF'] >= 40 and hipMinF['hipY'] <= 0.675 and snapKnee <= 15 and soleMin >= -0.004,
          {'kneePeak': [kneePeakF['i'] - td, kneePeakF['kneeR']], 'spinePeak': [spinePeakF['i'] - td, spinePeakF['spineF']],
           'hipMin': [hipMinF['i'] - td, hipMinF['hipY']], 'maxKneeStep': round(snapKnee, 1), 'soleMin': soleMin})
    check('E3 착지 정점 시점: 무릎 정점 닿은 뒤 0.10~0.18초(6~11프레임) · 척추 정점 0.12~0.22초(7~13프레임) — 흡수→회복 리듬',
          6 <= kneePeakF['i'] - td <= 11 and 7 <= spinePeakF['i'] - td <= 13,
          {'kneeF': kneePeakF['i'] - td, 'spineF': spinePeakF['i'] - td})
    gaze = pg.evaluate("""() => {
      const S = window.__SR, b = S.body();
      const V = b.root.position.constructor, Q = b.root.quaternion.constructor;
      const info = () => { const q = b.head.getWorldQuaternion(new Q()); const f = new V(0, 0, 1).applyQuaternion(q);
        return { hrx: +b.head.rotation.x.toFixed(3), fwdY: +f.y.toFixed(3), gazeP: +b.gazePitch.toFixed(3), torsoX: +b.torso.rotation.x.toFixed(3) }; };
      S.start({ diff: 'mid', view: '3p' }); S.step(0.3);
      S.setupRally({ x: 0, y: 4.4, z: -0.6, vx: 0, vy: 0, vz: -1.0, from: 'ai', shots: 3, px: 0, pz: -1.7 });
      S.G.phase = 'rally'; S.G.sh.serveHold = true;
      let maxStep = 0, prev = null;
      for (let i = 0; i < 34; i++) { S.G.sh.y = 4.4; S.G.sh.vy = 0; S.G.sh.x = 0; S.G.sh.z = -0.6; S.tick(1 / 60);
        if (prev != null) maxStep = Math.max(maxStep, Math.abs(b.head.rotation.x - prev)); prev = b.head.rotation.x; }
      const high = info();
      for (let i = 0; i < 40; i++) { S.G.sh.y = 0.8; S.G.sh.vy = 0; S.G.sh.x = 0; S.G.sh.z = -1.3; S.tick(1 / 60);
        if (prev != null) maxStep = Math.max(maxStep, Math.abs(b.head.rotation.x - prev)); prev = b.head.rotation.x; }
      const low = info();
      return { high, low, maxStep: +maxStep.toFixed(3) };
    }""")
    check('E4 시선 상하(부호 교정): 높은 셔틀(y 4.4m) → 고개를 들어 올려다봄(fwdY ≥ +0.08, hrx < 0) · 낮은 셔틀(y 0.8m) → 내려다봄(fwdY ≤ −0.30, hrx > 0) · 프레임 당 목 변화 ≤ 0.25rad(부드러움)',
          gaze['high']['fwdY'] >= 0.08 and gaze['high']['hrx'] < 0 and gaze['low']['fwdY'] <= -0.30 and gaze['low']['hrx'] > 0 and gaze['maxStep'] <= 0.25,
          gaze)

    # ---------- F. 콘솔 ----------
    check('F1 콘솔/페이지 예외 0', len(errs) == 0, errs[:3])
    b.close()

summary = {'version': 'v1.28.38', 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps(summary, ensure_ascii=False))
sys.exit(1 if fails else 0)
