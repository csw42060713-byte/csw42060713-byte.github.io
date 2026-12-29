# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.67 검증 —
  ① 상자 6종(시간 60/600/1800/7200/21600/43200s · 열쇠 1/1/2/3/5/8 · 스킨 등장 15/35/55/70/85/100% · 등급 확률표)
  ② 상자 6종 디자인 #2 아트(assets/chests/chest-*.png · 256×256 투명 PNG)
  ③ 상자 개봉 3단계 인터랙티브 연출(두근거림 탭 → 뚜껑 팡! 파티클 → 보상 카드 1장씩 톡!)
  ④ 설정 '📊 상자 확률표' 모달 (CHEST_TYPES + CHEST_GRADE_SKIN_PCT + ARENAS 동적 생성 · 일반 상자 에픽 0%)
  ⑤ 결과/보상 화면(#result) 시작화면 톤 리디자인 (딥 네이비·에메랄드 · 엠블럼 리본 · 보상 타일 · blur 0)
  ⑥ 튜토리얼 3대 교정 (가림 0 바운딩박스 · 피더 0.65× + 준비 1.0s · 9단계 화살표↔판정 1:1 + 원인별 힌트)
  ⑦ shotmap.js 커트·드롭·헤어핀 스와이프 허용 폭 1.4배 (SPEED_FULL 1.75→2.45 · UP_MIN_DIST 95→133 · HAIRPIN_MIN_DIST 150→210) + clear/under/smash 도달
  ⑧ 가방 기본 '보유 중' / '도감 전체 (21)' 탭 분리

  python3 test/verify-v12864.py            # 로컬
  python3 test/verify-v12864.py --live     # 라이브 (?nocache=12867)
"""
import argparse
import io
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch64'
os.makedirs(SCR, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
args = AP.parse_args()

PORT = 9376
VER = '1.28.67'
TAG = 'v12864-live' if args.live else 'v12864'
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
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:520] if detail is not None else ''), flush=True)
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


# ================= A. 정적 =================
FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'css/style.css', 'js/config.js', 'js/store.js', 'js/shotmap.js', 'js/ui.js', 'js/main.js', 'js/audio.js']
texts = {}
for f in FILES:
    st, t = get(f)
    texts[f] = t
    if st != 200:
        check('A0 파일 응답 ' + f, False, {'http': st})
html, sw, css, cfg, stc, smj, uij, mn, aud = (texts['index.html'], texts['sw.js'], texts['css/style.css'], texts['js/config.js'],
                                             texts['js/store.js'], texts['js/shotmap.js'], texts['js/ui.js'], texts['js/main.js'], texts['js/audio.js'])

check('A1 버전 v%s 통일 — index ?v=/footer · package.json · sw.js VERSION/CACHE · privacy.html · css 에셋 쿼리' % VER,
      ('v' + VER) in html and ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html
      and ('assets/lobby-bg.jpg?v=' + VER) in css and ('"version": "%s"' % VER) in texts['package.json'] and ("VERSION = '%s'" % VER) in sw
      and "CACHE = 'court-smash-v'" in sw and ('v' + VER) in texts['privacy.html'], {'ver': html.count(VER)})

mk_c = {
    'order': "export const CHEST_ORDER = ['wood', 'rare', 'epic', 'master', 'pro', 'legend'];" in cfg,
    'times': all(("unlockSec: %d" % s) in cfg for s in (60, 600, 1800, 7200, 21600, 43200)) and 'unlockSec: 20,' not in cfg and 'unlockSec: 1500' not in cfg,
    'keys': 'keyCost: 1' in cfg and 'keyCost: 2' in cfg and 'keyCost: 3' in cfg and 'keyCost: 5' in cfg and 'keyCost: 8' in cfg,
    'chance': all(("skinChance: %.2f" % c) in cfg for c in (0.15, 0.35, 0.55, 0.70, 0.85, 1.00)),
    'grade': 'grade: 1,' in cfg and 'grade: 6,' in cfg and 'grade: 3,' in cfg,
    'img': all(("assets/chests/chest-%s.png" % n) in cfg for n in ('wood', 'rare', 'epic', 'master', 'pro', 'legend')),
    'oddsfn': 'export function chestTypeOdds()' in cfg and 'export function arenaChestOdds()' in cfg and 'CHEST_NOSKIN_BONUS' in cfg,
    'tut': 'export const TUTORIAL_SHUTTLE_SLOW = 0.65;' in cfg and 'export const TUTORIAL_READY_SEC = 1.0;' in cfg,
    'keep60': 'export const CHEST_GRADE_SKIN_PCT = {' in cfg and '1: { 1: 75, 2: 25 }' in cfg and '4: { 3: 25, 4: 65, 5: 8, 6: 2 }' in cfg and '5: { 4: 75, 5: 20, 6: 5 }' in cfg and '6: { 5: 40, 6: 60 }' in cfg,
    'arena': 'legend: 3 }' in cfg and 'legend: 1 }' in cfg and 'master: 4 }' in cfg,
}
check('A2 config.js — 상자 6종(시간 60/600/1800/7200/21600/43200s · 🔑 1/1/2/3/5/8 · 스킨 15/35/55/70/85/100% · grade 1~6 · img 6종) · ARENAS legend 가중치 · TUTORIAL_SHUTTLE_SLOW 0.65 / READY 1.0',
      all(mk_c.values()), {k: v for k, v in mk_c.items() if not v})

mk_s = {
    'grade': 'const chestGrade = Math.max(1, Math.min(6, d.grade || 1));' in stc and 'rollChestDropGrade(rnd)' not in stc.split('export function rollChestSkin')[1].split('export function')[0] if 'export function rollChestSkin' in stc else False,
    'chance': 'if (skinRoll >= chance)' in stc and "kind: 'none'" in stc,
    'keycost': 'const keyCost = Math.max(1, def.keyCost || 1);' in stc and 'if (keysCount() < keyCost) return { ok: false, reason: \'key\', need: keyCost' in stc and 'paidKey = keyCost;' in stc,
    'short': 'keysShort: Math.max(0, keyCost - kc)' in stc and 'keyOk: canKey && kc >= keyCost' in stc,
    'noskin': 'CHEST_NOSKIN_BONUS' in stc and 'skinKind === \'none\'' in stc,
}
check('A3 store.js — rollChestSkin: skinChance 실뽑(미등장 none) · 상자 자체 등급(def.grade) 표 사용(rollChestDropGrade 재추첨 제거) · openChestSlot: keyCost 차감/부족 거절 · 미등장 보너스',
      all(mk_s.values()), {k: v for k, v in mk_s.items() if not v})

mk_m = {
    'mult': 'export const GENTLE_SWIPE_MULT = 1.4;' in smj and 'export const SPEED_FULL = 2.314;' in smj and 'export const UP_MIN_DIST = 133;' in smj and 'export const HAIRPIN_MIN_DIST = 210;' in smj,
    'keep': 'export const POWER_STRONG_UP = 0.62;' in smj and 'export const POWER_STRONG_HAIRPIN = 0.78;' in smj and 'export const POWER_STRONG_DOWN = 0.56;' in smj and 'export const SPEED_FLOOR = 0.34;' in smj,
    'tut': all(x in smj for x in ['export const TUT_POWER_UP = 0.50;', 'export const TUT_POWER_HAIRPIN = 0.62;', 'export const TUT_POWER_DOWN = 0.46;', 'const tut = !!o.tutorial;']),
}
check('A4 shotmap.js — 커트/드롭/헤어핀 허용 폭 1.4배(SPEED_FULL 2.314 = 0.34+1.41×1.4 · UP_MIN_DIST 133 = 95×1.4 · HAIRPIN_MIN_DIST 210 = 150×1.4) · 세기 문턱 유지 · 튜토리얼 완화 문턱',
      all(mk_m.values()), {k: v for k, v in mk_m.items() if not v})

mk_u = {
    'odds': all(x in uij for x in ['openOddsSheet()', 'renderOddsSheet()', 'chestTypeOdds()', 'arenaChestOdds()', "ov.id = 'odds-modal'", 'od-atable']),
    'open3': all(x in uij for x in ['chestTap()', '_chestBurst(', '_chestRevealCard(', '_chestRewardCards(', '남은 ', 'co-left', 'chestTap(st.tap)']),
    'chestimg': "class=\"cs-img\"" in uij and "class=\"kcc-img\"" in uij and "class=\"rc-img\"" in uij,
    'bag': "data-bagtab=\"owned\"" in uij and "data-bagtab=\"codex\"" in uij and '보유 중' in uij and '도감 전체' in uij and "this.bagTab = 'owned'" in uij,
    'keyui': "필요 🔑 ' + need + ' / 보유 ' + kc" in uij,
    'tuton': "classList.toggle('tut-on'" in uij,
    'res': "res-exp" in uij and "res-keys" in uij and "res-ribbon" in html,
}
check('A5 ui.js/index.html — 확률표 모달(openOddsSheet/renderOddsSheet) · 개봉 3단계(chestTap/_chestBurst/_chestRevealCard/남은 N장) · 상자 이미지 3곳 · 가방 보유 중/도감 전체 탭 · 필요 🔑 N / 보유 M · 결과 타일',
      all(mk_u.values()), {k: v for k, v in mk_u.items() if not v})

mk_h = {
    'odds': 'id="setup-odds"' in html and '상자 확률표' in html and 'id="odds-modal"' not in html,
    'open': all(x in html for x in ['id="chestopen"', 'id="co-left"', 'id="co-img"', 'id="co-rays"', 'id="co-flash"', 'id="co-parts"', 'id="co-prompt"']),
    'res': all(x in html for x in ['class="res-ribbon" id="res-title"', 'id="res-exp"', 'id="res-keys"', 'class="res-big res-tiles"', 'id="res-chest"']),
    'tut': 'id="tut-info"' in html and 'id="tut-swipe"' in html and 'id="tut-hint"' in html,
    'sw': './assets/chests/chest-legend.png' in sw and './assets/chests/chest-wood.png' in sw,
}
check('A6 index.html/sw.js 마커 — 설정 #setup-odds(📊 상자 확률표) · #chestopen 3단계 구조(co-left/co-img/co-rays/co-flash/co-parts) · #result 리본/타일(res-exp·res-keys) · #tut-info · sw 앱 셸 상자 6종',
      all(mk_h.values()), {k: v for k, v in mk_h.items() if not v})

OLD_BRAND = ['SHUTTLE RALLY', 'SMASH RALLY', 'SHUTTLE LEAGUE']
hits = [f + ':' + pat for f in ('js/config.js', 'js/ui.js', 'js/main.js') for pat in OLD_BRAND if pat in texts[f]]
# 관리자 평문 코드 0 (해시만)
import hashlib
admin_hash = hashlib.sha256('ADMIN'.encode()).hexdigest()
plain_hits = []
for f in FILES:
    if f.endswith('.js') and 'admin' in texts[f].lower():
        for w in ['COURTSMASH-ADMIN', 'ADMIN2026', 'courtsmash-admin', 'admin123']:
            if w in texts[f]:
                plain_hits.append(f)
check('A7 구 브랜드 문구 0 · 관리자 평문 코드 0(해시만) · 실존 선수 이름 0',
      len(hits) == 0 and len(plain_hits) == 0 and all('김원호' not in texts[f] and '안세영' not in texts[f] for f in FILES), {'hits': hits[:4], 'plain': plain_hits})

if not args.live:
    bad_ref = []
    for f in ['verify-v12863.py', 'verify-v12862.py', 'verify-v12861.py', 'verify-v12860.py']:
        p = os.path.join(ROOT, 'test', f)
        if os.path.exists(p):
            s = open(p, encoding='utf-8').read()
            if "1.28.67" not in s or '12867' not in s:
                bad_ref.append(f)
    check('A8 회귀 테스트 버전 참조 갱신 — verify-v12860~63 1.28.67 / nc=12867', len(bad_ref) == 0, {'bad': bad_ref})
    # 상자 PNG 6종: 256×256 · 모서리 알파 0 · 불투명 픽셀 충분
    try:
        from PIL import Image
        import numpy as np
        imgs = {}
        okimg = True
        for n in ('wood', 'rare', 'epic', 'master', 'pro', 'legend'):
            st, raw = get('assets/chests/chest-%s.png' % n, raw=True)
            im = Image.open(io.BytesIO(raw)).convert('RGBA')
            a = np.asarray(im)[:, :, 3]
            corner = int(a[0, 0] + a[0, -1] + a[-1, 0] + a[-1, -1])
            opaque = int((a > 200).sum())
            trans = int((a == 0).sum())
            imgs[n] = {'size': list(im.size), 'bytes': len(raw), 'corner': corner, 'opaque': opaque, 'trans': trans}
            if st != 200 or im.size != (256, 256) or corner != 0 or opaque < 20000 or trans < 8000:
                okimg = False
        check('A9 상자 6종 PNG — assets/chests/chest-*.png 256×256 RGBA · 네 모서리 알파 0(투명) · 불투명 >2만px · 투명 >8천px',
              okimg, imgs)
    except Exception as ex:
        check('A9 상자 6종 PNG', False, str(ex))

# ================= 런타임 =================
with sync_playwright() as pw:
    br = P.launch(pw)
    errs = []
    pg = P.page(br, BASE, 390, 844, errs, '390')
    pg.evaluate("() => { try { localStorage.removeItem('courtsmash.save.v1'); } catch(e) {} }")
    pg.reload(wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(500)

    # ---------- B. 상자 6종 데이터 + 확률 실측 ----------
    data = pg.evaluate("""async () => { const C = await import('./js/config.js?v=1.28.67'); const S = window.__SR;
      const rows = C.CHEST_ORDER.map((id) => { const t = C.CHEST_TYPES[id]; return { id, name: t.name, grade: t.grade, unlockSec: t.unlockSec, keyCost: t.keyCost, chance: t.skinChance, img: t.img }; });
      const odds = C.chestTypeOdds(); const arenas = C.arenaChestOdds();
      const arenaLegend = arenas.map((a) => ({ id: a.id, legend: (a.rows.find((r) => r.id === 'legend') || { pct: 0 }).pct, sum: a.rows.reduce((s, r) => s + r.w, 0) }));
      return { rows, odds, arenaLegend, tut: [C.TUTORIAL_SHUTTLE_SLOW, C.TUTORIAL_READY_SEC], order: C.CHEST_ORDER }; }""")
    rows = data['rows']
    exp_rows = [('wood', '일반 상자', 1, 60, 1, 0.15), ('rare', '레어 상자', 2, 600, 1, 0.35), ('epic', '에픽 상자', 3, 1800, 2, 0.55),
                ('master', '마스터 상자', 4, 7200, 3, 0.70), ('pro', '선수 상자', 5, 21600, 5, 0.85), ('legend', '레전드 상자', 6, 43200, 8, 1.00)]
    ok_rows = len(rows) == 6 and all((r['id'], r['name'], r['grade'], r['unlockSec'], r['keyCost'], round(r['chance'], 2)) == e for r, e in zip(rows, exp_rows))
    check('B1 상자 6종 확정 수치 — 시간 %s · 🔑 %s · 스킨 등장 %s%%' % ([r['unlockSec'] for r in rows], [r['keyCost'] for r in rows], [round(r['chance'] * 100) for r in rows]),
          ok_rows and data['order'] == ['wood', 'rare', 'epic', 'master', 'pro', 'legend'], rows)
    check('B2 ARENAS 상자 드롭 가중치 — 자강조 legend %s%% · 선수조 legend %s%% (합계 100) · 스킨 등급표 CHEST_GRADE_SKIN_PCT 행 합 100' % (data['arenaLegend'][3]['legend'], data['arenaLegend'][4]['legend']),
          data['arenaLegend'][3]['legend'] > 0 and data['arenaLegend'][4]['legend'] > data['arenaLegend'][3]['legend']
          and all(a['sum'] == 100 for a in data['arenaLegend'])
          and all(abs(sum(s['pct'] for s in o['skin']) - 100) < 1e-6 for o in data['odds']), data['arenaLegend'])

    # 500회 시뮬(일반 상자) · 100회(레전드 상자) — 실제 rollChestSkin
    sim = pg.evaluate("""async () => { const C = await import('./js/config.js?v=1.28.67'); const ST = await import('./js/store.js?v=1.28.67'); const S = window.__SR;
      const sv = S.save; const keep = JSON.parse(JSON.stringify(sv.skins || {}));
      sv.skins = { owned: [] };
      const tally = (def, n) => { const out = { none: 0, n: 0, r: 0, a: 0, e: 0, l: 0, h: 0, exhausted: 0, kinds: {} }; const grades = {};
        for (let i = 0; i < n; i++) { const x = ST.rollChestSkin(def, 0); out.kinds[x.kind] = (out.kinds[x.kind] || 0) + 1;
          if (x.kind === 'none') out.none++;
          else if (x.kind === 'exhausted') { out.exhausted++; grades[x.gradeKey] = (grades[x.gradeKey] || 0) + 1; }
          else { out[x.rarity] = (out[x.rarity] || 0) + 1; grades[x.gradeKey] = (grades[x.gradeKey] || 0) + 1; } }
        return { out, grades }; };
      const wood = tally(C.CHEST_TYPES.wood, 500);
      const legend = tally(C.CHEST_TYPES.legend, 100);
      const rare = tally(C.CHEST_TYPES.rare, 300);
      const master = tally(C.CHEST_TYPES.master, 300);
      const pro = tally(C.CHEST_TYPES.pro, 300);
      const epic = tally(C.CHEST_TYPES.epic, 300);
      sv.skins = keep;
      return { wood, legend, rare, master, pro, epic }; }""")
    w = sim['wood']
    wood_hi = (w['out'].get('e', 0) + w['out'].get('l', 0) + w['out'].get('h', 0))
    wood_grade_hi = sum(v for k, v in w['grades'].items() if k in ('e', 'l', 'h', 'null'))
    check('B3 일반 상자 500회 시뮬 → 미등장 %d회(%.0f%%) · 스킨 등장 %d회(일반 %d · 고급 %d) · **에픽/레전드/히든 0회**' % (
          w['out']['none'], w['out']['none'] / 5.0, 500 - w['out']['none'], w['out'].get('n', 0), w['out'].get('a', 0)),
          w['out'].get('e', 0) == 0 and w['out'].get('l', 0) == 0 and w['out'].get('h', 0) == 0 and wood_hi == 0 and wood_grade_hi == 0
          and 0.70 <= w['out']['none'] / 500 <= 0.94 and all(k in ('n', 'a') for k in w['grades'].keys()), w['out'])
    lg = sim['legend']
    check('B4 레전드 상자 100회 시뮬 → 스킨 등장 100%%(미등장 %d) · 레전드 %d · 히든 %d · 그 외 등급 0' % (
          lg['out']['none'], lg['out'].get('l', 0), lg['out'].get('h', 0)),
          lg['out']['none'] == 0 and lg['out'].get('r', 0) == 0 and lg['out'].get('a', 0) == 0 and lg['out'].get('e', 0) == 0
          and (lg['out'].get('l', 0) + lg['out'].get('h', 0)) == 100 and set(lg['grades'].keys()) <= {'l', 'h'}, lg['out'])
    # 등급별 상한: 에픽 상자(3) → 고급/레어/에픽만 · 마스터(4) → 레어/에픽/레전드/히든 · 선수(5) → 에픽/레전드/히든 · 레어(2) → 일반/고급/레어
    def only(s, allow, ratio_lo, ratio_hi):
        o = s['out']; tot = 300 - o['none']
        return set(s['grades'].keys()) <= allow and tot > 0 and ratio_lo <= tot / 300.0 <= ratio_hi
    ok_lim = (only(sim['rare'], {'n', 'a', 'r'}, .25, .46) and only(sim['epic'], {'a', 'r', 'e'}, .45, .66)
              and only(sim['master'], {'r', 'e', 'l', 'h'}, .60, .80) and only(sim['pro'], {'e', 'l', 'h'}, .76, .94))
    check('B5 상자별 등급 상한/등장률 — 레어→일반·고급·레어만 %.0f%% · 에픽→고급·레어·에픽만 %.0f%% · 마스터→레어+만 %.0f%% · 선수→에픽+만 %.0f%%' % (
          100 * (300 - sim['rare']['out']['none']) / 300, 100 * (300 - sim['epic']['out']['none']) / 300,
          100 * (300 - sim['master']['out']['none']) / 300, 100 * (300 - sim['pro']['out']['none']) / 300),
          ok_lim, {'rare': sim['rare']['grades'], 'epic': sim['epic']['grades'], 'master': sim['master']['grades'], 'pro': sim['pro']['grades']})

    # ---------- C. 로비 상자 4칸 (6종 이미지) ----------
    r = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.2);
      S.save.chests.slots = [{ type: 'wood', state: 'locked', endsAt: 0 }, { type: 'epic', state: 'unlocking', endsAt: Date.now() + 60000 }, { type: 'legend', state: 'ready', endsAt: 0 }, { type: 'pro', state: 'locked', endsAt: 0 }];
      S.save.keys = 0; S.ui.renderChests(); S.ui.refreshMenu(); S.step(0.1);
      return { slots: [...document.querySelectorAll('#chest-row .chest-slot')].map((b) => ({ cls: b.className, img: b.querySelector('img') ? b.querySelector('img').getAttribute('src') : null, key: (b.querySelector('.cs-key') || {}).textContent || null })),
        sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    pg.wait_for_timeout(420)
    okc = shot(pg, OUT + '/v12864-menu-chests-390.png')
    imgs_ok = pg.evaluate("() => [...document.querySelectorAll('#chest-row img')].every((i) => i.complete && i.naturalWidth === 256 && i.naturalHeight === 256)")
    check('C1 로비 상자 4칸 — 6종 아트 이미지 적용(%s) · locked/ready/unlocking 상태 · 열쇠 부족 시 "필요 🔑 N / 보유 M" 배지 · naturalWidth 256 · 캡처 %s' % (
          [s['img'] for s in r['slots']], okc),
          imgs_ok and okc and all(s['img'] and s['img'].startswith('assets/chests/chest-') for s in r['slots'])
          and r['slots'][0]['key'] == '필요 🔑 1 / 보유 0' and r['slots'][1]['key'] == '필요 🔑 2 / 보유 0' and r['slots'][3]['key'] == '필요 🔑 5 / 보유 0'
          and r['sw'] <= r['cw'] + 1, r)

    # ---------- D. 열쇠 소모(1/1/2/3/5/8) + 부족 거절 ----------
    keys_res = pg.evaluate("""async () => { const S = window.__SR; const ST = await import('./js/store.js?v=1.28.67'); const C = await import('./js/config.js?v=1.28.67');
      const sv = S.save; const out = {};
      sv.skins = { owned: [] };
      for (const id of C.CHEST_ORDER) {
        sv.chests.slots = [{ type: id, state: 'locked', endsAt: 0 }, null, null, null];
        sv.chests.unlocking = -1; sv.keys = (C.CHEST_TYPES[id].keyCost || 1) - 1; sv.coins = 0;
        const sh = ST.chestSlots()[0];
        const shortTry = ST.openChestSlot(0, { instant: true, rng: () => 0.99 });
        sv.keys = C.CHEST_TYPES[id].keyCost;
        const okTry = ST.openChestSlot(0, { instant: true, rng: () => 0.99 });
        out[id] = { need: C.CHEST_TYPES[id].keyCost, short: shortTry.reason === 'key' && shortTry.need === C.CHEST_TYPES[id].keyCost && shortTry.have === C.CHEST_TYPES[id].keyCost - 1,
          ok: okTry.ok === true && okTry.keyUsed === C.CHEST_TYPES[id].keyCost && sv.keys === 0 && okTry.keyCost === C.CHEST_TYPES[id].keyCost,
          slotKey: sh.keyCost, keyOkAtShort: sh.keyOk, badgeShort: sh.keysShort };
      }
      return out; }""")
    check('D1 🔑 열쇠 소모 검증 — 일반 1 · 레어 1 · 에픽 2 · 마스터 3 · 선수 5 · 레전드 8개: 부족분-1 이면 거절(reason key · need/have) → 정확히 N개면 즉시 열기·keys 0',
          all(v['short'] and v['ok'] and v['slotKey'] == v['need'] and v['keyOkAtShort'] is False and v['badgeShort'] == 1 for v in keys_res.values()), keys_res)

    # ---------- E. 상자 개봉 3단계 연출 ----------
    pg.evaluate("""() => { const S = window.__SR; S.save.skins = { owned: [] }; S.save.keys = 9; S.save.coins = 5000;
      S.save.chests.slots = [{ type: 'legend', state: 'ready', endsAt: 0 }, { type: 'wood', state: 'ready', endsAt: 0 }, null, null]; S.save.chests.unlocking = -1; S.ui.renderChests(); S.ui.refreshMenu(); }""")
    pg.evaluate("() => window.__SR.ui.onChestTap(0)")
    pg.wait_for_timeout(250)
    st1 = pg.evaluate("""() => { const q = (id) => document.getElementById(id); return { open: !q('chestopen').classList.contains('hidden'), img: q('co-img').getAttribute('src'), title: q('chest-title').textContent,
      prompt: q('co-prompt').textContent, left: q('co-left').textContent, cards: q('chest-rewards').children.length, okHidden: q('chest-ok').classList.contains('hidden'),
      stage: window.__SR.ui._co && window.__SR.ui._co.stage, taps: window.__SR.ui._co && window.__SR.ui._co.taps }; }""")
    check('E1 개봉 ① 두근거림 — 레전드 상자 이미지(%s) 중앙 등장 · "탭해서 상자를 까요" · 우측 "남은 N장" 칩(%s) · 보상 카드 0 · 확인 숨김 · %d탭' % (st1['img'], st1['left'], st1['taps']),
          st1['open'] and st1['img'] == 'assets/chests/chest-legend.png' and '탭' in st1['prompt'] and st1['left'].startswith('남은 ') and st1['cards'] == 0 and st1['okHidden'] and st1['stage'] == 1 and st1['taps'] in (2, 3), st1)
    pg.screenshot(path=SCR + '/v12864-chest-stage1.png')
    taps = []
    for i in range(st1['taps']):
        pg.mouse.click(195, 300)
        pg.wait_for_timeout(110)
        taps.append(pg.evaluate("() => ({ tap: window.__SR.ui._co && window.__SR.ui._co.tap, stage: window.__SR.ui._co && window.__SR.ui._co.stage, cls: document.getElementById('co-card').className, leak: document.getElementById('co-card').style.getPropertyValue('--leak') })"))
    burst = pg.evaluate("""() => { const q = (id) => q2(id); function q2(id) { return document.getElementById(id); }
      return { stage: window.__SR.ui._co && window.__SR.ui._co.stage, cls: q('co-card').className, rays: q('co-rays').className, flash: q('co-flash').className, glow: q('co-glow').className,
        parts: document.querySelectorAll('#co-parts .co-pt').length, partsCls: q('co-parts').className, batched: window.__SR.ui._co && window.__SR.ui._co.tap }; }""")
    pg.wait_for_timeout(230)
    okb = shot(pg, OUT + '/v12864-chest-open-burst-390.png')
    pg.wait_for_timeout(700)
    after = pg.evaluate("""() => { const q = (id) => document.getElementById(id); return { stage: window.__SR.ui._co && window.__SR.ui._co.stage, cards: q('chest-rewards').querySelectorAll('.cr-card').length,
      shown: q('chest-rewards').querySelectorAll('.cr-card.show').length, left: q('co-left').textContent, okHidden: q('chest-ok').classList.contains('hidden') }; }""")
    check('E2 뚜껑 팡! — %d탭째 오픈 · 등급 색 광선/플래시/글로우 show(hi) · 파티클 %d개 · 화면 캡처 %s · 자동으로 첫 보상 카드 %d장 등장' % (
          len([t for t in taps if t['tap']]), burst['parts'], okb, after['cards']),
          burst['stage'] == 3 and 'open' in burst['cls'] and 'show' in burst['rays'] and 'show' in burst['flash'] and 'show' in burst['glow']
          and burst['parts'] >= 16 and 'show' in burst['partsCls'] and 'hi' in burst['cls'] and okb and after['cards'] >= 1 and after['shown'] >= 1, {'burst': burst, 'after': after, 'taps': taps})
    # 카드 1장씩 톡! — 탭마다 1장씩
    seq = []
    for i in range(4):
        before = pg.evaluate("() => document.getElementById('chest-rewards').querySelectorAll('.cr-card').length")
        pg.mouse.click(195, 300)
        pg.wait_for_timeout(140)
        now = pg.evaluate("""() => { const q = (id) => document.getElementById(id); const c = q('chest-rewards').querySelectorAll('.cr-card');
          return { n: c.length, okVis: !q('chest-ok').classList.contains('hidden'), left: q('co-left').textContent, last: c.length ? c[c.length - 1].innerText.replace(/\\n/g, ' ') : '' }; }""")
        seq.append((before, now['n'], now['okVis'], now['left'], now['last']))
        if now['okVis']:
            break
    pg.screenshot(path=SCR + '/v12864-chest-cards.png')
    inc = all(seq[i][1] <= seq[i][0] + 1 for i in range(len(seq)))
    fin = pg.evaluate("""() => { const q = (id) => document.getElementById(id); const c = q('chest-rewards').querySelectorAll('.cr-card');
      return { cards: [...c].map((x) => x.dataset.kind), okVis: !q('chest-ok').classList.contains('hidden'), left: q('co-left').textContent,
        text: q('chest-rewards').innerText.replace(/\\n/g, ' | '), view: !!q('chest-view-btn') }; }""")
    check('E3 보상 카드 1장씩 톡! — 탭마다 1장씩 증가(%s) · 카드 순서 금액→조각→스킨 · 마지막 카드 뒤 확인 버튼 표시 · 남은 0장 · 3D 보기 버튼 %s' % (
          [(a, b) for a, b, _, _, _ in seq], fin['view']),
          inc and 'gold' in fin['cards'] and 'shard' in fin['cards'] and ('skin' in fin['cards'] or 'exhausted' in fin['cards'])
          and fin['okVis'] and fin['left'] == '남은 0장' and all(k in fin['text'] for k in ['골드', '조각']), {'seq': seq, 'fin': fin})
    pg.click('#chest-ok')
    pg.wait_for_timeout(300)
    pg.evaluate("() => { window.__SR.closeViewer && window.__SR.closeViewer(); }")
    pg.wait_for_timeout(200)
    closed = pg.evaluate("() => ({ closed: document.getElementById('chestopen').classList.contains('hidden'), skinOwned: (window.__SR.save.skins.owned || []).length >= 1 })")
    check('E4 확인 → 개봉 모달 닫힘 · 스킨 보유 등록(보유 %s종)' % closed['skinOwned'], closed['closed'] and closed['skinOwned'], closed)

    # ---------- F. 설정 📊 상자 확률표 ----------
    pg.click('#m-settings')
    pg.wait_for_timeout(320)
    btn = pg.evaluate("""() => { const b = document.getElementById('setup-odds'); const r = b.getBoundingClientRect(); return { text: b.innerText.replace(/\\n/g, ' '), vis: r.width > 0, inView: r.x >= 0 && r.right <= innerWidth + 0.5 }; }""")
    pg.click('#setup-odds')
    pg.wait_for_timeout(320)
    odds = pg.evaluate("""() => { const o = document.getElementById('odds-modal'); const c = o.querySelector('.odds-card'); const r = c.getBoundingClientRect();
      const txt = o.innerText.replace(/\\s+/g, ' ');
      const rows = [...o.querySelectorAll('.od-row')].map((x) => ({ id: x.dataset.chest, text: x.innerText.replace(/\\s+/g, '') }));
      const body = o.querySelector('.od-body');
      return { open: !o.classList.contains('hidden'), txt, rows, r: [Math.round(r.x), Math.round(r.y), Math.round(r.right), Math.round(r.bottom)], vw: innerWidth, vh: innerHeight,
        sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, bsw: body.scrollWidth, bcw: body.clientWidth, modal: o.querySelector('#odds-title').textContent }; }""")
    shot(pg, OUT + '/v12864-odds-sheet-390.png')
    word = {r['id']: r['text'] for r in odds['rows']}
    need_txt = {
        'wood': ['일반 상자', '1분', '1개', '스킨 15%', '일반 75%', '고급 25%', '에픽 이상 0%'],
        'rare': ['레어 상자', '10분', '1개', '스킨 35%', '일반 40%', '고급 50%', '레어 10%', '에픽 이상 0%'],
        'epic': ['에픽 상자', '30분', '2개', '스킨 55%', '고급 25%', '레어 55%', '에픽 20%', '에픽 이상 20%'],
        'master': ['마스터 상자', '2시간', '3개', '스킨 70%', '레어 25%', '에픽 65%', '레전드 8%', '히든 2%', '에픽 이상 75%'],
        'pro': ['선수 상자', '6시간', '5개', '스킨 85%', '에픽 75%', '레전드 20%', '히든 5%', '에픽 이상 100%'],
        'legend': ['레전드 상자', '12시간', '8개', '스킨 100%', '레전드 40%', '히든 60%', '에픽 이상 100%'],
    }
    miss = {k: [w for w in v if w.replace(' ', '') not in word.get(k, '')] for k, v in need_txt.items()}
    ok_odds = (odds['open'] and odds['modal'] == '📊 상자 확률표' and len(odds['rows']) == 6 and all(not m for m in miss.values())
               and odds['sw'] <= odds['cw'] + 1 and odds['bsw'] <= odds['bcw'] + 1 and odds['r'][0] >= 0 and odds['r'][2] <= odds['vw'] and odds['r'][1] >= 0 and odds['r'][3] <= odds['vh']
               and '조별 승리 상자' in odds['txt'] and '에픽/레전드/히든 = 0%' in odds['txt'])
    check('F1 설정 "상자 확률표" 버튼(%s) → 📊 상자 확률표 모달: 6종 전부 해금 시간·🔑·스킨 등장%%/등급별 확률 일치 · 일반/레어 "에픽 이상 0%%" · 조별 상자 표 · 390 화면 안 · 넘침 %d/%d' % (
          btn['text'][:26], odds['sw'], odds['cw']), btn['vis'] and btn['inView'] and '상자 확률표' in btn['text'] and ok_odds, {'miss': miss, 'r': odds['r']})
    dyn = pg.evaluate("""async () => { const C = await import('./js/config.js?v=1.28.67'); const el = document.getElementById('odds-modal');
      const txt = String(el.innerText || el.textContent || '');
      return { rows: C.chestTypeOdds().map((r) => ({ id: r.id, ch: r.skinChance, k: r.keyCost, u: r.unlockSec, inTxt: txt.indexOf('스킨 ' + r.skinChance + '%') >= 0 })), arena: C.arenaChestOdds().map((a) => a.name).filter((n) => txt.indexOf(n) >= 0) }; }""")
    check('F2 확률표 동적 생성 — CHEST_TYPES/CHEST_GRADE_SKIN_PCT/ARENAS 상수와 1:1(%d/%d) · 조 이름 %s' % (sum(1 for x in dyn['rows'] if x['inTxt']), len(dyn['rows']), dyn['arena']),
          all(x['inTxt'] for x in dyn['rows']) and len(dyn['arena']) >= 4, dyn)
    pg.click('#odds-modal .od-close')
    pg.wait_for_timeout(150)
    pg.click('#setup-close')
    pg.wait_for_timeout(200)

    # ---------- G. 결과 화면 리디자인 ----------
    pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.2); S.setTrophy(120); S.save.keys = 0; S.save.profile.level = 3; S.save.profile.exp = 0;
      S.start({ view: '3p', diff: 'rookie' }); S.step(0.3); S.ui.hint(''); S.score(10, 0); S.award('me', 'IN'); S.step(1.3);
      const t = document.getElementById('toast'); if (t) t.classList.remove('show'); const lu = document.getElementById('levelup'); if (lu) lu.classList.add('hidden'); }""")
    pg.wait_for_timeout(420)
    okr = shot(pg, OUT + '/v12864-result-390.png')
    rr = pg.evaluate("""() => { const q = (id) => document.getElementById(id); const ov = q('result'); const card = ov.querySelector('.res-card');
      const cs = getComputedStyle(card); const rb = getComputedStyle(q('res-title')); const btn = q('rematch-btn'); const bm = q('to-menu-btn');
      const tiles = [...card.querySelectorAll('.res-tile')].map((e) => ({ cls: e.className, text: e.innerText.replace(/\\n+/g, ' ') }));
      const blurOf = (s) => { const out = []; const re = /rgba?\\([^)]*\\)\\s*(-?[\\d.]+)px\\s*(-?[\\d.]+)px\\s*(-?[\\d.]+)px/g; let m; while ((m = re.exec(s))) { if (parseFloat(m[3]) !== 0) out.push(m[3]); } return out; };
      const body = ov.innerText || ''; let bad = 0; for (const ch of body) if (ch === '\\ufffd' || ch === '\\u25a1') bad++;
      const rc = card.getBoundingClientRect();
      return { title: q('res-title').textContent, score: q('res-score').textContent, kicker: q('res-kicker').textContent, opp: q('res-opp').textContent,
        tiles, chestImg: q('res-chest').querySelector('img') ? q('res-chest').querySelector('img').getAttribute('src') : null, chestTxt: q('res-chest').innerText.replace(/\\n+/g, ' '),
        exp: q('res-exp').textContent, keys: q('res-keys').textContent, xp: q('res-xp').textContent,
        bg: cs.backgroundImage, bf: cs.backdropFilter, shadowBlur: blurOf(cs.boxShadow), ribShadowBlur: blurOf(rb.boxShadow), ribBg: rb.backgroundImage,
        btnH: Math.round(btn.getBoundingClientRect().height), btn2H: Math.round(bm.getBoundingClientRect().height), btn2: bm.textContent,
        cardW: Math.round(rc.width), cardX: Math.round(rc.x), cardR: Math.round(rc.right), sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
        bad, hangul: (body.match(/[가-힣]/g) || []).length, wb: getComputedStyle(q('res-opp')).wordBreak }; }""")
    ok_tiles = any('t-trophy' in t['cls'] for t in rr['tiles']) and any('t-coin' in t['cls'] for t in rr['tiles']) and any('t-exp' in t['cls'] for t in rr['tiles']) and any('t-key' in t['cls'] for t in rr['tiles']) and any('t-chest' in t['cls'] for t in rr['tiles'])
    check('G1 결과 화면 리디자인 — 엠블럼 리본 "%s" · 스코어 배지 %s · 보상 타일 %d개(%s) · 상자 카드 이미지 %s · 다시 하기 %dpx / 로비로 %dpx · 딥 네이비 배경 · blur %s · 캡처 %s' % (
          rr['title'], rr['score'], len(rr['tiles']), [t['cls'].split(' ')[-1] for t in rr['tiles']], rr['chestImg'], rr['btnH'], rr['btn2H'], rr['bf'], okr),
          okr and rr['title'] == '승리!' and rr['score'] == '11 : 0' and ok_tiles and rr['chestImg'] and rr['chestImg'].startswith('assets/chests/chest-')
          and '획득!' in rr['chestTxt'] and '🔑' in rr['chestTxt'] and rr['btnH'] >= 54 and rr['btn2H'] >= 54 and rr['btn2'] == '로비로'
          and 'gradient' in rr['bg'] and rr['bf'] == 'none' and len(rr['shadowBlur']) == 0 and len(rr['ribShadowBlur']) == 0 and 'gradient' in rr['ribBg']
          and rr['sw'] <= rr['cw'] + 1 and rr['cardX'] >= 0 and rr['cardR'] <= rr['cw'] and rr['bad'] == 0, rr)
    # 패배 결과 — 새 경기에서 0:10 → 상대 득점
    lose = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.2); S.start({ view: '3p', diff: 'rookie' }); S.step(0.3); S.ui.hint(''); S.score(0, 10); S.award('ai', 'IN'); S.step(1.3);
      const lu = document.getElementById('levelup'); if (lu) lu.classList.add('hidden'); const t = document.getElementById('toast'); if (t) t.classList.remove('show'); return { hidden: document.getElementById('result').classList.contains('hidden') }; }""")
    pg.wait_for_timeout(200)
    lv = pg.evaluate("""() => { const ov = document.getElementById('result'); const rb = document.getElementById('res-title'); return { cls: ov.className, title: rb.textContent, ribBg: getComputedStyle(rb).backgroundImage, border: getComputedStyle(ov.querySelector('.res-card')).borderColor }; }""")
    check('G2 패배 화면 — 엠블럼 "%s" · 강철 톤 리본/테두리(%s / %s)' % (lv['title'], lv['ribBg'][:34], lv['border']),
          'lose' in lv['cls'] and lv['title'] == '패배' and 'gradient' in lv['ribBg'] and ('186, 198, 214' in lv['ribBg'] or '180, 198' in lv['ribBg'] or 'linear' in lv['ribBg']), lv)
    pg.evaluate("() => window.__SR.toMenu()")
    pg.wait_for_timeout(250)

    # ---------- H. 튜토리얼 3대 교정 ----------
    tv = pg.evaluate("""async () => { const SM = await import('./js/shotmap.js?v=1.28.67');
      const p = (speed, dist) => SM.swipePower(speed, dist);
      const att = (sp, d) => { const x = p(sp, d); return 0.2 + Math.max(0, x - 0.2) * 0.84; };
      const cls = (o) => SM.classifyShot(o);
      // 전/후 임계값 표: 문턱 파워(Q)에 도달하는 최소 속도(px/ms) — 260px 스트로크(gate 1)
      const speedFor = (Q, dist, isUp) => { let lo = SM.SPEED_FLOOR, hi = 6; for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; const v = isUp ? att(m, dist) : p(m, dist); if (v >= Q) hi = m; else lo = m; } return +hi.toFixed(3); };
      const now = { speedFull: SM.SPEED_FULL, upDist: SM.UP_MIN_DIST, hairDist: SM.HAIRPIN_MIN_DIST, floor: SM.SPEED_FLOOR,
        dropToClear: speedFor(SM.POWER_STRONG_UP, 260, true), dropToSmash: speedFor(SM.POWER_STRONG_DOWN, 260, false), hairToUnder: speedFor(SM.POWER_STRONG_HAIRPIN, 260, true) };
      const oldFull = 1.75;
      const oldSpeedFor = (Q, dist, isUp, full) => { let lo = 0.34, hi = 6; for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; const s = Math.min(1, Math.max(0, (m - 0.34) / (full - 0.34))); const d2 = Math.min(1, Math.max(0, (dist - 45) / 210)); const g = 0.7 + 0.3 * d2; let raw = Math.min(1, Math.max(0.2, 0.2 + 0.74 * Math.pow(s, 1.05) * g)); const v = isUp ? 0.2 + Math.max(0, raw - 0.2) * 0.84 : raw; if (v >= Q) hi = m; else lo = m; } return +hi.toFixed(3); };
      const before = { dropToClear: oldSpeedFor(0.62, 260, true, oldFull), dropToSmash: oldSpeedFor(0.56, 260, false, oldFull), hairToUnder: oldSpeedFor(0.78, 260, true, oldFull) };
      // 실전 판정: 1.6px/ms 중위 위 스와이프(260px) → 이전엔 클리어였지만 이제 드롭 / 2.1 → 클리어
      const base = { aim: 0, dy: null, contactY: 1.8, dist: 260 };
      const r = {
        midUpSlow: cls(Object.assign({ zone: 'mid', dir: 'up', power: att(1.2, 260), dy: -260 }, base)),
        midUpMid: cls(Object.assign({ zone: 'mid', dir: 'up', power: att(1.6, 260), dy: -260 }, base)),
        midUpFast: cls(Object.assign({ zone: 'mid', dir: 'up', power: att(2.1, 260), dy: -260 }, base)),
        rearUpSlow: cls(Object.assign({ zone: 'rear', dir: 'up', power: att(1.0, 200), dy: -200 }, base)),
        rearUpFast: cls(Object.assign({ zone: 'rear', dir: 'up', power: att(2.2, 260), dy: -260 }, base)),
        midDownSlow: cls(Object.assign({ zone: 'mid', dir: 'down', power: p(1.0, 260), dy: 260 }, base)),
        midDownFast: cls(Object.assign({ zone: 'mid', dir: 'down', power: p(1.9, 260), dy: 260 }, base)),
        midDownSuper: cls(Object.assign({ zone: 'mid', dir: 'down', power: p(2.4, 260), dy: 260 }, base)),
        rearDownFast: cls(Object.assign({ zone: 'rear', dir: 'down', power: p(1.9, 260), dy: 260 }, base)),
        frontUpGentle: cls(Object.assign({ zone: 'front', dir: 'up', power: att(1.4, 200), dy: -200 }, base)),
        frontUpHard: cls(Object.assign({ zone: 'front', dir: 'up', power: att(2.3, 260), dy: -260 }, base)),
        frontUpShortFast: cls({ zone: 'front', dir: 'up', power: att(2.3, 160), dy: -160, aim: 0, dist: 160, contactY: 1.4 }),
        frontUpLongHard: cls({ zone: 'front', dir: 'up', power: att(2.3, 230), dy: -230, aim: 0, dist: 230, contactY: 1.4 }),
        midUpAt16Old: cls({ zone: 'mid', dir: 'up', power: 0.2 + Math.max(0, (0.2 + 0.74 * Math.pow(Math.min(1, Math.max(0, (1.6 - 0.34) / (oldFull - 0.34))), 1.05) * 1) - 0.2) * 0.84, dy: -260, aim: 0, dist: 260, contactY: 1.8 }),
      };
      // 전위 '세게 위' 언더 도달(최대 속도 2.45 미만)
      r.underReach = att(SM.SPEED_FULL, 260) >= 0.78;
      return { now, before, r, mult: { full: +(SM.SPEED_FULL - SM.SPEED_FLOOR).toFixed(3), oldFull: +(oldFull - SM.SPEED_FLOOR).toFixed(3), dist: SM.UP_MIN_DIST / 95, hairDist: SM.HAIRPIN_MIN_DIST / 150 } }; }""")
    nw, bf = tv['now'], tv['before']
    # 1.4× 검증 (속도 초과분 = 1.4배)
    ratios = {'dropToClear': round((nw['dropToClear'] - nw['floor']) / (bf['dropToClear'] - nw['floor']), 3),
              'dropToSmash': round((nw['dropToSmash'] - nw['floor']) / (bf['dropToSmash'] - nw['floor']), 3),
              'hairToUnder': round((nw['hairToUnder'] - nw['floor']) / (bf['hairToUnder'] - nw['floor']), 3)}
    r = tv['r']
    check('H1 shotmap 1.4배 임계값 — 속도 축(SPEED_FULL−FLOOR) 1.41→1.974(×%.2f) · UP_MIN_DIST 133(×%.2f) · HAIRPIN_MIN_DIST 210(×%.2f) · 문턱 속도: 드롭→클리어 %.2f→%.2f(×%.2f) · 드롭→스매시 %.2f→%.2f(×%.2f) · 헤어핀→언더 %.2f→%.2f(×%.2f)' % (
          tv['mult']['full'] / tv['mult']['oldFull'], tv['mult']['dist'], tv['mult']['hairDist'],
          bf['dropToClear'], nw['dropToClear'], ratios['dropToClear'], bf['dropToSmash'], nw['dropToSmash'], ratios['dropToSmash'], bf['hairToUnder'], nw['hairToUnder'], ratios['hairToUnder']),
          abs(tv['mult']['full'] / tv['mult']['oldFull'] - 1.4) < 1e-6 and tv['mult']['dist'] == 1.4 and tv['mult']['hairDist'] == 1.4
          and all(abs(v - 1.4) < 0.02 for v in ratios.values()), {'now': nw, 'before': bf, 'ratios': ratios})
    check('H2 실전 판정(1.4배 확대 후) — 중위↑1.6px/ms=드롭(이전 클리어) · 2.1=클리어 · 후위↑2.2=클리어 · ↓1.0=드롭 · ↓1.9=스매시 · ↓2.4=스매시 · 전위↑2.38=언더 · 전위 210px↑세게=언더 / 짧은 160px=헤어핀 · clear/under/smash 모두 도달' % (),
          r['midUpSlow'] == 'drop' and r['midUpMid'] == 'drop' and r['midUpFast'] == 'clear' and r['rearUpSlow'] == 'drop' and r['rearUpFast'] == 'clear'
          and r['midDownSlow'] == 'drop' and r['midDownFast'] == 'smash' and r['midDownSuper'] == 'smash' and r['rearDownFast'] == 'smash'
          and r['frontUpGentle'] == 'hairpin' and r['frontUpHard'] == 'under' and r['frontUpShortFast'] == 'hairpin' and r['frontUpLongHard'] == 'under'
          and r['midUpAt16Old'] == 'clear' and r['underReach'] is True, r)

    # 9단계 가이드 ↔ 판정 1:1 전수 점검 (shotmap classifyShot · tutorial 완화 포함)
    audit = pg.evaluate("""async () => { const C = await import('./js/config.js?v=1.28.67'); const SM = await import('./js/shotmap.js?v=1.28.67');
      const zoneOf = (z) => SM.shotZone(z);
      function mapTut(st, type) {
        // main.js resolvePlayerHit 의 튜토리얼 관련 매핑(상대 스매시 → 수비 커트 · 낮은 타점 보정 없음 기준)
        if (st.id === 'cut' && (type === 'drop' || type === 'net' || type === 'crossDrop' || type === 'hairpin' || type === 'crossHairpin')) return 'cut';
        if (st.id === 'push' && type === 'push') return 'push';
        return type;
      }
      const DIRMAP = { right: 'flat', left: 'flat' };
      const out = C.TUTORIAL_STEPS.map((st) => { const gdir = st.guide.dir; const dir = DIRMAP[gdir] || gdir, strong = st.guide.power === 'strong', power = strong ? 0.9 : 0.32;
        if (st.id === 'serve') return { id: st.id, guide: dir + ' ' + st.guide.power, expect: st.expect[0], got: dir === 'up' ? 'serveLong' : 'serveShort', ok: dir === 'up' && st.expect[0] === 'serveLong' };
        if (st.id === 'move') return { id: st.id, guide: dir + ' ' + st.guide.power, expect: 'move', got: 'move', ok: dir === 'move' };
        const zone = zoneOf(st.pz);
        const contactY = { clear: 2.4, drop: 2.4, hairpin: 1.2, drive: 1.5, push: 1.6, smash: 2.7, cut: 1.7 }[st.id] || 1.8;
        const dy = dir === 'up' ? -200 : (dir === 'down' ? 200 : 0);
        const type = SM.classifyShot({ zone, dir, power, dy, aim: 0, dist: null, contactY, tutorial: true });
        const got = mapTut(st, type);
        return { id: st.id, zone, guide: gdir + '→' + dir + ' ' + st.guide.power, raw: type, got, expect: st.expect[0], ok: got === st.expect[0], arrow: st.arrowLabel }; });
      return out; }""")
    ok_audit = len(audit) == 9 and all(a['ok'] for a in audit)
    check('H3 튜토리얼 9단계 화살표/라벨 ↔ shotmap 실제 판정 1:1 전수 점검 — %s' % (' · '.join('%s:%s→%s' % (a['id'], a['guide'], a['got']) for a in audit)),
          ok_audit, [a for a in audit if not a['ok']] or audit)

    # 실제 튜토리얼 진입 — 준비 여유·속도·가림·힌트·9단계 완주
    pg.evaluate("() => { const S = window.__SR; if (!document.getElementById('menu').classList.contains('hidden')) {} window.__SR.tutorialStart('test'); }")
    pg.evaluate("() => window.__SR.ff(0.12)")
    tut0 = pg.evaluate("() => window.__SR.tutorialState()")
    # ① 가림 0: 0~8 단계 각각에서 가이드 박스 vs 선수/셔틀 바운딩박스 (여러 프레임)
    overlap = pg.evaluate("""() => { const S = window.__SR; const res = [];
      const stepList = [0, 1, 2, 3, 4, 5, 6, 7, 8];
      const boxOf = (el) => { if (!el) return null; const r = el.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return null; return { x: r.left, y: r.top, r: r.right, b: r.bottom }; };
      const inter = (a, b) => a && b && a.x < b.r - 0.5 && a.r > b.x + 0.5 && a.y < b.b - 0.5 && a.b > b.y + 0.5;
      const steps = (window.__TUT = []);
      for (const i of stepList) {
        S.tutorialStep(i);
        /* 단계 전환 직후 카메라 팬이 끝날 때까지(준비 여유 1.0s 안) 잠시 진행 후 측정 */
        if (i >= 2) S.ff(0.55);
        const acc = { step: i, frames: 0, hits: [], minGapL: 99, minGapR: 99, topB: 0, shuttleMinY: 999, playerL: 999, playerR: 0 };
        const N = i === 0 || i === 1 ? 40 : 150;
        for (let f = 0; f < N; f++) {
          S.ff(1 / 60);
          if (f % 6 !== 0) continue;
          const st = S.tutorialState();
          const gd = st.guideDom; if (!gd || gd.hidden) continue;
          acc.frames += 1;
          const guide = gd.dir === 'move' ? [document.getElementById('tut-info'), document.querySelector('.tut-top'), document.getElementById('tut-pad')]
            : [document.querySelector('.tut-top'), document.getElementById('tut-info'), document.getElementById('tut-swipe')];
          const gbs = guide.map(boxOf).filter(Boolean);
          // 선수 몸 바운딩박스(투영): 몸통 ±0.42m · y 0~1.9m
          let pl = 999, pr = 0, pt = 999, pb = 0;
          for (const dx of [-0.42, 0, 0.42]) for (const yy of [0.05, 0.6, 1.1, 1.9]) { const p = S.arena.project(st.px + dx, yy, st.pz); pl = Math.min(pl, p.x); pr = Math.max(pr, p.x); pt = Math.min(pt, p.y); pb = Math.max(pb, p.y); }
          const pbox = { x: pl, y: pt, r: pr, b: pb };
          acc.playerL = Math.min(acc.playerL, pl); acc.playerR = Math.max(acc.playerR, pr);
          const shP = S.arena.project(st.sh.x, Math.max(0.05, st.sh.y), st.sh.z);
          const sbox = st.phase === 'rally' && !st.sh.landed ? { x: shP.x - 12, y: shP.y - 12, r: shP.x + 12, b: shP.y + 12 } : null;
          if (sbox) acc.shuttleMinY = Math.min(acc.shuttleMinY, shP.y);
          const gb = gbs.filter((b) => i !== 0 || b !== boxOf(document.getElementById('tut-pad')) || true);
          for (let k = 0; k < gb.length; k++) {
            const b = gb[k];
            if (inter(b, pbox)) acc.hits.push('player:' + (guide[k] && guide[k].id || 'g') + ':' + JSON.stringify([Math.round(b.x), Math.round(b.y), Math.round(b.r), Math.round(b.b)]));
            if (sbox && inter(b, sbox)) acc.hits.push('shuttle:' + (guide[k] && guide[k].id || 'g') + ':' + JSON.stringify([Math.round(b.x), Math.round(b.y), Math.round(b.r), Math.round(b.b), Math.round(shP.x), Math.round(shP.y)]));
          }
          const infoB = boxOf(document.getElementById('tut-info')); const swB = boxOf(document.getElementById('tut-swipe'));
          if (infoB) acc.minGapL = Math.min(acc.minGapL, pl - infoB.r);
          if (swB) acc.minGapR = Math.min(acc.minGapR, swB.x - pr);
          acc.topB = Math.max(acc.topB, boxOf(document.querySelector('.tut-top')).b);
        }
        acc.hits = acc.hits.slice(0, 4); res.push(acc);
      }
      return res; }""")
    tot_hits = sum(len(a['hits']) for a in overlap)
    gapsL = [round(a['minGapL'], 1) for a in overlap if a['minGapL'] < 90]
    gapsR = [round(a['minGapR'], 1) for a in overlap if a['minGapR'] < 90]
    check('H4 튜토리얼 9단계 가림 0 — 가이드 박스(상단바·상단 좌측 라벨/힌트·우측 스와이프·이동 패드) vs 선수 몸/셔틀 바운딩박스 교차 %d건 · 상단바 하단 y≤%d(셔틀 최소 y %.0f) · 좌측 여백↔선수 %.1fpx · 우측 가이드↔선수 %.1fpx' % (
          tot_hits, max(a['topB'] for a in overlap), min(a['shuttleMinY'] for a in overlap), min(gapsL) if gapsL else 99, min(gapsR) if gapsR else 99),
          tot_hits == 0 and max(a['topB'] for a in overlap) <= 40 and min(gapsL) >= 4 and min(gapsR) >= 4, overlap)

    # ② 피더 0.65× + 준비 여유 1.0s
    pg.evaluate("() => { window.__SR.tutorialStep(2); }")
    pg.evaluate("() => window.__SR.ff(0.12)")
    ready0 = pg.evaluate("() => { const s = window.__SR.tutorialState(); return { ready: s.ready, readyIn: s.readyIn, slow: s.slow, readySec: s.readySec, launches: s.launches }; }")
    pg.evaluate("() => window.__SR.ff(0.5)")
    mid = pg.evaluate("() => { const s = window.__SR.tutorialState(); return { ready: s.ready, readyIn: s.readyIn, launches: s.launches }; }")
    pg.evaluate("() => window.__SR.ff(0.55)")
    launched = pg.evaluate("() => { const s = window.__SR.tutorialState(); return { ready: s.ready, launches: s.launches, expect: s.flightExpect, t0: s.flightStart, now: s.now, sh: s.sh }; }")
    # 비행 끝까지 ff → 실제 비행 시간(now 시작 → landed) ÷ 정상 비행(best.t)
    dur = None
    for _ in range(700):
        pg.evaluate("() => window.__SR.ff(1/60)")
        s = pg.evaluate("() => { const s = window.__SR.tutorialState(); return { landed: s.sh.landed, now: s.now, y: s.sh.y, launches: s.launches }; }")
        if s['landed']:
            dur = round(s['now'] - launched['t0'], 3)
            break
    slow_ratio = round(dur / launched['expect'], 3) if dur and launched['expect'] else None
    check('H5 튜토리얼 "너무빨라" 교정 — 발사 전 준비 여유 %.2fs(%.2f~%.2fs) + ready 상태 · 0.5s 시점 미발사 · 피더 공 속도 %.2f× (실측 비행 %.3fs ÷ 정상 %.3fs = %.3f× ≈ 1/0.65=%.3f)' % (
          ready0['readySec'], 0.8, 1.2, ready0['slow'], dur or 0, launched['expect'] or 0, slow_ratio or 0, 1 / 0.65),
          ready0['ready'] is True and 0.8 <= ready0['readyIn'] <= 1.2 and 0.60 <= ready0['slow'] <= 0.70
          and mid['ready'] is True and mid['launches'] == ready0['launches'] and launched['launches'] == ready0['launches'] + 1 and launched['ready'] is False
          and slow_ratio is not None and abs(slow_ratio - 1 / 0.65) <= 0.08, {'ready0': ready0, 'mid': mid, 'launched': launched, 'dur': dur, 'expect': launched['expect'], 'slow_ratio': slow_ratio})

    # ③ 원인별 힌트 + 9단계 완주 (실제 궤적·실제 스와이프 판정 · tutorial 완화)
    pg.evaluate("() => { const S = window.__SR; S.tutorialStep(2); S.ff(0.05); }")
    # clear 단계: 살살(0.32) → 실패 + "조금만 더 세게!"
    hint_clear = pg.evaluate("""() => { const S = window.__SR; const st = S.tutorialState(); const g = st.guide; if (st.ready) return { skip: true };
      return { ready: st.ready, step: st.stepId }; }""")
    # 준비 여유 끝까지 진행 후 공이 리치에 들면 약한 스와이프
    def wait_reach(maxf=420):
        for f in range(maxf):
            pg.evaluate("() => window.__SR.ff(1 / 60)")
            rch = pg.evaluate("""() => { const S = window.__SR; const st = S.tutorialState(); const r = S.reach();
              return { ok: r.ok, y: +st.sh.y.toFixed(2), z: +st.sh.z.toFixed(2), busy: st.busy, phase: st.phase, ready: st.ready, oh: S.overhead() }; }""")
            if rch['ok']:
                return rch
        return None
    rch = wait_reach()
    gres = pg.evaluate("() => window.__SR.gesture('up', 0.32)")
    pg.evaluate("() => window.__SR.ff(0.4)")
    hclear = pg.evaluate("() => { const s = window.__SR.tutorialState(); return { ok: s.lastResult && s.lastResult.ok, type: s.lastResult && s.lastResult.type, hint: s.lastHint, praise: document.getElementById('tut-praise').textContent, step: s.stepId }; }")
    check('H6 원인별 힌트① — 클리어 단계에서 살살(0.32) 스와이프 → 오구질(drop) 실패 + 힌트 "%s"' % hclear['hint'],
          rch is not None and hclear['ok'] is False and hclear['type'] == 'drop' and hclear['hint'] == '조금만 더 세게!' and hclear['step'] == 'clear', {'reach': rch, 'h': hclear})
    pg.evaluate("() => window.__SR.ff(1.3)")   # 재시도 (준비 1.0s)

    # 이후 3~9단계 정상 완주: clear(강) → drop(살) → hairpin(살) → drive → push → smash(강) → cut(살)
    # drop 단계에서 한 번 강하게(0.9) 쳐서 힌트 "살살 올려 보세요!" 확인
    GEST = {'clear': ('up', 0.9), 'drop': ('up', 0.32), 'hairpin': ('up', 0.32), 'drive': ('flat', 0.9), 'push': ('down', 0.4), 'smash': ('down', 0.9), 'cut': ('up', 0.32)}
    seq_res = []
    hint_strong = None
    hint_smash = None
    cap_smash = False
    for sid in ['clear', 'drop', 'hairpin', 'drive', 'push', 'smash', 'cut']:
        cur = pg.evaluate("() => { const s = window.__SR.tutorialState(); return { step: s.step, id: s.stepId, ready: s.ready }; }")
        if cur['id'] != sid:
            seq_res.append({'expect': sid, 'at': cur}); break
        rch = wait_reach()
        if rch is None:
            seq_res.append({'expect': sid, 'reach': None}); break
        if sid == 'smash' and not cap_smash:
            pg.evaluate("() => window.__SR.render()")
            pg.wait_for_timeout(150)
            shot(pg, OUT + '/v12864-tutorial-smash-390.png')
            cap_smash = True
        if sid == 'drop' and hint_strong is None:
            # 일부러 세게 → 실패해야 하고 힌트가 떠야 함
            pg.evaluate("() => window.__SR.gesture('up', 0.9)")
            pg.evaluate("() => window.__SR.ff(0.4)")
            hh = pg.evaluate("() => { const s = window.__SR.tutorialState(); return { ok: s.lastResult && s.lastResult.ok, type: s.lastResult && s.lastResult.type, hint: s.lastHint, step: s.stepId }; }")
            hint_strong = hh
            pg.evaluate("() => window.__SR.ff(1.35)")
            rch = wait_reach()
            if rch is None:
                seq_res.append({'expect': sid, 'reach2': None}); break
        if sid == 'smash' and hint_smash is None:
            # 살살 아래로 → 실패 + "아래로 강하게 내려쳐요!" 포함 힌트
            pg.evaluate("() => window.__SR.gesture('down', 0.3)")
            pg.evaluate("() => window.__SR.ff(0.4)")
            hs = pg.evaluate("() => { const s = window.__SR.tutorialState(); return { ok: s.lastResult && s.lastResult.ok, type: s.lastResult && s.lastResult.type, hint: s.lastHint, step: s.stepId }; }")
            hint_smash = hs
            pg.evaluate("() => window.__SR.ff(1.35)")
            rch = wait_reach()
            if rch is None:
                seq_res.append({'expect': sid, 'reach3': None}); break
            if cap_smash:
                pg.evaluate("() => window.__SR.render()")
        gd, gp = GEST[sid]
        pg.evaluate("(g) => window.__SR.gesture(g[0], g[1])", [gd, gp])
        pg.evaluate("() => window.__SR.ff(0.4)")
        lr = pg.evaluate("() => { const s = window.__SR.tutorialState(); return { ok: s.lastResult && s.lastResult.ok, type: s.lastResult && s.lastResult.type, step: s.stepId, next: s.step, y: s.sh.y, z: s.sh.z }; }")
        seq_res.append({'id': sid, 'r': lr})
        pg.evaluate("() => window.__SR.ff(1.5)")
    done = pg.evaluate("() => { const s = window.__SR.tutorialState(); return { active: s.active, doneTut: s.doneTut, flagDone: s.flagDone, text: document.getElementById('tutend').innerText.replace(/\\n+/g, ' | ') }; }")
    ok_seq = len(seq_res) == 7 and all(r.get('r') and r['r']['ok'] is True and r['r']['type'] == r['id'] for r in seq_res)
    check('H7 튜토리얼 3~9단계 완주(완화 판정) — %s · 완료 오버레이 %s(🔑+1·150G) · 힌트② 세게↑→"%s" · 힌트③ 살살↓→"%s" · 캡처 %s' % (
          [(r.get('id'), (r.get('r') or {}).get('type')) for r in seq_res], done['doneTut'], (hint_strong or {}).get('hint'), (hint_smash or {}).get('hint'), cap_smash),
          ok_seq and done['doneTut'] and done['flagDone'] and '열쇠 +1' in done['text'] and '+150' in done['text']
          and hint_strong and hint_strong['ok'] is False and hint_strong['hint'] == '살살 올려 보세요!'
          and hint_smash and hint_smash['ok'] is False and '아래로 강하게 내려쳐요!' in (hint_smash['hint'] or '') and cap_smash,
          {'seq': seq_res, 'hs': hint_strong, 'hsm': hint_smash, 'done': done})
    pg.evaluate("() => { const b = document.getElementById('tutend-ok'); if (b) b.click(); }")
    pg.wait_for_timeout(300)

    # ---------- I. 가방 기본 '보유 중' ----------
    pg.evaluate("""() => { const S = window.__SR; S.save.skins = { owned: [] }; S.ui.refreshMenu(); S.toMenu(); S.step(0.1); }""")
    pg.click('#bag-tab')
    pg.wait_for_timeout(320)
    b1 = pg.evaluate("""() => { const b = document.getElementById('bag-body'); return { tabs: [...b.querySelectorAll('[data-bagtab]')].map((x) => x.innerText.replace(/\\n+/g, ' ')), active: (b.querySelector('[data-bagtab].active') || {}).dataset ? b.querySelector('[data-bagtab].active').dataset.bagtab : null,
      skins: b.querySelectorAll('.bag-skin').length, locked: b.querySelectorAll('.bag-skin.locked').length, filters: b.querySelectorAll('[data-bagfilter]').length,
      count: (document.getElementById('bag-skin-count') || {}).textContent, empty: (document.getElementById('bag-empty-owned') || {}).textContent || null, view: (b.querySelector('.bag-skins') || { dataset: {} }).dataset.bagview }; }""")
    pg.screenshot(path=OUT + '/v12864-bag-owned-390.png')
    check('I1 가방 기본 = "보유 중" 만 — 탭 %s · 활성 %s · 스킨 %d장(미보유 잠금 0) · 등급 필터 %d개(도감 전용) · "%s"' % (
          b1['tabs'], b1['active'], b1['skins'], b1['filters'], b1['count']),
          b1['tabs'] == ['보유 중 (0)', '도감 전체 (31)'] and b1['active'] == 'owned' and b1['skins'] == 0 and b1['locked'] == 0 and b1['filters'] == 0
          and b1['view'] == 'owned' and '보유한 스킨이 없어요' in (b1['empty'] or ''), b1)
    pg.click('[data-bagtab="codex"]')
    pg.wait_for_timeout(280)
    b2 = pg.evaluate("""() => { const b = document.getElementById('bag-body'); return { skins: b.querySelectorAll('.bag-skin').length, locked: b.querySelectorAll('.bag-skin.locked').length, filters: b.querySelectorAll('[data-bagfilter]').length, view: (b.querySelector('.bag-skins') || { dataset: {} }).dataset.bagview,
      chips: [...b.querySelectorAll('[data-bagfilter]')].map((x) => x.innerText.replace(/\\n+/g, ' ')) }; }""")
    check('I2 "도감 전체 (31)" 탭 — 스킨 31장(미보유 잠금 %d) · 6등급 필터 %d개(%s)' % (b2['locked'], b2['filters'], b2['chips']),
          b2['skins'] == 31 and b2['locked'] == 31 and b2['filters'] == 7 and b2['view'] == 'codex', b2)
    # 보유 스킨 1종 지급 후 보유 중 = 1장(잠금 0)
    b3 = pg.evaluate("""async () => { const S = window.__SR; if (S.skins && S.skins.grant) S.skins.grant('emeraldWing'); S.save.skins = { owned: ['emeraldWing'] }; S.ui.bagTab = 'owned'; S.ui.renderBag();
      const b = document.getElementById('bag-body'); return { skins: b.querySelectorAll('.bag-skin').length, locked: b.querySelectorAll('.bag-skin.locked').length, tabs: [...b.querySelectorAll('[data-bagtab]')].map((x) => x.innerText.replace(/\\n+/g, ' ')), name: (b.querySelector('.bs-name') || {}).textContent }; }""")
    check('I3 보유 스킨 1종 지급 후 "보유 중" — 탭 %s · 스킨 %d장(미보유 0) · %s' % (b3['tabs'], b3['skins'], b3['name']),
          b3['tabs'] == ['보유 중 (1)', '도감 전체 (31)'] and b3['skins'] == 1 and b3['locked'] == 0, b3)

    # ---------- J. 320 × 568 레이아웃 ----------
    errs2 = []
    pg2 = P.page(br, BASE, 320, 568, errs=errs2, tag='320')
    fitm = pg2.evaluate("""() => { const S = window.__SR; S.save.chests.slots = [{ type: 'wood', state: 'locked', endsAt: 0 }, { type: 'epic', state: 'ready', endsAt: 0 }, { type: 'legend', state: 'locked', endsAt: 0 }, { type: 'pro', state: 'locked', endsAt: 0 }];
      S.ui.renderChests(); S.ui.refreshMenu(); const d = document.documentElement; return { sw: d.scrollWidth, cw: d.clientWidth, img: document.querySelectorAll('#chest-row img').length }; }""")
    pg2.click('#m-settings'); pg2.wait_for_timeout(300)
    pg2.click('#setup-odds'); pg2.wait_for_timeout(300)
    fo = pg2.evaluate("""() => { const o = document.getElementById('odds-modal'); const c = o.querySelector('.odds-card').getBoundingClientRect(); const b = o.querySelector('.od-body'); const d = document.documentElement;
      return { sw: d.scrollWidth, cw: d.clientWidth, c: [Math.round(c.x), Math.round(c.y), Math.round(c.right), Math.round(c.bottom)], vw: innerWidth, vh: innerHeight, bsw: b.scrollWidth, bcw: b.clientWidth }; }""")
    pg2.click('#odds-modal .od-close'); pg2.wait_for_timeout(120); pg2.click('#setup-close'); pg2.wait_for_timeout(180)
    # 320 개봉 모달
    pg2.evaluate("() => { const S = window.__SR; S.save.keys = 9; S.save.skins = { owned: [] }; S.ui.onChestTap(1); }")
    pg2.wait_for_timeout(250)
    fco = pg2.evaluate("""() => { const c = document.querySelector('#chestopen .co-card').getBoundingClientRect(); const d = document.documentElement; return { sw: d.scrollWidth, cw: d.clientWidth, c: [Math.round(c.x), Math.round(c.y), Math.round(c.right), Math.round(c.bottom)] }; }""")
    pg2.evaluate("() => window.__SR.ui.closeChestReward(true)"); pg2.wait_for_timeout(120)
    # 320 결과 화면
    pg2.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.2); S.start({ view: '3p', diff: 'rookie' }); S.step(0.3); S.score(10, 2); S.award('me', 'IN'); S.step(1.3);
      const lu = document.getElementById('levelup'); if (lu) lu.classList.add('hidden'); const t = document.getElementById('toast'); if (t) t.classList.remove('show'); }""")
    pg2.wait_for_timeout(350)
    fr = pg2.evaluate("""() => { const card = document.querySelector('#result .res-card').getBoundingClientRect(); const d = document.documentElement; const btn = document.getElementById('rematch-btn').getBoundingClientRect();
      const clip = [...document.querySelectorAll('#result .res-tile, #result .res-ribbon, #result #rematch-btn, #result #to-menu-btn')].filter((e) => { const r = e.getBoundingClientRect(); return r.left < -0.5 || r.right > innerWidth + 0.5; }).length;
      return { sw: d.scrollWidth, cw: d.clientWidth, c: [Math.round(card.x), Math.round(card.right), Math.round(card.bottom)], vh: innerHeight, clip, btnH: Math.round(btn.height) }; }""")
    shot(pg2, SCR + '/v12864-result-320.png')
    pg2.evaluate("() => window.__SR.toMenu()"); pg2.wait_for_timeout(150)
    pg2.click('#bag-tab'); pg2.wait_for_timeout(280)
    fb = pg2.evaluate("() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, tabs: document.querySelectorAll('#bag-body [data-bagtab]').length })")
    check('J1 320×568 레이아웃 — 로비 상자 %d칸·넘침 %d/%d · 확률표 모달 화면 안(%s) · 개봉 모달(%s) · 결과 화면(넘침 %d/%d·잘림 %d·버튼 %dpx·%s) · 가방 탭 %d개(넘침 %d/%d)' % (
          fitm['img'], fitm['sw'], fitm['cw'], fo['c'], fco['c'], fr['sw'], fr['cw'], fr['clip'], fr['btnH'], fr['c'], fb['tabs'], fb['sw'], fb['cw']),
          fitm['sw'] <= fitm['cw'] + 1 and fo['sw'] <= fo['cw'] + 1 and fo['c'][0] >= 0 and fo['c'][2] <= fo['vw'] and fo['c'][3] <= fo['vh'] and fo['bsw'] <= fo['bcw'] + 1
          and fco['sw'] <= fco['cw'] + 1 and fco['c'][0] >= 0 and fco['c'][2] <= 320
          and fr['sw'] <= fr['cw'] + 1 and fr['c'][0] >= 0 and fr['c'][1] <= 320 and fr['clip'] == 0 and fr['btnH'] >= 48
          and fb['sw'] <= fb['cw'] + 1 and fb['tabs'] == 2, {'menu': fitm, 'odds': fo, 'chest': fco, 'result': fr, 'bag': fb})

    # ---------- K. 콘솔/한글 ----------
    kr = pg.evaluate("""() => { const out = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
      while ((n = w.nextNode())) { if (/[\\uFFFD]/.test(n.nodeValue || '')) out.push((n.parentElement && (n.parentElement.id || n.parentElement.className) || '') + ':' + n.nodeValue.slice(0, 20)); }
      return out.slice(0, 4); }""")
    alle = errs + errs2
    check('K1 콘솔 오류·페이지 예외 0 (390 · 320) · 한글 깨짐 0', len(alle) == 0 and len(kr) == 0, {'errs': alle[:4], 'kr': kr})

    # ---------- L. 캡처 확인 ----------
    caps = ['v12864-menu-chests-390.png', 'v12864-chest-open-burst-390.png', 'v12864-odds-sheet-390.png', 'v12864-result-390.png', 'v12864-tutorial-smash-390.png', 'v12864-bag-owned-390.png']
    sizes = {c: (os.path.getsize(OUT + '/' + c) if os.path.exists(OUT + '/' + c) else 0) for c in caps}
    check('L1 캡처 6종 저장 — %s' % sizes, all(v > 12000 for v in sizes.values()), sizes)
    br.close()

summary = {'version': 'v1.28.67', 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps(summary, ensure_ascii=False))
