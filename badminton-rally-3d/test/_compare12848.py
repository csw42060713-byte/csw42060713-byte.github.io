# -*- coding: utf-8 -*-
"""v1.28.48 — 풋워크(런지 착지→복귀) 3인칭 뒷자세 연속 프레임 비교 시트.

  python3 test/_compare12848.py before <root_dir>   # 이전 버전(HEAD worktree) 캡처
  python3 test/_compare12848.py after               # 현재 작업본 캡처
  python3 test/_compare12848.py compose             # downloads/v12848-footwork-compare.png

같은 tick 시나리오(diagFwdR: 대각 런지 → 히트 → 중앙 복귀)를 60Hz 로 돌려
준비~이동~착지~복귀~정착 프레임을 인게임 3인칭 카메라로 찍습니다.
"""
import http.server
import os
import socketserver
import sys
import threading

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
import _playlib as P

OUT = '/workspace/downloads'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'

JS_SEQ = r"""(target) => {
  const S = window.__SR, b = S.body();
  S.setupRally({ shots: 3, px: 0, pz: -1.45 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = 0; S.P.z = -1.45; S.P.vx = 0; S.P.vz = 0;
  S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.smx = 0; S.P.smz = 0;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0;
  S.input.move.x = 0; S.input.move.y = 0;
  for (let i = 0; i < 45; i++) S.tick(1 / 60);
  const nApproach = target < 0 ? -target : 20;
  S.input.move.x = -0.70; S.input.move.y = -0.70;
  for (let i = 0; i < nApproach; i++) S.tick(1 / 60);
  if (target < 0) return { i: target, x: +S.P.x.toFixed(2), z: +S.P.z.toFixed(2) };
  S.input.move.x = 0; S.input.move.y = 0;
  S.tick(1 / 60);
  if (target === 0) return { i: 0, x: +S.P.x.toFixed(2), z: +S.P.z.toFixed(2) };
  S.P.lunge = Math.max(S.P.lunge || 0, 0.85); S.P.recoverT = 0.75;
  for (let i = 0; i < target; i++) S.tick(1 / 60);
  return { i: target, x: +S.P.x.toFixed(2), z: +S.P.z.toFixed(2) };
}"""

# 음수 = 이동(어프로치) 프레임, 0 = 런지 착지(히트), 양수 = 복귀 경과 프레임
FRAMES = [-6, 0, 1, 3, 6, 10, 16, 32]
CAM = "S.camAt(P.x + 0.75, 1.38, P.z - 3.05, P.x, 0.86, P.z, 46);"
FRAME_LABEL = {-6: '이동 14f', 0: '런지 착지 20f', 1: '인계 21f', 3: '인계 23f', 6: '인계 26f',
               10: '복귀 30f', 16: '복귀 36f', 32: '복귀 52f'}
HIDE = ("() => { document.querySelectorAll('.toast,#toast,.hud,.top-actions,.scoreboard,.vitals,#stick,"
        "#hint,#callout,.callout,#coach,#coach-pop,#speed-badge,.special-stack,#tactic-hud,#fever-btn,#tech-btn,#jump-btn,"
        "#swipe-trail-canvas').forEach(e => { if (e) e.style.display = 'none'; }); }")


def serve_dir(port, root):
    socketserver.TCPServer.allow_reuse_address = True

    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    httpd = socketserver.TCPServer(('127.0.0.1', port), lambda *a, **k: Q(*a, directory=root, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def capture(tag, root=None, port=9471):
    root = root or P.ROOT
    serve_dir(port, root)
    shots = []
    with sync_playwright() as p:
        b = P.launch(p)
        ctx = b.new_context(viewport={'width': 390, 'height': 300}, device_scale_factor=1.4,
                            is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        pg.goto('http://127.0.0.1:%d/?test=1&nc=%s' % (port, tag), wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")
        pg.evaluate(HIDE)
        errs = []
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        for i in FRAMES:
            pg.evaluate(JS_SEQ, i)
            pg.evaluate(HIDE)
            pg.evaluate("() => { const S = window.__SR, P = S.state().p; %s S.render(); }" % CAM)
            path = os.path.join(OUT, '%s-foot-%s.png' % (tag, str(i).replace('-', 'm')))
            pg.screenshot(path=path)
            shots.append((i, path))
        b.close()
    print('captured', tag, len(shots), 'errs', errs[:4])


def compose():
    f = ImageFont.truetype(FONT, 13)
    f2 = ImageFont.truetype(FONT, 15)
    cw, ch = 340, 262
    lab_before = 'BEFORE  v1.28.47'
    lab_after = 'AFTER  v1.28.48'
    rows = []
    for tag, lab in (('v12847before', lab_before), ('v12848after', lab_after)):
        im = Image.new('RGB', (cw * len(FRAMES), ch), (238, 242, 245))
        dr = ImageDraw.Draw(im)
        for k, i in enumerate(FRAMES):
            p = os.path.join(OUT, '%s-foot-%s.png' % (tag, str(i).replace('-', 'm')))
            if not os.path.exists(p):
                continue
            cell = Image.open(p).convert('RGB').resize((cw, ch), Image.LANCZOS)
            im.paste(cell, (k * cw, 0))
            dr.rectangle([k * cw, 0, k * cw + cw, 20], fill=(10, 36, 24))
            dr.text((k * cw + 5, 1), '%s · %s' % (lab, FRAME_LABEL.get(i, '%df' % i)), font=f, fill=(225, 255, 215))
        rows.append(im)
    title_h = 26
    note_h = 22
    W = rows[0].width
    H = title_h + rows[0].height * 2 + 8 + note_h
    out = Image.new('RGB', (W, H), (238, 242, 245))
    dr = ImageDraw.Draw(out)
    dr.rectangle([0, 0, W, title_h], fill=(22, 44, 78))
    dr.text((8, 3), 'SMASH RALLY 3D v1.28.48 — 3인칭 뒷자세: 준비→대각 이동→런지 착지→복귀→정착 (60Hz 연속 프레임)',
            font=f2, fill=(255, 255, 255))
    out.paste(rows[0], (0, title_h))
    out.paste(rows[1], (0, title_h + rows[0].height + 4))
    dr.text((8, H - note_h + 3),
            'v1.28.48: 포즈→IK 인계 가속(복귀 90/s·55/s) · 복귀 스텝 짧게(≤0.38m·이징 trap) · 공중 발끝 수평 보정(밑창 스침 제거) · 최대 신장 골반하강 완만(1.6m/s)',
            font=f, fill=(30, 40, 50))
    path = os.path.join(OUT, 'v12848-footwork-compare.png')
    out.save(path)
    print('saved', path, out.size)


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'after'
    if arg == 'compose':
        compose()
    elif arg == 'before':
        capture('v12847before', sys.argv[2] if len(sys.argv) > 2 else None, 9471)
    else:
        capture('v12848after', None, 9472)
