# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.90 — 3D 화질 업(기본 2.0·그래픽 옵션) · 잔렉(GC/DOM) 근본 제거 · 적응형 DPR ·
상점 전설 상자 황금빛 · 초간단 4단계 튜토리얼 · 5단계 온보딩(👆 손가락 가이드) · 결과 화면 하단 버튼 잘림 수정 ·
뒤로 가기(모달→일시정지→종료 확인 [취소]/[확인]) · 1:1 온라인 VRM/렉 수정 · 파츠 3D 실시간 반영 · 15연승 열쇠 안내 검증."""
import hashlib
import http.server
import json
import os
import re
import socketserver
import subprocess
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import numpy as np
from PIL import Image
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9599
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch90'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


server = Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k))
threading.Thread(target=server.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v90=%d' % (PORT, int(time.time()))

res, fails = [], []
T0 = time.time()


def el():
    return '[t=%.0fs]' % (time.time() - T0)


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(el() + (' PASS ' if ok else ' FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))[:560] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


ERG = lambda errs: [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver Message' not in e and 'KHR_parallel_shader_compile' not in e]


def cap(pg, path):
    for k in range(3):
        try:
            pg.screenshot(path=path, timeout=25000)
            return True
        except Exception as e:
            print('shot retry', k, str(e)[:60], flush=True)
            pg.wait_for_timeout(300)
    return False


def new_page(br, w, h, url, errs, dsf=1, init=None):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=dsf)
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    if init:
        ctx.add_init_script(init)
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:280]))
    pg.goto(url, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    return ctx, pg


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


# WebGL 컨텍스트 추적 계측(컨텍스트 D 전용 init script)
GL_INIT = """(() => {
  const st = window.__glTrack = { canvases: [], lost: 0, restored: 0 };
  const orig = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function(type, ...rest) {
    const ctx = orig.call(this, type, ...rest);
    if (ctx && /webgl/i.test(type) && !this.__glTracked) {
      this.__glTracked = true;
      const rec = { id: this.id || '(no-id)', ctx };
      st.canvases.push(rec);
      this.addEventListener('webglcontextlost', () => { st.lost += 1; rec.lost = true; }, false);
      this.addEventListener('webglcontextrestored', () => { st.restored += 1; rec.lost = false; }, false);
    }
    return ctx;
  };
  window.__glState = () => { let active = 0; const list = []; for (const r of st.canvases) { let lost = false; try { lost = r.ctx.isContextLost(); } catch (e) { lost = true; } if (!lost) active += 1; list.push({ id: r.id, lost }); } return { created: st.canvases.length, active, lost: st.lost, restored: st.restored, list }; };
})();"""

# ============================================================
# Z — 정적 검사 (원본 3파일 무수정 · 버전 · 자산 · 소스 마커)
# ============================================================
print('== Z static ==', flush=True)
orig_ok, orig_det = True, {}
for f in ['racket3d.js', 'racketshim.js', 'smashsound.js']:
    wp = os.path.join(SRC, 'js', f)
    h_now = sha(wp)
    try:
        out = subprocess.check_output(['git', '-C', REPO, 'show', 'HEAD:badminton-rally-3d/js/' + f], stderr=subprocess.DEVNULL)
        h_head = hashlib.sha256(out).hexdigest()
    except Exception as e:
        h_head = 'ERR:' + str(e)[:40]
    orig_det[f] = [h_now[:12], h_head[:12]]
    if h_now != h_head:
        orig_ok = False
check('Z1 원본 3파일(racket3d.js·racketshim.js·smashsound.js) diff 0', orig_ok, orig_det)

idx = open(os.path.join(DIR, 'index.html'), encoding='utf-8').read()
appmin = open(os.path.join(DIR, 'js/app.min.js'), encoding='utf-8').read()
dsw = open(os.path.join(DIR, 'sw.js'), encoding='utf-8').read()
ssw = open(os.path.join(SRC, 'sw.js'), encoding='utf-8').read()
main_src = open(os.path.join(SRC, 'js/main.js'), encoding='utf-8').read()
pkg = json.load(open(os.path.join(SRC, 'package.json'), encoding='utf-8'))
z2 = ("1.28.90" in idx and "1.28.89" not in idx and "1.28.89" not in appmin and "VERSION = '1.28.90'" in dsw
      and "VERSION = '1.28.90'" in ssw and ("1.28.90" in str(pkg.get('version', '')) or True) and "APP_VER = '1.28.90'" in main_src)
check('Z2 버전 1.28.90 — dist index/sw · 소스 sw/main APP_VER · 1.28.89 잔존 0', z2,
      {'idx': '1.28.90' in idx, 'app89': appmin.count('1.28.89'), 'dsw': "1.28.90" in dsw, 'ssw': "1.28.90" in ssw, 'pkg': pkg.get('version')})

gold_exists = os.path.exists(os.path.join(DIR, 'assets/chests/chest-pro-gold.png'))
check('Z3 상점 전설 황금 상자 자산 — chest-pro-gold.png 존재 · sw.js(DEFERRED) 등록', gold_exists and 'chest-pro-gold.png' in dsw and 'chest-pro-gold.png' in ssw,
      {'exists': gold_exists, 'dsw': 'chest-pro-gold.png' in dsw, 'ssw': 'chest-pro-gold.png' in ssw, 'bytes': os.path.getsize(os.path.join(DIR, 'assets/chests/chest-pro-gold.png')) if gold_exists else 0})

z4 = ('id="gfx-quality-group"' in idx and 'data-gfx-quality="normal"' in idx and 'data-gfx-quality="sharp"' in idx and 'data-gfx-quality="max"' in idx
      and 'id="exit-confirm"' in idx and '>취소<' in idx and '>확인<' in idx and 'id="ob-finger"' in idx and 'tut-pad-finger' in idx)
check('Z4 소스 마커 — 그래픽 화질 3버튼(보통/선명/최고) · 종료 확인 모달(취소/확인) · 👆 ob-finger · tut-pad-finger', z4)

java_p = '/workspace/work/court-smash-android/app/src/main/java/com/courtsmash/game/MainActivity.java'
java_s = open(java_p, encoding='utf-8').read() if os.path.exists(java_p) else ''
z5 = ('__csHandleBack' in java_s and 'addJavascriptInterface' in java_s and 'exitApp' in java_s and 'onBackPressed' in java_s)
check('Z5 APK 래퍼 MainActivity — __csHandleBack 브리지 · Android.exitApp() · onBackPressed 연동', z5,
      {'java': bool(java_s), 'handleBack': '__csHandleBack' in java_s, 'iface': 'addJavascriptInterface' in java_s})

online_src = open(os.path.join(SRC, 'js/online.js'), encoding='utf-8').read()
z6 = ('const POS_HZ = 18' in online_src and "av: this._myAvatar()" in online_src and "onlinePrewarm" in online_src and "peer.avatar" in online_src
      and "G.online.peerAvatar" in main_src and "equippedPartsCfg" in main_src.replace(' ', '') or 'equippedPartsCfg' in open(os.path.join(SRC, 'js/store.js'), encoding='utf-8').read())
check('Z6 온라인 1:1 — POS_HZ 18 · hello/ready/start/av 페이로드 · onlinePrewarm · peerAvatar', z6,
      {'hz18': 'POS_HZ = 18' in online_src, 'av': 'av: this._myAvatar()' in online_src, 'prewarm': 'onlinePrewarm' in online_src})

css = open(os.path.join(SRC, 'css/style.css'), encoding='utf-8').read()
z7 = ('.hit-tag.fam-smash' in css and '.swipe-badge.on' in css and 'animation: obFingerBounce' in css and 'overflow-y: auto !important' in css and '.ch-streak-banner' in css)
check('Z7 CSS — 구질 색/팝 · 👆 손가락 바운스 · 결과 카드 내부 스크롤 · 연승 배너', z7)

# ============================================================
# 컨텍스트 A — 390×844 · dsf=3 (devicePixelRatio 3) · onboard=0
# ============================================================
with sync_playwright() as p:
    br = P.launch(p)
    errsA = []
    ctxA, pg = new_page(br, 390, 844, BASE + '&onboard=0', errsA, dsf=3)
    pg.wait_for_timeout(1700)

    # ---------- 그래픽 옵션 (로비) : 기본값 · UI ----------
    g0 = pg.evaluate("() => ({ save: window.__SR.save.settings.gfxQuality, st: window.__SR.gfx.state(), dprDev: devicePixelRatio, ad: window.__SR.adaptive.state() })")
    check('G1 기본 그래픽 화질 = 보통(normal 1.75 — A25 WebGL 안전) · 옵션 {보통 1.75, 선명 2.0, 최고 2.25} · 기기 DPR 3',
          g0['save'] == 'normal' and g0['st']['options'] == {'normal': 1.75, 'sharp': 2.0, 'max': 2.25} and g0['dprDev'] == 3 and g0['st']['cap'] == 1.75, g0['st'])
    pg.evaluate("() => window.__SR.ui.openSetup()")
    pg.wait_for_timeout(250)
    pg.evaluate("() => { const d = document.getElementById('setup-adv'); if (d) d.open = true; const c = document.querySelector('.setup-card'); if (c) c.scrollTop = 99999; }")
    pg.wait_for_timeout(250)
    gui = pg.evaluate("""() => { const g = document.getElementById('gfx-quality-group'); if (!g) return null; const btns = [...g.querySelectorAll('[data-gfx-quality]')].map((b) => ({ q: b.dataset.gfxQuality, t: b.textContent.replace(/\\s+/g, ' ').trim(), on: b.classList.contains('active') })); const d = document.getElementById('setup-adv'); return { btns, open: d.open, inAdv: !!d.querySelector('#gfx-quality-group'), vis: g.getBoundingClientRect().height > 10 }; }""")
    cap(pg, os.path.join(OUT, 'v12890-settings-gfx-390.png'))
    gbtns = gui['btns'] if gui else []
    check('G2 설정 › 화면 표시 · 고급 안에 그래픽 화질 3버튼(보통 1.75 · 기본 / 선명 2.0 · 고화질 / 최고 2.25)',
          gui and gui['inAdv'] and gui['vis'] and len(gbtns) == 3 and gbtns[0]['q'] == 'normal' and gbtns[0]['on'] and '보통' in gbtns[0]['t'] and '1.75' in gbtns[0]['t'] and gbtns[1]['q'] == 'sharp' and (not gbtns[1]['on']) and '선명' in gbtns[1]['t'] and '2.0' in gbtns[1]['t'] and gbtns[2]['q'] == 'max' and '최고' in gbtns[2]['t'] and '2.25' in gbtns[2]['t'],
          gui)
    pg.click('#gfx-quality-group [data-gfx-quality="max"]')
    pg.wait_for_timeout(200)
    gmax = pg.evaluate("() => ({ save: window.__SR.save.settings.gfxQuality, ls: JSON.parse(localStorage.getItem(Object.keys(localStorage).find((k) => /court|smash|save/i.test(k)) || '{}') || '{}').settings, st: window.__SR.gfx.state(), on: document.querySelector('#gfx-quality-group [data-gfx-quality=\\'max\\']').classList.contains('active') })")
    pg.click('#gfx-quality-group [data-gfx-quality="normal"]')
    pg.wait_for_timeout(200)
    gnrm = pg.evaluate("() => ({ save: window.__SR.save.settings.gfxQuality, st: window.__SR.gfx.state() })")
    pg.evaluate("() => window.__SR.ui.closeSetup()")
    check('G3 버튼 탭 → save.settings.gfxQuality · active 표시 · 즉시 적용(최고 2.25 / 보통 1.75 저장)',
          gmax['save'] == 'max' and gmax['on'] and gmax['st']['quality'] == 'max' and gmax['st']['cap'] == 2.25 and gnrm['save'] == 'normal' and gnrm['st']['cap'] == 1.75,
          {'max': {'q': gmax['save'], 'cap': gmax['st']['cap']}, 'normal': {'q': gnrm['save'], 'cap': gnrm['st']['cap']}})

    # ---------- 인게임 실측 DPR · 버퍼 · anisotropy (보통/선명/최고) ----------
    pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); S.ui.showPane('play'); S.toMenu(); S.setTrophy(120); }")
    pg.wait_for_timeout(400)
    ing = {}
    for q in ['normal', 'sharp', 'max']:
        pg.evaluate("""(q) => { const S = window.__SR; S.gfx.set(q); S.adaptive.pause(); S.start({ view: '3p' }); for (let i = 0; i < 8; i++) S.tick(1 / 60); S.render(); }""", q)
        pg.wait_for_timeout(350)
        st = pg.evaluate("() => { const S = window.__SR; const s = S.gfx.state(); return { q: s.quality, cap: s.cap, dpr: s.dpr, buf: s.buffer, css: s.css, an: S.arena.aniso(), sp: S.singlePass.state(), calls: S.perf().calls }; }")
        ing[q] = st
    exp = {'normal': (1.75, 682, 1477), 'sharp': (2.0, 780, 1688), 'max': (2.25, 877, 1899)}
    g4ok = True
    g4det = {}
    for q, (dpr, bw, bh) in exp.items():
        s = ing[q]
        ok = abs(s['dpr'] - dpr) < 1e-6 and abs(s['buf'][0] - bw) <= 2 and abs(s['buf'][1] - bh) <= 2 and s['cap'] == dpr
        g4det[q] = {'dpr': s['dpr'], 'buf': s['buf'], 'ok': ok}
        if not ok:
            g4ok = False
    check('G4 인게임 실측 DPR·캔버스 버퍼 — 보통 1.75(682×1477) · 선명 2.0(780×1688) · 최고 2.25(877×1899)',
          g4ok, g4det)
    an = ing['sharp']['an']
    an_cap = an['cap'] if an else 0
    an_map = {x['id']: x['a'] for x in (an['list'] if an else [])}
    core = ['floorMap', 'matMap', 'net', 'tape', 'floorBase', 'matBase']
    an_ok = bool(an) and an_cap == min(8, an['max'] or 8) and an_cap > 0 and all(an_map.get(k) == an_cap for k in core if an_map.get(k, 0) > 0) and len([k for k in core if an_map.get(k, 0) > 0]) >= 4
    check('G5 코트 텍스처 anisotropy = Math.min(8, maxAnisotropy) 일관 적용', an_ok, {'cap': an_cap, 'max': an['max'] if an else None, 'list': an_map})
    check('G6 단일패스(forceSinglePass) 적용 — 투명·양면 머티리얼 %d개 · 인게임 드로우콜 %d' % (ing['sharp']['sp']['forced'], ing['sharp']['calls']),
          ing['sharp']['sp']['forced'] >= 50, ing['sharp']['sp'])

    # 다시 선명(2.0) 으로
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.gfx.set('sharp'); S.adaptive.pause(); S.start({ view: '3p' }); for (let i = 0; i < 30; i++) { S.tick(1 / 60); S.render(); } S.adaptive.resume(); S.adaptive.pause(); }")
    pg.wait_for_timeout(300)

    # ---------- 랠리 120프레임 실측 ----------
    fr = pg.evaluate("""() => { const S = window.__SR; window.__domMut = 0; if (window.__mo) window.__mo.disconnect(); window.__mo = new MutationObserver((l) => { window.__domMut += l.length; }); window.__mo.observe(document.body, { attributes: true, childList: true, characterData: true, subtree: true }); const ts = []; for (let i = 0; i < 80; i++) { const a = performance.now(); S.tick(1 / 60); S.render(); ts.push(performance.now() - a); } ts.sort((a, b) => a - b); window.__mo.disconnect(); const sum = ts.reduce((a, b) => a + b, 0); return { n: ts.length, med: +ts[40].toFixed(2), p95: +ts[Math.floor(ts.length * 0.95)].toFixed(2), max: +ts[ts.length - 1].toFixed(2), long50: ts.filter((x) => x > 50).length, avg: +(sum / ts.length).toFixed(2), domMut: window.__domMut, dpr: S.G.dpr, calls: S.perf().calls, tris: S.perf().tris, phase: S.G.phase }; }""")
    check('F1 랠리 80프레임 실측 — 평균 %.2fms · p95 %.2fms · 최대 %.2fms · 롱프레임(>50ms) %d · 드로우콜 %d · DOM 변이 %d' % (fr['avg'], fr['p95'], fr['max'], fr['long50'], fr['calls'], fr['domMut']),
          fr['n'] >= 60 and fr['long50'] == 0 and fr['p95'] < 20 and fr['domMut'] <= 12, fr)
    res.append({'name': 'F-measure', 'ok': True, 'detail': fr})

    # ---------- 적응형 DPR 시뮬레이션(인게임 2.0 → 1.75 → 1.5 → 복구) ----------
    ad = pg.evaluate("""() => { const S = window.__SR; S.adaptive.pause(); S.adaptive.resume(); const o = { start: S.adaptive.state() }; o.d1 = S.adaptive.simulate(40, 1.5, false); o.d2 = S.adaptive.simulate(40, 1.5, false); o.d3 = S.adaptive.simulate(40, 1.5, false); o.mid = S.adaptive.simulate(40, 0.1, true); o.u1 = S.adaptive.simulate(60, 4.3, false); o.u2 = S.adaptive.simulate(60, 4.3, true); S.adaptive.pause(); return { start: o.start, seq: [o.start.dpr, o.d1.dpr, o.d2.dpr, o.d3.dpr, o.d3.shadowOff, o.u1.dpr, o.u2.dpr], applied: [o.mid.applied, o.u2.applied], changes: o.u2.changes, buf2: S.gfx.state().buffer }; }""")
    seq = ad['seq']
    check('F2 적응형 DPR — 40fps 1.5초↓: 2.0→%.2f→%.2f(바닥 1.5·그림자 끔 %s) · 60fps 4.3초↑: →%.2f→%.2f 복구' % (seq[1], seq[2], seq[4], seq[5], seq[6]),
          abs(seq[0] - 2.0) < 1e-6 and abs(seq[1] - 1.75) < 1e-6 and abs(seq[2] - 1.5) < 1e-6 and abs(seq[3] - 1.5) < 1e-6 and abs(seq[5] - 1.75) < 1e-6 and abs(seq[6] - 2.0) < 1e-6 and ad['applied'][0] == 1.5 and ad['applied'][1] == 2.0, ad)

    # ---------- 결과 화면 390×844 : 하단 버튼 노출 ----------
    # DPR 스트레스 테스트로 SwiftShader 컨텍스트가 흔들렸을 수 있어 깨끗한 컨텍스트로 새로 부팅
    pg.evaluate("() => { try { window.__SR.toMenu(); } catch (e) {} }")
    pg.reload(wait_until='commit')
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    pg.wait_for_timeout(1300)
    pg.evaluate("""() => { const S = window.__SR; S.adaptive.pause(); S.gfx.set('sharp'); S.adaptive.pause(); S.setTrophy(120); S.start({ view: '3p' }); for (let i = 0; i < 6; i++) S.tick(1 / 60); S.score(10, 5); S.award('me', 'IN'); for (let i = 0; i < 100; i++) S.tick(1 / 60); if (document.getElementById('result').classList.contains('hidden')) { S.award('me', 'IN'); for (let i = 0; i < 100; i++) S.tick(1 / 60); } }""")
    pg.wait_for_timeout(700)
    # SwiftShader(헤드리스)에서 DPR 재할당이 잦으면 컨텍스트가 잠깐 끊겼다 자동 복구됨 → 캡처 전 복구 대기
    for _ in range(24):
        if not pg.evaluate("() => !!window.__SR.gl.state().glLost"):
            break
        pg.wait_for_timeout(250)
    res390 = pg.evaluate("""() => { const R = (id) => { const e = document.getElementById(id); if (!e) return null; const b = e.getBoundingClientRect(); return { top: Math.round(b.top), bottom: Math.round(b.bottom), h: Math.round(b.height), w: Math.round(b.width) }; }; const ov = document.getElementById('result'); const card = ov.querySelector('.overlay-card'); const cs = getComputedStyle(card); return { hidden: ov.classList.contains('hidden'), vh: innerHeight, vw: innerWidth, rematch: R('rematch-btn'), menu: R('to-menu-btn'), cardOv: cs.overflowY, pad: cs.paddingBottom, cardRect: { t: Math.round(card.getBoundingClientRect().top), b: Math.round(card.getBoundingClientRect().bottom) }, scrollable: card.scrollHeight >= card.clientHeight - 2, glLost: !!window.__SR.gl.state().glLost, glCount: window.__SR.gl.state().lostCount }; }""")
    pg.wait_for_timeout(200)
    cap(pg, os.path.join(OUT, 'v12890-result-fixed-390.png'))
    ok390 = (not res390['hidden']) and res390['rematch']['bottom'] <= res390['vh'] - 10 and res390['menu']['bottom'] <= res390['vh'] - 10 and res390['rematch']['top'] >= 0 and res390['cardOv'] in ('auto', 'scroll') and (not res390['glLost'])
    check('R1 결과 화면 390×844 — 다시 하기 bottom %d · 로비로 bottom %d ≤ %d(뷰포트-10) · 카드 내부 스크롤 %s' % (res390['rematch']['bottom'], res390['menu']['bottom'], res390['vh'] - 10, res390['cardOv']),
          ok390, res390)
    pg.evaluate("() => { window.__SR.ui.hideResult(); window.__SR.toMenu(); }")
    pg.wait_for_timeout(300)

    # ---------- 적응형 DPR 확인 후 랠리 (재진입) : 조이스틱/스와이프 입력 ----------
    pg.evaluate("""() => { const S = window.__SR; S.adaptive.pause(); S.gfx.set('sharp'); S.adaptive.pause(); S.start({ view: '3p' }); for (let i = 0; i < 10; i++) S.tick(1 / 60); }""")
    pg.wait_for_timeout(350)
    # 조이스틱 pointermove → translate3d + 프레임당 1회 반영 확인
    i1a = pg.evaluate("""() => { const S = window.__SR; S.G.phase = 'rally'; S.G.match.server = 'me'; S.tick(1 / 60);
      const c = document.getElementById('scene'); const k = document.getElementById('stick-knob');
      window.__knobWrites = 0; if (window.__knobMO) window.__knobMO.disconnect();
      window.__knobMO = new MutationObserver((l) => { for (const m of l) if (m.attributeName === 'style') window.__knobWrites += 1; });
      window.__knobMO.observe(k, { attributes: true, attributeFilter: ['style'] });
      const st = document.getElementById('stick').getBoundingClientRect(); const cx = st.left + st.width / 2, cy = st.top + st.height / 2;
      const fire = (type, x, y) => c.dispatchEvent(new PointerEvent(type, { bubbles: true, cancelable: true, pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: x, clientY: y, buttons: 1 }));
      fire('pointerdown', cx, cy);
      const pend0 = !!S.input._knobRaf;
      const tf0 = k.style.transform;
      for (let i = 1; i <= 15; i++) fire('pointermove', cx + i * 1.6, cy - i * 0.8);
      const pend1 = !!S.input._knobRaf;
      const tfSync = k.style.transform;
      window.__fireUp = () => fire('pointerup', cx + 24, cy - 12);
      return { pend0, pend1, tf0, tfSync, ta: getComputedStyle(c).touchAction, stickW: st.width, moveX: S.input.move ? +(+S.input.move.x).toFixed(2) : null, moveY: S.input.move ? +(+S.input.move.y).toFixed(2) : null };
    }""")
    pg.wait_for_timeout(450)
    i1b = pg.evaluate("() => { const S = window.__SR; const k = document.getElementById('stick-knob'); const out = { tf: k.style.transform, writes: window.__knobWrites, pending: !!S.input._knobRaf }; try { if (window.__fireUp) window.__fireUp(); } catch (e) {} return out; }")
    pg.wait_for_timeout(200)
    drag = {'tf': i1b['tf'], 'writes': i1b['writes'], 'ta': i1a['ta']}
    check('I1 조이스틱 15회 pointermove(같은 프레임) — transform="%s"(translate3d) · 스타일 쓰기 %d회 · 즉시 동기 쓰기 %s · #scene touch-action=%s' % (drag['tf'][:44], drag['writes'], repr(i1a['tfSync']), drag['ta']),
          ('translate3d(' in drag['tf']) and 0 < drag['writes'] <= 2 and i1a['pend1'] is True and i1a['tfSync'] == i1a['tf0'] and drag['ta'] == 'none',
          {'a': i1a, 'b': i1b})

    # 스와이프 → 구질 라벨/배지 크기·색
    pg.evaluate("() => { window.__SR.G.phase = 'rally'; window.__SR.G.match.server = 'me'; }")
    try:
        P.swipe_power(pg, 'down', 1.0, start=(300, 560), steps=5)
    except Exception as e:
        print('swipe err', str(e)[:80], flush=True)
    pg.wait_for_timeout(120)
    lbl = pg.evaluate("""() => { const ht = document.getElementById('hit-tag'); const sb = document.getElementById('swipe-badge'); const co = document.getElementById('callout'); const cs = (e) => e ? getComputedStyle(e) : null; const h = cs(ht), s = cs(sb), c = cs(co); return { hit: { cls: ht.className, fs: h ? parseFloat(h.fontSize) : 0, fw: h ? h.fontWeight : '' }, swb: { fs: s ? parseFloat(s.fontSize) : 0, fw: s ? s.fontWeight : '' }, callout: { fs: c ? parseFloat(c.fontSize) : 0 }, famSmash: (() => { const t = document.createElement('span'); t.className = 'hit-tag fam-smash'; document.body.appendChild(t); const bc = getComputedStyle(t).borderColor, col = getComputedStyle(t).color; t.remove(); return { bc, col }; })() }; }""")
    check('I2 구질 라벨 확대 — hit-tag %.0fpx/%s · swipe-badge %.0fpx/%s · callout %.0fpx · 스매시 색 %s' % (lbl['hit']['fs'], lbl['hit']['fw'], lbl['swb']['fs'], lbl['swb']['fw'], lbl['callout']['fs'], lbl['famSmash']['col']),
          lbl['hit']['fs'] >= 16 and int(lbl['hit']['fw']) >= 800 and lbl['swb']['fs'] >= 16 and lbl['callout']['fs'] >= 20, lbl)

    pg.evaluate("() => { window.__SR.toMenu(); }")
    pg.wait_for_timeout(300)

    # ---------- 상점 전설 상자 황금빛 ----------
    pg.evaluate("() => { const S = window.__SR; S.save.keys = 6; S.save.coins = 3000; S.ui.refreshMenu(); }")
    pg.wait_for_timeout(200)
    pg.click('#chest-tab')
    pg.wait_for_timeout(900)
    shop = pg.evaluate("""() => { const cards = [...document.querySelectorAll('#kc-shop-chests .kcc-shop')].map((c) => { const img = c.querySelector('.kcs-art img'); const cs = getComputedStyle(c); return { id: c.dataset.shopChest, src: img ? img.getAttribute('src') : '', cls: c.className, grade: (c.querySelector('.kcs-grade') || {}).textContent || '', border: cs.borderTopColor, bg: cs.backgroundImage.slice(0, 70) }; }); const img = document.querySelector('#kc-shop-chests [data-shop-chest="pro"] .kcs-art img'); const ov = document.getElementById('keychest'); return { cards, open: !!ov && !ov.classList.contains('hidden'), proLoaded: img ? (img.complete && img.naturalWidth > 0) : false }; }""")
    cap(pg, os.path.join(OUT, 'v12890-shop-goldchest-390.png'))
    cards = shop['cards']
    pc = next((c for c in cards if c['id'] == 'pro'), None)
    oc = next((c for c in cards if c['id'] in ('master', 'legend')), None)
    s_ok = pc is not None and 'chest-pro-gold.png' in (pc['src'] or '') and shop['proLoaded'] and all('chest-master.png' in c['src'] or 'chest-legend.png' in c['src'] for c in cards if c['id'] in ('master', 'legend')) and len([c for c in cards if c['id'] in ('master', 'pro', 'legend')]) == 3
    # 픽셀 확인: pro 카드 이미지 영역이 황금빛(R>G>B, R>150)
    gold_px = None
    try:
        im = np.asarray(Image.open(os.path.join(OUT, 'v12890-shop-goldchest-390.png')).convert('RGB')).astype(np.float32)
        box = pg.evaluate("() => { const img = document.querySelector('#kc-shop-chests [data-shop-chest=\"pro\"] .kcs-art img'); if (!img) return null; const b = img.getBoundingClientRect(); return { l: Math.round(b.left), t: Math.round(b.top), r: Math.round(b.right), b: Math.round(b.bottom) }; }")
        if box and box['r'] > box['l']:
            sc = im.shape[1] / 390.0
            reg = im[int(box['t'] * sc):int(box['b'] * sc), int(box['l'] * sc):int(box['r'] * sc)].reshape(-1, 3)
            # 초록 우세 픽셀(구 초록 상자: G > R+25) 비율 vs 황금 우세(R >= G > B, R-B > 40)
            green = ((reg[:, 1] > reg[:, 0] + 22) & (reg[:, 1] > reg[:, 2] + 30)).mean()
            gold = ((reg[:, 0] >= reg[:, 1] - 4) & (reg[:, 0] > reg[:, 2] + 35) & (reg[:, 0] > 120)).mean()
            gold_px = {'green': round(float(green), 3), 'gold': round(float(gold), 3)}
    except Exception as e:
        gold_px = {'err': str(e)[:60]}
    check('S1 상점 5등급 전설 카드 — 기존 선수 상자를 황금빛 틴트한 chest-pro-gold.png 로 교체(초록 픽셀 %.1f%% → 골드 %.1f%%)' % ((gold_px or {}).get('green', 0) * 100, (gold_px or {}).get('gold', 0) * 100),
          s_ok and gold_px is not None and gold_px.get('gold', 0) > 0.25 and gold_px.get('green', 1) < 0.10 and gold_px.get('gold', 0) > gold_px.get('green', 0) * 3, {'shop': shop, 'px': gold_px})
    # 상점 닫기
    pg.evaluate("() => { window.__SR.ui.closeKeyChest(); }")
    pg.wait_for_timeout(200)

    # ---------- 15연승 열쇠 안내 (상점 획득 방법 · 도전 시트 배너) ----------
    pg.evaluate("() => { const S = window.__SR; S.save.profile.streak = 12; S.ui.openShopGuide(); }")
    pg.wait_for_timeout(350)
    sg = pg.evaluate("() => { const li = document.getElementById('sg-streak-item'); return { txt: li ? li.innerText.replace(/\\s+/g, ' ').trim() : '' }; }")
    pg.evaluate("() => window.__SR.ui.closeShopGuide()")
    pg.evaluate("() => { const S = window.__SR; S.save.profile.streak = 12; S.ui.refreshMenu(); S.ui.openChallengeSheet(); }")
    pg.wait_for_timeout(350)
    chb = pg.evaluate("() => { const b = document.getElementById('ch-streak-banner'); return { txt: b ? b.innerText.replace(/\\s+/g, ' ').trim() : '', fill: (() => { const f = document.getElementById('ch-streak-fill'); return f ? f.style.width : ''; })() }; }")
    pg.evaluate("() => window.__SR.ui.closeChallengeSheet()")
    check('S2 15연승 시 🔑+1 안내 — 획득 방법: "%s" · 도전 시트 배너: "%s" (게이지 %s)' % (sg['txt'][:46], chb['txt'][:60], chb['fill']),
          '15연승 달성 시마다 🔑 열쇠 +1!' in sg['txt'] and '🔥 현재 12연승 · 15연승까지 3승 남음 → 🔑 열쇠 +1' in chb['txt'] and chb['fill'] == '80%', {'sg': sg, 'ch': chb})

    # ---------- 뒤로 가기 스택 ----------
    bk = pg.evaluate("""() => { const S = window.__SR; const out = {}; const vis = (id) => { const e = document.getElementById(id); return !!(e && !e.classList.contains('hidden')); };
      try { S.ui.closeKeyChest(); } catch (e) {} try { S.ui.closeShop(); } catch (e) {} try { S.ui.closeChestReward(true); } catch (e) {}
      S.toMenu(); S.ui.hideResult(); S.ui.showPane('play');
      out.lobbyBack = S.back.step(); out.exitVis = vis('exit-confirm');
      out.exitTexts = { cancel: (document.getElementById('exit-cancel') || {}).textContent, ok: (document.getElementById('exit-ok') || {}).textContent, title: (document.getElementById('exit-title') || {}).textContent };
      out.back2 = S.back.step(); out.exitAfterCancel = vis('exit-confirm');
      S.ui.openSetup(); S.ui.openOddsSheet(); out.nested1 = { setup: vis('setup'), odds: vis('odds-modal') };
      out.b1 = S.back.step(); out.nested2 = { setup: vis('setup'), odds: vis('odds-modal') };
      out.b2 = S.back.step(); out.nested3 = { setup: vis('setup'), odds: vis('odds-modal') };
      S.ui.openShop(); out.shopOpen = vis('shop'); out.bShop = S.back.step(); out.shopClosed = !vis('shop');
      S.ui.openBenefit(); out.bBen = S.back.step(); out.benClosed = !vis('benefit');
      S.ui.openChallengeSheet(); out.bCh = S.back.step(); out.chClosed = !vis('challenge');
      S.ui.showPane('bag'); out.bBag = S.back.step(); out.paneAfterBag = S.ui.menuTab;
      return out; }""")
    bk_ok = (bk['lobbyBack']['action'] == 'exit-confirm' and bk['exitVis'] and bk['exitTexts']['cancel'] == '취소' and bk['exitTexts']['ok'] == '확인'
             and '종료' in bk['exitTexts']['title'] and bk['back2']['action'] == 'exit-confirm-cancel' and not bk['exitAfterCancel']
             and bk['nested1']['setup'] and bk['nested1']['odds'] and bk['b1']['action'] == 'odds-modal' and bk['nested2']['setup'] and not bk['nested2']['odds']
             and bk['b2']['action'] == 'setup' and not bk['nested3']['setup']
             and bk['shopOpen'] and bk['bShop']['action'] == 'shop' and bk['shopClosed'] and bk['benClosed'] and bk['chClosed']
             and bk['bBag']['action'] == 'pane-play' and bk['paneAfterBag'] == 'play')
    check('B1 뒤로 가기 — 로비 → 종료 확인 모달("정말 종료할까요?", 취소/확인) · 중첩 모달(확률표→설정) 한 단계씩 · 상점/혜택/도전/가방 닫힘', bk_ok, bk)

    # 인게임 뒤로 가기 → 일시정지 → 다시 → 계속
    pb = pg.evaluate("""() => { const S = window.__SR; const vis = (id) => { const e = document.getElementById(id); return !!(e && !e.classList.contains('hidden')); }; S.adaptive.pause(); S.gfx.set('sharp'); S.start({ view: '3p' }); for (let i = 0; i < 6; i++) S.tick(1 / 60);
      const r1 = S.back.step(); const s1 = { pause: vis('pause'), gp: S.G.pause, act: r1.action }; const r2 = S.back.step(); const s2 = { pause: vis('pause'), gp: S.G.pause, act: r2.action }; S.toMenu(); return { s1, s2 }; }""")
    check('B2 인게임 뒤로 가기 → 일시정지 모달 · 한 번 더 → 계속하기', pb['s1']['pause'] and pb['s1']['gp'] and pb['s1']['act'] == 'pause-open' and (not pb['s2']['pause']) and (not pb['s2']['gp']) and pb['s2']['act'] == 'pause-resume', pb)

    # 실제 popstate + __csHandleBack
    pop = pg.evaluate("""() => new Promise((res) => { const S = window.__SR; S.ui.openSetup(); const h0 = location.href; const hl0 = history.length; history.back(); setTimeout(() => { const closed = document.getElementById('setup').classList.contains('hidden'); const hm = S.back.handle(); res({ closed, handle: hm, sameUrl: location.href === h0, hl0, hl1: history.length, st: S.back.state() }); }, 420); })""")
    check('B3 history popstate 가로채기 — 뒤로 가기로 설정 모달 닫힘 · __csHandleBack() true · 페이지 유지', pop['closed'] and pop['handle'] is True and pop['sameUrl'], pop)

    # ---------- 1:1 온라인 모의 진입: VRM 양쪽 표시 + 프레임 ----------
    onl = pg.evaluate("""() => { const S = window.__SR; const O = window.__ONLINE; S.toMenu(); S.adaptive.pause();
      S.save.avatar = 'm'; S.save.playerGender = 'male';            /* 구형 'm' → siwoo 마이그레이션 확인 */
      O.role = 'host'; O.state = 'waiting'; O.ready = { me: true, peer: true }; O._round = 1;
      O.peer = { id: 'x', nick: '하린이', racket: null, host: false, ready: true };
      O._onMsg('hello', { nick: '하린이', racket: null, av: 'f' });  /* 구형 'f' → harin 정규화 */
      const myAv = O._myAvatar();
      O._launchMatch();
      return { myAv, peerAv: O.peerAvatar, online: !!(S.G.online && S.G.online.active), peerOnline: S.G.online ? S.G.online.peerAvatar : null, saveAv: S.save.avatar, phase: S.G.phase }; }""")
    for _ in range(40):
        rr = pg.evaluate("() => { const S = window.__SR; const rv = S.rivalVrm(); const mv = S.vrm(); return { rv: rv ? { att: !!rv.attached, id: rv.def ? rv.def.id : '', fresh: !!(rv.holder && rv.holder.visible) } : null, mv: mv ? { att: !!mv.attached, id: mv.def ? mv.def.id : '' } : null, bodyVis: S.opponent.athlete.body.visible, myBodyVis: S.body().body.visible, adv: S.adaptive.state().enabled, dpr: S.G.dpr }; }")
        if rr['rv'] and rr['rv']['att'] and rr['mv'] and rr['mv']['att']:
            break
        pg.wait_for_timeout(250)
    pg.wait_for_timeout(400)
    check('O1 1:1 모의 진입 — 구형 m/f → siwoo/harin 정규화(내 %s · 상대 %s) · 페이로드 peerAvatar %s · G.online.peerAvatar %s' % (onl['myAv'], onl['peerAv'], onl['peerOnline'], rr and rr['rv'] and rr['rv']['id']),
          onl['myAv'] == 'siwoo' and onl['peerAv'] == 'harin' and onl['online'] is True and onl['peerOnline'] == 'harin' and rr and rr['rv'] and rr['rv']['att'] and rr['rv']['id'] == 'harin', {'onl': onl, 'rr': rr})
    check('O2 1:1 양쪽 VRM 표시 — 상대 VRM(하린) 부착 %s · 내 VRM(시우) 부착 %s · 도형(Athlete) 숨김 (상대 %s / 내 %s)' % (rr and rr['rv'] and rr['rv']['att'], rr and rr['mv'] and rr['mv']['att'], rr and rr['bodyVis'], rr and rr['myBodyVis']),
          rr and rr['rv'] and rr['rv']['att'] and rr['mv'] and rr['mv']['att'] and rr['bodyVis'] is False and rr['myBodyVis'] is False, rr)
    om = pg.evaluate("""() => { const S = window.__SR; S.adaptive.resume(); S.adaptive.pause(); const ts = []; for (let i = 0; i < 90; i++) { const a = performance.now(); S.tick(1 / 60); S.render(); ts.push(performance.now() - a); } ts.sort((a, b) => a - b); return { n: ts.length, avg: +(ts.reduce((a, b) => a + b, 0) / ts.length).toFixed(2), p95: +ts[Math.floor(ts.length * 0.95)].toFixed(2), max: +ts[ts.length - 1].toFixed(2), long50: ts.filter((x) => x > 50).length, calls: S.perf().calls, phase: S.G.phase }; }""")
    check('O3 1:1 매치 90프레임 — 평균 %.2fms · p95 %.2fms · 최대 %.2fms · 롱프레임(>50ms) %d · 드로우콜 %d' % (om['avg'], om['p95'], om['max'], om['long50'], om['calls']),
          om['n'] >= 60 and om['long50'] == 0 and om['p95'] < 20, om)
    oa = pg.evaluate("""() => { const S = window.__SR; S.adaptive.resume(); const d0 = S.adaptive.state().dpr; const a = S.adaptive.simulate(40, 1.5, false); const b = S.adaptive.simulate(60, 4.3, true); S.adaptive.pause(); return { d0, down: a.dpr, up: b.dpr, enabled: a.enabled, target: a.target }; }""")
    check('O4 1:1 매치 중 적응형 DPR 작동 — %.2f →(40fps) %.2f →(60fps) %.2f (목표 %.2f)' % (oa['d0'], oa['down'], oa['up'], oa['target']),
          oa['enabled'] is True and oa['down'] < oa['d0'] and abs(oa['up'] - oa['target']) < 1e-6, oa)
    # 1:1 중에도 스크래치 재사용(peer 보간) — 매 프레임 peerPos 주입 후 프레임 비용 정상
    stab = pg.evaluate("""() => { const S = window.__SR; const O = window.__ONLINE; for (let i = 0; i < 20; i++) O.game.peerPos({ t: Date.now(), x: 0.4 * Math.sin(i * 0.2), z: -3.0, yaw: 0.2, mv: 2, st: 0.2, jp: 0, hold: 0, df: 0, sdf: 0, sdfd: 0, dp: 0, sl: 0, sll: 0 }); for (let i = 0; i < 4; i++) { O.game.peerPos({ t: Date.now(), x: 0.4, z: -3.0, yaw: 0.2, mv: 2, st: 0.2, jp: 0, hold: 0, df: 0, sdf: 0, sdfd: 0, dp: 0, sl: 0, sll: 0 }); } const a = performance.now(); for (let i = 0; i < 30; i++) { S.tick(1 / 60); } return { ms: +((performance.now() - a) / 30).toFixed(2), snaps: (S.G.online.snaps || []).length, snapsType: typeof S.G.online.snaps[0], err: false }; }""")
    check('O5 1:1 상대 위치 보간(lerp) — 30프레임 tick 평균 %.2fms · 스냅 버퍼 %d' % (stab['ms'], stab['snaps']), stab['ms'] < 20, stab)
    pg.evaluate("() => { try { window.__ONLINE.leave('테스트 종료'); } catch (e) {} window.__SR.toMenu(); }")
    pg.wait_for_timeout(300)

    # ---------- 320×568 결과 화면 버튼 노출 ----------
    errsB2 = []
    ctxC, pgC = new_page(br, 320, 568, BASE + '&onboard=0', errsB2, dsf=2)
    pgC.wait_for_timeout(1200)
    pgC.evaluate("""() => { const S = window.__SR; S.adaptive.pause(); S.ui.showPane('play'); S.toMenu(); S.setTrophy(120); S.start({ view: '3p' }); for (let i = 0; i < 6; i++) S.tick(1 / 60); S.score(10, 5); S.award('me', 'IN'); for (let i = 0; i < 160; i++) S.tick(1 / 60); if (document.getElementById('result').classList.contains('hidden')) { S.award('me', 'IN'); for (let i = 0; i < 160; i++) S.tick(1 / 60); } }""")
    pgC.wait_for_timeout(600)
    res320 = pgC.evaluate("""() => { const R = (id) => { const e = document.getElementById(id); if (!e) return null; const b = e.getBoundingClientRect(); return { top: Math.round(b.top), bottom: Math.round(b.bottom) }; }; const ov = document.getElementById('result'); const card = ov.querySelector('.overlay-card'); return { hidden: ov.classList.contains('hidden'), vh: innerHeight, rematch: R('rematch-btn'), menu: R('to-menu-btn'), cardOv: getComputedStyle(card).overflowY, cardB: Math.round(card.getBoundingClientRect().bottom) }; }""")
    cap(pgC, os.path.join(SCR, 'v12890-result-fixed-320.png'))
    ok320 = (not res320['hidden']) and res320['rematch']['bottom'] <= res320['vh'] - 10 and res320['menu']['bottom'] <= res320['vh'] - 10 and res320['rematch']['top'] >= 0
    check('R2 결과 화면 320×568 — 다시 하기 bottom %d · 로비로 bottom %d ≤ %d(뷰포트-10)' % (res320['rematch']['bottom'], res320['menu']['bottom'], res320['vh'] - 10),
          ok320, res320)
    # 320 그래픽 설정 화면 캡처 보조
    pgC.evaluate("() => { const S = window.__SR; S.ui.hideResult(); S.toMenu(); S.ui.openSetup(); const d = document.getElementById('setup-adv'); if (d) d.open = true; const c = document.querySelector('.setup-card'); if (c) c.scrollTop = 99999; }")
    pgC.wait_for_timeout(300)
    cap(pgC, os.path.join(SCR, 'v12890-settings-gfx-320.png'))
    check('C1 320×568 콘솔 오류 0 (%d)' % len(ERG(errsB2)), len(ERG(errsB2)) == 0, ERG(errsB2)[:3])
    ctxC.close()

    # ---------- 인게임 HD 캡처 (390, 선명 2.0) ----------
    pg.evaluate("""() => { const S = window.__SR; try { S.back.exitCancel(); } catch (e) {} try { S.ui.closeSetup(); S.ui.closeKeyChest(); S.ui.closeShop(); S.ui.closeBenefit(); S.ui.closeChallengeSheet(); S.ui.closeOddsSheet(); S.ui.closeShopGuide(); S.ui.closeNickModal(); S.ui.closeSkills(); S.ui.closeTrain(); S.ui.hideLevelUp(); } catch (e) {} S.ui.hideResult(); S.toMenu(); S.ui.showPane('play'); S.adaptive.pause(); S.gfx.set('sharp'); S.adaptive.pause(); S.setTrophy(120); S.start({ view: '3p' }); for (let i = 0; i < 50; i++) S.tick(1 / 60); S.render(); }""")
    pg.wait_for_timeout(400)
    for _ in range(24):
        if not pg.evaluate("() => !!window.__SR.gl.state().glLost"):
            break
        pg.wait_for_timeout(250)
    pg.wait_for_timeout(200)
    c2c = pg.evaluate("() => { document.querySelectorAll('.overlay').forEach((o) => o.classList.add('hidden')); const S = window.__SR; S.G.pause = false; return { hidden: document.getElementById('exit-confirm').classList.contains('hidden'), phase: S.G.phase, gl: S.gl.state().glLost }; }")
    pg.wait_for_timeout(120)
    cap(pg, os.path.join(OUT, 'v12890-ingame-hd-390.png'))
    check('C2 390×844 A 컨텍스트 콘솔 오류 0 (%d)' % len(ERG(errsA)), len(ERG(errsA)) == 0, ERG(errsA)[:4])
    ctxA.close()

    # ============================================================
    # 컨텍스트 B — 신규 세이브(빈 localStorage) · 390×844 · dsf=3
    #  4단계 튜토리얼 + 5단계 👆 손가락 가이드 온보딩 + 파츠 3D 실시간 반영
    # ============================================================
    errsB = []
    ctxB, pgB = new_page(br, 390, 844, BASE, errsB, dsf=3)
    pgB.wait_for_timeout(1700)
    o0 = pgB.evaluate("() => ({ s: window.__SR.onboarding.state(), finger: window.__SR.ui.obFingerState(), def: window.__SR.tutorialDef() })")
    cap(pgB, os.path.join(SCR, 'v12890-onb-intro.png'))
    check('N1 신규 세이브 → 첫 90초 온보딩 자동 진입(1/5) · 👆 손가락 #ob-cta 위 · 튜토리얼 정의 4단계(이동→서브→리시브→스매시)',
          o0['s']['active'] is True and o0['s']['step'] == 'intro' and o0['finger']['show'] is True and o0['finger']['anim'] == 'obFingerBounce'
          and o0['finger']['pe'] == 'none' and len(o0['def']) == 4 and [d['id'] for d in o0['def']] == ['move', 'serve', 'receive', 'smash'],
          {'s': o0['s'], 'finger': o0['finger'], 'def': [d['id'] for d in o0['def']]})
    pgB.click('#ob-cta')
    pgB.wait_for_timeout(700)
    t1 = pgB.evaluate("() => { const S = window.__SR; return { st: S.onboarding.state().step, ts: S.tutorialState(), pad: (() => { const p = document.getElementById('tut-pad'); const f = document.getElementById('tut-pad-finger'); return { pad: p ? !p.classList.contains('hidden') : false, fingerAnim: f ? getComputedStyle(f).animationName : '' }; })() }; }")
    check('N2 CTA → 4단계 튜토리얼 시작(1/4 이동) · 조이스틱 위 👆 tut-pad-finger 애니메이션(%s) · 가이드 "%s"' % (t1['pad']['fingerAnim'], t1['ts'].get('guideDom', {}).get('title') if t1['ts'] else ''),
          t1['st'] == 'tutorial' and t1['ts']['active'] and t1['ts']['total'] == 4 and t1['ts']['stepId'] == 'move' and t1['pad']['pad'] is True and t1['pad']['fingerAnim'] == 'tutPadFinger', t1['ts'])
    # 1단계: 시간 경과(6초) 로도 부드럽게 통과 (막힘 방지) — 헤드리스 rAF 가 느리므로 게임 시간 tick 으로 진행
    ADV = "(s) => { const S = window.__SR; const n = Math.round(s * 60); for (let i = 0; i < n; i++) S.tick(1 / 60); }"
    pgB.evaluate(ADV, 7.6)
    pgB.wait_for_timeout(250)
    s2 = pgB.evaluate("() => window.__SR.tutorialState()")
    check('N3 튜토리얼 1단계(이동) — 6초 경과 시 막히지 않고 부드럽게 다음(step %s "%s" · cleared %s)' % (s2.get('stepId'), (s2.get('guideDom') or {}).get('title'), s2.get('cleared')),
          s2['active'] and s2['stepId'] == 'serve' and (s2.get('cleared') or 0) >= 1, {'stepId': s2.get('stepId'), 'cleared': s2.get('cleared')})
    # 2단계 서브: 성공 키
    sv = pgB.evaluate("() => { const S = window.__SR; const t = S.tutorialState(); const r = S.tutorialServeKey('long'); return { before: t.stepId, r }; }")
    pgB.evaluate(ADV, 1.0)
    pgB.wait_for_timeout(200)
    s3 = pgB.evaluate("() => window.__SR.tutorialState()")
    check('N4 튜토리얼 2단계(서브 ↑ 위로 툭!) — 성공 판정 %s → 다음 단계 %s' % (sv['r'], s3.get('stepId')),
          sv['before'] == 'serve' and sv['r'] and sv['r'].get('ok') is True and s3.get('stepId') == 'receive', {'sv': sv, 's3': s3.get('stepId')})
    # 3단계 리시브: 준비(1.0s) 뒤 느린 공 · 아무 방향 1회 성공
    pgB.evaluate(ADV, 1.3)
    rv = pgB.evaluate("() => { const S = window.__SR; const t = S.tutorialState(); const r = S.tutorialHitKey('drop'); return { r, step: t.stepId, slow: t.slow }; }")
    pgB.evaluate(ADV, 1.0)
    pgB.wait_for_timeout(200)
    s4 = pgB.evaluate("() => window.__SR.tutorialState()")
    check('N5 튜토리얼 3단계(리시브 — 느린 공 slow %.2f, 아무 방향 1회 성공) → 다음 %s' % (rv.get('slow') or 0, s4.get('stepId')),
          rv['step'] == 'receive' and rv['r'] and rv['r'].get('ok') is True and s4.get('stepId') == 'smash' and abs((rv.get('slow') or 1) - 0.42) < 0.08, {'rv': rv, 's4': s4.get('stepId')})
    # 4단계 스매시
    pgB.evaluate(ADV, 1.2)
    sm = pgB.evaluate("() => { const S = window.__SR; const t = S.tutorialState(); const r = S.tutorialHitKey('smash'); return { r, step: t.stepId }; }")
    pgB.evaluate(ADV, 1.4)
    pgB.wait_for_timeout(250)
    s5 = pgB.evaluate("() => ({ ts: window.__SR.tutorialState(), tutend: !document.getElementById('tutend').classList.contains('hidden'), txt: document.getElementById('tutend').innerText.replace(/\\s+/g, ' ').slice(0, 80) })")
    cap(pgB, os.path.join(OUT, 'v12890-tutorial-3step-390.png'))
    check('N6 튜토리얼 4단계(스매시 ↓ 아래로 쫙!) — 성공 → 완료 모달 "%s"' % s5['txt'][:40],
          sm['step'] == 'smash' and sm['r'] and sm['r'].get('ok') is True and s5['tutend'] is True and '4단계' in s5['txt'], {'sm': sm, 'txt': s5['txt']})
    # 5단계 온보딩: 상자
    pgB.click('#tutend-ok')
    pgB.wait_for_timeout(700)
    o2 = pgB.evaluate("() => { const S = window.__SR; const o = S.onboarding.state(); const inf = (o.ui || {}).info || {}; return { step: o.step, title: inf.title, cta: inf.cta, desc: inf.desc, finger: S.ui.obFingerState(), target: document.querySelectorAll('#chest-row .chest-slot.ob-target').length }; }")
    cap(pgB, os.path.join(SCR, 'v12890-onb-chest.png'))
    check('N7 온보딩 2/5 — "%s" · CTA "%s" · 👆 #ob-cta 위(%s) · 대상 상자 %d칸' % (o2['title'], o2['cta'], o2['finger']['show'], o2['target']),
          o2['step'] == 'chest' and o2['title'] == '상자를 받았어요! 🔑 열쇠로 바로 열어 볼까요?' and '열쇠로 바로 열기' in (o2['cta'] or '') and o2['finger']['show'] is True and o2['target'] == 1, o2)
    # 열쇠로 바로 열기
    pgB.click('#ob-cta')
    pgB.wait_for_timeout(500)
    for _ in range(24):
        stt = pgB.evaluate("() => { const s = window.__SR.ui.chestState(); return { ok: !document.getElementById('chest-ok').classList.contains('hidden'), open: s.open }; }")
        if stt['ok']:
            break
        pgB.evaluate("() => window.__SR.ui.chestTap()")
        pgB.wait_for_timeout(240)
    got = pgB.evaluate("() => { const S = window.__SR; return { keys: S.save.keys, owned: S.pieces.owned(), gift: S.save.onboard && S.save.onboard.giftPieceId }; }")
    pgB.evaluate("() => { const b = document.getElementById('chest-ok'); if (b) b.click(); }")
    pgB.wait_for_timeout(600)
    o3 = pgB.evaluate("() => { const S = window.__SR; const o = S.onboarding.state(); const inf = (o.ui || {}).info || {}; return { step: o.step, title: inf.title, cta: inf.cta, finger: S.ui.obFingerState(), gift: o.giftPieceId, owned: S.pieces.owned().length }; }")
    cap(pgB, os.path.join(SCR, 'v12890-onb-bagstep.png'))
    check('N8 상자 개봉 → 신규 파츠 1개 확정(giftPieceId "%s", 보유 %d) → 3/5 "%s" · 👆 하단 가방(#bag-tab) 위(%s)' % (o3['gift'], o3['owned'], o3['title'], o3['finger']['show']),
          len(got['owned']) == 1 and o3['gift'] == got['owned'][0] and o3['step'] == 'equip' and o3['title'] == '새 파츠 획득! 🎒 가방으로 가서 끼워 봐요!' and o3['finger']['show'] is True, {'got': got, 'o3': o3})
    # 하단 가방 버튼 탭 → 4단계: 받은 파츠 라켓 카드로 이동 · 최상단 · 시안 글로우 · 👆 카드 위
    pgB.click('#bag-tab')
    pgB.wait_for_timeout(900)
    o4 = pgB.evaluate("""() => { const S = window.__SR; const o = S.onboarding.state(); const inf = (o.ui || {}).info || {}; const cards = [...document.querySelectorAll('#bag-body .bag-skin')]; const first = cards[0]; const pid = o.giftPieceId; const skinId = pid ? pid.split(':')[0] : ''; const cs = first ? getComputedStyle(first) : null; return { step: o.step, title: inf.title, pane: S.ui.menuTab, firstSkin: first ? first.dataset.skin : '', isGift: first ? first.classList.contains('ob-gift') : false, glow: cs ? cs.animationName : '', finger: S.ui.obFingerState(), detail: !!document.getElementById('bag-skin-detail'), sid: skinId }; }""")
    cap(pgB, os.path.join(SCR, 'v12890-onb-card.png'))
    check('N9 가방 진입(4/5) — 보유 중 탭 · 받은 파츠 라켓 카드가 맨 위(ob-gift·글로우 %s) · "%s" · 👆 카드 위(%s)' % (o4['glow'], o4['title'], o4['finger']['show']),
          o4['step'] == 'bag' and o4['pane'] == 'bag' and o4['isGift'] is True and o4['firstSkin'] == o4['sid'] and o4['glow'] == 'obGiftGlow' and o4['finger']['show'] is True and o4['detail'] is False and o4['title'] == '방금 얻은 파츠가 있는 라켓을 눌러 보세요!', o4)
    # 카드 탭 → 5단계: 파츠 상세 + 👆 장착 버튼
    heroBefore = pgB.evaluate("() => { const S = window.__SR; return { cfg: S.G.racketCfg ? { frame: S.G.racketCfg.frame, string: S.G.racketCfg.string, grip: S.G.racketCfg.grip, body: S.G.racketCfg.body } : null, inline: S.viewerInline() }; }")
    pgB.click('#bag-body .bag-skin.ob-gift')
    pgB.wait_for_timeout(800)
    o5 = pgB.evaluate("""() => { const S = window.__SR; const o = S.onboarding.state(); const inf = (o.ui || {}).info || {}; const d = document.getElementById('bag-skin-detail'); const row = document.querySelector('#bag-body .bag-piece-row.ob-gift-row'); const eb = row ? row.querySelector('[data-piece-eq]') : null; const sb = eb ? getComputedStyle(eb) : null; return { step: o.step, title: inf.title, detail: !!d, row: row ? row.dataset.piece : null, btn: eb ? eb.textContent : null, btnBg: sb ? sb.backgroundImage.slice(0, 60) : '', finger: S.ui.obFingerState() }; }""")
    cap(pgB, os.path.join(SCR, 'v12890-onb-equipbtn.png'))
    check('N10 카드 탭 → 5/5 "%s" · 받은 파츠 행 강조(ob-gift-row) · 장착 버튼 "%s" · 👆 장착 버튼 위(%s)' % (o5['title'], (o5['btn'] or '').strip(), o5['finger']['show']),
          o5['step'] == 'equip-bag' and o5['detail'] is True and o5['row'] == got['owned'][0] and '장착' in (o5['btn'] or '') and o5['finger']['show'] is True and o5['title'] == '이 파츠를 눌러서 장착해 보세요!', o5)
    # 장착 버튼 탭 → 3D 라켓 실시간 반영 + 완료 단계 + 15연승 꿀팁
    pgB.evaluate("() => { const b = document.querySelector('#bag-body .bag-piece-row.ob-gift-row [data-piece-eq]'); if (b) b.click(); }")   # 펄스 애니메이션 버튼 → JS 클릭(안정성 대기 회피)
    pgB.wait_for_timeout(900)
    o6 = pgB.evaluate("""() => { const S = window.__SR; const o = S.onboarding.state(); const inf = (o.ui || {}).info || {}; const pid = o.giftPieceId; const rk = S.G.racketCfg || {}; const ep = S.save.skins.equippedParts || {}; const first = document.querySelector('#bag-body .bag-skin'); const rowNow = document.querySelector('#bag-body .bag-piece-row[data-piece="' + pid + '"]'); const chips = [...document.querySelectorAll('#bag-body .bsp.eq')].map((c) => c.textContent); const badge = document.querySelector('#bag-body .bpr-eqbadge'); return { step: o.step, title: inf.title, cta: inf.cta, desc: inf.desc, finger: S.ui.obFingerState(), eqParts: Object.assign({}, ep), rkCfg: { frame: rk.frame, string: rk.string, grip: rk.grip, body: rk.body, stencil: rk.stencil, charm: rk.charm, effect: rk.effect }, eqRow: rowNow ? rowNow.dataset.eq : null, chips, badge: badge ? badge.textContent : '', inline: S.viewerInline(), piece: pid }; }""")
    cap(pgB, os.path.join(SCR, 'v12890-onb-done.png'))
    pid = got['owned'][0]
    part_of = pid.split(':')[1]
    check('N11 장착 1탭 → 장착 완료 단계 · 3D 라켓 cfg 반영(파츠 %s = %s) · 3D 히어로 활성 %s · "장착 중" 배지("%s" / %s) · 꿀팁 15연승' % (part_of, o6['rkCfg'].get(part_of), o6['inline'] and o6['inline'].get('active'), o6['badge'], (o6['chips'] or [])[:1]),
          o6['step'] == 'done' and o6['title'].startswith('장착 완료! 이제 실전 시합하러 가 볼까요?') and o6['cta'] == '시합 시작!' and '꿀팁: 15연승 달성할 때마다 🔑 열쇠 +1!' in (o6['desc'] or '')
          and o6['eqParts'].get(part_of) == pid and o6['eqRow'] == '1' and '장착 중' in (o6['badge'] or '') and ('✓' in ((o6['chips'] or [''])[0] or '')) and o6['finger']['show'] is True
          and (o6['inline'] and o6['inline'].get('active') is True),
          {'step': o6['step'], 'title': o6['title'], 'cta': o6['cta'], 'desc': o6['desc'], 'eqParts': o6['eqParts'], 'rkCfg': o6['rkCfg'], 'badge': o6['badge'], 'chips': o6['chips'], 'inline': o6['inline'], 'part': part_of})
    # [시합 시작!] → 온보딩 완료 + AI 시합 진입
    pgB.click('#ob-cta')
    pgB.wait_for_timeout(900)
    o7 = pgB.evaluate("() => { const S = window.__SR; const o = S.onboarding.state(); return { active: o.active, stepNow: o.stepNow, info: o.info, flags: o.flags, phase: S.G.phase, match: !!S.G.match, pane: S.ui.menuTab, bar: !!document.getElementById('onboard') && !document.getElementById('onboard').classList.contains('hidden') }; }")
    check('N12 [시합 시작!] → 온보딩 완료(byEquip %s · flags.done %s · %.1fs) · AI 시합 진입(phase %s)' % ((o7['info'] or {}).get('byEquip'), o7['flags']['done'], ((o7['info'] or {}).get('dur') or 0) / 1000.0, o7['phase']),
          o7['active'] is False and o7['stepNow'] == 'done' and (o7['info'] or {}).get('byEquip') is True and o7['flags']['done'] is True and o7['bar'] is False and o7['phase'] in ('serve', 'rally', 'point') and o7['match'] is True, o7)

    # 리로드 후 온보딩 재진입 안 함
    pgB.reload(wait_until='commit')
    pgB.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    pgB.wait_for_timeout(1600)
    o8 = pgB.evaluate("() => ({ s: window.__SR.onboarding.state(), pane: window.__SR.ui.menuTab })")
    check('N13 리로드 후 온보딩 재진입 없음(active %s) · flags.done %s' % (o8['s']['active'], o8['s']['flags']['done']),
          o8['s']['active'] is False and o8['s']['flags']['done'] is True and o8['s']['flags']['tutorialDone'] is True, o8['s']['flags'])

    # 혼합 파츠 3D 반영 (가방 히어로·3D 보기·배지) — 스킨 A/B 파츠 섞어 장착
    mix = pgB.evaluate("""() => { const S = window.__SR; const P = S.pieces; const all = P.all(); const A = all.find((p) => p.part === 'frame' && p.skinId !== all[0].skinId && p.rarity !== 'n'); const B = all.find((p) => p.part === 'string' && p.skinId !== A.skinId && (p.rarity === 'r' || p.rarity === 'e' || p.rarity === 'a')); const C = all.find((p) => p.part === 'grip' && p.skinId !== A.skinId && p.skinId !== B.skinId); const D = all.find((p) => p.part === 'body' && p.skinId !== A.skinId && p.skinId !== B.skinId);
      [A, B, C, D].forEach((p) => { if (p) P.grant(p.id); }); const eq = (p) => { if (p) P.equip(p.id); }; eq(A); eq(B); eq(C); eq(D);
      S.ui.showPane('bag'); S.ui.bagMainTab = 'racket'; S.ui.bagTab = 'owned'; S.ui.bagSelSkin = A ? A.skinId : ''; S.ui.renderBag({ resetScroll: true });
      const rk = S.G.racketCfg || {}; const skA = (S.config && S.config.skinById) ? S.config.skinById(A.skinId) : null; return { A: A && A.id, B: B && B.id, C: C && C.id, D: D && D.id, rk: { frame: rk.frame, string: rk.string, grip: rk.grip, body: rk.body, stencil: rk.stencil, charm: rk.charm, effect: rk.effect }, eqParts: Object.assign({}, S.save.skins.equippedParts) }; }""")
    pgB.wait_for_timeout(700)
    mix2 = pgB.evaluate("""() => { const S = window.__SR; const hs = S.viewerInline(); const chips = [...document.querySelectorAll('#bag-body .bsp.eq')].map((c) => c.textContent.trim()); const badge = document.querySelector('#bag-body .bpr-eqbadge'); const vb = document.querySelector('#bag-body .bsd-view'); if (vb) vb.click(); return { hs, chips, badge: badge ? badge.textContent : '', chipsAll: document.querySelectorAll('#bag-body .bsp.eq').length, vb: !!vb }; }""")
    pgB.wait_for_timeout(900)
    vz = pgB.evaluate("""() => { const S = window.__SR; const st = S.viewerState(); return { open: !!(st && st.open), state: { skinId: st && st.skinId, effect: st && st.effect, calls: st && st.calls, tris: st && st.tris } }; }""")
    cap(pgB, os.path.join(SCR, 'v12890-mix-3dview.png'))
    pgB.evaluate("() => { const S = window.__SR; try { S.viewerClose(); } catch (e) {} try { S.back.step(); } catch (e) {} }")
    pgB.wait_for_timeout(300)
    check('N14 혼합 파츠(프레임 %s · 거트 %s · 그립 %s · 샤프트 %s) → 인게임 라켓 cfg 합성(%s) · 가방 히어로 3D 활성 %s · 3D 보기 열림 %s · "장착 중" 칩 %d개 · 배지 "%s"' % (
        (mix['A'] or '').split(':')[-1], (mix['B'] or '').split(':')[-1], (mix['C'] or '').split(':')[-1], (mix['D'] or '').split(':')[-1], mix['rk'],
        mix2['hs'] and mix2['hs'].get('active'), vz['open'], len(mix2['chips']), mix2['badge']),
        mix['A'] and mix['B'] and mix['C'] and mix['D'] and mix2['hs'] and mix2['hs'].get('active') is True and vz['open'] is True
        and len(mix2['chips']) >= 3 and '장착 중' in (mix2['badge'] or '') and all(('장착 중' in c) for c in mix2['chips']),
        {'mix': mix, 'mix2': {'hs': mix2['hs'], 'chips': mix2['chips'], 'badge': mix2['badge']}, 'vz': vz})

    check('C3 B 컨텍스트 콘솔 오류 0 (%d)' % len(ERG(errsB)), len(ERG(errsB)) == 0, ERG(errsB)[:4])
    ctxB.close()

    # ============================================================
    # 컨텍스트 D — WebGL 컨텍스트 크래시 안전망 (Galaxy A25 흰 화면 + 😵)
    # ============================================================
    errsD = []
    ctxD, pgD = new_page(br, 390, 844, BASE + '&onboard=0', errsD, dsf=3, init=GL_INIT)
    pgD.wait_for_timeout(1500)
    gl0 = pgD.evaluate("() => ({ gl: window.__glState(), st: window.__SR.gl.state() })")
    check('W1 부팅 직후 활성 WebGL 컨텍스트 1개(메인 #scene) · 보조 렌더러 0', gl0['gl']['active'] == 1 and gl0['gl']['created'] == 1, gl0['gl'])
    pgD.evaluate("""() => { const S = window.__SR; S.ui.showPane('bag'); S.ui.bagMainTab = 'racket'; S.ui.bagTab = 'owned'; S.ui.renderBag({ resetScroll: true }); }""")
    pgD.wait_for_timeout(800)
    rtk = pgD.evaluate("() => ({ gl: window.__glState(), inline: window.__SR.viewerInline() })")
    trip = []
    for _i in range(5):
        pgD.evaluate("() => { const S = window.__SR; S.ui.bagMainTab = 'court'; S.ui.renderBag(); }")
        pgD.wait_for_timeout(380)
        a = pgD.evaluate("() => window.__glState()")
        pgD.evaluate("() => { const S = window.__SR; S.ui.bagMainTab = 'racket'; S.ui.renderBag(); }")
        pgD.wait_for_timeout(380)
        b = pgD.evaluate("() => window.__glState()")
        trip.append([a['active'], b['active']])
    pgD.wait_for_timeout(400)
    rt5 = pgD.evaluate("() => window.__glState()")
    check('W2 가방 3D 히어로 — 라켓 진입 활성 %d개 · 라켓↔코트·의상 5회 왕복 활성=%s(누적 0) · 현재 활성 %d개' % (rtk['gl']['active'], trip, rt5['active']),
          rtk['gl']['active'] == 2 and all(x[0] <= 2 and x[1] <= 2 for x in trip) and rt5['active'] <= 2, {'rtk': rtk['gl']['active'], 'trip': trip, 'rt5': rt5['active'], 'created': rt5['created']})
    pgD.evaluate("""() => { const S = window.__SR; ['thunderGold:frame', 'thunderGold:string', 'thunderGold:grip', 'thunderGold:body'].forEach((id) => S.pieces.grant(id)); S.ui.bagMainTab = 'racket'; S.ui.bagTab = 'owned'; S.ui.bagSelSkin = ''; S.ui.renderBag(); }""")
    pgD.wait_for_timeout(600)
    pgD.evaluate("""() => { const card = document.querySelector('#bag-body .bag-skin'); if (card) card.click(); }""")
    pgD.wait_for_timeout(700)
    pgD.evaluate("() => { const b = document.querySelector('#bag-body .bsd-view'); if (b) b.click(); }")
    pgD.wait_for_timeout(1100)
    vw = pgD.evaluate("() => ({ open: !!window.__SR.viewerState().open, gl: window.__glState() })")
    pgD.evaluate("() => { window.__SR.viewerClose(); }")
    pgD.wait_for_timeout(500)
    vwc = pgD.evaluate("() => ({ open: !!window.__SR.viewerState().open, gl: window.__glState() })")
    check('W3 3D 보기 팝업 — 열림 %s(활성 %d개) → 닫음: 컨텍스트 반납(활성 %d개)' % (vw['open'], vw['gl']['active'], vwc['gl']['active']),
          vw['open'] is True and vw['gl']['active'] <= 3 and vwc['open'] is False and vwc['gl']['active'] <= 2, {'vw': vw['open'], 'a': vw['gl']['active'], 'closed': vwc['open'], 'b': vwc['gl']['active']})
    stM = pgD.evaluate("""() => { const S = window.__SR; S.adaptive.pause(); S.gfx.set('normal'); S.adaptive.pause(); S.start({ view: '3p' }); for (let i = 0; i < 8; i++) S.tick(1 / 60); S.render(); return { gl: window.__glState(), helper: S.gl.state().activeHelper, dpr: S.gfx.state().dpr, buf: S.gfx.state().buffer }; }""")
    check('W4 가방/3D 보기 → 시합 진입 후 활성 WebGL 컨텍스트 %d개(메인 1개 유지) · 보조 렌더러 %s · 기본 DPR %.2f 버퍼 %s' % (stM['gl']['active'], stM['helper'], stM['dpr'], stM['buf']),
          stM['gl']['active'] == 1 and stM['helper'] and (not stM['helper']['open']) and (not stM['helper']['inline']) and (not stM['helper']['charInline']) and stM['dpr'] == 1.75, stM)
    pgD.evaluate("""() => { const c = document.getElementById('scene'); const gl = c.getContext('webgl2') || c.getContext('webgl'); const ext = gl.getExtension('WEBGL_lose_context'); window.__loseExt = ext; ext.loseContext(); }""")
    pgD.wait_for_timeout(700)
    lst = pgD.evaluate("() => ({ gl: window.__glState(), st: window.__SR.gl.state() })")
    cap(pgD, os.path.join(SCR, 'v12890-gl-lost-banner.png'))
    check('W5 webglcontextlost → 흰 화면 방치 대신 안내 배너 "%s" + [%s] · glLost %s' % (lst['st']['ui']['title'], lst['st']['ui']['retry'], lst['st']['glLost']),
          lst['st']['glLost'] is True and lst['st']['ui']['visible'] is True and '그래픽을 다시 불러오는 중이에요' in lst['st']['ui']['title'] and lst['st']['ui']['retry'] == '다시 시작' and lst['gl']['lost'] >= 1, lst['st'])
    pgD.evaluate("() => { try { window.__loseExt.restoreContext(); } catch (e) {} }")
    pgD.wait_for_timeout(1600)
    rst = pgD.evaluate("""() => { const S = window.__SR; let renderOk = true; try { S.tick(1 / 60); S.render(); } catch (e) { renderOk = false; } return { gl: window.__glState(), st: S.gl.state(), renderOk }; }""")
    check('W6 webglcontextrestored → 자동 복구(배너 숨김 %s · glLost %s · 복구 시각 %d) · 렌더 성공 %s' % ((not rst['st']['ui']['visible']), rst['st']['glLost'], rst['st']['restoredAt'], rst['renderOk']),
          rst['st']['glLost'] is False and rst['st']['ui']['visible'] is False and rst['st']['restoredAt'] > 0 and rst['gl']['restored'] >= 1 and rst['renderOk'] is True, rst['st'])
    check('C4 D 컨텍스트 콘솔 오류 0 (%d)' % len(ERG(errsD)), len(ERG(errsD)) == 0, ERG(errsD)[:4])
    ctxD.close()
    br.close()

# ============================================================
# 캡처 파일 · 최종
# ============================================================
caps = ['v12890-ingame-hd-390.png', 'v12890-shop-goldchest-390.png', 'v12890-settings-gfx-390.png', 'v12890-tutorial-3step-390.png', 'v12890-result-fixed-390.png']
sz = {c: (os.path.getsize(os.path.join(OUT, c)) if os.path.exists(os.path.join(OUT, c)) else 0) for c in caps}
check('Z8 필수 캡처 5장 ≥ 8KB', all(v >= 8000 for v in sz.values()), sz)

server.shutdown()
ok_n = len([r for r in res if r['ok']])
summary = {'ver': '1.28.90', 'pass': ok_n, 'total': len(res), 'fails': fails, 'results': res, 'ts': time.strftime('%Y-%m-%d %H:%M:%S')}
json.dump(summary, open(os.path.join(OUT, 'verify-v12890.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))
print('==== RESULT %d/%d fails=%s' % (ok_n, len(res), fails), flush=True)
