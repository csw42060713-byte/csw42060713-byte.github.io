# -*- coding: utf-8 -*-
"""v1.28.44 — Google Play 피처 그래픽 1024×500 생성기.

  실제 3D 인게임 장면(1인칭 랠리 · 체전 결승 아레나 · HUD 숨김)을 1024×500 @2x 로 캡처해
  오른쪽 절반에 두고, 왼쪽에는 딥 코트 그린(#0b1f1a) 그라데이션 + 타이포(SMASH RALLY 3D)를
  얹은 1024×500 24비트 PNG 를 만듭니다.

  python3 test/_feature12844.py
  → store/play-feature-1024x500.png · downloads/v12844-play-feature-1024x500.png
    downloads/v12844-feature-scene-1p.png (원본 장면 2048×1000) · downloads/v12844-feature-scene-crop.png
"""
import base64
import json
import os
import shutil
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
from PIL import Image

ROOT = P.ROOT
OUT = ROOT + '/downloads'
STORE = ROOT + '/store'
TMP = '/workspace/tmp/feat12844'
FONT_DIR = '/workspace/work/promo/fonts'
FONTS = {'KBlack': 'NotoSansKR-Black.ttf', 'KBold': 'NotoSansKR-Bold.ttf', 'KXBold': 'NotoSansKR-ExtraBold.ttf'}
PORT = 9491
W, H = 1024, 500
CROP_X0 = 260          # 1024 기준 오른쪽 패널로 넣을 장면의 왼쪽 시작점
PANEL_W = 594          # 오른쪽 패널 폭 (1024 - 430)

# 1인칭 · 체전 결승 · 상대 수비 자세 · 셔틀콕 공중(링 가이드와 함께)
SCENE_JS = """() => { const S = window.__SR;
  S.setTier(4);
  S.start({ diff: 'elite', view: '1p' });
  S.step(0.4);
  S.setupRally({ x: -1.3, y: 2.0, z: -0.4, vx: 0.2, vy: -1.4, vz: -3.0, from: 'ai', shots: 5, px: -0.2, pz: -2.4 });
  S.opp().x = -0.8; S.opp().z = 3.0; S.opp().athlete.root.position.set(-0.8, 0, 3.0);
  S.tick(1 / 120);
  S.render();
  document.querySelectorAll('.screen,.overlay,#hud').forEach(e => e.classList.add('hidden'));
  const cv = document.getElementById('scene');
  return { cam: S.cam(), cw: cv.width, ch: cv.height, perf: S.perf(), pace: S.pace() };
}"""

HTML = """<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"/>
<style>
@font-face { font-family: 'KBlack'; src: url('NotoSansKR-Black.ttf'); }
@font-face { font-family: 'KBold'; src: url('NotoSansKR-Bold.ttf'); }
@font-face { font-family: 'KXBold'; src: url('NotoSansKR-ExtraBold.ttf'); }
* { margin:0; padding:0; box-sizing:border-box; }
html, body { width:1024px; height:500px; overflow:hidden; background:#0b1f1a; }
.fg { position:relative; width:1024px; height:500px; overflow:hidden;
  background: linear-gradient(155deg, #071611 0%, #0b1f1a 42%, #0e2d22 72%, #12402f 100%); }
.fg::before { content:""; position:absolute; left:-120px; bottom:-180px; width:640px; height:640px; border-radius:50%;
  border:44px solid rgba(216,255,94,0.055); pointer-events:none; }
.scene { position:absolute; right:0; top:0; width:594px; height:500px;
  background: url('scene-crop.png') center / 594px 500px no-repeat; }
.fade { position:absolute; inset:0;
  background: linear-gradient(90deg, #0b1f1a 0px, #0b1f1a 432px, rgba(11,31,26,0.95) 460px, rgba(11,31,26,0.66) 506px, rgba(11,31,26,0.26) 558px, rgba(11,31,26,0) 612px); }
.fade2 { position:absolute; inset:0;
  background: linear-gradient(180deg, rgba(11,31,26,0.30) 0%, rgba(11,31,26,0) 22%, rgba(11,31,26,0) 78%, rgba(11,31,26,0.42) 100%); pointer-events:none; }
.copy { position:absolute; left:58px; top:66px; width:372px; color:#fff; }
.eyebrow { display:flex; align-items:center; gap:9px; font-family:'KXBold'; font-size:16px; letter-spacing:-0.01em; color:#d8ff5e; }
.eyebrow::before { content:""; width:22px; height:3px; border-radius:2px; background:#d8ff5e; display:inline-block; }
h1 { margin-top:15px; font-family:'KBlack'; font-weight:900; line-height:0.94; letter-spacing:-0.035em; }
h1 .l1 { display:block; font-size:84px; }
h1 .l2 { display:block; font-size:74px; margin-top:2px; }
h1 .lime { color:#d8ff5e; }
.rule { width:44px; height:4px; border-radius:2px; background:#d8ff5e; margin:20px 0 14px; }
.tag { font-family:'KBold'; font-size:26px; letter-spacing:-0.02em; color:rgba(255,255,255,0.96); }
.chips { display:flex; gap:8px; margin-top:20px; list-style:none; flex-wrap:nowrap; }
.chips li { font-family:'KXBold'; font-size:14px; color:#eaf6ee; background:rgba(255,255,255,0.075);
  border:1px solid rgba(216,255,94,0.42); border-radius:999px; padding:6px 12px; white-space:nowrap; }
.chips li b { color:#d8ff5e; font-weight:900; }
</style></head>
<body><div class="fg">
  <div class="scene"></div>
  <div class="fade"></div>
  <div class="fade2"></div>
  <div class="copy">
    <div class="eyebrow">3D 실내 체육관 단식 배드민턴</div>
    <h1><span class="l1">SMASH</span><span class="l2">RALLY <span class="lime">3D</span></span></h1>
    <div class="rule"></div>
    <div class="tag">손끝으로 치는 3D 배드민턴</div>
    <ul class="chips"><li><b>9</b>가지 구질</li><li><b>4</b>단계 AI</li><li>오프라인 플레이</li></ul>
  </div>
</div></body></html>
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(STORE, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    src_scene = os.path.join(OUT, 'v12844-feature-scene-1p.png')
    crop = os.path.join(OUT, 'v12844-feature-scene-crop.png')

    with sync_playwright() as p:
        P.serve(PORT)
        b = P.launch(p)
        errs = []
        ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2, is_mobile=False,
                            has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
        pg = ctx.new_page()
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.goto('http://127.0.0.1:%d/?test=1&nc=feat44' % PORT, wait_until='load', timeout=60000)
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(400)
        info = pg.evaluate(SCENE_JS)
        pg.wait_for_timeout(250)
        pg.screenshot(path=src_scene)
        ctx.close()

        # 장면 자르기 — 2x(2048×1000) → 오른쪽 패널용 1188×1000 (594×500 @2x)
        im = Image.open(src_scene).convert('RGB')
        x0 = CROP_X0 * 2
        im.crop((x0, 0, x0 + PANEL_W * 2, H * 2)).save(crop)

        # 타이포·그라데이션 합성 (1024×500 @2x → LANCZOS 1024×500)
        for fn in FONTS.values():
            src = os.path.join(FONT_DIR, fn)
            if os.path.exists(src):
                shutil.copyfile(src, os.path.join(TMP, fn))
        shutil.copyfile(crop, os.path.join(TMP, 'scene-crop.png'))
        html_path = os.path.join(TMP, 'feature.html')
        open(html_path, 'w', encoding='utf-8').write(HTML)
        ctx2 = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2)
        pg2 = ctx2.new_page()
        pg2.on('console', lambda m: errs.append('fg console: ' + m.text) if m.type == 'error' else None)
        pg2.on('pageerror', lambda e: errs.append('fg pageerror: ' + str(e)))
        pg2.goto('file://' + html_path, wait_until='load')
        pg2.evaluate('() => document.fonts.ready')
        pg2.wait_for_timeout(400)
        out2x = os.path.join(TMP, 'feature-2x.png')
        pg2.screenshot(path=out2x)
        ctx2.close()
        b.close()

    fin = Image.open(out2x).convert('RGB').resize((W, H), Image.LANCZOS)
    fin.save(os.path.join(STORE, 'play-feature-1024x500.png'), optimize=True)
    fin.save(os.path.join(OUT, 'v12844-play-feature-1024x500.png'), optimize=True)

    chk = Image.open(os.path.join(STORE, 'play-feature-1024x500.png'))
    print(json.dumps({'store': os.path.join(STORE, 'play-feature-1024x500.png'), 'size': chk.size, 'mode': chk.mode,
                      'scene': info, 'errs': errs[:3]}, ensure_ascii=False))


if __name__ == '__main__':
    main()
