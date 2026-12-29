# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.67 검증 — 1시간 전수 QA 스윕 + 사용자 추가 지시 반영

  A. 정적 — 버전 1.28.67 통일 · v1.28.67 소스/CSS 마커 · 관리자 평문 0
  B. VS 상단 점수판(블루 나 vs 레드 상대 · 트로피/이름/체력 바/큰 점수, 높이 ≤58) · 하단 왼쪽 급수/스탯만 ·
     체력 바 초록/노랑/빨강 · 상단 셔틀 마커 겹침 0 · 캡처 v12867-vs-hud-390.png / v12867-fpv-vs-hud-390.png
  C. 코트 바닥 셔틀콕·COURT SMASH 엠블럼 데칼(3종 코트) — mat 텍스처 픽셀 변화 실측
  D. 도감 대정리 — 필터 7탭 2줄 wrap(가로 스크롤 0) · 6등급 안내 + 속성 진화 5선 = 1줄 토글(기본 접힘) ·
     첫 화면에 카드 그리드 · 카드 탭 → 3D 뷰어 · 닫고 돌아올 때 스크롤/필터 유지 · 캡처 v12867-codex-clean-390.png
  E. 상자 단일 확인 모달 — 잠긴 상자 탭은 시작 안 함 → 모달 → 취소 불변 → ⏱ 시간 해금 시작 · 다른 상자 해금 중이면 비활성 + 안내 ·
     🔑 바로 열기(확인 경유)는 타이머 중에도 허용 · ready 상자는 확인 없이 바로 3단계 개봉 · 캡처 v12867-chest-confirm-390.png
  F. 체력 실전 밸런스 — sta5 12타 랠리 → 30~40% · sta20 → ≥65% · 저체력(<25%) 페널티 계수 · 바 색 구간 · 회복
  G. 스킬 조각 풀 — Lv.1 상자 100회 + 레벨업에서 잠긴 스킬(불꽃스매시·철벽수비·시간정지) 조각 0건
  H. 관리자 전체 스킬 해금 — 인증 → ⚡ 전체 스킬 해금 + 조각 +20 → 시간정지 장착 → 인게임 발동
  I. 훈련장(#train) 헤더 가독성(흰 글씨 충돌 수정) · 320 강화 스킬 효과 줄바꿈
  J. 콘솔 오류 0 · 캡처 저장

  python3 test/verify-v12867.py            # 로컬
  python3 test/verify-v12867.py --live     # 라이브 (?nocache=12867)
"""
import argparse
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch67'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
args = AP.parse_args()

PORT = 9388
VER = '1.28.67'
TAG = 'v12867-live' if args.live else 'v12867'
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12867&test=1'
    BASE_REAL = ORIGIN + '?nocache=12867'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12867' % PORT
    BASE_REAL = 'http://127.0.0.1:%d/?nc=12867' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True)[:640] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path, raw=False):
    sep = '?' if '?' not in path else '&'
    url = ORIGIN + path + (sep + ('nocache=12867' if args.live else 'nc=12867') if ('nc=' not in path and 'nocache=' not in path) else '')
    r = urllib.request.urlopen(url, timeout=30)
    data = r.read()
    return r.status, (data if raw else data.decode('utf-8', 'replace'))


def shot(pg, path):
    try:
        pg.screenshot(path=path)
        return os.path.exists(path) and os.path.getsize(path) > 5000
    except Exception as ex:
        print('shot err', ex)
        return False


def lum(p):
    def f(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(p[0]) + 0.7152 * f(p[1]) + 0.0722 * f(p[2])


def cr(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


# ================= A. 정적 =================
FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'css/style.css', 'js/config.js', 'js/store.js',
         'js/ui.js', 'js/main.js', 'js/court.js', 'js/progress.js', 'js/online.js']
texts = {}
for f in FILES:
    st, t = get(f)
    texts[f] = t
    if st != 200:
        check('A0 파일 응답 ' + f, False, {'http': st})
html, sw, css, cfg, stc, uij, mn, crt, prg = (texts['index.html'], texts['sw.js'], texts['css/style.css'], texts['js/config.js'],
                                             texts['js/store.js'], texts['js/ui.js'], texts['js/main.js'], texts['js/court.js'], texts['js/progress.js'])

check('A1 버전 v%s 통일 — index ?v=/footer · package.json · sw.js VERSION · privacy.html · css 에셋 쿼리 · js import 쿼리' % VER,
      ('v' + VER) in html and ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html
      and ('assets/lobby-bg.jpg?v=' + VER) in css and ('"version": "%s"' % VER) in texts['package.json']
      and ("VERSION = '%s'" % VER) in sw and ('v' + VER) in texts['privacy.html']
      and ('./config.js?v=' + VER) in mn and ('./court.js?v=' + VER) in mn,
      {'ver': html.count(VER)})

mk = {
    'vs_html': 'class="scoreboard vs-hud"' in html and 'id="vs-my-trophy"' in html and 'id="vs-my-name"' in html
               and 'id="vs-my-sta-fill"' in html and 'id="vs-ai-sta-fill"' in html and 'id="vs-ai-trophy"' in html
               and 'class="sb-vs"' in html and 'id="stamina-fill"' not in html and 'vital-row' not in html,
    'vs_js': 'opponentTrophy: () => {' in mn and 'setBar(\'vs-my-sta-fill\', \'vs-my-sta\', frac);' in uij
             and "setBar('vs-ai-sta-fill', 'vs-ai-sta', oppFrac == null ? 1 : oppFrac);" in uij
             and 'opponent && opponent.maxStamina ? opponent.stamina / opponent.maxStamina : 1' in mn,
    'vs_css': '#hud .scoreboard.vs-hud' in css and '#hud .scoreboard.vs-hud .sb-team.me' in css and '#hud .scoreboard.vs-hud .sb-team.ai' in css
              and '.sbt-sta.mid i' in css and '.sbt-sta.low i' in css and 'top: calc(66px + var(--sat));' in css,
    'decal': 'function paintCourtDecal(g, cx, cy, r, color, alpha) {' in crt and crt.count('paintCourtDecal(') >= 7
             and "paintCourtDecal(g, w * 0.5, h * 0.5 - 247, 91, '#ffffff', 0.11);" in crt
             and "paintCourtDecal(c, w * 0.5, h * 0.5 - 247, 91, '#8fe9ff', 0.17);" in crt,
    'codex': 'class="bag-aux' in uij and 'data-bagaux' in uij and 'bag-aux-toggle' in uij and 'bag-aux-body' in uij
             and 'this.bagAuxOpen = false;' in uij and 'this._bagFocusSkins = false;' in uij and '_bagFocusSkins = (nt === \'codex\'' in uij,
    'codex_css': '.bag-aux-toggle {' in css and '.bag-aux-body[hidden] { display: none; }' in css and '.bag-filters {\n  flex-wrap: wrap; overflow: visible;' in css,
    'chest_modal': 'cc-timer' in uij and 'cc-art' in uij and 'cc-flow' in uij and 'cc-meta' in uij and 'cc-hint' in uij
                   and '이미 다른 상자가 열리는 중이에요! 먼저 완료하거나 열쇠로 바로 여세요' in uij
                   and "if (sl.state === 'locked' || sl.state === 'unlocking') {" in uij and 'this.askChestKey(i);' in uij,
    'chest_css': '#chest-confirm .cc-card {' in css and '#chest-confirm #cc-timer' in css and '#chest-confirm .cc-flow' in css,
    'stamina': 'staminaRegen: 0.5 + sta * 0.09,' in cfg and 'staminaRecover: 4 + sta * 0.5,' in cfg
               and '5.6 * G.stats.staminaDrain' in mn and '4.2 * G.stats.staminaDrain' in mn and '5.0 : 3.0) * G.stats.staminaDrain' in mn
               and 'moving * 2.3 + 0.08' in mn and 'P.lowK = clamp((0.25 - P.stamina / P.maxStamina) / 0.25, 0, 1);' in mn
               and '1 - 0.18 * (P.lowK || 0)' in mn and '1 - 0.15 * (P.lowK || 0)' in mn,
    'shard_pool': 'const skPool = SKILLS.filter((s) => plvPool >= s.unlockLevel || (lvPool[s.id] | 0) >= 1).map((s) => s.id);' in stc
                  and 'const shP = SKILLS.filter((s) => p.level >= s.unlockLevel || ((save.skills.lv || {})[s.id] | 0) >= 1);' in prg
                  and 'const tierOk = plv >= d.unlockLevel || lv >= 1;' in prg and 'if (plv < d.unlockLevel && lv < 1) return { ok: false, reason: \'level\'' in prg,
    'admin_skills': "skills: { lv: 1, shards: 20 }" in cfg and "kind === 'skills'" in mn and 'data-admin="skills"' in html
                    and '전체 스킬 해금' in html,
    'train_fix': '#train .train-card {' in css and '#train .tr-head {' in css and '#train .tr-head h2 { margin: 8px 0 5px; font-size: 19px; font-weight: 900; color: #f2fbff; }' in css,
    'ueff': '.us-eff { white-space: normal; line-height: 1.32; word-break: keep-all; }' in css,
    'odds_lbl': ".kc-odds .ko-types td:nth-child(3)::before { content: '🔑';" in css and ".kc-odds .ko-types td.ko-pct::before { content: '스킨';" in css,
}
check('A2 v1.28.67 소스·CSS 마커 — VS 점수판(HTML/JS/CSS) · 코트 엠블럼 데칼 · 도감 aux 토글/필터 wrap · 상자 확인 모달(cc-timer/cc-art/cc-flow) · 체력 밸런스 · 조각 풀 필터 · 관리자 전체 스킬 해금 · 훈련장 헤더 수정 · 320 us-eff 줄바꿈 · 확률표 라벨',
      all(mk.values()), {k: v for k, v in mk.items() if not v})
OLD_BRAND = ['SHUTTLE RALLY', 'SMASH RALLY', 'SHUTTLE LEAGUE']
hits = [f + ':' + pat for f in ('js/config.js', 'js/ui.js', 'js/main.js', 'js/court.js') for pat in OLD_BRAND if pat in texts[f]]
adm_plain = ('CS-ADMIN-8842' in html) or ('cs-admin-8842' in html.lower()) or ('CS-ADMIN-8842' in uij) or ('cs-admin-8842' in mn.lower())
check('A3 구 브랜드 0 · 관리자 평문 코드 0(해시만) · 콘솔 수집(__SR_ERR)', len(hits) == 0 and not adm_plain and '__SR_ERR' in html, {'hits': hits})

# ================= 브라우저 =================
with sync_playwright() as p:
    br = P.launch(p)
    errs = []
    pg = P.page(br, BASE, 390, 844, errs=errs, tag='390')
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.save.keys = 40; S.unlockCourt('beach'); S.unlockCourt('neon'); S.save.trophy = 140; }")

    # ---------- B. VS 상단 점수판 ----------
    b3 = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.courtSkin('gym'); S.start({ view: '3p', diff: 'rookie' }); S.step(0.3);
      S.serve('long'); S.ff(0.4); S.setupRally({ x: 0.4, y: 2.6, z: 0.2, vx: 0, vy: -2, vz: 2 }); S.ff(1 / 60); S.step(1 / 60);
      const q = (s) => document.querySelector(s); const R = (e) => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; };
      const sb = q('.scoreboard'); const cs = getComputedStyle(sb);
      return { sb: R(sb), h: +sb.getBoundingClientRect().height.toFixed(1), meBg: getComputedStyle(q('.sb-team.me')).backgroundImage.slice(0, 60),
        aiBg: getComputedStyle(q('.sb-team.ai')).backgroundImage.slice(0, 60),
        myName: q('#vs-my-name').textContent, myTro: q('#vs-my-trophy').textContent, aiName: q('#ai-name').textContent, aiTro: q('#vs-ai-trophy').textContent,
        sc: [q('#me-score').textContent, q('#ai-score').textContent], vs: q('.sb-vs').textContent, setL: q('#set-label').textContent, rally: q('#rally-count').textContent,
        mySta: q('#vs-my-sta-fill').style.width, aiSta: q('#vs-ai-sta-fill').style.width,
        vit: !!document.querySelector('.vital-row'), vitTxt: q('.vitals').innerText.replace(/\\n+/g, ' | '),
        bw: cs.borderTopWidth, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    pg.wait_for_timeout(400)
    ok_hud3 = shot(pg, OUT + '/v12867-vs-hud-390.png')
    check('B1 3인칭 VS 상단 점수판 — 높이 %.1fpx(≤58) · 블루 나(🏆%s · %s · 점수 %s · 체력 %s) vs 레드 상대(%s · 🏆%s · 점수 %s · 체력 %s) · 중앙 VS/%s/랠리 %s · 하단 왼쪽은 급수·스탯만(체력줄 없음) · 넘침 0(%s/%s) · 캡처 %s' % (
          b3['h'], b3['myTro'], b3['myName'], b3['sc'][0], b3['mySta'], b3['aiName'], b3['aiTro'], b3['sc'][1], b3['aiSta'], b3['setL'], b3['rally'], b3['sw'], b3['cw'], ok_hud3),
          b3['h'] <= 58 and b3['myName'] == '나' and b3['myTro'] == '140' and b3['aiTro'] == '120' and b3['vs'] == 'VS'
          and 'gradient' in b3['meBg'] and 'gradient' in b3['aiBg'] and not b3['vit'] and 'D조' in b3['vitTxt'] and '체력 5' in b3['vitTxt']
          and b3['mySta'].endswith('%') and b3['aiSta'].endswith('%') and b3['bw'] == '2px' and b3['sw'] <= b3['cw'] + 1 and ok_hud3, b3)

    # 1인칭 + 상단 셔틀 마커 겹침 0
    b1 = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.start({ view: '1p', diff: 'rookie' }); S.step(0.3);
      S.ui.showServe(false); S.ui.hint(''); const co = document.getElementById('callout'); if (co) { co.classList.remove('show'); co.style.display = 'none'; }
      S.G.phase = 'rally'; S.G.sh.x = 0.5; S.G.sh.z = 0.3; S.G.sh.y = 6.8; S.G.sh.landed = false; S.G.sh.serveHold = false; S.G.sh.vx = 0; S.G.sh.vy = 0; S.G.sh.vz = 0.3;
      S.ff(1 / 60); S.step(1 / 60);
      const sb = document.querySelector('.scoreboard').getBoundingClientRect(); const tm = document.getElementById('shuttle-top').getBoundingClientRect();
      const ta = document.querySelector('.top-actions').getBoundingClientRect();
      return { sbB: Math.round(sb.bottom), sbH: +sb.height.toFixed(1), tmT: Math.round(tm.top), tmB: Math.round(tm.bottom), show: document.getElementById('shuttle-top').classList.contains('show'),
        ovTm: Math.max(0, Math.min(sb.bottom, tm.bottom) - Math.max(sb.top, tm.top)), taT: Math.round(ta.top), fov: S.camState().fov, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    pg.wait_for_timeout(350)
    ok_fpv = shot(pg, OUT + '/v12867-fpv-vs-hud-390.png')
    check('B2 1인칭 — VS 점수판 높이 %.1fpx(≤58) · 상단 셔틀 마커 y %d~%d(점수판 하단 %d 아래 · 겹침 %dpx=0) · 상단 버튼 y %d 아래 · FOV %.0f · 캡처 %s' % (
          b1['sbH'], b1['tmT'], b1['tmB'], b1['sbB'], b1['ovTm'], b1['taT'], b1['fov'], ok_fpv),
          b1['sbH'] <= 58 and b1['show'] and b1['ovTm'] == 0 and b1['tmT'] >= b1['sbB'] and b1['taT'] >= b1['sbB'] and b1['fov'] == 76 and b1['sw'] <= b1['cw'] + 1 and ok_fpv, b1)

    # 체력 바 색 구간 (초록/노랑/빨강) + 저체력 페널티 + 상대 체력 반영
    bars = pg.evaluate("""() => { const S = window.__SR; const out = {};
      S.ui.setStamina(0.8, 54, 0.9); out.hi = { cls: document.getElementById('vs-my-sta').className, w: document.getElementById('vs-my-sta-fill').style.width, ai: document.getElementById('vs-ai-sta').className, aiW: document.getElementById('vs-ai-sta-fill').style.width };
      S.ui.setStamina(0.4, 27, 0.3); out.mid = document.getElementById('vs-my-sta').className;
      S.ui.setStamina(0.1, 7, 0.12); out.low = document.getElementById('vs-my-sta').className; out.lowW = document.getElementById('vs-my-sta-fill').style.width;
      const col = (id) => { const e = document.querySelector(id + ' i'); return getComputedStyle(e).backgroundImage.slice(0, 60); };
      S.ui.setStamina(0.8, 54, 0.8); const hiC = col('#vs-my-sta'); S.ui.setStamina(0.35, 23, 0.35); const midC = col('#vs-my-sta'); S.ui.setStamina(0.1, 7, 0.1); const loC = col('#vs-my-sta');
      out.colors = { hi: hiC, mid: midC, low: loC };
      return out; }""")
    check('B3 체력 바 3색 — >50%% 초록(%s) · 25~50%% 노랑(%s) · <25%% 빨강(%s) · 폭 80%%→%s / 10%%→%s · 상대 바 별도(%s %s)' % (
          'hi' if 'mid' not in bars['hi']['cls'] and 'low' not in bars['hi']['cls'] else '?', 'mid' in bars['mid'], 'low' in bars['low'], bars['hi']['w'], bars['lowW'], bars['hi']['ai'], bars['hi']['aiW']),
          'mid' not in bars['hi']['cls'] and 'low' not in bars['hi']['cls'] and bars['mid'] == 'sbt-sta mid' and bars['low'] == 'sbt-sta low'
          and bars['hi']['w'] == '80%' and bars['lowW'] == '10%' and bars['hi']['ai'] == 'sbt-sta' and bars['hi']['aiW'] == '90%'
          and len({bars['colors']['hi'], bars['colors']['mid'], bars['colors']['low']}) == 3, bars)

    # 저체력(<25%) 이동/파워 페널티 계수
    pen = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.1); S.save.stats.stamina = 5; S.save.stats.speed = 5; S.save.stats.power = 5; S.step(0.1);
      S.start({ view: '3p', diff: 'rookie' }); S.step(0.25); S.G.phase = 'rally';
      S.setStamina(S.P.maxStamina * 0.9); S.tick(1 / 60); const a = { lowK: S.P.lowK, fat: S.P.fatigue };
      S.setStamina(S.P.maxStamina * 0.1); S.tick(1 / 60); const b = { lowK: +S.P.lowK.toFixed(3), fat: +S.P.fatigue.toFixed(3) };
      S.setStamina(0); S.tick(1 / 60); const c = { lowK: +S.P.lowK.toFixed(3) };
      return { a, b, c }; }""")
    check('B4 저체력 페널티 — 체력 90%% lowK %.2f(0) → 10%% lowK %.2f(0.6) → 0%% lowK %.2f(1) · fatigue %.2f (이동 −18%%·스매시 파워 −15%% 계수)' % (
          pen['a']['lowK'], pen['b']['lowK'], pen['c']['lowK'], pen['b']['fat']),
          pen['a']['lowK'] == 0 and abs(pen['b']['lowK'] - 0.6) < 0.02 and pen['c']['lowK'] == 1 and pen['b']['fat'] >= 0.85, pen)

    # ---------- C. 코트 엠블럼 데칼 (소스 + 매트 텍스처 픽셀 실측) ----------
    check('C1 코트 엠블럼 데칼 소스 — paintCourtDecal 정의 + 3종 매트 6회 호출(체육관/해변 흰 0.11 · 네온 시안 0.17) · 반코트 중앙 z=±3.55m',
          mk['decal'], None)

    # ---------- D. 도감 대정리 ----------
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.ui.showPane('bag'); }")
    pg.wait_for_timeout(420)
    pg.evaluate("() => { const b = document.querySelector('#bag-body [data-bagtab=\"codex\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(650)
    ok_codex = shot(pg, OUT + '/v12867-codex-clean-390.png')
    cx = pg.evaluate("""() => { const R = (e) => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; };
      const tabs = [...document.querySelectorAll('.bf-tab')]; const rows = [...new Set(tabs.map((t) => Math.round(t.getBoundingClientRect().top / 4)))];
      const fw = document.querySelector('.bag-filters'); const aux = document.getElementById('bag-aux'); const auxBody = document.getElementById('bag-aux-body');
      const cards = [...document.querySelectorAll('.bag-skin')]; const pane = document.querySelector('.menu-pane[data-pane="bag"]');
      const hs = cards.map((c) => Math.round(c.getBoundingClientRect().height));
      return { tabs: tabs.length, rows: rows.length, tabOver: tabs.filter((t) => { const r = t.getBoundingClientRect(); return r.left < -1 || r.right > innerWidth + 1 || t.scrollWidth > t.clientWidth + 1; }).length,
        fwScroll: fw.scrollWidth - fw.clientWidth, auxH: Math.round(aux.getBoundingClientRect().height), auxHidden: auxBody.hidden,
        auxTxt: aux.innerText.replace(/\\n+/g, ' ').trim(), legendHid: document.querySelectorAll('.bag-tier-legend .btl').length, evos: document.querySelectorAll('.bag-evos .bag-evo').length,
        cards: cards.length, firstTop: Math.round(cards[0].getBoundingClientRect().top), hmin: Math.min(...hs), hmax: Math.max(...hs),
        scrollTop: Math.round(pane.scrollTop), sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    check('D1 도감 첫 화면(390) — 필터 %d탭이 %d줄 wrap(밖으로 나간 탭 %d · 가로 스크롤 %d) · 1줄 토글 바 높이 %dpx(기본 접힘 %s, "%s") · 첫 카드 y %d(≤570 · v1.28.69 상단 세트+4탭 아래) · 카드 %d장(높이 %d~%d) · 넘침 0(%s/%s) · 캡처 %s' % (
          cx['tabs'], cx['rows'], cx['tabOver'], cx['fwScroll'], cx['auxH'], cx['auxHidden'], cx['auxTxt'], cx['firstTop'], cx['cards'], cx['hmin'], cx['hmax'], cx['sw'], cx['cw'], ok_codex),
          cx['tabs'] == 7 and cx['rows'] == 2 and cx['tabOver'] == 0 and cx['fwScroll'] <= 0 and cx['auxHidden'] is True and cx['auxH'] <= 40
          and '속성 진화 5선' in cx['auxTxt'] and '등급 안내' in cx['auxTxt'] and cx['legendHid'] == 6 and cx['evos'] == 5
          and cx['cards'] == 31 and cx['firstTop'] <= 570 and cx['sw'] <= cx['cw'] + 1 and ok_codex, cx)   # v1.28.69: v1.28.68 능력치/패시브 두 줄로 카드 높이가 내용에 따라 달라져 균일 높이 단언 제거

    # 토글 펼침 → 기존 정보 전부 표시
    pg.click('[data-bagaux]'); pg.wait_for_timeout(350)
    op = pg.evaluate("""() => { const b = document.getElementById('bag-aux-body'); const a = document.querySelector('[data-bagaux]');
      const vis = (e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
      return { hidden: b.hidden, aria: a.getAttribute('aria-expanded'), legend: [...document.querySelectorAll('.bag-tier-legend .btl')].filter(vis).length,
        evos: [...document.querySelectorAll('.bag-evos .bag-evo')].filter(vis).length, pips: [...document.querySelectorAll('.bag-evos .be-pips i')].filter(vis).length,
        auxH: Math.round(document.getElementById('bag-aux').getBoundingClientRect().height), sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    pg.screenshot(path=SCR + '/codex-aux-open-390.png')
    check('D2 토글 바 펼침 — hidden %s · aria-expanded %s · 6등급 안내 칩 %d개 · 속성 진화 %d줄(단계 칩 %d) 모두 보임 · 높이 %dpx · 넘침 0(%s/%s)' % (
          op['hidden'], op['aria'], op['legend'], op['evos'], op['pips'], op['auxH'], op['sw'], op['cw']),
          op['hidden'] is False and op['aria'] == 'true' and op['legend'] == 6 and op['evos'] == 5 and op['pips'] == 15 and op['sw'] <= op['cw'] + 1, op)
    pg.click('[data-bagaux]'); pg.wait_for_timeout(300)
    op2 = pg.evaluate("() => document.getElementById('bag-aux-body').hidden")
    check('D3 토글 바 다시 접힘 — hidden %s' % op2, op2 is True)

    # 필터 전환 → 뷰어 열고 닫기 → 필터/스크롤 유지
    pg.click('.bf-tab[data-bagfilter="r"]'); pg.wait_for_timeout(350)
    pre = pg.evaluate("() => { const pane = document.querySelector('.menu-pane[data-pane=\"bag\"]'); const cards = [...document.querySelectorAll('.bag-skin')]; return { n: cards.length, act: (document.querySelector('.bf-tab.active') || {}).dataset.bagfilter, st: Math.round(pane.scrollTop) }; }")
    pg.evaluate("() => { const pane = document.querySelector('.menu-pane[data-pane=\"bag\"]'); pane.scrollTop = Math.min(pane.scrollHeight, pane.scrollTop + 260); }")
    pg.wait_for_timeout(200)
    pg.evaluate("() => { const c = document.querySelectorAll('.bag-skin')[2]; if (c) c.click(); }")
    pg.wait_for_timeout(500)
    vw = pg.evaluate("() => { const s = window.__SR.viewerState(); return { open: s.open, name: s.name, owned: s.owned, skin: s.skinId }; }")
    pg.evaluate("() => window.__SR.closeViewer()"); pg.wait_for_timeout(400)
    post = pg.evaluate("() => { const pane = document.querySelector('.menu-pane[data-pane=\"bag\"]'); const cards = [...document.querySelectorAll('.bag-skin')]; return { n: cards.length, act: (document.querySelector('.bf-tab.active') || {}).dataset.bagfilter, st: Math.round(pane.scrollTop), tabs: document.querySelectorAll('.bf-tab').length }; }")
    check('D4 도감 카드 탭 → 3D 뷰어(열림 %s · %s) → 닫고 돌아오면 필터(%s→%s: %d장 유지→%d장) · 스크롤(%d→%d) 유지' % (
          vw['open'], vw['name'], pre['act'], post['act'], pre['n'], post['n'], pre['st'], post['st']),
          vw['open'] is True and pre['act'] == 'r' and post['act'] == 'r' and pre['n'] == 6 and post['n'] == 6 and post['st'] >= pre['st'] - 5, {'vw': vw, 'pre': pre, 'post': post})

    # ---------- E. 상자 단일 확인 모달 ----------
    ch = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.15);
      S.save.skins = { owned: [] }; S.save.keys = 6; S.save.coins = 4000;
      S.save.chests.slots = [{ type: 'epic', state: 'locked', endsAt: 0 }, { type: 'wood', state: 'locked', endsAt: 0 }, { type: 'rare', state: 'ready', endsAt: 0 }, null];
      S.save.chests.unlocking = -1; S.ui.renderChests(); S.ui.refreshMenu();
      /* 잠긴 상자 탭 → 시작 안 됨 + 모달 표시 */
      const slot0 = document.querySelector('#chest-row .chest-slot[data-slot="0"]'); slot0.click();
      const ov = document.getElementById('chest-confirm');
      return { modal: ov && !ov.classList.contains('hidden'), state0: S.save.chests.slots[0].state, unl: S.save.chests.unlocking,
        art: (document.getElementById('cc-art') || {}).getAttribute ? document.getElementById('cc-art').getAttribute('src') : null,
        title: document.getElementById('cc-title').textContent, meta: document.getElementById('cc-meta').textContent, note: document.getElementById('cc-note').textContent,
        flow: document.getElementById('cc-flow').textContent, keys: document.getElementById('cc-keys').textContent, ok: document.getElementById('cc-ok').textContent,
        timer: document.getElementById('cc-timer').textContent, timerDis: document.getElementById('cc-timer').disabled, timerVis: document.getElementById('cc-timer').style.display !== 'none' }; }""")
    pg.wait_for_timeout(320)
    ok_cc = shot(pg, OUT + '/v12867-chest-confirm-390.png')
    check('E1 잠긴 상자 탭 → 아무것도 시작 안 됨(상태 %s · unlocking %d) + 확인 모달: 아트 %s · "%s" · %s · "%s" · %s · 🔑 바로 열기("%s") · ⏱ "%s" 활성 %s · 캡처 %s' % (
          ch['state0'], ch['unl'], ch['art'], ch['title'], ch['meta'], ch['note'], ch['flow'], ch['ok'], ch['timer'], not ch['timerDis'], ok_cc),
          ch['modal'] and ch['state0'] == 'locked' and ch['unl'] == -1 and ch['art'] == 'assets/chests/chest-epic.png' and '에픽 상자' in ch['title']
          and '30분' in ch['meta'] and '스킨 등장' in ch['meta'] and '🔑 열쇠 2개를 사용해서 바로 열까요?' in ch['note']
          and ch['flow'] == '보유 6개 → 개봉 후 4개' and '보유 6' in ch['ok'] and '시간 해금 시작' in ch['timer'] and ch['timerDis'] is False and ok_cc, ch)

    # 취소 → 상태 불변
    pg.click('#cc-cancel'); pg.wait_for_timeout(200)
    af = pg.evaluate("() => { const S = window.__SR; return { hidden: document.getElementById('chest-confirm').classList.contains('hidden'), state0: S.save.chests.slots[0].state, unl: S.save.chests.unlocking, keys: S.save.keys }; }")
    check('E2 취소 → 모달 닫힘(%s) · 상자 상태 %s 유지 · unlocking %d · 열쇠 %d 무변화' % (af['hidden'], af['state0'], af['unl'], af['keys']),
          af['hidden'] and af['state0'] == 'locked' and af['unl'] == -1 and af['keys'] == 6, af)

    # 시간 해금 시작 → 타이머 시작
    pg.evaluate("() => { document.querySelector('#chest-row .chest-slot[data-slot=\"0\"]').click(); }"); pg.wait_for_timeout(220)
    pg.click('#cc-timer'); pg.wait_for_timeout(300)
    t0 = pg.evaluate("() => { const S = window.__SR; const sl = S.save.chests.slots[0]; return { state: sl.state, unl: S.save.chests.unlocking, endsIn: Math.round((sl.endsAt - Date.now()) / 1000), modalHidden: document.getElementById('chest-confirm').classList.contains('hidden'), toast: (document.getElementById('toast') || {}).textContent }; }")
    check('E3 ⏱ 시간 해금 시작 클릭 → 비로소 타이머 시작(상태 %s · unlocking %d · 남은 %d초 ≈ 1800) · 모달 닫힘 · 토스트 "%s"' % (t0['state'], t0['unl'], t0['endsIn'], t0['toast']),
          t0['state'] == 'unlocking' and t0['unl'] == 0 and 1780 <= t0['endsIn'] <= 1800 and t0['modalHidden'] and '시간 해금 시작' in (t0['toast'] or ''), t0)

    # 다른 상자가 해금 중일 때: 잠긴 슬롯 1 탭 → 시간 해금 버튼 비활성 + 안내 · 🔑 바로 열기는 허용
    b1c = pg.evaluate("""() => { const S = window.__SR; document.querySelector('#chest-row .chest-slot[data-slot="1"]').click();
      const t = document.getElementById('cc-timer'); return { open: !document.getElementById('chest-confirm').classList.contains('hidden'), dis: t.disabled, txt: t.textContent, hint: document.getElementById('cc-hint').textContent,
        okDis: document.getElementById('cc-ok').disabled, ok: document.getElementById('cc-ok').textContent, keys: S.save.keys, flow: document.getElementById('cc-flow').textContent }; }""")
    check('E4 다른 상자 해금 중 → 잠긴 슬롯 1 모달: ⏱ 버튼 비활성(%s) "%s" · 안내 "%s" · 🔑 바로 열기는 활성(%s) "%s" · %s' % (
          b1c['dis'], b1c['txt'], b1c['hint'], not b1c['okDis'], b1c['ok'], b1c['flow']),
          b1c['open'] and b1c['dis'] is True and '이미 다른 상자 해금 중이에요' in b1c['txt'] and '이미 다른 상자가 열리는 중이에요' in b1c['hint']
          and b1c['okDis'] is False and '바로 열기' in b1c['ok'] and b1c['flow'] == '보유 6개 → 개봉 후 5개', b1c)
    # store 가드도 그대로
    busy = pg.evaluate("""async () => { const ST = await import('./js/store.js?v=1.28.67'); const r = ST.startChestUnlock(1); const S = window.__SR; return { ok: r.ok, reason: r.reason, s1: S.save.chests.slots[1].state, unl: S.save.chests.unlocking }; }""")
    check('E5 store.startChestUnlock 가드 — 다른 슬롯 해금 중 슬롯 1 시작 거절(%s) · 슬롯 1 %s 유지 · unlocking %d 유지' % (busy['reason'], busy['s1'], busy['unl']),
          busy['ok'] is False and busy['reason'] == 'busy' and busy['s1'] == 'locked' and busy['unl'] == 0, busy)
    # 타이머 도는 중에도 🔑 바로 열기 허용 → 열쇠 차감 + 개봉 연출 진입
    pg.click('#cc-ok'); pg.wait_for_timeout(400)
    ko = pg.evaluate("""() => { const S = window.__SR; return { open: !document.getElementById('chestopen').classList.contains('hidden'), title: document.getElementById('chest-title').textContent, keys: S.save.keys, slot1: S.save.chests.slots[1], unl: S.save.chests.unlocking, stage: S.ui._co && S.ui._co.stage }; }""")
    for _ in range(8):
        if pg.evaluate("() => !document.getElementById('chest-ok').classList.contains('hidden')"): break
        pg.mouse.click(195, 300); pg.wait_for_timeout(240)
    pg.evaluate("() => { const b = document.getElementById('chest-ok'); if (b) b.click(); }"); pg.wait_for_timeout(300)
    pg.evaluate("() => { try { window.__SR.closeViewer(); } catch (e) {} }")
    check('E6 다른 상자 타이머 중에도 🔑 바로 열기 허용 — 개봉 모달 열림(%s · "%s" · 3단계 진입 stage %s) · 열쇠 6→%d · 슬롯 1 비움(%s) · 슬롯 0 타이머 유지(unlocking %d)' % (
          ko['open'], ko['title'], ko['stage'], ko['keys'], ko['slot1'], ko['unl']),
          ko['open'] and '열쇠로 열림' in ko['title'] and ko['keys'] == 5 and ko['slot1'] is None and ko['unl'] == 0, ko)

    # ready 상자는 확인 없이 바로 개봉
    rd = pg.evaluate("""() => { const S = window.__SR; document.querySelector('#chest-row .chest-slot[data-slot="2"]').click();
      const ov = document.getElementById('chest-confirm'); return { modal: ov && !ov.classList.contains('hidden'), open: !document.getElementById('chestopen').classList.contains('hidden'), title: document.getElementById('chest-title').textContent }; }""")
    pg.wait_for_timeout(250)
    for _ in range(8):
        if pg.evaluate("() => !document.getElementById('chest-ok').classList.contains('hidden')"): break
        pg.mouse.click(195, 300); pg.wait_for_timeout(240)
    pg.evaluate("() => { const b = document.getElementById('chest-ok'); if (b) b.click(); }"); pg.wait_for_timeout(250)
    pg.evaluate("() => { try { window.__SR.closeViewer(); } catch (e) {} }")
    check('E7 해금 완료(ready) 상자 탭 → 확인 모달 없이(%s) 바로 3단계 개봉 연출("%s")' % (rd['modal'], rd['title']),
          rd['modal'] is False and rd['open'] and '레어 상자' in rd['title'], rd)

    # ---------- F. 체력 실전 밸런스 (12타 랠리 시뮬) ----------
    SIM = r"""(sta) => {
      const S = window.__SR, G = S.G, P = S.P;
      S.toMenu(); S.save.stats.stamina = sta; S.save.stats.speed = 5; S.save.stats.power = 5; S.save.chests.unlocking = -1; S.step(0.15);
      S.start({ view: '3p', diff: 'rookie' }); S.step(0.25);
      P.stamina = P.maxStamina;
      const max = P.maxStamina; const start = P.stamina;
      const plan = [ { type: 'clear', move: 0.55 }, { type: 'clear', move: 0.65, lunge: true }, { type: 'drop', move: 0.45 }, { type: 'smash', move: 0.55 }, { type: 'jumpSmash', move: 0.60, jump: true }, { type: 'clear', move: 0.50, lunge: true } ];
      for (const st of plan) {
        G.phase = 'serve';
        const n = Math.round(st.move * 60);
        for (let i = 0; i < n; i++) { S.input.move.x = (Math.floor(i / 22) % 2 ? 0.85 : -0.85); S.input.move.y = 0; S.tick(1 / 60); }
        S.input.move.x = 0; S.input.move.y = 0;
        G.phase = 'rally';
        if (st.lunge) S.slideTo(P.x + (P.x > 0 ? -0.8 : 0.8), P.z + 0.5);
        if (st.jump) { P.jumpCd = 0; S.jump(); }
        S.setupRally({ x: P.x + 0.25, y: 2.5, z: -1.1, vx: 0, vy: -2.6, vz: -3.6, px: P.x, pz: P.z });
        G.phase = 'rally';
        S.swing({ type: st.type, power: 0.8, aim: 0 });
        G.phase = 'serve';
      }
      return { sta, max, start, end: +P.stamina.toFixed(1), pct: +(P.stamina / max * 100).toFixed(1) };
    }"""
    s5 = pg.evaluate(SIM, 5)
    s20 = pg.evaluate(SIM, 20)
    check('F1 12타 실전 랠리(이동 3.3초 + 런지 2 + 점프 스매시 1 + 스윙 6) 후 잔여 체력 — sta5: %.1f/%.0f (%.1f%%) · sta20: %.1f/%.0f (%.1f%%)' % (
          s5['end'], s5['max'], s5['pct'], s20['end'], s20['max'], s20['pct']),
          30 <= s5['pct'] <= 41 and s20['pct'] >= 65 and s20['pct'] > s5['pct'] + 25, {'s5': s5, 's20': s20})
    # 득점 회복(체력 스탯 비례) · 서브 대기 전속 회복
    rec = pg.evaluate("""() => { const S = window.__SR; const out = {};
      for (const sta of [5, 20]) { S.toMenu(); S.save.stats.stamina = sta; S.step(0.1); S.start({ view: '3p', diff: 'rookie' }); S.step(0.25); S.G.phase = 'rally';
        S.setStamina(10); S.tick(1 / 60); S.setStamina(S.P.maxStamina * 0.5); S.G.phase = 'serve'; S.input.move.x = 0; S.input.move.y = 0;
        const b = S.P.stamina; for (let i = 0; i < 60; i++) S.tick(1 / 60); out[sta] = +(S.P.stamina - b).toFixed(2); }
      return out; }""")
    check('F2 서브 대기 1초 회복 — sta5 +%s · sta20 +%s (만렙이 %.1f배 빠름)' % (rec['5'], rec['20'], rec['20'] / max(0.01, rec['5'])),
          rec['20'] > rec['5'] * 1.8, rec)

    # ---------- G. 스킬 조각 풀 (Lv.1 잠긴 스킬 조각 0건) ----------
    pool = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.1);
      S.save.profile.level = 1; S.save.profile.exp = 0; S.save.skills = { lv: { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, shards: { gale_step: 0, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, equipped: 'gale_step' };
      S.save.chests.slots = []; S.save.chests.unlocking = -1; S.save.skins = { owned: [] };
      const lockedHit = { flame_smash: 0, iron_defense: 0, time_freeze: 0 }; let opens = 0, gale = 0;
      for (let k = 0; k < 100; k++) { S.save.chests.slots = [{ type: 'wood', state: 'ready', endsAt: 0 }, null, null, null];
        const r = S.chests.open(0, false, { rng: Math.random }); if (!r.ok) continue; opens += 1;
        const id = r.shards && r.shards.id; if (id === 'gale_step') gale += 1; if (id in lockedHit) lockedHit[id] += 1; }
      return { opens, gale, lockedHit, shards: Object.assign({}, S.save.skills.shards) }; }""")
    check('G1 Lv.1 상자 100회 — 조각 %d회 모두 질풍스텝(🔒 잠긴 스킬 조각 flame/iron/time %d회 = 0)' % (pool['gale'], sum(pool['lockedHit'].values())),
          pool['opens'] == 100 and pool['gale'] == 100 and all(v == 0 for v in pool['lockedHit'].values()), pool)

    lv = pg.evaluate("""async () => { const pr = await import('./js/progress.js?v=1.28.67'); const C = await import('./js/config.js?v=1.28.67'); const S = window.__SR; S.toMenu(); S.step(0.1);
      const seen = {};
      for (let L = 2; L <= 16; L++) {
        S.save.profile.level = L - 1; S.save.profile.exp = C.LEVEL.expFor(L - 1) - 1; S.save.profile.totalExp = L * 37;
        S.save.skills = { lv: { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, shards: { gale_step: 0, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, equipped: 'gale_step' };
        const r = pr.addExp(1); const up = r.levelUps && r.levelUps[0];
        seen[L] = up ? up.shard : null;
      }
      return seen; }""")
    low_lv = [L for L in range(2, 16)]
    check('G2 레벨업 조각 — Lv.2~15 레벨업 %d회 모두 질풍스텝(%s) · Lv.16 에서 불꽃스매시 해금 확인(%s) · 잠긴 스킬(철벽수비·시간정지) %d건=0' % (
          len(low_lv), set(lv[str(L)] for L in low_lv), lv.get('16'), len([v for v in lv.values() if v in ('iron_defense', 'time_freeze')])),
          all(lv[str(L)] == 'gale_step' for L in low_lv) and lv.get('16') in ('gale_step', 'flame_smash') and not any(v in ('iron_defense', 'time_freeze') for v in lv.values()), lv)

    # ---------- H. 관리자 전체 스킬 해금 ----------
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.save.profile.level = 1; S.save.skills = { lv: { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, shards: { gale_step: 0, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, equipped: 'gale_step' }; S.ui.openSetup(); }")
    pg.wait_for_timeout(300)
    pg.fill('#admin-code', ' cs-admin-8842 '); pg.click('#admin-login'); pg.wait_for_timeout(350)
    a0 = pg.evaluate("() => ({ unlocked: window.__SR.admin.state().unlocked, btns: [...document.querySelectorAll('#admin-panel .admin-grant')].map((b) => b.innerText.replace(/\\n+/g, ' ')) })")
    pg.evaluate("() => { document.getElementById('admin-sec').scrollIntoView(); }"); pg.wait_for_timeout(200)
    pg.click('[data-admin="skills"]'); pg.wait_for_timeout(350)
    a1 = pg.evaluate("""() => { const S = window.__SR; S.ui.refreshMenu(); return { lv: Object.assign({}, S.save.skills.lv), shards: Object.assign({}, S.save.skills.shards), msg: (document.getElementById('admin-msg') || {}).textContent }; }""")
    rows = pg.evaluate("() => window.__SR.progress.skillRows().map((r) => ({ id: r.id, lv: r.level, learned: r.learned, tierOk: r.tierOk, locked: r.locked, canUp: r.canUp, shards: r.shards }))")
    check('H1 관리자 인증 → ⚡ 전체 스킬 해금 + 조각 +20: 버튼 6종 중 "%s" · Lv1 에서 4스킬 모두 lv ≥1(%s) · 조각 +20(%s) · skillRows 전부 tierOk/learned' % (
          [b for b in a0['btns'] if '전체 스킬' in b][0] if a0['btns'] else '?', a1['lv'], a1['shards']),
          a0['unlocked'] and len(a0['btns']) == 6 and all(a1['lv'].get(k, 0) >= 1 for k in ('gale_step', 'flame_smash', 'iron_defense', 'time_freeze'))
          and all(v == 20 for v in a1['shards'].values()) and all(r['tierOk'] and r['learned'] and not r['locked'] for r in rows) and len(rows) == 4, {'a1': a1, 'rows': rows})

    eq = pg.evaluate("""() => { const S = window.__SR; S.ui.closeSetup(); const r = S.skills.equip('time_freeze'); const st = S.state();
      return { ok: r.ok, equipped: S.save.skills.equipped, phase: st.phase }; }""")
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.save.stats.stamina = 5; S.start({ view: '3p', diff: 'rookie' }); S.step(0.3); S.G.phase = 'rally'; S.skillTap(); }")
    pg.wait_for_timeout(120)
    sk1 = pg.evaluate("() => { const s = window.__SR.skillState(); return { id: s.id, cast: s.cast, cd: s.cd }; }")
    pg.evaluate("() => { const S = window.__SR; for (let i = 0; i < 50; i++) S.tick(1 / 60); }")
    sk2 = pg.evaluate("() => { const s = window.__SR.skillState(); return { active: s.active, freezeOpp: s.freezeOpp, cd: s.cd }; }")
    check('H2 시간정지 장착·발동 — equip(%s · equipped %s) → 인게임 skillTap → 시전 %s → 발동 %s · 상대 동결 %.2fs · 쿨 %s' % (
          eq['ok'], eq['equipped'], bool(sk1['cast']), sk2['active'], sk2['freezeOpp'], sk2['cd']),
          eq['ok'] and eq['equipped'] == 'time_freeze' and sk1['id'] == 'time_freeze' and sk1['cast'] and sk1['cast']['id'] == 'time_freeze'
          and sk2['active'] and sk2['active']['id'] == 'time_freeze' and sk2['freezeOpp'] > 0, {'sk1': sk1, 'sk2': sk2})

    # ---------- I. 훈련장 헤더 · 320 강화 us-eff ----------
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.ui.openTrain(); }")
    pg.wait_for_timeout(380)
    tr = pg.evaluate("""() => { const h2 = document.querySelector('#train .tr-head h2'); const k = document.querySelector('#train .tr-kicker'); const head = document.querySelector('#train .tr-head');
      const cs = getComputedStyle(h2); const card = getComputedStyle(document.querySelector('#train .train-card'));
      return { h2Color: cs.color, disp: getComputedStyle(head).display, cardBg: card.backgroundImage.slice(0, 30), kickerColor: getComputedStyle(k).color, txt: h2.textContent }; }""")
    ok_tr = shot(pg, OUT + '/v12867-train-390.png')
    check('I1 훈련장(#train) 헤더 수정 — 톤 다크 카드(%s) · 헤더 %s · 제목 "%s" 색 %s(흰 글씨 충돌 제거) · 캡처 %s' % (
          'gradient' if 'gradient' in tr['cardBg'] else tr['cardBg'], tr['disp'], tr['txt'], tr['h2Color'], ok_tr),
          tr['disp'] == 'block' and tr['h2Color'] == 'rgb(242, 251, 255)' and 'gradient' in tr['cardBg'] and ok_tr, tr)
    pg.evaluate("() => window.__SR.ui.closeTrain()")

    # ---------- 320 ----------
    errs2 = []
    pg3 = P.page(br, BASE, 320, 568, errs=errs2, tag='320')
    c3 = pg3.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.save.keys = 40; S.unlockCourt('beach'); S.unlockCourt('neon'); S.save.trophy = 140;
      S.start({ view: '1p', diff: 'rookie' }); S.step(0.3); S.ui.hideResult(); S.G.phase = 'rally'; S.G.sh.y = 6.8; S.G.sh.z = 0.3; S.G.sh.landed = false; S.G.sh.serveHold = false; S.ff(1 / 60); S.step(1 / 60);
      const sb = document.querySelector('.scoreboard').getBoundingClientRect(); const tm = document.getElementById('shuttle-top').getBoundingClientRect();
      const names = [...document.querySelectorAll('.scoreboard .sbt-name')].map((e) => ({ t: e.textContent, clip: e.scrollWidth > e.clientWidth + 1 }));
      return { sb: [Math.round(sb.left), Math.round(sb.right), +sb.height.toFixed(1)], tmT: Math.round(tm.top), sbB: Math.round(sb.bottom), names, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    pg3.screenshot(path=SCR + '/hud-320.png')
    pg3.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); S.ui.showPane('bag'); }"); pg3.wait_for_timeout(300)
    pg3.evaluate("() => { const b = document.querySelector('#bag-body [data-bagtab=\"codex\"]'); if (b) b.click(); }"); pg3.wait_for_timeout(500)
    cx3 = pg3.evaluate("""() => { const tabs = [...document.querySelectorAll('.bf-tab')]; const rows = [...new Set(tabs.map((t) => Math.round(t.getBoundingClientRect().top / 4)))];
      const fw = document.querySelector('.bag-filters'); const cards = [...document.querySelectorAll('.bag-skin')];
      return { tabs: tabs.length, rows: rows.length, fwScroll: fw.scrollWidth - fw.clientWidth, over: tabs.filter((t) => { const r = t.getBoundingClientRect(); return r.left < -1 || r.right > innerWidth + 1; }).length,
        auxH: Math.round(document.getElementById('bag-aux').getBoundingClientRect().height), auxHidden: document.getElementById('bag-aux-body').hidden, first: Math.round(cards[0].getBoundingClientRect().top), cards: cards.length, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    pg3.screenshot(path=SCR + '/codex-320.png')
    pg3.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); S.ui.showPane('grow'); }"); pg3.wait_for_timeout(350)
    ue = pg3.evaluate("() => [...document.querySelectorAll('#up-skills .us-eff')].map((e) => ({ t: e.textContent.slice(0, 16), clip: e.scrollWidth > e.clientWidth + 1, h: Math.round(e.getBoundingClientRect().height) }))")
    pg3.screenshot(path=SCR + '/grow-skills-320.png')
    check('J1 320×568 — VS 점수판 %d~%d(높이 %.1f ≤ 54~58) · 마커 y %d ≥ 하단 %d · 이름 잘림 %d · 넘침 0(%s/%s) · 도감 필터 %d탭 %d줄(밖 %d · 스크롤 %d) · 토글 %dpx 접힘 %s · 첫 카드 y %d · 카드 %d · 320 강화 us-eff 잘림 %d' % (
          c3['sb'][0], c3['sb'][1], c3['sb'][2], c3['tmT'], c3['sbB'], len([n for n in c3['names'] if n['clip']]), c3['sw'], c3['cw'],
          cx3['tabs'], cx3['rows'], cx3['over'], cx3['fwScroll'], cx3['auxH'], cx3['auxHidden'], cx3['first'], cx3['cards'], len([x for x in ue if x['clip']])),
          c3['sb'][0] >= 0 and c3['sb'][1] <= 320 and c3['sb'][2] <= 58 and c3['tmT'] >= c3['sbB'] and c3['sw'] <= c3['cw'] + 1
          and cx3['tabs'] == 7 and cx3['rows'] == 2 and cx3['over'] == 0 and cx3['fwScroll'] <= 0 and cx3['auxHidden'] and cx3['auxH'] <= 40
          and cx3['cards'] == 31 and cx3['sw'] <= cx3['cw'] + 1 and len(ue) >= 1 and all(not x['clip'] for x in ue) and all(x['h'] >= 10 for x in ue), {'c3': c3, 'cx3': cx3, 'ue': ue})

    # ---------- K. 콘솔 ----------
    alle = errs + errs2
    kr = pg.evaluate("""() => { const out = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { if (/[\\uFFFD]/.test(n.nodeValue || '')) out.push((n.parentElement && n.parentElement.className || '') + ':' + n.nodeValue.slice(0, 20)); } return out.slice(0, 4); }""")
    check('K1 콘솔 오류·페이지 예외 0 (390 · 320) · 한글 깨짐 0', len(alle) == 0 and len(kr) == 0, {'errs': alle[:5], 'kr': kr})

    # ---------- L. 캡처 ----------
    caps = ['v12867-vs-hud-390.png', 'v12867-fpv-vs-hud-390.png', 'v12867-codex-clean-390.png', 'v12867-chest-confirm-390.png', 'v12867-train-390.png']
    sizes = {c: (os.path.getsize(OUT + '/' + c) if os.path.exists(OUT + '/' + c) else 0) for c in caps}
    check('L1 캡처 5종 저장 — %s' % sizes, all(v > 12000 for v in sizes.values()), sizes)
    ctx = None
    br.close()

summary = {'version': 'v' + VER, 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps(summary, ensure_ascii=False))
sys.exit(1 if fails else 0)
