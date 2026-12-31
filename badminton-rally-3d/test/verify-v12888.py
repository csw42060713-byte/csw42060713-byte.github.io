# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.88 — 참조 로비 사진 복구(전술·출석·연승 칩 · COURT SMASH 로고 · 골드 CTA 셔틀콕 · 독 · 상자 열쇠 알약 · 버전 바 대비) · 가방 '도감 전체' 1줄 정렬 검증·캡처."""
import http.server
import json
import os
import socketserver
import subprocess
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import numpy as np
from PIL import Image, ImageDraw
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
PORT = 9598
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch88'
REF = '/workspace/attachments/2026-12-31/1000017140-404ce660d4a746868b4dee2702b98eda.jpg'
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
BASE = 'http://127.0.0.1:%d/?v88=%d' % (PORT, int(time.time()))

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


def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lum(rgb):
    r, g, b = rgb[:3]
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def new_page(br, w, h, url, errs):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:280]))
    pg.goto(url, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=60000)
    return ctx, pg


SET_STATE = """() => { const S = window.__SR; S.save.keys = 4; S.save.coins = 689; S.save.record.wins = 8; S.save.profile.streak = 22;
  S.attendance.setDays(2); S.ui._updateTopBar(); S.ui.refreshMenu(); return true; }"""

MEASURE_LOBBY = """() => {
  const R = (el) => { if (!el) return null; const b = el.getBoundingClientRect(); return { l: Math.round(b.left), t: Math.round(b.top), r: Math.round(b.right), b: Math.round(b.bottom), w: Math.round(b.width), h: Math.round(b.height), cx: Math.round(b.left + b.width / 2) }; };
  const q = (s) => document.querySelector(s);
  const img = q('#lobby-keyart-img'); const ir = img.getBoundingClientRect();
  const hairTop = ir.top + ir.height * (183 / 672);
  const t = q('#lc-tactic'), a = q('#lc-attend'), s = q('#lc-streak');
  const logo = q('#lobby-logo');
  const cta = q('#start-btn'); const csh = q('#start-btn .cta-shuttle'); const cchev = q('#start-btn .cta-chev');
  const dock = q('#menu .m-dock'); const home = q('#home-tab'); const homeIco = home ? home.querySelector('i') : null;
  const ch = [...document.querySelectorAll('#chest-row .chest-slot')];
  const filled = ch.find((c) => c.classList.contains('filled'));
  const key = filled ? filled.querySelector('.cs-key') : null;
  const fr = filled ? filled.getBoundingClientRect() : null; const kr = key ? key.getBoundingClientRect() : null;
  const foot = q('#menu .m-foot');
  return {
    hairTop: Math.round(hairTop),
    tactic: { R: R(t), txt: t ? t.textContent.trim() : '', ico: !!(t && t.querySelector('.lc-ico svg')), dot: !!(t && t.querySelector('.lc-dot, .lc-badge')) },
    attend: { R: R(a), txt: a ? a.textContent.trim() : '', ico: !!(a && a.querySelector('.lc-ico svg')), dot: !!(a && a.querySelector('.lc-dot, .lc-badge')) },
    streak: { R: R(s), txt: s ? s.textContent.trim() : '', ico: !!(s && s.querySelector('.lc-ico svg')) },
    logo: { R: R(logo), text: logo ? [...logo.querySelectorAll('text')].map((x) => x.textContent).join(' ') : '', shuttle: !!(logo && logo.querySelector('use')), svg: !!(logo && logo.querySelector('svg.ll-svg')) },
    cta: { R: R(cta), bg: cta ? getComputedStyle(cta).backgroundImage.slice(0, 90) : '', shuttle: R(csh), shuttleSvg: !!(csh && csh.querySelector('svg use')), chev: R(cchev), chevSvg: !!(cchev && cchev.querySelector('svg path')), main: q('#start-main') ? q('#start-main').textContent : '', sub: q('#start-sub') ? q('#start-sub').textContent : '', before: getComputedStyle(cta, '::before').content, after: getComputedStyle(cta, '::after').content },
    dock: { R: R(dock), labels: [...document.querySelectorAll('#menu .m-dock .m-tab b')].map((x) => x.textContent), ids: [...document.querySelectorAll('#menu .m-dock .m-tab')].map((x) => x.id), homeBg: home ? getComputedStyle(home).backgroundImage.slice(0, 90) : '', homeSvg: !!(homeIco && homeIco.querySelector('svg use')), homeR: R(home), homeBorder: home ? getComputedStyle(home).borderTopColor : '', homeShadow: home ? getComputedStyle(home).boxShadow.slice(0, 120) : '', r: R(dock) },
    chests: { n: ch.length, filled: !!filled, keyTxt: key ? key.textContent.trim() : '', keyR: R(key), filledR: R(filled), keyVis: key ? (kr.width > 0 && kr.height > 0) : false, keyPos: key ? getComputedStyle(key).position : '', keyBg: key ? getComputedStyle(key).backgroundImage.slice(0, 90) : '', keyStyle: key ? getComputedStyle(key).borderTopColor : '' },
    foot: { R: R(foot), txt: foot ? foot.textContent.trim() : '', color: foot ? getComputedStyle(foot).color : '', size: foot ? getComputedStyle(foot).fontSize : '', disp: foot ? getComputedStyle(foot).display : '' },
    benefit: (() => { const b = q('#benefit-btn'); return b ? { txt: b.textContent.trim(), R: R(b) } : null; })(),
    doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth], vw: innerWidth, vh: innerHeight,
  };
}"""

with sync_playwright() as p:
    br = P.launch(p)

    # ============================================================
    # 컨텍스트 A — 390×844
    # ============================================================
    errsA = []
    ctx, pg = new_page(br, 390, 844, BASE + '&onboard=0', errsA)
    pg.wait_for_timeout(1500)
    pg.evaluate(SET_STATE)
    pg.wait_for_timeout(450)
    lob390 = os.path.join(OUT, 'v12888-lobby-390.png')
    cap(pg, lob390)
    m = pg.evaluate(MEASURE_LOBBY)

    # L1 좌우 칩
    tac, att, stk = m['tactic'], m['attend'], m['streak']
    ok_chips = (tac['R'] and att['R'] and stk['R']
                and '전술' in tac['txt'] and '0/3' in tac['txt'] and tac['ico'] and tac['dot']
                and '출석' in att['txt'] and '2일' in att['txt'] and att['ico']
                and '연승' in stk['txt'] and '22' in stk['txt'] and '8승' in stk['txt'] and stk['ico']
                and tac['R']['l'] <= 24 and att['R']['l'] <= 24 and abs(att['R']['l'] - tac['R']['l']) <= 1
                and stk['R']['r'] >= 366 and stk['R']['t'] <= tac['R']['t'] + 4
                and att['R']['b'] <= m['hairTop'] + 4 and stk['R']['b'] < m['hairTop'])
    check('L1 로비 좌우 칩(390) — 좌: "%s"(🎯+빨간 점 %s, y%d..%d) · "%s"(📅 y%d..%d) / 우: "%s"(🔥 y%d..%d, 우측 정렬 r=%d) · 머리 위 여백(머리top %d)' % (
        tac['txt'], tac['dot'], tac['R']['t'], tac['R']['b'], att['txt'], att['R']['t'], att['R']['b'], stk['txt'], stk['R']['t'], stk['R']['b'], stk['R']['r'], m['hairTop']),
          ok_chips, {'tactic': tac, 'attend': att, 'streak': stk, 'hairTop': m['hairTop']})

    # L2 로고
    lg = m['logo']
    ok_logo = bool(lg['R']) and lg['svg'] and lg['shuttle'] and 'COURT' in lg['text'] and 'SMASH' in lg['text'] \
        and lg['R']['b'] <= m['hairTop'] - 20 and lg['R']['l'] > tac['R']['r'] and lg['R']['r'] < stk['R']['l'] \
        and lg['R']['w'] >= 190
    check('L2 COURT SMASH 로고(390) — "%s" · 셔틀콕 %s · %dx%d (x%d..%d, y%d..%d) · 시우/하린 머리 top %d 위로 %dpx 여유(얼굴 가림 0) · 좌우 칩 사이(x %d..%d)' % (
        lg['text'], lg['shuttle'], lg['R']['w'], lg['R']['h'], lg['R']['l'], lg['R']['r'], lg['R']['t'], lg['R']['b'], m['hairTop'], m['hairTop'] - lg['R']['b'], tac['R']['r'], stk['R']['l']),
          ok_logo, {'logo': lg, 'hairTop': m['hairTop']})

    # L3 골드 CTA
    c = m['cta']
    ok_cta = ('gradient' in c['bg']) and c['shuttleSvg'] and c['shuttle'] and c['shuttle']['w'] >= 54 and c['chevSvg'] and c['chev'] \
        and c['chev']['r'] >= c['R']['r'] - 22 and c['R']['h'] >= 60 and '시합 시작' in c['main'] and c['before'] in ('none', 'normal') and c['after'] in ('none', 'normal')
    check('L3 골드 CTA(390) — 셔틀콕 SVG %dx%d(기울임 · 왼쪽 y%d..%d) · `>` 쉐브론 %dx%d(r=%d, 버튼 r=%d) · 버튼 %dx%d 골드 그라데이션 · 기존 원형 🏸/› 제거(::before %s, ::after %s) · "%s"' % (
        c['shuttle']['w'], c['shuttle']['h'], c['shuttle']['t'], c['shuttle']['b'], c['chev']['w'], c['chev']['h'], c['chev']['r'], c['R']['r'], c['R']['w'], c['R']['h'], c['before'], c['after'], c['main']),
          ok_cta, {'cta': c})

    # L4 하단 독
    d = m['dock']
    ok_dock = (d['labels'] == ['상점', '가방', '시합', '훈련장', '1:1'] and d['ids'] == ['chest-tab', 'bag-tab', 'home-tab', 'train-open', 'online-duel-btn']
               and d['homeSvg'] and 'gradient' in d['homeBg'] and d['homeR']['t'] < d['r']['t'] + 8)
    check('L4 하단 독(390) — 5칸 순서 %s · 가운데 시합 = 밝은 시안 그라데이션(%s) + 화이트 셔틀콕 SVG(%s) · 홈 탭 상단 솟음(top %d < 독 top %d) · 독 %dx%d' % (
        d['labels'], 'gradient' in d['homeBg'], d['homeSvg'], d['homeR']['t'], d['r']['t'], d['r']['w'], d['r']['h']),
          ok_dock, {'dock': {k: d[k] for k in ('labels', 'ids', 'homeSvg', 'homeBg', 'homeR', 'r')}})

    # L5 상자 4칸 + 열쇠 알약 + 124피스
    ch = m['chests']
    centered = bool(ch['keyR'] and ch['filledR']) and abs(ch['keyR']['cx'] - ch['filledR']['cx']) <= 3
    on_top = bool(ch['keyR'] and ch['filledR']) and ch['keyR']['t'] < ch['filledR']['t'] and ch['keyR']['t'] >= ch['filledR']['t'] - 20
    pc = pg.evaluate("() => ({ total: window.__SR.pieces.total(), all: window.__SR.pieces.all().length, uniq: new Set(window.__SR.pieces.all().map(x => x.id)).size })")
    check('L5 상자 4칸(390) — %d칸(채운 칸 1) · 🔑 알약 "%s" 보임 %s · 카드 상단 중앙 정렬(cx %s vs %s, top %s / 카드 top %s, 시안 그라데이션 %s) · 124피스 %d/고유 %d' % (
        ch['n'], ch['keyTxt'], ch['keyVis'], ch['keyR'] and ch['keyR']['cx'], ch['filledR'] and ch['filledR']['cx'], ch['keyR'] and ch['keyR']['t'], ch['filledR'] and ch['filledR']['t'], 'gradient' in ch['keyBg'], pc['total'], pc['uniq']),
          ch['n'] == 4 and ch['filled'] and ch['keyTxt'] == '🔑 1개' and ch['keyVis'] and ch['keyPos'] == 'absolute' and centered and on_top and 'gradient' in ch['keyBg'] and pc['total'] == 124 and pc['all'] == 124 and pc['uniq'] == 124, {'chests': ch, 'pc': pc})

    # L6 버전 바 대비
    ft = m['foot']
    arr = np.asarray(Image.open(lob390).convert('RGB')).astype(np.float32)
    fy0, fy1 = ft['R']['t'], ft['R']['b']
    band = arr[max(0, fy0 - 1):min(844, fy1 + 1), :, :]
    # 텍스트 밝은 픽셀(상위 1%) = 실제 글자색, 배경 = 어두운 픽셀(하위 20%) 중앙값
    lumv = 0.2126 * band[..., 0] + 0.7152 * band[..., 1] + 0.0722 * band[..., 2]
    fgpix = band[lumv >= np.percentile(lumv, 99.3)].mean(axis=0)
    bgpix = arr[max(0, fy0 - 12):max(0, fy0 - 4), 20:370, :].reshape(-1, 3).mean(axis=0)
    cr = contrast(fgpix, bgpix)
    fc = [int(x) for x in ft['color'].replace('rgb(', '').replace(')', '').split(',')[:3]] if ft['color'].startswith('rgb') else [255, 255, 255]
    no_overlap = d['r']['b'] <= ft['R']['t']
    check('L6 맨 아래 버전 바(390) — "%s" · 글자 %s(%s) · 실측 대비 %.1f:1(글자 rgb %s / 배경 rgb %s) ≥ 4.5 · 독 아래 여백(독 b=%d ≤ 바 t=%d)' % (
        ft['txt'], ft['color'], ft['size'], cr, [int(x) for x in fgpix], [int(x) for x in bgpix], d['r']['b'], ft['R']['t']),
          'COURT SMASH' in ft['txt'] and 'v1.28.88' in ft['txt'] and cr >= 4.5 and min(fc) >= 200 and no_overlap and ft['R']['b'] <= 844, {'foot': ft, 'contrast': round(cr, 2), 'fg': [int(x) for x in fgpix], 'bg': [int(x) for x in bgpix]})

    # L7 혜택 버튼·모달 유지
    bn = m['benefit']
    pg.click('#benefit-btn')
    pg.wait_for_timeout(420)
    ben = pg.evaluate("() => { const ov = document.getElementById('benefit'); return { open: !ov.classList.contains('hidden'), tabs: [...ov.querySelectorAll('.bn-tab b')].map(b => b.textContent) }; }")
    pg.click('#benefit-close')
    pg.wait_for_timeout(200)
    check('L7 우상단 🎁 혜택 버튼·모달 유지(390) — 버튼 "%s"(x%d..%d) · 클릭 시 모달 열림 %s · 탭 %s' % (bn['txt'], bn['R']['l'], bn['R']['r'], ben['open'], ben['tabs']),
          bool(bn) and '혜택' in bn['txt'] and bn['R']['l'] > 200 and ben['open'] and ben['tabs'] == ['출석', '전술 미션'], {'bn': bn, 'ben': ben})

    # L8 전술 칩 클릭 → 혜택 전술 탭
    pg.click('#lc-tactic')
    pg.wait_for_timeout(420)
    r8 = pg.evaluate("() => { const ov = document.getElementById('benefit'); return { open: !ov.classList.contains('hidden'), tab: window.__SR.ui._bnTab, tacticVisible: !ov.querySelector('#bn-panel-tactic').classList.contains('hidden'), items: ov.querySelectorAll('#bn-tactic .ts-item').length }; }")
    cap(pg, os.path.join(SCR, 'v88_chip_tactic_modal.png'))
    pg.click('#benefit-close')
    pg.wait_for_timeout(200)
    check('L8 🎯 전술 칩 클릭(390) → 혜택 모달 전술 미션 탭 — 열림 %s · 탭 "%s" · 패널 표시 %s · 도전 %d개' % (r8['open'], r8['tab'], r8['tacticVisible'], r8['items']),
          r8['open'] and r8['tab'] == 'tactic' and r8['tacticVisible'] and r8['items'] == 3, r8)

    # L9 출석 칩 클릭 → 혜택 출석 탭
    pg.click('#lc-attend')
    pg.wait_for_timeout(420)
    r9 = pg.evaluate("() => { const ov = document.getElementById('benefit'); return { open: !ov.classList.contains('hidden'), tab: window.__SR.ui._bnTab, attendVisible: !ov.querySelector('#bn-panel-attend').classList.contains('hidden'), attHtml: document.getElementById('bn-attend').textContent.slice(0, 40) }; }")
    pg.click('#benefit-close')
    pg.wait_for_timeout(200)
    check('L9 📅 출석 칩 클릭(390) → 혜택 모달 출석 탭 — 열림 %s · 탭 "%s" · 패널 표시 %s · "%s"' % (r9['open'], r9['tab'], r9['attendVisible'], r9['attHtml']),
          r9['open'] and r9['tab'] == 'attend' and r9['attendVisible'] and '출석' in r9['attHtml'], r9)

    # L10 연승/승 칩 클릭 → 도전/전적 시트
    pg.click('#lc-streak')
    pg.wait_for_timeout(420)
    r10 = pg.evaluate("() => { const ov = document.getElementById('challenge'); return { open: !!ov && !ov.classList.contains('hidden'), rows: ov ? ov.querySelectorAll('.ch-row').length : 0 }; }")
    pg.click('#challenge #ch-close')
    pg.wait_for_timeout(200)
    check('L10 🔥 연승 / 🏆 승 칩 클릭(390) → 도전·전적 시트 — 열림 %s · 조 행 %d개' % (r10['open'], r10['rows']),
          r10['open'] and r10['rows'] >= 3, r10)

    # 값 갱신 반영(연승 3 · 승 12 로 바꾸면 칩도 즉시 갱신)
    pg.evaluate("() => { const S = window.__SR; S.save.profile.streak = 3; S.save.record.wins = 12; S.ui.refreshMenu(); }")
    pg.wait_for_timeout(250)
    rv = pg.evaluate("() => ({ s: document.getElementById('lc-streak').textContent.replace(/\\s+/g, ' ').trim(), t: document.getElementById('lc-tactic').textContent.replace(/\\s+/g, ' ').trim() })")
    check('L11 칩 값 = 실제 세이브 반영 — 연승 3·통산 12승으로 바꾸면 "%s" · 전술 칩 "%s"' % (rv['s'], rv['t']),
          '연승' in rv['s'] and '3' in rv['s'] and '12승' in rv['s'], rv)
    pg.evaluate(SET_STATE)
    pg.wait_for_timeout(250)

    # L12 가방 — '보유 중 / 도감 전체' 1줄 정렬 + 3D 라켓/캐릭터 탭 전환
    pg.evaluate("""() => { const S = window.__SR; const P = S.pieces;
      ['cobaltWing:frame', 'cobaltWing:string', 'cobaltWing:grip', 'cobaltWing:body', 'thunderGold:frame', 'blazeRed:grip', 'emberSpark:frame'].forEach((id) => { try { P.grant(id); } catch (e) {} });
      S.ui.bagSelSkin = ''; S.ui.bagTab = 'owned'; S.ui.bagMainTab = 'racket'; S.ui.showPane('bag'); }""")
    pg.wait_for_timeout(1500)
    bag390 = os.path.join(OUT, 'v12888-bag-390.png')
    cap(pg, bag390)
    bgA = pg.evaluate("""() => { const S = window.__SR; const tabs = [...document.querySelectorAll('#bag-body .bg-tab')].map((b) => { const r = b.getBoundingClientRect(); const i = b.querySelector('i'); const bd = b.querySelector('b');
      return { t: b.textContent.trim(), w: Math.round(r.width), h: Math.round(r.height), iCut: i.scrollWidth > i.clientWidth + 1, bCut: bd.scrollWidth > bd.clientWidth + 1, oneLine: r.height <= 46 }; });
      const box = document.getElementById('bag-3d'); const hr = box.getBoundingClientRect();
      return { tabs, inline: S.ui.viewer.inlineState().active, charMode: box.classList.contains('char-mode'), heroH: Math.round(hr.height), doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] }; }""")
    ok_tabs = len(bgA['tabs']) == 2 and '도감 전체' in bgA['tabs'][1]['t'] and '31종' in bgA['tabs'][1]['t'] and all(not t['iCut'] and not t['bCut'] and t['oneLine'] for t in bgA['tabs']) and abs(bgA['tabs'][0]['h'] - bgA['tabs'][1]['h']) <= 1
    check('L12 가방 "보유 중 / 도감 전체" 1줄·동일 높이(390) — %s · (i/b 잘림 0) · 라켓 3D 히어로 활성 %s(%dpx)' % (
        [(t['t'], t['w'], t['h']) for t in bgA['tabs']], bgA['inline'], bgA['heroH']),
          ok_tabs and bgA['inline'] is True and bgA['charMode'] is False and bgA['heroH'] >= 230, bgA)

    pg.click('#bag-body [data-bagmain=court]')
    pg.wait_for_function("() => { try { const c = window.__SR.bagChar.state().char; return !!(c && c.active && c.ready); } catch (e) { return false; } }", timeout=30000)
    pg.wait_for_timeout(600)
    cg = pg.evaluate("""() => { const S = window.__SR; const st = S.bagChar.state(); const ch = st.char || {}; const box = document.getElementById('bag-3d');
      return { avatar: ch.avatar, ready: ch.ready, charMode: box.classList.contains('char-mode'), racket: S.ui.viewer.inlineState().active, tabs: [...document.querySelectorAll('#bag-body .bg-tab')].map((b) => { const r = b.getBoundingClientRect(); return [b.textContent.trim(), Math.round(r.height)]; }) }; }""")
    cap(pg, os.path.join(SCR, 'v88_bag_char_390.png'))
    check('L13 가방 코트·의상 탭 = 3D 캐릭터 히어로 전환(390) — VRM "%s" ready %s · char-mode %s · 라켓 동시 렌더 해제 %s · 탭 1줄 %s' % (
        cg['avatar'], cg['ready'], cg['charMode'], cg['racket'], cg['tabs']),
          cg['avatar'] == 'siwoo' and cg['ready'] is True and cg['charMode'] is True and cg['racket'] is False and all(x[1] <= 46 for x in cg['tabs']), cg)
    pg.click('#bag-body [data-bagmain=racket]')
    pg.wait_for_timeout(700)
    back = pg.evaluate("() => ({ char: (window.__SR.bagChar.state().char || {}).active, racket: window.__SR.ui.viewer.inlineState().active })")
    pg.click('#bag-back')
    pg.wait_for_timeout(400)
    check('L14 가방 라켓 탭 복귀·닫기 안전 — 라켓 복귀 시 캐릭터 %s/라켓 %s · 닫기 후 캐릭터 %s/라켓 %s' % (
        back['char'], back['racket'], (pg.evaluate("() => (window.__SR.bagChar.state().char || {}).active")), pg.evaluate("() => window.__SR.ui.viewer.inlineState().active")),
          back['char'] is False and back['racket'] is True, back)
    # L15 2D 키아트 기본 + 설정 접힌 2D/3D 토글 유지
    pg.click('#m-settings')
    pg.wait_for_timeout(380)
    s15 = pg.evaluate("() => { const d = document.getElementById('setup-adv'); const lm = window.__SR.lobbyMode.state(); return { adv: !!d && d.tagName === 'DETAILS', open: d ? d.open : null, btns: d ? [...d.querySelectorAll('.seg-btn')].map((b) => b.textContent.trim()) : [], active: d && d.querySelector('.seg-btn.active') ? d.querySelector('.seg-btn.active').dataset.lobbyMode : null, mode: lm.mode, keyart: lm.keyartShow }; }")
    pg.click('#setup-close')
    pg.wait_for_timeout(250)
    check('L15 2D 키아트 기본 + 설정 맨 아래 접힌 2D/3D 토글 유지(390) — mode %s · 키아트 %s · <details> %s(접힘 %s) · 버튼 %s · 활성 %s' % (
        s15['mode'], s15['keyart'], s15['adv'], s15['open'], s15['btns'], s15['active']),
          s15['mode'] == '2d' and s15['keyart'] is True and s15['adv'] is True and s15['open'] is False and len(s15['btns']) == 2 and s15['active'] == '2d', s15)
    check('C1 콘솔 오류 0 (390) — %d' % len(ERG(errsA)), len(ERG(errsA)) == 0, {'errs': ERG(errsA)[:4]})
    ctx.close()

    # ============================================================
    # 컨텍스트 B — 320×568
    # ============================================================
    errsB = []
    ctx2, pg2 = new_page(br, 320, 568, BASE + '&onboard=0&w=320', errsB)
    pg2.wait_for_timeout(1500)
    pg2.evaluate(SET_STATE)
    pg2.wait_for_timeout(450)
    lob320 = os.path.join(OUT, 'v12888-lobby-320.png')
    cap(pg2, lob320)
    m3 = pg2.evaluate(MEASURE_LOBBY)
    ok3 = (bool(m3['tactic']['R']) and bool(m3['attend']['R']) and bool(m3['streak']['R']) and bool(m3['logo']['R'])
           and '전술' in m3['tactic']['txt'] and '0/3' in m3['tactic']['txt'] and '출석' in m3['attend']['txt'] and '2일' in m3['attend']['txt']
           and '연승' in m3['streak']['txt'] and '22' in m3['streak']['txt'] and '8승' in m3['streak']['txt']
           and m3['logo']['R']['b'] <= m3['hairTop'] and m3['logo']['R']['l'] > m3['tactic']['R']['r'] and m3['logo']['R']['r'] < m3['streak']['R']['l']
           and m3['doc'][0] <= m3['doc'][1]
           and m3['cta']['shuttleSvg'] and m3['cta']['chevSvg'] and m3['dock']['labels'] == ['상점', '가방', '시합', '훈련장', '1:1'])
    check('T1 로비 320×568 — 칩 "%s"/"%s"/"%s" · 로고 %dx%d(y%d..%d ≤ 머리top %d, 얼굴 가림 0) · 골드 CTA 셔틀콕+쉐브론 %s · 독 %s · 문서 넘침 %s' % (
        m3['tactic']['txt'], m3['attend']['txt'], m3['streak']['txt'], m3['logo']['R']['w'], m3['logo']['R']['h'], m3['logo']['R']['t'], m3['logo']['R']['b'], m3['hairTop'], m3['cta']['shuttleSvg'] and m3['cta']['chevSvg'], m3['dock']['labels'], m3['doc']),
          ok3, {'logo': m3['logo'], 'hairTop': m3['hairTop'], 'tactic': m3['tactic'], 'streak': m3['streak'], 'doc': m3['doc']})

    pg2.click('#lc-tactic')
    pg2.wait_for_timeout(400)
    t8 = pg2.evaluate("() => ({ open: !document.getElementById('benefit').classList.contains('hidden'), tab: window.__SR.ui._bnTab })")
    pg2.click('#benefit-close')
    pg2.wait_for_timeout(180)
    pg2.click('#lc-attend')
    pg2.wait_for_timeout(400)
    t9 = pg2.evaluate("() => ({ open: !document.getElementById('benefit').classList.contains('hidden'), tab: window.__SR.ui._bnTab })")
    pg2.click('#benefit-close')
    pg2.wait_for_timeout(180)
    pg2.click('#lc-streak')
    pg2.wait_for_timeout(400)
    t10 = pg2.evaluate("() => ({ open: !!document.getElementById('challenge') && !document.getElementById('challenge').classList.contains('hidden') })")
    pg2.click('#challenge #ch-close')
    pg2.wait_for_timeout(180)
    check('T2 320 칩 클릭 3종 — 전술 %s/%s · 출석 %s/%s · 연승→도전 %s' % (t8['open'], t8['tab'], t9['open'], t9['tab'], t10['open']),
          t8['open'] and t8['tab'] == 'tactic' and t9['open'] and t9['tab'] == 'attend' and t10['open'], {'t8': t8, 't9': t9, 't10': t10})

    # T3 320 가방 탭 1줄
    pg2.evaluate("() => { const S = window.__SR; ['cobaltWing:frame','cobaltWing:string','cobaltWing:grip','cobaltWing:body','thunderGold:frame'].forEach(id => S.pieces.grant(id)); S.ui.bagSelSkin=''; S.ui.bagTab='owned'; S.ui.showPane('bag'); }")
    pg2.wait_for_timeout(1200)
    pg2.evaluate("() => { const t = document.querySelector('#bag-body .bg-tab'); if (t && t.scrollIntoView) t.scrollIntoView({ block: 'center' }); }")
    pg2.wait_for_timeout(300)
    cap(pg2, os.path.join(SCR, 'v88_bag_tabs_320.png'))
    bt = pg2.evaluate("""() => { const tabs = [...document.querySelectorAll('#bag-body .bg-tab')].map((b) => { const r = b.getBoundingClientRect(); const i = b.querySelector('i'); const bd = b.querySelector('b');
      return { t: b.textContent.trim(), w: Math.round(r.width), h: Math.round(r.height), iCut: i.scrollWidth > i.clientWidth + 1, bCut: bd.scrollWidth > bd.clientWidth + 1 }; });
      return { tabs, doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth], inline: window.__SR.ui.viewer.inlineState().active }; }""")
    check('T3 320 가방 탭 — %s · (i/b 잘림 0) · 라켓 3D %s · 문서 넘침 %s' % ([(t['t'], t['w'], t['h']) for t in bt['tabs']], bt['inline'], bt['doc']),
          len(bt['tabs']) == 2 and '31종' in bt['tabs'][1]['t'] and all(not t['iCut'] and not t['bCut'] and t['h'] <= 46 for t in bt['tabs']) and abs(bt['tabs'][0]['h'] - bt['tabs'][1]['h']) <= 1 and bt['doc'][0] <= bt['doc'][1], bt)
    check('C2 콘솔 오류 0 (320) — %d' % len(ERG(errsB)), len(ERG(errsB)) == 0, {'errs': ERG(errsB)[:4]})
    ctx2.close()
    br.close()
server.shutdown()

# ============================================================
# 비교 캡처: 왼쪽 참조 사진 / 오른쪽 v12888-lobby-390.png
# ============================================================
try:
    ref = Image.open(REF).convert('RGB')
    # 참조 사진 안의 폰 화면 영역(앱 UI)만 잘라 세로 844 에 맞춤
    rc = ref.crop((6, 432, 824, 1578))
    scale = 844.0 / rc.height
    rc = rc.resize((int(rc.width * scale), 844))
    cur = Image.open(os.path.join(OUT, 'v12888-lobby-390.png')).convert('RGB')
    pad, head = 12, 34
    W = rc.width + cur.width + pad * 3
    H = 844 + head + pad * 2
    canvas = Image.new('RGB', (W, H), (8, 16, 40))
    dr = ImageDraw.Draw(canvas)
    canvas.paste(rc, (pad, head + pad))
    canvas.paste(cur, (pad * 2 + rc.width, head + pad))
    dr.text((pad + 6, 10), 'REFERENCE (user photo)', fill=(255, 255, 255))
    dr.text((pad * 2 + rc.width + 6, 10), 'v1.28.88 lobby 390x844', fill=(255, 255, 255))
    cmp_path = os.path.join(OUT, 'v12888-compare-ref.png')
    canvas.save(cmp_path)
    print('compare ->', cmp_path, canvas.size, flush=True)
except Exception as e:
    print('compare failed', e, flush=True)

# ============================================================
# 정적 검사
# ============================================================
REPO = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
orig = subprocess.run(['git', '-C', REPO, 'diff', '--stat', 'HEAD', '--', 'js/racket3d.js', 'js/racketshim.js', 'js/smashsound.js'], capture_output=True, text=True)
check('Z1 원본 3파일 무수정(racket3d.js · racketshim.js · smashsound.js diff 0)', orig.stdout.strip() == '', {'diff': orig.stdout.strip()[:200]})
src_ver = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
check('Z2 버전 표기 v1.28.88 — index.html 푸터/쿼리 · sw.js VERSION · package.json', "v1.28.88" in src_ver and "1.28.88" in open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read() and '"1.28.88"' in open(os.path.join(REPO, 'package.json'), encoding='utf-8').read())
need = ['v12888-lobby-390.png', 'v12888-lobby-320.png', 'v12888-bag-390.png', 'v12888-compare-ref.png']
missing = [n for n in need if not os.path.exists(os.path.join(OUT, n)) or os.path.getsize(os.path.join(OUT, n)) < 8000]
check('Z3 필수 캡처 4장 저장(/workspace/downloads) — 누락 %s' % missing, len(missing) == 0, {'need': need, 'missing': missing})

out = {'ver': '1.28.88', 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'results': res}
json.dump(out, open(os.path.join(OUT, 'verify-v12888.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))
print('==== RESULT %d/%d fails=%s' % (len(res) - len(fails), len(res), fails), flush=True)
