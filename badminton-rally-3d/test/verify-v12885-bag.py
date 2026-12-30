# -*- coding: utf-8 -*-
"""v1.28.85 — 가방 상단 히어로 3D 프리뷰 + 320 반응형 + 콘솔 오류 0"""
import http.server, json, os, socketserver, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

DIR = '/workspace/work/court-smash-dist'; PORT = 9587; OUT = '/workspace/downloads'; SCR = '/workspace/work/scratch85'
os.makedirs(SCR, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True
class Srv(socketserver.ThreadingTCPServer): daemon_threads = True
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
server = Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k))
threading.Thread(target=server.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/?v85b=1&nc=%d' % (PORT, int(time.time()))
res, fails = [], []
ERG = lambda errs: [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver Message' not in e and 'KHR_parallel_shader_compile' not in e]
def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail}); print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True)[:560] if detail is not None else ''), flush=True)
    if not ok: fails.append(name)
def cap(pg, path):
    for k in range(3):
        try: pg.screenshot(path=path, timeout=25000); return True
        except Exception as e: print('retry', str(e)[:50], flush=True); pg.wait_for_timeout(300)
    return False

with sync_playwright() as p:
    br = P.launch(p)
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page(); errs = []
    pg.on('console', lambda m: errs.append('console: ' + m.text[:180]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:180]))
    pg.goto(URL, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=45000)
    pg.wait_for_function("() => { try { return window.__SR.vrmState().status === 'ready'; } catch (e) { return false; } }", timeout=30000)
    pg.wait_for_timeout(800)
    # 2~3초 뒤 로비 픽셀비(DPR 1 하네스에서는 cap 1.75 clamped to dpr=1)
    pg.evaluate("() => window.__SR.ui.showPane('bag')")
    pg.wait_for_timeout(1600)
    bag = pg.evaluate("""() => { const v = window.__SR.ui.viewer || window.__SR.G && window.__SR.ui.game.viewer; const st = v.inlineState();
      const e = document.getElementById('bag-3d'); const r = e ? e.getBoundingClientRect() : null;
      const big = document.querySelector('.bag-3d-big'); const br = big ? big.getBoundingClientRect() : null;
      const name = document.querySelector('.bag-hero-name'); const sub = document.querySelector('.bag-hero-sub');
      return { inline: st, box: r ? { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) } : null,
        big: br ? { x: Math.round(br.x), y: Math.round(br.y), w: Math.round(br.width), h: Math.round(br.height) } : null,
        name: name ? name.textContent : '', sub: sub ? sub.textContent : '', scrollH: document.querySelector('.menu-pane[data-pane=\\"bag\\"]') ? document.querySelector('.menu-pane[data-pane=\\"bag\\"]').scrollHeight : 0 }; }""")
    cap(pg, os.path.join(OUT, 'v12885-bag-3d-hero-390.png'))
    ia = bag['inline']
    check('B1 가방 상단 히어로 3D 프리뷰(390) — active %s · 스킨 %s · 효과 %s · 박스 %s(높이 %s) · 캔버스 %s · draw calls %s · [🔍 크게] %s · 이름 "%s"' % (
        ia.get('active'), ia.get('skinId'), ia.get('effect'), bag.get('box'), (bag.get('box') or {}).get('h'), ia.get('canvas'), ia.get('calls'), bag.get('big'), bag.get('name')),
        ia.get('active') is True and bag.get('box') and 190 <= bag['box']['h'] <= 275 and (ia.get('calls') or 0) > 0 and bag.get('big') is not None, bag)
    # [🔍 크게] 실제 탭 → 전체화면 3D 뷰어 열림 + 인라인 정지
    b = bag['big']
    pg.mouse.click(b['x'] + b['w'] / 2, b['y'] + b['h'] / 2)
    pg.wait_for_function("() => { try { return window.__SR.ui.viewer.open === true; } catch (e) { return false; } }", timeout=20000)
    pg.wait_for_timeout(600)
    vw = pg.evaluate("() => ({ open: window.__SR.ui.viewer.open, inline: window.__SR.ui.viewer.inlineState(), name: window.__SR.ui.viewer.state().name, calls: window.__SR.ui.viewer.state().calls })")
    cap(pg, os.path.join(SCR, 'bag_big_viewer.png'))
    check('B2 [🔍 크게] → 전체화면 3D 뷰어 — open %s · name %s · calls %s · 인라인 정지 %s' % (vw.get('open'), vw.get('name'), vw.get('calls'), vw.get('inline', {}).get('active')),
          vw.get('open') is True and vw.get('inline', {}).get('active') is False and (vw.get('calls') or 0) > 0, vw)
    pg.evaluate("() => window.__SR.ui.viewer.close()")
    pg.wait_for_timeout(900)
    back = pg.evaluate("() => ({ open: window.__SR.ui.viewer.open, inline: window.__SR.ui.viewer.inlineState(), tab: window.__SR.ui.menuTab })")
    check('B3 뷰어 닫으면 가방으로 복귀 + 인라인 3D 재마운트 — open %s · inline %s · tab %s' % (back.get('open'), back.get('inline', {}).get('active'), back.get('tab')),
          back.get('open') is False and back.get('inline', {}).get('active') is True and back.get('tab') == 'bag', back)
    pg.evaluate("() => window.__SR.ui.showPane('play')")
    pg.wait_for_timeout(400)
    after = pg.evaluate("() => window.__SR.ui.viewer.inlineState()")
    check('B4 가방 닫으면 3D 프리뷰 정지(dispose) — active %s' % after.get('active'), after.get('active') is False, after)
    check('B5 390 콘솔 오류 0', len(ERG(errs)) == 0, ERG(errs)[:4])

    # 320×568
    ctx2 = br.new_context(viewport={'width': 320, 'height': 568}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx2.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg2 = ctx2.new_page(); errs2 = []
    pg2.on('console', lambda m: errs2.append('console: ' + m.text[:180]) if m.type == 'error' else None)
    pg2.on('pageerror', lambda e: errs2.append('pageerror: ' + str(e)[:180]))
    pg2.goto(URL + '&w=320', wait_until='commit', timeout=60000)
    pg2.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=45000)
    pg2.wait_for_timeout(1800)
    l2 = pg2.evaluate("() => ({ cam: window.__SR.lobbyState().cam, mp: window.__SR.menuProj().vrm, dpr: window.__SR.G.dpr })")
    cap(pg2, os.path.join(SCR, 'lobby_320.png'))
    pg2.evaluate("() => window.__SR.ui.showPane('bag')")
    pg2.wait_for_timeout(1400)
    bag2 = pg2.evaluate("""() => { const v = window.__SR.ui.viewer; const e = document.getElementById('bag-3d'); const r = e ? e.getBoundingClientRect() : null;
      return { inline: v.inlineState(), box: r ? { w: Math.round(r.width), h: Math.round(r.height) } : null, overflowX: document.documentElement.scrollWidth > innerWidth }; }""")
    cap(pg2, os.path.join(SCR, 'bag_320.png'))
    check('R1 320×568 — 로비 yaw %.3f · 머리끝 y=%s · 눈 y=%s · 가방 3D 박스 %s · inline %s · 가로넘침 %s · 콘솔 오류 390 %d / 320 %d' % (
        l2['cam'].get('yaw', 9), (l2['mp'] or {}).get('headTop', {}).get('y'), (l2['mp'] or {}).get('eyes', {}).get('y'), bag2.get('box'), bag2.get('inline', {}).get('active'), bag2.get('overflowX'), len(ERG(errs)), len(ERG(errs2))),
        abs(l2['cam'].get('yaw', 9)) < 0.02 and bag2.get('box') and 150 <= bag2['box']['h'] <= 230 and bag2.get('inline', {}).get('active') is True and len(ERG(errs)) == 0 and len(ERG(errs2)) == 0 and not bag2.get('overflowX'),
        {'l2': l2, 'e320': ERG(errs2)[:3]})
    json.dump({'ver': '1.28.85', 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'results': res, 'bag': bag}, open(os.path.join(OUT, 'verify-v12885-bag.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('==== RESULT %d/%d fails=%s' % (len(res) - len(fails), len(res), fails), flush=True)
    br.close(); server.shutdown()
