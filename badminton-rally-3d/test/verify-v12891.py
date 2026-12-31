# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.91 — ① 검은 코트/하늘/하린 의상 버그 근본 수정(캔버스 텍스처 재페인트 레지스트리) ·
② 조 승급 보스전 5종(D→C 네트 마스터 · C→B 철벽 리시버 · B→A 스매시 헌터 · A→S 코트 지배자 · S조 최종 전설 챔피언) ·
③ 전 구간 골드 획득 비행/카운트업 fxCoinFly · ④ 튜토리얼 다시 하기 "4단계" 문구 ·
⑤ 스윙-타격 동기화(impactAt→hitP 구간 매핑, 내 선수+AI) · ⑥ 상점 가독성(오늘의 상점 2열×3줄·글씨/상자 확대) 검증."""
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
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import numpy as np
from PIL import Image
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9601
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch91'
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
BASE = 'http://127.0.0.1:%d/?v91=%d' % (PORT, int(time.time()))

res, fails = [], []
T0 = time.time()


def el():
    return '[t=%.0fs]' % (time.time() - T0)


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(el() + (' PASS ' if ok else ' FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))[:520] if detail is not None else ''), flush=True)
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


# 화면 픽셀 분석용 영역(CSS px @390×844) — 정상 화면 기준 캘리브레이션 완료
BOXES = {
    'mat': (250, 600, 370, 660),      # 코트 녹색 매트 (정상 luma 93~124 · green 94%+)
    'sky': (20, 60, 370, 110),        # 천장 사파이어 하늘 (정상 luma 150~172)
    'stands': (30, 170, 360, 240),    # 관중석 (정상 luma 124~190)
}


def pix_stats(path):
    im = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    H, W, _ = im.shape
    out = {}
    for name, (x0, y0, x1, y1) in BOXES.items():
        sx, sy = W / 390.0, H / 844.0
        r = im[int(y0 * sy):int(y1 * sy), int(x0 * sx):int(x1 * sx)].reshape(-1, 3)
        out[name] = {'luma': round(float(r.mean()), 1), 'green': round(float((r[:, 1] > r[:, 0] + 8).mean()), 3),
                     'red': round(float((r[:, 0] > r[:, 1] + 12).mean()), 3)}
    return out, im, W, H


def pix_ok(st):
    return (st['mat']['luma'] >= 45 and st['mat']['green'] >= 0.5 and st['sky']['luma'] >= 80 and st['stands']['luma'] >= 60)


# WebGL 컨텍스트 추적 계측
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
# Z — 정적 검사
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
dcss = open(os.path.join(DIR, 'css/style.min.css'), encoding='utf-8').read()
scss = open(os.path.join(SRC, 'css/style.css'), encoding='utf-8').read()
main_src = open(os.path.join(SRC, 'js/main.js'), encoding='utf-8').read()
ui_src = open(os.path.join(SRC, 'js/ui.js'), encoding='utf-8').read()
cfg_src = open(os.path.join(SRC, 'js/config.js'), encoding='utf-8').read()
ath_src = open(os.path.join(SRC, 'js/athlete.js'), encoding='utf-8').read()
ai_src = open(os.path.join(SRC, 'js/ai.js'), encoding='utf-8').read()
store_src = open(os.path.join(SRC, 'js/store.js'), encoding='utf-8').read()
pkg = json.load(open(os.path.join(SRC, 'package.json'), encoding='utf-8'))

z2 = ("1.28.91" in idx and "1.28.90" not in idx and "1.28.90" not in appmin and "VERSION = '1.28.91'" in dsw
      and "VERSION = '1.28.91'" in ssw and str(pkg.get('version', '')).endswith('1.28.91') and "APP_VER = '1.28.91'" in main_src)
check('Z2 버전 1.28.91 — dist index/sw · 소스 sw/main APP_VER · package.json · 1.28.90 잔존 0', z2,
      {'idx': '1.28.91' in idx, 'app90': appmin.count('1.28.90'), 'dsw': "1.28.91" in dsw, 'ssw': "1.28.91" in ssw, 'pkg': pkg.get('version')})

# 보스 정의(소스 config) — 완전 오리지널 이름 · 실존 선수 이름 0
boss_names = ['네트 마스터', '철벽 리시버', '스매시 헌터', '코트 지배자', '전설 챔피언']
z3ok = all(("name: '" + n + "'") in cfg_src for n in boss_names) and 'export const BOSSES' in cfg_src and 'export function bossOfSlot' in cfg_src
bad_names = ['김원호', '안세영', '서승재', '이용대', '손완호', '정재성', '안세영', '김소영', '공희용', '백하나', '이소희']
in_code = [n for n in bad_names if n in appmin or n in cfg_src or n in main_src or n in ui_src]
check('Z3 보스 5종 정의(소스 config) — 오리지널 이름 5종 · 실존 선수 이름 0', z3ok and not in_code, {'names': boss_names, 'realNamesInCode': in_code})

# 보상 구조
z4ok = ("reward: { keys: 1, chest: null, title: { id: 'badge_promo'" in cfg_src and "reward: { keys: 1, chest: 'rare'" in cfg_src
        and "reward: { keys: 2, chest: 'epic'" in cfg_src and "reward: { keys: 3, chest: 'legend', title: { id: 'title_court_ruler'" in cfg_src
        and "reward: { keys: 3, chest: 'legend', title: { id: 'title_legend_gold', name: '전설 챔피언', icon: '🏆', gold: true" in cfg_src
        and 'export const BOSS_LOSS_DROP = 8' in cfg_src and 'export const BOSS_FINAL_MIN = 1800' in cfg_src)
check('Z4 보스 보상 정의 — 🔑(1/1/2/3/3) · 상자(–/레어/에픽/레전드/레전드) · 칭호(승급 배지/–/–/코트 지배자/황금 전설 챔피언) · 패배 -8 · 최종 관문 1800', z4ok)

# 캔버스 재페인트 레지스트리(검은 코트 근본 수정)
z5ok = (os.path.exists(os.path.join(SRC, 'js/canvasreg.js')) and 'registerCanvasRepaint' in open(os.path.join(SRC, 'js/canvasreg.js'), encoding='utf-8').read()
        and 'repaintCanvasTextures' in main_src and 'repaintVrmCanvasTextures' in open(os.path.join(SRC, 'js/vrm-avatar.js'), encoding='utf-8').read()
        and 'canvasreg' in dsw + ssw or 'registerCanvasRepaint' in appmin)
creg = open(os.path.join(SRC, 'js/canvasreg.js'), encoding='utf-8').read()
z5ok = ('export function registerCanvasRepaint' in creg and 'export function repaintCanvasTextures' in creg and 'export function canvasRepaintState' in creg
        and 'repaintCanvasTextures' in main_src and "from './canvasreg.js" in main_src
        and 'repaintVrmCanvasTextures' in open(os.path.join(SRC, 'js/vrm-avatar.js'), encoding='utf-8').read()
        and 'drawScore(sbMe, sbAi)' in open(os.path.join(SRC, 'js/court.js'), encoding='utf-8').read()
        and os.path.getsize(os.path.join(DIR, 'js/app.min.js')) > 1000000)
check('Z5 검은 코트 근본 수정 — js/canvasreg.js 재페인트 레지스트리 · court/effects/shuttle/athlete 등록 · main 복구 시 repaintCanvasTextures + repaintVrmCanvasTextures', z5ok)

# fxCoinFly + 보스 인트로/결과 마크업 + CSS
z6ok = ('fxCoinFly(fromEl, amount, opts)' in ui_src and 'fxCoinFly' in appmin and '.coin-fly' in dcss and '.cf-coin' in dcss
        and 'id="boss-intro"' in idx and 'BOSS 등장!' in idx and 'id="bi-name"' in idx and 'id="res-boss"' in idx
        and '.boss-intro' in dcss and '.bi-beam' in dcss and '.res-boss' in dcss and '.ch-boss-box' in dcss and 'ch-boss-box' in appmin)
check('Z6 fxCoinFly · 보스 인트로(#boss-intro "BOSS 등장!") · 결과 배너(#res-boss) · 도전 시트 보스 박스(.ch-boss-box) 마크업/CSS', z6ok)

# 호출 지점
z7ok = ('claimAttendanceTap' in ui_src and "kind: 'key', from: r.keysBefore, to: r.keys" in ui_src
        and "kind: 'key', from: (r.keys || 0) - (r.keysAdded || 0)" in ui_src
        and "this.fxCoinFly(fEl, dRef.coins" in ui_src and "ui.fxCoinFly(document.getElementById('th-combo')" in main_src
        and '_chestCoinArc' in ui_src)
check('Z7 fxCoinFly 호출 지점 — 출석 수령 · 전술 미션 수령 · 시합 승리/보스 클리어 결과 · 훈련장 콤보 골드 (+ 기존 상자 개봉 아크 유지)', z7ok)

# 튜토리얼 4단계 문구
z8ok = ('이동·서브·리시브·스매시 4단계' in idx and '>4단계<' in idx and '9단계' not in idx and '9단계' not in main_src and '9단계' not in cfg_src and '9단계' not in appmin)
check('Z8 설정 "튜토리얼 다시 하기" 문구 4단계 — "이동·서브·리시브·스매시 4단계" · "9단계" 잔존 0', z8ok)

# 스윙 싱크(스티어링 ⑤) 정적
z9ok = ("hitP = (type === 'drive')" in ath_src and "st.p = p" in ath_src and "st.t <= st.impactAt ? hp * (st.t / st.impactAt)" in ath_src
        and "impactAt: this.hitAt || 0.17" in ai_src and "impactAt: 0.14" in ai_src
        and "impactAt: hitAt" in main_src and "const hitAt = Math.max(0.05, contact.t);" in main_src and "swingProbe:" in main_src)
check('Z9 스윙-타격 동기화 소스 — athlete hitP·impactAt 구간 매핑(poseP) · ai.js impactAt(0.17/0.14) · main.js contact.t→impactAt·hitAt', z9ok)

# 상점 가독성 정적
z10ok = ('grid-template-columns: repeat(2, minmax(0, 1fr))' in scss and '#keychest .kcd-cell .kcd-name { font-size: 14px' in scss
         and '#keychest .kcc-shop .kcs-name { font-size: 13.5px' in scss and '#keychest .kcc-shop .kcs-art { width: 74px; height: 66px' in scss
         and 'max-width: 360px' in scss and 'repeat(2,minmax(0,1fr))' in dcss.replace(' ', '') and '.kcd-name{font-size:14px' in dcss.replace(' ', ''))
check('Z10 상점 가독성 CSS — 오늘의 상점 2열×3줄 · 이름 14px · 상위 상자 이름 13.5px/이미지 74×66(×1.37) · 360px 축소 규칙', z10ok)

# ============================================================
# 컨텍스트 A — 390×844 · dsf=3 · onboard=0
# ============================================================
with sync_playwright() as p:
    br = P.launch(p)
    errsA = []
    ctxA, pg = new_page(br, 390, 844, BASE + '&onboard=0', errsA, dsf=3, init=GL_INIT)
    pg.wait_for_timeout(1700)

    try:
        # ---------- A. 클린 인게임 (검은 코트 0) ----------
        pg.evaluate("""() => { const S = window.__SR; S.adaptive.pause(); S.gfx.set('sharp'); S.adaptive.pause(); S.setTrophy(120); S.setUnlockedLeague(0); S.start({ view: '3p' }); for (let i = 0; i < 55; i++) { S.tick(1 / 60); } S.render(); }""")
        pg.wait_for_timeout(500)
        for _ in range(20):
            if not pg.evaluate("() => !!window.__SR.gl.state().glLost"):
                break
            pg.wait_for_timeout(250)
        for _ in range(30):
            if pg.evaluate("() => { const r = window.__SR.rivalVrm(); return !!(r && r.attached); }"):
                break
            pg.wait_for_timeout(250)
        pg.evaluate("() => { const S = window.__SR; for (let i = 0; i < 12; i++) S.tick(1 / 60); S.render(); }")
        pg.wait_for_timeout(280)
        clean_td = pg.evaluate("""() => { const S = window.__SR; try { S.render(); } catch (e) {} const td = S.texDiag(); const pxInfo = (px) => (px && px.length === 4) ? { m: Math.round((px[0] + px[1] + px[2]) / 3), a: px[3] } : null; const list = ((td.court && td.court.list) || []).map((x) => ({ n: x.name, px: pxInfo(x.px) })); return { gl: S.gl.state().glLost, list, recolor: td.recolor || null, attach: !!(S.rivalVrm() && S.rivalVrm().attached) }; }""")
        cap(pg, os.path.join(OUT, 'v12891-ingame-clean-390.png'))
        st_c, im_c, Wc, Hc = pix_stats(os.path.join(OUT, 'v12891-ingame-clean-390.png'))
        zero_tex = [x['n'] for x in clean_td['list'] if x['px'] and x['px']['a'] >= 8 and x['px']['m'] < 12]
        rc_c = clean_td.get('recolor') or {}
        check('A1 클린 인게임 390×844 — 매트 luma %.0f(green %.0f%%) · 하늘 %.0f · 관중석 %.0f · 하린 의상 재채색 캔버스 %d개(빈 캔버스 %d) · 검은 코트 텍스처 %d개' % (
            st_c['mat']['luma'], st_c['mat']['green'] * 100, st_c['sky']['luma'], st_c['stands']['luma'], rc_c.get('total', 0), rc_c.get('blank', 0), len(zero_tex)),
            pix_ok(st_c) and len(zero_tex) == 0 and clean_td['gl'] is False and rc_c.get('total', 0) >= 1 and rc_c.get('blank', 0) == 0 and clean_td.get('attach') is True,
            {'px': st_c, 'zeroTex': zero_tex, 'recolor': rc_c})

        # ---------- B. webglcontextlost → restored 후에도 100% 정상 색 ----------
        pg.evaluate("""() => { const c = document.getElementById('scene'); const gl = c.getContext('webgl2') || c.getContext('webgl'); const ext = gl.getExtension('WEBGL_lose_context'); window.__loseExt = ext; ext.loseContext(); }""")
        pg.wait_for_timeout(700)
        lost = pg.evaluate("() => ({ gl: window.__glState(), st: window.__SR.gl.state() })")
        pg.evaluate("() => { try { window.__loseExt.restoreContext(); } catch (e) {} }")
        pg.wait_for_timeout(1800)
        pg.evaluate("""() => { const S = window.__SR; S.G.pause = false; for (let i = 0; i < 6; i++) S.tick(1 / 60); S.render(); }""")
        pg.wait_for_timeout(400)
        pg.evaluate("""() => { const S = window.__SR; S.G.pause = false; S.render(); }""")
        pg.wait_for_timeout(120)
        for _ in range(20):
            if pg.evaluate("() => { const r = window.__SR.rivalVrm(); return !!(r && r.attached); }"):
                break
            pg.wait_for_timeout(200)
        pg.evaluate("() => { const S = window.__SR; S.G.pause = false; for (let i = 0; i < 10; i++) S.tick(1 / 60); S.render(); }")
        pg.wait_for_timeout(280)
        rst = pg.evaluate("""() => { const S = window.__SR; const st = S.gl.state(); const td = S.texDiag(); const pxInfo = (px) => (px && px.length === 4) ? { m: Math.round((px[0] + px[1] + px[2]) / 3), a: px[3] } : null; const list = ((td.court && td.court.list) || []).map((x) => ({ n: x.name, px: pxInfo(x.px) })); let rk = null; try { S.tick(1 / 60); S.render(); rk = true; } catch (e) { rk = false; } return { st, list, recolor: td.recolor || null, gl: window.__glState(), rk, repaint: st.repaint || null }; }""")
        cap(pg, os.path.join(SCR, 'v12891-ingame-restored-390.png'))
        st_r, im_r, Wr, Hr = pix_stats(os.path.join(SCR, 'v12891-ingame-restored-390.png'))
        zero_tex_r = [x['n'] for x in rst['list'] if x['px'] and x['px']['a'] >= 8 and x['px']['m'] < 12]
        rc_r = rst.get('recolor') or {}
        rep_ok = (rst['st'].get('repaintN') or 0) > 0 and ((rst['st'].get('repaint') or {}).get('lastN') or 0) > 0 and ((rst['st'].get('repaint') or {}).get('calls') or 0) >= 1
        check('B1 webglcontextlost→restored 후 인게임 — 매트 luma %.0f(green %.0f%%) · 하늘 %.0f · 관중석 %.0f · 하린 의상 재채색 빈 캔버스 %d/%d · 복구 렌더 %s · 재페인트 %s' % (
            st_r['mat']['luma'], st_r['mat']['green'] * 100, st_r['sky']['luma'], st_r['stands']['luma'], rc_r.get('blank', -1), rc_r.get('total', 0), rst['rk'], json.dumps(rst['st'].get('repaint')),
            ),
            lost['st']['glLost'] is True and rst['st']['glLost'] is False and rst['rk'] is True and pix_ok(st_r) and len(zero_tex_r) == 0 and rep_ok and rc_r.get('total', 0) >= 1 and rc_r.get('blank', 0) == 0,
            {'px': st_r, 'repaint': rst['st'].get('repaint'), 'repaintN': rst['st'].get('repaintN'), 'zeroTex': zero_tex_r, 'recolor': rc_r})
    except Exception:
        traceback.print_exc()
        check('A/B 인게임 검은 코트 검증 예외', False, traceback.format_exc()[-400:])

    # 깨끗한 재부팅(다음 섹션용)
    pg.reload(wait_until='commit')
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    pg.wait_for_timeout(1500)

    try:
        # ---------- C. 설정 튜토리얼 다시 하기 문구 ----------
        pg.evaluate("() => window.__SR.ui.openSetup()")
        pg.wait_for_timeout(300)
        tgl = pg.evaluate("""() => { const btn = document.getElementById('setup-tutorial'); const sub = btn ? btn.querySelector('.tgl-sub') : null; let lc = ''; const lbls = [...document.querySelectorAll('#benefit .lc-lbl')]; for (const l of lbls) { if (l.textContent.trim() === '튜토리얼') { const em = l.parentElement.querySelector('.lc-sub'); lc = em ? em.textContent.trim() : ''; } } return { sub: sub ? sub.textContent.trim() : '', lc, has9: document.getElementById('setup').innerText.includes('9단계'), btn: btn ? btn.innerText.replace(/\\s+/g, ' ').trim() : '' }; }""")
        pg.evaluate("() => window.__SR.ui.closeSetup()")
        check('C1 설정 › 튜토리얼 다시 하기 부제 = "%s" · 9단계 없음' % tgl['sub'], tgl['sub'] == '이동·서브·리시브·스매시 4단계' and tgl['lc'] == '4단계' and tgl['has9'] is False, tgl)
    except Exception:
        traceback.print_exc()
        check('C 설정 문구 예외', False, traceback.format_exc()[-300:])

    try:
        # ---------- D. fxCoinFly — 출석 수령(🔑 key) · 훈련장 콤보(🪙 coin) · 시합 승리(🪙 coin) ----------
        # D1 출석 수령
        pg.evaluate("""() => { const S = window.__SR; S.save.attendance = { last: '', days: 5, claimed: [] }; S.save.keys = 0; S.ui.openBenefit(); }""")
        pg.wait_for_timeout(500)
        att_btn = pg.evaluate("() => { const b = document.querySelector('#benefit [data-att-claim]'); if (!b) return null; const r = b.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, txt: b.innerText.replace(/\\s+/g, ' ').trim() }; }")
        pg.evaluate("() => { const b = document.querySelector('#benefit [data-att-claim]'); if (b) b.click(); }")
        pg.wait_for_timeout(120)
        cf_a = pg.evaluate("() => ({ cf: window.__SR.ui.coinFlyState(), alive: document.querySelectorAll('#coin-fly .cf-coin').length, keys: window.__SR.save.keys, kindCls: [...document.querySelectorAll('#coin-fly .cf-coin')].map((e) => e.className) })")
        pg.wait_for_timeout(1100)
        cf_a2 = pg.evaluate("() => ({ cf: window.__SR.ui.coinFlyState(), alive: document.querySelectorAll('#coin-fly .cf-coin').length })")
        pg.click('#benefit-close') if pg.evaluate("() => !!document.getElementById('benefit-close')") else pg.evaluate("() => window.__SR.ui.closeBenefit && window.__SR.ui.closeBenefit()")
        check('D1 출석 수령 → fxCoinFly 발동(kind %s · 금화 %d개 · alive %d) → 도착 후 정리(alive %d) · 완료 %d회 · keys %d' % (cf_a['cf']['kind'], cf_a['cf']['lastN'], cf_a['alive'], cf_a2['alive'], cf_a2['cf']['done'], cf_a['keys']),
              att_btn is not None and cf_a['cf']['kind'] == 'key' and cf_a['cf']['lastN'] >= 2 and cf_a['alive'] >= 2 and all('key' in c for c in cf_a['kindCls']) and cf_a2['alive'] == 0 and cf_a2['cf']['done'] >= 1 and cf_a['keys'] == 2,
              {'btn': att_btn, 'a': cf_a, 'a2': cf_a2})

        # D2 훈련장 콤보 골드
        pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.save.coins = 3000; S.adaptive.pause(); S.ui.showPane('play'); S.feeder.start('drop'); for (let i = 0; i < 4; i++) S.tick(1 / 60); }""")
        pg.wait_for_timeout(450)
        fl = pg.evaluate("""() => { const S = window.__SR; const c0 = S.ui.coinFlyState(); S.feeder.hit('perfect'); S.feeder.hit('good'); const st = S.feeder.state(); return { cf: S.ui.coinFlyState(), alive: document.querySelectorAll('#coin-fly .cf-coin').length, coin: st.coin, thCoin: document.getElementById('th-coin').textContent, hudVis: !document.getElementById('train-hud').classList.contains('hidden'), before: c0.done, hits: st.success }; }""")
        for _ in range(30):
            okw = pg.evaluate("() => { const S = window.__SR; const st = S.feeder.state(); const cf = S.ui.coinFlyState(); return cf.done >= 2 && document.querySelectorAll('#coin-fly .cf-coin').length === 0 && document.getElementById('th-coin').textContent === '+' + st.coin; }")
            if okw:
                break
            pg.wait_for_timeout(200)
        fl2 = pg.evaluate("""() => { const S = window.__SR; const st = S.feeder.state(); return { cf: S.ui.coinFlyState(), alive: document.querySelectorAll('#coin-fly .cf-coin').length, thCoin: document.getElementById('th-coin').textContent, coin: st.coin }; }""")
        pg.evaluate("() => { try { window.__SR.feeder.end(); } catch (e) {} window.__SR.ui.hideResult && window.__SR.ui.hideResult(); window.__SR.toMenu(); }")
        pg.wait_for_timeout(300)
        check('D2 훈련장 콤보 골드 → fxCoinFly(kind %s · lastN %d · alive %d) · 카운트업 결과 #th-coin "%s" == +%d · 정리 후 alive %d' % (fl['cf']['kind'], fl['cf']['lastN'], fl['alive'], fl2['thCoin'], fl2['coin'], fl2['alive']),
              fl['hudVis'] and fl['cf']['kind'] == 'coin' and fl['cf']['lastN'] >= 5 and fl['alive'] >= 5 and fl2['thCoin'] == '+' + str(fl2['coin']) and fl2['coin'] >= 3 and fl2['cf']['done'] > fl['before'] and fl2['alive'] == 0,
              {'a': fl, 'b': fl2})

        # D3 시합 승리 → 결과 화면 골드 비행 + 카운트업 (+ 캡처)
        pg.evaluate("""() => { const S = window.__SR; S.toMenu(); try { S.ui.showFeederEnd(false); S.ui.showTrainEnd(false); S.ui.showTrainHud(false); } catch (e) {} S.adaptive.pause(); S.gfx.set('sharp'); S.adaptive.pause(); S.setTrophy(120); S.setUnlockedLeague(0); S.ui.hideResult(); S.start({ view: '3p' }); for (let i = 0; i < 6; i++) S.tick(1 / 60); S.score(10, 5); S.award('me', 'IN'); for (let i = 0; i < 110; i++) S.tick(1 / 60); if (document.getElementById('result').classList.contains('hidden')) { S.award('me', 'IN'); for (let i = 0; i < 110; i++) S.tick(1 / 60); } try { S.ui.hideLevelUp(); } catch (e) {} }""")
        for _ in range(20):
            al = pg.evaluate("() => document.querySelectorAll('#coin-fly .cf-coin').length")
            if al > 0:
                break
            pg.wait_for_timeout(60)
        cfm = pg.evaluate("""() => { const S = window.__SR; return { cf: S.ui.coinFlyState(), alive: document.querySelectorAll('#coin-fly .cf-coin').length, resXp: document.getElementById('res-xp').textContent, resHidden: document.getElementById('result').classList.contains('hidden'), coins: S.G.coinsEarned || 0 }; }""")
        # SwiftShader 캡처가 느려 비행이 끝나 버리므로: 캡처용으로 골드 비행을 한 번 더 띄우고, 같은 JS 안에서 애니메이션을 200ms 시점에 고정(+제거 타이머 무력화)한 뒤 촬영
        pg.evaluate("""() => { const S = window.__SR; const amt = Math.max(20, (S.G.coinsEarned || 25)); const cup = document.getElementById('res-cup') || document.getElementById('res-chest'); const tile = document.getElementById('res-xp'); window.__cfOrigRemove = Element.prototype.remove; Element.prototype.remove = function () { if (this && this.classList && this.classList.contains('cf-coin')) return; return window.__cfOrigRemove.apply(this, arguments); }; document.getElementById('res-xp').textContent = '+0'; S.ui.fxCoinFly(cup, amt, { target: tile, fmt: 'plus', from: 0, to: amt }); const cs = [...document.querySelectorAll('#coin-fly .cf-coin')]; cs.forEach((e) => { try { const an = e.getAnimations()[0]; if (an) { const tm = an.effect.getTiming(); an.currentTime = (tm.delay || 0) + Math.min(260, tm.duration * 0.42); an.pause(); } } catch (err) {} }); }""")
        pg.wait_for_timeout(50)
        cap(pg, os.path.join(OUT, 'v12891-coinfly-390.png'))
        pg.evaluate("() => { if (window.__cfOrigRemove) { Element.prototype.remove = window.__cfOrigRemove; } const l = document.getElementById('coin-fly'); if (l) l.innerHTML = ''; }""")
        pg.wait_for_timeout(1000)
        cfm2 = pg.evaluate("""() => { const S = window.__SR; return { cf: S.ui.coinFlyState(), alive: document.querySelectorAll('#coin-fly .cf-coin').length, resXp: document.getElementById('res-xp').textContent, coins: S.save.coins }; }""")
        pg.evaluate("() => { window.__SR.ui.hideResult(); window.__SR.toMenu(); }")
        pg.wait_for_timeout(250)
        check('D3 시합 승리 → 결과 화면 금화 비행(kind %s · lastN %d · alive %d) → 카운트업 #res-xp "%s" · 정리 후 alive %d' % (cfm['cf']['kind'], cfm['cf']['lastN'], cfm['alive'], cfm2['resXp'], cfm2['alive']),
              cfm['resHidden'] is False and cfm['cf']['kind'] == 'coin' and cfm['cf']['lastN'] >= 5 and cfm['alive'] >= 5 and cfm2['resXp'].startswith('+') and int(cfm2['resXp'].replace('+', '').replace(',', '')) > 0 and cfm2['alive'] == 0,
              {'a': cfm, 'b': cfm2})
    except Exception:
        traceback.print_exc()
        check('D fxCoinFly 검증 예외', False, traceback.format_exc()[-300:])

    try:
        # ---------- E. 스윙-타격 동기화 (내 선수 4구질 + AI athlete) ----------
        sw = pg.evaluate("""() => {
          const S = window.__SR, G = S.G, P2 = S.P;
          S.toMenu(); S.adaptive.pause(); S.setTrophy(120); S.setUnlockedLeague(0); S.start({ view: '3p' }); for (let i = 0; i < 6; i++) S.tick(1 / 60);
          const out = {}; const diag = [];
          for (const type of ['smash', 'clear', 'drop', 'drive']) {
            let got = null;
            for (let att = 0; att < 3 && !got; att++) {
              G.phase = 'rally'; G.match.server = 'me'; G.serveTaken = true; S.ui.showServe(false);
              P2.pending = null; P2.swingCool = 0; P2.swingBuf = null;
              S.ui.hideResult();
              G.sh.x = P2.x + 0.12; G.sh.y = 1.85 - att * 0.12; G.sh.z = P2.z + 0.70 + att * 0.12;
              G.sh.vx = 0; G.sh.vy = -0.8; G.sh.vz = 0.5; G.sh.landed = false; G.sh.caught = false; G.sh.serveHold = false; G.sh.serve = false;
              const hits0 = G.matchStats.hits;
              const preD = { type, att, phase: G.phase, pause: G.pause, server: G.match && G.match.server, used: P2.pending ? 1 : 0, cool: +P2.swingCool.toFixed(2), buf: !!P2.swingBuf, trail: G.tutorial ? 1 : 0 };
              S.swing({ type, aim: 0, power: 0.9 });
              if (att === 0) diag.push(Object.assign(preD, { pend: P2.pending ? +(P2.pending.at - G.now).toFixed(3) : null, sw: !!(S.swingSync().me), miss: G.matchStats.miss }));
              const frames = [];
              let hitFrame = -1;
              for (let i = 0; i < 40; i++) {
                S.tick(1 / 60); S.render();
                const pb = S.swingProbe();
                const lin = (pb.me.swing && pb.me.swing.dur) ? pb.me.swing.t / pb.me.swing.dur : null;
                frames.push({ i, t: pb.me.swing ? pb.me.swing.t : null, poseP: pb.me.swing ? pb.me.swing.poseP : null, hitP: pb.me.swing ? pb.me.swing.hitP : null, impactAt: pb.me.swing ? pb.me.swing.impactAt : null, lin, dist: pb.me.dist, hits: pb.hits });
                if (hitFrame < 0 && pb.hits > hits0) { hitFrame = i; }
                if (hitFrame >= 0 && i >= hitFrame + 1) break;
              }
              if (hitFrame >= 0) {
                const f = frames[hitFrame], fp = frames[Math.max(0, hitFrame - 1)], fn = frames[hitFrame + 1] || null;
                const minDist = Math.min(...frames.slice(0, hitFrame + 1).map((x) => x.dist == null ? 9 : x.dist));
                /* 타격 프레임 또는 바로 다음 프레임(±16.7ms 1프레임)의 포즈가 임팩트(hitP)에 닿으면 합격 */
                const nearHit = (f.poseP != null && f.hitP != null && Math.abs(f.poseP - f.hitP) <= 0.10) || (fn && fn.poseP != null && Math.abs(fn.poseP - f.hitP) <= 0.10);
                got = { type, hitFrame, poseP: f.poseP, nextPoseP: fn ? fn.poseP : null, hitP: f.hitP, impactAt: f.impactAt, t: f.t, lin: f.lin, prevPoseP: fp.poseP, distAtHit: f.dist, minDist, ok: f.hitP != null && nearHit && f.lin != null && Math.abs(f.lin - f.hitP) >= 0.12 && minDist < 2.2 };
              }
            }
            out[type] = got;
          }
          return { out, diag };
        }""")
        sw_diag = sw.get('diag', [])
        sw = sw.get('out', {})
        ok_sw = all(sw.get(t) and sw[t]['ok'] for t in ['smash', 'clear', 'drop', 'drive'])
        vals = [x for t in ['smash', 'clear', 'drop', 'drive'] for x in ((sw.get(t) or {}).get('poseP'), (sw.get(t) or {}).get('hitP'))][0:8]
        check('E1 내 선수 스윙-타격 동기화 4구질 — 타격 프레임 poseP == hitP (smash %s/%s · clear %s/%s · drop %s/%s · drive %s/%s)' % tuple(vals),
            ok_sw, {'diag': sw_diag, 'out': {k: (v and {kk: v[kk] for kk in ('hitFrame', 't', 'poseP', 'nextPoseP', 'hitP', 'lin', 'impactAt', 'minDist')}) for k, v in sw.items()}})

        aiv = pg.evaluate("""() => {
          const S = window.__SR; const A = S.opponent.athlete; const out = {};
          for (const [type, ia] of [['clear', 0.17], ['smash', 0.12], ['drop', 0.15]]) {
            A.swing(type, { impactAt: ia });
            const hp = A.swingState.hitP;
            let rem = ia;
            while (rem > 1e-6) { const d = Math.min(0.05, rem); A.update(d); rem -= d; }
            out[type] = { impactAt: ia, hitP: hp, p: +A.swingState.p.toFixed(3), t: +A.swingState.t.toFixed(3), dur: A.swingState.dur, lin: +(ia / A.swingState.dur).toFixed(3), ok: Math.abs(A.swingState.p - hp) < 0.02 };
            A.swingState = null;
          }
          S.toMenu();
          return out;
        }""")
        check('E2 AI 스윙 싱크 — impactAt(0.17/0.12/0.15)s 시점 poseP == hitP (선형 매핑이면 0.37/0.24/0.33)', all(v['ok'] for v in aiv.values()) and abs(aiv['clear']['lin'] - 0.37) < 0.02, aiv)
    except Exception:
        traceback.print_exc()
        check('E 스윙 싱크 검증 예외', False, traceback.format_exc()[-300:])

    try:
        # ---------- F. 상점 가독성 (390) + 캡처 ----------
        pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.save.keys = 6; S.save.coins = 3000; S.ui.refreshMenu(); S.ui.openKeyChest(); }""")
        pg.wait_for_timeout(900)
        cap(pg, os.path.join(OUT, 'v12891-shop-readable-390.png'))
        sh = pg.evaluate("""() => {
          const cs = (sel) => { const e = document.querySelector(sel); if (!e) return null; const c = getComputedStyle(e); const r = e.getBoundingClientRect(); return { fs: parseFloat(c.fontSize), fw: c.fontWeight, col: c.color, w: Math.round(r.width), h: Math.round(r.height), l: Math.round(r.left), r: Math.round(r.right), t: Math.round(r.top), b: Math.round(r.bottom) }; };
          const grid = document.querySelector('#kc-daily-grid'); const cols = grid ? getComputedStyle(grid).gridTemplateColumns.split(' ').length : 0;
          const cells = [...document.querySelectorAll('#kc-daily-grid .kcd-cell')];
          const card = document.querySelector('#keychest .kc-card'); const cr = card.getBoundingClientRect();
          const overflowCells = cells.filter((c) => c.scrollWidth > c.clientWidth + 1).length;
          const shops = [...document.querySelectorAll('#kc-shop-chests .kcc-shop')];
          const overflowShop = shops.filter((c) => [...c.querySelectorAll('.kcs-name,.kcs-meta,.kcs-buy,.kcs-have,.kcs-grade')].some((e) => e.scrollWidth > e.clientWidth + 1 || e.getBoundingClientRect().right > c.getBoundingClientRect().right + 1 || e.getBoundingClientRect().left < c.getBoundingClientRect().left - 1)).length;
          const btn = cs('#kc-guide-btn');
          return {
            cols, nCells: cells.length, cellW: cells.length ? Math.round(cells[0].getBoundingClientRect().width) : 0, overflowCells, overflowShop,
            cardSW: card.scrollWidth, cardCW: card.clientWidth,
            kcdName: cs('#kc-daily-grid .kcd-cell .kcd-name'), kcdGrade: cs('#kc-daily-grid .kcd-cell .kcd-grade'), kcdPrice: cs('#kc-daily-grid .kcd-cell .kcd-price'),
            kcsName: cs('#kc-shop-chests .kcs-name'), kcsMeta: cs('#kc-shop-chests .kcs-meta'), kcsBuy: cs('#kc-shop-chests .kcs-buy'), kcsArt: cs('#kc-shop-chests .kcs-art'),
            guide: btn, odds: cs('#kc-odds-btn'), cd: cs('#kcd-daily-cd') || cs('#kc-daily-cd'), walletB: cs('#kc-wallet b') || cs('.kc-w b'),
            guideFits: btn ? (btn.r <= cr.right - 4) : false,
            kcdNameBox: (() => { const e = document.querySelector('#kc-daily-grid .kcd-cell .kcd-name'); if (!e) return null; const r = e.getBoundingClientRect(); const c = e.closest('.kcd-cell').getBoundingClientRect(); return { l: Math.round(r.left), t: Math.round(r.top), r: Math.round(r.right), b: Math.round(r.bottom), cl: Math.round(c.left), ct: Math.round(c.top), cr: Math.round(c.right), cb: Math.round(c.bottom) }; })(),
            kcsNameBox: (() => { const e = document.querySelector('#kc-shop-chests .kcs-name'); if (!e) return null; const r = e.getBoundingClientRect(); return { l: Math.round(r.left), t: Math.round(r.top), r: Math.round(r.right), b: Math.round(r.bottom) }; })(),
            kcdPriceBox: (() => { const e = document.querySelector('#kc-daily-grid .kcd-cell .kcd-price'); if (!e) return null; const r = e.getBoundingClientRect(); return { l: Math.round(r.left), t: Math.round(r.top), r: Math.round(r.right), b: Math.round(r.bottom) }; })(),
          };
        }""")
        # 픽셀 대비: 글자 영역에서 상위 밝기(글씨) vs 중앙값(배경)
        def text_contrast(im, W, H, box):
            if not box:
                return None
            sx, sy = W / 390.0, H / 844.0
            reg = im[int(box['t'] * sy):int(box['b'] * sy), int(box['l'] * sx):int(box['r'] * sx)]
            if reg.size == 0:
                return None
            lum = 0.2126 * reg[:, :, 0] + 0.7152 * reg[:, :, 1] + 0.0722 * reg[:, :, 2]
            flat = np.sort(lum.reshape(-1))
            bg = float(np.median(flat))
            hi = float(np.percentile(flat, 96))
            lo = float(np.percentile(flat, 4))
            return round(max(hi - bg, bg - lo), 1)
        im_s = np.asarray(Image.open(os.path.join(OUT, 'v12891-shop-readable-390.png')).convert('RGB')).astype(np.float32)
        Hs, Ws, _ = im_s.shape
        con_name = text_contrast(im_s, Ws, Hs, sh['kcdNameBox'])
        con_price = text_contrast(im_s, Ws, Hs, sh['kcdPriceBox'])
        con_kcs = text_contrast(im_s, Ws, Hs, sh['kcsNameBox'])
        ok_sh = (sh['cols'] == 2 and sh['nCells'] == 6 and sh['cellW'] >= 150 and sh['overflowCells'] == 0 and sh['overflowShop'] == 0 and sh['cardSW'] <= sh['cardCW'] + 1
                 and sh['kcdName']['fs'] >= 13.5 and int(sh['kcdName']['fw']) >= 700 and sh['kcdGrade']['fs'] >= 11 and sh['kcdPrice']['fs'] >= 13.5 and int(sh['kcdPrice']['fw']) >= 800
                 and sh['kcsName']['fs'] >= 13 and sh['kcsMeta']['fs'] >= 10.5 and sh['kcsBuy']['fs'] >= 12 and sh['kcsArt']['w'] >= 68
                 and sh['guide']['fs'] >= 12 and sh['odds']['fs'] >= 11.5 and sh['cd']['fs'] >= 11 and sh['guideFits']
                 and (con_name or 0) >= 60 and (con_kcs or 0) >= 60 and (con_price or 0) >= 50)
        check('F1 상점 390×844 가독성 — 오늘의 상점 %d열×%d칸(칸폭 %dpx) · 이름 %.1fpx/%s · 종류 %.1fpx · 가격 %.1fpx/%s · 상자 이름 %.1fpx · 확률 %.1fpx · 🔑 %.1fpx · 상자그림 %dpx · 넘침 %d/%d · 글씨 대비(이름 %.0f·가격 %.0f·상자 %.0f)' % (
            sh['cols'], sh['nCells'], sh['cellW'], sh['kcdName']['fs'], sh['kcdName']['fw'], sh['kcdGrade']['fs'], sh['kcdPrice']['fs'], sh['kcdPrice']['fw'], sh['kcsName']['fs'], sh['kcsMeta']['fs'], sh['kcsBuy']['fs'], sh['kcsArt']['w'], sh['overflowCells'], sh['overflowShop'], con_name or 0, con_price or 0, con_kcs or 0),
            ok_sh, {k: sh[k] for k in ('cols', 'nCells', 'cellW', 'overflowCells', 'overflowShop', 'cardSW', 'cardCW', 'guideFits')} | {'fs': {'name': sh['kcdName']['fs'], 'grade': sh['kcdGrade']['fs'], 'price': sh['kcdPrice']['fs'], 'kcsName': sh['kcsName']['fs'], 'kcsMeta': sh['kcsMeta']['fs'], 'kcsBuy': sh['kcsBuy']['fs'], 'guide': sh['guide']['fs'], 'odds': sh['odds']['fs'], 'cd': sh['cd']['fs']}, 'con': [con_name, con_price, con_kcs]})
        pg.evaluate("() => window.__SR.ui.closeKeyChest()")
    except Exception:
        traceback.print_exc()
        check('F 상점 검증 예외', False, traceback.format_exc()[-300:])

    try:
        # ---------- G. 조 승급 보스전 5종 ----------
        defs = pg.evaluate("() => window.__SR.boss.defs()")
        dlist = [d['diff'] for d in defs]
        mono = (all(dlist[i]['aiSpeed'] < dlist[i + 1]['aiSpeed'] for i in range(4)) and all(dlist[i]['reaction'] > dlist[i + 1]['reaction'] for i in range(4))
                and all(dlist[i]['aimErr'] > dlist[i + 1]['aimErr'] for i in range(4)))
        no_cheat = all(d['staminaDrain'] > 0 and d['stamina'] <= 1.3 and d['aiSpeed'] <= 5.35 and d['reaction'] >= 0.11 and d['reach'] <= 1.88 and d['tempo'] == 1.0 for d in dlist)
        has_cheat_fields = any(k in d for d in dlist for k in ('teleport', 'infStamina', 'infiniteStamina', 'cheat'))
        names = [d['name'] for d in defs]
        check('G1 보스 5종 정의·난이도 곡선 — 이름 %s · aiSpeed %s · reaction %s · aimErr %s · 스태미나 소모 %.2f~%.2f(전부 >0) · 치트 필드 0' % (
            names, [d['aiSpeed'] for d in dlist], [d['reaction'] for d in dlist], [d['aimErr'] for d in dlist], min(d['staminaDrain'] for d in dlist), max(d['staminaDrain'] for d in dlist)),
            names == boss_names and [d['slot'] for d in defs] == [0, 1, 2, 3, 4] and mono and no_cheat and not has_cheat_fields
            and [d['reward']['keys'] for d in defs] == [1, 1, 2, 3, 3] and [d['reward'].get('chest') for d in defs] == [None, 'rare', 'epic', 'legend', 'legend']
            and [bool(d['reward'].get('title')) for d in defs] == [True, False, False, True, True],
            {'names': names, 'aiSpeed': [d['aiSpeed'] for d in dlist], 'reaction': [d['reaction'] for d in dlist], 'staminaDrain': [d['staminaDrain'] for d in dlist]})

        def kill_boss(win=True):
            pg.evaluate("() => { const S = window.__SR; for (let i = 0; i < 3; i++) S.tick(1 / 60); S.boss.skipIntro(); S.tick(1 / 60); }")
            if win:
                pg.evaluate("""() => { const S = window.__SR; S.score(10, 5); S.award('me', 'IN'); for (let i = 0; i < 130; i++) S.tick(1 / 60); if (document.getElementById('result').classList.contains('hidden')) { S.award('me', 'IN'); for (let i = 0; i < 130; i++) S.tick(1 / 60); } try { S.ui.hideLevelUp(); } catch (e) {} }""")
            else:
                pg.evaluate("""() => { const S = window.__SR; S.score(3, 10); S.award('ai', 'IN'); for (let i = 0; i < 130; i++) S.tick(1 / 60); if (document.getElementById('result').classList.contains('hidden')) { S.award('ai', 'IN'); for (let i = 0; i < 130; i++) S.tick(1 / 60); } try { S.ui.hideLevelUp(); } catch (e) {} }""")
            pg.wait_for_timeout(250)
            return pg.evaluate("""() => { const S = window.__SR; const b = S.boss.state(); const rb = document.getElementById('res-boss'); return { b: { cleared: b.cleared, slot: b.slot, ready: b.ready, final: b.final, retry: b.retry, titles: b.titles }, resBoss: rb ? rb.innerText.replace(/\\s+/g, ' ').trim() : '', resCls: rb ? rb.className : '', kicker: document.getElementById('res-kicker').textContent, title: document.getElementById('res-title').textContent, keys: S.save.keys, trophy: S.save.trophy, unlocked: S.save.unlockedLeague, chests: S.save.chests.slots.map((c) => c ? c.type : null), inbox: (S.save.chests.inbox || []).slice(), uname: document.getElementById('ai-name') ? null : null, resHidden: document.getElementById('result').classList.contains('hidden') }; }""")

        # G2 D→C 네트 마스터 (인트로 배너 캡처)
        pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.adaptive.pause(); S.setTrophy(300); S.setUnlockedLeague(0); S.save.keys = 0; S.ui.refreshMenu(); }""")
        pg.wait_for_timeout(250)
        g2a = pg.evaluate("""() => { const S = window.__SR; const b = S.boss.state(); return { ready: b.ready, slot: b.slot, name: b.def.name, main: document.getElementById('start-main').textContent, sub: document.getElementById('start-sub').textContent, banner: document.getElementById('promo-banner').innerText.replace(/\\s+/g, ' ').trim() }; }""")
        pg.evaluate("() => { window.__SR.boss.start(); }")
        pg.wait_for_timeout(380)
        g2b = pg.evaluate("""() => { const S = window.__SR; const b = S.boss.state(); const ui = S.ui.bossIntroState(); return { intro: b.intro, pause: b.pause, vis: ui.visible, text: ui.text, info: ui.info, rival: b.rival }; }""")
        # SwiftShader 캡처 지연으로 1.85초 인트로가 끝나 버리지 않도록: 오버레이를 다시 띄우고 CSS 애니메이션을 430ms 시점에 고정해 캡처
        pg.evaluate("""() => { const S = window.__SR; const st = S.boss.state(); if (st.def) S.ui.showBossIntro(st.def, st.slot | 0); S.G.pause = true; S.G.bossIntro = { boss: st.def, slot: st.slot | 0, final: !!st.final, t0: performance.now() + 60000 }; const ov = document.getElementById('boss-intro'); window.__biAnims = []; try { ov.getAnimations({ subtree: true }).forEach((a) => { try { a.currentTime = 430; a.pause(); window.__biAnims.push(a); } catch (e) {} }); } catch (e) {} }""")
        pg.wait_for_timeout(60)
        cap(pg, os.path.join(OUT, 'v12891-boss-intro-390.png'))
        print('BI-DIAG', json.dumps(pg.evaluate("""() => { const S = window.__SR; const ov = document.getElementById('boss-intro'); const core = ov.querySelector('.bi-core'); const nm = document.getElementById('bi-name'); const r = nm.getBoundingClientRect(); const cs = getComputedStyle(nm); return { cls: ov.className, vis: S.ui.bossIntroState().visible, text: S.ui.bossIntroState().text.slice(0, 30), name: nm.textContent, rect: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)], op: cs.opacity, col: cs.color, coreOp: getComputedStyle(core).opacity, anims: ov.getAnimations({ subtree: true }).map((a) => (a.animationName || '') + ':' + a.playState).join(',') }; }"""), ensure_ascii=False), flush=True)
        pg.evaluate("() => { const S = window.__SR; try { (window.__biAnims || []).forEach((a) => { try { a.cancel(); } catch (e) {} }); } catch (e) {} S.ui.showBossIntro(null); S.G.bossIntro = null; S.G.pause = false; S.boss.skipIntro(); S.tick(1 / 60); }")
        pg.wait_for_timeout(250)
        g2c = pg.evaluate("""() => { const S = window.__SR; const b = S.boss.state(); return { pause: b.pause, rival: b.rival, aiName: document.getElementById('ai-name').textContent, diff: document.getElementById('diff-label').textContent, diffCls: document.getElementById('diff-label').className, hud: !document.getElementById('hud').classList.contains('hidden'), aura: b.aura, introVis: S.ui.bossIntroState().visible }; }""")
        g2 = kill_boss(True)
        check('G2 D→C 보스 "네트 마스터" — 도전 버튼 "%s" → 인트로 배너(%s) · 아우라 %s · BOSS 태그 "%s" → 격파: %s + 🔑%d' % (g2a['main'][:22], g2b['text'][:34], json.dumps(g2c['aura']), g2c['diff'], g2['resBoss'][:46], g2['keys']),
              g2a['ready'] and g2a['name'] == '네트 마스터' and '승급 BOSS전' in g2a['main'] and '네트 마스터' in g2a['main'] and '네트 마스터' in g2a['banner']
              and g2b['vis'] is True and g2b['pause'] is True and g2b['intro'] and 'BOSS' in g2b['text'] and '네트 마스터' in g2b['text'] and '승급전' in g2b['text']
              and g2c['pause'] is False and g2c['rival'] and g2c['rival']['boss'] is True and g2c['aiName'] == '네트 마스터' and 'BOSS' in g2c['diff'] and 'boss' in g2c['diffCls'] and g2c['aura'] and g2c['aura']['visible'] is True and g2c['introVis'] is False
              and g2['b']['cleared'].get('0') is True and g2['unlocked'] == 1 and g2['keys'] == 1 and any(t['id'] == 'badge_promo' for t in g2['b']['titles'])
              and '네트 마스터 격파' in g2['resBoss'] and '승급 배지' in g2['resBoss'] and 'C조 정식 승급' in g2['resBoss'] and 'BOSS 격파' in g2['kicker'],
              {'a': g2a, 'intro': g2b['text'][:70], 'c': g2c, 'win': g2})
        pg.evaluate("() => { window.__SR.ui.hideResult(); window.__SR.toMenu(); }")
        pg.wait_for_timeout(200)

        # G3 C→B 철벽 리시버
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); S.setTrophy(700); S.setUnlockedLeague(1); S.boss.start(); }")
        pg.wait_for_timeout(120)
        g3i = pg.evaluate("() => ({ name: window.__SR.boss.state().def && window.__SR.boss.state().def.name, intro: (window.__SR.boss.state().intro || {}).name })")
        g3 = kill_boss(True)
        g3_chest = ('rare' in g3['chests']) or ('rare' in g3['inbox'])
        check('G3 C→B 보스 "철벽 리시버" — 인트로 %s → 격파: %s + 레어 상자(%s) + 🔑%d' % (g3i['intro'], g3['resBoss'][:44], g3['chests'], g3['keys']),
              g3i['name'] == '철벽 리시버' and g3i['intro'] == '철벽 리시버' and g3['b']['cleared'].get('1') is True and g3['unlocked'] == 2 and g3['keys'] == 2 and g3_chest and '레어 상자' in g3['resBoss'] and '철벽 리시버 격파' in g3['resBoss'], g3)
        pg.evaluate("() => { window.__SR.ui.hideResult(); window.__SR.toMenu(); }")
        pg.wait_for_timeout(200)

        # G4 B→A 스매시 헌터
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); S.setTrophy(1200); S.setUnlockedLeague(2); S.boss.start(); }")
        pg.wait_for_timeout(120)
        g4i = pg.evaluate("() => ({ name: window.__SR.boss.state().def && window.__SR.boss.state().def.name, intro: (window.__SR.boss.state().intro || {}).name })")
        g4 = kill_boss(True)
        g4_chest = ('epic' in g4['chests']) or ('epic' in g4['inbox'])
        check('G4 B→A 보스 "스매시 헌터" — 인트로 %s → 격파: %s + 에픽 상자(%s) + 🔑%d' % (g4i['intro'], g4['resBoss'][:44], g4['chests'], g4['keys']),
              g4i['name'] == '스매시 헌터' and g4['b']['cleared'].get('2') is True and g4['unlocked'] == 3 and g4['keys'] == 4 and g4_chest and '에픽 상자' in g4['resBoss'], g4)
        pg.evaluate("() => { window.__SR.ui.hideResult(); window.__SR.toMenu(); }")
        pg.wait_for_timeout(200)

        # G5 A→S 코트 지배자 (+ 전설 상자 + 🔑3 + 칭호)
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); S.setTrophy(1800); S.setUnlockedLeague(3); S.boss.start(); }")
        pg.wait_for_timeout(120)
        g5i = pg.evaluate("() => ({ name: window.__SR.boss.state().def && window.__SR.boss.state().def.name, intro: (window.__SR.boss.state().intro || {}).name })")
        g5 = kill_boss(True)
        g5_chest = ('legend' in g5['chests']) or ('legend' in g5['inbox'])
        check('G5 A→S 보스 "코트 지배자" — 인트로 %s → 격파: %s + 레전드 상자(%s) + 🔑%d + 칭호' % (g5i['intro'], g5['resBoss'][:48], g5['chests'], g5['keys']),
              g5i['name'] == '코트 지배자' and g5['b']['cleared'].get('3') is True and g5['unlocked'] == 4 and g5['keys'] == 7 and g5_chest
              and any(t['id'] == 'title_court_ruler' for t in g5['b']['titles']) and '코트 지배자' in g5['resBoss'] and '칭호' in g5['resBoss'], g5)
        pg.evaluate("() => { window.__SR.ui.hideResult(); window.__SR.toMenu(); }")
        pg.wait_for_timeout(200)

        # G6 S조 최종 보스 "전설 챔피언" (황금 칭호)
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); S.ui.refreshMenu(); }")
        pg.wait_for_timeout(200)
        g6a = pg.evaluate("() => { const S = window.__SR; const b = S.boss.state(); return { ready: b.ready, slot: b.slot, final: b.final, name: b.def.name, trophy: S.save.trophy, unlocked: S.save.unlockedLeague, keys: S.save.keys, main: document.getElementById('start-main').textContent, banner: document.getElementById('promo-banner').innerText.replace(/\\s+/g, ' ').trim() }; }")
        pg.evaluate("() => { window.__SR.boss.start(); }")
        pg.wait_for_timeout(150)
        g6b = pg.evaluate("() => ({ intro: (window.__SR.boss.state().intro || {}), info: window.__SR.ui.bossIntroState().info, text: window.__SR.ui.bossIntroState().text.slice(0, 60) })")
        g6 = kill_boss(True)
        g6_chest = ('legend' in g6['chests']) or ('legend' in g6['inbox'])
        check('G6 S조 최종 보스 "전설 챔피언" — 최종 관문(트로피 %d · unlocked %d) · "%s" → 격파: %s + 🔑%d + 황금 칭호' % (g6a['trophy'], g6a['unlocked'], g6a['main'][:20], g6['resBoss'][:52], g6['keys']),
              g6a['ready'] is True and g6a['final'] is True and g6a['slot'] == 4 and g6a['name'] == '전설 챔피언' and '최종 BOSS' in g6a['main'] and '전설 챔피언' in g6a['main']
              and g6b['intro'].get('final') is True and 'S조 최종 보스' in g6b['text'] and '전설 챔피언' in g6b['text']
              and g6['b']['cleared'].get('4') is True and g6['unlocked'] == 4 and g6['keys'] >= g6a['keys'] + 3 and '🔑 +3' in g6['resBoss'] and g6_chest
              and any(t['id'] == 'title_legend_gold' and t['gold'] is True for t in g6['b']['titles']) and '전설 챔피언' in g6['resBoss'] and '황금 칭호' in g6['resBoss'] and g6['resCls'].find('fail') < 0,
              {'a': g6a, 'intro': g6b, 'win': g6})
        pg.evaluate("() => { window.__SR.ui.hideResult(); window.__SR.toMenu(); }")
        pg.wait_for_timeout(200)

        # G7 최종 보스 격파 후 → 일반 랭크전 복귀 (보스 반복 없음)
        pg.evaluate("() => { const S = window.__SR; S.adaptive.pause(); S.ui.refreshMenu(); }")
        pg.wait_for_timeout(200)
        g7 = pg.evaluate("""() => { const S = window.__SR; const b0 = S.boss.state(); S.start({ view: '3p' }); for (let i = 0; i < 3; i++) S.tick(1 / 60); const b1 = S.boss.state(); const r = { ready0: b0.ready, final0: b0.final, intro: b1.intro, rival: b1.rival, main: document.getElementById('start-main').textContent }; S.toMenu(); return r; }""")
        check('G7 최종 보스 격파 후 — 최종 관문 닫힘(ready %s) · 시합 시작 시 보스 아님(rival %s) · 버튼 "%s"' % (g7['ready0'], g7['rival'], g7['main'][:22]),
              g7['ready0'] is False and g7['final0'] is False and g7['intro'] is None and (g7['rival'] is None or not g7['rival']['boss']), g7)

        # G8 도전 시트 보스 현황(5종 목록·보유 칭호)
        pg.evaluate("() => window.__SR.ui.openChallengeSheet()")
        pg.wait_for_timeout(350)
        g8 = pg.evaluate("""() => { const box = document.getElementById('ch-boss-box'); const rows = [...document.querySelectorAll('#ch-boss-box .ch-boss-row')].map((r) => ({ key: r.dataset.boss, txt: r.innerText.replace(/\\s+/g, ' ').trim().slice(0, 70), cls: r.className })); const chips = [...document.querySelectorAll('#ch-boss-box .ch-boss-titles span')].map((c) => c.textContent.trim()); return { head: (box ? box.querySelector('.cbb-head') : { innerText: '' }).innerText.replace(/\\s+/g, ' ').trim(), n: rows.length, rows, chips }; }""")
        cap(pg, os.path.join(SCR, 'v12891-challenge-boss-390.png'))
        pg.evaluate("() => window.__SR.ui.closeChallengeSheet()")
        check('G8 도전 시트 보스 현황 — "%s" · 5행(전부 ✓ 격파: %s) · 칭호 칩 %s' % (g8['head'], [('done' in r['cls']) for r in g8['rows']], g8['chips']),
              g8['n'] == 5 and '조 승급 보스전' in g8['head'] and '격파 5/5' in g8['head'] and all('done' in r['cls'] for r in g8['rows']) and any('승급 배지' in c for c in g8['chips']) and any('전설 챔피언' in c for c in g8['chips']), g8)
    except Exception:
        traceback.print_exc()
        check('G 보스전 검증 예외', False, traceback.format_exc()[-400:])

    check('C2 A 컨텍스트 콘솔 오류 0 (%d)' % len(ERG(errsA)), len(ERG(errsA)) == 0, ERG(errsA)[:4])
    ctxA.close()

    # ============================================================
    # 컨텍스트 L — 보스 패배(소폭 트로피 -8) → 바로 재도전 → 승급 (390×844)
    # ============================================================
    try:
        errsL = []
        ctxL, pgL = new_page(br, 390, 844, BASE + '&onboard=0', errsL, dsf=2)
        pgL.wait_for_timeout(1500)
        pgL.evaluate("""() => { const S = window.__SR; S.toMenu(); S.adaptive.pause(); S.setTrophy(700); S.setUnlockedLeague(1); S.save.keys = 0; S.boss.start(); }""")
        pgL.wait_for_timeout(200)
        pgL.evaluate("() => { const S = window.__SR; for (let i = 0; i < 3; i++) S.tick(1 / 60); S.boss.skipIntro(); S.tick(1 / 60); }")
        l1 = pgL.evaluate("""() => { const S = window.__SR; S.score(3, 10); S.award('ai', 'IN'); for (let i = 0; i < 130; i++) S.tick(1 / 60); if (document.getElementById('result').classList.contains('hidden')) { S.award('ai', 'IN'); for (let i = 0; i < 130; i++) S.tick(1 / 60); } try { S.ui.hideLevelUp(); } catch (e) {} const b = S.boss.state(); const rb = document.getElementById('res-boss'); return { cleared: b.cleared, ready: b.ready, retry: b.retry, trophy: S.save.trophy, cls: rb.className, txt: rb.innerText.replace(/\\s+/g, ' ').trim(), unlocked: S.save.unlockedLeague }; }""")
        cap(pgL, os.path.join(SCR, 'v12891-boss-loss-390.png'))
        # 다시 하기 → 같은 보스 재도전(인트로 다시)
        pgL.evaluate("() => { const b = document.getElementById('rematch-btn'); if (b) b.click(); }")
        pgL.wait_for_timeout(350)
        l2 = pgL.evaluate("""() => { const S = window.__SR; const b = S.boss.state(); const intro = S.ui.bossIntroState(); S.boss.skipIntro(); S.tick(1 / 60); return { rival: b.rival, introName: (b.intro || {}).name, introVis: intro.visible }; }""")
        l3 = pgL.evaluate("""() => { const S = window.__SR; S.score(10, 6); S.award('me', 'IN'); for (let i = 0; i < 130; i++) S.tick(1 / 60); if (document.getElementById('result').classList.contains('hidden')) { S.award('me', 'IN'); for (let i = 0; i < 130; i++) S.tick(1 / 60); } try { S.ui.hideLevelUp(); } catch (e) {} const b = S.boss.state(); return { cleared: b.cleared, retry: b.retry, unlocked: S.save.unlockedLeague, trophy: S.save.trophy, keys: S.save.keys, resBoss: document.getElementById('res-boss').innerText.replace(/\\s+/g, ' ').trim().slice(0, 70) }; }""")
        check('L1 보스 패배 → 트로피 -8(%d) · 재도전 플래그(%s) · 결과 배너 "%s" → 다시 하기로 같은 보스 재도전(%s) → 승리 시 승급(unlocked %d · 트로피 %d)' % (l1['trophy'], l1['retry'], l1['txt'][:36], l2['rival'], l3['unlocked'], l3['trophy']),
              l1['trophy'] == 692 and l1['retry'] == 1 and l1['ready'] is True and 'fail' in l1['cls'] and '트로피 -8' in l1['txt'] and '다시 도전' in l1['txt']
              and l2['rival'] and l2['rival']['boss'] is True and l2['rival']['name'] == '철벽 리시버' and l2['introName'] == '철벽 리시버'
              and l3['cleared'].get('1') is True and l3['unlocked'] == 2 and l3['trophy'] == 712 and l3['keys'] == 1,
              {'loss': l1, 'rematch': l2, 'win': l3})
        check('L2 L 컨텍스트 콘솔 오류 0 (%d)' % len(ERG(errsL)), len(ERG(errsL)) == 0, ERG(errsL)[:4])
        ctxL.close()
    except Exception:
        traceback.print_exc()
        check('L 보스 패배/재도전 검증 예외', False, traceback.format_exc()[-400:])

    # ============================================================
    # 컨텍스트 S — 320×568 상점 가독성(넘침 0)
    # ============================================================
    try:
        errsS = []
        ctxS, pgS = new_page(br, 320, 568, BASE + '&onboard=0', errsS, dsf=2)
        pgS.wait_for_timeout(1400)
        pgS.evaluate("""() => { const S = window.__SR; S.toMenu(); S.save.keys = 6; S.save.coins = 3000; S.ui.refreshMenu(); S.ui.openKeyChest(); }""")
        pgS.wait_for_timeout(800)
        cap(pgS, os.path.join(SCR, 'v12891-shop-readable-320.png'))
        s320 = pgS.evaluate("""() => { const g = document.querySelector('#kc-daily-grid'); const cols = g ? getComputedStyle(g).gridTemplateColumns.split(' ').length : 0; const cells = [...document.querySelectorAll('#kc-daily-grid .kcd-cell')]; const card = document.querySelector('#keychest .kc-card'); const fs = (sel) => { const e = document.querySelector(sel); return e ? parseFloat(getComputedStyle(e).fontSize) : 0; }; return { cols, n: cells.length, ov: cells.filter((c) => c.scrollWidth > c.clientWidth + 1).length, ovShop: [...document.querySelectorAll('#kc-shop-chests .kcc-shop')].filter((c) => [...c.querySelectorAll('.kcs-name,.kcs-meta,.kcs-buy,.kcs-have,.kcs-grade')].some((e) => e.scrollWidth > e.clientWidth + 1 || e.getBoundingClientRect().right > c.getBoundingClientRect().right + 1 || e.getBoundingClientRect().left < c.getBoundingClientRect().left - 1)).length, sw: card.scrollWidth, cw: card.clientWidth, name: fs('#kc-daily-grid .kcd-cell .kcd-name'), kcsName: fs('#kc-shop-chests .kcs-name'), price: fs('#kc-daily-grid .kcd-cell .kcd-price') }; }""")
        check('S1 상점 320×568 — %d열×%d칸 · 넘침 %d/%d · 카드 scrollWidth %d ≤ %d · 이름 %.1fpx · 상자 %.1fpx · 가격 %.1fpx' % (s320['cols'], s320['n'], s320['ov'], s320['ovShop'], s320['sw'], s320['cw'], s320['name'], s320['kcsName'], s320['price']),
              s320['cols'] == 2 and s320['n'] == 6 and s320['ov'] == 0 and s320['ovShop'] == 0 and s320['sw'] <= s320['cw'] + 1 and s320['name'] >= 12 and s320['kcsName'] >= 11 and s320['price'] >= 12, s320)
        check('S2 S 컨텍스트 콘솔 오류 0 (%d)' % len(ERG(errsS)), len(ERG(errsS)) == 0, ERG(errsS)[:4])
        ctxS.close()
    except Exception:
        traceback.print_exc()
        check('S 320 상점 검증 예외', False, traceback.format_exc()[-300:])

    br.close()

# ============================================================
# 캡처 파일 · 최종
# ============================================================
caps = ['v12891-ingame-clean-390.png', 'v12891-boss-intro-390.png', 'v12891-coinfly-390.png', 'v12891-shop-readable-390.png']
sz = {c: (os.path.getsize(os.path.join(OUT, c)) if os.path.exists(os.path.join(OUT, c)) else 0) for c in caps}
check('Z11 필수 캡처 4장 ≥ 8KB', all(v >= 8000 for v in sz.values()), sz)

server.shutdown()
ok_n = len([r for r in res if r['ok']])
summary = {'ver': '1.28.91', 'pass': ok_n, 'total': len(res), 'fails': fails, 'results': res, 'ts': time.strftime('%Y-%m-%d %H:%M:%S')}
json.dump(summary, open(os.path.join(OUT, 'verify-v12891.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))
print('==== RESULT %d/%d fails=%s' % (ok_n, len(res), fails), flush=True)
