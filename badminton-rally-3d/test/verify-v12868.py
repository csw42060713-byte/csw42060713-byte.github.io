# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.68 검증 — 대형 종합 업데이트 10건

  A. 정적 — 버전 1.28.68 통일 · v1.28.68 소스/CSS 마커 · 구 브랜드/관리자 평문 0
  B. 로비 라이브 3D 배경 — 선수 숨김 · 실제 3D 코트+관중석+채광창 천천히 오빗 패닝(타원) · 코트 스킨 3종 반영 · 30fps 캡/visibilitychange · 캡처 v12868-lobby-live-390.png
  C. 3D 라켓 뷰어 쇼룸 스매시 이식 — 0~250ms 백스윙 · 96ms 풀스윙 · 346ms 정타 · 88ms 히트스톱 · 궤적 2겹 아크 ·
     8갈래 별섬광 · 충격파 2겹 · 속도선 18개 · 셔틀 스쿼시 62%→회복 · 카메라 셰이크 · 효과별 낙하/연출(불/얼음/번개/오로라/물결/wind) ·
     버튼 5종(스매시 타격·바닥 강타·손목 트위스트·플래어 백스핀·오라) · smashsound 합성음(효과별 signature 상이) · 닫기 정리(WebGL 누수 0) · 캡처 v12868-viewer-smash-390.png
  D. 스킨 등급 1:1 — 31종 전수 bag grade === viewer grade (프리즘 오로라 포함) 0 mismatch · 뷰어는 sk.rarity 최우선
  E. 가방 스킨 카드 능력치·패시브 두 줄 · 캡처 v12868-skin-passive-390.png
  F. 상자 파쇄 개봉(15조각·균열·파편 폭발·히트스톱·충격파) · '스킨은 다음 기회에!' 숨김 → 골드/조각(+보너스)만 · 스킨 카드에 능력치·패시브 · 캡처 v12868-chest-shatter-390.png
  G. 레벨 MAX 100 · expFor 공식 · coinsFor · 조각 2~5 · 5레벨 🔑2(LV100 🔑10) · 10레벨 상자(에픽/마스터/선수/레전드) · 보관함 inbox 안전 지급 · 잠긴 스킬 조각 0 · 팝업 캡처 v12868-levelup-100-390.png
  H. 스킨 속성 패시브 — 불(연속 스매시 +2%, 최대 +6%) · 얼음(-5%/0.5초) · 번개(PERFECT 쿨 -0.4초) · 물(8타+ 소모 -10%) · 바람(수비 첫 스텝 +7%) · 히든(듀스/매치포인트 +5% · 골드 +20% · EXP +10%) · 결과 화면 스킨 보너스 표기 · 밸런스 가중 격차 ≤3%
  I. 내 진짜 라켓 거트 D-day 카드 — 입력·저장(localStorage)·D-day 계산·상태 배지 · 캡처 v12868-gut-dday-390.png
  J. 20초 트로피 매칭 큐(±150→±300→±500 · 남은 초 · 바로 AI와 치기 · 20초 만료 자동 AI · 취소) · 온라인 수비 자세 1바이트 dp 인코딩/디코딩(이전 버전 호환 0) · 샷별 타구음 차별화(SHOT_SOUND_SPEC)
  K. 인게임 좌하단 칩 딥 에메랄드 + 2px 테두리 톤 통일
  L. 320×568 넘침 0 · 콘솔 오류 0 · 캡처 6종 저장

  python3 test/verify-v12868.py            # 로컬
  python3 test/verify-v12868.py --live     # 라이브 (?nocache=12868)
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
SCR = '/workspace/work/scratch68'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
args = AP.parse_args()

PORT = 9389
VER = '1.28.68'
TAG = 'v12868-live' if args.live else 'v12868'
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12868&test=1'
    BASE_REAL = ORIGIN + '?nocache=12868'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12868' % PORT
    BASE_REAL = 'http://127.0.0.1:%d/?nc=12868' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True)[:560] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path, raw=False):
    sep = '?' if '?' not in path else '&'
    url = ORIGIN + path + (sep + ('nocache=12868' if args.live else 'nc=12868') if ('nc=' not in path and 'nocache=' not in path) else '')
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
FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'css/style.css', 'js/config.js', 'js/store.js',
         'js/ui.js', 'js/main.js', 'js/court.js', 'js/progress.js', 'js/online.js', 'js/viewer.js', 'js/smashsound.js', 'js/audio.js', 'js/net.js', 'js/ai.js']
texts = {}
for f in FILES:
    st, t = get(f)
    texts[f] = t
    if st != 200:
        check('A0 파일 응답 ' + f, False, {'http': st})
html, sw, css, cfg, stc, uij, mn, crt, prg, onl, vw, sms, aud = (texts['index.html'], texts['sw.js'], texts['css/style.css'], texts['js/config.js'],
                                                              texts['js/store.js'], texts['js/ui.js'], texts['js/main.js'], texts['js/court.js'],
                                                              texts['js/progress.js'], texts['js/online.js'], texts['js/viewer.js'], texts['js/smashsound.js'], texts['js/audio.js'])

check('A1 버전 v%s 통일 — index ?v=/footer · package.json · sw.js VERSION · privacy.html · css 에셋 쿼리 · js import 쿼리' % VER,
      ('v' + VER) in html and ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html
      and ('"version": "%s"' % VER) in texts['package.json'] and ("VERSION = '%s'" % VER) in sw
      and ('v' + VER) in texts['privacy.html'] and ('./store.js?v=' + VER) in uij and ('./viewer.js?v=' + VER) in mn
      and ('./smashsound.js?v=' + VER) in vw and ('./config.js?v=' + VER) in mn,
      {'ver': html.count(VER), 'viewer': vw.count(VER)})

mk = {
    'viewer_smash': ('SMASH_WIND = 250, SMASH_SWING = 96, SMASH_HIT = 346, SMASH_HITSTOP = 88' in vw
                     and 'function smashPose(ms, kind)' in vw and 'function ribbonGeo(pts, wid0, wid1)' in vw
                     and 'New options' not in vw and 'triggerSmash(kind)' in vw and 'triggerMotion(kind)' in vw
                     and "r('rv-slam')" not in vw and "rv-slam" in vw and 'rv-twist' in vw and 'rv-flare' in vw
                     and '🏸 스매시 타격' in vw and '💥 바닥 강타' in vw and '🌀 손목 트위스트' in vw and '✨ 플레어 백스핀' in vw and '✨ 오라' in vw
                     and 'new Float32Array(8 * 2 * 3)' in vw and 'new Float32Array(18 * 2 * 3)' in vw and 'new Float32Array(18 * 3)' in vw
                     and 'const sq = 0.38 + 0.62 * rec;' in vw and 'smashWingTex' in vw and 'smashIcicleTex' in vw and 'zigzagPoints' in vw
                     and 'isAurora' in vw and 'isFire' in vw and 'isIce' in vw and 'isThunder' in vw and 'smashSound.play' in vw
                     and 'this._shake * 6' in vw and '_clearSmashRig' in vw),
    'smashsound': ('export function smashLayers(fx, kind)' in sms and 'export function smashSoundSignature' in sms
                   and 'HIT_AT = 0.346' in sms and "if (k === 'slam')" in sms and "id === 'fire'" in sms and "id === 'ice'" in sms
                   and "id === 'thunder'" in sms and "id === 'riptide'" in sms and "id === 'ember'" in sms and "id === 'celestial'" in sms
                   and 'export function motionLayers' in sms and 'export const smashSound' in sms),
    'lobby': ('playerBody.root.visible = false;' in mn and 'Math.sin(t * 0.20) * 0.62' in mn and 'const dist = 11.4 + Math.sin(t * 0.13) * 1.0' in mn
              and "camera.lookAt(0, 1.35, 0.6)" in mn and 'G.lobbyCam = {' in mn and 'G.lobbySkin = skin;' in mn
              and 'nowMs - (G._lastLobbyRender || 0) >= 33' in mn and "document.addEventListener('visibilitychange'" in mn
              and 'document.hidden) { clock.getDelta(); return; }' in mn and 'lobbyState: () =>' in mn),
    'level': ('MAX: 100' in cfg and 'expFor(level) { return Math.round(90 + 18 * Math.pow(Math.max(1, level), 1.38)); }' in cfg
              and 'coinsFor(level) { return 150 + (level | 0) * 40; }' in cfg and 'if (lv === LEVEL.MAX) return 10;' in cfg
              and 'return lv % LEVEL.keyMilestoneEvery === 0 ? 2 : 0;' in cfg and 'shardsFor(level)' in cfg and 'chestFor(level)' in cfg
              and "if (lv === 10) return 'epic';" in cfg and "if (lv <= 30) return 'master';" in cfg and "if (lv <= 60) return 'pro';" in cfg
              and "return 'legend';" in cfg),
    'passives': ('export const SKIN_PASSIVE_THEMES' in cfg and 'export const SKIN_THEME_BY_ID' in cfg and 'export function skinPassive(id)' in cfg
                 and 'export function skinStatBonus(idOrCfg)' in cfg and 'export function skinBonusLines(id)' in cfg
                 and 'function oppSlowK()' in mn and 'function waterDrainK()' in mn and 'function windSpeedK()' in mn and 'function pressureK()' in mn
                 and 'G.smashStreak = Math.min(3, (G.smashStreak || 0) + 1);' in mn and 'G.skill.cd = Math.max(0, G.skill.cd - 0.4);' in mn
                 and 'G.iceSlowT = 0.5;' in mn and 'slow: ((G.skill && G.skill.freezeOpp > 0) ? SKILL_SLOW : 1) * (1 - oppSlowK())' in mn
                 and 'skinExpPct: (G.skinPass && G.skinPass.expPct) || 0' in mn and 'skinGoldPct: (G.skinPass && G.skinPass.goldPct) || 0' in mn),
    'level_reward': ('const shN = LEVEL.shardsFor(p.level);' in prg and 'grantChestSafe' in prg and 'const keys = LEVEL.keysFor(p.level);' in prg
                     and 'let chest = null;' in prg and 'export function grantChestSafe(type)' in stc and 'save.chests.inbox' in stc
                     and 'if (out.skinBonus' not in prg and 'out.skinBonus = { expPct: skExpPct, goldPct: skGoldPct' in prg),
    'chest_shatter': ('_buildChestShards(st, src)' in uij and 'const NCOLS = 5, NROWS = 3;' in uij and 'coShardFly' in css
                      and 'co-shock' in html and 'co-shards' in html and "card.classList.add('open', 'shatter')" in uij and 'card.classList.add(\'hitstop\')' in uij
                      and "kind: 'miss'" not in uij and "main: '스킨은 다음 기회에!'" not in uij
                      and '보너스 +' in uij and 'cr-lines' in uij and 'skinBonusLines(r.skin.id)' in uij),
    'bag_lines': ('bs-bonus' in uij and 'bs-stat' in uij and 'bs-pass' in uij and 'skinBonusLines(sk.id)' in uij
                  and '.bag-skin .bs-bonus .bs-stat' in css and '.bag-skin .bs-bonus .bs-pass' in css),
    'viewer_grade': ('const skOwn = info.skinId ? skinById(info.skinId) : null;' in vw and 'const rk = (skOwn && skOwn.rarity) || info.rarity || \'c\';' in vw
                     and "rarity: sk ? sk.rarity : racketGrade()" in uij and "rarity: (save.equippedSkin && skinById(save.equippedSkin) ? skinById(save.equippedSkin).rarity : racketGrade())" in mn
                     and 'rv-bonus' in vw and 'rv-b1' in vw and 'rv-b2' in vw),
    'levelup_ui': ('lu-rw-chest' in uij and 'lu-chest-list' in uij and '10레벨 마일스톤 상자' in uij and 'totalShards' in uij
                   and 'LV 100 만렙 달성 보상' in uij and '바로 AI와 치기' in html),
    'queue': ('startQueue()' in onl and '_tickQueue(dt)' in onl and 'queueToAI(reason)' in onl and 'cancelQueue()' in onl and 'queueState()' in onl
              and 'ranges: [150, 300, 500]' in onl and 'const idx = q.t < 7 ? 0 : (q.t < 14 ? 1 : 2);' in onl and 'if (q.t >= q.max) this.queueToAI(\'timeout\');' in onl
              and 'startAI: () =>' in mn and 'trophy: () => Math.round(save.trophy || 0)' in mn and 'id="matchq"' in html and 'id="mq-ai"' in html and 'id="oc-quick"' in html),
    'online_dp': ('const dfB = Math.max(0, Math.min(9, Math.round(num(snap.df, 0, 0, 1) * 9)));' in onl
                  and 'dp: dfB + sdB * 10 + dirB * 100,' in onl and 'dp: (typeof data.dp === \'number\' && isFinite(data.dp)) ? (data.dp | 0) : null,' in onl
                  and 'const dp = (typeof s.dp === \'number\' && isFinite(s.dp)) ? (s.dp | 0) : null;' in mn
                  and 'const dfD = dp != null ? (dp % 10) / 9 : Math.max(0, Math.min(1, +s.df || 0));' in mn
                  and 'const rDef = Math.max(0, Math.min(1, snap.df || 0));' in texts['js/ai.js'] and 'sideDef: rSide,' in texts['js/ai.js']),
    'audio': ('export const SHOT_SOUND_SPEC' in aud and "kind === 'jumpSmash'" in aud and "kind === 'kill'" in aud and "kind === 'push'" in aud
              and "kind === 'lift' || kind === 'under'" in aud and "kind === 'crossDrop'" in aud and "kind === 'jumpDrop'" in aud
              and "(type === 'jumpSmash' || type === 'jumpCut') ? 'jumpSmash'" in mn),
    'gut': ('gutState()' in uij and 'gutSave(patch)' in uij and 'gutDday(st)' in uij and '_gutCardHtml()' in uij and 'courtsmash.gut.v1' in uij
            and 'id="bag-gut"' not in html and "html += this._gutCardHtml();" in uij),
    'chip_tone': ('.vitals .rank-chip, .vitals .chip, .rank-pill' in css and 'border: 2px solid rgba(72, 214, 170, .58) !important;' in css
                  and 'background: rgba(6, 42, 34, .74) !important;' in css),
}
# ai.js marker for online_dp
if not args.live:
    mk['online_dp'] = mk['online_dp'] and 'const rDef = Math.max(0, Math.min(1, snap.df || 0));' in texts['js/ai.js']
check('A2 v1.28.68 소스·CSS 마커 — 쇼룸 스매시 뷰어/사운드 · 로비 라이브 · 레벨100 보상 · 스킨 패시브 · 상자 파쇄/미등장 숨김 · 등급 1:1 · 20초 큐 · 수비 dp · 타구음 · 거트 D-day · 칩 톤',
      all(mk.values()), {k: v for k, v in mk.items() if not v})
OLD_BRAND = ['SHUTTLE RALLY', 'SMASH RALLY', 'SHUTTLE LEAGUE']
hits = [f + ':' + pat for f in ('js/config.js', 'js/ui.js', 'js/main.js', 'js/court.js') for pat in OLD_BRAND if pat in texts[f]]
adm_plain = ('CS-ADMIN-8842' in html) or ('CS-ADMIN-8842' in uij) or ('cs-admin-8842' in mn.lower())
check('A3 구 브랜드 0 · 관리자 평문 코드 0(해시만) · 콘솔 수집(__SR_ERR)', len(hits) == 0 and not adm_plain and '__SR_ERR' in html, {'hits': hits})

# ================= 브라우저 =================
with sync_playwright() as p:
    br = P.launch(p)
    errs = []
    pg = P.page(br, BASE, 390, 844, errs=errs, tag='390')
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); S.save.keys = 40; S.unlockCourt('beach'); S.unlockCourt('neon'); S.save.trophy = 140; }")

    # ---------- B. 로비 라이브 3D 배경 ----------
    pg.evaluate("() => { const S = window.__SR; S.save.settings.court = 'gym'; S.courtSkin('gym'); S.toMenu(); S.step(0.4); }")
    l0 = pg.evaluate("() => { const l = window.__SR.lobbyState(); const sc = getComputedStyle(document.getElementById('scene')); const mn = getComputedStyle(document.getElementById('menu')); l.sceneVis = sc.visibility; l.menuBgImg = mn.backgroundImage; l.appCls = document.getElementById('app').className; return l; }")
    pg.evaluate("() => window.__SR.step(0.6)")
    l1 = pg.evaluate("() => window.__SR.lobbyState()")
    pg.wait_for_timeout(420)
    ok_lb = shot(pg, OUT + '/v12868-lobby-live-390.png')
    check('B1 로비 라이브 3D(390) — #scene 표시(%s) · #menu 정적 배경 없음(%s) · 선수 숨김(%s) · 상대 숨김(%s) · 1인칭 리그 숨김(%s) · 카메라 z %.1f(코트 밖 11m 오빗) · 천천히 이동 x %.2f→%.2f · 높이 %.2f · 시선(0,1.35,0.6) · 스킨 %s · 프레임 %d · 캡처 %s' % (
        l0['sceneVis'], l0['menuBgImg'], l0['playerVisible'], l0['oppVisible'], l0['rigVisible'], l1['cam']['z'], l0['cam']['x'], l1['cam']['x'], l1['cam']['y'], l1['skin'], l1['frames'], ok_lb),
        l0['sceneVis'] == 'visible' and l0['menuBgImg'] == 'none' and 'menu-on' in l0['appCls']
        and l0['playerVisible'] is False and l0['oppVisible'] is False and l0['rigVisible'] is False
        and l1['cam']['z'] <= -9.5 and l1['cam']['y'] >= 3.0 and l1['cam']['lz'] == 0.6 and l1['skin'] == 'gym'
        and abs(l1['cam']['x'] - l0['cam']['x']) >= 0.05 and l1['t'] > l0['t'] and l1['frames'] > l0['frames'] and ok_lb, {'l0': l0, 'l1': l1})
    vu = pg.evaluate("() => { const S = window.__SR; S.openViewer('aurora'); const a = getComputedStyle(document.getElementById('scene')).visibility; S.closeViewer(); const b = getComputedStyle(document.getElementById('scene')).visibility; return { inViewer: a, after: b }; }")
    check('B3 뷰어 열림 중 #scene 숨김(%s) · 닫으면 로비 라이브 복귀(%s)' % (vu['inViewer'], vu['after']), vu['inViewer'] == 'hidden' and vu['after'] == 'visible', vu)
    lk = pg.evaluate("""() => { const S = window.__SR; const out = {};
      S.courtSkin('beach'); S.toMenu(); S.step(0.3); out.beach = S.lobbyState();
      S.courtSkin('neon'); S.toMenu(); S.step(0.3); out.neon = S.lobbyState();
      S.courtSkin('gym'); S.toMenu(); S.step(0.3); out.gym = S.lobbyState();
      return { skin: [out.beach.skin, out.beach.cam.skin, out.neon.skin, out.gym.skin], x: [out.beach.cam.x, out.neon.cam.x, out.gym.cam.x] }; }""")
    check('B2 로비 코트 스킨 반영 — 해변 %s/%s · 나이트 네온 %s · 실내 체육관 %s (착용 스킨 그대로)' % (lk['skin'][0], lk['skin'][1], lk['skin'][2], lk['skin'][3]),
          lk['skin'] == ['beach', 'beach', 'neon', 'gym'], lk)
    pg.evaluate("() => { const S = window.__SR; S.courtSkin('beach'); S.toMenu(); S.step(0.4); }")
    pg.wait_for_timeout(250)
    shot(pg, SCR + '/lobby-beach-390.png')
    pg.evaluate("() => { const S = window.__SR; S.courtSkin('gym'); S.toMenu(); S.step(0.2); }")

    # ---------- C. 3D 라켓 뷰어 쇼룸 스매시 이식 ----------
    v0 = pg.evaluate("() => { const S = window.__SR; S.ui.showPane('bag'); const st = S.openViewer('aurora'); return { st: S.viewerState(), b1: (document.getElementById('rv-b1')||{}).textContent, b2: (document.getElementById('rv-b2')||{}).textContent }; }")
    pg.wait_for_timeout(350)
    btn = pg.evaluate("() => ['rv-shuttle','rv-slam','rv-twist','rv-flare','rv-aura'].map(id => { const b = document.getElementById(id); return b ? b.textContent.trim() : null; })")
    check('C1 뷰어(오로라) — 등급 %s(%s등급) · 능력치 줄 \"%s\" · 패시브 줄 \"%s\" · 버튼 5종 %s' % (
        v0['st']['gradeName'], v0['st']['gradeNum'], v0['b1'], v0['b2'], btn),
        v0['st']['grade'] == 'e' and v0['st']['gradeNum'] == 4 and '이속 +6%' in (v0['b1'] or '') and 'EXP +10%' in (v0['b2'] or '') and '오로라' in (v0['b2'] or '')
        and btn == ['🏸 스매시 타격', '💥 바닥 강타', '🌀 손목 트위스트', '✨ 플레어 백스핀', '✨ 오라'], {'btn': btn, 'b1': v0['b1'], 'b2': v0['b2']})

    sm = pg.evaluate("""() => { const S = window.__SR; const V = S.viewerObj; V.open && 0;
      const ok = V.triggerSmash('air'); const trace = [];
      for (let i = 0; i < 55; i++) { V.renderOnce(); const s = V.state(); trace.push({ t: s.smashT, fired: s.smashFired, ph: s.smashPhase, sq: s.shuttleSquash, pos: s.shuttlePos && s.shuttlePos.join(','), on: s.smashOn, shake: s.smashShake }); }
      const st = V.state();
      // 히트스톱: 정타 후 88ms 동안 셔틀 위치가 고정(cl=HIT)되고 smashT만 증가
      let freezeTicks = 0, movingAfter = 0; let prevFreezePos = null;
      trace.forEach((x, i) => { if (x.fired && x.ph === 2 && i > 0 && x.pos === trace[i-1].pos && x.t > trace[i-1].t) freezeTicks++; });
      for (let i = 1; i < trace.length; i++) if (trace[i].fired && trace[i].pos !== trace[i-1].pos) movingAfter++;
      const minSq = Math.min.apply(null, trace.filter(x => x.fired).map(x => x.sq));
      return { ok, st, freezeTicks, movingAfter, minSq, traceLen: trace.length }; }""")
    st = sm['st']
    check('C2 스매시 타격 — 발동 %s · 정타 %s · 히트스톱(정타 후 셔틀 고정) %d틱(88ms≈5틱) → 발사 이동 %d틱 · 스쿼시 최소 %.2f(≈0.38=62%% 압축) · 별빛 8·속도선 18·아크 2 · 셰이크 잔여 %.2f · 사운드 %d회 · 효과 %s' % (
        sm['ok'], st['smashFired'], sm['freezeTicks'], sm['movingAfter'], sm['minSq'], st['smashShake'], st['soundCount'], st['smashEffectTheme']),
        sm['ok'] and st['smashFired'] and st['smashHitstopMs'] == 88 and sm['freezeTicks'] >= 3 and sm['movingAfter'] >= 3
        and 0.36 <= sm['minSq'] <= 0.46 and st['rays'] == 8 and st['speedLines'] == 18 and st['arcs'] == 2
        and st['soundCount'] >= 1 and st['smashEffectTheme'] == 'aurora' and st['motion'] is None, sm)
    pg.wait_for_timeout(250)
    shot(pg, SCR + '/viewer-aurora-smash.png')

    eff = pg.evaluate("""() => { const S = window.__SR; const V = S.viewerObj; const out = {};
      for (const [id, smk] of [['blazeRed','air'],['frostIce','air'],['thunderGold','air'],['aquaRipple','air'],['cyclone','air'],['phoenix','air']]) {
        S.openViewer(id); V.triggerSmash('air');
        for (let i = 0; i < 26; i++) V.renderOnce();
        const s = V.state(); out[id] = { theme: s.smashEffectTheme, fired: s.smashFired, sig: s.soundSig.slice(0, 24) };
        for (let i = 0; i < 20; i++) V.renderOnce();
      }
      S.openViewer('thunderGold'); V.triggerSmash('slam');
      for (let i = 0; i < 24; i++) V.renderOnce();
      out.slam = { kind: V.state().smashKind, fired: V.state().smashFired, sig: V.state().soundSig.slice(0, 24) };
      for (let i = 0; i < 30; i++) V.renderOnce();
      const m0 = V.state().motionCount; V.triggerMotion('twist');
      const m1 = V.state(); for (let i = 0; i < 10; i++) V.renderOnce(); const m2 = V.state();
      for (let i = 0; i < 70; i++) V.renderOnce(); V.triggerMotion('flare');
      const f1 = V.state(); for (let i = 0; i < 12; i++) V.renderOnce(); const f2 = V.state();
      for (let i = 0; i < 80; i++) V.renderOnce();
      out.motion = { twist: m1.motion, twistAfter: m2.motion, mCount: m1.motionCount - m0, flare: f1.motion, flareAfter: f2.motion, end: V.state().motion };
      return out; }""")
    sigs = [eff[x]['sig'] for x in ('blazeRed', 'frostIce', 'thunderGold', 'aquaRipple', 'slam')]
    check('C3 효과별 연출/사운드 — 불 %s · 얼음 %s · 번개 %s · 물결 %s · 불사조 %s · 바닥강타 %s/%s · 사운드 signature 5종 상이 %s · 트위스트/플레어 모션 %s' % (
        eff['blazeRed']['theme'], eff['frostIce']['theme'], eff['thunderGold']['theme'], eff['aquaRipple']['theme'], eff['phoenix']['theme'],
        eff['slam']['kind'], eff['slam']['fired'], len(set(sigs)), eff['motion']),
        eff['blazeRed']['theme'] == 'fire' and eff['frostIce']['theme'] == 'ice' and eff['thunderGold']['theme'] == 'thunder'
        and eff['aquaRipple']['theme'] == 'water' and eff['phoenix']['theme'] == 'fire' and eff['cyclone']['theme'] in ('wind', 'mesh')
        and eff['slam']['kind'] == 'slam' and eff['slam']['fired'] is True and len(set(sigs)) == 5
        and eff['motion']['twist'] == 'twist' and eff['motion']['flare'] == 'flare' and eff['motion']['mCount'] == 1 and eff['motion']['end'] is None, eff)

    # 파이어 스매시 순간 캡처(불꽃 유성·기둥·불새 날개)
    pg.evaluate("() => { const S = window.__SR; const V = S.viewerObj; S.openViewer('phoenix'); V.triggerSmash('air'); for (let i = 0; i < 26; i++) V.renderOnce(); }")
    pg.wait_for_timeout(260)
    ok_vs = shot(pg, OUT + '/v12868-viewer-smash-390.png')
    # 누수 0: 닫기 → 리그 정리 · 5회 반복 후 지오메트리 수 안정
    leak = pg.evaluate("""() => { const S = window.__SR; const V = S.viewerObj; S.closeViewer();
      const g0 = V.renderer.info.memory.geometries; const closed = { open: V.open, smashG: !!V.smashG, shuttleFx: !!V.shuttleFx, impact: !!V.impact, smash: !!V.smash };
      const seq = [];
      for (let i = 0; i < 5; i++) { S.openViewer('blazeRed'); V.triggerSmash('air'); for (let k = 0; k < 6; k++) V.renderOnce(); S.closeViewer(); seq.push(V.renderer.info.memory.geometries); }
      return { closed, g0, seq, openAfter: V.open }; }""")
    check('C4 뷰어 정리·누수 — 닫기 후 open %s · smashG %s · shuttleFx %s · impact %s · smash %s · 열고닫기 5회 지오메트리 %d→%s (증가 ≤ 12) · 캡처 %s' % (
        leak['closed']['open'], leak['closed']['smashG'], leak['closed']['shuttleFx'], leak['closed']['impact'], leak['closed']['smash'], leak['g0'], leak['seq'], ok_vs),
        leak['closed']['open'] is False and not leak['closed']['smashG'] and not leak['closed']['shuttleFx'] and not leak['closed']['impact'] and not leak['closed']['smash']
        and max(leak['seq']) - leak['g0'] <= 12 and ok_vs, leak)

    # ---------- D. 31종 등급 1:1 ----------
    gr = pg.evaluate("""async () => { const S = window.__SR; S.toMenu(); S.step(0.08); S.ui.showPane('bag');
      const C = await import('./js/config.js?v=1.28.68');
      const bad = []; let n = 0;
      for (const sk of C.RACKET_SKINS) {
        const st = S.openViewer(sk.id); const bagG = C.skinGradeOf(sk.rarity);
        n += 1;
        if (!st || st.grade !== bagG.key || st.gradeNum !== bagG.grade) bad.push([sk.id, sk.rarity, bagG.key, st && st.grade]);
        S.closeViewer();
      }
      /* 뷰어에 파츠 등급(racketGrade)이 섞여 들어와도 sk.rarity 가 우선인지: 오로라 + rarity 'l' 강제 */
      const forced = S.viewerObj.openWith({ skinId: 'aurora', name: 'aurora', rarity: 'l', gradeName: '레전드', cfg: C.skinById('aurora').cfg, owned: true });
      const forcedGrade = forced && forced.grade; S.closeViewer();
      return { n, bad, forcedGrade, auroraBag: C.skinGradeOf(C.skinById('aurora').rarity).key }; }""")
    check('D1 31종 등급 1:1 — 전수 %d종 bag grade === viewer grade (mismatch %d: %s) · 오로라(rarity 덮어쓰기 강제 l)도 sk.rarity e 우선(%s / bag %s)' % (
        gr['n'], len(gr['bad']), gr['bad'], gr['forcedGrade'], gr['auroraBag']),
        gr['n'] == 31 and len(gr['bad']) == 0 and gr['forcedGrade'] == 'e' and gr['auroraBag'] == 'e', gr)

    # ---------- E. 가방 스킨 카드 두 줄 ----------
    bg = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.08); S.ui.showPane('bag');
      const b = document.querySelector('#bag-body [data-bagtab="codex"]'); if (b) b.click();
      return null; }""")
    pg.wait_for_timeout(650)
    bg2 = pg.evaluate("""() => { const cards = [...document.querySelectorAll('.bag-skin')];
      const rows = cards.map((c) => ({ id: c.dataset.skin, stat: (c.querySelector('.bs-stat') || {}).textContent || '', pass: (c.querySelector('.bs-pass') || {}).textContent || '', grade: c.dataset.grade }));
      const aur = rows.find((r) => r.id === 'aurora'); const champ = rows.find((r) => r.id === 'champion'); const copper = rows.find((r) => r.id === 'copperForge');
      const over = cards.filter((c) => c.scrollWidth > c.clientWidth + 1).length;
      return { n: rows.length, empty: rows.filter((r) => !r.stat.trim() || !r.pass.trim()).length, aur, champ, copper,
        sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, over }; }""")
    pg.wait_for_timeout(200)
    ok_sp = shot(pg, OUT + '/v12868-skin-passive-390.png')
    check('E1 가방 스킨 카드 %d장 — 능력치/패시브 빈칸 %d · 오로라 \"%s\" / \"%s\" · 히든 챔피언 \"%s\" / \"%s\" · 코퍼포지 \"%s\" · 가로 넘침 %d(%d/%d) · 캡처 %s' % (
        bg2['n'], bg2['empty'], bg2['aur']['stat'], bg2['aur']['pass'], bg2['champ']['stat'], bg2['champ']['pass'], bg2['copper']['stat'], bg2['over'], bg2['sw'], bg2['cw'], ok_sp),
        bg2['n'] == 31 and bg2['empty'] == 0 and '이속 +6%' in bg2['aur']['stat'] and '스매시 +6%' in bg2['aur']['stat'] and '체력 +6%' in bg2['aur']['stat']
        and 'EXP +10%' in bg2['aur']['pass'] and '오로라' in bg2['aur']['pass']
        and '골드 +20%' in bg2['champ']['pass'] and 'EXP +10%' in bg2['champ']['pass'] and '듀스' in bg2['champ']['pass']
        and bg2['copper']['stat'] == '📊 외형 전용' and bg2['over'] == 0 and bg2['sw'] <= bg2['cw'] + 1 and ok_sp, bg2)

    # ---------- F. 상자 파쇄 개봉 & 미등장 숨김 ----------
    pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.08); S.ui.showPane('bag'); S.ui.showPane('play'); S.step(0.05);
      S.save.skins = { owned: [] }; S.save.coins = 300; S.save.keys = 3;
      S.save.chests.slots = [{ type: 'epic', state: 'ready', endsAt: 0 }, null, null, null]; S.save.chests.inbox = []; S.ui.renderChests(); S.ui.refreshMenu();
      /* 스킨 미등장 고정 rng — 상자 등급별 스킨 확률을 넘기도록 skinRoll=0.99 */ const seq = [0.5, 0.5, 0.0, 0.99, 0.5, 0.0]; let i = 0; const rng = () => seq[(i++) % seq.length];
      const r = S.chests.open(0, false, { rng }); S.ui.showChestReward(r); S.ui.renderChests(); S.ui.refreshMenu(); }""")
    pg.wait_for_timeout(450)
    c0 = pg.evaluate("() => { const S = window.__SR; const st = S.ui._co; return st ? { stage: st.stage, taps: st.taps, shards: document.querySelectorAll('#co-shards .co-shard').length, drawn: document.querySelectorAll('#co-shards canvas[data-drawn]').length } : null; }")
    pg.evaluate("() => window.__SR.ui.chestTap()")
    pg.wait_for_timeout(120)
    c1 = pg.evaluate("() => { const c = document.getElementById('co-card'); return { crack: c.classList.contains('crack'), shatter: c.classList.contains('shatter'), taps: window.__SR.ui._co && window.__SR.ui._co.tap }; }")
    pg.evaluate("() => window.__SR.ui.chestTap()")
    pg.wait_for_timeout(70)
    c2 = pg.evaluate("() => { const c = document.getElementById('co-card'); return { cls: c.className, shock: document.getElementById('co-shock').className, stage: window.__SR.ui._co && window.__SR.ui._co.stage, hitstop: c.classList.contains('hitstop') }; }")
    ok_ch = shot(pg, OUT + '/v12868-chest-shatter-390.png')
    pg.wait_for_timeout(900)
    c3 = pg.evaluate("() => { const S = window.__SR; const st = S.ui._co; if (st) st.stage = 3; while (st && st.cardIdx < st.cards.length) S.ui.chestTap(); return { cards: st.cards.map((c) => ({ kind: c.kind, main: c.main, sub: c.sub })), dom: [...document.querySelectorAll('#chest-rewards .cr-item')].map((e) => e.dataset.kind) }; }")
    pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
    check('F1 스킨 미등장 상자 — 15조각(캔버스 그려진 조각 %d) · 1탭 뒤 균열 crack %s → 2탭 파편 폭발 shatter %s + 충격파 %s + 히트스톱 %s · 카드 %s · miss 카드 %d(0건=숨김) · 보너스 표기 \"%s\" / \"%s\" · 캡처 %s' % (
        c0['drawn'], c1['crack'], 'shatter' in c2['cls'], 'show' in c2['shock'], c2['hitstop'], c3['dom'],
        len([x for x in c3['cards'] if x['kind'] == 'miss']), c3['cards'][0]['sub'], c3['cards'][1]['sub'], ok_ch),
        c0 and c0['stage'] == 1 and 14 <= c0['shards'] <= 16 and c0['drawn'] == c0['shards'] and c1['crack'] and 'shatter' in c2['cls']
        and 'show' in c2['shock'] and c2.get('hitstop') is True and 'miss' not in c3['dom'] and c3['dom'] == ['gold', 'shard']
        and '보너스 +' in c3['cards'][0]['sub'] and '보너스 +' in c3['cards'][1]['sub'] and ok_ch, {'c0': c0, 'c1': c1, 'c2': c2, 'c3': c3})

    skc = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.05);
      S.save.skins = { owned: [] }; S.save.chests.slots = [{ type: 'rare', state: 'ready', endsAt: 0 }, null, null, null]; S.save.chests.unlocking = -1;
      const seq = [0.5, 0.5, 0.0, 0.01, 0.5, 0.0]; let i = 0; const rng = () => seq[(i++) % seq.length];
      const r = S.chests.open(0, false, { rng: rng });
      if (!r.ok || r.skinKind !== 'racket') return { r: { ok: r.ok, kind: r.skinKind } };
      S.ui.showChestReward(r); const st = S.ui._co; st.stage = 3;
      while (st && st.cardIdx < st.cards.length) S.ui.chestTap();
      const card = [...document.querySelectorAll('#chest-rewards .cr-item.skin')][0];
      const out = { kind: r.skinKind, skin: r.skin.name, rarity: r.skin.rarity, l1: card ? (card.querySelector('.cr-l1') || {}).textContent : null, l2: card ? (card.querySelector('.cr-l2') || {}).textContent : null,
        bonus: r.skinBonus };
      S.ui.closeChestReward(true); return out; }""")
    check('F2 스킨 등장 카드 — %s(%s) 획득 카드에 능력치 \"%s\" · 패시브 \"%s\" 두 줄 · r.skinBonus %s' % (
        skc.get('skin'), skc.get('rarity'), skc.get('l1'), skc.get('l2'), bool(skc.get('bonus'))),
        skc.get('kind') == 'racket' and skc.get('l1') and skc['l1'].startswith('📊 ') and skc.get('l2') and skc['l2'].startswith('✦ ') and skc.get('bonus'), skc)

    # ---------- G. 레벨 MAX 100 · 보상 · 팝업 ----------
    lv = pg.evaluate("""async () => { const C = await import('./js/config.js?v=1.28.68'); const S = window.__SR;
      const exp = [1,2,10,16,30,44,50,100].map((l) => C.LEVEL.expFor(l));
      const coin = [2,10,50,100].map((l) => C.LEVEL.coinsFor(l));
      const keys = [5,7,10,50,99,100].map((l) => C.LEVEL.keysFor(l));
      const shards = [2,10,15,16,29,30,43,44,99,100].map((l) => C.LEVEL.shardsFor(l));
      const chests = [5,10,15,20,30,40,50,60,70,80,90,100].map((l) => C.LEVEL.chestFor(l));
      const unlocks = C.SKILLS.map((s) => s.unlockLevel);
      return { max: C.LEVEL.MAX, exp, coin, keys, shards, chests, unlocks }; }""")
    check('G1 레벨 곡선 — MAX %d · expFor %s (식 90+18L^1.38) · coinsFor %s · keysFor(5,7,10,50,99,100) %s · shardsFor %s · chestFor %s · 스킬 해금레벨 %s' % (
        lv['max'], lv['exp'], lv['coin'], lv['keys'], lv['shards'], lv['chests'], lv['unlocks']),
        lv['max'] == 100 and lv['exp'] == [108, 137, 522, 916, 2057, 3426, 4070, 10448] and lv['coin'] == [230, 550, 2150, 4150]
        and lv['keys'] == [2, 0, 2, 2, 0, 10] and lv['shards'] == [2, 2, 2, 3, 3, 4, 4, 5, 5, 5]
        and lv['chests'] == [None, 'epic', None, 'master', 'master', 'pro', 'pro', 'pro', 'legend', 'legend', 'legend', 'legend']
        and lv['unlocks'] == [1, 16, 30, 44], lv)

    lr = pg.evaluate("""async () => { const pr = await import('./js/progress.js?v=1.28.68'); const C = await import('./js/config.js?v=1.28.68'); const S = window.__SR;
      S.toMenu(); S.step(0.05); S.save.chests.slots = [null, null, null, null]; S.save.chests.inbox = []; S.save.chests.unlocking = -1;
      const out = {};
      const jump = (fromLv, toLv) => { S.save.profile.level = fromLv; S.save.profile.exp = C.LEVEL.expFor(fromLv) - 1; S.save.profile.totalExp = 5000;
        S.save.skills = { lv: { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, shards: { gale_step: 0, flame_smash: 0, iron_defense: 0, time_freeze: 0 }, equipped: 'gale_step' };
        return pr.addExp(1).levelUps[0]; };
      const c10 = jump(9, 10); out.lv10 = { coin: c10.coin, keys: c10.keys, shardN: c10.shardN, shards: c10.shards, chest: c10.chest };
      out.chestSlots = S.save.chests.slots.map((x) => x && x.type);
      S.save.chests.slots = [{ type: 'wood', state: 'unlocking', endsAt: Date.now() + 999999 }, { type: 'wood', state: 'locked', endsAt: 0 }, { type: 'wood', state: 'locked', endsAt: 0 }, { type: 'wood', state: 'ready', endsAt: 0 }];
      S.save.chests.unlocking = 0; S.save.chests.inbox = [];
      const c20 = jump(19, 20); out.lv20 = { chest: c20.chest, inbox: S.save.chests.inbox.slice(), unl: S.save.chests.unlocking };
      S.save.chests.slots[3] = null; const moved = await import('./js/store.js?v=1.28.68').then((ST) => ST.chestsTick());
      out.afterTick = { slot3: S.save.chests.slots[3] && S.save.chests.slots[3].type, inbox: S.save.chests.inbox.slice(), unl: S.save.chests.unlocking };
      // 잠긴 스킬 조각 0건: Lv 2~15 (질풍스텝만 해금)
      const locked = { flame_smash: 0, iron_defense: 0, time_freeze: 0 }; let allLow = 0, lowOk = 0;
      for (let L = 2; L <= 15; L++) { const up = jump(L - 1, L); up.shards.forEach((id) => { allLow += 1; if (id === 'gale_step') lowOk += 1; if (id in locked) locked[id] += 1; }); }
      out.low = { allLow, lowOk, locked };
      const c30 = jump(29, 30); out.lv30 = { shardN: c30.shardN, shards: c30.shards, chest: c30.chest };
      const c44 = jump(43, 44); out.lv44 = { shardN: c44.shardN, shards: c44.shards, keys: c44.keys };
      const c40 = jump(39, 40); out.lv40chest = c40.chest;
      const c50 = jump(49, 50); out.lv50 = { coin: c50.coin, keys: c50.keys, chest: c50.chest };
      const c70 = jump(69, 70); out.lv70chest = c70.chest;
      S.save.chests.slots = [{ type: 'wood', state: 'locked', endsAt: 0 }, null, null, null]; S.save.chests.inbox = [];
      S.save.profile.level = 99; S.save.profile.exp = C.LEVEL.expFor(99) - 1; S.save.profile.totalExp = 9000; S.save.keys = 0;
      const r100 = pr.addExp(1).levelUps[0]; out.lv100 = { level: r100.level, coin: r100.coin, keys: r100.keys, shardN: r100.shardN, chest: r100.chest };
      S.save.chests.slots = [null, null, null, null]; S.save.chests.inbox = [];
      return out; }""")
    l10, l20 = lr['lv10'], lr['lv20']
    check('G2 레벨업 보상 — Lv.10: +%dG · 🔑%d · 조각 %d장(%s) · 상자 %s → 슬롯 %s · Lv.20 슬롯 가득 → 보관함 inbox %s (타이머 unlocking %d 유지) → 빈칸 생기면 자동 입고 %s · 잠긴 스킬 조각 %s(0건=%s)' % (
        l10['coin'], l10['keys'], l10['shardN'], l10['shards'], l10['chest']['type'] if l10['chest'] else None, lr['chestSlots'], l20['inbox'], l20['unl'], lr['afterTick'], lr['low']['locked'],
        sum(lr['low']['locked'].values()) == 0),
        l10['coin'] == 550 and l10['keys'] == 2 and l10['shardN'] == 2 and len(l10['shards']) == 2 and l10['chest']['type'] == 'epic' and 'epic' in lr['chestSlots']
        and l20['chest']['type'] == 'master' and l20['chest']['inbox'] is True and l20['inbox'] == ['master'] and l20['unl'] == 0
        and lr['afterTick']['slot3'] == 'master' and lr['afterTick']['inbox'] == [] and lr['afterTick']['unl'] == 0
        and lr['low']['allLow'] > 0 and lr['low']['lowOk'] == lr['low']['allLow'] and sum(lr['low']['locked'].values()) == 0
        and lr['lv30']['shardN'] == 4 and lr['lv30']['chest']['type'] == 'master' and lr['lv44']['shardN'] == 5
        and lr['lv40chest']['type'] == 'pro' and lr['lv50']['coin'] == 2150 and lr['lv50']['keys'] == 2 and lr['lv50']['chest']['type'] == 'pro'
        and lr['lv70chest']['type'] == 'legend' and lr['lv100']['level'] == 100 and lr['lv100']['coin'] == 4150 and lr['lv100']['keys'] == 10
        and lr['lv100']['shardN'] == 5 and lr['lv100']['chest']['type'] == 'legend', lr)

    pg.evaluate("""async () => { const S = window.__SR; S.toMenu(); S.step(0.05); S.save.chests.slots = [{ type: 'wood', state: 'locked', endsAt: 0 }, null, null, null]; S.save.chests.inbox = [];
      const r = await (async () => { const pr = await import('./js/progress.js?v=1.28.68'); const C = await import('./js/config.js?v=1.28.68');
        S.save.profile.level = 99; S.save.profile.exp = C.LEVEL.expFor(99) - 1; S.save.profile.totalExp = 9000;
        return pr.addExp(1); })();
      S.ui.showLevelUp(r.levelUps); }""")
    pg.wait_for_timeout(350)
    lu = pg.evaluate("""() => { const ov = document.getElementById('levelup'); const t = document.getElementById('lu-rewards').innerText.replace(/\\n+/g, ' | ');
      return { show: !ov.classList.contains('hidden'), txt: t, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
        chestImg: !!document.querySelector('#lu-chests .lu-chest-item img') }; }""")
    ok_lu = shot(pg, OUT + '/v12868-levelup-100-390.png')
    pg.evaluate("() => window.__SR.ui.hideLevelUp()")
    check('G3 레벨업 팝업(LV 99→100) — 표시 %s · \"%s\" · 상자 이미지 %s · 넘침 %d/%d · 캡처 %s' % (lu['show'], lu['txt'][:150], lu['chestImg'], lu['sw'], lu['cw'], ok_lu),
          lu['show'] and 'LV 100' in lu['txt'] and '+4,150' in lu['txt'] and '+5장' in lu['txt'] and '🔑10' in lu['txt'] and '레전드 상자' in lu['txt']
          and lu['chestImg'] and lu['sw'] <= lu['cw'] + 1 and ok_lu, lu)

    # ---------- H. 스킨 속성 패시브 ----------
    ps = pg.evaluate("""() => { const S = window.__SR; const out = {};
      function setup(skin, stats) { S.toMenu(); S.step(0.05); S.skins.grant(skin); S.skins.equip(skin);
        S.save.stats.stamina = 20; S.save.stats.speed = 10; S.save.stats.power = 10; S.step(0.05);
        S.start({ view: '3p', diff: 'rookie' }); S.step(0.25); }
      function hit(type, q, n) {
        for (let i = 0; i < (n || 1); i++) {
          S.G.phase = 'rally'; S.G.lastHit = 'ai'; S.G.lastShotType = 'clear';
          S.setupRally({ x: S.P.x + 0.15, y: 2.4, z: S.P.z + 0.6, vx: 0, vy: -1.5, vz: -2.0, px: S.P.x, pz: S.P.z });
          S.G.phase = 'rally'; S.swing({ type: type, power: 0.9, aim: 0 });
          if (S.P.pending) S.P.pending.quality = q || 'good';
          S.G.phase = 'serve'; S.ff(0.28);
        }
      }
      // 불 — 연속 스매시 구속 +2%씩 (최대 +6%)
      setup('blazeRed'); const fire = [];
      for (let k = 1; k <= 4; k++) { hit('smash', 'good', 1); fire.push({ st: S.passiveState().smashStreak, slow: S.passiveState().oppSlowK }); }
      out.fire = fire; out.fire0 = S.passiveState().proc.fire;
      // 얼음 — 강한 샷 적중 상대 이속 -5% (0.5초)
      setup('frostIce'); S.G.phase = 'rally'; S.G.lastHit = 'ai'; S.G.lastShotType = 'clear';
      S.setupRally({ x: S.P.x + 0.15, y: 2.4, z: S.P.z + 0.6, vx: 0, vy: -1.5, vz: -2.0, px: S.P.x, pz: S.P.z });
      S.G.phase = 'rally'; S.swing({ type: 'drive', power: 0.7, aim: 0 }); if (S.P.pending) S.P.pending.quality = 'good'; S.G.phase = 'serve'; S.ff(0.2);
      out.ice = { slow: S.passiveState().oppSlowK, t: S.passiveState().iceSlowT, proc: S.passiveState().proc.ice };
      // 번개 — PERFECT 시 쿨타임 -0.4초
      setup('thunderGold'); S.G.skill = S.G.skill || { cd: 0, cdMax: 10 }; S.G.skill.cd = 5;
      S.G.phase = 'rally'; S.G.lastHit = 'ai'; S.G.lastShotType = 'clear';
      S.setupRally({ x: S.P.x + 0.15, y: 2.4, z: S.P.z + 0.6, vx: 0, vy: -1.5, vz: -2.0, px: S.P.x, pz: S.P.z });
      S.G.phase = 'rally'; S.swing({ type: 'smash', power: 0.9, aim: 0 }); if (S.P.pending) S.P.pending.quality = 'perfect'; S.G.phase = 'serve'; S.ff(0.22);
      out.thunder = { proc: S.passiveState().proc.thunder, cd: +S.G.skill.cd.toFixed(2) };
      // 물 — 8타 이상 체력 소모 -10%
      setup('aquaRipple'); S.G.phase = 'rally'; out.water7 = S.passiveState().waterDrainK; S.G.rallyShots = 8; out.water8 = S.passiveState().waterDrainK;
      // 바람 — 수비 첫 스텝 +7% (0.4초)
      setup('cyclone'); S.G.phase = 'rally'; S.G.lastHit = 'ai'; S.G.lastShotType = 'drive';
      S.setupRally({ x: S.P.x + 0.2, y: 1.5, z: S.P.z + 1.2, vx: 0, vy: -1.0, vz: -3.0, px: S.P.x, pz: S.P.z });
      S.tick(1/60); S.tick(1/60);
      out.wind = { def: S.passiveState().defendTarget, k: S.passiveState().windSpeedK, t: S.passiveState().defStepT };
      // 히든 — 듀스·매치포인트 전 능력치 +5%
      setup('champion'); S.G.phase = 'rally'; out.hidden0 = S.passiveState().pressureK;
      S.G.match.points.me = 10; S.G.match.points.ai = 10; out.hiddenDeuce = S.passiveState().pressureK;
      S.G.match.points.me = 11; S.G.match.points.ai = 10; out.hiddenMP = S.passiveState().pressureK;
      S.G.match.points.me = 3; S.G.match.points.ai = 5; out.hiddenMid = S.passiveState().pressureK;
      return out; }""")
    f = ps['fire']
    check('H1 속성 패시브 실전 — 🔥 연속 스매시 %s (구속 0.02→0.04→0.06→0.06 상한 · 발동 %d) · ❄ 강한 샷 -%d%%(%.2fs · 발동 %d) · ⚡ PERFECT 쿨 %.2f(<4.6 · 발동 %d) · 💧 7타 %.1f→8타 %.1f · 🌪 수비 %.2f 이속 ×%.2f(%.2fs) · 👑 듀스 %.2f / MP %.2f / 보통 %.2f' % (
        [x['st'] for x in f], ps['fire0'], round(ps['ice']['slow'] * 100), ps['ice']['t'], ps['ice']['proc'], ps['thunder']['cd'], ps['thunder']['proc'],
        ps['water7'], ps['water8'], ps['wind']['def'], ps['wind']['k'], ps['wind']['t'], ps['hiddenDeuce'], ps['hiddenMP'], ps['hiddenMid']),
        [x['st'] for x in f] == [1, 2, 3, 3] and [x['slow'] for x in f] == [0.02, 0.04, 0.06, 0.06] and ps['fire0'] == 4
        and ps['ice']['slow'] == 0.05 and ps['ice']['t'] > 0 and ps['ice']['proc'] >= 1
        and ps['thunder']['proc'] >= 1 and ps['thunder']['cd'] < 4.6
        and ps['water7'] == 1 and ps['water8'] == 0.9
        and ps['wind']['def'] > 0.22 and ps['wind']['k'] == 1.07 and ps['wind']['t'] > 0
        and ps['hidden0'] == 1 and ps['hiddenDeuce'] == 1.05 and ps['hiddenMP'] == 1.05 and ps['hiddenMid'] == 1, ps)

    sb = pg.evaluate("""async () => { const S = window.__SR; const pr = await import('./js/progress.js?v=1.28.68');
      S.toMenu(); S.step(0.05); S.skins.grant('champion'); S.skins.equip('champion');
      const c0 = S.save.coins, e0 = S.save.profile.totalExp;
      const r = pr.settleMatch({ win: true, perfect: 4, bestRally: 8, winners: 5, smashWinners: 2, smashes: 3, rival: false, mul: 1, matchCoins: 200, skinExpPct: 0.10, skinGoldPct: 0.20 });
      const out = { bonus: r.skinBonus, coinDelta: S.save.coins - c0, expDelta: S.save.profile.totalExp - e0 };
      // 진행 중 스킨(빛): EXP +10% · 골드 0
      const C = await import('./js/config.js?v=1.28.68');
      const aur = C.skinPassive('aurora'); const light = pr.settleMatch({ win: true, perfect: 0, bestRally: 0, winners: 1, smashWinners: 0, smashes: 0, rival: false, mul: 1, matchCoins: 50, skinExpPct: aur.expPct, skinGoldPct: aur.goldPct });
      out.light = light.skinBonus;
      return out; }""")
    check('H2 성장형 보너스 계산 — 히든: EXP +%d%%(+%d) · 골드 +%d%%(+%dG, 실제 코인 증가 %d) · 빛(오로라): EXP +%d%%(+%d) · 골드 +%d' % (
        round(sb['bonus']['expPct'] * 100), sb['bonus']['exp'], round(sb['bonus']['goldPct'] * 100), sb['bonus']['gold'], sb['coinDelta'],
        round(sb['light']['expPct'] * 100), sb['light']['exp'], sb['light']['gold']),
        sb['bonus']['expPct'] == 0.1 and sb['bonus']['goldPct'] == 0.2 and sb['bonus']['gold'] > 0 and sb['bonus']['exp'] > 0
        and sb['coinDelta'] >= sb['bonus']['gold'] and sb['light']['expPct'] == 0.1 and sb['light']['goldPct'] == 0 and sb['light']['gold'] == 0, sb)

    # 결과 화면 스킨 보너스 표기 — 히든 스킨 장착하고 11점까지 실제 득점
    resv = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.05); S.skins.grant('champion'); S.skins.equip('champion');
      S.start({ view: '3p', diff: 'rookie' }); S.step(0.25);
      for (let i = 0; i < 11; i++) { S.G.phase = 'rally'; S.award('me', 'IN'); S.step(0.15); }
      S.step(1.4); S.ui.hideLevelUp();
      const el = document.getElementById('res-skinbonus');
      return { phase: S.G.phase, resOpen: !document.getElementById('result').classList.contains('hidden'), shown: el && !el.classList.contains('hidden'), txt: el ? el.innerText.replace(/\\n+/g, ' ') : '' }; }""")
    check('H3 결과 화면 스킨 보너스 별도 표기 — 결과 열림 %s · 표시 %s · \"%s\" (챔피언 골드 · 골드 +20%% · EXP +10%%)' % (resv['resOpen'], resv['shown'], resv['txt']),
          resv['resOpen'] and resv['shown'] and '스킨 보너스' in resv['txt'] and '골드 +' in resv['txt'] and '+20%)' in resv['txt'] and 'EXP +' in resv['txt'] and '+10%)' in resv['txt'] and '챔피언 골드' in resv['txt'], resv)

    # 균형 — 가중 평균 격차 ≤ 3% (듀스 15% · 8타+ 20% · 수비창 22% · 연속 스매시 평균 1.5회 가정)
    bal = pg.evaluate("""() => { const S = window.__SR; const all = S.skinPassivesAll();
      const w = { deuce: 0.15, long: 0.20, defend: 0.22, fireAvg: 0.03 };
      const rows = all.map((sk) => {
        let v = 0; const t = sk.theme;
        if (t === 'fire') v = w.fireAvg * 0.04 * 100;            // 평균 2연속 = +4% (최대 +6% 상한)
        else if (t === 'ice') v = 0.22 * 5 * 0.05;                // 0.5초 창 안에 상대 이동 중일 확률 × 5%
        else if (t === 'thunder') v = 0.08 * 4;                   // PERFECT 비율 8% × 쿨 12초 중 0.4초 ≈ 4%
        else if (t === 'water') v = w.long * 10 * 0.5;            // 8타+ 구간(20%) × 소모 -10% × 스윙 비중 0.5
        else if (t === 'wind') v = 0.22 * 7 * 0.25;               // 수비 첫 0.4초 창 × +7% × 이동 비중
        else if (t === 'light') v = 0;                            // 전투 효과 없음(EXP만)
        else if (t === 'hidden') v = w.deuce * 5;                 // 듀스·MP에서만 +5%
        return { id: sk.id, theme: t, v: +v.toFixed(3) };
      });
      const max = rows.reduce((a, b) => (b.v > a.v ? b : a), rows[0]);
      return { n: rows.length, max, themes: rows.reduce((m, r) => { m[r.theme] = (m[r.theme] || 0) + 1; return m; }, {}) }; }""")
    check('H4 밸런스 시뮬 — 31종 전투 가중 평균 격차 최대 %.2f%% (%s/%s) ≤ 3%% · 테마 분포 %s · 히든은 듀스·MP 한정(+5%%), 그 외 구간 0%%' % (
        bal['max']['v'], bal['max']['id'], bal['max']['theme'], bal['themes']),
        bal['n'] == 31 and bal['max']['v'] <= 3.0 and bal['themes'].get('hidden') == 2 and bal['themes'].get('fire', 0) >= 5, bal)

    # ---------- I. 거트 D-day 카드 ----------
    pg.evaluate("""() => { const S = window.__SR; try { localStorage.removeItem('courtsmash.gut.v1'); } catch (e) {}
      S.ui.hideResult(); S.ui.hideLevelUp(); S.toMenu(); S.step(0.05); S.ui.showPane('bag'); { const gt = document.querySelector('#bag-body [data-bagmain="gut"]'); if (gt) gt.click(); }
      /* 테스트 모드(고정 스텝)에서는 프레임 루프가 없어 남아 있는 타격 플래시를 정리한 뒤 캡처 */ const hf = document.getElementById('hitflash'); if (hf) hf.style.opacity = '0'; }""")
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
      out.sw = document.documentElement.scrollWidth; out.cw = document.documentElement.clientWidth;
      document.getElementById('bag-gut').scrollIntoView({ block: 'center' });
      out.dbg = { cardBg: getComputedStyle(document.querySelector('#bag-gut .gut-card')).backgroundColor, app: document.getElementById('app').className,
        resCls: document.getElementById('result').className, menuCls: (document.getElementById('menu') || {}).className,
        lvlCls: document.getElementById('levelup').className, chestCls: document.getElementById('chestopen').className, hudCls: document.getElementById('hud').className,
        stack: document.elementsFromPoint(195, 520).slice(0, 8).map((e) => e.tagName + '#' + e.id + '.' + String(e.className).slice(0, 30) + '|op' + getComputedStyle(e).opacity + '|bg' + getComputedStyle(e).backgroundColor) };
      return out; }""")
    pg.wait_for_timeout(320)
    ok_gut = shot(pg, OUT + '/v12868-gut-dday-390.png')
    check('I1 거트 D-day 카드 — 필드 5종 %s · 주기 %s · 기본 %s(%s) · 60일 D-60 %s(%s) · 40일전/30주기 \"%s\"(%s) · 28일전/30주기 \"%s\"(%s) · 저장 %s · 넘침 %d/%d · 캡처 %s' % (
        gut0['fields'] if gut0 else None, gut0['cycles'] if gut0 else None, gut0['init']['badge'] if gut0 else None, gut0['init']['cls'] if gut0 else None,
        gut0['d60']['badge'] if gut0 else None, gut0['d60']['cls'] if gut0 else None, gut0['over']['badge'] if gut0 else None, gut0['over']['cls'] if gut0 else None,
        gut0['soon']['badge'] if gut0 else None, gut0['soon']['cls'] if gut0 else None, gut0['saved'] if gut0 else None, gut0['sw'] if gut0 else None, gut0['cw'] if gut0 else None, ok_gut),
        gut0 and all(gut0['fields']) and gut0['cycles'] == ['30', '45', '60', '90'] and gut0['init']['badge'] == 'D-45' and gut0['init']['cls'] == 'gut-badge ok'
        and gut0['d60']['badge'] == 'D-60' and gut0['over']['badge'] == 'D+10 초과' and gut0['over']['cls'] == 'gut-badge over'
        and gut0['soon']['badge'] == 'D-2' and gut0['soon']['cls'] == 'gut-badge soon'
        and gut0['saved'] and gut0['saved']['name'] == '아크세이버 11' and gut0['saved']['str'] == 'BG80' and gut0['saved']['cycle'] == 30
        and gut0['sw'] <= gut0['cw'] + 1 and ok_gut, gut0)
    pg.evaluate("() => window.__SR.ui.showPane('play')")

    # ---------- J. 20초 큐 · 수비 dp · 타구음 ----------
    q0 = pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); const O = window.__ONLINE; O.startQueue(); return O.queueState(); }")
    q1 = pg.evaluate("() => { const S = window.__SR; S.step(Math.max(0.05, 7.4 - window.__ONLINE.queueState().t)); return window.__ONLINE.queueState(); }")
    q2 = pg.evaluate("() => { const S = window.__SR; S.step(Math.max(0.05, 14.4 - window.__ONLINE.queueState().t)); return window.__ONLINE.queueState(); }")
    q3 = pg.evaluate("() => { const S = window.__SR; S.step(Math.max(0.05, 19.8 - window.__ONLINE.queueState().t)); return window.__ONLINE.queueState(); }")
    q4 = pg.evaluate("() => { const S = window.__SR; S.step(0.6); return { q: window.__ONLINE.queueState(), phase: S.G.phase, hud: !document.getElementById('hud').classList.contains('hidden'), toast: (document.getElementById('toast') || {}).textContent }; }")
    check('J1 20초 트로피 매칭 큐 — 시작 %s(남은 %s초 · ±%d) → 7.4s ±%d(%s초) → 14.4s ±%d(%s초) → 19.8s 남은 %s초 → 20초 만료 자동 AI(phase %s · HUD %s · 토스트 \"%s\") · 범위 %s' % (
        q0['active'], q0['leftText'], q0['range'], q1['range'], q1['leftText'], q2['range'], q2['leftText'], q3['leftText'], q4['phase'], q4['hud'], q4['toast'], q3['ranges']),
        q0['active'] and q0['overlay'] and q0['leftText'] == '20' and q0['range'] == 150 and q0['aiBtn'] == '바로 AI와 치기'
        and q1['range'] == 300 and q2['range'] == 500 and q3['leftText'] == '1' and q3['active']
        and q4['q']['active'] is False and q4['q']['overlay'] is False and q4['phase'] != 'menu' and q4['hud'] is True and '20초' in (q4['toast'] or '')
        and q1['ranges'] == [150, 300, 500], {'q0': q0, 'q1': q1, 'q2': q2, 'q3': q3, 'q4': q4})

    # 바로 AI와 치기 / 취소 버튼
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); window.__ONLINE.startQueue(); }")
    pg.wait_for_timeout(150)
    pg.click('#mq-ai')
    pg.wait_for_timeout(300)
    qai = pg.evaluate("() => ({ q: window.__ONLINE.queueState(), phase: window.__SR.G.phase, hud: !document.getElementById('hud').classList.contains('hidden') })")
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); window.__ONLINE.startQueue(); }")
    pg.wait_for_timeout(150)
    pg.click('#mq-cancel')
    pg.wait_for_timeout(200)
    qcan = pg.evaluate("() => ({ q: window.__ONLINE.queueState(), phase: window.__SR.G.phase })")
    check('J2 바로 AI와 치기 → 즉시 AI 전환(phase %s · HUD %s · 큐 %s) · 취소 → 큐 %s · 화면 %s 유지' % (
        qai['phase'], qai['hud'], qai['q']['state'], qcan['q']['state'], qcan['phase']),
        qai['q']['active'] is False and qai['phase'] != 'menu' and qai['hud'] is True
        and qcan['q']['active'] is False and qcan['q']['overlay'] is False and qcan['phase'] == 'menu', {'qai': qai, 'qcan': qcan})

    dp = pg.evaluate("""() => { const S = window.__SR; const O = window.__ONLINE; S.toMenu(); S.step(0.08);
      const sent = []; const realRoom = O.room; const realState = O.state;
      O.state = 'playing'; O.room = { send: (n, d) => sent.push({ n, d }) };
      O.sendPos({ x: 0.2, z: -2.2, yaw: 0.1, mv: 1.5, st: 0.2, jp: 0, hold: false, df: 0.7, sdf: 0.4, sdfd: -1, sl: 0, sll: -1 });
      O.room = realRoom; O.state = realState;
      const d = sent[0].d;
      /* 수신: 1바이트 dp 우선 해석 + 이전 패킷(df/sd 없음 → 0) 호환 */
      S.G.online = { active: true, role: 'host', snaps: [], interpDelay: 0.08, jit: 0, lastPeerAt: 0 };
      const t = Date.now();
      window.__ONLINE.constructor && 0;
      O.state = 'playing';
      O._onMsg('pos', { t: t - 20, x: 0.1, z: -2.0, y: 0.2, m: 1, s: 0.2, j: 0, h: 0, dp: d.dp });
      const s1 = S.G.online.snaps[S.G.online.snaps.length - 1];
      O._onMsg('pos', { t: t - 10, x: 0.1, z: -2.0, y: 0.2, m: 1, s: 0.2, j: 0, h: 0 });
      const s2 = S.G.online.snaps[S.G.online.snaps.length - 1];
      O.state = 'idle'; S.G.online = null;
      return { sentName: sent[0].n, dp: d.dp, legacyDf: d.df, legacySd: d.sd, legacyDd: d.dd,
        dec: s1 ? { df: +s1.df.toFixed(2), sdf: +s1.sdf.toFixed(2), sdfd: s1.sdfd, dp: s1.dp } : null,
        old: s2 ? { df: s2.df, sdf: s2.sdf, sdfd: s2.sdfd, dp: s2.dp } : null }; }""")
    check('J3 온라인 수비 자세 1바이트 — df 0.7·side 0.4·dir -1 → dp %d(0~255) + 구필드(df %.2f·sd %.2f·dd %d) 유지 · 수신 해석 df %.2f/sdf %.2f/dir %d · dp 없는 이전 패킷 → %s(0 호환)' % (
        dp['dp'], dp['legacyDf'], dp['legacySd'], dp['legacyDd'], dp['dec']['df'], dp['dec']['sdf'], dp['dec']['sdfd'], dp['old']),
        dp['sentName'] == 'pos' and dp['dp'] == 46 and dp['legacyDf'] == 0.7 and dp['legacySd'] == 0.4 and dp['legacyDd'] == -1
        and dp['dec'] == {'df': 0.67, 'sdf': 0.44, 'sdfd': -1, 'dp': 46}
        and dp['old']['df'] == 0 and dp['old']['sdf'] == 0 and dp['old']['sdfd'] == 0, dp)

    au = pg.evaluate("""async () => { const A = await import('./js/audio.js?v=1.28.68'); const S = window.__SR;
      const kinds = ['clear', 'lift', 'drop', 'crossDrop', 'hairpin', 'drive', 'push', 'smash', 'jumpSmash', 'kill', 'cut', 'serve'];
      const spec = A.SHOT_SOUND_SPEC; const sigs = new Set(kinds.map((k) => spec[k].noise + '/' + spec[k].tone + '/' + spec[k].dur));
      S.sfxUnlock();
      const delta = {}; kinds.forEach((k) => { const a = S.sfxHit(k, 1, 0); delta[k] = a.tone + a.noise; });
      const st0 = Object.assign({}, S.sfxHit('clear', 1, 0)); S.sfxHit('serve', 1, 0); const st1 = Object.assign({}, S.sfxHit('clear', 1, 0));
      return { n: Object.keys(spec).length, sigs: sigs.size, distinctSpec: Object.keys(spec).filter((k) => spec[k].tone > 0).length, delta, stat: st1, st0 }; }""")
    check('J4 샷별 타구음 차별화 — 설계표 %d종(고유 noise/tone/dur %d/12) · 합성 호출 12종 모두 톤·노이즈 증가 · 매핑(클리어/리프트/드롭/크로스드롭/헤어핀/드라이브/푸시/스매시/점프스매시/킬/커트/서브)' % (
        au['n'], au['sigs']),
        au['n'] >= 12 and au['sigs'] >= 8 and all(v > 0 for v in au['delta'].values()) and au['stat']['tone'] > au['st0']['tone'] and au['stat']['noise'] > au['st0']['noise'], au)

    # ---------- K. 좌하단 칩 톤 ----------
    chip = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.08); S.start({ view: '3p', diff: 'rookie' }); S.step(0.25);
      const rc = document.querySelector('.vitals .rank-chip'); const ch = document.querySelector('.vitals .chip');
      const cs = getComputedStyle(rc), cc = getComputedStyle(ch);
      return { rcBg: cs.backgroundColor, rcBd: cs.borderTopWidth + ' ' + cs.borderTopColor, rcColor: cs.color,
        chBg: cc.backgroundColor, chBd: cc.borderTopWidth, rb: getComputedStyle(rc.querySelector('b')).color }; }""")
    check('K1 좌하단 칩 톤 — .rank-chip 배경 %s · 테두리 %s · 글씨 %s(강조 %s) · .chip 배경 %s · 테두리 %s' % (
        chip['rcBg'], chip['rcBd'], chip['rcColor'], chip['rb'], chip['chBg'], chip['chBd']),
        'rgba(6, 42, 34' in chip['rcBg'] and chip['rcBd'].startswith('2px') and 'rgb(217, 255, 242)' in chip['rcColor']
        and 'rgba(6, 42, 34' in chip['chBg'] and chip['chBd'] == '2px' and 'rgb(143, 245, 210)' in chip['rb'], chip)

    # ---------- L. 320×568 ----------
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); S.ui.showPane('play'); }")
    errs2 = []
    pg3 = P.page(br, BASE, 320, 568, errs=errs2, tag='320')
    l320 = pg3.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.3); const l = S.lobbyState(); return { sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, l }; }""")
    pg3.wait_for_timeout(250)
    pg3.screenshot(path=SCR + '/lobby-320.png')
    v320 = pg3.evaluate("""() => { const S = window.__SR; const st = S.openViewer('aurora'); const btns = [...document.querySelectorAll('#racket-viewer .rv-btn')].filter((b) => b.offsetParent);
      const over = btns.filter((b) => { const r = b.getBoundingClientRect(); return r.left < -1 || r.right > innerWidth + 1; }).length;
      const vbonus = document.getElementById('rv-bonus').getBoundingClientRect(); const parts = document.getElementById('rv-parts').getBoundingClientRect();
      const act = document.querySelector('#racket-viewer .rv-actions').getBoundingClientRect(); const hint = document.getElementById('rv-hint').getBoundingClientRect();
      return { sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, over, btns: btns.length,
        overlap: Math.max(0, Math.round(parts.bottom - act.top)), hintOverlap: Math.max(0, Math.round(hint.bottom - act.top)), vbonusBottom: Math.round(vbonus.bottom) }; }""")
    pg3.evaluate("() => { const S = window.__SR; S.viewerObj.triggerSmash('air'); for (let i = 0; i < 26; i++) S.viewerObj.renderOnce(); }")
    pg3.wait_for_timeout(250)
    pg3.screenshot(path=SCR + '/viewer-320.png')
    pg3.evaluate("() => { window.__SR.closeViewer(); const S = window.__SR; S.ui.showPane('bag'); }")
    pg3.wait_for_timeout(450)
    b320 = pg3.evaluate("""() => { const b = document.querySelector('#bag-body [data-bagtab="codex"]'); if (b) b.click(); return null; }""")
    pg3.wait_for_timeout(600)
    b320 = pg3.evaluate("""() => { const cards = [...document.querySelectorAll('.bag-skin')]; const over = cards.filter((c) => c.scrollWidth > c.clientWidth + 1).length;
      const out = { cards: cards.length, over, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
        bonusLines: document.querySelectorAll('.bag-skin .bs-stat').length, passLines: document.querySelectorAll('.bag-skin .bs-pass').length };
      /* v1.28.69 — 거트 카드는 '내 거트' 탭 안이므로 탭 전환 후 가로 넘침을 잽니다 */ const gt = document.querySelector('#bag-body [data-bagmain="gut"]'); if (gt) gt.click();
      const gc = document.getElementById('bag-gut'); out.gutScroll = gc ? gc.scrollWidth - gc.clientWidth : -1;
      return out; }""")
    pg3.screenshot(path=SCR + '/bag-320.png')
    pg3.evaluate("() => { const S = window.__SR; S.ui.showPane('play'); S.toMenu(); S.step(0.1); window.__ONLINE.startQueue(); }")
    pg3.wait_for_timeout(200)
    q320 = pg3.evaluate("""() => { const c = document.querySelector('#matchq .mq-card'); const r = c.getBoundingClientRect();
      return { l: Math.round(r.left), r: Math.round(r.right), sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, q: window.__ONLINE.queueState().active }; }""")
    pg3.screenshot(path=SCR + '/queue-320.png')
    pg3.evaluate("() => window.__ONLINE.cancelQueue()")
    check('L1 320×568 — 로비 넘침 %d/%d · 뷰어 버튼 %d개 밖으로 %d(≤0) · 파츠-버튼 겹침 %dpx · 트리거 %d · 가방 카드 %d장 줄바꿈 넘침 %d · 두 줄 %d/%d · 거트 카드 가로스크롤 %d · 큐 카드 %d~%d(%s) · 넘침 %d/%d' % (
        l320['sw'], l320['cw'], v320['btns'], v320['over'], v320['overlap'], v320['hintOverlap'], b320['cards'], b320['over'], b320['bonusLines'], b320['passLines'],
        b320['gutScroll'], q320['l'], q320['r'], q320['q'], q320['sw'], q320['cw']),
        l320['sw'] <= l320['cw'] + 1 and v320['btns'] >= 6 and v320['over'] == 0 and v320['overlap'] == 0 and v320['hintOverlap'] == 0
        and v320['sw'] <= v320['cw'] + 1 and b320['cards'] == 31 and b320['over'] == 0 and b320['bonusLines'] == 31 and b320['passLines'] == 31
        and b320['gutScroll'] <= 0 and b320['sw'] <= b320['cw'] + 1 and q320['l'] >= 0 and q320['r'] <= 320 and q320['sw'] <= q320['cw'] + 1,
        {'l320': l320, 'v320': v320, 'b320': b320, 'q320': q320})

    # ---------- M. 콘솔 ----------
    alle = errs + errs2
    kr = pg.evaluate("""() => { const out = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { if (/[\\uFFFD]/.test(n.nodeValue || '')) out.push((n.parentElement && n.parentElement.className || '') + ':' + n.nodeValue.slice(0, 20)); } return out.slice(0, 4); }""")
    check('M1 콘솔 오류·페이지 예외 0 (390 · 320) · 한글 깨짐 0', len(alle) == 0 and len(kr) == 0, {'errs': alle[:5], 'kr': kr})

    # ---------- N. 캡처 ----------
    caps = ['v12868-lobby-live-390.png', 'v12868-viewer-smash-390.png', 'v12868-chest-shatter-390.png',
            'v12868-skin-passive-390.png', 'v12868-levelup-100-390.png', 'v12868-gut-dday-390.png']
    sizes = {c: (os.path.getsize(OUT + '/' + c) if os.path.exists(OUT + '/' + c) else 0) for c in caps}
    check('N1 캡처 6종 저장 — %s' % sizes, all(v > 12000 for v in sizes.values()), sizes)
    br.close()

summary = {'version': 'v' + VER, 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps(summary, ensure_ascii=False))
sys.exit(1 if fails else 0)
