# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.69 검증 — 🎒 가방 장비함(로드아웃) 탭형 전면 리디자인

  A. 정적 — 버전 1.28.69 통일 · v1.28.69 소스/CSS 마커 · 구 브랜드/관리자 평문 0
  B. 상단 '내 장착 세트' 쇼케이스 — 라켓 썸네일(다크 스튜디오) · 이름/등급/파워/패시브 1줄 ·
     LV.N 배지 + 경험치 게이지 바(cur / need EXP, Lv.100 MAX — LEVEL.expFor 실값 연동) · 슬롯 3칸 · 빠른 액션 2개
  C. 하단 4탭(라켓/스킬/코트·의상/내 거트) — 한 줄 균등 4칸 · 전환 시 해당 패널만 노출(다른 탭 내용 숨김)
  D. 장착 슬롯 칩 탭 → 스킬/코트/캐릭터(코트·의상) 탭 즉시 이동
  E. 스킬 탭 — 현재 장착 스킬 카드 + 4종 카드 · 해금 레벨/조각 진행 바 · 인라인 해금/장착 · #skills 연결
  F. 코트·의상 탭 — 캐릭터 남/여 · 코트 3종 3상태 · 🔑 10 해금 모달 · D조 유니폼 안내
  G. 내 거트 탭 — D-day 카드 입력·저장(localStorage)·D-day 배지
  H. 라켓 → 3D 뷰어 → 닫기 후 현재 탭·필터·스크롤 유지 · 코트 탭에서 3D 보기 → 닫기 → 코트 탭 유지
  I. 320×568 — 가로 넘침 0 · 4탭 한 줄 · LV/EXP 배지·바·수치 잘림 0 · 각 탭 넘침 0 · Lv.100 MAX
  J. 콘솔 오류 0 · 한글 깨짐 0
  K. 캡처 5종 저장(v12869-bag-racket/skill/court/gut-390.png · v12869-bag-320.png)

  python3 test/verify-v12869.py            # 로컬
  python3 test/verify-v12869.py --live     # 라이브 (?nocache=12869)
"""
import argparse
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch69'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
args = AP.parse_args()

PORT = 9390
VER = '1.28.69'
TAG = 'v12869-live' if args.live else 'v12869'
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12869&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12869' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True)[:620] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path):
    sep = '?' if '?' not in path else '&'
    url = ORIGIN + path + (sep + ('nocache=12869' if args.live else 'nc=12869') if ('nc=' not in path and 'nocache=' not in path) else '')
    r = urllib.request.urlopen(url, timeout=30)
    return r.status, r.read().decode('utf-8', 'replace')


def shot(pg, path):
    try:
        pg.screenshot(path=path)
        return os.path.exists(path) and os.path.getsize(path) > 5000
    except Exception as ex:
        print('shot err', ex)
        return False


# ================= A. 정적 =================
FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'css/style.css', 'js/config.js', 'js/store.js',
         'js/ui.js', 'js/main.js', 'js/viewer.js', 'js/progress.js']
texts = {}
for f in FILES:
    st, t = get(f)
    texts[f] = t
    if st != 200:
        check('A0 파일 응답 ' + f, False, {'http': st})
html, sw, css, cfg, stc, uij, mn, vw, prg = (texts['index.html'], texts['sw.js'], texts['css/style.css'], texts['js/config.js'],
                                            texts['js/store.js'], texts['js/ui.js'], texts['js/main.js'], texts['js/viewer.js'], texts['js/progress.js'])

check('A1 버전 v%s 통일 — index ?v=/footer · package.json · sw.js VERSION · privacy.html · js import 쿼리' % VER,
      ('v' + VER) in html and ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html
      and ('"version": "%s"' % VER) in texts['package.json'] and ("VERSION = '%s'" % VER) in sw
      and ('v' + VER) in texts['privacy.html'] and ('./store.js?v=' + VER) in uij and ('./viewer.js?v=' + VER) in mn
      and ('./config.js?v=' + VER) in mn and ('./config.js?v=' + VER) in uij and ('1.28.68' not in html) and ('1.28.68' not in uij),
      {'ver': html.count(VER), 'old': html.count('1.28.68')})

mk = {
    'set_html': ('_bagSetHtml(' in uij and '_bagTabsHtml(' in uij and '_bagSkillPanel()' in uij and '_bagCourtPanel(' in uij
                 and 'class="bag-set"' in uij and 'id="bag-rk"' in uij and 'id="bag-xp"' in uij and 'id="bag-lv"' in uij
                 and 'id="bag-xp-fill"' in uij and 'data-lv="' in uij and "ex.max ? 'MAX'" in uij and 'expInfo()' in uij
                 and 'data-bagjump="skill"' in uij and 'data-bagjump="court"' in uij and 'data-bagjump="gender"' in uij
                 and '🔍 3D 보기' in uij and '🧪 라켓 랩' in uij and "data-bag=\"view-cur\"" in uij and "data-bag=\"shop\"" in uij),
    'tabs': ('this.bagMainTab = \'racket\';' in uij and "data-bagmain=\"' + t[0] + '\"" in uij
             and "['racket', 'skill', 'court', 'gut']" in uij and 'renderBag({ resetScroll: true })' in uij
             and 'data-bagskill="up"' in uij and 'data-bagskill="eq"' in uij and 'upgradeSkill(id)' in uij and 'equipSkill(id)' in uij
             and 'this._bagFocusSkins = false;' in uij),
    'keep': ('html += this._gutCardHtml();' in uij and ('id="bag-gut"' not in html)
             and 'bs-bonus' in uij and 'bs-stat' in uij and 'bs-pass' in uij and 'skinBonusLines(sk.id)' in uij
             and 'data-bagtab="owned"' in uij and 'data-bagtab="codex"' in uij and 'data-bagaux' in uij
             and 'data-bagfilter' in uij and 'gut-badge' in uij and 'courtsmash.gut.v1' in uij
             and 'data-court="' in uij and 'bag-courts3' in uij),
    'index': ('id="bag-buykey"' in html and 'id="bag-body"' in html and 'id="bag-coins"' in html and 'id="bag-keys"' in html),
    'css': ('.bag-main-tabs { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr));' in css
            and '.bag-set {' in css and '.bset-xp {' in css and '.bset-lv {' in css and '.bset-xpbar i' in css
            and '.bset-slots { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));' in css
            and '.bset-slot {' in css and '.bag-outfits.bag-courts3' in css and '.bsk-row {' in css and '.bag-eqskill {' in css
            and 'border: 2px solid' in css and 'box-shadow: 0 3px 0' in css),
}
check('A2 v1.28.69 마커 — 장착 세트 쇼케이스(LV·EXP·슬롯3·액션2) · 4탭(repeat 4) · 인라인 스킬/코트/D-day 보존 · 헤더 열쇠 사기 · 딥 에메랄드 2px 하드 베벨 CSS',
      all(mk.values()), {k: v for k, v in mk.items() if not v})
OLD_BRAND = ['SHUTTLE RALLY', 'SMASH RALLY', 'SHUTTLE LEAGUE']
hits = [f + ':' + pat for f in ('js/config.js', 'js/ui.js', 'js/main.js') for pat in OLD_BRAND if pat in texts[f]]
adm_plain = ('CS-ADMIN-8842' in html) or ('CS-ADMIN-8842' in uij) or ('cs-admin-8842' in mn.lower())
check('A3 구 브랜드 0 · 관리자 평문 코드 0(해시만) · 콘솔 수집(__SR_ERR)', len(hits) == 0 and not adm_plain and '__SR_ERR' in html, {'hits': hits})
check('A5 관리자 인증 마커 — ADMIN_AUTH.hash + hashBare(해시 2종만) · 순수 JS _sha256Hex 폴백 · 정규화 정규식(공백·하이픈·긴 대시·언더바) · crypto.subtle.digest 유지 · 평문 0',
      "hash: '05123483e9163c062cc6f7acb664bb1ade4ae0d16af6c7fa8a45ebd93a09fd0b'" in cfg
      and "hashBare: '76cc85dbdfe707b44f9d2eb91828fff42712843b50d7f3ee3367733ce80ad468'" in cfg
      and '_sha256Hex(str)' in uij and '_adminSha256(str)' in uij and 'crypto.subtle.digest' in uij and 'SHA-256' in uij
      and 'ADMIN_AUTH.hashBare' in uij and 'trim().toUpperCase()' in uij
      and "raw.replace(/[\\s\\u2010-\\u2015\\u2212_-]+/g, '')" in uij and 'adminLogin' in uij
      and not adm_plain, {'hashBare': 'hashBare' in cfg})

# ================= 브라우저 =================
with sync_playwright() as p:
    br = P.launch(p)
    errs = []
    pg = P.page(br, BASE, 390, 844, errs=errs, tag='390')
    pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.1);
      S.save.skins = { owned: ['aurora', 'emberSpark', 'flameStripe', 'frostIce', 'skyCloud', 'champion'] };
      S.save.equippedSkin = ''; S.save.coins = 500; S.save.keys = 0; S.save.trophy = 0;
      S.save.profile.level = 12; S.save.profile.exp = 200;
      S.save.skills = { lv: { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, shards: { gale_step: 0, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, equipped: 'gale_step' };
      S.ui.bagTab = 'owned'; S.ui.bagMainTab = 'racket'; S.ui.bagFilter = 'all'; S.ui.bagAuxOpen = false;
      S.ui.refreshMenu(); S.ui.showPane('bag'); }""")
    pg.wait_for_timeout(500)

    # ---------- A4. 스킨 능력치 보너스 — 스킨 자체 6등급 계단 (v1.28.69 밸런스 버그 수정) ----------
    tier = pg.evaluate("""async () => { const C = await import('./js/config.js?v=1.28.69');
      const gradePct = { n: 0, a: 0.02, r: 0.04, e: 0.06, l: 0.08, h: 0.10 };
      const mainOf = { fire: 'smash', thunder: 'smash', wind: 'speed', water: 'stamina', ice: 'stamina', light: 'speed', hidden: 'speed' };
      const rows = C.RACKET_SKINS.map((sk) => { const b = C.skinStatBonus(sk.id); const t = C.skinStatText(sk.id);
        return { id: sk.id, rarity: sk.rarity, theme: C.SKIN_THEME_BY_ID[sk.id], b: { speed: b.speed, smash: b.smash, stamina: b.stamina }, any: !!b.any, t }; });
      const bad = [];
      rows.forEach((r) => { const pct = gradePct[r.rarity] || 0; const vals = ['speed', 'smash', 'stamina'].map((k) => r.b[k]);
        if (pct === 0) { if (vals.some((v) => v !== 0) || r.any || r.t !== '외형 전용') bad.push([r.id, 'n', r.b, r.t]); }
        else if (r.rarity === 'a') { const main = mainOf[r.theme] || 'speed'; if (r.b[main] !== 0.02 || vals.filter((v) => v === 0.02).length !== 1 || vals.some((v) => v !== 0 && v !== 0.02)) bad.push([r.id, 'a', r.b, r.theme]); }
        else if (r.rarity === 'r') { if (vals.filter((v) => v === 0.04).length !== 2 || vals.some((v) => v !== 0 && v !== 0.04)) bad.push([r.id, 'r', r.b]); }
        else if (vals.some((v) => v !== pct)) bad.push([r.id, r.rarity, r.b]);
      });
      const order = ['n', 'a', 'r', 'e', 'l', 'h'];
      const sumMax = order.map((g) => { const xs = rows.filter((r) => r.rarity === g).map((r) => r.b.speed + r.b.smash + r.b.stamina); return xs.length ? Math.max(...xs) : 0; });
      const sumMin = order.map((g) => { const xs = rows.filter((r) => r.rarity === g).map((r) => r.b.speed + r.b.smash + r.b.stamina); return xs.length ? Math.min(...xs) : 0; });
      const inv = []; for (let i = 1; i < order.length; i++) if (sumMax[i] < sumMax[i - 1] || sumMin[i] <= sumMax[i - 1] && order[i] !== 'n' && sumMin[i] < sumMax[i - 1]) inv.push([order[i - 1], order[i]]);
      const aur = rows.find((r) => r.id === 'aurora'); const champ = rows.find((r) => r.id === 'champion'); const cel = rows.find((r) => r.id === 'celestialCrown');
      const normals = rows.filter((r) => r.rarity === 'n').map((r) => r.id);
      const counts = rows.reduce((m, r) => { m[r.rarity] = (m[r.rarity] || 0) + 1; return m; }, {});
      const oldGood = []; rows.forEach((r) => { if (r.rarity !== 'h' && r.rarity !== 'l' && r.rarity !== 'e' && (r.b.speed >= 0.10 || r.b.smash >= 0.10 || r.b.stamina >= 0.10)) oldGood.push(r.id); });
      const customCfg = { body: 'power77', frame: 'gold', string: 'gold', grip: 'gold', stencil: 'wing', charm: 'none', effect: 'none' };
      const cb = C.skinStatBonus(customCfg);
      const byObj = C.skinStatBonus({ id: 'aurora', cfg: C.skinById('aurora').cfg });
      const byCfg = C.skinStatBonus(C.skinById('aurora').cfg);
      return { n: rows.length, counts, bad, inv, sumMax, sumMin, aur, champ, cel, normals, oldGood, cb, byObj: { speed: byObj.speed, smash: byObj.smash, stamina: byObj.stamina }, byCfg: { speed: byCfg.speed, smash: byCfg.smash, stamina: byCfg.stamina }, aurText: C.skinStatText('aurora') }; }""")
    aur = tier['aur']; ch = tier['champ']; ce = tier['cel']
    check('A4 스킨 능력치 등급 계단(31종 전수) — 등급 분포 %s · 위반 %d(%s) · 프리즘 오로라(%s) %s "%s" · 챔피언 골드/셀레스티얼 크라운 %s/%s · 일반 %d종 0%% · 비히든 +10%% 스킨 %d · 등급 합 최대 %s 역전 %s · 스킨 객체/cfg 동일 결과 %s/%s · 커스텀 cfg fallback %s' % (
        tier['counts'], len(tier['bad']), tier['bad'][:3], aur['rarity'], aur['b'], aur['t'], ch['b'], ce['b'], len(tier['normals']), len(tier['oldGood']), tier['sumMax'], tier['inv'], tier['byObj'], tier['byCfg'], tier['cb']),
        tier['n'] == 31 and len(tier['bad']) == 0 and len(tier['inv']) == 0 and aur['rarity'] == 'e' and aur['b'] == {'speed': 0.06, 'smash': 0.06, 'stamina': 0.06}
        and aur['t'] == '이속 +6% · 스매시 +6% · 체력 +6%' and ch['b'] == {'speed': 0.10, 'smash': 0.10, 'stamina': 0.10} and ce['b'] == {'speed': 0.10, 'smash': 0.10, 'stamina': 0.10}
        and len(tier['normals']) >= 1 and len(tier['oldGood']) == 0 and [round(x, 2) for x in tier['sumMax']] == [0, 0.02, 0.08, 0.18, 0.24, 0.30] and tier['inv'] == []
        and tier['byObj'] == aur['b'] and tier['byCfg'] == aur['b'] and tier['cb']['any'] is True and tier['cb']['speed'] <= 0.10
        and (tier['cb']['speed'] == 0.10 or tier['cb']['smash'] == 0.10 or tier['cb']['stamina'] == 0.10), tier)

    # ---------- B. 상단 '내 장착 세트' 쇼케이스 + LV/EXP ----------
    bs = pg.evaluate("""async () => { const C = await import('./js/config.js?v=1.28.69'); const q = (s) => document.querySelector(s);
      const R = (e) => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; };
      const cv = document.getElementById('bag-rk'); const g = cv.getContext('2d'); const px = (x, y) => Array.from(g.getImageData(Math.round(x), Math.round(y), 1, 1).data);
      const need12 = C.LEVEL.expFor(12);
      const out = { need12, lvTxt: q('#bag-lv').textContent, lvRect: R(q('#bag-lv')), xpTxt: q('#bag-xp-txt').textContent, xpRect: R(q('#bag-xp-txt')),
        fillW: q('#bag-xp-fill').style.width, pct: Math.round(200 / need12 * 100), ariaNow: q('#bag-xp').querySelector('.bset-xpbar').getAttribute('aria-valuenow'),
        dataLv: q('#bag-xp').dataset.lv, dataExp: q('#bag-xp').dataset.exp, dataNeed: q('#bag-xp').dataset.need, dataMax: q('#bag-xp').dataset.max,
        xpRow: R(q('#bag-xp')), lvClip: q('#bag-lv').scrollWidth > q('#bag-lv').clientWidth + 1, txtClip: q('#bag-xp-txt').scrollWidth > q('#bag-xp-txt').clientWidth + 1,
        overlap1: Math.round(q('#bag-lv').getBoundingClientRect().right - q('#bag-xp-fill').parentElement.getBoundingClientRect().left),
        overlap2: Math.round(q('#bag-xp-fill').parentElement.getBoundingClientRect().right - q('#bag-xp-txt').getBoundingClientRect().left),
        corner: px(cv.width * 0.05, cv.height * 0.05), corner2: px(cv.width * 0.95, cv.height * 0.95),
        name: q('.bset-name').textContent, grade: q('.bset-grade').textContent, pow: q('.bset-pow').textContent.replace(/\\s+/g, ' ').trim(),
        pass: q('.bset-pass').textContent, slots: [...document.querySelectorAll('.bset-slot')].map((b) => b.innerText.replace(/\\s+/g, ' ').trim()),
        btns: [...document.querySelectorAll('.bset-actions .bset-btn')].map((b) => b.textContent.trim()),
        panels: [...document.querySelectorAll('[data-bagpanel]')].map((e) => e.dataset.bagpanel), setRect: R(q('#bag-set')),
        sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
        heroSub: (q('.bag-hero-sub') || {}).textContent, heroName: (q('.bag-hero-name') || {}).textContent,
        setOver: [...q('#bag-set').querySelectorAll('*')].filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && (r.right > q('#bag-set').getBoundingClientRect().right + 0.5 || r.left < q('#bag-set').getBoundingClientRect().left - 0.5); }).length };
      return out; }""")
    dark = lambda px: px and px[0] < 70 and px[1] < 90 and px[2] < 80
    check('B1 장착 세트 쇼케이스(390) — 세트 카드 %s · 라켓 썸네일 다크스튜디오(%s/%s) · 이름 "%s" · 등급 "%s" · 파워 "%s" · 패시브 "%s" · 슬롯 3칸 %s · 액션 %s · 넘침 %d/%d · 세트 밖 요소 %d' % (
        bs['setRect'], bs['corner'], bs['corner2'], bs['name'], bs['grade'], bs['pow'], bs['pass'], bs['slots'], bs['btns'], bs['sw'], bs['cw'], bs['setOver']),
        bs['setRect'] and bs['setRect'][1] <= 80 and dark(bs['corner']) and dark(bs['corner2']) and bs['name'] == '파워 77' and bs['grade'] == '일반 1등급'
        and '파워 Lv.5' in bs['pow'] and '스매시' in bs['pow'] and 'km/h' in bs['pow'] and '강화' in bs['pow'] and bs['pass'] == '✦ 외형 전용'
        and len(bs['slots']) == 3 and '질풍스텝' in bs['slots'][0] and '체육관' in bs['slots'][1] and '남자 선수' in bs['slots'][2]
        and bs['btns'] == ['🔍 3D 보기', '🧪 라켓 랩'] and bs['sw'] <= bs['cw'] + 1 and bs['setOver'] == 0, bs)

    check('B2 내 레벨 LV.N 배지 + 경험치 게이지 바(390) — LV.12 · "%s" · 바 %s(기대 %d%% = 200/%d) · data %s/%s/%s · aria-valuenow %s · 배지↔바↔수치 겹침 %d/%d · 잘림 배지 %s 수치 %s · 넘침 0(%s/%s)' % (
        bs['xpTxt'], bs['fillW'], bs['pct'], bs['need12'], bs['dataLv'], bs['dataExp'], bs['dataNeed'], bs['ariaNow'], bs['overlap1'], bs['overlap2'], bs['lvClip'], bs['txtClip'], bs['sw'], bs['cw']),
        bs['lvTxt'] == 'LV.12' and bs['xpTxt'] == '200 / %d EXP' % bs['need12'] and bs['fillW'] == '%d%%' % bs['pct']
        and bs['dataLv'] == '12' and bs['dataExp'] == '200' and bs['dataNeed'] == str(bs['need12']) and bs['dataMax'] == '0' and bs['ariaNow'] == '200'
        and bs['overlap1'] <= 0 and bs['overlap2'] <= 0 and bs['lvClip'] is False and bs['txtClip'] is False
        and bs['xpRect'][0] >= bs['setRect'][0] and bs['xpRect'][2] <= bs['setRect'][2] and bs['sw'] <= bs['cw'] + 1, bs)

    # 실시간 연동 — EXP/레벨을 바꾸면 배지·바·수치가 즉시 갱신, Lv.100 만렙은 MAX
    lvx = pg.evaluate("""async () => { const C = await import('./js/config.js?v=1.28.69'); const S = window.__SR; const q = (s) => document.querySelector(s);
      const snap = () => ({ lv: q('#bag-lv').textContent, txt: q('#bag-xp-txt').textContent, w: q('#bag-xp-fill').style.width, cls: q('#bag-xp').className, max: q('#bag-xp').dataset.max });
      S.save.profile.level = 30; S.save.profile.exp = 1029; S.ui.renderBag(); const a = snap(); const need30 = C.LEVEL.expFor(30);
      S.save.profile.level = 100; S.save.profile.exp = C.LEVEL.expFor(100); S.ui.renderBag(); const m = snap(); const need100 = C.LEVEL.expFor(100);
      S.save.profile.level = 12; S.save.profile.exp = 200; S.ui.renderBag();
      return { a, need30, pct30: Math.round(1029 / need30 * 100), m, need100, back: snap(), expMaxFormula: Math.round(90 + 18 * Math.pow(100, 1.38)) }; }""")
    check('B3 LV·EXP 실시간 연동 — Lv.30 1029/%d → "%s" %s(%s, 기대 %d%%) · Lv.100 만렙 → "%s" "%s" %s(%s) · expFor(100) %d(공식 %d) · 복귀 시 "%s"' % (
        lvx['need30'], lvx['a']['txt'], lvx['a']['w'], lvx['a']['lv'], lvx['pct30'], lvx['m']['lv'], lvx['m']['txt'], lvx['m']['w'], lvx['m']['cls'], lvx['need100'], lvx['expMaxFormula'], lvx['back']['txt']),
        lvx['a']['lv'] == 'LV.30' and lvx['a']['txt'] == '1029 / %d EXP' % lvx['need30'] and lvx['a']['w'] == '%d%%' % lvx['pct30'] and lvx['a']['max'] == '0'
        and lvx['m']['lv'] == 'LV.100' and lvx['m']['txt'] == 'MAX' and lvx['m']['w'] == '100%' and 'max' in lvx['m']['cls'].split() and lvx['m']['max'] == '1'
        and lvx['need100'] == lvx['expMaxFormula'] and lvx['back']['txt'] == bs['xpTxt'] and lvx['back']['w'] == bs['fillW'], lvx)

    pg.wait_for_timeout(200)

    # B4 — 3D 보기 버튼·라켓 썸네일 → 3D 뷰어 → 닫기 후 라켓 탭 유지
    pg.evaluate("() => document.querySelector('.bset-actions .bset-btn.primary').click()")
    pg.wait_for_timeout(350)
    v1 = pg.evaluate("() => { const s = window.__SR.viewerState(); return { open: s.open, name: s.name }; }")
    pg.evaluate("() => window.__SR.closeViewer()")
    pg.wait_for_timeout(300)
    v1b = pg.evaluate("() => ({ tab: window.__SR.ui.bagMainTab, panels: [...document.querySelectorAll('[data-bagpanel]')].map((e) => e.dataset.bagpanel), active: (document.querySelector('.bmt.active') || {}).dataset.bagmain })")
    pg.evaluate("() => document.querySelector('.bset-art').click()")
    pg.wait_for_timeout(300)
    v2 = pg.evaluate("() => window.__SR.viewerState().open")
    pg.evaluate("() => window.__SR.closeViewer()")
    pg.wait_for_timeout(250)
    check('B4 쇼케이스 3D 보기 → 뷰어(열림 %s · "%s") → 닫기 → 라켓 탭 유지(%s · 패널 %s · 활성 %s) · 라켓 썸네일 탭 → 뷰어 열림 %s' % (
        v1['open'], v1['name'], v1b['tab'], v1b['panels'], v1b['active'], v2),
        v1['open'] is True and v2 is True and v1b['tab'] == 'racket' and v1b['panels'] == ['racket'] and v1b['active'] == 'racket', {'v1': v1, 'v1b': v1b})

    # B5 — 프리즘 오로라 장착: 쇼케이스·스킨 카드에 정정된 등급 계단(+6%) 표시 + 라켓 탭 캡처
    pg.evaluate("() => { const S = window.__SR; S.save.equippedSkin = 'aurora'; S.ui.bagTab = 'owned'; S.ui.renderBag({ resetScroll: true }); }")
    pg.wait_for_timeout(450)
    aur5 = pg.evaluate("""() => { const q = (s) => document.querySelector(s); const card = document.querySelector('.bag-skin[data-skin="aurora"]');
      const cards = [...document.querySelectorAll('.bag-skin')].map((c) => ({ id: c.dataset.skin, stat: (c.querySelector('.bs-stat') || {}).textContent || '' }));
      return { name: q('.bset-name').textContent, grade: q('.bset-grade').textContent, pass: q('.bset-pass').textContent,
        cardStat: card ? card.querySelector('.bs-stat').textContent : null, cardPass: card ? card.querySelector('.bs-pass').textContent : null,
        cards, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    pg.wait_for_timeout(150)
    ok_racket = shot(pg, OUT + '/v12869-bag-racket-390.png')
    check('B5 프리즘 오로라 장착(390) — 쇼케이스 "%s" · "%s" · 패시브 "%s" · 카드 능력치 "%s" · 패시브 "%s" · 보유 카드 중 +10%% 능력치(히든 제외) %d장 · 넘침 %d/%d · 캡처 %s' % (
        aur5['name'], aur5['grade'], aur5['pass'], aur5['cardStat'], aur5['cardPass'],
        len([c for c in aur5['cards'] if c['stat'] and '+10%' in c['stat'] and c['id'] not in ('champion', 'celestialCrown')]), aur5['sw'], aur5['cw'], ok_racket),
        '프리즘 오로라' in aur5['name'] and aur5['grade'] == '에픽 4등급' and 'EXP +10%' in aur5['pass']
        and aur5['cardStat'] == '📊 이속 +6% · 스매시 +6% · 체력 +6%' and '오로라' in aur5['cardPass']
        and len([c for c in aur5['cards'] if c['stat'] and '+10%' in c['stat'] and c['id'] not in ('champion', 'celestialCrown')]) == 0
        and aur5['sw'] <= aur5['cw'] + 1 and ok_racket, aur5)

    # ---------- C. 4탭 전환 ----------
    tabs0 = pg.evaluate("""() => { const bs = [...document.querySelectorAll('.bmt')];
      return { n: bs.length, labels: bs.map((b) => b.querySelector('b').textContent), act: bs.map((b) => b.classList.contains('active')),
        aria: bs.map((b) => b.getAttribute('aria-selected')), tops: [...new Set(bs.map((b) => Math.round(b.getBoundingClientRect().top)))],
        ws: bs.map((b) => Math.round(b.getBoundingClientRect().width)), clip: bs.filter((b) => b.scrollWidth > b.clientWidth + 1).length,
        inX: bs.every((b) => { const r = b.getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth + 1; }),
        gridCols: getComputedStyle(document.querySelector('.bag-main-tabs')).gridTemplateColumns.split(' ').length,
        pan: [...document.querySelectorAll('[data-bagpanel]')].map((e) => e.dataset.bagpanel), cards: document.querySelectorAll('.bag-skin').length }; }""")
    check('C1 4탭 바(390) — %d탭 %s 한 줄(top %s) · 균등폭 %s · 잘림 %d · 화면 안 %s · grid %d열 · 기본 활성 %s · 패널 %s · 보유 스킨 %d장' % (
        tabs0['n'], tabs0['labels'], tabs0['tops'], tabs0['ws'], tabs0['clip'], tabs0['inX'], tabs0['gridCols'], tabs0['act'], tabs0['pan'], tabs0['cards']),
        tabs0['n'] == 4 and tabs0['labels'] == ['라켓', '스킬', '코트·의상', '내 거트'] and len(tabs0['tops']) == 1
        and max(tabs0['ws']) - min(tabs0['ws']) <= 1 and tabs0['clip'] == 0 and tabs0['inX'] and tabs0['gridCols'] == 4
        and tabs0['act'] == [True, False, False, False] and tabs0['aria'] == ['true', 'false', 'false', 'false']
        and tabs0['pan'] == ['racket'] and tabs0['cards'] == 6, tabs0)

    # 도감 전체 31장
    pg.evaluate("() => document.querySelector('#bag-body [data-bagtab=\"codex\"]').click()")
    pg.wait_for_timeout(450)
    codex = pg.evaluate("""() => { const cards = [...document.querySelectorAll('.bag-skin')]; const q = (s) => document.querySelector(s);
      return { n: cards.length, stat: document.querySelectorAll('.bag-skin .bs-stat').length, pass: document.querySelectorAll('.bag-skin .bs-pass').length,
        firstTop: Math.round(cards[0].getBoundingClientRect().top), fwRows: [...new Set([...document.querySelectorAll('.bf-tab')].map((t) => Math.round(t.getBoundingClientRect().top)))].length,
        auxH: Math.round(q('#bag-aux').getBoundingClientRect().height), auxHidden: q('#bag-aux-body').hidden, filters: document.querySelectorAll('.bf-tab').length,
        sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
        over: cards.filter((c) => c.scrollWidth > c.clientWidth + 1).length }; }""")
    check('C2 라켓 탭 도감 전체 — %d장 · 능력치/패시브 %d/%d · 6등급 필터 %d탭 %d줄 wrap · 접힘 토글 %dpx(%s) · 첫 카드 y %d(첫 화면 844 안) · 카드 잘림 %d · 넘침 %d/%d' % (
        codex['n'], codex['stat'], codex['pass'], codex['filters'], codex['fwRows'], codex['auxH'], codex['auxHidden'], codex['firstTop'], codex['over'], codex['sw'], codex['cw']),
        codex['n'] == 31 and codex['stat'] == 31 and codex['pass'] == 31 and codex['filters'] == 7 and codex['fwRows'] == 2
        and codex['auxH'] <= 40 and codex['auxHidden'] is True and codex['firstTop'] <= 700 and codex['over'] == 0 and codex['sw'] <= codex['cw'] + 1, codex)

    def switch(tab):
        pg.evaluate("(t) => { const b = document.querySelector('#bag-body [data-bagmain=\"' + t + '\"]'); if (b && !b.classList.contains('active')) b.click(); }", tab)
        pg.wait_for_timeout(320)
        return pg.evaluate("""() => ({ tab: window.__SR.ui.bagMainTab, active: (document.querySelector('.bmt.active') || {}).dataset.bagmain,
          panels: [...document.querySelectorAll('[data-bagpanel]')].map((e) => e.dataset.bagpanel), sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
          cards: document.querySelectorAll('.bag-skin').length, skillRows: document.querySelectorAll('.bsk-row').length, courts: document.querySelectorAll('.bag-outfit[data-court]').length,
          gut: !!document.getElementById('bag-gut'), scrollTop: Math.round(document.querySelector('.menu-pane[data-pane="bag"]').scrollTop),
          panelTop: Math.round(document.querySelector('.bag-panel').getBoundingClientRect().top) })""")

    c_skill = switch('skill')
    ok_p1 = pg.evaluate("""() => { const rows = [...document.querySelectorAll('.bsk-row')].map((r) => ({ id: r.dataset.skillRow, txt: r.innerText.replace(/\\s+/g, ' ').trim() }));
      const eq = document.querySelector('.bag-eqskill'); const over = [...document.querySelectorAll('#bag-body *')].filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && (r.right > innerWidth + 1 || r.left < -1); }).length;
      return { rows: rows.map((r) => r.id), eqTxt: eq ? eq.innerText.replace(/\\s+/g, ' ').trim() : '', over }; }""")
    check('C3 스킬 탭 전환 — 활성 %s · 패널 %s(라켓 카드 %d장·거트 %s 숨김) · 스킬 카드 %d종 %s · 현재 장착 카드 "%s" · 화면 밖 %d · 넘침 %d/%d' % (
        c_skill['active'], c_skill['panels'], c_skill['cards'], c_skill['gut'], c_skill['skillRows'], ok_p1['rows'], ok_p1['eqTxt'], ok_p1['over'], c_skill['sw'], c_skill['cw']),
        c_skill['tab'] == 'skill' and c_skill['panels'] == ['skill'] and c_skill['cards'] == 0 and c_skill['gut'] is False
        and ok_p1['rows'] == ['gale_step', 'flame_smash', 'iron_defense', 'time_freeze'] and '질풍스텝' in ok_p1['eqTxt'] and '현재 장착 스킬' in ok_p1['eqTxt']
        and ok_p1['over'] == 0 and c_skill['sw'] <= c_skill['cw'] + 1, {'c': c_skill, 'p': ok_p1})

    c_court = switch('court')
    ok_p2 = pg.evaluate("""() => { const g = [...document.querySelectorAll('#bag-body [data-gender]')].map((b) => ({ g: b.dataset.gender, on: b.classList.contains('active'), t: b.textContent.trim() }));
      const over = [...document.querySelectorAll('#bag-body *')].filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && (r.right > innerWidth + 1 || r.left < -1); }).length;
      const kit = document.querySelector('.bag-kit-card'); return { g, over, kit: kit ? kit.innerText.replace(/\\s+/g, ' ').trim() : '' }; }""")
    check('C4 코트·의상 탭 전환 — 활성 %s · 패널 %s(스킬 카드 %d · 거트 %s 숨김) · 캐릭터 남/여 %s · 코트 카드 %d장 · 유니폼 안내 "%s" · 화면 밖 %d · 넘침 %d/%d' % (
        c_court['active'], c_court['panels'], c_court['skillRows'], c_court['gut'], ok_p2['g'], c_court['courts'], ok_p2['kit'], ok_p2['over'], c_court['sw'], c_court['cw']),
        c_court['tab'] == 'court' and c_court['panels'] == ['court'] and c_court['skillRows'] == 0 and c_court['gut'] is False
        and len(ok_p2['g']) == 2 and ok_p2['g'][0]['g'] == 'male' and ok_p2['g'][0]['on'] and 'D조 유니폼' in ok_p2['kit'] and '블루' in ok_p2['kit']
        and c_court['courts'] == 3 and ok_p2['over'] == 0 and c_court['sw'] <= c_court['cw'] + 1, {'c': c_court, 'p': ok_p2})

    c_gut = switch('gut')
    check('C5 내 거트 탭 전환 — 활성 %s · 패널 %s(코트 %d · 스킬 %d 숨김) · 거트 카드 #bag-gut %s · 넘침 %d/%d' % (
        c_gut['active'], c_gut['panels'], c_gut['courts'], c_gut['skillRows'], c_gut['gut'], c_gut['sw'], c_gut['cw']),
        c_gut['tab'] == 'gut' and c_gut['panels'] == ['gut'] and c_gut['courts'] == 0 and c_gut['skillRows'] == 0 and c_gut['gut'] is True and c_gut['sw'] <= c_gut['cw'] + 1, c_gut)

    # ---------- D. 장착 슬롯 칩 → 탭 이동 ----------
    switch('racket')
    pg.evaluate("() => document.querySelector('.bset-slot[data-bagjump=\"skill\"]').click()")
    pg.wait_for_timeout(300)
    d1 = pg.evaluate("() => ({ tab: window.__SR.ui.bagMainTab, active: (document.querySelector('.bmt.active') || {}).dataset.bagmain, panels: [...document.querySelectorAll('[data-bagpanel]')].map((e) => e.dataset.bagpanel), scrollTop: Math.round(document.querySelector('.menu-pane[data-pane=\"bag\"]').scrollTop) })")
    pg.evaluate("() => document.querySelector('.bset-slot[data-bagjump=\"court\"]').click()")
    pg.wait_for_timeout(300)
    d2 = pg.evaluate("() => ({ tab: window.__SR.ui.bagMainTab, active: (document.querySelector('.bmt.active') || {}).dataset.bagmain, panels: [...document.querySelectorAll('[data-bagpanel]')].map((e) => e.dataset.bagpanel) })")
    pg.evaluate("() => document.querySelector('.bset-slot[data-bagjump=\"gender\"]').click()")
    pg.wait_for_timeout(300)
    d3 = pg.evaluate("() => ({ tab: window.__SR.ui.bagMainTab, active: (document.querySelector('.bmt.active') || {}).dataset.bagmain, gender: document.querySelectorAll('#bag-body [data-gender]').length, panels: [...document.querySelectorAll('[data-bagpanel]')].map((e) => e.dataset.bagpanel) })")
    check('D1 슬롯 칩 → 탭 즉시 이동 — 스킬 칩 → %s(%s) · 코트 칩 → %s(%s) · 캐릭터 칩 → %s(%s · 성별 토글 %d) · 스크롤 초기화 %d' % (
        d1['active'], d1['panels'], d2['active'], d2['panels'], d3['active'], d3['panels'], d3['gender'], d1['scrollTop']),
        d1['tab'] == 'skill' and d1['active'] == 'skill' and d1['panels'] == ['skill'] and d1['scrollTop'] == 0
        and d2['tab'] == 'court' and d2['active'] == 'court' and d2['panels'] == ['court']
        and d3['tab'] == 'court' and d3['active'] == 'court' and d3['gender'] == 2 and d3['panels'] == ['court'], {'d1': d1, 'd2': d2, 'd3': d3})

    # ---------- E. 스킬 탭 — 해금·장착·조각 진행 바 ----------
    pg.evaluate("""() => { const S = window.__SR; S.save.profile.level = 20; S.save.coins = 500;
      S.save.skills = { lv: { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, shards: { gale_step: 0, flame_smash: 2, iron_defense: 1, time_freeze: 0 }, equipped: 'gale_step' };
      S.ui.bagMainTab = 'skill'; S.ui.refreshMenu(); S.ui.renderBag({ resetScroll: true }); }""")
    pg.wait_for_timeout(350)
    sk0 = pg.evaluate("""() => { const out = {}; document.querySelectorAll('.bsk-row').forEach((r) => { const id = r.dataset.skillRow; const up = r.querySelector('.bsk-up'); const eq = r.querySelector('.bsk-eq');
      const bar = r.querySelector('.bsk-shards .sh-bar i'); out[id] = { cls: r.className, tag: (r.querySelector('.bsk-tag') || {}).textContent, tagCls: (r.querySelector('.bsk-tag') || {}).className, lv: (r.querySelector('.bsk-lv') || {}).textContent,
        up: up.textContent.replace(/\\s+/g, ' ').trim(), upDis: up.disabled, eq: eq.textContent.trim(), eqDis: eq.disabled, barW: bar ? bar.style.width : null, sh: r.querySelector('.bsk-shards b').textContent, meta: r.querySelector('.bsk-meta').textContent }; });
      const q = (s) => document.querySelector(s); const eqTxt = q('.bag-eqskill').innerText.replace(/\\s+/g, ' ').trim();
      const over = [...document.querySelectorAll('#bag-body *')].filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && (r.right > innerWidth + 1 || r.left < -1); }).length;
      return { rows: out, eqTxt, over, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, more: !!q('#bag-body .bag-more[data-bag=\"skills\"]') }; }""")
    g, f, ir, tf = sk0['rows']['gale_step'], sk0['rows']['flame_smash'], sk0['rows']['iron_defense'], sk0['rows']['time_freeze']
    check('E1 스킬 카드 4종(390) — 질풍스텝 %s(%s · %s · 해금버튼 "%s" dis %s · 바 %s · %s) · 불꽃스매시 %s(해금 "해금 🧩1 · 🪙120" dis %s) · 철벽수비 %s(🔒 Lv.30 · 바 %s · %s) · 시간정지 %s(🔒 Lv.44) · 현재 카드 "%s" · 화면 밖 %d' % (
        g['tag'], g['lv'], g['eq'], g['up'], g['upDis'], g['barW'], g['sh'], f['tag'], f['upDis'], ir['tag'], ir['barW'], ir['sh'], tf['tag'], sk0['eqTxt'], sk0['over']),
        'equipped' in g['cls'] and g['eq'] == '장착 중' and g['eqDis'] is True and '조각 부족' in g['up'] and g['upDis'] is True and g['barW'] == '0%' and '0 / 2' in g['sh']
        and 'ready' in f['tagCls'] and '해금' in f['up'] and '🧩1' in f['up'] and '🪙120' in f['up'] and f['upDis'] is False and f['eqDis'] is True and f['barW'] == '100%' and '2 / 1' in f['sh']
        and 'lock' in ir['tagCls'] and 'Lv.30' in ir['tag'] and ir['upDis'] is True and ir['barW'] == '100%' and '1 / 1' in ir['sh']
        and 'lock' in tf['tagCls'] and 'Lv.44' in tf['tag'] and tf['upDis'] is True
        and '현재 장착 스킬' in sk0['eqTxt'] and '질풍스텝' in sk0['eqTxt'] and sk0['more'] and sk0['over'] == 0 and sk0['sw'] <= sk0['cw'] + 1, sk0)

    # 불꽃스매시 해금 → 장착 (인라인 버튼)
    pg.evaluate("() => document.querySelector('.bsk-row[data-skill-row=\"flame_smash\"] .bsk-up').click()")
    pg.wait_for_timeout(350)
    sk1 = pg.evaluate("""() => { const S = window.__SR; const r = document.querySelector('.bsk-row[data-skill-row=\"flame_smash\"]');
      return { lv: S.save.skills.lv.flame_smash, shards: S.save.skills.shards.flame_smash, coins: S.save.coins, eq: S.save.skills.equipped, toast: (document.getElementById('toast') || {}).textContent,
        rowCls: r.className, rowText: r.innerText.replace(/\\s+/g, ' ').trim(), eqTxt: document.querySelector('.bag-eqskill').innerText.replace(/\\s+/g, ' ').trim(),
        local: (() => { try { return JSON.parse(localStorage.getItem('courtsmash.save.v1') || '{}').skills; } catch (e) { return null; } })() }; }""")
    pg.evaluate("() => document.querySelector('.bsk-row[data-skill-row=\"flame_smash\"] .bsk-eq').click()")
    pg.wait_for_timeout(350)
    sk2 = pg.evaluate("""() => { const S = window.__SR; const r = document.querySelector('.bsk-row[data-skill-row=\"flame_smash\"]'); const g = document.querySelector('.bsk-row[data-skill-row=\"gale_step\"]');
      return { eq: S.save.skills.equipped, fireTag: (r.querySelector('.bsk-tag') || {}).textContent, fireEq: r.querySelector('.bsk-eq').textContent.trim(), fireEqDis: r.querySelector('.bsk-eq').disabled,
        galeTag: (g.querySelector('.bsk-tag') || {}).textContent, galeEqDis: g.querySelector('.bsk-eq').disabled, galeEq: g.querySelector('.bsk-eq').textContent.trim(),
        eqTxt: document.querySelector('.bag-eqskill').innerText.replace(/\\s+/g, ' ').trim(), slot: document.querySelector('.bset-slot[data-bagjump=\"skill\"]').innerText.replace(/\\s+/g, ' ').trim(),
        toast: (document.getElementById('toast') || {}).textContent }; }""")
    check('E2 인라인 해금 → 장착 — 해금: lv %s · 조각 %s(2→1) · 골드 %s(500→380) · 토스트 "%s" · 저장 lv %s/%s · 이후 장착: equipped %s · 불꽃스매시 %s("%s" dis %s) · 질풍스텝 %s("%s" dis %s) · 현재 카드 "%s" · 슬롯 "%s"' % (
        sk1['lv'], sk1['shards'], sk1['coins'], sk1['toast'], (sk1['local'] or {}).get('lv', {}).get('flame_smash'), sk1['local'] and sk1['local'].get('equipped'), sk2['eq'], sk2['fireTag'], sk2['fireEq'], sk2['fireEqDis'],
        sk2['galeTag'], sk2['galeEq'], sk2['galeEqDis'], sk2['eqTxt'], sk2['slot']),
        sk1['lv'] == 1 and sk1['shards'] == 1 and sk1['coins'] == 380 and '불꽃스매시 해금!' in (sk1['toast'] or '') and '장착' in sk1['rowText']
        and sk1['local'] and sk1['local'].get('lv', {}).get('flame_smash') == 1
        and sk2['eq'] == 'flame_smash' and sk2['fireTag'] == '장착 중' and sk2['fireEq'] == '장착 중' and sk2['fireEqDis'] is True
        and sk2['galeTag'] == '보유' and sk2['galeEq'] == '장착' and sk2['galeEqDis'] is False
        and '불꽃스매시' in sk2['eqTxt'] and '불꽃스매시' in sk2['slot'], {'sk1': sk1, 'sk2': sk2})
    pg.wait_for_timeout(200)
    ok_skill = shot(pg, OUT + '/v12869-bag-skill-390.png')

    # 스킬 카드 관리 ▸ → #skills 모달 연결
    pg.evaluate("() => document.querySelector('#bag-body .bag-more[data-bag=\"skills\"]').click()")
    pg.wait_for_timeout(300)
    skm = pg.evaluate("() => ({ open: !document.getElementById('skills').classList.contains('hidden'), rows: document.querySelectorAll('#skills .sk-row').length, sel: document.querySelectorAll('#skills .sk-row.equipped').length })")
    pg.evaluate("() => window.__SR.ui.closeSkills()")
    check('E3 스킬 카드 관리 ▸ → #skills 모달(열림 %s · 스킬 행 %d개 · 장착 행 %d)', skm['open'] and skm['rows'] >= 4 and skm['sel'] >= 1, skm)

    # ---------- F. 코트·의상 탭 ----------
    pg.evaluate("""() => { const S = window.__SR; S.save.keys = 0; S.save.coins = 500; S.save.courtsOwned = ['gym']; S.save.settings.court = 'gym'; S.save.trophy = 0;
      S.ui.bagMainTab = 'court'; S.ui.refreshMenu(); S.ui.renderBag({ resetScroll: true }); }""")
    pg.wait_for_timeout(300)
    def court_state():
        return pg.evaluate("""() => [...document.querySelectorAll('#bag-body .bag-outfit[data-court]')].map((e) => ({ id: e.dataset.court, cls: e.className, txt: e.innerText.replace(/\\s+/g, ' ').trim() }))""")
    f0 = court_state()
    pg.evaluate("() => document.querySelector('#bag-body [data-gender=\"female\"]').click()")
    pg.wait_for_timeout(300)
    fem = pg.evaluate("""() => ({ g: window.__SR.save.playerGender, slot: document.querySelector('.bset-slot[data-bagjump=\"gender\"]').innerText.replace(/\\s+/g, ' ').trim(), on: [...document.querySelectorAll('#bag-body [data-gender]')].map((b) => b.dataset.gender + ':' + b.classList.contains('active')), kit: document.querySelector('.bag-kit-card').innerText.replace(/\\s+/g, ' ').trim(), tab: window.__SR.ui.bagMainTab })""")
    pg.evaluate("() => document.querySelector('#bag-body [data-gender=\"male\"]').click()")
    pg.wait_for_timeout(250)
    mal = pg.evaluate("() => ({ g: window.__SR.save.playerGender, slot: document.querySelector('.bset-slot[data-bagjump=\"gender\"]').innerText.replace(/\\s+/g, ' ').trim() })")
    check('F1 캐릭터 남/여 — 초기 코트 3상태 %s · 여자 선택 → save %s · 슬롯 "%s" · 활성 %s · 유니폼 "%s" · 탭 유지 %s → 남자 복귀 %s/%s' % (
        [x['txt'] for x in f0], fem['g'], fem['slot'], fem['on'], fem['kit'], fem['tab'], mal['g'], mal['slot']),
        '✓ 사용 중' in f0[0]['txt'] and 'on' in f0[0]['cls'] and 'owned' in f0[0]['cls']
        and 'locked' in f0[1]['cls'] and '🔒 🔑 10 해금' in f0[1]['txt'] and 'locked' in f0[2]['cls'] and '🔒 🔑 10 해금' in f0[2]['txt']
        and fem['g'] == 'female' and '여자 선수' in fem['slot'] and fem['on'] == ['male:false', 'female:true'] and '네이비+민트' in fem['kit'] and fem['tab'] == 'court'
        and mal['g'] == 'male' and '남자 선수' in mal['slot'], {'f0': f0, 'fem': fem, 'mal': mal})

    # 잠긴 네온 탭 → 🔑 10 해금 모달
    pg.evaluate("() => document.querySelector('#bag-body [data-court=\"neon\"]').click()")
    pg.wait_for_timeout(300)
    cu0 = pg.evaluate("""() => { const ov = document.getElementById('court-unlock'); return { open: ov && !ov.classList.contains('hidden'), title: ov.querySelector('#cu-title').textContent, need: ov.querySelector('#cu-need').textContent, have: ov.querySelector('#cu-have').textContent, okDis: ov.querySelector('#cu-ok').disabled, okTxt: ov.querySelector('#cu-ok').textContent.trim(), buyDis: ov.querySelector('#cu-buy').disabled, note: ov.querySelector('#cu-note').textContent }; }""")
    pg.evaluate("""() => { const S = window.__SR; document.getElementById('court-unlock').classList.add('hidden'); S.save.keys = 10; S.ui.openCourtUnlock('neon', 'bag'); }""")
    pg.wait_for_timeout(200)
    pg.click('#cu-ok')
    pg.wait_for_timeout(400)
    f1 = pg.evaluate("""() => { const S = window.__SR; return { keys: S.save.keys, owned: S.save.courtsOwned.slice(), court: S.save.settings.court, tab: S.ui.bagMainTab, panels: [...document.querySelectorAll('[data-bagpanel]')].map((e) => e.dataset.bagpanel), slot: document.querySelector('.bset-slot[data-bagjump=\"court\"]').innerText.replace(/\\s+/g, ' ').trim(), toast: (document.getElementById('toast') || {}).textContent }; }""")
    f2 = court_state()
    pg.wait_for_timeout(200)
    ok_court = shot(pg, OUT + '/v12869-bag-court-390.png')
    check('F2 코트 🔑 10 해금 — 잠긴 네온 탭 → 모달(열림 %s · "%s" · 필요 "%s" · 보유 "%s" · 해금버튼 dis %s "%s" · 열쇠사기 dis %s) → 열쇠 10개 해금 클릭: 키 %s · 보유 %s · 코트 %s · 탭 유지 %s(%s) · 슬롯 "%s" · 카드 %s · 캡처 %s' % (
        cu0['open'], cu0['title'], cu0['need'], cu0['have'], cu0['okDis'], cu0['okTxt'], cu0['buyDis'], f1['keys'], f1['owned'], f1['court'], f1['tab'], f1['panels'], f1['slot'],
        [x['txt'] for x in f2], ok_court),
        cu0['open'] and '나이트 네온' in cu0['title'] and cu0['need'] == '🔑 열쇠 10개' and cu0['have'] == '🔑 열쇠 0개' and cu0['okDis'] is True and '열쇠 부족' in cu0['okTxt'] and cu0['buyDis'] is False
        and f1['keys'] == 0 and f1['owned'] == ['gym', 'neon'] and f1['court'] == 'neon' and f1['tab'] == 'court' and f1['panels'] == ['court']
        and '네온' in f1['slot'] and '사용 중' in f1['slot'] and ok_court
        and 'on' in f2[2]['cls'] and '✓ 사용 중' in f2[2]['txt'] and 'owned' in f2[0]['cls'] and '기본 보유' in f2[0]['txt'] and 'locked' in f2[1]['cls'] and '🔒 🔑 10 해금' in f2[1]['txt'], {'cu0': cu0, 'f1': f1, 'f2': f2})

    # 해변도 해금 후 탭 전환 동작 (해변 → 체육관 → 네온)
    pg.evaluate("""() => { const S = window.__SR; S.save.keys = 10; S.ui.openCourtUnlock('beach', 'bag'); }""")
    pg.wait_for_timeout(150)
    pg.click('#cu-ok')
    pg.wait_for_timeout(350)
    pg.evaluate("() => document.querySelector('#bag-body [data-court=\"gym\"]').click()")
    pg.wait_for_timeout(300)
    f3 = pg.evaluate("() => ({ skin: window.__SR.courtSkin().skin, saved: window.__SR.save.settings.court, tab: window.__SR.ui.bagMainTab, toast: (document.getElementById('toast') || {}).textContent })")
    f4 = court_state()
    check('F3 코트 전환 — 해변 해금 후 체육관 탭 → 피부 %s(%s) · 토스트 "%s" · 탭 유지 %s · 카드: %s' % (
        f3['skin'], f3['saved'], f3['toast'], f3['tab'], [x['txt'] for x in f4]),
        f3['skin'] == 'gym' and f3['saved'] == 'gym' and f3['tab'] == 'court' and '체육관' in (f3['toast'] or '')
        and '✓ 사용 중' in f4[0]['txt'] and '탭해서 착용' in f4[1]['txt'] and '탭해서 착용' in f4[2]['txt'], {'f3': f3, 'f4': f4})

    # ---------- G. 내 거트 탭 ----------
    pg.evaluate("""() => { const S = window.__SR; try { localStorage.removeItem('courtsmash.gut.v1'); } catch (e) {}
      S.ui.bagMainTab = 'gut'; S.ui.renderBag({ resetScroll: true }); const hf = document.getElementById('hitflash'); if (hf) hf.style.opacity = '0'; }""")
    pg.wait_for_timeout(400)
    gut0 = pg.evaluate("""() => { const sec = document.getElementById('bag-gut'); if (!sec) return null;
      const set = (id, v) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('change', { bubbles: true })); };
      const out = {};
      out.init = { badge: document.getElementById('gut-badge').textContent, cls: document.getElementById('gut-badge').className };
      set('gut-name', '아크세이버 11'); set('gut-str', 'BG80'); set('gut-tension', '27'); set('gut-cycle', '60');
      out.d60 = { badge: document.getElementById('gut-badge').textContent, cls: document.getElementById('gut-badge').className };
      const d = new Date(Date.now() - 40 * 86400000); const ds = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
      set('gut-date', ds); set('gut-cycle', '30');
      out.over = { badge: document.getElementById('gut-badge').textContent, cls: document.getElementById('gut-badge').className };
      const d2 = new Date(Date.now() - 28 * 86400000); const ds2 = d2.getFullYear() + '-' + String(d2.getMonth() + 1).padStart(2, '0') + '-' + String(d2.getDate()).padStart(2, '0');
      set('gut-date', ds2);
      out.soon = { badge: document.getElementById('gut-badge').textContent, cls: document.getElementById('gut-badge').className };
      out.saved = JSON.parse(localStorage.getItem('courtsmash.gut.v1') || 'null');
      out.fields = ['gut-name','gut-str','gut-tension','gut-date','gut-cycle'].map((id) => !!document.getElementById(id));
      out.cycles = [...document.getElementById('gut-cycle').options].map((o) => o.value);
      out.due = document.getElementById('gut-due').textContent; out.sum = document.getElementById('gut-sum').textContent;
      out.sw = document.documentElement.scrollWidth; out.cw = document.documentElement.clientWidth;
      out.gutScroll = sec.scrollWidth - sec.clientWidth;
      out.tab = window.__SR.ui.bagMainTab;
      return out; }""")
    pg.wait_for_timeout(250)
    ok_gut = shot(pg, OUT + '/v12869-bag-gut-390.png')
    check('G1 내 거트 D-day(390) — 필드 5종 %s · 주기 %s · 기본 %s(%s) · 60일 %s · 40일전/30주기 "%s"(%s) · 28일전/30주기 "%s"(%s) · 저장 %s · 예정일 "%s" · 합계 "%s" · 가로넘침 카드 %d · 넘침 %d/%d · 캡처 %s' % (
        gut0['fields'] if gut0 else None, gut0['cycles'] if gut0 else None, gut0['init']['badge'], gut0['init']['cls'], gut0['d60']['badge'], gut0['over']['badge'], gut0['over']['cls'],
        gut0['soon']['badge'], gut0['soon']['cls'], gut0['saved'], gut0['due'], gut0['sum'], gut0['gutScroll'], gut0['sw'], gut0['cw'], ok_gut),
        gut0 and all(gut0['fields']) and gut0['cycles'] == ['30', '45', '60', '90'] and gut0['init']['badge'] == 'D-45' and gut0['init']['cls'] == 'gut-badge ok'
        and gut0['d60']['badge'] == 'D-60' and gut0['over']['badge'] == 'D+10 초과' and gut0['over']['cls'] == 'gut-badge over'
        and gut0['soon']['badge'] == 'D-2' and gut0['soon']['cls'] == 'gut-badge soon'
        and gut0['saved'] and gut0['saved']['name'] == '아크세이버 11' and gut0['saved']['str'] == 'BG80' and gut0['saved']['cycle'] == 30 and gut0['saved']['tension'] == 27
        and '27lbs' in gut0['sum'] and gut0['gutScroll'] <= 0 and gut0['sw'] <= gut0['cw'] + 1 and gut0['tab'] == 'gut' and ok_gut, gut0)

    # 탭 전환 후에도 거트 저장값 유지 (DOM 재생성 → localStorage 에서 복원)
    pg.evaluate("() => { document.querySelector('#bag-body [data-bagmain=\"racket\"]').click(); }")
    pg.wait_for_timeout(250)
    pg.evaluate("() => { document.querySelector('#bag-body [data-bagmain=\"gut\"]').click(); }")
    pg.wait_for_timeout(300)
    gut1 = pg.evaluate("() => ({ name: document.getElementById('gut-name').value, str: document.getElementById('gut-str').value, tension: document.getElementById('gut-tension').value, badge: document.getElementById('gut-badge').textContent })")
    check('G2 거트 저장 유지 — 라켓 탭 → 내 거트 탭 재진입: 이름 "%s" · 거트 %s · 장력 %s · 배지 %s' % (gut1['name'], gut1['str'], gut1['tension'], gut1['badge']),
          gut1['name'] == '아크세이버 11' and gut1['str'] == 'BG80' and gut1['tension'] == '27' and gut1['badge'] == 'D-2', gut1)

    # ---------- H. 뷰어 → 닫기 후 탭·필터·스크롤 유지 ----------
    pg.evaluate("""() => { const S = window.__SR; S.ui.bagTab = 'codex'; S.ui.bagFilter = 'all'; S.save.skins.owned = ['aurora', 'emberSpark', 'flameStripe', 'frostIce', 'skyCloud', 'champion'];
      S.ui.bagMainTab = 'racket'; S.ui.showPane('bag'); }""")
    pg.wait_for_timeout(450)
    pre = pg.evaluate("() => { const pane = document.querySelector('.menu-pane[data-pane=\"bag\"]'); const cards = [...document.querySelectorAll('.bag-skin')]; return { n: cards.length, act: (document.querySelector('.bf-tab.active') || {}).dataset.bagfilter, st: Math.round(pane.scrollTop), tab: window.__SR.ui.bagMainTab, sh: pane.scrollHeight, ch: pane.clientHeight }; }")
    pg.evaluate("() => { const pane = document.querySelector('.menu-pane[data-pane=\"bag\"]'); pane.scrollTop = 420; }")
    pg.wait_for_timeout(200)
    pre2 = pg.evaluate("() => Math.round(document.querySelector('.menu-pane[data-pane=\"bag\"]').scrollTop)")
    pg.evaluate("() => { const c = document.querySelectorAll('.bag-skin')[12]; if (c) c.click(); }")
    pg.wait_for_timeout(450)
    vw = pg.evaluate("() => { const s = window.__SR.viewerState(); return { open: s.open, name: s.name, skin: s.skinId }; }")
    pg.evaluate("() => window.__SR.closeViewer()")
    pg.wait_for_timeout(450)
    post = pg.evaluate("() => { const pane = document.querySelector('.menu-pane[data-pane=\"bag\"]'); const cards = [...document.querySelectorAll('.bag-skin')]; return { n: cards.length, act: (document.querySelector('.bf-tab.active') || {}).dataset.bagfilter, st: Math.round(pane.scrollTop), tab: window.__SR.ui.bagMainTab, active: (document.querySelector('.bmt.active') || {}).dataset.bagmain, panels: [...document.querySelectorAll('[data-bagpanel]')].map((e) => e.dataset.bagpanel) }; }")
    pg.click('.bf-tab[data-bagfilter="r"]')
    pg.wait_for_timeout(400)
    rpre = pg.evaluate("() => ({ n: document.querySelectorAll('.bag-skin').length, act: (document.querySelector('.bf-tab.active') || {}).dataset.bagfilter })")
    pg.evaluate("() => { const c = document.querySelectorAll('.bag-skin')[2]; if (c) c.click(); }")
    pg.wait_for_timeout(450)
    pg.evaluate("() => window.__SR.closeViewer()")
    pg.wait_for_timeout(450)
    rpost = pg.evaluate("() => ({ n: document.querySelectorAll('.bag-skin').length, act: (document.querySelector('.bf-tab.active') || {}).dataset.bagfilter, tab: window.__SR.ui.bagMainTab, active: (document.querySelector('.bmt.active') || {}).dataset.bagmain })")
    check('H1 라켓 도감(31장, 스크롤 %d/%d) 스크롤 %d→%d · 카드[12] 탭 → 3D 뷰어(열림 %s · %s) → 닫기: 탭 %s(%s · 패널 %s) · 카드 %d장 · 필터 %s · 스크롤 %d 유지 · 필터 r: %d→%d장(%s→%s) · 탭 %s' % (
        pre['sh'], pre['ch'], pre2, post['st'], vw['open'], vw['name'], post['tab'], post['active'], post['panels'], post['n'], post['act'], post['st'], rpre['n'], rpost['n'], rpre['act'], rpost['act'], rpost['active']),
        pre['n'] == 31 and pre['sh'] > pre['ch'] and pre2 == 420 and vw['open'] is True and post['tab'] == 'racket' and post['active'] == 'racket' and post['panels'] == ['racket']
        and post['n'] == 31 and post['act'] == 'all' and post['st'] >= pre2 - 5
        and rpre['n'] == 6 and rpost['n'] == 6 and rpre['act'] == 'r' and rpost['act'] == 'r' and rpost['tab'] == 'racket' and rpost['active'] == 'racket',
        {'vw': vw, 'pre': pre, 'pre2': pre2, 'post': post, 'rpre': rpre, 'rpost': rpost})

    # 코트 탭에서 쇼케이스 3D 보기 → 닫기 → 코트 탭 유지
    pg.evaluate("() => { window.__SR.ui.bagMainTab = 'court'; window.__SR.ui.renderBag({ resetScroll: true }); }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => document.querySelector('.bset-actions .bset-btn.primary').click()")
    pg.wait_for_timeout(350)
    h2a = pg.evaluate("() => ({ open: window.__SR.viewerState().open, tab: window.__SR.ui.bagMainTab })")
    pg.evaluate("() => window.__SR.closeViewer()")
    pg.wait_for_timeout(350)
    h2b = pg.evaluate("() => ({ tab: window.__SR.ui.bagMainTab, active: (document.querySelector('.bmt.active') || {}).dataset.bagmain, panels: [...document.querySelectorAll('[data-bagpanel]')].map((e) => e.dataset.bagpanel), courts: document.querySelectorAll('.bag-outfit[data-court]').length })")
    check('H2 코트 탭 → 쇼케이스 3D 보기(뷰어 %s · 탭 %s) → 닫기 → 코트 탭 유지(%s · 활성 %s · 패널 %s · 코트 카드 %d)' % (
        h2a['open'], h2a['tab'], h2b['tab'], h2b['active'], h2b['panels'], h2b['courts']),
        h2a['open'] is True and h2a['tab'] == 'court' and h2b['tab'] == 'court' and h2b['active'] == 'court' and h2b['panels'] == ['court'] and h2b['courts'] == 3, {'a': h2a, 'b': h2b})

    # ---------- L. 관리자 인증 — .apk WebView(crypto.subtle 없음) 순수 JS SHA-256 폴백 + 코드 정규화 ----------
    pg.evaluate("() => { const S = window.__SR; S.ui.showPane('play'); S.toMenu(); S.step(0.08); }")
    adm = pg.evaluate("""async () => { const S = window.__SR; const inp = document.getElementById('admin-code'); const msg = document.getElementById('admin-msg');
      const tryCode = async (v) => { inp.value = v; const ok = await S.ui.adminLogin(); return { ok: !!ok, msg: msg.textContent, cls: msg.className, cleared: inp.value === '' }; };
      const out = { js: {}, subtle: {}, pure: {} };
      out.js.abc = S.ui._sha256Hex('abc'); out.js.empty = S.ui._sha256Hex(''); out.js.hangul = S.ui._sha256Hex('배드민턴');
      out.subtle.dashed = await tryCode('CS-ADMIN-8842');
      out.subtle.lower = await tryCode('cs-admin-8842');
      out.subtle.bare = await tryCode('CSADMIN8842');
      out.subtle.space = await tryCode('  cs admin 8842  ');
      out.subtle.wrong = await tryCode('CS-ADMIN-0000');
      out.subtle.wrong2 = await tryCode('CSADMIN');
      /* crypto.subtle 를 막은 Android .apk WebView 환경 재현 */
      const pdesc = Object.getOwnPropertyDescriptor(Crypto.prototype, 'subtle');
      try { Object.defineProperty(Crypto.prototype, 'subtle', { get() { return undefined; }, configurable: true }); } catch (e) {}
      try { Object.defineProperty(crypto, 'subtle', { get() { return undefined; }, configurable: true }); } catch (e) {}
      out.blocked = String(crypto.subtle);
      out.pure.dashed = await tryCode('CS-ADMIN-8842');
      out.pure.lower = await tryCode('cs-admin-8842');
      out.pure.bare = await tryCode('CSADMIN8842');
      out.pure.endash = await tryCode('CS\u2013ADMIN\u20138842');
      out.pure.emdash = await tryCode('CS\u2014ADMIN\u20148842');
      out.pure.space = await tryCode('CS ADMIN 8842');
      out.pure.spaceHy = await tryCode('  cs – admin — 8842  ');
      out.pure.wrong = await tryCode('CS-ADMIN-8843');
      out.pure.wrong2 = await tryCode('ADMIN');
      out.pure.empty = await tryCode('   ');
      if (pdesc) Object.defineProperty(Crypto.prototype, 'subtle', pdesc);
      try { delete crypto.subtle; } catch (e) {}
      out.restored = !!(crypto.subtle && typeof crypto.subtle.digest === 'function');
      return out; }""")
    def aok(x): return x['ok'] is True and '인증 성공' in (x['msg'] or '') and x['cleared'] is True
    def abad(x): return x['ok'] is False and '올바르지 않아요' in (x['msg'] or '') and x['cleared'] is False
    purePass = all(aok(adm['pure'][k]) for k in ('dashed', 'lower', 'bare', 'endash', 'emdash', 'space', 'spaceHy'))
    pureBad = all(abad(adm['pure'][k]) for k in ('wrong', 'wrong2')) and adm['pure']['empty']['ok'] is False and '입력해 주세요' in (adm['pure']['empty']['msg'] or '')
    subPass = all(aok(adm['subtle'][k]) for k in ('dashed', 'lower', 'bare', 'space'))
    subBad = all(abad(adm['subtle'][k]) for k in ('wrong', 'wrong2'))
    check('L1 관리자 인증(.apk WebView 대비) — 순수 JS SHA-256 벡터 abc/""/배드민턴 일치 %s · crypto.subtle 막힘(%s)에서도 정규화 7형식(CS-ADMIN-8842·소문자·CSADMIN8842·en/em dash·공백) 모두 인증 %s · 틀린 코드 3종 거절 %s · subtle 정상 경로 4형식 %s/거절 %s · 복원 %s' % (
        adm['js']['abc'] == 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad' and adm['js']['empty'] == 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855' and adm['js']['hangul'] == '6f5e74e44ac9373182e20b23b8c918cfce60799c02782f4a17658bc54f93704a',
        adm['blocked'], purePass, pureBad, subPass, subBad, adm['restored']),
        adm['js']['abc'] == 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad' and adm['js']['empty'] == 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'
        and adm['js']['hangul'] == '6f5e74e44ac9373182e20b23b8c918cfce60799c02782f4a17658bc54f93704a'
        and adm['blocked'] == 'undefined' and purePass and pureBad and subPass and subBad and adm['restored'] is True, adm)

    # ---------- I. 320×568 ----------
    errs2 = []
    pg3 = P.page(br, BASE, 320, 568, errs=errs2, tag='320')
    pg3.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.1);
      S.save.skins = { owned: ['aurora', 'emberSpark', 'flameStripe', 'frostIce', 'skyCloud', 'champion'] };
      S.save.equippedSkin = 'aurora'; S.save.coins = 300; S.save.keys = 0;
      S.save.profile.level = 12; S.save.profile.exp = 200;
      S.ui.bagTab = 'owned'; S.ui.bagMainTab = 'racket'; S.ui.refreshMenu(); S.ui.showPane('bag'); }""")
    pg3.wait_for_timeout(500)
    m3 = pg3.evaluate("""() => { const q = (s) => document.querySelector(s); const R = (e) => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; };
      const bs = [...document.querySelectorAll('.bmt')];
      const lv = q('#bag-lv'), bar = q('#bag-xp-fill').parentElement, txt = q('#bag-xp-txt');
      const over = [...document.querySelectorAll('#bag-body *')].filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && (r.right > innerWidth + 1 || r.left < -1); }).map((e) => e.tagName + '.' + String(e.className).slice(0, 20));
      return { sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, set: R(q('#bag-set')), xp: R(q('#bag-xp')),
        tabs: { tops: [...new Set(bs.map((b) => Math.round(b.getBoundingClientRect().top)))], ws: bs.map((b) => Math.round(b.getBoundingClientRect().width)), clip: bs.filter((b) => b.scrollWidth > b.clientWidth + 1).length },
        lvTxt: lv.textContent, lvClip: lv.scrollWidth > lv.clientWidth + 1, txt: txt.textContent, txtClip: txt.scrollWidth > txt.clientWidth + 1,
        barW: Math.round(bar.getBoundingClientRect().width), gap1: Math.round(lv.getBoundingClientRect().right - bar.getBoundingClientRect().left), gap2: Math.round(bar.getBoundingClientRect().right - txt.getBoundingClientRect().left),
        fill: q('#bag-xp-fill').style.width, xpIn: lv.getBoundingClientRect().left >= q('#bag-set').getBoundingClientRect().left && txt.getBoundingClientRect().right <= q('#bag-set').getBoundingClientRect().right,
        slots: [...document.querySelectorAll('.bset-slot')].map((b) => ({ clip: b.scrollWidth > b.clientWidth + 1, r: R(b) })), btns: [...document.querySelectorAll('.bset-actions .bset-btn')].map((b) => R(b)),
        nameClip: q('.bset-name').scrollWidth > q('.bset-name').clientWidth + 1, over: over.slice(0, 5), cards: document.querySelectorAll('.bag-skin').length,
        firstCard: document.querySelector('.bag-skin') ? R(document.querySelector('.bag-skin')) : null,
        setH: Math.round(q('#bag-set').getBoundingClientRect().height) }; }""")
    pg3.wait_for_timeout(200)
    ok_320 = shot(pg3, OUT + '/v12869-bag-320.png')
    check('I1 320×568 라켓 탭·쇼케이스 — 넘침 %d/%d · 세트 %s(높이 %d) · 4탭 한 줄(top %s)·균등폭 %s·잘림 %d · LV "%s"(clip %s) · EXP "%s"(clip %s) %s · 바 폭 %d · 배지↔바↔수치 겹침 %d/%d · 세트 안 %s · 슬롯 잘림 %s · 버튼 2개 화면 안 %s · 이름 clip %s · 화면밖 %s · 카드 %d장(첫 y %s) · 캡처 %s' % (
        m3['sw'], m3['cw'], m3['set'], m3['setH'], m3['tabs']['tops'], m3['tabs']['ws'], m3['tabs']['clip'], m3['lvTxt'], m3['lvClip'], m3['txt'], m3['txtClip'], m3['fill'], m3['barW'],
        m3['gap1'], m3['gap2'], m3['xpIn'], m3['slots'], m3['btns'], m3['nameClip'], m3['over'], m3['cards'], m3['firstCard'], ok_320),
        m3['sw'] <= m3['cw'] + 1 and m3['set'][0] >= 0 and m3['set'][2] <= 320 and len(m3['tabs']['tops']) == 1 and max(m3['tabs']['ws']) - min(m3['tabs']['ws']) <= 1 and m3['tabs']['clip'] == 0
        and m3['lvTxt'] == 'LV.12' and m3['lvClip'] is False and m3['txt'] == '200 / 645 EXP' and m3['txtClip'] is False and m3['fill'] == '31%'
        and m3['barW'] >= 40 and m3['gap1'] <= 0 and m3['gap2'] <= 0 and m3['xpIn'] is True
        and all(not s['clip'] for s in m3['slots']) and all(b[0] >= 0 and b[2] <= 320 for b in m3['btns']) and m3['nameClip'] is False and m3['over'] == []
        and m3['cards'] == 6 and m3['firstCard'] and m3['firstCard'][3] <= 568 and ok_320, m3)

    # 320 각 탭 넘침 0 + Lv.100 MAX
    t320 = {}
    for t in ('skill', 'court', 'gut'):
        pg3.evaluate("(t) => { document.querySelector('#bag-body [data-bagmain=\"' + t + '\"]').click(); }", t)
        pg3.wait_for_timeout(300)
        t320[t] = pg3.evaluate("""() => { const over = [...document.querySelectorAll('#bag-body *')].filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && (r.right > innerWidth + 1 || r.left < -1); }).map((e) => e.tagName + '.' + String(e.className).slice(0, 22));
          return { sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, over: over.slice(0, 5), tab: window.__SR.ui.bagMainTab,
            rows: document.querySelectorAll('.bsk-row').length, courts: document.querySelectorAll('.bag-outfit[data-court]').length, gut: !!document.getElementById('bag-gut') }; }""")
    pg3.evaluate("() => { const S = window.__SR; S.save.profile.level = 100; S.save.profile.exp = 10448; S.ui.renderBag(); }")
    pg3.wait_for_timeout(250)
    mx = pg3.evaluate("""() => { const lv = document.getElementById('bag-lv'), txt = document.getElementById('bag-xp-txt'), f = document.getElementById('bag-xp-fill');
      return { lv: lv.textContent, txt: txt.textContent, w: f.style.width, cls: document.getElementById('bag-xp').className, lvClip: lv.scrollWidth > lv.clientWidth + 1, txtClip: txt.scrollWidth > txt.clientWidth + 1,
        sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    check('I2 320×568 각 탭 — 스킬(%d행·넘침 %d/%d·밖 %s) · 코트(%d장·넘침 %d/%d·밖 %s) · 거트(%s·넘침 %d/%d·밖 %s) · Lv.100 만렙 "%s" "%s" %s(%s) 잘림 %s/%s · 넘침 %d/%d' % (
        t320['skill']['rows'], t320['skill']['sw'], t320['skill']['cw'], t320['skill']['over'], t320['court']['courts'], t320['court']['sw'], t320['court']['cw'], t320['court']['over'],
        t320['gut']['gut'], t320['gut']['sw'], t320['gut']['cw'], t320['gut']['over'], mx['lv'], mx['txt'], mx['w'], mx['cls'], mx['lvClip'], mx['txtClip'], mx['sw'], mx['cw']),
        t320['skill']['tab'] == 'skill' and t320['skill']['rows'] == 4 and t320['skill']['sw'] <= t320['skill']['cw'] + 1 and t320['skill']['over'] == []
        and t320['court']['tab'] == 'court' and t320['court']['courts'] == 3 and t320['court']['sw'] <= t320['court']['cw'] + 1 and t320['court']['over'] == []
        and t320['gut']['tab'] == 'gut' and t320['gut']['gut'] is True and t320['gut']['sw'] <= t320['gut']['cw'] + 1 and t320['gut']['over'] == []
        and mx['lv'] == 'LV.100' and mx['txt'] == 'MAX' and mx['w'] == '100%' and 'max' in mx['cls'].split() and mx['lvClip'] is False and mx['txtClip'] is False and mx['sw'] <= mx['cw'] + 1,
        {'skill': t320['skill'], 'court': t320['court'], 'gut': t320['gut'], 'mx': mx})

    # ---------- J. 콘솔 ----------
    alle = errs + errs2
    kr = pg.evaluate("""() => { const out = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { if (/[\\uFFFD]/.test(n.nodeValue || '')) out.push((n.parentElement && n.parentElement.className || '') + ':' + n.nodeValue.slice(0, 20)); } return out.slice(0, 4); }""")
    check('J1 콘솔 오류·페이지 예외 0 (390 · 320) · 한글 깨짐 0', len(alle) == 0 and len(kr) == 0, {'errs': alle[:5], 'kr': kr})

    # ---------- K. 캡처 ----------
    caps = ['v12869-bag-racket-390.png', 'v12869-bag-skill-390.png', 'v12869-bag-court-390.png', 'v12869-bag-gut-390.png', 'v12869-bag-320.png']
    sizes = {c: (os.path.getsize(OUT + '/' + c) if os.path.exists(OUT + '/' + c) else 0) for c in caps}
    check('K1 캡처 5종 저장 — %s' % sizes, all(v > 12000 for v in sizes.values()) and ok_racket and ok_skill and ok_court and ok_gut and ok_320, sizes)
    br.close()

summary = {'version': 'v' + VER, 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps(summary, ensure_ascii=False))
sys.exit(1 if fails else 0)
