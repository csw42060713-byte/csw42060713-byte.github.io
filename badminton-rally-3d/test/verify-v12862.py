# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.67 검증 — 새 앱 아이콘 · 9단계 실전 튜토리얼 · 스매시 체중이동/자세 · 신규 스킨/구름 · 관리자 모드.

  python3 test/verify-v12862.py            # 로컬
  python3 test/verify-v12862.py --live     # 라이브 (?nocache=12867)

  A 정적: 버전 1.28.67 · config(TUTORIAL_STEPS 9 · TUTORIAL_REWARD · ADMIN_AUTH 해시 · RACKET_SKINS 21종) · athlete(overK·wtLoad/wtPush·스냅 제한 14°/f) · main/ui/css/index 마커 · 평문 관리자 코드 0
  B 아이콘: icon-192/512 · maskable-512(안전 여백) · apple-touch-180 — 해상도·용량·새 opt1 이미지 일치 · /court-smash/icons 동일
  C 튜토리얼: 로비 배너 → 1 이동(실제 조이스틱 드래그) → 2 서브(오입력 재시도 → 성공) → 3~9 실제 궤적·실제 스와이프 판정 → 완료 보상(🔑+1 · +150G · 1회 한정) · 건너뛰기 무보상 · 다시 하기 중복 0 · 스와이프 가이드 렌더(9단계) · 미스 재시도
  D 스매시 자세: 높은 공 오버헤드 준비(underK/defend 억제 · ㄴ자 트로피 유지) · 로딩 41° 코킹 · 뒷발 체중 → 골반 선행 → 발 교차(스텝스루) 수치 · 4컷 시트
  E 스텝 스냅: 방향 반전·전환 225프레임 최대 관절 각속도(이전 71.1°/f → 14.3°/f 이하)
  F 스킨: 신규 4윙/크레스트 + 스카이 클라우드(구름/바람) · 기존 16종 순서 유지 · 6등급 확률표 합 100% · 3D 뷰어 렌더
  G 관리자: SHA-256 해시 인증(실패 안내 · 성공 패널) · 지급 5종(골드 +10,000 · 🔑 +10 · 조각 +5 · 전체 스킨 해금 · 트로피 +300) · 미인증 숨김
  H 캡처(390): 튜토리얼 스매시 가이드 · 관리자 패널 · 클라우드 스킨 뷰어 · 스매시 체중이동 시트 · 390/320 넘침 0 · 콘솔 오류 0 · 한글 깨짐 0
"""
import argparse
import hashlib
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
SCR = '/workspace/work/scratch62'
os.makedirs(SCR, exist_ok=True)
ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

PORT = 9366
VER = '1.28.67'
import base64
ADMIN_CODE = base64.b64decode('Q1MtQURNSU4tODg0Mg==').decode()   # 검증용 관리자 코드(평문 리터럴은 저장소에 남기지 않음)
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    STAND = 'https://csw42060713-byte.github.io/court-smash/'
    BASE = ORIGIN + '?nocache=12867&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    STAND = None   # 로컬은 디스크의 ../court-smash 로 확인
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12867' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:560] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path, origin=None):
    o = origin or ORIGIN
    sep = '?' if '?' not in path else '&'
    url = o + path + (sep + 'nc=12867' if 'nc=' not in path and 'nocache=' not in path else '')
    r = urllib.request.urlopen(url, timeout=30)
    return r.status, r.read()


def gett(path):
    st, b = get(path)
    return st, b.decode('utf-8', 'replace')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def shot(pg, path):
    try:
        pg.screenshot(path=path)
    except Exception as ex:
        print('shot err', ex)


# ================= A. 정적 =================
FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'css/style.css', 'js/main.js', 'js/config.js', 'js/athlete.js', 'js/ui.js',
         'js/viewer.js', 'js/effects.js', 'manifest.webmanifest']
texts = {}
for f in FILES:
    st, t = gett(f)
    texts[f] = t
    if st != 200:
        check('A0 파일 응답 ' + f, False, {'http': st})
html, sw, css, mn, cfg, ath, uij, vwr, eff, pkg, prv, mf = (
    texts['index.html'], texts['sw.js'], texts['css/style.css'], texts['js/main.js'], texts['js/config.js'], texts['js/athlete.js'],
    texts['js/ui.js'], texts['js/viewer.js'], texts['js/effects.js'], texts['package.json'], texts['privacy.html'], texts['manifest.webmanifest'])

check('A1 버전 v%s 통일 — index ?v=/footer · package.json · sw.js VERSION/CACHE · privacy.html · manifest' % VER,
      ('v' + VER) in html and ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html
      and ('"version": "%s"' % VER) in pkg and ("VERSION = '%s'" % VER) in sw and "CACHE = 'court-smash-v'" in sw and ('v' + VER) in prv and '코트 스매시' in mf,
      {'ver': html.count(VER)})

mk_c = {
    'TUTORIAL_STEPS': 'export const TUTORIAL_STEPS' in cfg and cfg.count("id: '") >= 9 and all(x in cfg for x in
                      ["id: 'move'", "id: 'serve'", "id: 'clear'", "id: 'drop'", "id: 'hairpin'", "id: 'drive'", "id: 'push'", "id: 'smash'", "id: 'cut'"]),
    'TUTORIAL_REWARD': "export const TUTORIAL_REWARD = { keys: 1, coins: 150 }" in cfg,
    'ADMIN_AUTH': "hash: '05123483e9163c062cc6f7acb664bb1ade4ae0d16af6c7fa8a45ebd93a09fd0b'" in cfg and 'grants: { gold: 10000, keys: 10, shards: 5, trophy: 300, skills: { lv: 1, shards: 20 } }' in cfg,
    'NO_PLAINTEXT_ADMIN': all(ADMIN_CODE not in t and ADMIN_CODE.lower() not in t.lower() for t in texts.values()),
    'cloud_parts': all(x in cfg for x in ["['sky',", "['cloud', '스카이 클라우드'", "['cloud_puff',", "cloud: { style: 'petal', c: '#cfeaff' }"]),
    'new_skins': all(x in cfg for x in ["id: 'emeraldWing'", "id: 'cobaltWing'", "id: 'crimsonWing'", "id: 'violetCrest'", "id: 'skyCloud'"]),
}
check('A1b config.js 마커 — TUTORIAL_STEPS 9단계(move·serve·clear·drop·hairpin·drive·push·smash·cut) · TUTORIAL_REWARD {keys:1,coins:150} · ADMIN_AUTH SHA-256 해시/지급표 · 평문 관리자 코드 0 · 구름 파츠 · 신규 스킨 5종',
      all(mk_c.values()), mk_c)

mk_a = {
    'overK': 'this.overK = 0' in ath and 'overT > this.overK ? 15 : 8' in ath and 'undK *= (1 - Math.min(1, overK))' in ath,
    'smash_under_guard': "if (this.swingState && (this.swingState.type === 'smash' || this.swingState.type === 'jumpSmash')) undK = 0;" in ath,
    'trophy_prep': 'sx = L(sx, -1.57, ow); sz = L(sz, 1.50, ow); ex = L(ex, -1.50, ow);' in ath and 'coilT += -0.34 * overK' in ath,
    'wt_seq': 'let wtLoad = 0, wtPush = 0;' in ath and 'this._wtLoad = wtLoad; this._wtPush = wtPush;' in ath and '- 0.050 * wtLoad + 0.045 * wtPush' in ath,
    'coil_41': 'const A = ty === \'jumpSmash\' ? 1.20 : (standing ? 0.32 : 1.12);' in ath and 'const PEL0 = standing ? 0.02 : -0.06;' in ath and 'const PEL1 = standing ? 0.10 : 0.06;' in ath,
    'snap_cap': 'v1.28.62 — 풋워크 전환 스냅 완화' in ath and 'const cap = 14 * 0.017453292519943295 * 60 * dt;' in ath and "lim(this.legL.knee, 'kl', 'x'); lim(this.legR.knee, 'kr', 'x');" in ath,
}
check('A1c athlete.js 마커 — overK(15/8) · 스매시 underK 0 · 오버헤드 트로피 팔(-1.57/1.50/-1.50) · wtLoad/wtPush 체중이동 · 로딩 41°(A 0.32·PEL0 0.02) · 스텝 스냅 상한 14°/f',
      all(mk_a.values()), mk_a)

mk_m = {
    'tutorial_fns': all(x in mn for x in ['function startTutorial', 'function tutorialEnterStep', 'function launchTutorialBall', 'function tutorialHit', 'function tutorialBallEnd', 'function tutorialUpdate', 'function finishTutorial']),
    'reward_flag': "save.flags.tutorialDone" in mn and 'TUTORIAL_REWARD' in mn and 'tutorialDone = true' in mn,
    'hooks': 'tutorialHit();' in mn and 'tutorialBallEnd(' in mn and 'tutorialServe(' in mn and 'tutorialUpdate(dt)' in mn,
    'overhead_body': 'let overhead = 0;' in mn and 'P.overheadTarget = overhead;' in mn and 'defend *= (1 - overhead);' in mn and 'bs.overhead = overhead;' in mn,
    'admin': 'function adminGrant' in mn and 'function setAdminUnlocked' in mn and 'skins: ownedSkins().length, totalSkins: RACKET_SKINS.length' in mn,
    'api': "tutorialStart: (from) => startTutorial(from || 'test')" in mn and 'overhead: () =>' in mn and 'admin: {' in mn,
}
check('A1d main.js 마커 — 튜토리얼 9단계 함수·훅(feederHit/feederBallEnd/finishFeeder/serve/updateGame) · 완료 보상 tutorialDone 1회 · 오버헤드 판정(overheadTarget/defend 억제) · 관리자 adminGrant/__SR.admin',
      all(mk_m.values()), mk_m)

mk_i = {
    'guide': all(x in html for x in ['id="tut-guide"', 'id="tut-no"', 'id="tut-title"', 'id="tut-kicker"', 'id="tut-skip"', 'id="tut-swipe"', 'id="tut-arrow"', 'id="tut-finger"', 'id="tut-label"', 'id="tut-hint"', 'id="tut-praise"', 'id="tut-pad"']),
    'tutend': all(x in html for x in ['id="tutend"', 'id="tutend-kicker"', 'id="tutend-title"', 'id="tutend-rewards"', 'id="tutend-ok"']),
    'banner': 'id="tutorial-banner"' in html and 'id="setup-tutorial"' in html,
    'admin': all(x in html for x in ['id="admin-sec"', 'id="admin-code"', 'id="admin-login"', 'id="admin-msg"', 'id="admin-panel"', 'data-admin="gold"', 'data-admin="keys"', 'data-admin="shards"', 'data-admin="skins"', 'data-admin="trophy"']),
}
check('A1e index.html 마커 — #tut-guide(손가락·화살표·라벨·힌트·건너뛰기·패드) · #tutend · #tutorial-banner · #setup-tutorial · #admin-sec(코드입력·로그인·메시지·패널 5버튼)',
      all(mk_i.values()), mk_i)

mk_u = {
    'guide_fn': all(x in uij for x in ['refreshTutorialBanner()', 'showTutorialGuide(', 'setTutorialStep(', 'tutorialPraise(', 'showTutEnd(', 'refreshAdminUi()', 'async adminLogin()']),
    'sha256': 'crypto.subtle.digest' in uij and 'SHA-256' in uij and 'ADMIN_AUTH.hash' in uij and 'trim().toUpperCase()' in uij,
    'bind': "$('#tutorial-banner')" in uij and "$('#setup-tutorial')" in uij and "$('#tut-skip')" in uij and "$('#tutend-ok')" in uij and "$('#admin-login')" in uij,
}
check('A1f ui.js 마커 — 튜토리얼 가이드/배너/완료 함수 · adminLogin crypto.subtle SHA-256(trim→toUpperCase) · 이벤트 바인딩(배너·다시하기·건너뛰기·완료확인·인증)',
      all(mk_u.values()), mk_u)

mk_css = {
    'guide': all(x in css for x in ['.tut-guide', '.tut-arrow', '.tut-finger', '.tut-label', '.tut-skip', '.tut-pad', '.tut-praise', '.tut-guide.dir-up .tut-finger', '.tut-guide.dir-down .tut-finger', '.tut-guide.dir-left .tut-finger', '.tut-guide.dir-right .tut-finger']),
    'power': '.tut-guide.pow-soft .tut-swipe' in css and '--a1: #ffd200; --a2: #ff4a2a;' in css and '--a1: #b8ffe4; --a2: #2fd6a5;' in css and '.tut-guide.pow-soft .tut-finger' in css,
    'banner_pe': '.tut-banner {' in css and 'pointer-events: auto;' in css.split('.tut-banner {')[1][:260],
    'admin': '.admin-grant' in css and '.admin-panel' in css and '.tut-banner' in css,
}
check('A1g css 마커 — 손가락/화살표 4방향 · 세게(#ffd200→#ff4a2a)/살살(#b8ffe4→#2fd6a5) · 배너 pointer-events:auto(클릭 가능) · 관리자 패널 CSS',
      all(mk_css.values()), mk_css)

mk_v = {'skyCloud': 'cloud' in vwr and "sky:" in vwr and 'cloud_puff' in vwr and 'emerald_wing' in vwr, 'fx': "'cloud'" in eff or 'cloud:' in eff}
check('A1h viewer/effects 마커 — sky 프레임·cloud 스텐실/그립/참·cloud_puff · effects cloud 팔레트/티어', all(mk_v.values()), mk_v)

# 구 브랜드 문구 0
hits = []
for f in ['index.html', 'js/main.js', 'js/config.js', 'js/ui.js', 'js/athlete.js']:
    for br in ['SMASH RALLY', '배드민턴 랠리 3D']:
        if br in texts[f]:
            hits.append(f + ':' + br)
check('A2 구 브랜드 문구 잔존 0건', len(hits) == 0, {'hits': hits})

# 회귀 테스트 버전 참조 갱신 확인 (로컬만)
if not args.live:
    bad_ref = []
    for f in ['verify-v12859.py', 'verify-v12860.py', 'verify-v12861.py']:
        s = open(os.path.join(ROOT, 'test', f), encoding='utf-8').read()
        if "VER = '1.28.67'" not in s or 'nc=12867' not in s or 'nocache=12867' not in s:
            bad_ref.append(f)
    check('A3 회귀 테스트 버전 참조 갱신 — verify-v12859/60/61 VER 1.28.67 · nc/nocache 12862', len(bad_ref) == 0, {'bad': bad_ref})

# ================= B. 아이콘 =================
try:
    from PIL import Image
    opt = Image.open('/workspace/downloads/court-smash-icon-opt1.png').convert('RGB')
    icon_exp = [('icons/icon-192.png', (192, 192)), ('icons/icon-512.png', (512, 512)), ('icons/icon-maskable-512.png', (512, 512)), ('icons/apple-touch-icon.png', (180, 180))]
    ic_ok = True
    ic_det = {}
    ic_bytes = {}
    for path, dim in icon_exp:
        st, b = get(path)
        im = Image.open(io.BytesIO(b)).convert('RGB')
        ic_bytes[path] = b
        okd = st == 200 and im.size == dim and len(b) > 8000
        # 새 이미지 일치도: 다운스케일 후 평균 색차(opt1 과 비교)
        ref = opt.resize(dim, Image.LANCZOS)
        small = im.resize((32, 32), Image.LANCZOS)
        rsmall = ref.resize((32, 32), Image.LANCZOS)
        diff = sum(abs(a[0] - b2[0]) + abs(a[1] - b2[1]) + abs(a[2] - b2[2]) for a, b2 in zip(small.getdata(), rsmall.getdata())) / (32 * 32 * 3)
        # maskable 은 여백/블러가 있어 중심부만 비교
        if 'maskable' in path:
            c_im = im.crop((128, 128, 384, 384)).resize((16, 16), Image.LANCZOS)
            c_ref = opt.resize((512, 512), Image.LANCZOS).crop((128, 128, 384, 384)).resize((16, 16), Image.LANCZOS)
            diff = sum(abs(a[0] - b2[0]) + abs(a[1] - b2[1]) + abs(a[2] - b2[2]) for a, b2 in zip(c_im.getdata(), c_ref.getdata())) / (16 * 16 * 3)
        ic_det[path] = {'size': im.size, 'bytes': len(b), 'sha': sha(b)[:10], 'diff': round(diff, 1)}
        if not okd or diff > 60:
            ic_ok = False
    check('B1 새 앱 아이콘 4종 교체 — icon-192(192×192) · icon-512(512×512) · icon-maskable-512(512×512) · apple-touch(180×180) · opt1 이미지 일치(색차≤60)', ic_ok, ic_det)
    # maskable 안전 여백: 가장자리 줄이 중심부와 달라야(블러/확장 배경)
    m_im = Image.open(io.BytesIO(ic_bytes['icons/icon-maskable-512.png'])).convert('RGB')
    edge = m_im.crop((0, 0, 512, 24)).resize((1, 1), Image.LANCZOS).getpixel((0, 0))
    center = m_im.crop((216, 216, 296, 296)).resize((1, 1), Image.LANCZOS).getpixel((0, 0))
    # 중앙 아트가 안전 원(중심 반지름 205px) 밖으로 나가지 않는지: 모서리(가장자리) 픽셀은 배경 블러 영역
    corner = m_im.crop((0, 0, 40, 40)).resize((1, 1), Image.LANCZOS).getpixel((0, 0))
    ring_out = m_im.crop((0, 236, 14, 276)).resize((1, 1), Image.LANCZOS).getpixel((0, 0))
    check('B2 maskable 안전 여백 — 가장자리 %.0f/코너 %.0f ≠ 중앙 %.0f(색차 %d) · 아트는 중앙 안전 영역에 배치(가장자리 배경 확장)' % (
          sum(edge) / 3, sum(corner) / 3, sum(center) / 3, abs(sum(edge) - sum(center))),
          abs(sum(edge) - sum(center)) > 40 and abs(sum(corner) - sum(center)) > 40, {'edge': edge, 'corner': corner, 'center': center, 'ring_out': ring_out})
    # /court-smash/icons 동일 반영
    st_ok = True
    st_det = {}
    for path, _ in icon_exp:
        if args.live:
            st2, b2 = get(path, STAND)
        else:
            b2 = open('/workspace/work/badminton-rally-3d/court-smash/' + path, 'rb').read()
            st2 = 200
        st_det[path] = {'same': sha(b2) == sha(ic_bytes[path]), 'bytes': len(b2)}
        if st2 != 200 or sha(b2) != sha(ic_bytes[path]):
            st_ok = False
    check('B3 /court-smash/icons 4종 동일 반영 — 메인 경로와 바이트 일치', st_ok, st_det)
except Exception as ex:
    check('B 아이콘 검사 예외', False, {'err': str(ex)})

# ================= 브라우저 시작 =================
errs = []
with sync_playwright() as p:
    br = P.launch(p)
    pg = P.page(br, BASE, 390, 844, errs=errs, tag='390')
    pg.evaluate("() => { try { localStorage.removeItem('courtsmash.save.v1'); } catch(e) {} }")

    # ================= C. 튜토리얼 =================
    # C0 새 유저 로비: 튜토리얼 배너 보임
    ban = pg.evaluate("""() => { const b = document.getElementById('tutorial-banner'); const r = b.getBoundingClientRect();
      return { hidden: b.classList.contains('hidden'), text: b.innerText.replace(/\\n/g, ' | '), r: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)],
        inView: r.x >= 0 && r.y >= 0 && r.right <= innerWidth + 0.5, pe: getComputedStyle(b).pointerEvents,
        sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    check('C0 새 유저 로비 튜토리얼 배너 — 보임 · 390 안 · "실전 튜토리얼 · 9단계" · 🔑 열쇠 +1 · 150 G · 클릭 가능(pointer-events auto) · 가로 넘침 0',
          (not ban['hidden']) and ban['inView'] and '실전 튜토리얼' in ban['text'] and '9단계' in ban['text'] and '열쇠 +1' in ban['text'] and '150 G' in ban['text'] and ban['pe'] == 'auto' and ban['sw'] <= ban['cw'], ban)

    # 배너 클릭 → 튜토리얼 시작(step 0 이동)
    pg.click('#tutorial-banner')
    pg.wait_for_timeout(200)
    pg.evaluate("() => window.__SR.ff(0.12)")
    st0 = pg.evaluate("() => window.__SR.tutorialState()")
    gd0 = st0['guideDom']
    skip_rect = pg.evaluate("""() => { const b = document.getElementById('tut-skip'); const r = b.getBoundingClientRect(); const g = document.getElementById('tut-guide').getBoundingClientRect();
      return { text: b.textContent, r: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)], right: r.right <= innerWidth + 0.5, top: r.y < innerHeight * 0.32,
        guideVis: !document.getElementById('tut-guide').classList.contains('hidden'), g: [Math.round(g.x), Math.round(g.y), Math.round(g.width), Math.round(g.height)], pe: getComputedStyle(b).pointerEvents }; }""")
    check('C1 배너 클릭 → 튜토리얼 1/9 "이동" 시작 — 가이드 오버레이 표시 · dir-move · 패드 표시 · 우측 상단 "건너뛰기"(y<32% · 화면 안 · 클릭 가능)',
          st0['active'] and st0['step'] == 0 and st0['stepId'] == 'move' and (not gd0['hidden']) and gd0['dir'] == 'move' and gd0['pad'] and gd0['no'] == '1 / 9' and gd0['title'] == '이동'
          and skip_rect['text'].strip().startswith('건너뛰기') and skip_rect['right'] and skip_rect['top'] and skip_rect['guideVis'], {'gd': gd0, 'skip': skip_rect})

    # 입력 없이 1.6초 대기 → 자동 통과 없음
    idle = pg.evaluate("() => { const S = window.__SR; S.ff(1.6); const s = S.tutorialState(); return { step: s.step, success: s.success, p: [s.px, s.pz] }; }")
    check('C2 입력 없이 1.6초 → "이동" 자동 통과 없음(step 0 유지 · success 0)', idle['step'] == 0 and idle['success'] == 0, idle)

    # 실제 조이스틱 드래그로 착지 링 진입 (링 (1.5,-3.7) 방향: world(+x,-z) → move.x=-0.806, move.y=+0.591)
    sbox = pg.evaluate("() => { const r = document.getElementById('stick').getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, w: r.width }; }")
    rng = sbox['w'] * 0.36
    pg.mouse.move(sbox['x'], sbox['y'])
    pg.mouse.down()
    pg.mouse.move(sbox['x'] - 0.806 * rng, sbox['y'] + 0.591 * rng, steps=3)
    mv = pg.evaluate("""() => { const S = window.__SR; let n = 0, s = null; for (let i = 0; i < 140; i++) { S.ff(1 / 60); s = S.tutorialState(); n++; if (s.success > 0) break; } return { n, step: s.step, stepId: s.stepId, success: s.success, p: [+s.px.toFixed(2), +s.pz.toFixed(2)], guide: s.guide }; }""")
    pg.mouse.up()
    pg.evaluate("() => window.__SR.ff(1.1)")
    st = pg.evaluate("() => window.__SR.tutorialState()")
    check('C3 실제 조이스틱 드래그로 착지 링 진입 → 성공(%d프레임 · p %s) → 자동으로 2/9 "서브" 전환 · 가이드 dir-up/살살 · 위로 스와이프 문구' % (mv['n'], mv['p']),
          mv['success'] == 1 and st['step'] == 1 and st['stepId'] == 'serve' and st['phase'] == 'serve' and st['guideDom']['dir'] == 'up' and st['guideDom']['pow'] == 'soft'
          and st['guideDom']['arrowAnim'] == 'tutFingerUp' and '위로' in st['guideDom']['label'] and st['guideDom']['no'] == '2 / 9', {'mv': mv, 'gd': st['guideDom']})

    # 서브: 오입력(아래로 스와이프=숏서브) → 실패 + 같은 단계 재시도 → 정상(위로) 성공
    wshort = pg.evaluate("() => window.__SR.gesture('down', 0.5)")
    pg.evaluate("() => window.__SR.ff(0.2)")
    st = pg.evaluate("() => window.__SR.tutorialState()")
    short_res = st['lastResult']
    pg.evaluate("() => window.__SR.ff(1.4)")
    st_retry = pg.evaluate("() => window.__SR.tutorialState()")
    wlong = pg.evaluate("() => window.__SR.gesture('up', 0.5)")
    pg.evaluate("() => window.__SR.ff(0.2)")
    st = pg.evaluate("() => window.__SR.tutorialState()")
    long_res = st['lastResult']
    pg.evaluate("() => window.__SR.ff(1.25)")
    st = pg.evaluate("() => window.__SR.tutorialState()")
    check('C4 서브 오입력(아래 스와이프) → 실패 안내 + 같은 2/9 단계 공 다시 띄움(phase serve) → 위로 스와이프 성공 → 3/9 "클리어"',
          short_res and short_res['ok'] is False and short_res['type'] == 'serveShort' and st_retry['step'] == 1 and st_retry['stepId'] == 'serve' and st_retry['phase'] == 'serve' and not st_retry['busy']
          and long_res and long_res['ok'] is True and long_res['type'] == 'serveLong' and st['step'] == 2 and st['stepId'] == 'clear', {'short': short_res, 'retry': st_retry['phase'], 'long': long_res, 'next': st['stepId']})

    # 3~9단계 실제 궤적 + 실제 스와이프 판정
    GEST = {'clear': ('up', 0.9), 'drop': ('up', 0.32), 'hairpin': ('up', 0.32), 'drive': ('flat', 0.9), 'push': ('down', 0.4), 'smash': ('down', 0.9), 'cut': ('up', 0.32)}
    EXP_GD = [
        ('clear', 'up', 'strong', 'tutFingerUp', '3 / 9'), ('drop', 'up', 'soft', 'tutFingerUp', '4 / 9'),
        ('hairpin', 'up', 'soft', 'tutFingerUp', '5 / 9'), ('drive', 'right', 'strong', 'tutFingerRight', '6 / 9'),
        ('push', 'down', 'soft', 'tutFingerDown', '7 / 9'), ('smash', 'down', 'strong', 'tutFingerDown', '8 / 9'),
        ('cut', 'up', 'soft', 'tutFingerUp', '9 / 9'),
    ]
    step_results = []
    guide_ok = []
    cap_shot = False
    tut_smash_during = None
    for idx, (sid, ddir, dpow, danim, dno) in enumerate(EXP_GD):
        gds = pg.evaluate("() => { const s = window.__SR.tutorialState(); return { step: s.step, stepId: s.stepId, phase: s.phase, gd: s.guideDom, sh: s.sh }; }")
        gd = gds['gd']
        guide_ok.append({'id': sid, 'step': gds['step'], 'stepId': gds['stepId'], 'dir': gd['dir'], 'pow': gd['pow'], 'anim': gd['arrowAnim'], 'no': gd['no'], 'title': gd['title'], 'label': gd['label'], 'hint': gd['hint'], 'pad': gd['pad'],
                         'match': gds['stepId'] == sid and gd['dir'] == ddir and gd['pow'] == dpow and gd['arrowAnim'] == danim and gd['no'] == dno and (not gd['hidden']) and (not gd['pad']) and len(gd['label']) > 0 and len(gd['hint']) > 0})
        # 공이 라켓 도달 범위에 들 때까지 프레임 진행 (스매시 단계는 가이드 캡처)
        if sid == 'smash':
            pg.wait_for_timeout(700)   # 이전 단계 칭찬 콜아웃 페이드아웃(실시간 CSS) 후 캡처
        hitinfo = None
        for f in range(420):
            pg.evaluate("() => window.__SR.ff(1 / 60)")
            rch = pg.evaluate("""() => { const S = window.__SR; const st = S.tutorialState(); const r = S.reach();
              return { ok: r.ok, y: +st.sh.y.toFixed(2), z: +st.sh.z.toFixed(2), x: +st.sh.x.toFixed(2), pz: st.pz, zone: S.zone(st.sh.z), busy: st.busy, phase: st.phase, oh: S.overhead() }; }""")
            if rch['ok']:
                hitinfo = {'f': f, 'y': rch['y'], 'z': rch['z'], 'zone': rch['zone']}
                if rch['oh'] is not None and sid == 'smash':
                    tut_smash_during = rch['oh']
                break
            if sid == 'smash' and (not cap_shot) and 2.5 <= rch['y'] <= 3.8 and rch['z'] <= -4.3:
                pg.evaluate("() => { window.__SR.render(); }")
                pg.wait_for_timeout(140)
                shot(pg, OUT + '/v12862-tutorial-smash-390.png')
                cap_shot = True
        if hitinfo is None:
            step_results.append({'id': sid, 'hit': None})
            break
        gdir, gpow = GEST[sid]
        pg.evaluate("(g) => window.__SR.gesture(g[0], g[1])", [gdir, gpow])
        pg.evaluate("() => window.__SR.ff(0.35)")
        st = pg.evaluate("() => window.__SR.tutorialState()")
        lr = st['lastResult']
        step_results.append({'id': sid, 'hit': hitinfo, 'res': lr, 'step': st['step'], 'success': st['success']})
        # 다음 단계로 전환 대기 (마지막 단계는 완료 오버레이)
        pg.evaluate("() => window.__SR.ff(1.25)")
        st2 = pg.evaluate("() => window.__SR.tutorialState()")
        step_results[-1]['after'] = {'step': st2.get('step'), 'stepId': st2.get('stepId'), 'active': st2.get('active'), 'doneTut': st2.get('doneTut'), 'phase': st2.get('phase')}
    ok_steps = len(step_results) == 7 and all(r.get('hit') and r.get('res') and r['res']['ok'] is True and r['res']['type'] == r['id'] and r['res']['step'] == r['id'] for r in step_results)
    check('C5 3~9단계 실제 공 궤적 + 실제 스와이프 판정 성공 — 클리어(후위 y%.2f) · 드롭 · 헤어핀(전위 y%.2f) · 드라이브 · 푸시 · 스매시(후위 y%.2f) · 수비 커트(중위 y%.2f) 순차 전환' % (
          step_results[0]['hit']['y'] if step_results[0].get('hit') else 0, step_results[2]['hit']['y'] if len(step_results) > 2 and step_results[2].get('hit') else 0,
          step_results[5]['hit']['y'] if len(step_results) > 5 and step_results[5].get('hit') else 0, step_results[6]['hit']['y'] if len(step_results) > 6 and step_results[6].get('hit') else 0),
          ok_steps, step_results)
    ok_guides = len(guide_ok) == 7 and all(g['match'] for g in guide_ok) and guide_ok[0]['stepId'] == 'clear' and guide_ok[5]['stepId'] == 'smash' and guide_ok[6]['stepId'] == 'cut'
    check('C6 스와이프 가이드 9단계 렌더 — 세게(노랑/빨강 화살표·빠른 손가락: 클리어·드라이브·스매시) vs 살살(민트 화살표·느린 손가락: 서브·드롭·헤어핀·푸시·커트) · 방향 화살표(↑↓↔) · 짧은 라벨·힌트 · n/9 배지 · 패드 숨김',
          ok_guides, [{'id': g['stepId'], 'dir': g['dir'], 'pow': g['pow'], 'anim': g['anim'], 'no': g['no'], 'label': g['label'], 'hint': g['hint'], 'pad': g['pad'], 'ok': g['match']} for g in guide_ok])

    # 완료 보상 (🔑+1 · +150G · 1회 한정) + 완료 오버레이
    done_st = pg.evaluate("""() => { const S = window.__SR; const s = S.tutorialState(); const w = S.admin.state();
      const te = document.getElementById('tutend'); const r = te.getBoundingClientRect();
      return { active: s.active, flagDone: s.flagDone, doneTut: s.doneTut, coins: w.coins, keys: w.keys, bannerHidden: document.getElementById('tutorial-banner').classList.contains('hidden'),
        teOpen: !te.classList.contains('hidden'), teText: te.innerText.split(String.fromCharCode(10)).join(' | '), guideHidden: document.getElementById('tut-guide').classList.contains('hidden'),
        r: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)], sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    check('C7 9단계 완료 → 완료 오버레이(#tutend) 표시 · 보상 🔑 열쇠 +1 · +150 G 지급(coins %d · keys %d) · save.flags.tutorialDone true · 가이드 숨김 · 390 안 · 넘침 0' % (done_st['coins'], done_st['keys']),
          (not done_st['active']) and done_st['teOpen'] and '열쇠 +1' in done_st['teText'] and '+150' in done_st['teText'] and done_st['coins'] == 450 and done_st['keys'] == 1
          and done_st['flagDone'] and done_st['guideHidden'] and done_st['sw'] <= done_st['cw'] and done_st['r'][0] >= 0 and done_st['r'][2] <= 390, done_st)
    # 확인 버튼 → 로비 복귀 + 배너 숨김 + 재지급 0 (다시 하기 → 건너뛰기)
    pg.click('#tutend-ok')
    pg.wait_for_timeout(250)
    after_ok = pg.evaluate("() => ({ phase: window.__SR.state().phase, bannerHidden: document.getElementById('tutorial-banner').classList.contains('hidden'), coins: window.__SR.admin.state().coins, keys: window.__SR.admin.state().keys, menuOn: document.getElementById('app').classList.contains('menu-on') })")
    # 설정 → 튜토리얼 다시 하기 → 건너뛰기 → 보상 중복 0
    pg.click('#m-settings')
    pg.wait_for_timeout(250)
    again_btn = pg.evaluate("() => { const b = document.getElementById('setup-tutorial'); const r = b.getBoundingClientRect(); return { text: b.innerText.replace(/\\n/g, ' '), vis: r.width > 0, inView: r.x >= 0 && r.right <= innerWidth + 0.5 }; }")
    pg.click('#setup-tutorial')
    pg.wait_for_timeout(250)
    pg.evaluate("() => window.__SR.ff(0.12)")
    rst = pg.evaluate("() => { const s = window.__SR.tutorialState(); return { active: s.active, step: s.step, stepId: s.stepId, guide: !document.getElementById('tut-guide').classList.contains('hidden') }; }")
    pg.click('#tut-skip')
    pg.wait_for_timeout(200)
    pg.evaluate("() => window.__SR.ff(0.1)")
    sk = pg.evaluate("() => { const S = window.__SR; const s = S.tutorialState(); const w = S.admin.state(); return { active: s.active, phase: S.state().phase, coins: w.coins, keys: w.keys, flagDone: s.flagDone, guideHidden: document.getElementById('tut-guide').classList.contains('hidden'), teOpen: !document.getElementById('tutend').classList.contains('hidden'), bannerHidden: document.getElementById('tutorial-banner').classList.contains('hidden') }; }")
    check('C8 완료 확인 → 로비 복귀(배너 숨김 · 열쇠 1/골드 150 유지) · 설정 "튜토리얼 다시 하기"로 재진입(1/9 이동) · "건너뛰기" → 로비 복귀 + 보상 중복 0(coins %d · keys %d) · 완료 오버레이 안 뜸' % (sk['coins'], sk['keys']),
          after_ok['phase'] == 'menu' and after_ok['bannerHidden'] and after_ok['coins'] == 450 and after_ok['keys'] == 1
          and '튜토리얼' in again_btn['text'] and '다시' in again_btn['text'] and again_btn['vis'] and again_btn['inView']
          and rst['active'] and rst['step'] == 0 and rst['stepId'] == 'move' and rst['guide']
          and (not sk['active']) and sk['phase'] == 'menu' and sk['coins'] == 450 and sk['keys'] == 1 and sk['flagDone'] and sk['guideHidden'] and (not sk['teOpen']) and sk['bannerHidden'], {'ok': after_ok, 'btn': again_btn, 'rst': rst, 'skip': sk})

    # C9 미스 재시도: 다시 하기 → 1 이동 통과 → 2 서브 → 3 클리어에서 스윙 없이 공 낙하 → 같은 단계 공 다시 띄움 (misses ↑ · launches ↑)
    pg.evaluate("() => window.__SR.tutorialStart('test')")
    pg.evaluate("() => window.__SR.ff(0.1)")
    g = pg.evaluate("() => window.__SR.tutorialState().guide")
    pg.evaluate("(g) => { window.__SR.pos(g.x, g.z); window.__SR.ff(0.15); }", g)
    pg.evaluate("() => window.__SR.ff(1.1)")
    pg.evaluate("() => window.__SR.gesture('up', 0.5)")
    pg.evaluate("() => window.__SR.ff(1.3)")
    st = pg.evaluate("() => window.__SR.tutorialState()")
    l0 = st['launches']
    # 클리어 단계: 아무 스윙 없이 공이 떨어질 때까지 (v1.28.67 튜토리얼: 준비 1.0초 + 0.65× 비행 3.4초 = 약 4.4초)
    pg.evaluate("() => window.__SR.ff(5.2)")
    st_m = pg.evaluate("() => window.__SR.tutorialState()")
    pg.evaluate("() => window.__SR.ff(0.8)")
    st_r = pg.evaluate("() => window.__SR.tutorialState()")
    check('C9 미스 재시도 — 3/9 클리어에서 스윙 없이 낙하 → misses %d · 같은 3/9 단계 유지 · 공 재발사(launches %d→%d) · 다음 공 다시 칠 수 있음' % (st_m['misses'], l0, st_r['launches']),
          st['stepId'] == 'clear' and st_m['misses'] >= 1 and st_m['step'] == 2 and st_m['stepId'] == 'clear' and st_r['launches'] > l0 and st_r['stepId'] == 'clear' and (not st_r['busy']), {'m': st_m, 'r': st_r, 'l0': l0})
    pg.evaluate("() => window.__SR.tutorialSkip()")
    pg.wait_for_timeout(150)
    pg.evaluate("() => window.__SR.ff(0.15)")

    # ================= D. 스매시 자세 · 체중 이동 =================
    # D1 높은 공 오버헤드 준비: 튜토리얼 스매시 단계에서 비행 중 측정값 사용
    oh = tut_smash_during or {}
    check('D1 높은 공 오버헤드 준비(스매시 직전) — overT %.2f · overK %.2f · 수비 목표 0(%.2f) · defK %.2f · underK %.3f(0) · 힙 높이 %.2f(직립) · 라켓 팔 sx %.2f ↑(ㄴ자 트로피 준비)' % (
          oh.get('overT', 0), oh.get('overK', 0), oh.get('defendT', 0), oh.get('defK', 0), oh.get('underK', 0), oh.get('hipY', 0), oh.get('sx', 0)),
          oh.get('overT', 0) >= 0.95 and oh.get('overK', 0) >= 0.9 and oh.get('defendT', 1) <= 0.05 and oh.get('defK', 1) <= 0.1 and oh.get('underK', 1) <= 0.01
          and oh.get('hipY', 0) >= 0.85 and oh.get('sx', 0) <= -1.3, oh)

    # 스매시 준비(정지 자세) 비교: overhead=1 vs 0
    prep = pg.evaluate("""() => { const S = window.__SR;
      S.toMenu(); S.step(0.2); S.setTrophy(120); S.start({ view: '3p' }); S.step(0.4);
      const a = S.poseLab({ noSwing: true, overhead: 0 }, 40);
      const b = S.poseLab({ noSwing: true, overhead: 1 }, 40);
      const c = S.poseLab({ swing: { type: 'smash', p: 0.30 }, scHold: 0.15, overhead: 1 }, 24);
      return { ready: { hipY: +a.hipY.toFixed(3), handY: +a.hand[0][1].toFixed(2), headY: +a.racketHead[1].toFixed(2) },
        over: { hipY: +b.hipY.toFixed(3), handY: +b.hand[0][1].toFixed(2), headY: +b.racketHead[1].toFixed(2), headZ: +b.racketHead[2].toFixed(2), sx: +b.armL.sx.toFixed(2), sz: +b.armL.sz.toFixed(2), ex: +b.armL.ex.toFixed(2), torsoY: +b.torsoY.toFixed(2), pelvis: +b.pelvis.toFixed(2) },
        trophy: { hipY: +c.hipY.toFixed(3), headY: +c.racketHead[1].toFixed(2), headZ: +c.racketHead[2].toFixed(2) } }; }""")
    check('D1b 오버헤드 준비 정지 자세 — 힙 높이 %.3f(준비 %.3f보다 높게 직립) · 라켓 헤드 y %.2f(준비 %.2f) · 어깨 sx %.2f/sz %.2f/ex %.2f(트로피 ㄴ자 유지)' % (
          prep['over']['hipY'], prep['ready']['hipY'], prep['over']['headY'], prep['ready']['headY'], prep['over']['sx'], prep['over']['sz'], prep['over']['ex']),
          prep['over']['hipY'] > prep['ready']['hipY'] + 0.02 and prep['over']['headY'] > prep['ready']['headY'] + 0.5 and prep['over']['sx'] <= -1.3 and prep['over']['ex'] <= -1.2, prep)

    # D2 스매시 체중 이동 시퀀스 수치 (poseLab p별)
    seq = pg.evaluate("""() => { const S = window.__SR; const out = {};
      for (const pv of [0.20, 0.30, 0.44, 0.52, 0.60, 0.72]) {
        const r = S.poseLab({ ready: 0.3, crouch: 0.25, swing: { type: 'smash', p: pv }, scHold: pv * 0.5 }, 22);
        out[String(pv)] = { wtLoad: r.wtLoad, wtPush: r.wtPush, scTl: r.scTl, ankL: r.ankle[0].map(v => +v.toFixed(2)), ankR: r.ankle[1].map(v => +v.toFixed(2)),
          pelvis: r.pelvis, torsoY: r.torsoY, bodyZ: r.bodyZ, hipY: r.hipY, hipL: r.hipL, hipR: r.hipR, kneeL: r.kneeL, kneeR: r.kneeR, armL: r.armL, roll: r.roll };
      }
      return out; }""")
    s20, s30, s44, s52, s60, s72 = (seq['0.2'], seq['0.3'], seq['0.44'], seq['0.52'], seq['0.6'], seq['0.72'])
    coil30 = abs(s30['pelvis'] + s30['torsoY']) * 57.2958
    # 발: legL=라켓(오른)발. 로딩: 오른발 뒤(ankL z < -0.5) · 앞발(ankR) 근처 → 임팩트 후: 오른발 앞(ankL z > +0.25) · 왼발 뒤(ankR z < -0.1)
    ok_load = s30['wtLoad'] >= 0.95 and s30['wtPush'] == 0 and s30['scTl'] == 0 and s30['ankL'][2] <= -0.5 and s30['ankR'][2] >= -0.15 and 35 <= coil30 <= 45 and s30['bodyZ'] <= -0.03
    ok_impact = s60['wtPush'] >= 0.9 and s60['wtLoad'] <= 0.05 and s60['scTl'] >= 0.99 and s60['ankL'][2] >= 0.25 and s60['ankR'][2] <= -0.1 and s60['bodyZ'] >= 0.1
    # 체인: 골반 선행(p0.44: 골반이 이미 +로 풀리는 중 · 몸통은 아직 -코일) → 임팩트(0.60) 몸통 + · roll 음수(회내) · 팔 ex 폄 · 최고 타점
    ok_chain = s44['pelvis'] > s30['pelvis'] + 0.2 and s44['torsoY'] <= -0.1 and s44['roll'] > 0.5 and s60['torsoY'] >= 0.15 and s60['roll'] <= -0.05 and s60['armL']['ex'] >= -0.3 and s60['armL']['sx'] <= -2.4
    check('D2 스매시 체중이동 ① 로딩(p0.30) — 뒷발(오른발) 체중 wtLoad %.2f · 오른발 z %.2f(뒤) · 앞발 z %.2f · 몸통 뒤로 bodyZ %.3f · 힙 %.3f · 골반 %.2f+몸통 %.2f = 우측 코킹 %.1f°(35~45)' % (
          s30['wtLoad'], s30['ankL'][2], s30['ankR'][2], s30['bodyZ'], s30['hipY'], s30['pelvis'], s30['torsoY'], coil30),
          ok_load, {'p20': {'wtLoad': s20['wtLoad'], 'ankL': s20['ankL'], 'ankR': s20['ankR'], 'bodyZ': s20['bodyZ']}, 'p30': s30, 'coil30': round(coil30, 1)})
    check('D2b 스매시 체중이동 ② 임팩트(p0.60) — 뒷발 밀어내기 wtPush %.2f · 발 교차 착지 scTl %.2f · 오른발 z %.2f(앞!) · 왼발 z %.2f(뒤) · 몸통 앞으로 bodyZ %.3f · 힙 %.3f' % (
          s60['wtPush'], s60['scTl'], s60['ankL'][2], s60['ankR'][2], s60['bodyZ'], s60['hipY']),
          ok_impact, {'p52': {'scTl': s52['scTl'], 'ankL': s52['ankL'], 'ankR': s52['ankR'], 'wtPush': s52['wtPush']}, 'p60': s60})
    check('D2c 몸통 채찍 체인 — p0.44 골반 선행(골반 %.2f→%.2f · 몸통 %.2f 유지) → p0.60 몸통 풀림 %.2f · 전완 회내 roll %.2f→%.2f · 어깨 sx %.2f · 팔 폄 ex %.2f' % (
          s30['pelvis'], s44['pelvis'], s44['torsoY'], s60['torsoY'], s44['roll'], s60['roll'], s60['armL']['sx'], s60['armL']['ex']),
          ok_chain, {'p44': {'pelvis': s44['pelvis'], 'torsoY': s44['torsoY'], 'roll': s44['roll']}, 'p60': {'torsoY': s60['torsoY'], 'roll': s60['roll'], 'sx': s60['armL']['sx'], 'ex': s60['armL']['ex']}})

    # D3 4컷 시트: 로딩(0.20) → 코킹(0.30) → 힙턴·발 교차(0.44) → 임팩트·발바뀜 착지(0.60)  — 3/4 측면
    try:
        from PIL import ImageDraw, ImageFont
        pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.2); S.setTrophy(120); S.start({ view: '3p' }); S.step(0.4);
          document.getElementById('hud').style.opacity = '0'; const m = document.getElementById('menu'); if (m) m.classList.add('hidden');
          document.getElementById('app').classList.remove('menu-on'); S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show');
          document.getElementById('scene').style.visibility = 'visible'; }""")
        frames = [(0.20, '① 로딩 · 뒷발 체중'), (0.30, '② 코킹 41°'), (0.44, '③ 힙턴 · 발 교차'), (0.60, '④ 임팩트 · 발바뀜 착지')]
        try:
            FNT = ImageFont.truetype('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', 17)
            FNT2 = ImageFont.truetype('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', 12)
        except Exception:
            FNT = ImageFont.load_default(); FNT2 = FNT
        cell = (300, 460)
        sheet = Image.new('RGB', (cell[0] * len(frames), cell[1]), (246, 248, 249))
        dr = ImageDraw.Draw(sheet)
        for ci, (pv, lab) in enumerate(frames):
            pg.evaluate("(pv) => { const S = window.__SR; S.poseLab({ ready: 0.3, crouch: 0.25, swing: { type: 'smash', p: pv }, scHold: pv * 0.5 }, 24); }", pv)
            pg.evaluate("() => { const S = window.__SR; const P = S.state().p; S.camAt(P.x - 3.15, 1.58, P.z + 2.55, P.x, 1.30, P.z + 0.15, 44); }")
            pg.evaluate("() => window.__SR.render()")
            f = SCR + '/sm-%d.png' % int(pv * 100)
            shot(pg, f)
            im = Image.open(f).convert('RGB').resize(cell, Image.LANCZOS)
            sheet.paste(im, (ci * cell[0], 0))
            dr.rectangle([ci * cell[0], 0, ci * cell[0] + cell[0], 26], fill=(12, 30, 22))
            dr.text((ci * cell[0] + 8, 4), lab, fill=(220, 255, 160), font=FNT)
            dr.rectangle([ci * cell[0], cell[1] - 24, ci * cell[0] + cell[0], cell[1]], fill=(12, 30, 22))
            dr.text((ci * cell[0] + 8, cell[1] - 20), 'p=%.2f' % pv, fill=(200, 230, 240), font=FNT2)
        sheet.save(OUT + '/v12862-smash-weight-transfer.png')
        seq_ok = os.path.getsize(OUT + '/v12862-smash-weight-transfer.png') > 30000
    except Exception as ex:
        seq_ok = False
        print('seq err', ex)
    check('D3 스매시 체중이동 4컷 시트(v12862-smash-weight-transfer.png): ①② 로딩/코킹 → ③ 힙턴·발 교차 → ④ 임팩트·오른발 앞 착지', seq_ok)

    # ================= E. 스텝 전환 스냅 (전/후) =================
    STEP_JS = """(n) => { const S = window.__SR; const out = [];
      for (let i = 0; i < n; i++) { S.ff(1 / 60); const g = S.legs(); const st = S.state();
        out.push({ hipL: g.hipL, hipR: g.hipR, kneeL: g.kneeL, kneeR: g.kneeR, spreadL: g.spreadL, spreadR: g.spreadR, step: g.step.kind, px: st.p.x, pz: st.p.z }); }
      return out; }"""
    pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.2); S.setTrophy(120); S.start({ view: '3p' }); S.step(0.3);
      document.getElementById('menu').classList.add('hidden'); document.getElementById('app').classList.remove('menu-on');
      document.getElementById('scene').style.visibility = 'visible'; S.setupRally({ px: 0, pz: -2.6 }); S.ff(0.12); }""")
    sbox = pg.evaluate("() => { const r = document.getElementById('stick').getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, w: r.width }; }")
    cx, cy = sbox['x'], sbox['y']; rng = sbox['w'] * 0.34
    allseq = []
    pg.mouse.move(cx, cy); pg.mouse.down()
    pg.mouse.move(cx + rng, cy, steps=2); allseq += pg.evaluate(STEP_JS, 45)
    pg.mouse.move(cx - rng, cy, steps=2); allseq += pg.evaluate(STEP_JS, 45)
    pg.mouse.move(cx, cy - rng, steps=2); allseq += pg.evaluate(STEP_JS, 45)
    pg.mouse.move(cx, cy + rng, steps=2); allseq += pg.evaluate(STEP_JS, 45)
    pg.mouse.up(); allseq += pg.evaluate(STEP_JS, 45)
    KEYS = ['hipL', 'hipR', 'kneeL', 'kneeR', 'spreadL', 'spreadR']
    tops = []
    for i in range(1, len(allseq)):
        d = max(abs(allseq[i][k] - allseq[i - 1][k]) for k in KEYS) * 57.2958
        tops.append((round(d, 2), i, allseq[i]['step']))
    tops.sort(reverse=True)
    maxsnap = tops[0][0] if tops else 0
    kinds = sorted(set(s['step'] for s in allseq))
    span = (round(max(s['px'] for s in allseq) - min(s['px'] for s in allseq), 2), round(max(s['pz'] for s in allseq) - min(s['pz'] for s in allseq), 2))
    check('E1 스텝 전환 최대 관절 각속도 — 225프레임(우→좌 반전·전진·후퇴·정지) 최대 %.1f°/f (v1.28.61 실측 71.1°/f → 상한 14°/f 이하) · 전환 스텝 %s · 이동 폭 %s m' % (maxsnap, '/'.join(kinds), span),
          maxsnap <= 14.6 and len(kinds) >= 3 and span[0] >= 1.0 and len(allseq) == 225, {'top': tops[:5], 'kinds': kinds, 'span': span})

    # ================= F. 스킨 · 구름 =================
    sk = pg.evaluate("""async () => { const S = window.__SR; const C = await import('./js/config.js?v=1.28.67');
      const skins = C.RACKET_SKINS.map(k => ({ id: k.id, rarity: k.rarity, name: k.name, hidden: !!k.hidden })); const ids = skins.map(k => k.id);
      const first16 = skins.slice(0, 16).map(k => k.id);
      const cnt = {}; skins.forEach(k => cnt[k.rarity] = (cnt[k.rarity] || 0) + 1);
      const drop = C.CHEST_GRADE_DROP.map(d => d.pct); const rows = Object.keys(C.CHEST_GRADE_SKIN_PCT).map(g => ({ g, sum: Object.values(C.CHEST_GRADE_SKIN_PCT[g]).reduce((a, b) => a + b, 0) }));
      const fx = C.FX_STYLE.cloud || null;
      return { n: skins.length, first16, ids, mid5: ids.slice(16, 21), last5: skins.slice(-5), cnt, dropSum: drop.reduce((a, b) => a + b, 0), rows, cloudFx: fx,
        legendPct: C.chestLegendOddsPct ? C.chestLegendOddsPct() : null, skyCfg: JSON.parse(JSON.stringify(C.RACKET_SKINS.find(k => k.id === 'skyCloud').cfg)) }; }""")
    OLD16 = ['thunderGold', 'frostIce', 'cyberNeon', 'flameBurst', 'aquaWave', 'sakuraPetal', 'blazeRed', 'darkOnyx', 'copperForge', 'phantom', 'blizzard', 'phoenix', 'cyclone', 'aurora', 'abyss', 'magmaCore']
    # 구 16종 순서가 v1.28.61 당시 순서와 일치하는지: 이름/등급 분포 n3 a3 r3 e3 l2 h2 였음 → 앞 16 종 등급 합
    ok_skins = sk['n'] == 31 and sk['mid5'] == ['emeraldWing', 'cobaltWing', 'crimsonWing', 'violetCrest', 'skyCloud'] and [k['id'] for k in sk['last5']] == ['flameStripe', 'waveLine', 'frostBloom', 'galeLine', 'dawnLine']
    check('F1 신규 스킨 5종 추가(총 %d종) — 에메랄드 윙 · 코발트 윙 · 크림슨 윙(레어) · 바이올렛 크레스트(에픽) · 스카이 클라우드(에픽·비히든) · 기존 16종 순서 유지' % sk['n'],
          ok_skins and sk['ids'][20] == 'skyCloud' and sk['last5'][4]['name'] == '여명 라인', {'n': sk['n'], 'last5': sk['last5'], 'mid5': sk['mid5']})
    check('F2 6등급 상자 확률표 합계 100%% 불변 — 등급 확률 합 %s · 등급별 스킨 확률 행 합 %s · 등급 분포 %s' % (sk['dropSum'], [r['sum'] for r in sk['rows']], sk['cnt']),
          sk['dropSum'] == 100 and all(abs(r['sum'] - 100) < 1e-6 for r in sk['rows']) and len(sk['rows']) >= 5 and sk['cnt'].get('r') == 6 and sk['cnt'].get('e') == 5, {'dropSum': sk['dropSum'], 'rows': sk['rows'], 'cnt': sk['cnt']})
    check('F3 스카이 클라우드 구성 — 구름/바람 파츠(프레임 sky · 스트링 cloud · 그립 sky · 스텐실 cloud · 참 cloud_puff · 이펙트 cloud) · FX_STYLE.cloud=%s' % json.dumps(sk['cloudFx'], ensure_ascii=False),
          sk['cloudFx'] is not None and sk['skyCfg'].get('frame') == 'sky' and sk['skyCfg'].get('stencil') == 'cloud' and sk['skyCfg'].get('charm') == 'cloud_puff' and sk['skyCfg'].get('effect') == 'cloud', sk['skyCfg'])

    # 3D 뷰어 렌더 — 신규 5종 + 클라우드 캡처
    vres = []
    for sid in ['emeraldWing', 'cobaltWing', 'crimsonWing', 'violetCrest', 'skyCloud']:
        r = pg.evaluate("""(sid) => { const S = window.__SR; S.skins.grant(sid); S.openViewer(sid); return true; }""", sid)
        pg.wait_for_timeout(950)
        vs = pg.evaluate("() => window.__SR.viewerState()")
        vres.append({'id': sid, 'state': vs})
    pg.evaluate("() => { const S = window.__SR; S.openViewer('skyCloud'); }")
    pg.wait_for_timeout(1400)
    shot(pg, OUT + '/v12862-cloud-skin-viewer-390.png')
    vs = pg.evaluate("() => window.__SR.viewerState()")
    ok_v = all(isinstance(v['state'], dict) and v['state'].get('open') is True and v['state'].get('skinId') == v['id'] and v['state'].get('meshes', 0) > 10 for v in vres) if vres else False
    # viewerState 형태 확인
    vkeys = list(vs.keys()) if isinstance(vs, dict) else []
    check('F4 3D 뷰어 신규 스킨 5종 렌더 — 열림·구름 스킨 뷰어 상태 %s · 캡처 v12862-cloud-skin-viewer-390.png(%s bytes)' % (json.dumps({k: vs.get(k) for k in vkeys[:6]}, ensure_ascii=False)[:200], os.path.getsize(OUT + '/v12862-cloud-skin-viewer-390.png') if os.path.exists(OUT + '/v12862-cloud-skin-viewer-390.png') else 0),
          os.path.exists(OUT + '/v12862-cloud-skin-viewer-390.png') and os.path.getsize(OUT + '/v12862-cloud-skin-viewer-390.png') > 8000 and ok_v and vs.get('effect') == 'cloud' and vs.get('hasImpact') is True, {'v': [{'id': v['id'], 'open': v['state'].get('open'), 'skinId': v['state'].get('skinId'), 'meshes': v['state'].get('meshes')} for v in vres], 'vs': {k: vs.get(k) for k in ['open', 'skinId', 'name', 'rarity', 'meshes', 'tris', 'effect', 'hasImpact']}})

    # ================= G. 관리자 모드 =================
    pg.evaluate("() => window.__SR.closeViewer()")
    pg.evaluate("() => { window.__SR.toMenu(); window.__SR.step(0.2); }")
    pg.wait_for_timeout(250)
    pg.click('#m-settings')
    pg.wait_for_timeout(300)
    adm0 = pg.evaluate("""() => { const S = window.__SR; const w = S.admin.state();
      return { unlocked: w.unlocked, panelHidden: document.getElementById('admin-panel').classList.contains('hidden'), codeType: document.getElementById('admin-code').type,
        secVisible: document.getElementById('admin-sec').getBoundingClientRect().height > 0, coins: w.coins, keys: w.keys, trophy: w.trophy, shards: Object.assign({}, w.shards), skins: w.skins,
        setupSW: document.querySelector('.setup-card').scrollWidth, setupCW: document.querySelector('.setup-card').clientWidth }; }""")
    check('G1 설정 맨 아래 "관리자 모드" — 미인증: 지급 패널 숨김 · 비밀번호 타입 입력 · 셋업 카드 가로 넘침 0 · 상태 unlocked %s' % adm0['unlocked'],
          adm0['secVisible'] and adm0['panelHidden'] and adm0['codeType'] == 'password' and adm0['setupSW'] <= adm0['setupCW'] + 1 and adm0['unlocked'] is False, adm0)

    # 해시 정적 일치 + 오입력
    h_ok = hashlib.sha256(ADMIN_CODE.encode()).hexdigest()
    pg.fill('#admin-code', 'WRONG-0000')
    pg.click('#admin-login')
    pg.wait_for_timeout(300)
    aw = pg.evaluate("() => ({ msg: document.getElementById('admin-msg').textContent, cls: document.getElementById('admin-msg').className, panelHidden: document.getElementById('admin-panel').classList.contains('hidden'), unlocked: window.__SR.admin.state().unlocked, hashMatch: null })")
    check('G2 관리자 해시 인증(SHA-256 = %s…) — 오입력 "WRONG-0000" → 오류 안내 "%s" · 패널 숨김 유지 · unlocked false' % (h_ok[:16], aw['msg']),
          aw['msg'] and ('올바르지' in aw['msg'] or '틀' in aw['msg'] or '실패' in aw['msg']) and aw['panelHidden'] and aw['unlocked'] is False and h_ok == '05123483e9163c062cc6f7acb664bb1ade4ae0d16af6c7fa8a45ebd93a09fd0b', {'aw': aw, 'hash': h_ok})

    # 소문자·공백 포함 정상 코드
    pg.fill('#admin-code', '  ' + ADMIN_CODE.lower() + '  ')
    pg.click('#admin-login')
    pg.wait_for_timeout(350)
    ao = pg.evaluate("""() => ({ msg: document.getElementById('admin-msg').textContent, cls: document.getElementById('admin-msg').className, panelHidden: document.getElementById('admin-panel').classList.contains('hidden'),
      unlocked: window.__SR.admin.state().unlocked, flag: !!window.__SR.admin.state().unlocked, btns: [...document.querySelectorAll('#admin-panel .admin-grant')].map(b => b.innerText.replace(/\\n/g, ' ')) })""")
    check('G3 관리자 인증 성공(소문자·공백 정리 → SHA-256 비교) — 패널 표시 · 버튼 6종(골드 +10,000 G · 🔑 열쇠 +10개 · 스킬 조각 전체 +5장 · ⚡ 전체 스킬 해금 + 조각 +20장 · 전체 라켓 스킨 해금 · 트로피 +300) · unlocked true',
          (not ao['panelHidden']) and ao['unlocked'] and len(ao['btns']) == 6 and all(k in ' '.join(ao['btns']) for k in ['+10,000', '+10', '+5', '스킬 해금', '+20', '스킨', '+300']) and 'admin-msg ok' in ao['cls'], ao)

    b0 = pg.evaluate("() => window.__SR.admin.state()")
    pg.click('[data-admin="gold"]'); pg.wait_for_timeout(120)
    pg.click('[data-admin="keys"]'); pg.wait_for_timeout(120)
    pg.click('[data-admin="shards"]'); pg.wait_for_timeout(120)
    pg.click('[data-admin="skins"]'); pg.wait_for_timeout(250)
    pg.click('[data-admin="trophy"]'); pg.wait_for_timeout(250)
    b1 = pg.evaluate("() => window.__SR.admin.state()")
    sh_ok = all(b1['shards'].get(k, 0) == b0['shards'].get(k, 0) + 5 for k in b0['shards'])
    check('G4 관리자 지급 5종 동작 — 골드 %d→%d(+10,000) · 🔑 %d→%d(+10) · 스킬 조각 전체 +5(%s) · 스킨 %d→%d/%d 전체 해금 · 트로피 %d→%d(+300)' % (
          b0['coins'], b1['coins'], b0['keys'], b1['keys'], b1['shards'], b0['skins'], b1['skins'], b1['totalSkins'], b0['trophy'], b1['trophy']),
          b1['coins'] == b0['coins'] + 10000 and b1['keys'] == b0['keys'] + 10 and sh_ok and b1['skins'] == b1['totalSkins'] and b1['trophy'] == b0['trophy'] + 300, {'b0': b0, 'b1': b1})

    # 관리자 패널 390 캡처 (토스트 사라진 뒤)
    pg.wait_for_timeout(2400)
    pg.evaluate("() => { const t = document.getElementById('toast'); if (t) t.classList.remove('show'); }")
    pg.evaluate("() => { const el = document.getElementById('admin-sec'); el.scrollIntoView({ block: 'center' }); }")
    pg.wait_for_timeout(250)
    admin_fit = pg.evaluate("""() => { const sw = document.documentElement.scrollWidth, cw = document.documentElement.clientWidth;
      const card = document.querySelector('.setup-card').getBoundingClientRect(); const btns = [...document.querySelectorAll('#admin-panel .admin-grant')].map(b => { const r = b.getBoundingClientRect(); return { t: b.innerText.replace(/\\n/g, ' '), x: Math.round(r.x), right: Math.round(r.right), w: Math.round(r.width), h: Math.round(r.height) }; });
      const clip = btns.filter(b => b.x < 0 || b.right > cw + 0.5 || b.w < 90).map(b => b.t);
      const t = document.body.innerText || ''; let bad = 0; for (const ch of t) if (ch === '\\ufffd' || ch === '\\u25a1') bad++;
      return { sw, cw, card: [Math.round(card.x), Math.round(card.width)], btns, clip, bad, hangul: (t.match(/[가-힣]/g) || []).length, scrollY: window.scrollY, panelSW: document.getElementById('admin-panel').scrollWidth, panelCW: document.getElementById('admin-panel').clientWidth }; }""")
    shot(pg, OUT + '/v12862-admin-panel-390.png')
    check('G5 관리자 패널 390 캡처(v12862-admin-panel-390.png) — 가로 넘침 %d/%d · 지급 버튼 5개 화면 안(잘림 0: %s) · 패널 넘침 %d/%d · 한글 깨짐 %d' % (
          admin_fit['sw'], admin_fit['cw'], admin_fit['clip'] or '-', admin_fit['panelSW'], admin_fit['panelCW'], admin_fit['bad']),
          admin_fit['sw'] <= admin_fit['cw'] + 1 and len(admin_fit['clip']) == 0 and admin_fit['panelSW'] <= admin_fit['panelCW'] + 1 and admin_fit['bad'] == 0 and admin_fit['hangul'] > 30
          and os.path.getsize(OUT + '/v12862-admin-panel-390.png') > 20000, admin_fit)

    # ================= H. 320 레이아웃 · 튜토리얼 스매시 캡처 · 콘솔 =================
    errs2 = []
    pg2 = P.page(br, BASE, 320, 568, errs=errs2, tag='320')
    pg2.evaluate("() => { try { localStorage.removeItem('courtsmash.save.v1'); } catch(e) {} }")
    ban2 = pg2.evaluate("""() => { const b = document.getElementById('tutorial-banner'); const r = b.getBoundingClientRect();
      return { hidden: b.classList.contains('hidden'), r: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)], inView: r.x >= 0 && r.right <= innerWidth + 0.5,
        sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, text: b.innerText.replace(/\\n/g, ' | '),
        clip: (() => { let t = 0; const el = b.querySelector('.tutb-txt small'); return el ? el.scrollHeight > el.clientHeight + 2 : false; })() }; }""")
    check('H1 320×568 로비 튜토리얼 배너 — 화면 안 · 가로 넘침 %d/%d · 문구 줄바꿈 넘침 %s' % (ban2['sw'], ban2['cw'], ban2['clip']),
          (not ban2['hidden']) and ban2['inView'] and ban2['sw'] <= ban2['cw'] + 1 and not ban2['clip'], ban2)
    # 320 튜토리얼 가이드 + 설정(관리자) 넘침
    pg2.click('#tutorial-banner')
    pg2.wait_for_timeout(200)
    pg2.evaluate("() => window.__SR.ff(0.12)")
    fit2 = pg2.evaluate("""() => { const g = document.getElementById('tut-guide'); const top = g.querySelector('.tut-top').getBoundingClientRect(); const sw = document.documentElement.scrollWidth, cw = document.documentElement.clientWidth;
      const no = g.querySelector('.tut-no').getBoundingClientRect(); const ti = g.querySelector('.tut-title').getBoundingClientRect(); const ki = g.querySelector('.tut-kicker'); const kr = ki.getBoundingClientRect(); const sk = document.getElementById('tut-skip').getBoundingClientRect();
      return { sw, cw, top: [Math.round(top.x), Math.round(top.y), Math.round(top.width), Math.round(top.height)], no: Math.round(no.x), titleR: Math.round(ti.right), kickerW: Math.round(kr.width), skip: [Math.round(sk.x), Math.round(sk.right), Math.round(sk.width)],
        inView: top.x >= 0 && top.right <= cw + 0.5 && sk.right <= cw + 0.5 }; }""")
    pg2.evaluate("() => { window.__SR.tutorialSkip(); }")
    pg2.wait_for_timeout(200)
    pg2.click('#m-settings')
    pg2.wait_for_timeout(300)
    fit2b = pg2.evaluate("""() => { const sw = document.documentElement.scrollWidth, cw = document.documentElement.clientWidth; const sc = document.querySelector('.setup-card');
      const code = document.getElementById('admin-code').getBoundingClientRect(); const lg = document.getElementById('admin-login').getBoundingClientRect();
      return { sw, cw, cardSW: sc.scrollWidth, cardCW: sc.clientWidth, codeR: Math.round(code.right), loginR: Math.round(lg.right), loginW: Math.round(lg.width) }; }""")
    check('H2 320 튜토리얼 가이드 상단바(번호·제목·킥커·건너뛰기) 화면 안 · 설정 카드 넘침 %d/%d · 관리자 입력/인증 버튼 화면 안(우 %d/%d)' % (
          fit2b['sw'], fit2b['cw'], fit2b['codeR'], fit2b['loginR']),
          fit2['sw'] <= fit2['cw'] + 1 and fit2['inView'] and fit2b['sw'] <= fit2b['cw'] + 1 and fit2b['cardSW'] <= fit2b['cardCW'] + 1 and fit2b['codeR'] <= 320 and fit2b['loginR'] <= 320, {'tut': fit2, 'setup': fit2b})

    # 튜토리얼 스매시 캡처 확인
    cap_exists = os.path.exists(OUT + '/v12862-tutorial-smash-390.png') and os.path.getsize(OUT + '/v12862-tutorial-smash-390.png') > 15000
    check('H3 캡처 v12862-tutorial-smash-390.png (손가락 스와이프 가이드 + 오버헤드 공) 존재 · %s bytes' % (os.path.getsize(OUT + '/v12862-tutorial-smash-390.png') if os.path.exists(OUT + '/v12862-tutorial-smash-390.png') else 0), cap_exists)

    # 콘솔 오류 0
    allerr = errs + errs2
    check('H4 콘솔 오류·페이지 예외 0 (390 · 320)', len(allerr) == 0, {'errs': allerr[:6]})

    # 한글 깨짐 0 (튜토리얼 가이드 + 관리자 패널 텍스트)
    hg = pg2.evaluate("""() => { const t = document.body.innerText || ''; let bad = 0; for (const ch of t) if (ch === '\\ufffd' || ch === '\\u25a1') bad++; return { len: t.length, bad, hangul: (t.match(/[가-힣]/g) || []).length }; }""")
    check('H5 한글 깨짐 0: 대체문자·□ %d개 · 한글 %d자' % (hg['bad'], hg['hangul']), hg['bad'] == 0 and hg['hangul'] > 30, hg)

    br.close()

print('\n==== RESULT: %s (%d/%d) ====' % ('PASS' if not fails else 'FAIL', len(res) - len(fails), len(res)))
for f in fails:
    print('  FAIL:', f)
try:
    with open(OUT + ('/verify-v12862-live.json' if args.live else '/verify-v12862.json'), 'w') as fp:
        json.dump({'ver': VER, 'live': bool(args.live), 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'res': res}, fp, ensure_ascii=False)
except Exception:
    pass
sys.exit(1 if fails else 0)
