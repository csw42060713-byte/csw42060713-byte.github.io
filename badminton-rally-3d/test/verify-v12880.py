# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.80 검증 — 3D 썸네일 31종 · 로비 60fps · 귀여운 포즈/톡! · 물 마시기/도발 · 연승 보너스 · 서브 위치

  A. 정적 — 버전 1.28.80 통일 · v1.28.77 원본 3D 엔진 3파일 1:1 보존(md5) · v1.28.78/79 마커 보존
            · v1.28.80 마커(31종 WebP 썸네일 · 라켓 코드 탭 제거 · 60fps 스로틀 해제 · 로비 포즈/톡! · 헤어핀 공식
              · 물 마시기 병/물리 · 상대 말풍선 · openChestDirect · streakTrophyBonus · serveSpot · 관중 리워크)
            · assets/rackets/*.webp 31종 존재·크기 · sw.js SHELL 31종 포함
  B. 브라우저(390)
    T1 31종 3D 썸네일 로드·깨짐 0 + 6등급 광채 카드 배경
    T2 라켓 코드 탭 제거(9탭) · 가져오기 UI 0
    T3 로비 60fps 렌더(frame() 40회 → 40렌더) · 메뉴 backdrop-filter 0
    T4 로비 포즈/접지(시우·하린) — 발 세로 흔들림 0(붕붕 뜸 제거) · 착지 y · 접지 그림자 on · 다리 비교차 · 포즈 관절값 · 미소
    T5 로비 톡! 반응 — 시우 4종 / 하린 4종 순환 · 말풍선 · 하린 핑크 하트 💕 6개 · 인게임 전용 도발/세리머니 0
    H  헤어핀 물리 — pow 0.2 < pow 0.7 비거리(landZ) · 네트 통과 · 상대 전위 착지 · 저점 0.42 기준
    W  물 마시기 — 흰색 워시 0 · 물병 불투명 · 손-입 근접/고개 젖힘/꿀꺽 · AI 도발 큰 말풍선(이모지+한마디, 머리 위)
    C  트로피 로드 보상 상자 즉시 개봉 — 슬롯 0 · 받기 클릭 → 5단계 개봉 연출 · 슬롯 가득이어도 수령
    S  연승 트로피 보너스 — 3/+2·5/+4·10/+6·15+/+8 · 결과 배지 · 실제 트로피 delta · 15연승 🔑 유지
    V  상대 서브 위치 — 짝/홀(서버 점수) 대각 박스 4종(서버 서는 곳 ↔ 리시버 ↔ 셔틀 ↔ 착지 박스) 정합
    P  콘솔 오류 0 · 드로우콜 ≤350 · 320 로비 넘침 0
  Z. 필수 캡처 6종 + v1.28.79 vs v1.28.80 로비 비교 시트

  python3 test/verify-v12880.py            # 로컬
  python3 test/verify-v12880.py --live     # 라이브
"""
import argparse
import hashlib
import json
import os
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch80'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
args = AP.parse_args()

PORT = 9512
VER = '1.28.80'
TAG = 'v12880-live' if args.live else 'v12880'
LIVE_MAIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
LIVE_CS = 'https://csw42060713-byte.github.io/court-smash/'
if args.live:
    ORIGIN = LIVE_MAIN
    BASE = ORIGIN + '?nocache=12880&test=1'
    BASE2 = LIVE_CS + '?nocache=12880&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12880' % PORT
    BASE2 = 'http://127.0.0.1:%d/court-smash/?nocache=12880&test=1' % PORT

fails = []
res = []
T0 = time.time()


def el():
    return '[t=%.0fs]' % (time.time() - T0)
need = ['v12880-bag-3dthumbs-390.png', 'v12880-lobby-pose-compare.png', 'v12880-harin-tap-390.png',
        'v12880-water-taunt-390.png', 'v12880-serve-box-390.png', 'v12880-racketlab-clean-390.png']


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(el() + (' PASS ' if ok else ' FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True)[:700] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path, origin=None):
    org = origin or ORIGIN
    sep = '?' if '?' not in path else '&'
    url = org + path + (sep + ('nocache=' + VER.replace('.', '') if args.live else 'nc=12880') if ('nc=' not in path and 'nocache=' not in path) else '')
    r = urllib.request.urlopen(url, timeout=30)
    return r.status, r.read()


def gett(path, origin=None):
    st, b = get(path, origin)
    return st, b.decode('utf-8', 'replace')


def shot(pg, path):
    """v1.28.80 — 렌더 직후 캡처(헤드리스 swiftshader 빈 프레임 방지). 실패 시 재시도."""
    for k in range(3):
        try:
            pg.evaluate("() => { window.__SR.render(); }")
            pg.wait_for_timeout(50)
            pg.screenshot(path=path, timeout=20000)
            return os.path.exists(path) and os.path.getsize(path) > 5000
        except Exception as ex:
            print('shot err', ex)
            pg.wait_for_timeout(150)
    return False


ERG = lambda errs: [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver Message' not in e]


def boot(br, w=390, h=844, tag='', settle=700, wait_vrm=True, init=None):
    print(el() + ' boot %s ...' % tag, flush=True)
    errs = []
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
    if init:
        ctx.add_init_script(init)
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(tag + ' console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(tag + ' pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg.evaluate("() => { const sp = window.__SPLASH; if (sp && sp.finish) sp.finish(); else if (sp && sp.close) sp.close(); }")
    except Exception:
        pass
    pg.wait_for_timeout(settle)
    if wait_vrm:
        try:
            pg.wait_for_function("() => { const v = window.__SR.vrmState(); return v.status === 'ready' || v.status === 'error'; }", timeout=45000)
        except Exception:
            pass
    return ctx, pg, errs


def seed(pg):
    return pg.evaluate("""() => { const S = window.__SR; const s = S.save;
      s.coins = 50000; s.keys = 6; s.trophy = 520; s.courtsOwned = ['gym','beach','neon','sunset','blossom'];
      s.profile.level = 12; s.profile.exp = 40;
      s.skills.lv = { gale_step: 2, flame_smash: 1, iron_defense: 1, time_freeze: 0 };
      s.skills.shards = { gale_step: 5, flame_smash: 4, iron_defense: 3, time_freeze: 6 };
      S.ui.refreshMenu(); return S.skins.catalog().length; }""")


# ---------- 다리 실측(verify-v12879 그대로) ----------
LEGS_JS = r"""(mode) => {
  const S = window.__SR;
  const ath = (mode === 'rival') ? S.opp().athlete : S.body();
  const root = ath.root;
  root.updateMatrixWorld(true);
  let holder = null;
  for (const c of root.children) if (c.name && c.name.indexOf('vrm-avatar-') === 0) { holder = c; break; }
  if (!holder) return { err: 'no-vrm', kids: root.children.map(c => c.name || c.type) };
  const id = holder.name.replace('vrm-avatar-', '');
  const bone = (n) => holder.getObjectByName(n);
  const wp = (o) => { const e = o.matrixWorld.elements; return [e[12], e[13], e[14]]; };
  const yaw = root.rotation.y || 0, rx = root.position.x, rz = root.position.z;
  const cs = Math.cos(yaw), sn = Math.sin(yaw);
  const loc = (o) => { const p = wp(o); const dx = p[0] - rx, dz = p[2] - rz;
    return { x: +(dx * cs - dz * sn).toFixed(3), y: +p[1].toFixed(3), z: +(dx * sn + dz * cs).toFixed(3) }; };
  const R = { hip: loc(bone('J_Bip_R_UpperLeg')), knee: loc(bone('J_Bip_R_LowerLeg')), ankle: loc(bone('J_Bip_R_Foot')) };
  const L = { hip: loc(bone('J_Bip_L_UpperLeg')), knee: loc(bone('J_Bip_L_LowerLeg')), ankle: loc(bone('J_Bip_L_Foot')) };
  return { id, yaw: +yaw.toFixed(3), R, L,
    sepHip: +(L.hip.x - R.hip.x).toFixed(3), sepKnee: +(L.knee.x - R.knee.x).toFixed(3), sepAnkle: +(L.ankle.x - R.ankle.x).toFixed(3),
    hipZ: [+ath.legL.hip.rotation.z.toFixed(3), +ath.legR.hip.rotation.z.toFixed(3)],
    tp: (ath.ik && ath.ik.tp) || 0, ikMix: +(ath.ikMix || 0).toFixed(2) };
}"""


def centered_ok(m, min_ank=0.30, min_knee=0.12):
    if not m or m.get('err'):
        return False
    return (m['R']['hip']['x'] < m['L']['hip']['x'] and m['sepKnee'] >= min_knee and m['sepAnkle'] >= min_ank
            and m['R']['knee']['x'] < m['L']['knee']['x'] and m['R']['ankle']['x'] < m['L']['ankle']['x']
            and m['R']['hip']['x'] < -0.03 and m['L']['hip']['x'] > 0.03
            and m['R']['knee']['x'] < 0 and m['L']['knee']['x'] > 0
            and m['R']['ankle']['x'] < 0 and m['L']['ankle']['x'] > 0)


def legs(pg, mode='me'):
    return pg.evaluate(LEGS_JS, mode)


# ================= A. 정적 =================
if not args.live:
    FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'js/main.js', 'js/ui.js', 'js/viewer.js',
             'js/athlete.js', 'js/vrm-avatar.js', 'js/restview.js', 'js/court.js', 'js/store.js', 'js/ai.js',
             'js/racket3d.js', 'js/racketshim.js', 'js/smashsound.js', 'css/style.css']
    texts = {}
    for f in FILES:
        try:
            st, t = gett(f)
            texts[f] = t
        except Exception as ex:
            texts[f] = ''
            check('A0 파일 응답 ' + f, False, {'err': str(ex)})
    html, sw, pkg, mn, uij, vw = (texts['index.html'], texts['sw.js'], texts['package.json'],
                                  texts['js/main.js'], texts['js/ui.js'], texts['js/viewer.js'])
    ath, vrm, css, rv, cj, stj, aij = (texts['js/athlete.js'], texts['js/vrm-avatar.js'], texts['css/style.css'],
                                       texts['js/restview.js'], texts['js/court.js'], texts['js/store.js'], texts['js/ai.js'])
    r3, shim, ss = texts['js/racket3d.js'], texts['js/racketshim.js'], texts['js/smashsound.js']

    check('A1 버전 v%s 통일 — index ?v=/footer · sw.js VERSION · package.json · privacy · import 쿼리' % VER,
          ('?v=' + VER) in html and ('v' + VER) in html and ("VERSION = '%s'" % VER) in sw
          and ('"version": "%s"' % VER) in pkg and ('v' + VER) in texts['privacy.html']
          and ('?v=1.28.79' not in html + sw + uij + mn + vw + ath + vrm + css)
          and ('?v=' + VER) in mn and ('?v=' + VER) in vw and ("APP_VER = '%s'" % VER) in mn,
          {'sw': ("VERSION = '%s'" % VER) in sw, 'pkg': ('"version": "%s"' % VER) in pkg, 'app': ("APP_VER = '%s'" % VER) in mn})

    md5 = lambda s: hashlib.md5(s.encode('utf-8')).hexdigest()
    check('A2 v1.28.77 원본 3D 엔진 3파일 1:1 보존 — racket3d.js %d줄(%.0fKB) · racketshim.js %d줄 · smashsound.js %.1fKB' % (
        r3.count('\n'), len(r3.encode()) / 1024, shim.count('\n'), len(ss) / 1024),
          md5(r3) == '4ab6a89e9bbf285abdd7c11a32d182d8' and md5(shim) == 'f7a240056c75a35c6e645fe89d9cbebc'
          and md5(ss) == '820dae898f32ac2f3d65fe343024ebac',
          {'r3': md5(r3), 'shim': md5(shim), 'ss': md5(ss)})

    check('A3 v1.28.78 기능 마커 100% 보존 — 블루·골드 테마 · FEEL 손맛 4종 · PBR/콘/도시/할로 · 5단계 상자 연출 · VRM 아바타',
          all(k in css for k in ['#091e42', '#38d6ff', '#ffd233', '.co-beam', '.co-summary', '.co-card.rainbow::after'])
          and all(k in mn for k in ['FEEL.INPUT_BUFFER_S', 'swingBuf', 'jumpQueuedAt', 'telegraph('])
          and all(k in uij for k in ['_chestFlashSeq', '_chestCoinArc', '_chestShowSummary', 'chestState()', 'chestTap()'])
          and all(k in cj for k in ['spot-cones', 'buildCityDensity(', 'addGlowHalos('])
          and 'loadVrmAvatar' in vrm and 'rightUpperLeg' in vrm and 'leftUpperLeg' in vrm, {})

    check('A4 v1.28.79 수정 마커 100% 보존 — IK 발 재심기(yaw·tele) · 빛 코어/오픈 글로우 끝 opacity 0 · 모달 blur · 도감 등급 도우미',
          'dyaw > 0.6' in ath and 'st.yaw' in ath and 'st.hx' in ath and 'tele' in ath and 'st.tp' in ath
          and 'coCoreBurst' in css and 'stage-3 .co-core' in css and 'coOpenGlow' in css
          and 'backdrop-filter: blur(12px)' in css and 'rgba(4, 12, 28, 0.9)' in css
          and 'chestSkinGradeKey' in uij and 'skinById' in uij, {})

    # v1.28.80 정적 마커
    check('A5 v1.28.80 썸네일 마커 — renderBag WebP <img> · 6등급 광채 배경CSS · 상자 스킨 카드 WebP · ?v=1.28.80',
          'assets/rackets/\' + sk.id + \'.webp?v=1.28.80' in uij and 'bs-thumb' in uij and 'cr-ico-skin' in uij and 'skinId' in uij
          and all(k in css for k in ['.bag-skin .bs-swatch', '.bs-thumb', 'gr-n', 'gr-e', 'gr-l', 'gr-h', 'cr-ico-skin']),
          {'ui': 'bs-thumb' in uij, 'css': '.bag-skin .bs-swatch' in css})

    import re as _re
    uij_nc = _re.sub(r'/\*.*?\*/', '', uij, flags=_re.S)
    check('A6 v1.28.80 라켓 코드 탭 제거 — order 9탭 · _renderImport/parseRacketInput/exportCode UI 삭제 · shopTab import 폴백',
          "['import'" not in uij_nc and '_renderImport' not in uij_nc and 'parseRacketInput' not in uij_nc and 'applyImported' not in uij_nc
          and 'function exportCode' not in uij_nc and ">'라켓 코드'<" not in uij_nc
          and "['preset', '프리셋'], ['evolve', '진화'], ['body', '바디'], ['frame', '프레임'], ['string', '거트'], ['grip', '그립'], ['stencil', '스텐실'], ['charm', '참'], ['effect', '효과']" in uij
          and "if (this.shopTab === 'import') this.shopTab = 'preset';" in uij,
          {'imp': uij.count("['import'"), 'code': uij.count('라켓 코드')})

    check('A7 v1.28.80 60fps — frame() 로비 33ms 스로틀 제거(경과시간 조건 0) · 탭숨김/viewer 일시정지 유지 · 메뉴 blur 0',
          'G.lobbyRenders = (G.lobbyRenders || 0) + 1;' in mn
          and "G.phase === 'menu' && now - (G._lastLobbyRender || 0) < 33" not in mn and 'lobbyRenders' in mn
          and 'document.hidden' in mn and '!viewer.open' in mn, {})

    check('A8 v1.28.80 로비 포즈/톡! — 남/여 4종 목록 · _lobbyPose/_lobbyAct · lobbyTap · 하트 + 접지그림자 + VRM 미소',
          'LOBBY_TAP_SIWOO' in ath and 'LOBBY_TAP_HARIN' in ath and '_lobbyPose(' in ath and '_lobbyAct(' in ath
          and 'lobbyTap(id)' in ath and 'lobbySmile' in ath and 'lobbyK' in ath and 's.lobby' in ath
          and 'lobbyTapList' in mn and 'spawnLobbyHearts' in mn and 'lobbyHeadScreen' in mn
          and 'lobbyContact' in mn and 'lobby-contact' in cj and 'lobby-bubble' in html and 'lobby-hearts' in html
          and 'lobbySmile' in vrm and 'lobbyHappy' in vrm
          and all(k in css for k in ['.lobby-bubble', '.lobby-hearts .lh', '.lobby-bubble.heart']),
          {})

    check('A9 v1.28.80 헤어핀 물리 — targetZ 0.82+pow*0.55 / 0.76+pow*0.34 · 저점 0.42m 미만만 lift',
          'targetZ = 0.82 + pow * 0.55' in mn and 'targetZ = 0.76 + pow * 0.34' in mn
          and "if (type === 'hairpin' && contact.y < 0.42) type = 'lift';" in mn
          and "if (type === 'crossHairpin' && contact.y < 0.42) type = 'lift';" in mn
          and '0.82 + (1 - pow)' not in mn and '0.76 + (1 - pow)' not in mn, {})

    check('A10 v1.28.80 물 마시기 — 인터벌 흰 워시 제거 · 물병 불투명 스포츠병 · restView drinkPhase · AI 도발 말풍선(이모지+한마디)',
          'rgba(4, 14, 34, 0.72) 0%, rgba(4, 14, 34, 0.30) 12%' in css
          and '#setbreak.interval-lite .overlay-card' in css and '.emote-bubble .eb-emo' in css and '.emote-bubble.ai .eb-emo' in css
          and 'drinkPhase(' in rv and 'transparent: true' not in rv
          and 'bottleBodyMat' in ath and 'transparent: true' not in ath.split('this.bottleProp = new THREE.Group();')[1].split('this.towelProp')[0]
          and 'restDrinkLift' in ath and 'gulp' in ath
          and 'EMOTE_LINES' in mn and 'aiTaunt(' in mn and "aiTaunt(Math.random() < 0.6 ? 'smirk_sip'" in mn
          and 'emoteLine(' in mn and 'ath.root.updateMatrixWorld(true)' in mn, {})

    check('A11 v1.28.80 즉시 개봉·연승 보너스 — openChestDirect/_rollChestReward · claimTrophyRoad direct · streakTrophyBonus(3/5/10/15)',
          'export function openChestDirect(' in stj and 'function _rollChestReward(' in stj
          and 'return { ok: true, id, chest: m.chest, direct: true, reward: rr, text: rewardText(m) };' in stj
          and 'export function streakTrophyBonus(' in stj and 'if (st >= 15) return 8;' in stj and 'if (st >= 10) return 6;' in stj
          and 'if (st >= 5) return 4;' in stj and 'if (st >= 3) return 2;' in stj
          and 'streakTrophyBonus(prog.streak || 0)' in mn and 'this.showChestReward(r.reward)' in uij and 'st-tr' in uij, {})

    check('A12 v1.28.80 상대 서브 위치 — ctx.serveSpot · Opponent.update serveSpot · placeForServe vx/vz 0',
          'serveSpot: G.phase === \'serve\' && G.match.server === \'ai\'' in mn
          and 'ctx.serveSpot' in aij and 'opponent.vx = 0; opponent.vz = 0;' in mn, {})

    check('A13 v1.28.80 관중 리워크 — 어두운 팔레트 · 캡슐 반높이 0.278 정착 · 미세 블러 · 보케 점',
          'CAP_HALF = 0.278' in cj and 'crowd-bokeh' in cj and "g.filter = 'blur(1.25px)'" in cj
          and '0x14213a' in cj and '0xefb02c' not in cj.split('const crowdCols')[1].split(';')[0]
          and "'#1d2f4d'" in cj and 'hzAll' in cj, {})

    # 자산 — 31종 WebP
    try:
        catalog = json.loads(get('assets/rackets/_index.json')[1]) if False else None
    except Exception:
        catalog = None
    ids = sorted((f[:-5] for f in os.listdir(os.path.join(ROOT, 'assets', 'rackets')) if f.endswith('.webp'))) if os.path.isdir(os.path.join(ROOT, 'assets', 'rackets')) else []
    sizes = {}
    okwebp = len(ids) == 31
    for i in ids:
        try:
            st, b = get('assets/rackets/' + i + '.webp')
            sizes[i] = len(b)
            if st != 200 or len(b) < 1500 or b[:4] != b'RIFF' or b[8:12] != b'WEBP':
                okwebp = False
        except Exception as ex:
            okwebp = False
            sizes[i] = str(ex)
    check('A14 31종 3D 썸네일 WebP — 파일 %d개 · 총 %.0fKB · 최소 %.1fKB · 전부 RIFF/WEBP' % (
        len(ids), sum(v for v in sizes.values() if isinstance(v, int)) / 1024,
        min([v for v in sizes.values() if isinstance(v, int)] or [0]) / 1024),
          okwebp, {'n': len(ids), 'miss': [k for k, v in sizes.items() if not isinstance(v, int)]})
    try:
        sh_shell = gett('sw.js')[1]
    except Exception:
        sh_shell = ''
    check('A15 sw.js SHELL — assets/rackets 31종 · js/vrm-avatar.js 캐시 포함',
          sh_shell.count("'./assets/rackets/") == 31 and "'./js/vrm-avatar.js?v=' + VERSION" in sh_shell, {'n': sh_shell.count("'./assets/rackets/")})

# ================= 브라우저 =================
with sync_playwright() as p:
    br = P.launch(p)

    # ---------- M. 시우 로직/동작 (390·스크린샷 1장) ----------
    ctx, pg, errs = boot(br, 390, 844, tag='M', settle=600)
    seed(pg)

    # T3 로비 60fps 렌더
    r3 = pg.evaluate("""() => { const S = window.__SR; S.ui.showPane('play'); S.toMenu(); for (let k = 0; k < 12; k++) S.tick(1/60);
      const a = S.lobbyState(); for (let i = 0; i < 8; i++) S.frame(); const b = S.lobbyState();
      const blurs = []; document.querySelectorAll('#menu *').forEach(e => { const cs = getComputedStyle(e);
        if (cs.backdropFilter && cs.backdropFilter !== 'none') blurs.push(e.id || String(e.className).slice(0, 24)); });
      return { dFrames: b.frames - a.frames, dRenders: b.renders - a.renders, renders: b.renders, blurs: blurs.length, calls: S.info().calls }; }""")
    check('T3 로비 60fps — frame() 8회 → 프레임 %d · 렌더 %d (30fps 캡 해제) · 메뉴 backdrop-filter %d개 · 드로우콜 %d(≤350)' % (
        r3['dFrames'], r3['dRenders'], r3['blurs'], r3['calls']),
          r3['dFrames'] == 8 and r3['dRenders'] == 8 and r3['blurs'] == 0 and r3['calls'] <= 350, r3)

    # T4 로비 포즈/접지 (시우)
    pg.evaluate("() => { const S = window.__SR; if (S.avatar() !== 'siwoo') S.setAvatar('siwoo', {toast:false}); S.ui.showPane('play'); S.toMenu(); for (let k = 0; k < 8; k++) S.tick(1/60); }")
    pg.wait_for_timeout(150)
    try:
        pg.wait_for_function("() => window.__SR.vrmState().status === 'ready'", timeout=40000)
    except Exception:
        pass
    pg.evaluate("() => { const S = window.__SR; for (let i = 0; i < 70; i++) S.tick(1/60); }")
    FOOT_JS = r"""() => {
      const S = window.__SR; const ath = S.body(); const root = ath.root; root.updateMatrixWorld(true);
      let h = null; for (const c of root.children) if (c.name && c.name.indexOf('vrm-avatar-') === 0) h = c;
      if (!h) return { err: 'novrm' };
      const b = (n) => h.getObjectByName(n);
      const ys = { l: [], r: [], body: [], hips: [], head: [] };
      for (let i = 0; i < 70; i++) { S.tick(1/60); root.updateMatrixWorld(true);
        ys.l.push(b('J_Bip_L_Foot').matrixWorld.elements[13]); ys.r.push(b('J_Bip_R_Foot').matrixWorld.elements[13]);
        ys.body.push(ath.body.position.y); ys.hips.push(ath.hips.position.y); ys.head.push(ath.head.position.y); }
      const sp = (a) => +(Math.max(...a) - Math.min(...a)).toFixed(4);
      return { spanL: sp(ys.l), spanR: sp(ys.r), spanBody: sp(ys.body), spanHips: sp(ys.hips), spanHead: sp(ys.head),
        footY: +ys.l[ys.l.length - 1].toFixed(3), headY: +ys.head[ys.head.length - 1].toFixed(3),
        lobbyK: +ath.lobbyK.toFixed(2), smile: +ath.lobbySmile.toFixed(2), female: ath._isFemale === true,
        shoulderL: [+ath.armL.shoulder.rotation.x.toFixed(2), +ath.armL.shoulder.rotation.z.toFixed(2)], elbowL: +ath.armL.elbow.rotation.x.toFixed(2),
        shoulderR: [+ath.armR.shoulder.rotation.x.toFixed(2), +ath.armR.shoulder.rotation.z.toFixed(2)], elbowR: +ath.armR.elbow.rotation.x.toFixed(2),
        headZ: +ath.head.rotation.z.toFixed(2), contact: S.lobby.state().contact };
    }"""
    f_sw = pg.evaluate(FOOT_JS)
    m_sw = legs(pg)
    check('T4a 로비(시우) 발 고정 — 발 y 흔들림 %.4f/%.4f · 몸통 y %.4f · 골반 %.4f (붕붕 뜸 0) · 발높이 %.3f' % (
        f_sw.get('spanL', -1), f_sw.get('spanR', -1), f_sw.get('spanBody', -1), f_sw.get('spanHips', -1), f_sw.get('footY', -1)),
          f_sw.get('spanL', 1) < 0.008 and f_sw.get('spanR', 1) < 0.008 and f_sw.get('spanBody', 1) < 0.006 and f_sw.get('spanHips', 1) < 0.02
          and 0.07 <= f_sw.get('footY', 0) <= 0.24 and f_sw.get('lobbyK', 0) >= 0.9, f_sw)
    check('T4b 로비(시우) 포즈/접지 — 다리 비교차(발목 간격 %.3f · 무릎 %.3f) · 라켓팔 어깨 %.2f/팔꿈치 %.2f · 미소 %.2f · 접지그림자 %s(%s,%s)' % (
        m_sw.get('sepAnkle', -9), m_sw.get('sepKnee', -9), f_sw['shoulderL'][0], f_sw['elbowL'], f_sw['smile'],
        (f_sw.get('contact') or {}).get('on'), (f_sw.get('contact') or {}).get('sx'), (f_sw.get('contact') or {}).get('sz')),
          centered_ok(m_sw, 0.34, 0.12) and f_sw['shoulderL'][0] < -0.35 and f_sw['elbowL'] < -1.4
          and 0.2 <= f_sw['smile'] <= 0.45 and (f_sw.get('contact') or {}).get('on') is True, {'m': m_sw, 'f': f_sw})

    # T5 로비 톡! (시우) — 순환 4종 + 인게임 전용 거절
    r5 = pg.evaluate("""() => { const S = window.__SR; const out = [];
      for (let i = 0; i < 5; i++) { const r = S.lobby.tap(); const b = document.getElementById('lobby-bubble');
        out.push({ ok: r.ok, id: r.id, icon: r.icon, line: r.line, show: b.classList.contains('show'), txt: b.textContent, hearts: r.hearts });
        for (let k = 0; k < 85; k++) S.tick(1/60); }
      const bad = ['fist', 'smirk_sip', 'guitar', 'yawn', 'salute', 'polish_trophy', 'floor_roar', 'knee_roar', 'racket_toss']
        .map(id => [id, S.lobby.tap(id).ok, S.body().lobbyTap(id)]);
      const disc = S.lobby.tap('wave_both').ok;
      return { out, bad, disc, smile: S.body().lobbySmile }; }""")
    ids_sw = [o['id'] for o in r5['out']]
    check('T5a 로비 톡!(시우) 순환 — %s · 말풍선 표시 %s · 인게임 도발/세리머니 9종 전부 거절 %s · 하린 전용 거절 %s' % (
        ids_sw, all(o['show'] and o['txt'] for o in r5['out']), all(not x[1] and x[2] is False for x in r5['bad']), r5['disc'] is False),
          ids_sw == ['fist_bump', 'cool_hi', 'racket_tap', 'cheer_up', 'fist_bump']
          and all(o['show'] and o['icon'] in o['txt'] and o['line'] in o['txt'] for o in r5['out'])
          and all(not x[1] and x[2] is False for x in r5['bad']) and r5['disc'] is False, r5)

    # 시우 유휴 캡처(비교 시트용) — 톡! 말풍선·토스트 정리 + 클린 메뉴(승급 배너 없음)
    pg.evaluate("""() => { const S = window.__SR;
      S.ui.setEmoteBubble('me', '', false); S.G.emoteFxSelf = { me: 0, ai: 0, meIcon: '', aiIcon: '', meTxt: '', aiTxt: '' };
      S.G.lobbyTapUntil = 0; const lb = document.getElementById('lobby-bubble'); if (lb) lb.classList.remove('show');
      S.setUnlockedLeague(0); S.setTrophy(100); S.save.trophyRoad = { claimed: [] }; S.ui.refreshMenu();
      const t = document.getElementById('toast'); if (t) t.remove();
      for (let k = 0; k < 30; k++) S.tick(1/60); }""")
    shot(pg, os.path.join(SCR, 'v12880-lobby-siwoo-fixed.png'))

    # T5c 실제 클릭(#menu .menu-center)으로 톡! 반응
    before_seq = pg.evaluate("() => window.__SR.lobby.state().seq")
    try:
        pg.mouse.click(195, 430)
        pg.wait_for_timeout(200)
    except Exception as ex:
        print('click err', ex)
    after = pg.evaluate("() => ({ seq: window.__SR.lobby.state().seq, last: window.__SR.lobby.state().last && window.__SR.lobby.state().last.id })")
    check('T5c 로비 캐릭터 탭(실제 클릭) → 톡! 반응 발동 — seq %s→%s · id %s' % (before_seq, after['seq'], after['last']),
          after['seq'] == before_seq + 1 and after['last'] in ('fist_bump', 'cool_hi', 'racket_tap', 'cheer_up'), after)

    # H. 헤어핀 물리
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); S.setTrophy(120); S.start({view:'3p'}); S.step(0.4); S.ui.hint(''); }")
    pg.wait_for_timeout(200)
    HP = """(pow) => { const S = window.__SR, G = S.G;
      for (let k = 0; k < 50; k++) S.tick(1/60);
      S.setupRally({ x: 0.10, y: 1.10, z: -0.72, vx: 0, vy: -0.5, vz: -0.35, px: 0.10, pz: -1.10, from: 'ai' });
      G.lastShotType = 'drop'; G.lastHit = 'ai';
      const before = G.matchStats.hits || 0;
      /* 좌우/깊이 랜덤 산포 제거(결정적 검증): Math.random = 0.5 고정 후 복원 */
      const origRnd = Math.random; Math.random = () => 0.5;
      try {
        S.gesture('up', pow, {});
        for (let i = 0; i < 90 && !((G.matchStats.hits || 0) > before); i++) S.tick(1/240);
      } finally { Math.random = origRnd; }
      const info = G.lastShotInfo ? { type: G.lastShotInfo.type, targetZ: G.lastShotInfo.targetZ, pow: G.lastShotInfo.pow, q: G.lastShotInfo.q, contactY: G.lastShotInfo.contactY } : null;
      const st = { x: G.sh.x, y: G.sh.y, z: G.sh.z, vx: G.sh.vx, vy: G.sh.vy, vz: G.sh.vz };
      const r = S.phys.settleShot(st, st, { dt: 1/120, maxT: 8 });
      return { hit: (G.matchStats.hits || 0) - before, info, landZ: +r.landZ.toFixed(2), landX: +r.landX.toFixed(2), hitNet: !!r.hitNet, tape: !!r.tape, lastType: G.lastShotType }; }"""
    hp_soft = pg.evaluate(HP, 0.2)
    hp_hard = pg.evaluate(HP, 0.7)
    check('H1 헤어핀 물리 — 살살(0.2): %s → 착지 z %.2f · 세게(0.7): %s → 착지 z %.2f · 네트 통과 %s/%s · 전위 착지(z<1.98) %s' % (
        (hp_soft.get('info') or {}).get('type'), hp_soft.get('landZ', -9), (hp_hard.get('info') or {}).get('type'), hp_hard.get('landZ', -9),
        not hp_soft.get('hitNet'), not hp_hard.get('hitNet'), hp_soft.get('landZ', 9) < 1.98 and hp_hard.get('landZ', 9) < 1.98),
          hp_soft.get('hit') == 1 and hp_hard.get('hit') == 1
          and (hp_soft.get('info') or {}).get('type') == 'hairpin' and (hp_hard.get('info') or {}).get('type') == 'hairpin'
          and hp_soft['landZ'] < hp_hard['landZ'] and hp_soft['landZ'] >= 0.98 and 0.9 <= hp_soft['landZ'] < 1.98
          and 0.98 <= hp_hard['landZ'] < 1.98 and not hp_soft['hitNet'] and not hp_hard['hitNet'],
          {'soft': hp_soft, 'hard': hp_hard})

    # W. 물 마시기 + 흰 잔상 0 + AI 도발 말풍선 (1p)
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); S.setTrophy(120); S.start({view:'1p'}); S.step(0.4); S.ui.hint(''); }")
    pg.wait_for_timeout(200)
    w1 = pg.evaluate("""() => { const S = window.__SR, G = S.G;
      S.score(5, 3); S.award('me', 'IN');
      let found = -1; for (let i = 0; i < 140; i++) { S.tick(1/60); const iv = S.interval(); if (iv.rest || G.phase === 'setbreak') { found = i; break; } }
      const taunt = S.aiTaunt('smirk_sip');
      for (let i = 0; i < 42; i++) S.tick(1/60);
      return { found, taunt }; }""")
    pg.wait_for_timeout(300)   # 말풍선 팝 애니메이션(scale .5→1, 0.18s) 완료 후 크기 측정
    w2 = pg.evaluate("""() => { const S = window.__SR, G = S.G; const ath = S.body(); ath.root.updateMatrixWorld(true);
      const V = ath.root.position.constructor; const hp = new V(); ath.armR.hand.getWorldPosition(hp); const hd = new V(); ath.head.getWorldPosition(hd);
      const b = document.getElementById('emote-bubble-ai'); const br = b.getBoundingClientRect();
      const sb = document.getElementById('setbreak'); const cs = getComputedStyle(sb);
      const card = document.querySelector('#setbreak .overlay-card'); const cc = getComputedStyle(card);
      const iv = S.interval();
      return { phase: G.phase, rest: iv.rest, restView: iv.restView, bodyRest: iv.bodyRest,
        handMouth: +hp.distanceTo(hd).toFixed(2), bottleVis: ath.bottleProp.visible, bottleRotX: +ath.bottleProp.rotation.x.toFixed(2),
        headRotX: +ath.head.rotation.x.toFixed(2), restA: ath.restA ? ath.restA.kind : null,
        bubble: { cls: b.className, txt: b.textContent, rect: [Math.round(br.x), Math.round(br.y), Math.round(br.width), Math.round(br.height)] },
        oppEmote: !!(S.opp().athlete && S.opp().athlete.emoteA),
        sbBg: cs.backgroundImage, sbBf: cs.backdropFilter, cardBg: cc.backgroundImage, cardW: Math.round(card.getBoundingClientRect().width) }; }""")
    bub = w2.get('bubble') or {}
    bx, by, bw, bh = (bub.get('rect') or [0, 0, 0, 0])
    check('W1 물 마시기(1p) — 인터벌 진입 f%d · rest %s(%.2fs) · restView %s · 손-머리 %.2f · 병 표시 %s(기울기 %.2f) · 고개 %.2f' % (
        w1['found'], (w2.get('rest') or {}).get('kind'), (w2.get('rest') or {}).get('t', 0), (w2.get('restView') or {}).get('kind'),
        w2.get('handMouth', 9), w2.get('bottleVis'), w2.get('bottleRotX', 0), w2.get('headRotX', 0)),
          w1['found'] >= 0 and (w2.get('rest') or {}).get('kind') == 'drink' and w2.get('bodyRest') is True
          and (w2.get('restView') or {}).get('kind') == 'drink' and w2.get('handMouth', 9) <= 0.22
          and w2.get('bottleVis') is True and w2.get('bottleRotX', 0) <= -0.7 and w2.get('headRotX', 0) <= -0.2, {'w1': w1, 'w2': w2})
    check('W2 물 마실 때 흰색 잔상 0 — 인터벌 배경에 흰 워시 없음(%s) · blur 없음(%s) · 카드 어두운 유리(%.0fpx)' % (
        'white' if '255, 255, 255' in (w2.get('sbBg') or '') else 'clean', w2.get('sbBf'), w2.get('cardW', 0)),
          '255, 255, 255' not in (w2.get('sbBg') or '') and 'rgba(255' not in (w2.get('sbBg') or '')
          and w2.get('sbBf') == 'none' and 'rgba(16, 40, 84' in (w2.get('cardBg') or ''), {'bg': (w2.get('sbBg') or '')[:120]})
    check('W3 상대 도발 말풍선(1p) — 표시 %s · 내용 "%s" · 화면 위치 %s · 크기 %dx%d · AI 감정표현 %s' % (
        'show' in (bub.get('cls') or ''), bub.get('txt'), [bx, by], bw, bh, w2.get('oppEmote')),
          'show' in (bub.get('cls') or '') and '여유롭지?' in (bub.get('txt') or '') and '😏' in (bub.get('txt') or '')
          and 0 <= bx and bx + bw <= 390 and 90 <= by <= 560 and bw >= 100 and bh >= 55 and w2.get('oppEmote') is True, bub)
    pg.evaluate("() => { try { window.__SR.G.rest = null; } catch (e) {} }")

    # C. 트로피 로드 보상 상자 즉시 개봉
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.15); try { S.ui.closeChestReward(true); } catch (e) {} }")
    c1 = pg.evaluate("""() => { const S = window.__SR;
      S.save.trophyRoad = { claimed: [] }; S.setTrophy(320);
      S.save.chests.slots = [null, null, null, null]; if (S.save.chests.unlocking != null) S.save.chests.unlocking = -1;
      const rows = S.trophyRoad().filter(x => x.state === 'claimable').map(x => x.id);
      const coins0 = S.save.coins; const opened0 = S.save.chests.opened || 0;
      const res = S.ui.claimTrophyRoadTap('tr300');
      const slotsUsed = (S.save.chests.slots || []).filter(Boolean).length;
      const ov = document.getElementById('chestopen');
      const st = S.ui.chestState ? S.ui.chestState() : null;
      return { rows, ok: res.ok, direct: res.direct, chest: res.chest, coinsGained: res.reward ? res.reward.coins + (res.reward.bonusCoin || 0) : 0,
        slotsUsed, ovHidden: ov.classList.contains('hidden'), coActive: !!S.ui._co, stage: st ? st.stage : null, taps: st ? st.taps : null,
        claimed: (S.save.trophyRoad.claimed || []).slice(), opened: (S.save.chests.opened || 0) - opened0, coinDelta: S.save.coins - coins0 }; }""")
    c2 = pg.evaluate("""() => { const S = window.__SR; const s0 = S.ui.chestState();
      S.ui.chestTap(); S.ui.chestTap(); S.ui.chestTap(); S.ui.chestTap();
      const s1 = S.ui.chestState(); return { stage0: s0.stage, stage1: s1.stage, taps1: s1.taps, cards: (S.ui._co && S.ui._co.cards) ? S.ui._co.cards.length : null,
        ovHidden: document.getElementById('chestopen').classList.contains('hidden') }; }""")
    check('C1 트로피 보상 상자 즉시 개봉 — 수령 %s(직접 %s · %s상자) · 슬롯 사용 %d칸 · 상자 열림 연출 active=%s · 5단계 탭 %.1f→%.1f · 골드 +%d' % (
        c1['ok'], c1['direct'], c1['chest'], c1['slotsUsed'], c1['coActive'], c1.get('taps') or 0, c2.get('taps1') or 0, c1['coinDelta']),
          c1['ok'] and c1['direct'] is True and c1['chest'] == 'wood' and c1['slotsUsed'] == 0 and c1['ovHidden'] is False
          and c1['coActive'] is True and c1['claimed'] == ['tr300'] and c1['opened'] == 1 and c1['coinDelta'] > 0
          and c2['stage1'] >= c2['stage0'], {'c1': c1, 'c2': c2})
    # 슬롯 가득이어도 수령
    c3 = pg.evaluate("""() => { const S = window.__SR; try { S.ui.closeChestReward(true); } catch (e) {}
      S.toMenu(); S.step(0.1);
      S.save.trophyRoad = { claimed: [] }; S.setTrophy(720);
      S.save.chests.slots = [{ type: 'wood', state: 'ready', endsAt: 0 }, { type: 'wood', state: 'ready', endsAt: 0 }, { type: 'rare', state: 'ready', endsAt: 0 }, { type: 'epic', state: 'ready', endsAt: 0 }];
      S.save.chests.unlocking = -1;
      const res = S.ui.claimTrophyRoadTap('tr700');
      try { S.ui.closeChestReward(true); } catch (e) {}
      return { ok: res.ok, direct: res.direct, chest: res.chest, slots: S.save.chests.slots.filter(Boolean).length }; }""")
    check('C2 상자 칸 4칸 가득이어도 트로피 보상 즉시 개봉 — ok=%s direct=%s chest=%s (슬롯 %d칸 유지)' % (
        c3['ok'], c3['direct'], c3['chest'], c3['slots']),
          c3['ok'] is True and c3['direct'] is True and c3['chest'] == 'rare' and c3['slots'] == 4, c3)

    # S. 연승 트로피 보너스
    s_map = pg.evaluate("() => [0,1,2,3,4,5,9,10,14,15,20].map(n => [n, window.__SR.streakTrophy(n)])")
    WIN_JS = """(st) => { const S = window.__SR; S.toMenu(); S.step(0.15);
      S.save.trophyRoad = { claimed: [] }; S.setUnlockedLeague(1); S.setTrophy(120); S.setStreak(st);
      try { S.ui.closeChestReward(true); } catch (e) {}
      S.start({ view: '3p' }); S.step(0.5);
      const t0 = S.trophy().trophy;
      S.score(10, 3); S.award('me', 'IN'); S.step(0.6); S.step(3.2);
      const badge = document.querySelector('#res-streak .st-tr');
      return { streak: S.save.profile.streak, delta: S.trophy().trophy - t0, badge: badge ? badge.textContent : null,
        result: !document.getElementById('result').classList.contains('hidden') }; }"""
    w0 = pg.evaluate(WIN_JS, 0)
    w3 = pg.evaluate(WIN_JS, 2)
    w15 = pg.evaluate(WIN_JS, 14)
    s15 = pg.evaluate("() => ({ streak: window.__SR.save.profile.streak, best: window.__SR.save.profile.bestStreak })")
    check('S1 연승 트로피 보너스 표 — %s' % (s_map,),
          s_map == [[0, 0], [1, 0], [2, 0], [3, 2], [4, 2], [5, 4], [9, 4], [10, 6], [14, 6], [15, 8], [20, 8]], s_map)
    check('S2 실제 승리 정산 — 연승0 delta %d / 2연승→3연승 delta %d(+%d) · 14연승→15연승 delta %d(+%d) · 배지 "%s" · 결과화면 %s' % (
        w0['delta'], w3['delta'], w3['delta'] - w0['delta'], w15['delta'], w15['delta'] - w0['delta'], w3.get('badge'), w3.get('result')),
          w3['streak'] == 3 and w3['delta'] == w0['delta'] + 2 and w15['delta'] == w0['delta'] + 8
          and w3.get('badge') == '🔥 3연승 보너스 🏆 +2' and w15.get('badge') == '🔥 15연승 보너스 🏆 +8' and w3.get('result') is True,
          {'w0': w0, 'w3': w3, 'w15': w15})
    check('S3 15연승 🔑+1 기존 보상 유지 — streak %s · best %s (열쇠 지급은 settleMatch 그대로)' % (s15['streak'], s15['best']),
          s15['streak'] == 15 and s15['best'] == 15, s15)

    # V. 상대 서브 위치 (짝/홀 · 대각선 박스 정합)
    vres = []
    for pts, want in [((0, 0), 'ai_even'), ((1, 0), 'ai_even'), ((0, 1), 'ai_odd')]:
        pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.12); S.start({ view: '3p' }); S.step(0.35); }")
        rr = pg.evaluate("""(pts) => { const S = window.__SR, G = S.G;
          S.score(pts[0], pts[1]); S.testServe('ai');
          for (let i = 0; i < 4; i++) S.tick(1/60);
          const ri = S.rulesInfo();
          return { signMe: ri.serveCourtSign, tsign: ri.serveTargetSign, boxAi: ri.serveBoxAi, server: ri.server,
            opp: { x: +S.opp().x.toFixed(2), z: +S.opp().z.toFixed(2) }, p: { x: +S.P.x.toFixed(2), z: +S.P.z.toFixed(2) },
            sh: { x: +G.sh.x.toFixed(2), z: +G.sh.z.toFixed(2) }, phase: G.phase }; }""", list(pts))
        ai_score = pts[1]
        ai_sign = 1 if ai_score % 2 == 0 else -1
        diag_sign = -ai_sign
        ok = (abs(rr['opp']['x'] - ai_sign * 1.05) <= 0.03 and abs(rr['opp']['z'] - 2.2) <= 0.03
              and abs(rr['p']['x'] - diag_sign * 1.15) <= 0.03 and abs(rr['p']['z'] + 3.3) <= 0.03
              and rr['boxAi']['xSign'] == diag_sign and rr['tsign'] == diag_sign
              and (rr['sh']['x'] * ai_sign) > 0 and abs(rr['sh']['z'] - 1.71) <= 0.25)
        vres.append({'pts': list(pts), 'aiSign': ai_sign, 'diag': diag_sign, 'r': rr, 'ok': ok})
    check('V1 상대 서브 위치 정합 — 서버(AI) 서는 x/z · 내 리시브 x/z · 셔틀 손 위치 · 착지 박스 xSign 4가지 전부 일치: %s' % (
        [(v['pts'], v['ok'], v['r']['opp'], v['r']['p'], v['r']['boxAi']['xSign']) for v in vres]),
          all(v['ok'] for v in vres), vres)
    vme = []
    for pts in [(0, 0), (1, 0), (0, 1), (2, 0)]:
        pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.12); S.start({ view: '3p' }); S.step(0.35); }")
        rr = pg.evaluate("""(pts) => { const S = window.__SR; S.score(pts[0], pts[1]); S.testServe('me');
          for (let i = 0; i < 3; i++) S.tick(1/60); const ri = S.rulesInfo();
          return { sign: ri.serveCourtSign, tsign: ri.serveTargetSign, box: ri.serveBox, p: { x: +S.P.x.toFixed(2), z: +S.P.z.toFixed(2) } }; }""", list(pts))
        my_sign = 1 if pts[0] % 2 == 1 else -1
        vme.append({'pts': list(pts), 'ok': rr['sign'] == my_sign and rr['tsign'] == -my_sign and rr['box']['xSign'] == -my_sign
                     and abs(rr['p']['x'] - my_sign * 1.05) <= 0.03 and abs(rr['p']['z'] + 2.2) <= 0.03, 'r': rr})
    check('V2 내 서브(회귀) — 내 점수 짝/홀 서비스 코트·타깃 박스 대각 유지: %s' % [(v['pts'], v['ok']) for v in vme],
          all(v['ok'] for v in vme), vme)
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.12); S.start({ view: '3p' }); S.step(0.35); }")
    va = pg.evaluate("""() => { const S = window.__SR, G = S.G; S.score(0, 1); S.testServe('ai');
      for (let i = 0; i < 150 && G.phase === 'serve'; i++) S.tick(1/60);
      const box = S.rulesInfo().serveBoxAi;
      const st = { x: G.sh.x, y: G.sh.y, z: G.sh.z, vx: G.sh.vx, vy: G.sh.vy, vz: G.sh.vz };
      const r = S.phys.settleShot(st, st, { dt: 1/120, maxT: 8 });
      const fault = S.boxCheck(r.landX, r.landZ, 'ai');
      return { phase: G.phase, server: G.match.server, sh: { x: +G.sh.x.toFixed(2), z: +G.sh.z.toFixed(2), vz: +G.sh.vz.toFixed(2) },
        land: [+r.landX.toFixed(2), +r.landZ.toFixed(2)], fault, box }; }""")
    check('V3 AI 서브 실행 — phase %s · 서버 %s · 셔틀 출발 z %.2f(vz %.2f) → 예상 착지 %s · 대각 박스(부호 %d) 폴트 %s' % (
        va['phase'], va['server'], va['sh']['z'], va['sh']['vz'], va.get('land'), va['box']['xSign'], va.get('fault')),
          va['phase'] == 'rally' and va['server'] == 'ai' and va['sh']['vz'] < -0.5 and va.get('fault') is None
          and va['land'][1] < 0 and va['land'][0] * va['box']['xSign'] > 0, va)
    check('P2 콘솔 오류 0 (로직 컨텍스트)', len(ERG(errs)) == 0, ERG(errs)[:4])
    ctx.close()

    # ---------- H. 하린 로비(포즈·톡!·하트) — 스크린샷 2장 ----------
    ctxH, pgH, errsH = boot(br, 390, 844, tag='H', settle=600,
        init="try { localStorage.setItem('courtsmash.save.v1', JSON.stringify({ avatar: 'harin', playerGender: 'female', v: 2 })); } catch (e) {}")
    pgH.evaluate("() => { const S = window.__SR; S.ui.showPane('play'); S.toMenu(); for (let k = 0; k < 8; k++) S.tick(1/60); }")
    try:
        pgH.wait_for_function("() => window.__SR.vrmState().status === 'ready' && window.__SR.avatar() === 'harin'", timeout=60000)
    except Exception:
        pass
    pgH.evaluate("() => { const S = window.__SR; for (let i = 0; i < 70; i++) S.tick(1/60); }")
    f_ha = pgH.evaluate(FOOT_JS)
    m_ha = legs(pgH)
    check('T4c 로비(하린) 발 고정·포즈 — 발 y 흔들림 %.4f · 몸통 %.4f · 다리 비교차(발목 %.3f) · 라켓팔 %.2f/%.2f · 고개 기울기 %.2f · 미소 %.2f · 접지그림자 %s' % (
        f_ha.get('spanL', -1), f_ha.get('spanBody', -1), m_ha.get('sepAnkle', -9), f_ha['shoulderL'][0], f_ha['elbowL'], f_ha.get('headZ', 0), f_ha.get('smile', -1),
        (f_ha.get('contact') or {}).get('on')),
          f_ha.get('female') is True and f_ha.get('spanL', 1) < 0.008 and f_ha.get('spanBody', 1) < 0.006
          and centered_ok(m_ha, 0.33, 0.12) and f_ha['shoulderL'][0] < -0.4 and f_ha['elbowL'] < -1.1
          and abs(f_ha.get('headZ', 0)) >= 0.05 and f_ha.get('smile', 0) >= 0.45 and (f_ha.get('contact') or {}).get('on') is True, {'m': m_ha, 'f': f_ha})
    shot(pgH, os.path.join(SCR, 'v12880-lobby-harin-fixed.png'))

    # T5b 하린 톡! 순환 4종 (하트는 실제 타이머로 떠오르므로 잠시 대기 후 opacity 확인)
    pgH.evaluate("() => { window.__SR.G.lobbyTapSeq = 0; }")
    out6 = []
    for i in range(4):
        rr = pgH.evaluate("""() => { const S = window.__SR; const r = S.lobby.tap(); const b = document.getElementById('lobby-bubble');
          const hs = [...document.querySelectorAll('#lobby-hearts .lh')];
          return { ok: r.ok, id: r.id, hearts: r.hearts, cls: b.className, show: b.classList.contains('show'), txt: b.textContent,
            heartDom: hs.length, heartGlyph: hs.map(e => e.textContent).join('') }; }""")
        if rr.get('hearts'):
            pgH.evaluate("() => { const S = window.__SR; for (let k = 0; k < 20; k++) S.tick(1/60); }")
            pgH.wait_for_timeout(170)
            rr['heartOp'] = pgH.evaluate("() => [...document.querySelectorAll('#lobby-hearts .lh')].map(e => e.style.opacity).join(',')")
            out6.append(rr)
            # 하린 톡! 캡처 — 하트가 머리 위에 떠오른 순간
            pgH.evaluate("() => { window.__SR.render(); }")
            try:
                pgH.screenshot(path=os.path.join(OUT, 'v12880-harin-tap-390.png'), timeout=20000)
            except Exception as ex:
                print('harin tap shot err', ex)
            pgH.evaluate("() => { const S = window.__SR; for (let k = 0; k < 95; k++) S.tick(1/60); }")
            continue
        out6.append(rr)
        pgH.evaluate("() => { const S = window.__SR; for (let k = 0; k < 95; k++) S.tick(1/60); }")
    badm = pgH.evaluate("() => window.__SR.lobby.tap('fist_bump').ok")
    ids_ha = [o['id'] for o in out6]
    wink = out6[2] if len(out6) > 2 else {}
    ops = [float(x) for x in (wink.get('heartOp') or '0').split(',') if x != '']
    check('T5b 로비 톡!(하린) 순환 — %s · 핑크 하트 💕 DOM %d개(%s) · 표시 opacity 최대 %.2f · bubble.heart=%s · 시우 전용 거절 %s' % (
        ids_ha, wink.get('heartDom', -1), wink.get('heartGlyph', ''), max(ops or [0]), 'heart' in (wink.get('cls') or ''), badm is False),
          ids_ha == ['wave_both', 'hop_giggle', 'wink_heart', 'excited'] and wink.get('hearts') is True
          and wink.get('heartDom', 0) == 6 and '💕' in (wink.get('heartGlyph') or '') and 'heart' in (wink.get('cls') or '')
          and max(ops or [0]) >= 0.5 and badm is False, {'out': out6, 'badm': badm})
    check('T5d 하린 컨텍스트 콘솔 오류 0', len(ERG(errsH)) == 0, ERG(errsH)[:4])
    ctxH.close()

    # ---------- A. 가방 썸네일 + 라켓 랩 (390) → 320 리사이즈 점검 (스크린샷 2장) ----------
    ctxA, pgA, errsA = boot(br, 390, 844, tag='bag', settle=600, wait_vrm=False)
    pgA.evaluate("""() => { const S = window.__SR; S.save.skins = { owned: S.skins.catalog().map(s => s.id) };
      S.ui.showPane('bag'); }""")
    pgA.wait_for_timeout(1200)
    bag = pgA.evaluate("""() => { const S = window.__SR; const sw = [...document.querySelectorAll('#bag-skins img.bs-thumb')];
      const swat = [...document.querySelectorAll('#bag-skins .bs-swatch')];
      const bgs = [...new Set(swat.map(e => getComputedStyle(e).backgroundImage))];
      window.scrollTo(0, 0); const el = document.getElementById('bag-skins'); if (el && el.scrollIntoView) el.scrollIntoView({ block: 'start' });
      return { n: sw.length, loaded: sw.filter(i => i.complete && i.naturalWidth > 0).length, broken: sw.filter(i => !(i.complete && i.naturalWidth > 0)).length,
        w: sw.length ? Math.round(sw[0].getBoundingClientRect().width) : 0, h: sw.length ? Math.round(sw[0].getBoundingClientRect().height) : 0,
        bgVariants: bgs.length, calls: S.info().calls,
        files: [...new Set(sw.map(i => (i.getAttribute('src') || '').split('/').pop().split('?')[0]))].length }; }""")
    shot(pgA, os.path.join(OUT, 'v12880-bag-3dthumbs-390.png'))
    check('T1 31종 3D 썸네일 가방 — img %d개 · 로드 %d · 깨짐 %d · %dx%dpx · 등급 광채 배경 %d종 · 파일 %d종' % (
        bag['n'], bag['loaded'], bag['broken'], bag['w'], bag['h'], bag['bgVariants'], bag['files']),
          bag['n'] == 31 and bag['loaded'] == 31 and bag['broken'] == 0 and bag['bgVariants'] >= 5 and bag['files'] == 31
          and bag['w'] >= 34, bag)

    pgA.evaluate("() => { const S = window.__SR; S.ui.showPane('play'); S.ui.openShop('preset'); }")
    pgA.wait_for_timeout(350)
    shop = pgA.evaluate("""() => { const tabs = [...document.querySelectorAll('#shop .shop-tab')].map(b => b.textContent);
      return { tabs, n: tabs.length, ban: tabs.filter(t => /코드|가져오기|import/i.test(t)).length,
        hasOld: document.getElementById('shop').innerHTML.includes('라켓 코드') || document.getElementById('shop').innerHTML.includes('가져오기'),
        hidden: document.getElementById('shop').classList.contains('hidden') }; }""")
    shot(pgA, os.path.join(OUT, 'v12880-racketlab-clean-390.png'))
    check('T2 라켓 랩 — 탭 %d개(%s) · 코드/가져오기 탭 %d · 옛 UI %s' % (shop['n'], ', '.join(shop['tabs']), shop['ban'], shop['hasOld']),
          shop['n'] == 9 and shop['ban'] == 0 and shop['hasOld'] is False and shop['hidden'] is False, shop)

    # 320×568 리사이즈 점검 (같은 페이지에서 뷰포트만 변경)
    try:
        pgA.evaluate("() => { const S = window.__SR; S.ui.closeShop(); S.ui.showPane('play'); S.toMenu(); S.step(0.1); }")
        pgA.set_viewport_size({'width': 320, 'height': 568})
        pgA.wait_for_timeout(450)
        pgA.evaluate("() => { const S = window.__SR; S.step(0.1); }")
        ov3 = pgA.evaluate("() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, calls: window.__SR.info().calls, iw: innerWidth, ih: innerHeight })")
    except Exception as ex:
        ov3 = {'err': str(ex), 'sw': 999, 'cw': 0, 'calls': 999}
    check('P3 320 로비 — 넘침 %d/%d · 드로우콜 %d(≤350)' % (ov3.get('sw', -1), ov3.get('cw', -1), ov3.get('calls', -1)),
          ov3.get('sw', 999) <= ov3.get('cw', 0) and ov3.get('calls', 999) <= 350, ov3)
    check('P5 320 콘솔 오류 0', len(ERG(errsA)) == 0, ERG(errsA)[:4])
    ctxA.close()

    # ---------- WS. 물 마시기 + 상대 도발(1p) / 상대 서브 위치(3p) — 스크린샷 2장 ----------
    ctxW, pgW, errsW = boot(br, 390, 844, tag='water', settle=500)
    pgW.evaluate("() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '1p' }); S.step(0.4); S.ui.hint(''); }")
    pgW.wait_for_timeout(400)
    pgW.evaluate("""() => { const S = window.__SR, G = S.G; S.score(5, 3); S.award('me', 'IN');
      for (let i = 0; i < 140; i++) { S.tick(1/60); if (G.phase === 'setbreak') break; }
      S.aiTaunt('smirk_sip'); for (let i = 0; i < 42; i++) S.tick(1/60); }""")
    shot(pgW, os.path.join(OUT, 'v12880-water-taunt-390.png'))
    # 상대 서브 위치 캡처 (3p · 점수 0:1 → AI 홀수 점수 = 왼쪽 서비스 코트, 대각선)
    pgW.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.12); S.setTrophy(120); S.start({ view: '3p' }); S.step(0.4); S.ui.hint(''); }")
    pgW.wait_for_timeout(300)
    pgW.evaluate("""() => { const S = window.__SR, G = S.G; S.score(0, 1); S.testServe('ai');
      for (let i = 0; i < 3; i++) S.step(1/60);
      S.camAt(0.2, 7.6, -7.4, 0.0, 0.15, 0.9, 52); }""")
    pgW.wait_for_timeout(100)
    try:
        pgW.screenshot(path=os.path.join(OUT, 'v12880-serve-box-390.png'), timeout=20000)
    except Exception as ex:
        print('serve shot err', ex)
    check('WS 캡처 컨텍스트 콘솔 오류 0', len(ERG(errsW)) == 0, ERG(errsW)[:3])
    ctxW.close()

    br.close()

# ---------- Z. 비교 시트 + 필수 캡처 확인 ----------
try:
    from PIL import Image, ImageDraw
    before = '/workspace/work/scratch80/v12879-before-siwoo.png'
    if not os.path.exists(before):
        # 오래된 before 스크린샷이 없으면 원본(nexus) 에서 찾아 복사
        cand = '/workspace/work/scratch80/lobby_now_siwoo.png'
        if os.path.exists(cand):
            before = cand
    imgs = []
    lab = []
    if os.path.exists(before):
        imgs.append(Image.open(before).convert('RGB').resize((390, 844)))
        lab.append('v1.28.79 (BEFORE)')
    for pth, l in [(os.path.join(SCR, 'v12880-lobby-siwoo-fixed.png'), 'v1.28.80 Siwoo'),
                   (os.path.join(SCR, 'v12880-lobby-harin-fixed.png'), 'v1.28.80 Harin')]:
        if os.path.exists(pth):
            imgs.append(Image.open(pth).convert('RGB').resize((390, 844)))
            lab.append(l)
    if len(imgs) >= 2:
        sheet = Image.new('RGB', (390 * len(imgs), 844 + 44), (8, 16, 30))
        d = ImageDraw.Draw(sheet)
        for i, im in enumerate(imgs):
            sheet.paste(im, (i * 390, 44))
            d.text((i * 390 + 12, 14), lab[i], fill=(230, 245, 255))
        sheet.save(os.path.join(OUT, 'v12880-lobby-pose-compare.png'))
except Exception as ex:
    print('compare sheet err', ex)

if not args.live:
    sizes = {}
    for f in need:
        fp = os.path.join(OUT, f)
        sizes[f] = os.path.getsize(fp) if os.path.exists(fp) else 0
    check('Z1 필수 캡처 %d종 /workspace/downloads' % len(need), all(v > 5000 for v in sizes.values()), sizes)

try:
    jp = os.path.join(OUT, 'verify-v12880%s.json' % ('-live' if args.live else ''))
    json.dump({'ver': VER, 'mode': 'live' if args.live else 'local', 'pass': len(res) - len(fails), 'total': len(res),
               'fails': fails, 'results': res}, open(jp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('saved', jp)
except Exception as ex:
    print('json save err', ex)

print('\n===== v1.28.80 %s : %d/%d PASS · FAIL %d =====' % ('LIVE' if args.live else 'LOCAL', len(res) - len(fails), len(res), len(fails)))
if fails:
    print('FAILS:')
    for f in fails:
        print('  -', f)
sys.exit(1 if fails else 0)
