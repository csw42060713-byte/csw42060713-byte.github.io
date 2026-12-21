"""v1.28.10 — 반바지 밑단(톱니/안티앨리어싱) 검토용 근접 캡처 + 렌더 통계.

  python3 test/_hem12810.py [tag=v12810-before]

1) 준비 자세 근접(밑단 실루엣)  2) 샤세 최대 보폭 근접  3) 인게임 3인칭 기본 카메라 거리
"""
import json
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

tag = sys.argv[1] if len(sys.argv) > 1 else 'v12810-before'
PORT = 9316
OUT = P.ROOT + '/downloads'
P.serve(PORT)


def main():
    with sync_playwright() as p:
        b = P.launch(p)
        ctx = b.new_context(viewport={'width': 390, 'height': 520}, device_scale_factor=1.3,
                            is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        pg.goto('http://127.0.0.1:%d/?test=1&nc=hem12810' % PORT, wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4);"
                    " document.querySelectorAll('.hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,#hud').forEach(e=>{ if(e) e.style.display='none'; }); }")
        errs = []
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        out = {}

        # 1) 준비 자세 근접
        pg.evaluate("""() => { const S = window.__SR, b = S.body();
            S.setupRally({ shots: 3, px: 0, pz: -1.7 }); S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
            S.P.x = 0; S.P.z = -1.7; S.P.vx = 0; S.P.vz = 0; S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.recoverT = 0;
            b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0;
            for (let i = 0; i < 50; i++) S.tick(1 / 60);
            S.camAt(S.P.x + 0.25, 1.02, S.P.z + 1.05, S.P.x, 0.88, S.P.z, 34); S.render(); }""")
        f = os.path.join(OUT, '%s-hem-ready-close.png' % tag)
        pg.screenshot(path=f); out['ready_shot'] = f
        out['perf_close'] = pg.evaluate("() => window.__SR.perf()")

        # 2) 샤세 최대 보폭 근접 (v1288 zoom 과 같은 구도)
        pg.evaluate("""() => { const S = window.__SR, b = S.body();
            S.setupRally({ shots: 3, px: 0, pz: -1.2 }); S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
            S.P.x = 0; S.P.z = -1.2; S.P.vx = 0; S.P.vz = 0; S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = '';
            b.ik.dirX = -1; b.ik.dirZ = 0; b.ik.last = ''; b.ik.init = false; b.ik.spdS = 0;
            for (let i = 0; i < 40; i++) S.tick(1 / 60);
            S.input.move.x = 1; S.input.move.y = 0;
            for (let i = 0; i < 20; i++) S.tick(1 / 60);
            S.camAt(S.P.x + 0.2, 1.05, S.P.z + 1.55, S.P.x, 0.86, S.P.z, 34); S.render(); }""")
        f = os.path.join(OUT, '%s-hem-chasse-close.png' % tag)
        pg.screenshot(path=f); out['chasse_shot'] = f
        pg.evaluate("() => { window.__SR.input.move.x = 0; }")

        # 3) 인게임 기본 3인칭 카메라(가장 먼 실제 플레이 거리) — HUD 복원 후 캡처
        pg.evaluate("""() => { const S = window.__SR; S.G.phase = 'rally';
            S.setupRally({ shots: 2, px: 0, pz: -2.2 }); S.G.phase = 'rally'; S.P.x = 0; S.P.z = -2.2; S.P.recoverT = 0; S.input.move.x = 0; S.input.move.y = 0;
            S.step(0.5); }""")
        out['perf_game'] = pg.evaluate("() => window.__SR.perf()")
        out['dpr'] = pg.evaluate("() => window.__SR.pace().dpr")
        f = os.path.join(OUT, '%s-hem-gamecam.png' % tag)
        pg.screenshot(path=f); out['gamecam_shot'] = f
        print(json.dumps(out, ensure_ascii=False))
        print('errors', errs[:3])
        b.close()


if __name__ == '__main__':
    main()
