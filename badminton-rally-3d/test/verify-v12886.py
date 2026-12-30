# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.86 — 전체 화사한 밝기 업 · 하린 와이드 오버헤드 하트 · 🛒 상점(상위 3등급 상자 열쇠 10/25/40 · 오늘의 상점 6칸) · 하단 독 순서 검증·캡처."""
import http.server
import json
import os
import socketserver
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import _playlib as P

try:
    KFONT = ImageFont.truetype('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', 16)
    KFONT_S = ImageFont.truetype('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', 12)
except Exception:
    KFONT = None; KFONT_S = None

DIR = '/workspace/work/court-smash-dist'
PORT = 9596
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch86'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


server = Srv(('127.0.0.1', PORT), lambda *args, **k: Q(*args, directory=DIR, **k))
threading.Thread(target=server.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/?v86=%d' % (PORT, int(time.time()))

res, fails = [], []
T0 = time.time()


def el():
    return '[t=%.0fs]' % (time.time() - T0)


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(el() + (' PASS ' if ok else ' FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True)[:520] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


ERG = lambda errs: [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver Message' not in e and 'KHR_parallel_shader_compile' not in e]


def cap(pg, path, clip=None):
    for k in range(3):
        try:
            if clip: pg.screenshot(path=path, clip=clip, timeout=25000)
            else: pg.screenshot(path=path, timeout=25000)
            return True
        except Exception as e:
            print('shot retry', k, str(e)[:60], flush=True)
            pg.wait_for_timeout(300)
    return False


def lum(rgb):
    a = np.asarray(rgb, dtype=np.float64) / 255.0
    a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def stats(path, region=None):
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    if region:
        y0, y1, x0, x1 = region
        a = a[y0:y1, x0:x1]
    L = lum(a)
    srgb = a.mean(axis=2)
    return {'meanL': round(float(L.mean()), 3), 'meanRGB': round(float(srgb.mean()), 1),
            'clip950': round(float((srgb >= 242).mean() * 100), 2), 'clip990': round(float((srgb >= 252).mean() * 100), 2),
            'p95': round(float(np.percentile(srgb, 95)), 1)}


def contrast_stats(path, region):
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    y0, y1, x0, x1 = region
    reg = a[y0:y1, x0:x1]
    L = lum(reg)
    thr = float(np.percentile(L, 97)); line = float(L[L >= thr].mean())
    mask = L < np.percentile(L, 85); mat = float(L[mask].mean())
    return {'contrast': round((line + 0.05) / (mat + 0.05), 2), 'lineL': round(line, 3), 'matL': round(mat, 3),
            'matRGB': [round(float(v), 1) for v in reg[mask].mean(axis=0)]}


def sheet4(files, texts, out, w=300, h=650):
    im = Image.new('RGB', (w * len(files), h + 34), (8, 16, 30))
    d = ImageDraw.Draw(im)
    for i, (f, t) in enumerate(zip(files, texts)):
        if not os.path.exists(f):
            continue
        p = Image.open(f).convert('RGB')
        p = p.resize((w, h), Image.LANCZOS)
        im.paste(p, (i * w, 34))
        if KFONT:
            d.text((i * w + 8, 8), t, fill=(235, 245, 255), font=KFONT)
    im.save(out)
    return os.path.getsize(out)


with sync_playwright() as p:
    br = P.launch(p)
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console: ' + m.text[:180]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:180]))
    pg.goto(URL, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=45000)
    pg.wait_for_function("() => { try { return window.__SR.vrmState().status === 'ready'; } catch (e) { return false; } }", timeout=30000)
    if pg.evaluate("() => window.__SR.avatar()") != 'harin':
        pg.evaluate("() => window.__SR.setAvatar('harin', { toast: false })")
        pg.wait_for_function("() => { const v = window.__SR.vrmState(); return v.avatar === 'harin' && v.status === 'ready' && v.bodyVisible === false; }", timeout=45000)
    pg.wait_for_timeout(1600)

    # ---------- 1. 하단 독 순서 + 배지 ----------
    dock = pg.evaluate("() => [...document.querySelectorAll('.m-dock .m-tab')].map((b) => ({ id: b.id, label: b.querySelector('b').textContent, ico: b.querySelector('i').textContent }))")
    check('D1 하단 독 5칸 순서 — 🛒 상점(맨 왼쪽 · 옛 열쇠·상자) → 🎒 가방 → 🏸 시합 → 🎯 훈련장 → ⚔️ 1:1',
          [x['label'] for x in dock] == ['상점', '가방', '시합', '훈련장', '1:1'] and [x['ico'] for x in dock] == ['🛒', '🎒', '🏸', '🎯', '⚔️'] and dock[0]['id'] == 'chest-tab', dock)
    # 로비 4칸 상자 행 그대로
    lobby_chests = pg.evaluate("() => document.querySelectorAll('#chest-row .chest-slot').length")
    check('D2 로비 4칸 상자 슬롯 행 유지(제거 금지)', lobby_chests == 4, {'slots': lobby_chests})
    # 배지: 빈 상태 → 숨김
    pg.evaluate("() => { const S = window.__SR; S.save.chests.slots = [null, null, null, null]; S.save.chests.inbox = []; S.save.keys = 0; S.ui._updateTopBar(); S.ui.renderChests(); }")
    pg.wait_for_timeout(150)
    b0 = pg.evaluate("() => { const b = document.getElementById('shop-badge'); return { txt: b.textContent, hidden: b.classList.contains('hidden') }; }")
    pg.evaluate("() => { const S = window.__SR; S.save.chests.slots = [{ type: 'wood', state: 'ready', endsAt: 0 }, { type: 'rare', state: 'locked', endsAt: 0 }, null, null]; S.save.keys = 0; S.ui._updateTopBar(); S.ui.renderChests(); }")
    pg.wait_for_timeout(150)
    b1 = pg.evaluate("() => { const b = document.getElementById('shop-badge'); return { txt: b.textContent, hidden: b.classList.contains('hidden') }; }")
    pg.evaluate("() => { const S = window.__SR; S.save.keys = 46; S.ui._updateTopBar(); }")
    pg.wait_for_timeout(150)
    b2 = pg.evaluate("() => { const b = document.getElementById('shop-badge'); return { txt: b.textContent, hidden: b.classList.contains('hidden') }; }")
    check('D3 🛒 상점 탭 알림 배지 — 빈 상자 숨김(%s) · 해금 완료 1개=%s · 열쇠 1개면 바로 열 수 있는 상자 포함=%s' % (b0['hidden'], b1['txt'], b2['txt']),
          b0['hidden'] is True and b1['hidden'] is False and b1['txt'] == '1' and b2['txt'] == '2', {'b0': b0, 'b1': b1, 'b2': b2})

    # ---------- 2. 밝기 (로비) + 캡처 ----------
    pg.wait_for_timeout(600)
    lobby_after = os.path.join(OUT, 'v12886-lobby-bright-390.png')
    cap(pg, lobby_after)
    mp = pg.evaluate("() => window.__SR.menuProj()")
    eyes = (mp.get('vrm') or {}).get('eyes') or {'x': 195, 'y': 300}
    fx, fy = int(eyes['x']), int(eyes['y'])
    before_lobby = os.path.join(SCR, 'bright_before_lobby.png')
    before_ingame = os.path.join(SCR, 'bright_before_ingame.png')
    la = {'scene': stats(lobby_after, (70, 560, 0, 390)), 'stands': stats(lobby_after, (90, 250, 0, 390)),
          'face': stats(lobby_after, (fy - 45, fy + 40, fx - 45, fx + 45)), 'hoodie': stats(lobby_after, (fy + 70, fy + 190, fx - 50, fx + 50))}
    lb = {'scene': stats(before_lobby, (70, 560, 0, 390)), 'stands': stats(before_lobby, (90, 250, 0, 390)),
          'face': stats(before_lobby, (fy - 45, fy + 40, fx - 45, fx + 45)), 'hoodie': stats(before_lobby, (fy + 70, fy + 190, fx - 50, fx + 50))}
    r_lobby = la['scene']['meanL'] / lb['scene']['meanL']
    r_stands = la['stands']['meanL'] / lb['stands']['meanL']
    r_face = la['face']['meanL'] / lb['face']['meanL']
    check('B1 로비 전체 화사한 밝기 — 장면 평균 휘도 %.3f→%.3f(×%.2f) · 관중석 ×%.2f · 얼굴 휘도 %.1f→%.1f(×%.2f · 클립 %.2f%%) · 후드 클립 %.2f%%' % (
        lb['scene']['meanL'], la['scene']['meanL'], r_lobby, r_stands, lb['face']['meanRGB'], la['face']['meanRGB'], r_face, la['face']['clip990'], la['hoodie']['clip990']),
          r_lobby >= 1.25 and r_stands >= 1.5 and r_face >= 1.15 and la['face']['clip990'] <= 0.2 and la['hoodie']['clip990'] <= 0.3 and la['scene']['clip990'] <= 0.5,
          {'before': lb, 'after': la})

    # ---------- 3. 하린 와이드 오버헤드 하트 🙆‍♀️ ----------
    pg.evaluate("() => window.__SR.lobby.tap('wink_heart')")
    pg.wait_for_function("() => { const a = window.__SR.body().lobbyA; return !!a && a.t >= 0.55; }", timeout=30000, polling=25)
    heart_full = os.path.join(SCR, 'v12886_heart_full.png')
    cap(pg, heart_full)
    heart_clip = os.path.join(SCR, 'v12886_heart_clip.png')
    cap(pg, heart_clip, clip={'x': 70, 'y': 150, 'width': 250, 'height': 360})
    hd = pg.evaluate(r"""() => {
      const S = window.__SR, V = S.vrm(), c = V.state(), b = S.body(), cam = S.camObj();
      const T = b.root.position.constructor;
      const wp = (o) => { const v = new T(); o.getWorldPosition(v); return v; };
      const px = (v) => { const q = v.clone().project(cam); return [+((q.x*0.5+0.5)*innerWidth).toFixed(1), +((-q.y*0.5+0.5)*innerHeight).toFixed(1)]; };
      const Lel = wp(V.bones.leftLowerArm), Rel = wp(V.bones.rightLowerArm), Lh = wp(V.bones.leftHand), Rh = wp(V.bones.rightHand), Hd = wp(V.bones.head);
      const bub = document.getElementById('lobby-bubble').getBoundingClientRect();
      const ls = S.lobby.state();
      return { Lel: [Lel.x, Lel.y, Lel.z].map(v=>+v.toFixed(3)), Rel: [Rel.x, Rel.y, Rel.z].map(v=>+v.toFixed(3)),
        LelPx: px(Lel), RelPx: px(Rel), LhPx: px(Lh), RhPx: px(Rh), headPx: px(Hd),
        Lh: [Lh.x, Lh.y, Lh.z].map(v=>+v.toFixed(3)), Rh: [Rh.x, Rh.y, Rh.z].map(v=>+v.toFixed(3)), Hd: [Hd.x, Hd.y, Hd.z].map(v=>+v.toFixed(3)),
        finger: c.fingerPose, rkVis: c.racketVisible, hearts: ls.hearts, bubbleOn: ls.bubbleOn, bubbleTxt: ls.bubbleTxt,
        bubble: { top: +bub.top.toFixed(1), bottom: +bub.bottom.toFixed(1), h: +bub.height.toFixed(1) } };
    }""")
    hx = hd['Hd'][0]; htop = hd['Hd'][1] + 0.225
    elx = [abs(hd['Lel'][0] - hx), abs(hd['Rel'][0] - hx)]
    hand_gap = abs(hd['Lh'][0] - hd['Rh'][0])
    hand_up = (hd['Lh'][1] + hd['Rh'][1]) / 2 - htop
    hand_top_px = min(hd['LhPx'][1], hd['RhPx'][1])
    ok_h = (min(elx) >= 0.19 and hand_up >= 0.03 and hand_gap <= 0.16 and hd['rkVis'] is False and hd['hearts'] == 6
            and hd['bubbleOn'] is True and hd['bubble']['bottom'] <= hand_top_px + 2)
    check('H1 하린 두근두근 → 와이드 오버헤드 하트 — 팔꿈치 좌우 %.3f/%.3f m(화면 %s/%s px) · 손끝 정수리 +%.3f m(%s px) · 좌우 간격 %.3f m · 손가락 %s · 라켓 숨김 %s · 하트 %d · 말풍선 bottom %.0f ≤ 손끝 y %.0f' % (
        elx[0], elx[1], hd['LelPx'][0], hd['RelPx'][0], hand_up, hand_top_px, hand_gap, hd['finger'], hd['rkVis'], hd['hearts'], hd['bubble']['bottom'], hand_top_px),
          ok_h, hd)
    sheet_w = 390
    zc = Image.open(heart_clip).convert('RGB').resize((360, int(360 * 360 / 250)), Image.LANCZOS)
    sheet_h = max(844, zc.size[1])
    im = Image.new('RGB', (sheet_w + 360, sheet_h + 34), (8, 16, 30))
    d = ImageDraw.Draw(im)
    im.paste(Image.open(heart_full).convert('RGB').resize((sheet_w, 844)), (0, 34))
    im.paste(zc, (sheet_w, 34))
    if KFONT:
        d.text((8, 8), 'Har-in heart wide (v1.28.86)', fill=(235, 245, 255), font=KFONT)
        d.text((sheet_w + 8, 8), 'zoom', fill=(235, 245, 255), font=KFONT)
    heart_out = os.path.join(OUT, 'v12886-harin-heart-wide.png')
    im.save(heart_out)
    check('H2 캡처 v12886-harin-heart-wide.png 저장(%dB)' % os.path.getsize(heart_out), os.path.getsize(heart_out) > 20000, {'path': heart_out})
    pg.wait_for_function("() => !window.__SR.body().lobbyA", timeout=60000, polling=100)
    pg.wait_for_timeout(200)

    # ---------- 4. 가방 히어로 3D 밝은 배경 ----------
    pg.evaluate("() => window.__SR.ui.showPane('bag')")
    pg.wait_for_timeout(1400)
    bag = pg.evaluate("() => ({ inline: window.__SR.ui.viewer.inlineState(), box: (() => { const e = document.getElementById('bag-3d'); if (!e) return null; const r = e.getBoundingClientRect(); return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) }; })(), bg: getComputedStyle(document.getElementById('bag-3d')).backgroundImage.slice(0, 220) })")
    bag_out = os.path.join(OUT, 'v12886-bag-3d-hero-bright.png')
    cap(pg, bag_out)
    bx = bag['box'] or {'x': 16, 'y': 100, 'w': 358, 'h': 250}
    bag_stats = stats(bag_out, (bx['y'] + 4, bx['y'] + bx['h'] - 4, bx['x'] + 4, bx['x'] + bx['w'] - 4))
    before_bag = os.path.join(OUT, 'v12885-bag-3d-hero-390.png')
    bag_before = stats(before_bag, (bx['y'] + 4, bx['y'] + bx['h'] - 4, bx['x'] + 4, bx['x'] + bx['w'] - 4)) if os.path.exists(before_bag) else None
    check('G1 가방 3D 라켓 히어로 — 밝은 스카이/사파이어 배경(휘도 %s→%s) · active %s · 박스 %s · bg %s' % (
        bag_before['meanRGB'] if bag_before else '?', bag_stats['meanRGB'], bag['inline'].get('active'), bag['box'], bag['bg'][:70]),
          bag['inline'].get('active') is True and 190 <= (bag['box'] or {}).get('h', 0) <= 275 and bag_stats['meanRGB'] >= 120 and (bag_before is None or bag_stats['meanRGB'] >= bag_before['meanRGB'] + 35), {'bag': bag_stats, 'before': bag_before})
    pg.evaluate("() => window.__SR.ui.showPane('play')")
    pg.wait_for_timeout(400)

    # ---------- 5. 인게임 3p 밝기 + 라인 대비 + 셔틀 ----------
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.12); S.start({view:'3p'}); S.step(0.55); S.ui.hint(''); for (let i=0;i<24;i++) S.tick(1/60); }")
    pg.wait_for_timeout(350)
    ing_out = os.path.join(OUT, 'v12886-ingame-bright-390.png')
    cap(pg, ing_out)
    ia = {'scene': stats(ing_out, (200, 520, 0, 390)), 'stands': stats(ing_out, (150, 330, 0, 390)), 'court': stats(ing_out, (330, 520, 0, 390))}
    ib = {'scene': stats(before_ingame, (200, 520, 0, 390)), 'stands': stats(before_ingame, (150, 330, 0, 390)), 'court': stats(before_ingame, (330, 520, 0, 390))}
    r_ing = ia['scene']['meanL'] / ib['scene']['meanL']
    r_ing_c = ia['court']['meanL'] / ib['court']['meanL']
    check('B2 인게임 화사한 밝기 — 장면 평균 휘도 %.3f→%.3f(×%.2f) · 코트 ×%.2f · 관중석 RGB %.0f→%.0f · 클립99 %.2f%%' % (
        ib['scene']['meanL'], ia['scene']['meanL'], r_ing, r_ing_c, ib['stands']['meanRGB'], ia['stands']['meanRGB'], ia['scene']['clip990']),
          r_ing >= 1.25 and ia['scene']['clip990'] <= 4.0, {'before': ib, 'after': ia})

    ing_contrast = {'courtA': contrast_stats(ing_out, (360, 520, 20, 370)), 'courtB': contrast_stats(ing_out, (560, 760, 20, 370))}
    pg.evaluate("() => { const h = document.getElementById('hud'); if (h) h.style.visibility = 'hidden'; const sv = document.getElementById('serve-ui'); if (sv) sv.style.visibility = 'hidden'; window.__SR.camAt(0.0, 10.5, -12.5, 0.0, 0.0, -0.7, 55); }")
    pg.wait_for_timeout(150)
    pg.evaluate("() => { window.__SR.render(); }")
    pg.wait_for_timeout(120)
    wide = os.path.join(SCR, 'v12886_wide.png')
    cap(pg, wide)
    pg.evaluate("() => { const h = document.getElementById('hud'); if (h) h.style.visibility = ''; const sv = document.getElementById('serve-ui'); if (sv) sv.style.visibility = ''; }")
    wc = {'far': contrast_stats(wide, (412, 442, 60, 330)), 'near': contrast_stats(wide, (560, 760, 40, 350))}
    minc = min(ing_contrast['courtA']['contrast'], ing_contrast['courtB']['contrast'], wc['far']['contrast'], wc['near']['contrast'])
    check('B3 흰 코트 라인 대비 ≥ 3.0:1 — 인게임 3p %.2f/%.2f · 넓은 뷰 먼 코트 %.2f · 가까운 코트 %.2f (최소 %.2f:1)' % (
        ing_contrast['courtA']['contrast'], ing_contrast['courtB']['contrast'], wc['far']['contrast'], wc['near']['contrast'], minc),
          minc >= 3.0, {'ingame': ing_contrast, 'wide': wc})

    # 셔틀 가시성 — TESTMODE(rAF 정지)에서 AI 서브 비행 중 셔틀 화면 좌표 주변 대비를 정확히 실측
    pg3 = ctx.new_page()
    errs3 = []
    pg3.on('console', lambda m: errs3.append('console: ' + m.text[:180]) if m.type == 'error' else None)
    pg3.on('pageerror', lambda e: errs3.append('pageerror: ' + str(e)[:180]))
    pg3.goto(URL + '&test=1', wait_until='commit', timeout=60000)
    pg3.wait_for_function("() => !!(window.__SR && window.__SR.G)", timeout=45000)
    try:
        pg3.wait_for_function("() => !window.__SPLASH || window.__SPLASH.hidden === true", timeout=8000)
    except Exception:
        pass
    pg3.wait_for_timeout(600)
    shp = pg3.evaluate(r"""() => {
      const S = window.__SR, G = S.G, cam = S.camObj();
      S.toMenu(); S.step(0.15); S.start({ view: '3p' }); S.step(0.5); S.ui.hint('');
      S.testServe('ai');
      let n = 0; while (G.phase === 'serve' && n < 240) { S.tick(1/60); n++; }
      let m = 0; while (!(G.sh.vy < 0 && G.sh.y < 1.9 && G.sh.y > 0.9 && G.sh.z < -0.8) && m < 320 && G.phase === 'rally') { S.tick(1/60); m++; }
      S.render();
      const v = cam.position.clone().set(G.sh.x, G.sh.y, G.sh.z).project(cam);
      return { x: +((v.x*0.5+0.5)*innerWidth).toFixed(1), y: +((-v.y*0.5+0.5)*innerHeight).toFixed(1), sh: [G.sh.x, G.sh.y, G.sh.z].map(v=>+v.toFixed(2)), phase: G.phase, n, m };
    }""")
    pg3.wait_for_timeout(120)
    pg3.evaluate("() => window.__SR.render()")
    pg3.wait_for_timeout(80)
    shimg = os.path.join(SCR, 'v12886_shuttle.png')
    cap(pg3, shimg)
    sh_vis = None
    try:
        a = np.asarray(Image.open(shimg).convert('RGB')).astype(np.float32)
        sx, sy = int(round(shp['x'])), int(round(shp['y']))
        if 10 <= sx < 380 and 10 <= sy < 834:
            core = a[max(0, sy - 3):sy + 4, max(0, sx - 3):sx + 4].reshape(-1, 3).mean(axis=0)
            yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
            rr = np.hypot(xx - sx, yy - sy)
            ring = a[(rr >= 9) & (rr <= 18)].reshape(-1, 3)
            ringL = ring.mean(axis=1)
            cL = float(core.mean())
            bgMed = float(np.median(ringL))
            sh_vis = {'px': [sx, sy], 'coreRGB': [round(float(v), 1) for v in core], 'coreL': round(cL, 1), 'ringMed': round(bgMed, 1),
                      'delta': round(cL - bgMed, 1), 'ratio': round((max(cL, 1) + 8) / (max(bgMed, 1) + 8), 2), 'sh': shp['sh'], 'phase': shp['phase'], 'errs': ERG(errs3)[:2]}
    except Exception as ex:
        sh_vis = {'err': str(ex)}
    check('B4 셔틀콕 가시성(밝아진 배경) — 화면 %s · 셔틀 RGB %s · 주변 중앙값 %.0f · 차이 %+.0f (대비 ×%.2f)' % (
        (sh_vis or {}).get('px'), (sh_vis or {}).get('coreRGB'), (sh_vis or {}).get('ringMed', 0), (sh_vis or {}).get('delta', 0), (sh_vis or {}).get('ratio', 0)),
          bool(sh_vis) and 'err' not in sh_vis and sh_vis['delta'] >= 25, sh_vis)
    pg3.close()

    # 밝기 비교 시트 (before vs after)
    compare_out = os.path.join(OUT, 'v12886-brightness-compare.png')
    szc = sheet4([before_lobby, lobby_after, before_ingame, ing_out],
                 ['BEFORE v1.28.85 lobby', 'AFTER v1.28.86 lobby', 'BEFORE v1.28.85 in-game', 'AFTER v1.28.86 in-game'], compare_out)
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.15); }")
    pg.wait_for_timeout(300)
    check('B5 캡처 v12886-brightness-compare.png(%dB) · v12886-ingame-bright-390.png' % szc, szc > 20000 and os.path.exists(ing_out), {'sz': szc})

    # ---------- 6. 🛒 상점 ----------
    pg.evaluate("() => { const S = window.__SR; S.save.keys = 46; S.save.coins = 3000; S.ui._updateTopBar(); S.ui.renderChests(); }")
    pg.wait_for_timeout(200)
    pg.click('#chest-tab')
    pg.wait_for_timeout(500)
    shop = pg.evaluate(r"""() => {
      const q = (id) => document.getElementById(id);
      const R = (e) => { const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.right), Math.round(b.width), Math.round(b.height)]; };
      const card = document.querySelector('#keychest > .kc-card');
      return {
        open: !q('keychest').classList.contains('hidden'),
        kicker: document.querySelector('#keychest .kc-kicker').textContent,
        card: R(card), scrollW: card.scrollWidth, clientW: card.clientWidth,
        top: [...document.querySelectorAll('#kc-shop-chests .kcc-shop')].map((c) => ({ id: c.dataset.shopChest, name: c.querySelector('.kcs-name').textContent, grade: c.querySelector('.kcs-grade').textContent, buy: c.querySelector('.kcs-buy').textContent })),
        topRects: [...document.querySelectorAll('#kc-shop-chests .kcc-shop')].map(R),
        daily: [...document.querySelectorAll('#kc-daily-grid .kcd-cell')].map((c) => ({ cls: c.className, grade: c.querySelector('.kcd-grade').textContent, name: c.querySelector('.kcd-name').textContent, price: c.querySelector('.kcd-price').textContent })),
        dailyRects: [...document.querySelectorAll('#kc-daily-grid .kcd-cell')].map(R),
        date: q('kc-daily-date').textContent,
        mine: document.querySelectorAll('#kc-chests .kc-chest').length,
        adBtn: !!document.querySelector('#keychest [data-ad-refresh], #keychest .kc-ad, #keychest [data-ad]'),
        doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth],
      };
    }""")
    shop_390 = os.path.join(OUT, 'v12886-shop-390.png')
    cap(pg, shop_390)
    ok_shop = (shop['open'] and shop['kicker'].strip() == '🛒 상점'
               and [c['id'] for c in shop['top']] == ['master', 'pro', 'legend']
               and '10' in shop['top'][0]['buy'] and '25' in shop['top'][1]['buy'] and '40' in shop['top'][2]['buy']
               and len(shop['daily']) == 6 and all('🪙' in c['price'] or '보유' in c['price'] for c in shop['daily'])
               and shop['mine'] == 4 and shop['adBtn'] is False and shop['scrollW'] <= shop['clientW'] + 1
               and shop['doc'][0] <= shop['doc'][1])
    check('S1 🛒 상점 시트 — 상위 3등급 상자 3열(%s) · 오늘의 상점 %d칸(골드 전용) · 내 상자 %d칸 · 가짜 광고버튼 없음(%s) · 가로넘침 0' % (
        ' · '.join('%s %s %s' % (c['grade'], c['name'], c['buy']) for c in shop['top']), len(shop['daily']), shop['mine'], shop['adBtn']),
          ok_shop, shop)

    # 오늘의 상점: 같은 날 결정적 · 다른 날 갱신
    off = pg.evaluate("""() => { const S = window.__SR; const a = S.shop.offers(Date.now()); const b = S.shop.offers(Date.now()); const c = S.shop.offers(Date.now() + 86400000);
      const ids = (o) => o.offers.map((x) => x.kind + ':' + (x.skinId || x.skillId) + ':' + (x.n || 0) + ':' + x.price).join('|');
      return { date: a.date, n: a.offers.length, same: ids(a) === ids(b), next: ids(c) !== ids(a), nextDate: c.date, kinds: a.offers.map((x) => x.kind), prices: a.offers.map((x) => x.price), keyForGold: a.offers.some((x) => x.kind === 'keys') }; }""")
    check('S2 오늘의 상점 6칸 — %s · %d칸 · 같은 날 동일(%s) · 다음 날 갱신(%s → %s) · 열쇠 판매 칸 없음(%s)' % (
        off['date'], off['n'], off['same'], off['next'], off['nextDate'], off['keyForGold']),
          off['n'] == 6 and off['same'] and off['next'] and off['keyForGold'] is False, off)

    # 6등급 레전드 상자 🔑40 즉시 열기
    pg.click('#kc-shop-chests [data-shop-chest="legend"] .kcs-buy')
    pg.wait_for_timeout(500)
    lt = pg.evaluate("() => ({ keys: window.__SR.save.keys, open: !document.getElementById('chestopen').classList.contains('hidden'), title: document.getElementById('chest-title').textContent, sheetHidden: document.getElementById('keychest').classList.contains('hidden') })")
    pg.screenshot(path=os.path.join(SCR, 'v12886_legend_open.png'), timeout=20000)
    for _ in range(12):
        if pg.evaluate("() => !document.getElementById('chest-ok').classList.contains('hidden')"): break
        pg.mouse.click(195, 300); pg.wait_for_timeout(230)
    pg.evaluate("() => { const b = document.getElementById('chest-ok'); if (b) b.click(); }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { try { window.__SR.closeViewer(); } catch (e) {} }")
    pg.wait_for_timeout(200)
    check('S3 상위 3등급 상자 열쇠 즉시 열기 — 레전드(🔑40) 탭: 열쇠 46→%d · 개봉 연출 "%s" · 시트 숨김 %s' % (lt['keys'], lt['title'], lt['sheetHidden']),
          lt['keys'] == 6 and lt['open'] is True and '레전드' in lt['title'] and lt['sheetHidden'] is True, lt)

    # 열쇠 부족 시 차단 (골드로 대체 불가)
    pg.evaluate("() => { const S = window.__SR; S.save.keys = 5; S.save.coins = 99999; S.ui._updateTopBar(); S.ui.openKeyChest(); }")
    pg.wait_for_timeout(350)
    pg.click('#kc-shop-chests [data-shop-chest="master"] .kcs-buy')
    pg.wait_for_timeout(350)
    poor = pg.evaluate("() => ({ keys: window.__SR.save.keys, coins: window.__SR.save.coins, open: !document.getElementById('chestopen').classList.contains('hidden'), buy: window.__SR.shop.price('master') })")
    check('S4 열쇠 부족(보유 5 < 🔑10) — 골드 99,999개가 있어도 열리지 않고 열쇠·골드 변화 0(열쇠는 골드로 살 수 없음)', poor['keys'] == 5 and poor['coins'] == 99999 and poor['open'] is False and poor['buy'] == 10, poor)

    # 오늘의 상점 구매(골드): 조각 + 스킨
    pg.evaluate("() => { const S = window.__SR; S.save.keys = 10; S.save.coins = 2600; S.ui._updateTopBar(); S.ui.openKeyChest(); }")
    pg.wait_for_timeout(350)
    buyres = pg.evaluate("""() => {
      const S = window.__SR; const cells = [...document.querySelectorAll('#kc-daily-grid .kcd-cell')];
      const shard = cells.findIndex((c) => c.classList.contains('shards'));
      const skin = cells.findIndex((c) => c.classList.contains('skin') && !c.classList.contains('owned'));
      const before = { coins: S.save.coins, shards: Object.values(S.save.skills.shards).reduce((a, b) => a + b, 0), skins: (S.save.skins.owned || []).length, keys: S.save.keys };
      const r1 = shard >= 0 ? S.ui.dailyShopBuy(shard) : null;
      const r2 = skin >= 0 ? S.ui.dailyShopBuy(skin) : null;
      const after = { coins: S.save.coins, shards: Object.values(S.save.skills.shards).reduce((a, b) => a + b, 0), skins: (S.save.skins.owned || []).length, keys: S.save.keys };
      const ownedCell = document.querySelector('#kc-daily-grid .kcd-cell.owned');
      return { shard, skin, r1: r1 && r1.ok, r2: r2 && r2.ok, before, after, ownedTxt: ownedCell ? ownedCell.querySelector('.kcd-price').textContent : null, ownedN: document.querySelectorAll('#kc-daily-grid .kcd-cell.owned').length };
    }""")
    pg.wait_for_timeout(300)
    check('S5 오늘의 상점 골드 구매 — 조각칸 %s(.ok %s) · 스킨칸 %s(ok %s) · 골드 %d→%d · 조각 %d→%d · 스킨 %d→%d · 열쇠 불변 %s · 구매 후 "보유 중" 표시 %s' % (
        buyres['shard'], buyres['r1'], buyres['skin'], buyres['r2'], buyres['before']['coins'], buyres['after']['coins'], buyres['before']['shards'], buyres['after']['shards'], buyres['before']['skins'], buyres['after']['skins'], buyres['after']['keys'] == buyres['before']['keys'], buyres['ownedTxt']),
          buyres['r1'] is True and buyres['r2'] is True and buyres['after']['coins'] < buyres['before']['coins'] and buyres['after']['shards'] > buyres['before']['shards']
          and buyres['after']['skins'] == buyres['before']['skins'] + 1 and buyres['after']['keys'] == buyres['before']['keys'] and buyres['ownedTxt'] == '보유 중', buyres)
    shop_after = os.path.join(SCR, 'v12886_shop_after.png')
    cap(pg, shop_after)
    pg.evaluate("() => window.__SR.ui.closeKeyChest()")
    pg.wait_for_timeout(250)

    # 로비 캡처 (상점 배지 포함) — 도크 확인용
    pg.evaluate("() => { const S = window.__SR; S.save.chests.slots = [{ type: 'wood', state: 'ready', endsAt: 0 }, { type: 'rare', state: 'locked', endsAt: 0 }, null, null]; S.save.keys = 14; S.ui._updateTopBar(); S.ui.renderChests(); }")
    pg.wait_for_timeout(400)
    dock_shot = os.path.join(OUT, 'v12886-lobby-dock-390.png')
    cap(pg, dock_shot)

    # ---------- 7. 다른 톡! 반응 회귀 (4종) ----------
    ids = pg.evaluate("() => window.__SR.lobby.state().body.list")
    reacts = {}
    files, texts = [], []
    names = {'wink_heart': '두근두근! 하트', 'wave_both': '양손 살랑', 'hop_giggle': '총총 점프 V', 'excited': '신난 포즈'}
    for rid in ids:
        pg.evaluate("(id) => window.__SR.lobby.tap(id)", rid)
        pg.wait_for_function("() => { const a = window.__SR.body().lobbyA; return !!a && a.t >= 0.45; }", timeout=30000, polling=30)
        shot = os.path.join(SCR, 'v12886_react_%s.png' % rid)
        cap(pg, shot)
        reacts[rid] = pg.evaluate("() => { const S = window.__SR, c = S.vrm().state(); return { finger: c.fingerPose, rkVis: c.racketVisible, bubble: S.lobby.state().bubbleOn, hearts: S.lobby.state().hearts, eyes: S.menuProj().vrm && S.menuProj().vrm.eyes }; }")
        files.append(shot); texts.append('하린 — ' + names.get(rid, rid))
        pg.wait_for_function("() => !window.__SR.body().lobbyA", timeout=60000, polling=100)
        pg.wait_for_timeout(150)
    sheet = os.path.join(OUT, 'v12886-harin-reactions.png')
    ssz = sheet4(files, texts, sheet)
    check('R1 하린 톡! 4종 회귀 — 두근두근(open·하트%d·말풍선%s) · 양손살랑(open) · 총총점프(peace) · 신난포즈(soft) · 시트 %dB' % (
        reacts.get('wink_heart', {}).get('hearts', 0), reacts.get('wink_heart', {}).get('bubble'), ssz),
          reacts.get('wink_heart', {}).get('bubble') is True and (reacts.get('wink_heart', {}).get('finger') or {}).get('L') == 'open'
          and (reacts.get('hop_giggle', {}).get('finger') or {}).get('L') == 'peace' and (reacts.get('excited', {}).get('finger') or {}).get('L') == 'soft', reacts)

    # ---------- 8. 320×568 — 콘솔 오류 0 · 상점 카드 핏 ----------
    ctx2 = br.new_context(viewport={'width': 320, 'height': 568}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx2.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg2 = ctx2.new_page()
    errs2 = []
    pg2.on('console', lambda m: errs2.append('console: ' + m.text[:180]) if m.type == 'error' else None)
    pg2.on('pageerror', lambda e: errs2.append('pageerror: ' + str(e)[:180]))
    pg2.goto(URL + '&w=320', wait_until='commit', timeout=60000)
    pg2.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=45000)
    pg2.wait_for_timeout(2200)
    pg2.evaluate("() => { const S = window.__SR; S.save.keys = 46; S.save.coins = 1500; S.ui._updateTopBar(); S.ui.openKeyChest(); }")
    pg2.wait_for_timeout(600)
    g320 = pg2.evaluate(r"""() => {
      const card = document.querySelector('#keychest > .kc-card'); const cr = card.getBoundingClientRect();
      const R = (e) => { const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.right)]; };
      const tops = [...document.querySelectorAll('#kc-shop-chests .kcc-shop')];
      const cut = [];
      tops.forEach((c) => { const n = c.querySelector('.kcs-name'); if (n.scrollWidth > n.clientWidth + 1) cut.push(n.textContent);
        const b = c.querySelector('.kcs-buy'); if (b.scrollWidth > b.clientWidth + 1) cut.push(b.textContent); });
      const daily = [...document.querySelectorAll('#kc-daily-grid .kcd-cell')];
      const dcut = daily.filter((c) => c.querySelector('.kcd-name').scrollWidth > c.querySelector('.kcd-name').clientWidth + 1).length;
      return { card: [Math.round(cr.left), Math.round(cr.right)], tops: tops.map(R), topOk: tops.every((c) => { const r = c.getBoundingClientRect(); return r.left >= cr.left - 1 && r.right <= cr.right + 1; }),
        cut, dailyN: daily.length, dcut, scrollW: card.scrollWidth, clientW: card.clientWidth, doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth],
        dock: [...document.querySelectorAll('.m-dock .m-tab b')].map((b) => b.textContent) };
    }""")
    shop_320 = os.path.join(OUT, 'v12886-shop-320.png')
    cap(pg2, shop_320)
    check('R2 320×568 — 독 %s · 상점 상위 3열 카드 모달 안(%s) · 잘린 글씨 %s · 오늘의 상점 %d칸(잘림 %d) · 가로넘침 %s/%s' % (
        g320['dock'], g320['topOk'], g320['cut'], g320['dailyN'], g320['dcut'], g320['scrollW'], g320['clientW']),
          g320['topOk'] and len(g320['cut']) == 0 and g320['dailyN'] == 6 and g320['dcut'] == 0 and g320['scrollW'] <= g320['clientW'] + 1 and g320['doc'][0] <= g320['doc'][1], g320)
    check('R3 콘솔 오류 0 — 390 %d · 320 %d' % (len(ERG(errs)), len(ERG(errs2))), len(ERG(errs)) == 0 and len(ERG(errs2)) == 0, {'e390': ERG(errs)[:4], 'e320': ERG(errs2)[:4]})

    out = {'ver': '1.28.86', 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'results': res,
           'bright': {'lobby_before': lb, 'lobby_after': la, 'ingame_before': ib, 'ingame_after': ia, 'contrast': {'ingame': ing_contrast, 'wide': wc}, 'shuttle': sh_vis, 'bag': {'after': bag_stats, 'before': bag_before}},
           'heart': hd, 'shop': shop, 'offers': off, 'legendTap': lt, 'poor': poor, 'dailyBuy': buyres, 'g320': g320}
    json.dump(out, open(os.path.join(OUT, 'verify-v12886.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('==== RESULT %d/%d fails=%s' % (len(res) - len(fails), len(res), fails), flush=True)
    br.close()
    server.shutdown()
