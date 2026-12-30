# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.82 라이브 검증 — GitHub Pages 메인(/badminton-rally-3d/) + 독립 앱(/court-smash/)."""
import json
import os
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

MAIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
STAND = 'https://csw42060713-byte.github.io/court-smash/'
VER = '1.28.82'
OUT = '/workspace/downloads'
res, fails = [], []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True)[:400] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(url):
    req = urllib.request.Request(url + ('&' if '?' in url else '?') + 'nc=v12882live' + str(int(time.time())), headers={'User-Agent': 'court-smash-verify/1.0'})
    try:
        r = urllib.request.urlopen(req, timeout=40)
        return r.status, r.read()
    except Exception as ex:
        return 0, str(ex).encode()


t0 = time.time()
# ---- 정적(라이브) ----
s1, b1 = get(MAIN + 'index.html')
h1 = b1.decode('utf-8', 'replace')
s2, b2 = get(MAIN + 'sw.js')
sw1 = b2.decode('utf-8', 'replace')
s3, b3 = get(MAIN + 'js/vrm-avatar.js')
va = b3.decode('utf-8', 'replace')
s4, b4 = get(MAIN + 'assets/vrm/siwoo.vrm')
s5, b5 = get(MAIN + 'assets/vrm/harin.vrm')
s6, b6 = get(MAIN + 'privacy.html')
pv = b6.decode('utf-8', 'replace')
s7, b7 = get(STAND + 'index.html')
h7 = b7.decode('utf-8', 'replace')
s8, b8 = get(STAND + 'js/app.min.js')
app = b8.decode('utf-8', 'replace')
s9, b9 = get(STAND + 'sw.js')
sw7 = b9.decode('utf-8', 'replace')
s10, b10 = get(STAND + 'assets/vrm/harin.vrm')
s11, b11 = get(STAND + 'js/vrm-avatar.js')
va7 = b11.decode('utf-8', 'replace')
check('L0 라이브 정적 — 메인 index 200 v%s·sw VERSION %s · privacy 200·닉이력키 · vrm-avatar curlMap/gripAnat · siwoo.vrm %dB(2731076) · harin.vrm %dB(3179300) · /court-smash/ index 200 v%s·app.min 1.28.82·sw standalone·harin.vrm %dB·vrm-avatar curlMap' % (
    VER, VER, len(b4), len(b5), VER, len(b10)),
      s1 == 200 and ('?v=' + VER) in h1 and ("VERSION = '%s'" % VER) in sw1 and s6 == 200 and 'courtsmash.nick.used.v1' in pv
      and s3 == 200 and 'curlMap' in va and 'gripAnat' in va and s4 == 200 and len(b4) == 2731076 and s5 == 200 and len(b5) == 3179300
      and s7 == 200 and ('?v=' + VER) in h7 and s8 == 200 and ('1.28.82' in app or '1.28.82' in h7) and s9 == 200 and "VERSION = '%s'" % VER in sw7
      and 'court-smash-standalone-' in sw7 and s10 == 200 and len(b10) == 3179300 and s11 == 200 and 'curlMap' in va7,
      {'main': [s1, s2, s3, s4, s5, s6], 'stand': [s7, s8, s9, s10, s11], 'vrm': [len(b4), len(b5), len(b10)]})

VS_JS = r"""() => { const S = window.__SR; const e = document.getElementById('vs-my-name'); const rr = document.createRange(); rr.selectNodeContents(e);
  const rg = rr.getBoundingClientRect(); const row = e.parentElement.getBoundingClientRect(); const b = e.getBoundingClientRect();
  return { text: e.textContent, fs: +parseFloat(getComputedStyle(e).fontSize).toFixed(2), need: +rg.width.toFixed(2), avail: +row.width.toFixed(2),
    fits: rg.width <= row.width + 0.3 && rg.left >= row.left - 0.3 && rg.right <= row.right + 0.3, clipped: e.scrollWidth > e.clientWidth }; }"""

with sync_playwright() as p:
    br = P.launch(p)
    # ---- 메인 라이브 ----
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(MAIN + '?test=1&nc=lv82', wait_until='load', timeout=90000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=90000)
    try:
        pg.evaluate("() => { const sp = window.__SPLASH; if (sp && sp.finish) sp.finish(); }")
    except Exception:
        pass
    try:
        pg.wait_for_function("() => window.__SR.vrmState().status === 'ready' || window.__SR.vrmState().status === 'error'", timeout=45000)
    except Exception:
        pass
    v = pg.evaluate("() => { const s = window.__SR.vrmState(); return { avatar: s.avatar, status: s.status, bodyVisible: s.bodyVisible, loaded: s.loaded, ctlMeshes: s.ctl ? s.ctl.meshes : 0, fingers: s.ctl ? s.ctl.fingers : 0 }; }")
    pg.evaluate("() => { const S = window.__SR; S.ui.showPane('play'); S.toMenu(); for (let k = 0; k < 10; k++) S.tick(1/60); }")
    nv = pg.evaluate("() => { const ui = window.__SR.ui; return { ai: ui.validateNick('AI').ok, admin: ui.validateNick('관리자').ok, ok: ui.validateNick('승우짱').ok }; }")
    pg.evaluate("() => { const S = window.__SR; S.save.profile.nick = '승우짱'; S.start({view:'3p'}); S.step(0.45); S.ui.hint(''); for (let i=0;i<6;i++) S.tick(1/60); S.ui.updateHud(S.G.match); S.ui.fitVsNick(true); }")
    pg.wait_for_timeout(150)
    v3 = pg.evaluate(VS_JS)
    pg.evaluate("() => { const S = window.__SR; S.save.profile.nick = '가나다라마바사아자차'; for (let i=0;i<4;i++) S.tick(1/60); S.ui.updateHud(S.G.match); S.ui.fitVsNick(true); }")
    pg.wait_for_timeout(120)
    v10 = pg.evaluate(VS_JS)
    pg.set_viewport_size({'width': 320, 'height': 568})
    pg.wait_for_timeout(250)
    pg.evaluate("() => { const S = window.__SR; for (let i=0;i<6;i++) S.tick(1/60); S.ui.updateHud(S.G.match); S.ui.fitVsNick(true); }")
    v10b = pg.evaluate(VS_JS)
    errM = [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'GL Driver' not in e and 'ReadPixels' not in e]
    check('L1 메인 라이브 부팅·VRM — avatar %s · status %s · bodyVisible %s(도형 숨김) · 메시 %d · 손가락 %d본 · 닉 검증(예약어 AI/관리자 차단 %s/%s · 정상 허용 %s)' % (
        v['avatar'], v['status'], v['bodyVisible'], v['ctlMeshes'], v['fingers'], not nv['ai'], not nv['admin'], nv['ok']),
          v['status'] == 'ready' and v['bodyVisible'] is False and v['ctlMeshes'] >= 10 and v['fingers'] == 15 and nv['ai'] is False and nv['admin'] is False and nv['ok'] is True, v)
    check('L2 메인 라이브 VS 점수판 — 390 "승우짱" %.2fpx %.1f/%.1f 잘림 %s · 10자 %.2fpx %.1f/%.1f 잘림 %s · 320 10자 %.2fpx %.1f/%.1f 잘림 %s' % (
        v3['fs'], v3['need'], v3['avail'], v3['clipped'], v10['fs'], v10['need'], v10['avail'], v10['clipped'], v10b['fs'], v10b['need'], v10b['avail'], v10b['clipped']),
          v3['fits'] and not v3['clipped'] and v3['text'] == '승우짱' and v10['fits'] and not v10['clipped'] and v10b['fits'] and not v10b['clipped'],
          {'v3': v3, 'v10': v10, 'v10b': v10b})
    check('L3 메인 라이브 콘솔 오류 0', len(errM) == 0, errM[:4])
    ctx.close()

    # ---- 독립 앱 라이브 ----
    ctx2 = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx2.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg2 = ctx2.new_page()
    errs2 = []
    pg2.on('console', lambda m: errs2.append('console: ' + m.text) if m.type == 'error' else None)
    pg2.on('pageerror', lambda e: errs2.append('pageerror: ' + str(e)))
    pg2.goto(STAND + '?test=1&nc=lv82', wait_until='load', timeout=90000)
    pg2.wait_for_function('() => window.__SR_BOOTED === true', timeout=90000)
    try:
        pg2.evaluate("() => { const sp = window.__SPLASH; if (sp && sp.finish) sp.finish(); }")
    except Exception:
        pass
    try:
        pg2.wait_for_function("() => window.__SR.vrmState().status === 'ready' || window.__SR.vrmState().status === 'error'", timeout=45000)
    except Exception:
        pass
    pg2.wait_for_timeout(200)
    st = pg2.evaluate("() => { const S = window.__SR; const s = S.vrmState(); return { ver: (document.querySelector('.ver, .foot-ver, #ver, .app-ver') || {}).textContent || '', av: s.avatar, status: s.status, bodyVisible: s.bodyVisible, lobby: document.getElementById('lobby-name').textContent, doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] }; }")
    err2 = [e for e in errs2 if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'GL Driver' not in e and 'ReadPixels' not in e]
    check('L4 /court-smash/ 라이브 — VRM %s(%s) · bodyVisible %s · 로비 "%s" · 넘침 %s · 콘솔 오류 %d' % (
        st['av'], st['status'], st['bodyVisible'], st['lobby'], st['doc'], len(err2)),
          st['status'] == 'ready' and st['bodyVisible'] is False and st['doc'][0] <= st['doc'][1] and len(err2) == 0, {'st': st, 'err': err2[:3]})
    ctx2.close()
    br.close()

print('\n===== v1.28.82 LIVE : %d/%d PASS (%.0fs) =====' % (len(res) - len(fails), len(res), time.time() - t0))
json.dump({'ver': VER, 'mode': 'live', 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'results': res},
          open(os.path.join(OUT, 'verify-v12882-live.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sys.exit(1 if fails else 0)
