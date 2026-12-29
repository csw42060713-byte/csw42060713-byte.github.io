# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.67 검증 — v1.28.58 즉시 수정 2건 + 회귀 전체:
  · 가방 미보유 스킨 라벨 "??? 미보유" 통일(히든 등급명 혼동 제거 · 뷰어도 동일)
  · 여자 캐릭터 허리 옆 치마·반바지·허리 밴드 윗단이 셔츠 밖으로 튀어나오던 뾰족한 모서리 제거(윗단을 셔츠 안으로 감음)
  · 회귀: 매끈한 단일 곡선 포니테일 · 얇은 스킨 컬러 임팩트 · 3D 라켓 뷰어 스튜디오 · 6등급 스킨/상자 확률표/필터

  python3 test/verify-v12861.py            # 로컬
  python3 test/verify-v12861.py --live     # 라이브 (?nocache=12867)

  A 정적: 버전 1.28.67 · v1.28.67 수정 마커 · 신규 소스/CSS 마커 · 6등급 분포(3/3/3/3/2/2) · 구 브랜드 0건
  B 가방(390·320): 6등급 필터 탭(전체+6) · 등급별 보유 n/N · 미보유 라벨 "??? 미보유" · 필터 전환 · 배지/테두리 색 · 가로 넘침 0 · 잘림 0 · v12861-bag-grades-390.png
  C 3D 뷰어: 가방 카드 → 열림 · 셔틀릭스 스튜디오(환경맵/조명 8·27° 카메라/거트 40줄/밴드 프레임/그립 나선/참/오라) ·
        등급 배지(히든 6등급) · 360° 회전/확대/초기화 · 임팩트 미리보기 · v12861-racket-viewer-390.png · 미보유 뷰어 이름 "??? 미보유"
  D 6등급 상자: 확률표(합계 100 · 4/5/6등급 10/25/100% · 기대 3.75%) · 몬테카를로 · 결정론적 추첨(등급 경계) ·
        중복 방지 연속 개봉 · 소진 시 보너스 스킬 조각+골드 · 스킬 조각 누적 레벨업 · 확률표 UI(390·320) · v12861-chest-odds-390.png
  E 파트 A: 포니테일 단일 테이퍼 곡선 메쉬(구슬 0) · 허리 윗단 셔츠 안 감김 기하 실측 · v12861-female-closeup-390.png · 임팩트 링 얇은 지오메트리·스킨 색·투명도 · v12861-impact-390.png · 드로우콜 ≤360
  F 인게임·320: 3인칭 기본/임팩트 드로우콜 ≤360 · 가로 넘침 0 · 콘솔 오류 0 · 한글 깨짐 0
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = '/workspace/downloads'
ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

PORT = 9360
VER = '1.28.67'
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12867&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12867' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:480] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path):
    sep = '?' if '?' not in path else '&'
    url = ORIGIN + path + sep + 'nc=12867'
    try:
        r = urllib.request.urlopen(url, timeout=30)
        return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, ''


def shot(pg, path):
    try:
        pg.screenshot(path=path)
    except Exception:
        pass


# ================= A. 정적 =================
FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'css/style.css', 'js/ui.js', 'js/config.js', 'js/main.js', 'js/store.js',
         'js/effects.js', 'js/athlete.js', 'js/racket.js', 'js/viewer.js', 'js/ai.js', 'js/online.js', 'js/court.js', 'js/shotmap.js', 'js/shuttle.js']
texts = {}
for f in FILES:
    st, t = get(f)
    texts[f] = t
    if st != 200:
        check('A0 파일 응답 ' + f, False, {'http': st})
html, sw, css, ui, ath, fx, mn, stc, cfg, vw = (texts['index.html'], texts['sw.js'], texts['css/style.css'], texts['js/ui.js'], texts['js/athlete.js'],
                                               texts['js/effects.js'], texts['js/main.js'], texts['js/store.js'], texts['js/config.js'], texts['js/viewer.js'])
check('A1 index.html v%s · ?v=%s · js/main.js?v=%s · css/style.css?v=%s · 로비/스플래시 마크업 유지' % (VER, VER, VER, VER),
      ('v' + VER) in html and ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html
      and ('assets/lobby-bg.jpg?v=' + VER) in css and all(k in html for k in ('id="boot"', 'id="start-main"', 'id="promo-banner"', 'id="challenge-btn"', 'id="chest-row"')),
      {'ver': html.count(VER)})
check('A2 package.json %s · sw.js VERSION %s / CACHE court-smash-v · privacy.html v%s' % (VER, VER, VER),
      ('"version": "%s"' % VER) in texts['package.json'] and ("VERSION = '%s'" % VER) in sw and "CACHE = 'court-smash-v'" in sw and ('v' + VER) in texts['privacy.html'], None)
OLD_BRAND = ['SHUTTLE RALLY', 'SMASH RALLY', 'SHUTTLE LEAGUE']
hits = [f + ':' + pat for f in FILES for pat in OLD_BRAND if pat in (texts[f].replace("'smash-rally-3d-'", '') if f == 'sw.js' else texts[f])]
check('A3 구 브랜드 문구 잔존 0건', len(hits) == 0, {'hits': hits[:6]})

mk_a = {
    'pony_fn': ('function buildPonytailGeometry()' in ath and 'new THREE.CatmullRomCurve3([' in ath and 'PROFILE = [0.020, 0.036, 0.044, 0.046, 0.044, 0.039, 0.032, 0.024, 0.0145, 0.0062, 0.0014]' in ath),
    'pony_use': ('const tail = new THREE.Mesh(buildPonytailGeometry(), this.hairMat);' in ath and 'this.pony = pony;' in ath and 'this.ponyTail = pony.children[0];' in ath),
    'pony_no_beads': ('const pg0 = new THREE.SphereGeometry(1, 14, 10);' not in ath and 'const seg = (y, z, r, sy) => {' not in ath),
}
check('A4 athlete.js 포니테일 마커 — 단일 Catmull-Rom 테이퍼 곡선(buildPonytailGeometry · PROFILE 0.020→0.046→0.0014) · 구슬 구체 0개 · ponyTail 연결',
      all(mk_a.values()), {k: v for k, v in mk_a.items() if not v})
mk_b = {
    'ring_thin': ('new THREE.RingGeometry(0.285, 0.312, 64)' in fx),
    'ring2_thin': ('new THREE.RingGeometry(0.50, 0.515, 64)' in fx),
    'ring3_thin': ('new THREE.RingGeometry(0.70, 0.713, 64)' in fx),
    'wave_thin': ('new THREE.RingGeometry(0.40, 0.428, 48)' in fx),
    'ground_thin': ('new THREE.RingGeometry(0.40, 0.442, 48)' in fx),
    'sig_ring': ("this.ringMat.color.set(style === 'burst' ? sig : pal.ring);" in fx and "this.ring2Mat.color.set(style === 'burst' ? (pal.mid || sig) : (pal.hot || sig));" in fx),
    'a0': ("a0: style === 'burst' ? 0.62" in fx and "a0: style === 'burst' ? 0.36 : 0.30" in fx and "a0: tier === 'l' ? 0.62 : 0.50" in fx),
}
check('A5 effects.js 임팩트 링 마커 — 링 지오메트리 얇게(0.285~0.312 / 0.50~0.515 / 0.70~0.713 / wave 0.40~0.428) · 스킨 색(sig) 링 · 투명도 a0(0.62/0.36/0.50)',
      all(mk_b.values()), {k: v for k, v in mk_b.items() if not v})
mk_g = {
    'grades': ("export const SKIN_GRADES = [" in cfg and all(("name: '%s'" % n) in cfg for n in ('일반', '고급', '레어', '에픽', '레전드', '히든'))),
    'drop': ("export const CHEST_GRADE_DROP = [" in cfg and "pct: 50" in cfg and "pct: 20" in cfg and "pct: 12" in cfg and "pct: 10" in cfg and "pct: 7" in cfg and "pct: 1 " in cfg),
    'pct': ("export const CHEST_GRADE_SKIN_PCT = {" in cfg and "4: { 3: 25, 4: 65, 5: 8, 6: 2 }" in cfg and "5: { 4: 75, 5: 20, 6: 5 }" in cfg and "6: { 5: 40, 6: 60 }" in cfg),
    'bonus': ("export const CHEST_GRADE_BONUS = {" in cfg and "6: { shard: 12, gold: 180 }" in cfg),
}
check('A6 config.js 6등급 체계·확률표 마커 — SKIN_GRADES 6종 · CHEST_GRADE_DROP 50/20/12/10/7/1 · SKIN_PCT(4등급 10% · 5등급 25% · 6등급 100%) · 소진 보너스',
      all(mk_g.values()), {k: v for k, v in mk_g.items() if not v})
mk_s = {
    'roll': ("export function rollChestDropGrade(rng)" in stc and "export function rollSkinGradeForChest(dropGrade, rng)" in stc and "export function rollChestSkin(def, arenaIdx, rng)" in stc),
    'nodup': ("fresh = pool.filter((sk) => ownedList.indexOf(sk.id) < 0)" in stc and "kind: 'exhausted'" in stc and "bonusShard: bonus.shard, bonusGold: bonus.gold" in stc),
    'open_convert': ("bonusShards = rolled.bonusShard || 0;" in stc and "bonusCoin = rolled.bonusGold || 0;" in stc and "nSh += bonusShards;" in stc),
    'ui_filter': ('class="bag-filters"' in ui and 'data-bagfilter="all"' in ui and 'data-bagtab="codex"' in ui and "RACKET_SKINS.filter((sk) => bf === 'all' || sk.rarity === bf);" in ui),   # v1.28.66 — 6등급 필터는 '도감 전체' 탭 안
    'ui_odds': ("_oddsHtml()" in ui and 'id="kc-odds"' in ui and 'chestOddsTable()' in ui and 'ko-table' in ui),
    'ui_badge': ('class="bs-grade"' in ui and 'class="rv-grade-num"' in vw and 'this.root.className = \'overlay rv-overlay gr-\' + gd.key' in vw),
}
check('A7 store/ui/viewer 마커 — 상자 6등급 추첨·중복 방지·소진 전환 · 가방 필터 탭 · 확률표(_oddsHtml) · 등급 배지',
      all(mk_s.values()), {k: v for k, v in mk_s.items() if not v})
mk_c = {
    'filters': ('.bag-filters {' in css and '.bf-tab.active {' in css and '.bag-skin.gr-h {' in css and '.bag-skin .bs-grade {' in css),
    'odds': ('.kc-odds {' in css and '.ko-table {' in css and '#keychest > .kc-card { max-height: calc(100% - 20px);' in css),
    'rv': ('.rv-grade-num {' in css and '.rv-overlay.gr-h .rv-rarity {' in css and '.rv-actions { flex-wrap: wrap;' in css),
}
check('A8 CSS 마커 — 가방 6등급 필터/배지/테두리 · 상자 확률표 표/스크롤 · 뷰어 등급 배지/히든 홀로그램', all(mk_c.values()), {k: v for k, v in mk_c.items() if not v})
mk_v = {
    'studio': ('new THREE.PMREMGenerator(renderer)' in vw and 'function envTex()' in vw and 'new THREE.PerspectiveCamera(27, 1, 20, 9000)' in vw and 'THREE.ACESFilmicToneMapping' in vw),
    'mesh': ('function bandGeometry(' in vw and 'function stringRibbon(' in vw and 'function gripSpiral(' in vw and 'new THREE.LatheGeometry(conePts, 32)' in vw and 'Infinity' not in vw),
    'pbr': ('MeshPhysicalMaterial' in vw and 'iridescenceThicknessRange = [110, 1000]' in vw and 'bumpMap: carbonTex()' in vw),
    'fx': ('function buildShowEffect(' in vw and 'function buildImpact(' in vw and 'triggerImpact()' in vw and 'FX_SIG[effId]' in vw),
    'parts': ('FRAME_METAL' in vw and 'GRIP_WEAVE' in vw and 'STRING_FINISH' in vw and 'function eggProfile(' in vw and 'function stencilTex(' in vw),
}
check('A9 viewer.js 셔틀릭스 1:1 이식 마커 — PMREM 스튜디오 환경맵 · 27° 카메라 · ACES 톤매핑 · 밴드 프레임/거트 리본/그립 나선/라테 콘 · PBR(iridescence) · 오라/임팩트',
      all(mk_v.values()), {k: v for k, v in mk_v.items() if not v})
mk_z = {
    'ui_unowned': ("(hidden ? '??? 미보유' : sk.name)" in ui and "own ? sk.name : '??? 미보유'" in ui and '??? 히든' not in ui and '??? (미보유)' not in ui),
    'skirt_tuck': ('[0.096, 0.064], [0.120, 0.052], [0.160, 0.040], [0.184, 0.026], [0.194, 0.000]' in ath and '[0.233, -0.243]' in ath),
    'seat_tuck': ('[0.188, 0.000], [0.181, 0.026], [0.158, 0.040], [0.124, 0.052], [0.098, 0.064]' in ath),
    'waist_tuck': ('[[0.100, 0.060], [0.118, 0.050], [0.144, 0.034], [0.154, 0.016]' in ath and '[[0.150, 0.004], [0.158, 0.016], [0.146, 0.032], [0.118, 0.046], [0.096, 0.056]]' in ath),
}
check('A10 v1.28.67 즉시 수정 마커 — 가방·뷰어 미보유 라벨 "??? 미보유"(히든 혼동 0) · 치마/반바지/허리 밴드 윗단을 셔츠 안으로 감음(0.096~0.100)',
      all(mk_z.values()), {k: v for k, v in mk_z.items() if not v})

# ================= 브라우저 공통 =================
INIT = """(() => { const k='courtsmash.save.v1'; let s={}; try { s = JSON.parse(localStorage.getItem(k)||'{}'); } catch(e) {}
  s.trophy = 520; s.coins = 1280; s.keys = 2;
  s.skins = { owned: ['thunderGold', 'frostIce', 'cyber', 'aquaRipple', 'champion'] };
  s.equippedSkin = 'thunderGold';
  s.chests = { slots: [{type:'rare', state:'unlocking', endsAt: Date.now()+74000}, {type:'epic', state:'locked', endsAt:0}, {type:'wood', state:'ready', endsAt:0}, null], unlocking: 0, opened: 3 };
  localStorage.setItem(k, JSON.stringify(s)); })()"""

BAG_JS = """() => {
  const tabs = [...document.querySelectorAll('.bf-tab')].map((t) => ({ key: t.dataset.bagfilter, label: (t.querySelector('b') || {}).textContent || '', count: (t.querySelector('i') || {}).textContent || '', active: t.classList.contains('active'), aria: t.getAttribute('aria-selected'), clipW: t.scrollWidth - t.clientWidth, clipH: t.scrollHeight - t.clientHeight }));
  const cards = [...document.querySelectorAll('.bag-skin')].map((c) => { const gb = c.querySelector('.bs-grade'); const nm = c.querySelector('.bs-name'); const r = c.getBoundingClientRect();
    return { id: c.dataset.skin, grade: c.dataset.grade, gradeName: c.dataset.gradeName, cls: c.className, name: nm ? nm.textContent : '', badge: gb ? gb.textContent : '',
      badgeBg: gb ? getComputedStyle(gb).backgroundColor : '', border: getComputedStyle(c).borderColor, owned: c.classList.contains('owned'),
      nameClip: nm ? nm.scrollWidth - nm.clientWidth : 0, inView: r.left >= -1 && r.right <= innerWidth + 1 }; });
  const d = document.documentElement;
  const over = [];
  document.querySelectorAll('#bag-body *').forEach((e) => { const r = e.getBoundingClientRect(); if (r.width <= 0 || e.closest('.bag-filters')) return; if (r.right > innerWidth + 1 || r.left < -1) over.push((e.id || e.className || e.tagName) + ''); });
  const fw = document.querySelector('.bag-filters');
  const clip = [];
  document.querySelectorAll('#bag-body .bs-name, #bag-body .bs-grade, #bag-body .bs-rar, #bag-body .bag-sec-head small, #bag-body .bag-filters .bf-tab b, #bag-body .bag-filters .bf-tab i').forEach((e) => { if (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) clip.push((e.className || e.tagName) + ':' + e.textContent.slice(0, 12) + ':' + e.scrollWidth + '/' + e.clientWidth); });
  return { tabs, cards, sw: d.scrollWidth, cw: d.clientWidth, over: over.slice(0, 8), clip: clip.slice(0, 8), fw: fw ? { sw: fw.scrollWidth, cw: fw.clientWidth, sl: Math.round(fw.scrollLeft) } : null, count: (document.getElementById('bag-skin-count') || {}).textContent || '' };
}"""

with sync_playwright() as p:
    br = P.launch(p)
    errs = []
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    ctx.add_init_script(INIT)
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE, wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=9000)
    except Exception:
        pass
    pg.wait_for_timeout(500)

    # ================= B. 가방 6등급 필터 =================
    pg.evaluate("() => document.getElementById('bag-tab').click()")
    # v1.28.66 — 가방 기본은 '보유 중' 만: 6등급 필터·도감 21종은 '도감 전체' 탭에서 확인 (현행화)
    pg.wait_for_timeout(200)
    pg.evaluate("() => { const b = document.querySelector('#bag-body [data-bagtab=\"codex\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(200)
    pg.wait_for_timeout(380)
    shot(pg, OUT + '/v12861-bag-grades-390.png')
    bag = pg.evaluate(BAG_JS)
    tabs = bag['tabs']
    labels = [(t['label'], t['count']) for t in tabs]
    exp_tabs = [('전체', '5/31'), ('일반', '1/8'), ('고급', '0/8'), ('레어', '1/6'), ('에픽', '1/5'), ('레전드', '1/2'), ('히든', '1/2')]
    check('B1 🎒 가방 6등급 필터 탭 7개(전체·일반·고급·레어·에픽·레전드·히든) + 등급별 보유 현황 n/N %s · 기본 전체 21종(v1.28.67 신규 5종) · 카드 등급 배지 6종' % (labels,),
          len(tabs) == 7 and labels == exp_tabs and tabs[0]['active'] and tabs[0]['aria'] == 'true' and len(bag['cards']) == 31
          and all(c['badge'] and c['gradeName'] == c['badge'] for c in bag['cards'])
          and set(c['grade'] for c in bag['cards']) == {'n', 'a', 'r', 'e', 'l', 'h'},
          {'tabs': labels, 'n': len(bag['cards']), 'count': bag['count']})
    # 필터 전환
    filt = pg.evaluate("""() => { const out = {}; const keys = ['n', 'a', 'r', 'e', 'l', 'h', 'all'];
      for (const k of keys) { const b = document.querySelector('.bf-tab[data-bagfilter="' + k + '"]'); b.click();
        const cards = [...document.querySelectorAll('.bag-skin')];
        const act = document.querySelector('.bf-tab.active');
        out[k] = { n: cards.length, grades: [...new Set(cards.map((c) => c.dataset.grade))], ids: cards.map((c) => c.dataset.skin), count: (document.getElementById('bag-skin-count') || {}).textContent,
          active: act ? act.dataset.bagfilter : null, aria: act ? act.getAttribute('aria-selected') : null, sl: Math.round((document.querySelector('.bag-filters') || {}).scrollLeft || 0) }; }
      const r = {}; for (const k of ['n', 'a', 'r', 'e', 'l', 'h', 'all']) r[k] = out[k]; return r; }""")
    ok_f = (filt['n']['n'] == 8 and filt['n']['grades'] == ['n'] and filt['a']['n'] == 8 and filt['a']['grades'] == ['a']
            and filt['r']['n'] == 6 and filt['r']['grades'] == ['r'] and filt['e']['n'] == 5 and filt['e']['grades'] == ['e']
            and filt['l']['n'] == 2 and filt['l']['grades'] == ['l'] and filt['h']['n'] == 2 and filt['h']['grades'] == ['h']
            and sorted(filt['h']['ids']) == ['celestialCrown', 'champion'] and filt['all']['n'] == 31
            and all(filt[k]['active'] == k and filt[k]['aria'] == 'true' for k in ('n', 'a', 'r', 'e', 'l', 'h', 'all'))
            and '일반 보유 1 / 8' in (filt['n']['count'] or '') and '히든 보유 1 / 2' in (filt['h']['count'] or '') and '보유 5 / 31' in (filt['all']['count'] or ''))
    check('B2 등급 필터 전환: 일반 3(보유 1/3) · 고급 3(0/3) · 레어 6(1/6) · 에픽 5(1/5) · 레전드 2(1/2) · 히든 2(champion·celestialCrown, 1/2) · 전체 21 · 활성 탭 aria-selected',
          ok_f, {k: (v['n'], v['count']) for k, v in filt.items()})
    # 등급별 고유 배지·테두리 색
    colors = pg.evaluate("""() => { const a = document.querySelector('.bf-tab[data-bagfilter=all]'); a.click();
      const out = {}; document.querySelectorAll('.bag-skin').forEach((c) => { const g = c.dataset.grade; if (!out[g]) { const gb = c.querySelector('.bs-grade'); out[g] = { border: getComputedStyle(c).borderColor, badge: gb ? getComputedStyle(gb).backgroundColor : '', color: gb ? getComputedStyle(gb).color : '' }; } });
      return out; }""")
    uniq_border = len(set(v['border'] for v in colors.values()))
    check('B3 6등급 고유 테두리·배지 색: 등급 %d종 모두 테두리 색이 서로 다름 (%s)' % (uniq_border, {k: v['border'] for k, v in colors.items()}),
          len(colors) == 6 and uniq_border == 6, colors)
    # 390 배치: 가로 넘침 0 · 잘림 0 (필터 바는 가로 스크롤 컨테이너 안에서만)
    check('B4 390 가방 배치: 문서 가로 넘침 0(%d/%d) · 요소 밖 넘침 0(%s) · 텍스트 잘림 0(%s) · v1.28.67 필터 7탭 2줄 wrap(가로 스크롤 0: %d/%d)' % (
          bag['sw'], bag['cw'], bag['over'] or '-', bag['clip'] or '-', bag['fw']['sw'], bag['fw']['cw']),
          bag['sw'] <= bag['cw'] + 1 and len(bag['over']) == 0 and len(bag['clip']) == 0 and bag['fw']['sw'] <= bag['fw']['cw'] + 1,
          {'sw': bag['sw'], 'cw': bag['cw'], 'over': bag['over'], 'clip': bag['clip'], 'fw': bag['fw']})
    # 320 가방
    ctx2 = br.new_context(viewport={'width': 320, 'height': 568}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx2.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    ctx2.add_init_script(INIT)
    pg2 = ctx2.new_page()
    errs2 = []
    pg2.on('console', lambda m: errs2.append(m.text) if m.type == 'error' else None)
    pg2.on('pageerror', lambda e: errs2.append(str(e)))
    pg2.goto(BASE, wait_until='load')
    pg2.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg2.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=9000)
    except Exception:
        pass
    pg2.wait_for_timeout(400)
    pg2.evaluate("() => document.getElementById('bag-tab').click()")
    pg2.wait_for_timeout(200)
    pg2.evaluate("() => { const b = document.querySelector('#bag-body [data-bagtab=\"codex\"]'); if (b) b.click(); }")
    pg2.wait_for_timeout(200)
    pg2.wait_for_timeout(350)
    bag2 = pg2.evaluate(BAG_JS)
    shot(pg2, OUT + '/v12861-bag-grades-320.png')
    pg2.evaluate("() => { const h = document.querySelector('.bf-tab[data-bagfilter=\"h\"]'); if (h) h.click(); }")
    pg2.wait_for_timeout(200)
    bag2h = pg2.evaluate(BAG_JS)
    shot(pg2, OUT + '/v12861-bag-hidden-320.png')
    pg2.evaluate("() => { const a = document.querySelector('.bf-tab[data-bagfilter=\"all\"]'); if (a) a.click(); }")
    pg2.wait_for_timeout(150)
    check('B5 320×568 가방: 가로 넘침 0(%d/%d · %s) · 텍스트 잘림 0(%s) · 탭 7개 유지 · 히든 필터 카드 2장(활성 탭 스크롤 %d)' % (
          bag2['sw'], bag2['cw'], bag2['over'] or '-', bag2['clip'] or '-', bag2h['fw']['sl']),
          bag2['sw'] <= bag2['cw'] + 1 and len(bag2['over']) == 0 and len(bag2['clip']) == 0 and len(bag2['tabs']) == 7
          and bag2h['cards'] and len(bag2h['cards']) == 2 and len(bag2h['clip']) == 0,
          {'sw': bag2['sw'], 'cw': bag2['cw'], 'over': bag2['over'], 'clip': bag2['clip'], 'clipH': bag2h['clip'], 'fw': bag2h['fw']})
    # v1.28.66 — 미보유(마스킹) 카드 라벨 "??? 미보유" 통일 (히든 등급명과 혼동 0)
    locked_c = [c for c in bag['cards'] if not c['owned']]
    masked_c = [c for c in locked_c if c['name'].startswith('???')]
    named_c = [c for c in locked_c if c['name'] and not c['name'].startswith('???')]
    check('B6 가방 미보유 스킨 라벨 통일: 마스킹 카드 %d장 모두 "??? 미보유" · 이름 노출 미보유 %d장(%s) · "??? 히든" 0장 · 등급 배지 유지' % (
          len(masked_c), len(named_c), ', '.join(c['name'] for c in named_c)),
          len(masked_c) == 12 and all(c['name'] == '??? 미보유' for c in masked_c) and len(named_c) == 14
          and all(c['name'] != '??? 히든' for c in bag['cards'])
          and all(c['badge'] == c['gradeName'] for c in bag['cards'])
          and any(c['id'] == 'celestialCrown' and c['name'] == '??? 미보유' and c['badge'] == '히든' for c in masked_c),
          {'masked': [(c['id'], c['name'], c['badge']) for c in masked_c], 'named': [(c['id'], c['name']) for c in named_c]})

    # ================= C. 3D 라켓 뷰어 (셔틀릭스 1:1) =================
    pg.evaluate("() => { const S = window.__SR; S.skins.grant('celestialCrown'); S.ui.renderBag(); }")
    pg.wait_for_timeout(180)
    pg.evaluate("() => { const c = document.querySelector('.bag-skin[data-skin=\"celestialCrown\"]'); if (c) c.click(); }")
    pg.wait_for_timeout(1100)
    vs = pg.evaluate('() => window.__SR.viewerState()')
    vis = pg.evaluate("""() => ({ title: document.getElementById('rv-name').textContent, rar: document.getElementById('rv-rarity').textContent, num: document.getElementById('rv-grade-num').textContent,
      rootCls: document.getElementById('racket-viewer').className, rvR: getComputedStyle(document.getElementById('racket-viewer')).getPropertyValue('--rv-r').trim(),
      rarBg: getComputedStyle(document.getElementById('rv-rarity')).backgroundColor,
      parts: [...document.querySelectorAll('#rv-parts .rv-chip')].map((c) => c.innerText.replace(/\\s+/g, ' ').trim()),
      equipHidden: document.getElementById('rv-equip').classList.contains('hidden'), impactBtn: !!document.getElementById('rv-impact'),
      canvas: (() => { const b = document.getElementById('rv-canvas').getBoundingClientRect(); return { w: Math.round(b.width), h: Math.round(b.height) }; })() })""")
    check('C1 가방 카드 → 3D 뷰어 열림: 경기장 숨김(#app.viewer-on · #scene hidden) · 전용 스튜디오 렌더러(호출 ≥30 · 메시 ≥50 · 삼각형 ≥5000 · PBR env) · 히든 스킨 "셀레스티얼 크라운"',
          vs['open'] and vs['appViewerOn'] and vs['sceneHidden'] and vs['calls'] >= 30 and vs['meshes'] >= 50 and vs['tris'] >= 5000
          and vs['hasEnv'] and vs['engine'] == 'three-studio' and vs['name'] == '셀레스티얼 크라운' and vs['rarity'] == 'h' and vs['grade'] == 'h',
          {k: vs[k] for k in ('open', 'name', 'rarity', 'grade', 'meshes', 'tris', 'calls', 'hasEnv', 'engine', 'effect')})
    check('C2 뷰어 상단 6등급 배지: "히든" + "6등급" + 루트 gr-h · 파츠 칩 %d개(바디·프레임·거트·그립·스텐실·참·효과) · 미장착 "장착하기" 표시 · 임팩트 버튼 · 캔버스 %dx%d' % (
          len(vis['parts']), vis['canvas']['w'], vis['canvas']['h']),
          vis['rar'] == '히든' and vis['num'] == '6등급' and 'gr-h' in vis['rootCls'] and len(vis['parts']) >= 5 and vis['equipHidden'] is False
          and vis['impactBtn'] and vis['canvas'] == {'w': 390, 'h': 844}, {'rar': vis['rar'], 'num': vis['num'], 'parts': vis['parts'], 'rvR': vis['rvR']})
    st = pg.evaluate("""() => { const v = window.__SR.viewerObj; let lights = 0, back = 0, halo = 0, pool = 0, shadow = 0;
      v.scene.traverse((o) => { if (o.isLight) lights++; });
      v.stageG.children.forEach((o) => { if (o.geometry && o.geometry.type === 'PlaneGeometry') { if (o.position.z < -1000) back++; else if (o.position.z < -100) halo++; else if (o.position.y < -340) { if (o.rotation.x < -1) shadow++; } } });
      pool = v.stageG.children.filter((o) => o.geometry && (o.geometry.type === 'RingGeometry' || (o.geometry.type === 'PlaneGeometry' && o.material.map))).length;
      const p = v.model.parts;
      let bandVerts = 0; p.head.geometry.attributes.position && (bandVerts = p.head.geometry.attributes.position.count);
      return { fov: v.camera.fov, camZ: Math.round(v.camera.position.z), lights, stage: v.stageG.children.length, back, halo, pool, shadow,
        strings: p.strings.children.length, grom: p.grom ? true : !!(v.model.group.children.find((o) => o.isInstancedMesh)),
        bandVerts, gripKids: p.grip.children.length, hasCharm: !!p.charm, fxBits: p.fx && p.fx.bits ? p.fx.bits.length : 0,
        hasEnvTex: !!(v.scene.environment), expo: v.renderer.toneMappingExposure, tm: v.renderer.toneMapping }; }""")
    check('C3 셔틀릭스 스튜디오 1:1: 카메라 fov %d°(z %d) · 조명 %d개 · 무대 %d요소(배경 %d·헤일로 %d·그림자 %d·바닥 빛 %d) · 거트 리본 %d줄 · 그로밋 InstancedMesh %s · 밴드 프레임 정점 %d · 그립 나선 %d · 참 %s · 오라 비트 %d · PMREM env %s' % (
          st['fov'], st['camZ'], st['lights'], st['stage'], st['back'], st['halo'], st['shadow'], st['pool'], st['strings'], st['grom'], st['bandVerts'], st['gripKids'], st['hasCharm'], st['fxBits'], st['hasEnvTex']),
          st['fov'] == 27 and st['camZ'] > 1500 and st['lights'] >= 8 and st['stage'] >= 5 and st['back'] >= 1 and st['halo'] >= 1 and st['pool'] >= 2
          and 34 <= st['strings'] <= 40 and st['grom'] and st['bandVerts'] > 1000 and st['gripKids'] >= 1 and st['hasCharm'] and st['fxBits'] >= 3 and st['hasEnvTex'] and abs(st['expo'] - 1.12) < 0.01, st)
    # 360° 회전/확대/초기화
    pg.evaluate("() => { const v = window.__SR.viewerObj; v.spin = false; v.yaw = 0; v.pitch = 0; v.zoom = 1; }")
    pg.mouse.move(195, 420); pg.mouse.down(); pg.mouse.move(275, 445, steps=8); pg.mouse.up()
    pg.wait_for_timeout(120)
    v1 = pg.evaluate('() => window.__SR.viewerState()')
    pg.mouse.wheel(0, -400); pg.wait_for_timeout(50); pg.mouse.wheel(0, -400); pg.wait_for_timeout(120)
    v2 = pg.evaluate('() => window.__SR.viewerState()')
    pg.click('#rv-reset'); pg.wait_for_timeout(100)
    vr = pg.evaluate('() => window.__SR.viewerState()')
    check('C4 360° 드래그 회전·확대·초기화: yaw %.2f(>0.6) · pitch %.2f(>0.05) · zoom %.2f(>1.1) · 초기화 yaw %.2f/pitch %.2f/zoom %.2f' % (
          v1['yaw'], v1['pitch'], v2['zoom'], vr['yaw'], vr['pitch'], vr['zoom']),
          abs(v1['yaw']) > 0.6 and abs(v1['pitch']) > 0.05 and v2['zoom'] > 1.1 and abs(vr['yaw']) < 0.03 and abs(vr['pitch']) < 0.03 and abs(vr['zoom'] - 1) < 0.01,
          {'v1': v1, 'zoom': v2['zoom'], 'reset': vr})
    # 임팩트 미리보기 + 캡처(정면 3/4 고정)
    pg.evaluate("() => { const v = window.__SR.viewerObj; v.spin = false; v.yaw = -0.35; v.pitch = 0.08; v.zoom = 1; document.getElementById('rv-impact').click(); }")
    pg.wait_for_timeout(230)
    imp = pg.evaluate("""() => { const v = window.__SR.viewerObj; const im = v.impact; return { on: !!(im && im.t >= 0), ring0: '#' + im.rings[0].material.color.getHexString(), core: im.core.material.opacity, star: im.star.material.opacity, sparks: im.spPts.material.opacity }; }""")
    shot(pg, OUT + '/v12861-racket-viewer-impact-390.png')
    pg.wait_for_timeout(1000)
    pg.evaluate("() => { const v = window.__SR.viewerObj; v.yaw = -0.38; v.pitch = 0.06; v.zoom = 1; v.renderOnce(); }")
    pg.wait_for_timeout(160)
    shot(pg, OUT + '/v12861-racket-viewer-390.png')
    vs2 = pg.evaluate('() => window.__SR.viewerState()')
    check('C5 ✦ 임팩트 미리보기: 발동(impactOn %s) · 스킨 시그니처 색 충격파(%s) · 코어/별/스파크 표시 · 3D 뷰어 캡처(v12861-racket-viewer-390.png) · 드로우콜 %d' % (
          imp['on'], imp['ring0'], vs2['calls']),
          imp['on'] and imp['ring0'] == '#a9c9ff' and imp['core'] > 0 and imp['star'] > 0 and imp['sparks'] > 0 and vs2['calls'] >= 30 and vs2['calls'] <= 220, imp)
    try:
        from PIL import Image
        iw = Image.open(OUT + '/v12861-racket-viewer-390.png').convert('RGB')
        W2, H2 = iw.size
        cpx = list(iw.crop((int(W2 * 0.15), int(H2 * 0.10), int(W2 * 0.85), int(H2 * 0.88))).getdata())
        bright = [c for c in cpx if c[0] + c[1] + c[2] > 420]
        dark = [c for c in cpx if c[0] < 70 and c[1] < 90 and c[2] < 80]
        badge = list(iw.crop((10, 10, 150, 46)).getdata())
        pink = [c for c in badge if max(c) - min(c) > 70]
        check('C6 뷰어 캡처(v12861-racket-viewer-390.png) 픽셀 실측: 390×844 · 스튜디오 어두운 배경 %d · 라켓/오라 밝은 픽셀 %d · 상단 등급 배지 색 픽셀 %d' % (len(dark), len(bright), len(pink)),
              iw.size == (390, 844) and len(dark) >= 80000 and len(bright) >= 2500 and len(pink) >= 120,
              {'size': iw.size, 'dark': len(dark), 'bright': len(bright), 'pink': len(pink)})
    except Exception as ex:
        check('C6 뷰어 캡처 픽셀 실측', False, str(ex))
    # 잠긴 스킨 뷰어: 등급 배지 유지 + locked
    pg.click('#rv-close'); pg.wait_for_timeout(200)
    pg.evaluate("() => { const S = window.__SR; S.save.skins.owned = S.save.skins.owned.filter((x) => x !== 'celestialCrown'); S.ui.renderBag(); }")
    pg.wait_for_timeout(150)
    pg.evaluate("() => document.querySelector('.bag-skin[data-skin=\"celestialCrown\"]').click()")
    pg.wait_for_timeout(600)
    vl = pg.evaluate("""() => { const S = window.__SR; const v = S.viewerState(); return { open: v.open, owned: v.owned, name: v.name, rar: document.getElementById('rv-rarity').textContent, num: document.getElementById('rv-grade-num').textContent,
      locked: document.getElementById('racket-viewer').classList.contains('locked'), equipHidden: document.getElementById('rv-equip').classList.contains('hidden') }; }""")
    pg.click('#rv-close'); pg.wait_for_timeout(200)
    check('C7 미보유 스킨도 뷰어 감상: 이름 "??? 미보유" · 배지 "히든/6등급" 유지 · locked · 장착 버튼 숨김', vl['open'] and vl['owned'] is False and vl['name'] == '??? 미보유' and vl['rar'] == '히든' and vl['num'] == '6등급' and vl['locked'] and vl['equipHidden'], vl)

    # ================= D. 6등급 상자 확률표·추첨 =================
    odds = pg.evaluate("() => ({ odds: window.__SR.chests.odds(), legend: window.__SR.chests.legendOdds(), grades: window.__SR.chests.grades() })")
    rows = odds['odds']
    drop_pcts = [r['pct'] for r in rows]
    legend_pcts = [r['legendPct'] for r in rows]
    row_sums = [sum(s['pct'] for s in r['skin']) for r in rows]
    check('D1 6등급 확률표 데이터: 드롭 %s(합 %d) · 전설/히든 등급별 %s (4등급 10 · 5등급 25 · 6등급 100) · 스킨 행 합 %s · 판당 기대값 %s%% · 6등급 등급키 [%s]' % (
          drop_pcts, sum(drop_pcts), legend_pcts, row_sums, odds['legend'], ', '.join(r['name'] for r in rows)),
          drop_pcts == [50, 20, 12, 10, 7, 1] and sum(drop_pcts) == 100 and legend_pcts == [0, 0, 0, 10, 25, 100] and row_sums == [100] * 6
          and odds['legend'] == 3.75 and [r['name'] for r in rows] == ['일반', '고급', '레어', '에픽', '레전드', '히든'] and [len(g) for g in [odds['grades']]] == [6], odds)
    sim = pg.evaluate("() => window.__SR.chests.sim(60000)")
    d = sim['dropPct']; s = sim['skinPct']
    ok_sim = (abs(d['1'] - 50) <= 1.6 and abs(d['2'] - 20) <= 1.2 and abs(d['3'] - 12) <= 1.0 and abs(d['4'] - 10) <= 0.9 and abs(d['5'] - 7) <= 0.75 and abs(d['6'] - 1) <= 0.35
              and abs(sim['legendPct'] - 3.75) <= 0.45)
    check('D2 몬테카를로 60,000회: 드롭%% %s (50/20/12/10/7/1) · 스킨등급%% %s · 전설/히든 %.2f%% (기대 3.75±0.45)' % (d, s, sim['legendPct']), ok_sim, sim)
    det = pg.evaluate("""() => { const C = window.__SR.chests; const seq = (vals) => { let i = 0; return () => vals[Math.min(i++, vals.length - 1)]; };
      const out = {};
      /* v1.28.66 — rng 호출 순서: skinChance 롤 → (통과 시) 상자 자체 등급(def.grade) 표 롤 → pick */
      out.g1n = C.rollSkin('wood', seq([0.01, 0.01, 0.0]));      /* 일반 상자(15%): 통과 → 일반 75% */
      out.g1a = C.rollSkin('wood', seq([0.01, 0.80, 0.0]));      /* 일반 상자 → 고급 25% */
      out.g1none = C.rollSkin('wood', seq([0.50, 0.01, 0.0]));   /* 일반 상자: skinChance 0.15 실패 → none */
      out.g3e = C.rollSkin('epic', seq([0.01, 0.90, 0.0]));      /* 에픽 상자(3): 고급25·레어55·에픽20 → 90 → 에픽 */
      out.g4l = C.rollSkin('master', seq([0.01, 0.93, 0.0]));    /* 마스터(4): 레어25·에픽65=90 → 레전드 8% → 93 → 레전드 */
      out.g4h = C.rollSkin('master', seq([0.01, 0.99, 0.0]));    /* 마스터 → 히든 2% */
      out.g5l = C.rollSkin('pro', seq([0.01, 0.76, 0.0]));       /* 선수(5): 에픽75 → 레전드 20% → 76 → 레전드 */
      out.g5h = C.rollSkin('pro', seq([0.01, 0.97, 0.0]));       /* 선수 → 히든 5% */
      out.g6l = C.rollSkin('legend', seq([0.01, 0.30, 0.0]));    /* 레전드(6): 레전드 40% */
      out.g6h = C.rollSkin('legend', seq([0.01, 0.80, 0.0]));    /* 레전드 → 히든 60% */
      const slim = (r) => ({ drop: r.dropGrade, grade: r.grade, gradeName: r.gradeName, id: r.id || null, kind: r.kind, ex: !!r.exhausted });
      const o = {}; Object.keys(out).forEach((k) => { o[k] = slim(out[k]); });
      o.exp = { r: window.__SR.skins.byRarity('r'), h: window.__SR.skins.byRarity('h') };
      return o; }""")
    ok_det = (det['g1n']['drop'] == 1 and det['g1n']['grade'] == 1 and det['g1n']['gradeName'] == '일반'
              and det['g1a']['drop'] == 1 and det['g1a']['grade'] == 2 and det['g1a']['gradeName'] == '고급'
              and det['g1none']['kind'] == 'none' and det['g1none']['grade'] is None
              and det['g3e']['drop'] == 3 and det['g3e']['grade'] == 4 and det['g3e']['gradeName'] == '에픽'
              and det['g4l']['drop'] == 4 and det['g4l']['grade'] == 5 and det['g4l']['gradeName'] == '레전드'
              and det['g4h']['drop'] == 4 and det['g4h']['grade'] == 6 and det['g4h']['gradeName'] == '히든'
              and det['g5l']['drop'] == 5 and det['g5l']['grade'] == 5 and det['g5h']['drop'] == 5 and det['g5h']['grade'] == 6
              and det['g6l']['drop'] == 6 and det['g6l']['grade'] == 5 and det['g6h']['drop'] == 6 and det['g6h']['grade'] == 6)
    check('D3 결정론적 추첨(v1.28.67 상자 자체 등급 표 + skinChance) — 일반: 통과→일반/고급 · 0.50→none · 에픽→에픽 · 마스터 93→레전드/99→히든 · 선수 76→레전드/97→히든 · 레전드 30→레전드/80→히든',
          ok_det, det)
    # 상자 개봉 — 새 스킨 + 스킬 조각 함께 지급 (중복 없음)
    fresh = pg.evaluate("""() => { const S = window.__SR, sv = S.save;
      S.skins.grant('thunderGold'); /* no-op */
      sv.skins.owned = ['thunderGold', 'frostIce', 'cyber', 'aquaRipple', 'champion'];
      sv.chests.slots[0] = { type: 'wood', state: 'ready', endsAt: 0 }; sv.chests.unlocking = -1;
      const c0 = sv.coins, sh0 = Object.assign({}, sv.skills.shards);
      const r = S.chests.open(0, false, { rng: () => 0.01 });
      const shSum = (o) => Object.values(o).reduce((a, b) => a + b, 0);
      return { ok: r.ok, drop: r.drop, grade: r.grade, skin: r.skin && { id: r.skin.id, name: r.skin.name, grade: r.skin.grade, gradeName: r.skin.gradeName, dup: r.skin.dup, exhausted: r.skin.exhausted }, exhausted: r.exhausted,
        bonusShards: r.bonusShards, bonusCoin: r.bonusCoin, coins: r.coins, shards: r.shards, dCoins: sv.coins - c0, dShards: shSum(sv.skills.shards) - shSum(sh0),
        owned: sv.skins.owned.slice(), parts: { frame: sv.owned.frame.includes(r.skin && r.skin.cfg ? r.skin.cfg.frame : '') }, slotEmpty: !sv.chests.slots[0] }; }""")
    check('D4 상자 개봉(새 스킨 + 스킬 조각 함께): 등급1 강제 추첨 → 새 스킨 %s(%s · %s등급 · 미보유) · 중복/소진 아님 · 코인 +%d · 조각 +%d · 보유 %d종으로 증가 · 구성 파츠 해금 · 슬롯 비움' % (
          fresh['skin']['name'], fresh['skin']['id'], fresh['skin']['gradeName'], fresh['dCoins'], fresh['dShards'], len(fresh['owned'])),
          fresh['ok'] and fresh['drop']['grade'] == 1 and fresh['grade']['name'] == '일반' and fresh['skin'] and fresh['skin']['dup'] is False and fresh['exhausted'] is False
          and fresh['skin']['id'] not in ['thunderGold', 'frostIce', 'cyber', 'aquaRipple', 'champion'] and fresh['dCoins'] == fresh['coins'] + 0
          and fresh['dShards'] == fresh['shards']['n'] and fresh['shards']['n'] >= 1 and len(fresh['owned']) == 6 and fresh['slotEmpty'], fresh)
    # 중복 방지 연속 개봉 + 소진 전환 (1등급: copperForge·cyclone·cyber 중 cyber 보유)
    chain = pg.evaluate("""() => { const S = window.__SR, sv = S.save;
      sv.skins.owned = ['thunderGold', 'frostIce', 'cyber', 'aquaRipple', 'champion'];
      const seq = []; const logs = [];
      for (let k = 0; k < 9; k++) {
        sv.chests.slots[0] = { type: 'wood', state: 'ready', endsAt: 0 }; sv.chests.unlocking = -1;
        const c0 = sv.coins, sh0 = Object.values(sv.skills.shards).reduce((a, b) => a + b, 0);
        const r = S.chests.open(0, false, { rng: () => 0.01 });
        logs.push({ ok: r.ok, kind: r.skin && r.skin.kind, id: r.skin && r.skin.id, exhausted: r.exhausted, bonusShards: r.bonusShards, bonusCoin: r.bonusCoin,
          baseCoin: r.coins, baseShard: r.shards && r.shards.n, shardsN: r.shards && r.shards.n, dCoins: sv.coins - c0, dShards: Object.values(sv.skills.shards).reduce((a, b) => a + b, 0) - sh0, nOwned: sv.skins.owned.length });
      }
      return { logs, owned: sv.skins.owned.slice() }; }""")
    L = chain['logs']
    skin_ids = [x['id'] for x in L if x['id'] and x['kind'] == 'racket']
    ok_chain = (len(skin_ids) == 7 and len(set(skin_ids)) == 7 and 'cyber' not in skin_ids
                and all(not x['exhausted'] for x in L[:7]) and all(x['exhausted'] for x in L[7:])
                and L[7]['bonusShards'] == 2 and L[7]['bonusCoin'] == 12 and L[7]['dCoins'] == L[7]['baseCoin'] + 12 and L[7]['dShards'] == L[7]['shardsN']
                and L[8]['bonusShards'] == 2 and L[8]['dCoins'] == L[8]['baseCoin'] + 12 and L[8]['nOwned'] == L[6]['nOwned'] and L[7]['nOwned'] == L[6]['nOwned'])
    check('D5 중복 방지 + 소진 전환(1등급): 연속 4회 개봉 → 새 스킨 %s(중복 0) → 3·4회차는 일반 등급 소진으로 자동 전환(스킬 조각 +2 · 골드 +12 · 보유 수 유지)' % (skin_ids,), ok_chain, chain)
    # 히든 등급 소진 전환
    exh = pg.evaluate("""() => { const S = window.__SR, sv = S.save;
      sv.skins.owned = S.skins.catalog().map((k) => k.id);
      sv.chests.slots[0] = { type: 'legend', state: 'ready', endsAt: 0 }; sv.chests.unlocking = -1;   /* v1.28.66 — 6등급 = 레전드 상자 */
      const c0 = sv.coins, sh0 = Object.values(sv.skills.shards).reduce((a, b) => a + b, 0);
      const r = S.chests.open(0, false, { rng: () => 0.995 });
      return { ok: r.ok, drop: r.drop, grade: r.grade, exhausted: r.exhausted, bonusShards: r.bonusShards, bonusCoin: r.bonusCoin, skin: r.skin && { kind: r.skin.kind, gradeName: r.skin.gradeName },
        baseCoin: r.coins, baseShard: r.shards && r.shards.n, dCoins: sv.coins - c0, dShards: Object.values(sv.skills.shards).reduce((a, b) => a + b, 0) - sh0, nOwned: sv.skins.owned.length, total: S.skins.catalog().length }; }""")
    check('D6 소진 전환(히든 등급): 전 스킨 보유 후 레전드 상자(6등급) 개봉 → 히든 확률 99.5 → 소진 전환 → 보너스 스킬 조각 +%d · 골드 +%d (기본 코인 %d·조각 %d 포함해서 실제 +%d골드/+%d조각) · 보유 %d/%d 유지' % (
          exh['bonusShards'], exh['bonusCoin'], exh['baseCoin'], exh['baseShard'], exh['dCoins'], exh['dShards'], exh['nOwned'], exh['total']),
          exh['ok'] and exh['drop']['grade'] == 6 and exh['grade']['name'] == '히든' and exh['exhausted'] is True and exh['bonusShards'] == 12 and exh['bonusCoin'] == 180
          and exh['dCoins'] == exh['baseCoin'] + 180 and exh['dShards'] == exh['baseShard'] and exh['nOwned'] == exh['total'], exh)
    # 스킬 조각 누적 → 레벨업 단위
    lv = pg.evaluate("""() => { const S = window.__SR, sv = S.save;
      sv.profile.level = 20; sv.coins = 5000; sv.skills.shards.flame_smash = 1; sv.skills.lv.flame_smash = 0;
      const c0 = sv.coins; const a = S.skills.up('flame_smash');
      const b = S.skills.up('flame_smash');
      S.shards('flame_smash', 2); const c = S.skills.up('flame_smash');
      const coinsAfterUp = sv.coins;
      /* 상자 2회 열어 조각 누적 */
      sv.skills.shards.gale_step = 0;
      sv.chests.slots[0] = { type: 'wood', state: 'ready', endsAt: 0 }; sv.chests.slots[1] = { type: 'wood', state: 'ready', endsAt: 0 };
      const r1 = S.chests.open(0, false, { rng: () => 0.01 }); const r2 = S.chests.open(1, false, { rng: () => 0.01 });
      return { a, b, c, coins: sv.coins, coinsAfterUp, coinsSpent: c0 - coinsAfterUp, gale: sv.skills.shards.gale_step, r1: r1.shards, r2: r2.shards, lv: sv.skills.lv.flame_smash }; }""")
    ok_lv = (lv['a']['ok'] and lv['a']['level'] == 1 and lv['a']['cost'] == 120 and lv['a']['shards'] == 0
             and lv['b']['ok'] is False and lv['b']['reason'] == 'shard' and lv['b']['need'] == 2
             and lv['c']['ok'] and lv['c']['level'] == 2 and lv['c']['cost'] == 240 and lv['c']['shards'] == 0 and lv['coinsSpent'] == 360
             and lv['r1']['n'] >= 1 and lv['gale'] == lv['r1']['n'] + lv['r2']['n'])
    check('D7 스킬 조각 누적·레벨업 단위: 불꽃스매시 Lv0→1 조각 1 + 120G · 다음은 조각 2 필요(부족 거부) · 조각 2 보충 → Lv2 + 240G (총 %dG) · 상자 개봉 조각 누적 %d' % (lv['coinsSpent'], lv['gale']),
          ok_lv, lv)
    # 확률표 UI (390)
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.2); document.getElementById('chest-tab').click(); }")
    pg.wait_for_timeout(350)
    pg.evaluate("() => { const e = document.getElementById('kc-odds'); if (e && e.scrollIntoView) e.scrollIntoView({ block: 'end' }); const c = document.querySelector('#keychest .kc-card'); if (c) c.scrollTop = c.scrollHeight; }")
    pg.wait_for_timeout(220)
    shot(pg, OUT + '/v12861-chest-odds-390.png')
    ui_odds = pg.evaluate("""() => { const ov = document.getElementById('keychest'); const o = document.getElementById('kc-odds');
      if (!o) return null; const rc = o.getBoundingClientRect();
      const chips = [...o.querySelectorAll('.ko-chip')].map((c) => c.innerText.replace(/\\s+/g, ' ').trim());
      const trs = [...o.querySelectorAll('tbody tr')].map((tr) => ({ grade: tr.querySelector('th').innerText.replace(/\\s+/g, ' ').trim(), pct: tr.querySelector('.ko-pct').textContent.trim(), skins: tr.querySelector('.ko-skin').innerText.replace(/\\s+/g, ' ').trim() }));
      const clip = []; o.querySelectorAll('*').forEach((e) => { if (e.children.length) return; if (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) clip.push(e.textContent.slice(0, 14) + ':' + e.scrollWidth + '/' + e.clientWidth); });
      const card = ov.querySelector('.kc-card'); const cr = card.getBoundingClientRect();
      return { open: !ov.classList.contains('hidden'), inCard: rc.left >= cr.left - 1 && rc.right <= cr.right + 1, inView: rc.top >= -2 && rc.bottom <= innerHeight + 2 && rc.left >= -1 && rc.right <= innerWidth + 1,
        chips, trs, foot: o.querySelector('.ko-foot').innerText.replace(/\\s+/g, ' ').trim(), clip, cardScroll: { sh: card.scrollHeight, ch: card.clientHeight, top: Math.round(card.scrollTop), sw: card.scrollWidth, cw: card.clientWidth }, docSw: document.documentElement.scrollWidth, docCw: document.documentElement.clientWidth }; }""")
    ok_uo = (ui_odds and len(ui_odds['trs']) == 6 and '일반 상자 → 에픽 0%' in ui_odds['foot']
             and ui_odds['trs'][0]['pct'] == '15%' and '일반75' in ui_odds['trs'][0]['skins'] and '고급25' in ui_odds['trs'][0]['skins']
             and ui_odds['trs'][1]['pct'] == '35%' and ui_odds['trs'][2]['pct'] == '55%' and ui_odds['trs'][3]['pct'] == '70%' and ui_odds['trs'][4]['pct'] == '85%' and ui_odds['trs'][5]['pct'] == '100%'
             and '레전드8' in ui_odds['trs'][3]['skins'] and '히든2' in ui_odds['trs'][3]['skins'] and '레전드20' in ui_odds['trs'][4]['skins'] and '히든60' in ui_odds['trs'][5]['skins']
             and ui_odds['inCard'] and ui_odds['inView'] and len(ui_odds['clip']) == 0 and ui_odds['cardScroll']['sw'] <= ui_odds['cardScroll']['cw'] + 1 and ui_odds['docSw'] <= ui_odds['docCw'] + 1)
    check('D8 확률표 공개 UI(390) v1.28.67 상자 6종 표: ' + (' | '.join((t['grade'] + ' ' + t['pct']) for t in (ui_odds['trs'] if ui_odds else []))) + ' · 일반 상자 → 에픽 0% 문구 · 카드 안 스크롤(' + str(ui_odds['cardScroll']['sh']) + '/' + str(ui_odds['cardScroll']['ch']) + ') · 잘림 0 · 가로 넘침 0',
          ok_uo, {'chips': ui_odds and ui_odds['chips'], 'trs': ui_odds and ui_odds['trs'], 'clip': ui_odds and ui_odds['clip'], 'card': ui_odds and ui_odds['cardScroll'], 'inView': ui_odds and ui_odds['inView']})
    pg.evaluate("() => window.__SR.ui.closeKeyChest()")
    pg.wait_for_timeout(150)

    # ================= E. 파트 A — 포니테일 · 임팩트 =================
    # E1 포니테일 지오메트리 실측 (단일 테이퍼 곡선 · 구슬 0)
    pony = pg.evaluate("""() => { const S = window.__SR; S.ui.game.setGender('female'); S.step(0.3); const b = S.body(); const p = b.pony;
      const tail = b.ponyTail; const pos = tail.geometry.attributes.position; const n = pos.count; const rows = 33, rad = 17;
      const rings = []; for (let r = 0; r < rows; r++) { let sx2 = 0, sz2 = 0; for (let j = 0; j < rad; j++) { const i = r * rad + j; sx2 += pos.getX(i); sz2 += pos.getZ(i); } const cx2 = sx2 / rad, cz2 = sz2 / rad; let maxR = 0; for (let j = 0; j < rad; j++) { const i = r * rad + j; const rr = Math.hypot(pos.getX(i) - cx2, pos.getZ(i) - cz2); if (rr > maxR) maxR = rr; } rings.push(+maxR.toFixed(4)); }
      const kinds = p.children.map((c) => c.traverse ? (c.isMesh ? c.geometry.type : 'grp') : '?');
      const maxIdx = rings.indexOf(Math.max(...rings));
      return { kids: p.children.length, tailIsMesh: !!tail.isMesh, geo: tail.geometry.type, tris: tail.geometry.index ? tail.geometry.index.count / 3 : 0, verts: n,
        rings, maxIdx, root: rings[0], peak: Math.max(...rings), tip: rings[rings.length - 1], kinds, hasSphere: p.children.some((c) => c.isMesh && /Sphere/.test(c.geometry.type)),
        tie: p.children.filter((c) => c.isMesh && /Torus/.test(c.geometry.type)).length, matIsHair: tail.material === b.hairMat, vis: p.visible }; }""")
    ok_pony = (pony['kids'] == 2 and pony['tailIsMesh'] and pony['geo'] == 'BufferGeometry' and pony['tris'] == 1024 and pony['verts'] == 561
               and not pony['hasSphere'] and pony['tie'] == 1 and pony['matIsHair'] and pony['vis']
               and 0.015 <= pony['root'] <= 0.03 and 0.040 <= pony['peak'] <= 0.048 and 4 <= pony['maxIdx'] <= 12 and pony['tip'] <= 0.003
               and pony['rings'][20] < pony['rings'][pony['maxIdx']] * 0.8 and pony['rings'][28] < pony['rings'][20] * 0.55)
    check('E1 포니테일 단일 곡선 메쉬 실측: pony 자식 %d(테일+머리끈 · 구체 %s) · %s %d정점/%d삼각형 · 반지름 루트 %.3f → 최대 %.3f(행 %d) → 끝 %.4f(날렵하게 좁아짐)' % (
          pony['kids'], pony['hasSphere'], pony['geo'], pony['verts'], pony['tris'], pony['root'], pony['peak'], pony['maxIdx'], pony['tip']), ok_pony, pony)
    # E1b v1.28.66 — 허리 옆 튀어나오던 뾰족한 모서리 제거: 치마·반바지·허리 밴드·허리 라인의 윗단(개방 림)이
    #     모두 셔츠 허리 반지름(≈0.136 · z 0.087) 안에 묻혀 있는지 기하 실측.
    waist = pg.evaluate("""() => { const b = window.__SR.body();
      const ringTop = (m) => { const p = m.geometry.attributes.position; let maxY = -1e9; for (let i = 0; i < p.count; i++) if (p.getY(i) > maxY) maxY = p.getY(i);
        let rmax = 0, xmax = 0, zmax = 0; for (let i = 0; i < p.count; i++) { if (Math.abs(p.getY(i) - maxY) < 1e-4) { const x = p.getX(i), z = p.getZ(i); rmax = Math.max(rmax, Math.hypot(x, z)); xmax = Math.max(xmax, Math.abs(x)); zmax = Math.max(zmax, Math.abs(z)); } }
        return { maxY: +maxY.toFixed(4), rmax: +rmax.toFixed(4), xmax: +xmax.toFixed(4), zmax: +zmax.toFixed(4) }; };
      const kids = b.hips.children; const chest = b.torso.children[0]; const cp = chest.geometry.attributes.position;
      let cx = 0, cz = 0; for (let i = 0; i < cp.count; i++) { if (Math.abs(cp.getY(i) + 0.010) < 0.002) { cx = Math.max(cx, Math.abs(cp.getX(i))); cz = Math.max(cz, Math.abs(cp.getZ(i))); } }
      return { skirt: ringTop(b.skirt), seat: ringTop(kids[2]), waistBand: ringTop(kids[0]), waistLine: ringTop(kids[1]), chest: { x: +cx.toFixed(4), z: +cz.toFixed(4) } }; }""")
    ok_w = (all(waist[k]['maxY'] >= 0.055 and waist[k]['rmax'] <= 0.105 for k in ('skirt', 'seat', 'waistBand', 'waistLine'))
            and all(waist[k]['xmax'] < waist['chest']['x'] and waist[k]['zmax'] < waist['chest']['z'] for k in ('skirt', 'seat', 'waistBand', 'waistLine')))
    check('E1b 허리 윗단 셔츠 안 감김(기하 실측): 치마 r%.3f(z %.3f) · 반바지 r%.3f(z %.3f) · 허리밴드 r%.3f(z %.3f) · 허리라인 r%.3f(z %.3f) < 셔츠 허리 x %.3f / z %.3f — 윗단 최고 y %.3f~%.3f' % (
          waist['skirt']['rmax'], waist['skirt']['zmax'], waist['seat']['rmax'], waist['seat']['zmax'], waist['waistBand']['rmax'], waist['waistBand']['zmax'], waist['waistLine']['rmax'], waist['waistLine']['zmax'],
          waist['chest']['x'], waist['chest']['z'], min(waist[k]['maxY'] for k in ('skirt', 'seat', 'waistBand', 'waistLine')), max(waist[k]['maxY'] for k in ('skirt', 'seat', 'waistBand', 'waistLine'))),
          ok_w, waist)
    # E2 여자 근접 캡처 — 3/4 측면(포니테일이 보이는 각도)
    pg.evaluate("""() => { const S = window.__SR; document.getElementById('menu').classList.add('hidden'); document.getElementById('app').classList.remove('menu-on');
      document.getElementById('hud').style.opacity = '0'; S.toMenu(); S.step(0.2); document.getElementById('menu').classList.add('hidden'); document.getElementById('app').classList.remove('menu-on');
      S.heroCloseup({ d: 1.05, side: 0.70, h: 1.55, ty: 1.47 }); }""")
    pg.wait_for_timeout(180)
    shot(pg, OUT + '/v12861-female-closeup-390.png')
    fc = pg.evaluate("() => ({ info: window.__SR.info(), sceneVis: getComputedStyle(document.getElementById('scene')).visibility })")
    try:
        from PIL import Image
        im = Image.open(OUT + '/v12861-female-closeup-390.png').convert('RGB')
        W2, H2 = im.size
        px = list(im.crop((int(W2 * 0.24), int(H2 * 0.52), int(W2 * 0.76), int(H2 * 0.86))).getdata())
        navy = [c for c in px if c[2] > c[0] + 25 and c[2] > c[1] + 8 and c[2] < 150 and c[0] < 90]
        mint = [c for c in px if c[1] > 150 and c[2] > 140 and c[0] < 150 and c[1] > c[0] + 45]
        hpx = list(im.crop((int(W2 * 0.18), int(H2 * 0.22), int(W2 * 0.82), int(H2 * 0.40))).getdata())
        brown = [c for c in hpx if 45 <= c[0] <= 120 and c[0] >= c[1] and c[1] < 85 and c[2] < 70]
        check('E2 여자 근접 캡처(v12861-female-closeup-390.png): 드로우콜 %d(≤360) · 딥 네이비 상의 %d픽셀 · 민트 포인트 %d · 다크 브라운 헤어·포니테일 %d픽셀(≥900)' % (
              fc['info']['calls'], len(navy), len(mint), len(brown)),
              fc['sceneVis'] == 'visible' and 0 < fc['info']['calls'] <= 360 and len(navy) >= 1500 and len(mint) >= 300 and len(brown) >= 900,
              {'calls': fc['info']['calls'], 'navy': len(navy), 'mint': len(mint), 'brown': len(brown)})
    except Exception as ex:
        check('E2 여자 근접 캡처 픽셀 실측', False, str(ex))
    # E3 임팩트 링 지오메트리·스킨 색·투명도 실측 (goldbolt)
    pg.evaluate("""() => { const S = window.__SR, G = S.G;
      S.toMenu(); S.step(0.2); S.save.racket.effect = 'goldbolt'; S.applyRacket();
      S.setTrophy(120); S.start({ view: '3p' }); S.step(0.3);
      S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show');
      S.setupRally({ x: 0.10, y: 1.90, z: -4.40, vx: 0, vy: -1.6, vz: -1.2, px: 0.10, pz: -4.20, from: 'ai' });
      S.gesture('down', 0.92, {});
      for (let i = 0; i < 80 && !(G.matchStats.hits >= 1); i++) S.step(1 / 120); }""")
    pg.evaluate("() => window.__SR.step(0.09)")
    pg.wait_for_timeout(40)
    shot(pg, OUT + '/v12861-impact-390.png')
    impm = pg.evaluate("() => ({ im: window.__SR.impact(), info: window.__SR.info() })")
    # fx 인스턴스는 main.js 내부 fx — 링 지오메트리 파라미터는 소스 마커(A5)로 이미 검증. 여기서는 색·투명도·호출 수·스크린샷 실측.
    im = impm['im']
    check('E3 스매시 임팩트(goldbolt 스킨): 3겹 링 visible · 주 링 색 %s(스킨 시그니처 골드) · 코어 %s · 오라 %s · 스파크 %d · 드로우콜 %d(≤360) · flash 생략 %s' % (
          im['ring3Color'], im['core'], im['glowColor'], im['sparks'], impm['info']['calls'], not im['flash']),
          im['ring'] and im['ring2'] and im['ring3'] and im['core'] and im['glow'] and im['sparks'] >= 10 and im['ring3Color'] == '#ffd84a' and im['glowColor'] == '#ffd84a'
          and im['sig'] == '#ffd84a' and impm['info']['calls'] <= 360 and not im['flash'], im)
    try:
        from PIL import Image
        iw = Image.open(OUT + '/v12861-impact-390.png').convert('RGB')
        ipx = list(iw.crop((0, 200, 390, 620)).getdata())
        gold = [c for c in ipx if c[0] > 200 and c[1] > 150 and c[2] < 150 and c[0] - c[2] > 60]
        white = [c for c in ipx if c[0] > 245 and c[1] > 245 and c[2] > 235]
        check('E4 임팩트 캡처(v12861-impact-390.png) 픽셀 실측: 390×844 · 골드 스킨 글로우 %d픽셀(≥800) · 순백 포화 %d픽셀(≤26000 — 두꺼운 흰 도넛 제거)' % (len(gold), len(white)),
              iw.size == (390, 844) and len(gold) >= 800 and len(white) <= 26000,
              {'size': iw.size, 'gold': len(gold), 'white': len(white)})
    except Exception as ex:
        check('E4 임팩트 캡처 픽셀 실측', False, str(ex))
    # 다른 스킨(시안·바이올렛·에메랄드) 링 색 구분
    cols = {}
    for eff in ('riptide', 'void', 'wind'):
        cols[eff] = pg.evaluate("""(eff) => { const S = window.__SR, G = S.G;
          S.toMenu(); S.step(0.2); S.save.racket.effect = eff; S.applyRacket();
          S.setTrophy(120); S.start({ view: '3p' }); S.step(0.25); S.ui.hint('');
          S.setupRally({ x: 0.10, y: 1.90, z: -4.40, vx: 0, vy: -1.6, vz: -1.2, px: 0.10, pz: -4.20, from: 'ai' });
          S.gesture('down', 0.92, {});
          for (let i = 0; i < 80 && !(G.matchStats.hits >= 1); i++) S.step(1 / 120);
          const im = S.impact(); return { ring3: im.ring3Color, glow: im.glowColor, sig: im.sig, calls: S.info().calls }; }""", eff)
    check('E5 스킨 고유 색 충격파: 아쿠아 리프(시안) %s · 보이드(바이올렛) %s · 윈드(에메랄드) %s — 링·오라 모두 스킨 시그니처 색 · 드로우콜 ≤360(%s)' % (
          cols['riptide']['ring3'], cols['void']['ring3'], cols['wind']['ring3'], [cols[k]['calls'] for k in cols]),
          cols['riptide']['ring3'] == '#5ff0e6' and cols['void']['ring3'] == '#8f6bff' and cols['wind']['ring3'] == '#45e0b0'
          and all(cols[k]['ring3'] == cols[k]['sig'] and cols[k]['calls'] <= 360 for k in cols), cols)

    # ================= F. 인게임·320·오류 =================
    ing = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.2); S.save.racket.effect = 'goldbolt'; S.applyRacket();
      S.setTrophy(120); S.start({ view: '3p' }); S.step(0.35); S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show'); S.serve('long'); S.step(0.26);
      const d = document.documentElement; const over = []; document.querySelectorAll('#hud *').forEach((e) => { const r = e.getBoundingClientRect(); if (r.width > 0 && (r.right > innerWidth + 1 || r.left < -1)) over.push((e.id || e.className || e.tagName) + ''); });
      return { phase: S.G.phase, calls: S.info().calls, over: over.slice(0, 5), sw: d.scrollWidth, cw: d.clientWidth }; }""")
    shot(pg, OUT + '/v12861-ingame-390.png')
    check('F1 인게임 3인칭(390): phase %s · 드로우콜 %d(≤360) · 가로 넘침 0(%d/%d · %s)' % (ing['phase'], ing['calls'], ing['sw'], ing['cw'], ing['over'] or '-'),
          ing['phase'] in ('serve', 'rally') and ing['calls'] <= 360 and ing['sw'] <= ing['cw'] + 1 and len(ing['over']) == 0, ing)
    # 320 인게임 + 320 확률표
    pg32 = pg2
    pg32.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.2); S.setTrophy(120); S.start({ view: '3p' }); S.step(0.35); S.ui.hint('');
      const t = document.getElementById('toast'); if (t) t.classList.remove('show'); S.serve('long'); S.step(0.26); }""")
    pg32.wait_for_timeout(120)
    i32 = pg32.evaluate("""() => { const S = window.__SR; const d = document.documentElement; const over = []; document.querySelectorAll('#hud *').forEach((e) => { const r = e.getBoundingClientRect(); if (r.width > 0 && (r.right > innerWidth + 1 || r.left < -1)) over.push((e.id || e.className || e.tagName) + ''); });
      return { phase: S.G.phase, calls: S.info().calls, sw: d.scrollWidth, cw: d.clientWidth, over: over.slice(0, 6) }; }""")
    shot(pg32, OUT + '/v12861-ingame-320.png')
    pg32.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.2); document.querySelectorAll('.overlay').forEach((o) => { if (o.id !== 'app' && o.id !== 'boot') o.classList.add('hidden'); }); }")
    pg32.wait_for_timeout(200)
    pg32.evaluate("() => document.getElementById('chest-tab').click()")
    pg32.wait_for_timeout(320)
    pg32.evaluate("() => { const c = document.querySelector('#keychest .kc-card'); if (c) c.scrollTop = c.scrollHeight; }")
    pg32.wait_for_timeout(200)
    shot(pg32, OUT + '/v12861-chest-odds-320.png')
    o32 = pg32.evaluate("""() => { const ov = document.getElementById('keychest'); const o = document.getElementById('kc-odds'); const card = ov.querySelector('.kc-card');
      o.scrollIntoView({ block: 'end' });
      const rc = o.getBoundingClientRect(), cr = card.getBoundingClientRect();
      const clip = []; o.querySelectorAll('*').forEach((e) => { if (e.children.length) return; if (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) clip.push(e.textContent.slice(0, 12) + ':' + e.scrollWidth + '/' + e.clientWidth); });
      const d = document.documentElement;
      return { inCard: rc.left >= cr.left - 1 && rc.right <= cr.right + 1, inView: rc.top >= -2 && rc.bottom <= innerHeight + 2, clip, sw: card.scrollWidth, cw: card.clientWidth, docSw: d.scrollWidth, docCw: d.clientWidth, chips: o.querySelectorAll('.ko-chip').length, trs: o.querySelectorAll('tbody tr').length }; }""")
    pg32.wait_for_timeout(120)
    pg32.evaluate("() => { const o = document.getElementById('kc-odds'); if (o) o.scrollIntoView({ block: 'end' }); }")
    pg32.wait_for_timeout(100)
    shot(pg32, OUT + '/v12861-chest-odds-320.png')
    check('F2 320×568: 인게임 phase %s · 드로우콜 %d(≤360) · 넘침 0(%d/%d · %s) || 확률표 카드 안(%s)·화면 안(%s) · 칩 %d · 6행 · 잘림 0(%s) · 카드 가로 넘침 %d/%d · 문서 %d/%d' % (
          i32['phase'], i32['calls'], i32['sw'], i32['cw'], i32['over'] or '-', o32['inCard'], o32['inView'], o32['chips'], o32['clip'] or '-', o32['sw'], o32['cw'], o32['docSw'], o32['docCw']),
          i32['phase'] in ('serve', 'rally') and i32['calls'] <= 360 and i32['sw'] <= i32['cw'] + 1 and len(i32['over']) == 0
          and o32['inCard'] and o32['inView'] and o32['trs'] == 6 and len(o32['clip']) == 0 and o32['sw'] <= o32['cw'] + 1 and o32['docSw'] <= o32['docCw'] + 1,
          {'i32': i32, 'o32': o32})
    # 320 뷰어 열림(배지·버튼 줄바꿈)
    pg32.evaluate("() => { window.__SR.ui.closeKeyChest(); document.getElementById('bag-tab').click(); }")
    pg32.wait_for_timeout(200)
    pg32.evaluate("() => { const b = document.querySelector('#bag-body [data-bagtab=\"codex\"]'); if (b) b.click(); }")
    pg32.wait_for_timeout(200)
    pg32.wait_for_timeout(300)
    pg32.evaluate("() => { const c = document.querySelector('.bag-skin[data-skin=\"thunderGold\"]'); if (c) c.click(); }")
    pg32.wait_for_timeout(700)
    v32 = pg32.evaluate("""() => { const S = window.__SR; const st = S.viewerState(); const d = document.documentElement;
      const over = []; document.querySelectorAll('#racket-viewer .rv-top *, #racket-viewer .rv-actions *').forEach((e) => { const r = e.getBoundingClientRect(); if (r.width > 0 && (r.right > innerWidth + 1 || r.left < -1)) over.push((e.id || e.className) + ''); });
      const btns = [...document.querySelectorAll('.rv-actions .rv-btn')].filter((b) => !b.classList.contains('hidden')).map((b) => { const r = b.getBoundingClientRect(); return { t: b.textContent.trim(), in: r.left >= -1 && r.right <= innerWidth + 1 }; });
      return { open: st.open, calls: st.calls, rar: document.getElementById('rv-rarity').textContent, num: document.getElementById('rv-grade-num').textContent, over, btns, sw: d.scrollWidth, cw: d.clientWidth }; }""")
    shot(pg32, OUT + '/v12861-racket-viewer-320.png')
    pg32.evaluate("() => window.__SR.closeViewer()")
    check('F3 320 뷰어: 열림 %s · 드로우콜 %d · 배지 "%s %s" · 버튼 %d개 전부 화면 안(%s) · 넘침 0(%s · %d/%d)' % (
          v32['open'], v32['calls'], v32['rar'], v32['num'], len(v32['btns']), all(b['in'] for b in v32['btns']), v32['over'] or '-', v32['sw'], v32['cw']),
          v32['open'] and v32['calls'] >= 30 and v32['rar'] == '레전드' and v32['num'] == '5등급' and len(v32['btns']) >= 3 and all(b['in'] for b in v32['btns']) and len(v32['over']) == 0 and v32['sw'] <= v32['cw'] + 1, v32)

    # ================= H. 오류·한글 =================
    allerr = errs + errs2
    check('H1 콘솔 오류·페이지 예외 0 (390·320 · 가방 필터 7종 · 뷰어·임팩트 · 상자 개봉·확률표 · 스킬 레벨업 전 흐름)', len(allerr) == 0, {'errs': allerr[:6]})
    hg = pg.evaluate("""() => { const t = document.body.innerText || ''; let bad = 0; for (const ch of t) if (ch === '\\ufffd' || ch === '\\u25a1') bad++; return { len: t.length, bad: bad, hangul: (t.match(/[가-힣]/g) || []).length }; }""")
    check('H2 한글 깨짐 0: 대체문자·□ %d개 · 한글 %d자' % (hg['bad'], hg['hangul']), hg['bad'] == 0 and hg['hangul'] > 20, hg)

    br.close()

print('\n==== RESULT: %s (%d/%d) ====' % ('PASS' if not fails else 'FAIL', len(res) - len(fails), len(res)))
for f in fails:
    print('  FAIL:', f)
try:
    with open(OUT + '/verify-v12861.json' if not args.live else OUT + '/verify-v12861-live.json', 'w') as fp:
        json.dump({'ver': VER, 'live': bool(args.live), 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'res': res}, fp, ensure_ascii=False)
except Exception:
    pass
sys.exit(1 if fails else 0)
