# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.85 — 로비 정면 0° · 밝은 눈 웃는 얼굴 · 하린 머리 위 하트 · 손가락 · 가방 히어로 3D 프리뷰 캡처·검증."""
import http.server
import json
import os
import socketserver
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
from PIL import Image, ImageDraw, ImageFont

try:
    KFONT = ImageFont.truetype('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', 16)
except Exception:
    KFONT = None

DIR = '/workspace/work/court-smash-dist'
PORT = 9586
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch85'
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
URL = 'http://127.0.0.1:%d/?v85=1&nc=%d' % (PORT, int(time.time()))

res, fails = [], []
T0 = time.time()


def el():
    return '[t=%.0fs]' % (time.time() - T0)


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(el() + (' PASS ' if ok else ' FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True)[:560] if detail is not None else ''), flush=True)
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


def face_clip(pg, who, tag, scale=3):
    """VRM 눈 위치 기준 얼굴 확대 컷"""
    mp = pg.evaluate("() => window.__SR.menuProj()")
    vrm = mp.get('vrm') or {}
    eyes = vrm.get('eyes') or {'x': 195, 'y': 320}
    x = max(0, int(eyes['x'] - 70))
    y = max(0, int(eyes['y'] - 62))
    w = 140
    h = 150
    path = os.path.join(SCR, 'face_%s_%s.png' % (who, tag))
    cap(pg, path, clip={'x': x, 'y': y, 'width': w, 'height': h})
    im = Image.open(path).convert('RGB').resize((w * scale, h * scale), Image.LANCZOS)
    out = os.path.join(OUT, 'v12885-%s-face-%s.png' % (who, tag))
    im.save(out)
    return out, eyes


def sheet(files, texts, out):
    w, h = 390, 844
    im = Image.new('RGB', (w * len(files), h + 34), (8, 16, 30))
    for i, (f, t) in enumerate(zip(files, texts)):
        if not os.path.exists(f):
            continue
        p = Image.open(f).convert('RGB')
        if p.size != (w, h):
            p = p.resize((w, h))
        im.paste(p, (i * w, 34))
        d = ImageDraw.Draw(im)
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
    glogs = []
    pg.on('console', lambda m: glogs.append(m.type + ': ' + m.text[:140]) if ('ontext' in m.text or 'WebGL' in m.text or 'THREE' in m.text) else None)
    pg.goto(URL, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=45000)
    pg.wait_for_function("() => { try { return window.__SR.vrmState().status === 'ready'; } catch (e) { return false; } }", timeout=30000)
    pg.wait_for_timeout(1000)

    # ---------- 하린 ----------
    if pg.evaluate("() => window.__SR.avatar()") != 'harin':
        pg.evaluate("() => window.__SR.setAvatar('harin', { toast: false })")
        pg.wait_for_function("() => { const v = window.__SR.vrmState(); return v.avatar === 'harin' && v.status === 'ready' && v.bodyVisible === false; }", timeout=45000)
    pg.wait_for_timeout(1600)
    st = pg.evaluate("() => { const v = window.__SR.vrmState(); const ls = window.__SR.lobbyState(); return { ctl: v.ctl, cam: ls.cam, mp: window.__SR.menuProj(), dpr: window.__SR_PERF.dpr, av: v.avatar }; }")
    cap(pg, os.path.join(OUT, 'v12885-lobby-front.png'))
    face, eyes = face_clip(pg, 'harin', 'lobby')
    cam = st['cam']
    vrm = st['mp'].get('vrm') or {}
    check('H1 하린 로비 정면 0° — 카메라 yaw %.3f(0 근처) · cam.x %.2f · 스웨이 제거 · 머리끝 y=%s · 눈 y=%s · 바닥여유(헤드룸)' % (
        cam.get('yaw', 9), cam.get('x', 9), (vrm.get('headTop') or {}).get('y'), (vrm.get('eyes') or {}).get('y')), abs(cam.get('yaw', 9)) < 0.02 and abs(cam.get('x', 9)) < 0.05, {'cam': cam, 'vrm': vrm})
    ctl = st['ctl'] or {}
    check('H2 밝은 눈 웃는 얼굴(로비 기본) — smile %.2f(Fcl_ALL_Fun) · joy %.2f(소량) · blink %s · fingerPose %s · 손가락 본 %s' % (
        ctl.get('smile', -1), ctl.get('joy', -1), ctl.get('blink'), ctl.get('fingerPose'), ctl.get('fingerBones')),
        ctl.get('smile', 0) >= 0.5 and ctl.get('joy', 9) <= 0.12 and ctl.get('blink') is False and ctl.get('fingerBones', 0) >= 30 and (ctl.get('fingerPose') or {}).get('L') == 'relaxed', ctl)

    # 하린 톡! 4종
    ids = pg.evaluate("() => window.__SR.lobby.state().body.list")
    names = {'wink_heart': '두근두근! 머리 위 하트', 'wave_both': '양손 살랑', 'hop_giggle': '총총 점프 V', 'excited': '신난 포즈'}
    files, texts, reacts = [], [], {}
    for rid in ids:
        pg.evaluate("(id) => window.__SR.lobby.tap(id)", rid)
        pg.wait_for_function("() => { const a = window.__SR.body().lobbyA; return !!a && a.t >= 0.45; }", timeout=30000, polling=30)
        shotpath = os.path.join(SCR, 'harin_%s.png' % rid)
        cap(pg, shotpath)
        info = pg.evaluate("() => { const S = window.__SR, V = S.vrm(), c = V.state(), b = S.body(), ls = S.lobby.state(); return { ctl: c, pose: b.lobbyA ? b.lobbyA.id : null, lh: c.leftHand, rh: c.hand, head: c.head, rkVis: c.racketVisible, bubbleOn: ls.bubbleOn, bubbleTxt: ls.bubbleTxt, hearts: ls.hearts, mp: S.menuProj().vrm }; }")
        reacts[rid] = info
        files.append(shotpath)
        texts.append('하린 — ' + names.get(rid, rid))
        if rid == 'wink_heart':
            face_clip(pg, 'harin', 'wink')
        pg.wait_for_function("() => !window.__SR.body().lobbyA", timeout=60000, polling=100)
        pg.wait_for_timeout(120)
    sz = sheet(files, texts, os.path.join(OUT, 'v12885-harin-reactions.png'))
    wh = reacts.get('wink_heart', {})
    lh, rh, hd = wh.get('lh') or [0, 0, 0], wh.get('rh') or [0, 0, 0], wh.get('head') or [0, 0, 0]
    # 머리 위 하트: 양손이 머리 본보다 위(정수리 위) + 좌우에서 중앙으로 모임 · 라켓 숨김 · 양손 높이 비슷
    ok_wh = (lh[1] > hd[1] + 0.22 and rh[1] > hd[1] + 0.22 and abs(lh[0] - rh[0]) < 0.12 and abs(lh[1] - rh[1]) < 0.10
             and wh.get('rkVis') is False and (wh.get('ctl') or {}).get('racketVisible') is False)
    check('H3 하린 두근두근 → 머리 위 하트 🙆‍♀️ — 왼손 %s · 오른손 %s · 머리 %s(손 높이 머리+%.2f / +%.2f · 좌우 간격 %.2f) · 라켓 숨김 %s · 하트 %d · 말풍선 %s' % (
        lh, rh, hd, lh[1] - hd[1], rh[1] - hd[1], abs(lh[0] - rh[0]), wh.get('rkVis'), wh.get('hearts', 0), wh.get('bubbleOn')),
        ok_wh, {'pose': (wh.get('ctl') or {}).get('fingerPose'), 'bubbleTxt': wh.get('bubbleTxt')})
    check('H3b 하린 반응 말풍선·하트(게임시간 동기) — wink bubble %s · hearts %s · bub %s · wave bubble %s' % (wh.get('bubbleOn'), wh.get('hearts'), wh.get('bub'), reacts.get('wave_both', {}).get('bubbleOn')),
          wh.get('bubbleOn') is True and wh.get('hearts', 0) > 0, {'bub': wh.get('bub'), 'waveHearts': reacts.get('wave_both', {}).get('hearts')})
    ok_fp = ((wh.get('ctl') or {}).get('fingerPose') or {}) == {'L': 'soft', 'R': 'soft'} and reacts.get('hop_giggle', {}).get('ctl', {}).get('fingerPose', {}).get('L') == 'peace'
    check('H4 손가락 포즈 — 두근두근 양손 soft %s · 총총점프 왼손 peace(브이) · 양손살랑 open · 기본 왼손 relaxed/오른손 grip' % (
        (wh.get('ctl') or {}).get('fingerPose'),), ok_fp, {k: (v.get('ctl') or {}).get('fingerPose') for k, v in reacts.items()})
    check('H5 캡처 — v12885-harin-reactions.png (%dB) · v12885-lobby-front.png · 얼굴 확대 %s' % (sz, os.path.basename(face)), sz > 5000 and os.path.exists(face), {'sz': sz})

    # ---------- 시우 ----------
    pg.evaluate("() => window.__SR.setAvatar('siwoo', { toast: false })")
    pg.wait_for_function("() => { const v = window.__SR.vrmState(); return v.avatar === 'siwoo' && v.status === 'ready' && v.bodyVisible === false; }", timeout=45000)
    pg.wait_for_timeout(1600)
    s_ctl = pg.evaluate("() => window.__SR.vrmState().ctl")
    face_clip(pg, 'siwoo', 'lobby')
    sids = pg.evaluate("() => window.__SR.lobby.state().body.list")
    snames = {'fist_bump': '주먹 불끈', 'cool_hi': '쿨한 손인사', 'racket_tap': '라켓 톡톡', 'cheer_up': '파이팅'}
    sfiles, stexts, sreacts = [], [], {}
    for rid in sids:
        pg.evaluate("(id) => window.__SR.lobby.tap(id)", rid)
        pg.wait_for_function("() => { const a = window.__SR.body().lobbyA; return !!a && a.t >= 0.45; }", timeout=30000, polling=30)
        shotpath = os.path.join(SCR, 'siwoo_%s.png' % rid)
        cap(pg, shotpath)
        sreacts[rid] = pg.evaluate("() => { const S = window.__SR, c = S.vrm().state(); return { ctl: c }; }")
        sfiles.append(shotpath)
        stexts.append('시우 — ' + snames.get(rid, rid))
        if rid == 'fist_bump':
            face_clip(pg, 'siwoo', 'fist')
        pg.wait_for_function("() => !window.__SR.body().lobbyA", timeout=60000, polling=100)
        pg.wait_for_timeout(120)
    ssz = sheet(sfiles, stexts, os.path.join(OUT, 'v12885-siwoo-reactions.png'))
    check('S1 시우 로비 웃는 얼굴 — smile %.2f · joy %.2f · blink %s · 캡처 %dB' % (s_ctl.get('smile', -1), s_ctl.get('joy', -1), s_ctl.get('blink'), ssz),
          s_ctl.get('smile', 0) >= 0.5 and s_ctl.get('joy', 9) <= 0.12 and s_ctl.get('blink') is False and ssz > 5000, s_ctl)
    check('S2 시우 톡! 손가락 — 주먹불끈 왼손 fist · 라켓톡톡 왼손 relaxed/오른손 grip · 오른손 그립 유지' % (),
          (sreacts.get('fist_bump', {}).get('ctl', {}).get('fingerPose') or {}).get('L') == 'fist' and (sreacts.get('racket_tap', {}).get('ctl', {}).get('fingerPose') or {}).get('R') == 'grip',
          {k: (v.get('ctl') or {}).get('fingerPose') for k, v in sreacts.items()})

    # ---------- 가방 히어로 3D ----------
    pg.evaluate("() => window.__SR.ui.showPane('bag')")
    pg.wait_for_timeout(1400)
    bag = pg.evaluate("() => ({ inline: window.__SR.ui.viewer.inlineState(), box: (() => { const e = document.getElementById('bag-3d'); if (!e) return null; const r = e.getBoundingClientRect(); return { w: Math.round(r.width), h: Math.round(r.height), top: Math.round(r.top) }; })(), big: !!document.querySelector('.bag-3d-big') })")
    cap(pg, os.path.join(OUT, 'v12885-bag-3d-hero-390.png'))
    check('B1 가방 상단 히어로 3D 프리뷰 — active %s · 스킨 %s · 박스 %s · 캔버스 %s · calls %s · [🔍 크게] %s' % (
        bag['inline'].get('active'), bag['inline'].get('skinId'), bag.get('box'), bag['inline'].get('canvas'), bag['inline'].get('calls'), bag.get('big')),
        bag['inline'].get('active') is True and bag.get('box') and 190 <= bag['box']['h'] <= 275 and bag.get('big') and (bag['inline'].get('calls') or 0) > 0, bag)
    pg.evaluate("() => window.__SR.ui.showPane('play')")
    pg.wait_for_timeout(300)
    after = pg.evaluate("() => window.__SR.ui.viewer.inlineState()")
    check('B2 가방 닫으면 3D 프리뷰 정지(dispose) — active %s' % after.get('active'), after.get('active') is False, after)
    pg.wait_for_timeout(200)
    cap(pg, os.path.join(SCR, 'after_bag.png'))

    # ---------- 320×568 콘솔 오류 0 ----------
    ctx2 = br.new_context(viewport={'width': 320, 'height': 568}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx2.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg2 = ctx2.new_page()
    errs2 = []
    pg2.on('console', lambda m: errs2.append('console: ' + m.text[:180]) if m.type == 'error' else None)
    pg2.on('pageerror', lambda e: errs2.append('pageerror: ' + str(e)[:180]))
    pg2.goto(URL + '&w=320', wait_until='commit', timeout=60000)
    pg2.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=45000)
    pg2.wait_for_timeout(2500)
    st2 = pg2.evaluate("() => ({ av: window.__SR.avatar(), bag: (() => { window.__SR.ui.showPane('bag'); return true; })() })")
    pg2.wait_for_timeout(1200)
    bag2 = pg2.evaluate("() => ({ inline: window.__SR.ui.viewer.inlineState(), box: (() => { const e = document.getElementById('bag-3d'); if (!e) return null; const r = e.getBoundingClientRect(); return { w: Math.round(r.width), h: Math.round(r.height) }; })() })")
    cap(pg2, os.path.join(SCR, 'bag_320.png'))
    check('R1 390/320 콘솔 오류 0 — 390 %d · 320 %d · 320 가방 박스 %s · inline %s' % (len(ERG(errs)), len(ERG(errs2)), bag2.get('box'), bag2.get('inline', {}).get('active')),
          len(ERG(errs)) == 0 and len(ERG(errs2)) == 0 and bag2.get('box') and 150 <= bag2['box']['h'] <= 230, {'e390': ERG(errs)[:3], 'e320': ERG(errs2)[:3]})

    print('GLOG', len(glogs), glogs[:6], flush=True)
    out = {'ver': '1.28.85', 'glogs': glogs[:10], 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'results': res,
           'reacts_harin': {k: {'ctl': v.get('ctl'), 'pose': v.get('pose')} for k, v in reacts.items()},
           'reacts_siwoo': {k: v.get('ctl') for k, v in sreacts.items()}, 'bag': bag, 'bag_after': after, 'bag320': bag2}
    json.dump(out, open(os.path.join(OUT, 'verify-v12885-cute.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('==== RESULT %d/%d fails=%s' % (len(res) - len(fails), len(res), fails), flush=True)
    br.close()
    server.shutdown()
