# -*- coding: utf-8 -*-
"""v1.28.37 전/후 비교 캡처 — v1.28.36(HEAD 스냅샷) vs 현재 작업 트리.

  python3 test/_cmp12837.py before   # HEAD 스냅샷(/workspace/tmp/before37)에서 캡처
  python3 test/_cmp12837.py after    # 현재 작업 트리에서 캡처
  python3 test/_cmp12837.py sheet    # 비교 시트 합성

캡처: downloads/cmp12837-<tag>-*.png
"""
import http.server
import json
import math
import os
import shutil
import socketserver
import subprocess
import sys
import threading

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
from PIL import Image, ImageDraw, ImageFont


def font(sz):
    for fp in ['/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', '/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc',
               '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, sz)
            except Exception:
                pass
    return ImageFont.load_default()

F12 = font(12)
F13 = font(13)

ROOT = P.ROOT
OUT = ROOT + '/downloads'
SNAP = '/workspace/tmp/before37/badminton-rally-3d'
MODE = sys.argv[1] if len(sys.argv) > 1 else 'after'


def serve_dir(port, directory):
    socketserver.TCPServer.allow_reuse_address = True

    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    httpd = socketserver.TCPServer(('127.0.0.1', port), lambda *a, **k: Q(*a, directory=directory, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def make_snapshot():
    if os.path.isdir(SNAP):
        shutil.rmtree(SNAP)
    os.makedirs('/workspace/tmp/before37', exist_ok=True)
    subprocess.run('git -C /workspace/work/badminton-rally-3d archive HEAD badminton-rally-3d | tar -x -C /workspace/tmp/before37', shell=True, check=True)


GUIDE_SETUP = """(o) => {
  const S = window.__SR;
  S.start({ diff: 'mid', view: o.view }); S.step(0.3);
  S.setupRally({ x: 0.6, y: 3.6, z: 2.0, vx: -0.4, vy: 1.5, vz: -5.2, from: 'ai', shots: 3, px: 0.3, pz: -3.3 });
  S.G.guide.on = true; S.G.guideLive = -1e9;
  let g = 0; while (S.G.sh.z >= 0.0 && g < 140) { S.tick(1 / 60); g++; }
  for (let i = 0; i < 12; i++) S.tick(1 / 60);
  S.render();
}"""

SIDE_CAM = lambda: pg_eval_cam
pg_eval_cam = """(o) => { const S = window.__SR, P = S.P; S.orbit(null); S.camAt(P.x + Math.sin(o.a)*o.d, o.h, P.z + Math.cos(o.a)*o.d, P.x, o.ly, P.z, o.fov); }"""

HIDE = "document.querySelectorAll('#hud,.hud,.top-actions,.vitals,#stick,#swipe-trail-canvas,.toast,#toast,#hint,#serve-ui,#tactic-badge,#tactic-strip,.scoreboard').forEach(e=>{if(e) e.style.display='none';});"

LAND_SETUP = """() => {
  const S = window.__SR, b = S.body(), P = S.P;
  S.start({ diff: 'mid', view: '3p' }); S.step(0.3);
  document.querySelectorAll('#hud,.hud,.top-actions,.vitals,#stick,#swipe-trail-canvas,.toast,#toast,#hint,#serve-ui,.tactic-badge,#scoreboard,.sb-wrap,#topbar,#top-bar,.topbar').forEach(e=>{if(e) e.style.display='none';});
  S.setupRally({ shots: 3, px: 0, pz: -1.7 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  P.x = 0; P.z = -1.7; P.vx = 0; P.vz = 0; P.vy = 0;
  P.stepT = 0; P.stepHold = 0; P.lunge = 0; P.stepKind = ''; P.lungeHold = 0;
  P.recoverT = 0; P.bodyJump = 0; P.air = false; P.jy = 0; P.jvy = 0; P.jumpCd = 0; P.jumpWind = 0; P.land = 0;
  P.stamina = 100;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
  S.input.move.x = 0; S.input.move.y = 0;
  for (let i = 0; i < 45; i++) S.tick(1 / 60);
  S.jump();
  for (let i = 0; i < 18; i++) S.tick(1 / 60);
  b.swing('jumpSmash', {});
}"""

LAND_TICK = """() => {
  const S = window.__SR, b = S.body(), P = S.P;
  S.tick(1 / 60);
  return { jy: +P.jy.toFixed(3), air: !!P.air, land: +(P.land || 0).toFixed(2),
    kneeR: +(b.legL.knee.rotation.x * 57.2958).toFixed(1), kneeL: +(b.legR.knee.rotation.x * 57.2958).toFixed(1),
    spineF: +(b.torso.rotation.x * 57.2958).toFixed(1), hipY: +b.hips.position.y.toFixed(3) };
}"""

GAZE_SETUP = """(y) => {
  const S = window.__SR;
  S.start({ diff: 'mid', view: '3p' }); S.step(0.3);
  document.querySelectorAll('#hud,.hud,.top-actions,.vitals,#stick,#swipe-trail-canvas,.toast,#toast,#hint,#serve-ui,#scoreboard,.sb-wrap,#topbar,#top-bar,.topbar').forEach(e=>{if(e) e.style.display='none';});
  S.setupRally({ x: 0, y: y, z: -0.8, vx: 0, vy: 0, vz: -0.6, from: 'ai', shots: 3, px: 0, pz: -1.7 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true;
  for (let i = 0; i < 40; i++) { S.G.sh.y = y; S.G.sh.vy = 0; S.G.sh.x = 0; S.G.sh.z = -0.8; S.tick(1 / 60); }
  const b = S.body(); const V = b.root.position.constructor, Q = b.root.quaternion.constructor;
  const q = b.head.getWorldQuaternion(new Q()); const f = new V(0, 0, 1).applyQuaternion(q);
  return { y: y, hrx: +b.head.rotation.x.toFixed(3), fwdY: +f.y.toFixed(3) };
}"""

with sync_playwright() as p:
    if MODE == 'before':
        make_snapshot()
        serve_dir(9440, SNAP)
        BASE = 'http://127.0.0.1:9440/?test=1&nc=cmp37b'
        TAG = 'before37'
    elif MODE == 'after':
        serve_dir(9441, ROOT)
        BASE = 'http://127.0.0.1:9441/?test=1&nc=cmp37a'
        TAG = 'after37'
    else:
        TAG = None

    if MODE in ('before', 'after'):
        b = P.launch(p)
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.5, is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.goto(BASE, wait_until='load', timeout=60000)
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(300)
        meta = {}

        # A. 가이드 아크 (3p / 1p)
        for view in ('3p', '1p'):
            pg.evaluate(GUIDE_SETUP, {'view': view})
            pg.screenshot(path=os.path.join(OUT, 'cmp12837-%s-guide-%s.png' % (TAG, view)))
            meta['guide_' + view] = pg.evaluate("() => ({ guide: window.__SR.guide(), arcFn: typeof window.__SR.guideArc === 'function' ? window.__SR.guideArc() : null })")

        # B. 점프 스매시 착지 (측면)
        pg.evaluate(LAND_SETUP)
        frames = []
        td = -1
        for i in range(90):
            st = pg.evaluate(LAND_TICK)
            if td < 0 and st['jy'] == 0 and i > 25:
                td = i
            if td >= 0:
                off = i - td
                if off in (0, 3, 6, 9, 14):
                    pg.evaluate(pg_eval_cam, {'a': math.pi + 1.30, 'd': 4.0, 'h': 1.12, 'ly': 1.02, 'fov': 42})
                    pg.screenshot(path=os.path.join(OUT, 'cmp12837-%s-land-f%d.png' % (TAG, off)))
                    frames.append({'off': off, **st})
                if off >= 14:
                    break
        meta['land'] = frames

        # C. 시선 (정면 3/4)
        for nm, y in (('high', 4.4), ('low', 0.9)):
            g = pg.evaluate(GAZE_SETUP, y)
            meta['gaze_' + nm] = g
            pg.evaluate(pg_eval_cam, {'a': 0.55, 'd': 4.4, 'h': 1.72, 'ly': 1.50, 'fov': 38})
            pg.screenshot(path=os.path.join(OUT, 'cmp12837-%s-gaze-%s.png' % (TAG, nm)))
        json.dump(meta, open(os.path.join(OUT, 'cmp12837-%s.json' % TAG), 'w'), ensure_ascii=False)
        print(TAG, json.dumps(meta, ensure_ascii=False)[:900])
        print('ERRS', errs[:4])
        b.close()
    else:
        # 시트 합성
        W = 300
        def load(tag, name):
            return Image.open(os.path.join(OUT, 'cmp12837-%s-%s.png' % (tag, name))).convert('RGB')

        # 1) 가이드 아크 비교 (before/after × 3p/1p)
        cells = [('before37', 'guide-3p', 'v1.28.36 · 3인칭 (링만)'), ('after37', 'guide-3p', 'v1.28.37 · 3인칭 (+예상 궤적 아크)'),
                 ('before37', 'guide-1p', 'v1.28.36 · 1인칭'), ('after37', 'guide-1p', 'v1.28.37 · 1인칭 (+아크)')]
        h = int(W * 844 / 390)
        sheet = Image.new('RGB', (W * 2, (h + 22) * 2), (18, 20, 24))
        dr = ImageDraw.Draw(sheet)
        for i, (tg, nm, lbl) in enumerate(cells):
            im = load(tg, nm).resize((W, h))
            x, y = (i % 2) * W, (i // 2) * (h + 22)
            sheet.paste(im, (x, y + 22))
            dr.text((x + 6, y + 5), lbl, fill=(255, 220, 90), font=F13)
        sheet.save(os.path.join(OUT, 'v12837-guide-arc-compare.png'))

        # 2) 착지 비교 (before/after × td+0,3,6,9,14)
        mb = json.load(open(os.path.join(OUT, 'cmp12837-before37.json')))
        ma = json.load(open(os.path.join(OUT, 'cmp12837-after37.json')))
        offs = [0, 3, 6, 9, 14]
        cw = 210
        chh = int(cw * 844 / 390)
        sheet = Image.new('RGB', (cw * len(offs), (chh + 44) * 2), (18, 20, 24))
        dr = ImageDraw.Draw(sheet)
        for r, (tg, meta, lbl) in enumerate((('before37', mb, 'v1.28.36'), ('after37', ma, 'v1.28.37'))):
            for c, off in enumerate(offs):
                im = load(tg, 'land-f%d' % off).resize((cw, chh))
                x, y = c * cw, r * (chh + 44)
                sheet.paste(im, (x, y + 44))
                fr = next((f for f in meta['land'] if f['off'] == off), {})
                dr.text((x + 5, y + 4), '%s · 착지+%df (%.2fs)' % (lbl, off, off / 60.0), fill=(255, 220, 90), font=F12)
                dr.text((x + 5, y + 20), '무릎R %.1f° · 척추 %.1f° · land %.2f' % (fr.get('kneeR', 0), fr.get('spineF', 0), fr.get('land', 0)), fill=(190, 235, 255), font=F12)
        sheet.save(os.path.join(OUT, 'v12837-landing-compare.png'))

        # 3) 시선 비교 (before/after × high/low)
        cells = [('before37', 'gaze-high', 'v1.28.36 · 높은 공 (잘못: 고개 숙임)', 'gaze_high'),
                 ('after37', 'gaze-high', 'v1.28.37 · 높은 공 (올려다봄)', 'gaze_high'),
                 ('before37', 'gaze-low', 'v1.28.36 · 낮은 공 (잘못: 고개 듦)', 'gaze_low'),
                 ('after37', 'gaze-low', 'v1.28.37 · 낮은 공 (내려다봄)', 'gaze_low')]
        cw2 = 260
        ch2 = int(cw2 * 844 / 390)
        sheet = Image.new('RGB', (cw2 * 2, (ch2 + 40) * 2), (18, 20, 24))
        dr = ImageDraw.Draw(sheet)
        for i, (tg, nm, lbl, key) in enumerate(cells):
            meta = mb if tg == 'before37' else ma
            im = load(tg, nm).resize((cw2, ch2))
            x, y = (i % 2) * cw2, (i // 2) * (ch2 + 40)
            sheet.paste(im, (x, y + 40))
            g = meta[key]
            dr.text((x + 5, y + 4), lbl, fill=(255, 220, 90), font=F13)
            dr.text((x + 5, y + 20), '고개 회전 %.2f rad · 시선 fwdY %+.2f' % (g['hrx'], g['fwdY']), fill=(190, 235, 255), font=F12)
        sheet.save(os.path.join(OUT, 'v12837-gaze-compare.png'))
        print('sheets written')
