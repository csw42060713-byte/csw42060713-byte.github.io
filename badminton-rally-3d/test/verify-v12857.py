# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.67 검증 — 스매시 ㄴ자 트로피·등 뒤 드롭·회내 임팩트 · 사이드 수비 대칭 교정 ·
여자 캐릭터(포니테일·네이비+민트·스커트·가방 남/여 토글·AI 남/여 혼합) · 스킨 임팩트(3겹 충격파·코어·오라 잔광·방사 스파크·스윙 리본) ·
전 화면 글씨 잘림/겹침 수정(상자 슬롯 레어·에픽 라벨 가림, 스와이프 구질 칩 잘림, 320 전술 배지 말줄임, 한글 keep-all)

  python3 test/verify-v12857.py            # 로컬
  python3 test/verify-v12857.py --live     # 라이브 (?nocache=12867)

  A 정적: 버전 1.28.67 · 신규 소스/CSS 마커 · 구 브랜드 0건
  B 로비(390·320): 상자 슬롯 라벨 잘림/가림 0(cs-mark 분리) · 가로 넘침 0 · keep-all · 콘솔 오류 0 · v12857-menu-390.png
  C 스매시 4단계(poseLab): ㄴ자 트로피 → 등 뒤 드롭 → 회내 임팩트(면 법선 +z) → 팔로우스루 · v12857-smash-sequence.png
  D 사이드 수비(포핸드·백핸드 대칭): 리드 무릎 80~95° · 접지/관통 0 · 골반+몸통 개방 20~28° · 라켓 도달 |x|≥1.0 대칭 · 면 법선 앞·위 · v12857-side-defense-compare.png
  E 여자 캐릭터: 가방 토글 → 저장 playerGender·즉시 반영·새로고침 유지 · 텍스처/키트/포니테일/스커트 · v12857-female-closeup-390.png · v12857-female-ingame-390.png · AI 남/여 번갈이 + 키트 색 유지
  F 스킨 임팩트: 3겹 링·코어·오라 잔광(스킨 고유 색)·방사 스파크·등급(l/e)별 색 구분 · 3인칭 드로우콜 ≤360(기본·임팩트) · v12857-impact-390.png
  G 320×568: 가로 넘침 0 · 320 전술 배지 말줄임 0 · 드로우콜 ≤360
  H 콘솔 오류 0 · 한글 깨짐 0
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

PORT = 9359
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
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:460] if detail is not None else ''), flush=True)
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
         'js/effects.js', 'js/athlete.js', 'js/racket.js', 'js/ai.js', 'js/online.js', 'js/court.js', 'js/shotmap.js', 'js/shuttle.js']
texts = {}
for f in FILES:
    st, t = get(f)
    texts[f] = t
    if st != 200:
        check('A0 파일 응답 ' + f, False, {'http': st})
html, sw, css, ui, ath, fx, mn, stc, idx = (texts['index.html'], texts['sw.js'], texts['css/style.css'], texts['js/ui.js'],
                                             texts['js/athlete.js'], texts['js/effects.js'], texts['js/main.js'], texts['js/store.js'], texts['index.html'])
check('A1 index.html v%s · ?v=%s · js/main.js?v=%s · css/style.css?v=%s · 로비/스플래시 마크업 유지' % (VER, VER, VER, VER),
      ('v' + VER) in html and ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html
      and ('assets/lobby-bg.jpg?v=' + VER) in css and all(k in html for k in ('id="boot"', 'id="start-main"', 'id="promo-banner"', 'id="challenge-btn"', 'id="chest-row"')),
      {'ver': html.count(VER)})
check('A2 package.json %s · sw.js VERSION %s / CACHE court-smash-v · privacy.html v%s' % (VER, VER, VER),
      ('"version": "%s"' % VER) in texts['package.json'] and ("VERSION = '%s'" % VER) in sw and "CACHE = 'court-smash-v'" in sw and ('v' + VER) in texts['privacy.html'], None)
OLD_BRAND = ['SHUTTLE RALLY', 'SMASH RALLY', 'SHUTTLE LEAGUE']
hits = [f + ':' + pat for f in FILES for pat in OLD_BRAND if pat in (texts[f].replace("'smash-rally-3d-'", '') if f == 'sw.js' else texts[f])]
check('A3 구 브랜드 문구 잔존 0건', len(hits) == 0, {'hits': hits[:6]})

mk = {
    'smash_t': ('t1: 0.30' in ath and 't2: 0.44' in ath and 'hit: 0.60' in ath),
    'smash_A': ('sx: -1.57, sz: 1.50, ex: -1.50, wr: 1.40, roll: 2.10, sy: 0.35' in ath),
    'smash_D': ('sx: -3.05, sz: 0.36, ex: -1.61, wr: 1.01, roll: 1.37, sy: -0.80' in ath),
    'smash_H': ('sx: -2.95, sz: 0.42, ex: 0.09, wr: 1.85, roll: -0.25, sy: 0.30' in ath),
    'coil_hold': ('const rel0 = 0.40;' in ath),
    'side_arm_fore': ('sx: -0.94, sz: 0.56, sy: 0.38, ex: -0.18, wr: 0.20, byw: -0.46, roll: 2.00' in ath),
    'side_arm_back': ('sx: -1.56, sz: -0.70, sy: 0.16, ex: -0.06, wr: 0.40, byw: -0.26, roll: -2.00' in ath),
    'side_hip': ('const hipSwayX = Math.sin(this.idleT * 0.62) * 0.006 * swayK;' in ath),
    'female_kit': ('const FEMALE_KIT = { shirt: 0x16264c, shorts: 0x101c3a, accent: 0x1fd1b8, hair: 0x2c1b12' in ath),
    'female_jersey': ('function drawJerseyFemale(g, S, o)' in ath and "if (o && o.female) return drawJerseyFemale(g, S, o);" in ath),
    'female_face': ('const female = !!o.female;' in ath and "female: female, eyeH: 45" in ath),
    'female_hair': ('this.hairF = hairF;' in ath and 'this.pony = pony;' in ath and 'this.skirt = skirt;' in ath and 'this.skirtHem = skirtHem;' in ath),
    'set_gender': ('  setGender(g) {' in ath and 'this.femaleKit = !!opts.femaleKit;' in ath),
    'sash': ('this.headG.visible = !fem' in ath or 'this.hairG.visible = !fem' in ath),
}
check('A4 athlete.js 마커 — 스매시 4단계(t1 0.30/t2 0.44/hit 0.60 · A/D/H 키프레임 · 코일 유지 0.40) · 사이드 수비 양손 대칭 팔 타깃 · 힙 스웨이 누적 제거 · 여자 키트/유니폼/얼굴/포니테일/스커트/setGender',
      all(mk.values()), {k: v for k, v in mk.items() if not v})
mf = {
    'tier': ('export const FX_TIER' in fx and 'export function fxTier' in fx and 'export const FX_SIG' in fx and 'export function fxSig' in fx),
    'ring3': ("this.ring3 = new THREE.Mesh(new THREE.RingGeometry(0.70, 0.713, 64)" in fx and 'this.rinfo3' in fx),
    'core': ("this.core = new THREE.Sprite(this.coreMat)" in fx and 'this.cinfo' in fx),
    'glow': ("this.glow = new THREE.Sprite(this.glowMat)" in fx and 'this.ginfo' in fx),
    'sparks': ('_spawnSparks(pos, pal, power, count, sigCol)' in fx and 'new THREE.InstancedMesh(sparkGeo, this.sparkMat, SPARK_N)' in fx),
    'inst_shards': ('new THREE.InstancedMesh(shardGeo, this.shardMat, SHARD_N)' in fx and 'this.shardMesh.setMatrixAt' in fx),
    'one_bolts': ('this.boltMesh = new THREE.LineSegments(g, new THREE.LineBasicMaterial({' in fx and 'vertexColors: true' in fx),
    'burst_skip_flash': ("if (style !== 'burst') this.flash.visible = true;" in fx),
}
mm = {
    'trail3': ("const trail3 = new RacketTrail(scene, '#c6f24e');" in mn and 'trail3.push(_hp, G.now, 1);' in mn),
    'gender_persist': ('function applyGenderPersist(g) {' in mn and "setGender: (g) => applyGenderPersist(g)" in mn),
    'ai_mix': ('G.aiGenderSerial = (G.aiGenderSerial || 0) + (training ? 0 : 1);' in mn and "opponent.athlete.setGender(femAI ? 'female' : 'male');" in mn),
    'player_female_kit': ('femaleKit: true,' in mn and "gender: save.playerGender === 'female' ? 'female' : 'male'," in mn),
    'store_key': ("playerGender: 'male'," in stc and "if (s.playerGender !== 'female' && s.playerGender !== 'male') s.playerGender = 'male';" in stc),
    'ui_toggle': ('data-gender="male"' in ui and 'data-gender="female"' in ui and "const gBtn = e.target.closest('[data-gender]');" in ui),
    'ui_cs_mark': ('class="cs-emblem"' in html and 'cs-img' in ui and 'cs-lock' in ui),   # v1.28.66 — 상자 슬롯 문양(cs-mark)이 6종 아트 이미지(cs-img)로 교체(제목 배지 .cs-emblem 과의 충돌도 계속 0)
}
cs = {
    'cs_mark_css': ('#menu .chest-slot .cs-mark {' in css and '#menu .chest-slot .cs-emblem' not in css),
    'sg_wrap': ('.sg-chip {\n  display: flex; align-items: center; gap: 1px 3px; justify-content: center; flex-wrap: wrap;' in css),
    'keepall': ('body, button, input, select, textarea { word-break: keep-all; overflow-wrap: break-word; }' in css),
    'tactic320': ('@media (max-width: 380px) {\n  .tactic-hud { max-width: calc(100% - 112px);' in css),
    'gt_btn': ('.gender-toggle { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }' in css and '.gt-btn[data-gender="female"].active {' in css),
    'sglabel': ('<i class="down">↓</i>높게<b>공죽이기</b>' in html),
}
check('A5 effects.js 마커 — FX_TIER/fxSig · 3겹 충격파 ring3 · 코어 섬광 · 오라 잔광 · 방사 스파크(InstancedMesh) · 파편/번개 단일 드로우콜 · burst flash 생략',
      all(mf.values()), {k: v for k, v in mf.items() if not v})
check('A6 main/store/ui 마커 — 3인칭 스윙 리본 trail3 · applyGenderPersist · AI 남/여 혼합 · playerGender 저장/보정 · 가방 남/여 토글 · cs-mark 분리',
      all(mm.values()), {k: v for k, v in mm.items() if not v})
check('A7 CSS 마커 — cs-mark 분리 · sg-chip 줄바꿈 · 전역 keep-all · 320 전술 배지 · 남/여 토글 스타일 · 스와이프 구질 라벨 "높게"',
      all(cs.values()), {k: v for k, v in cs.items() if not v})

# ================= B. 로비: 상자 슬롯 라벨 + 390/320 =================
CHEST_INIT = """(() => { const k='courtsmash.save.v1'; let s={}; try { s = JSON.parse(localStorage.getItem(k)||'{}'); } catch(e) {}
  s.trophy = 520; s.coins = 1280; s.keys = 1;
  s.chests = { slots: [{type:'rare', state:'unlocking', endsAt: Date.now()+74000}, {type:'epic', state:'locked', endsAt:0}, {type:'wood', state:'ready', endsAt:0}, null], unlocking: 0, opened: 3 };
  localStorage.setItem(k, JSON.stringify(s)); })()"""

SLOT_JS = """() => {
  const out = [];
  document.querySelectorAll('#chest-row .chest-slot').forEach((b) => {
    const bb = b.getBoundingClientRect(); const cs = b.querySelector('.cs-mark');
    const mk = cs ? cs.getBoundingClientRect() : null;
    const nm = b.querySelector('.cs-name'), st = b.querySelector('.cs-state');
    const nr = nm ? nm.getBoundingClientRect() : null;
    const sr = (st && st.textContent.trim()) ? st.getBoundingClientRect() : null;
    const inside = (r) => !!r && r.left >= bb.left - 0.5 && r.right <= bb.right + 0.5 && r.top >= bb.top - 0.5 && r.bottom <= bb.bottom + 0.5;
    // 라벨 중앙을 덮고 있는 요소가 라벨(또는 그 자식)인지
    const topAt = (r) => { if (!r) return null; const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return el ? (el.closest('.cs-name, .cs-state') ? 'label' : ((el.className || el.id || el.tagName) + '').slice(0, 24)) : null; };
    const overlapMk = (r) => !!r && !!mk && !(r.right <= mk.left + 0.5 || r.left >= mk.right - 0.5 || r.bottom <= mk.top + 0.5 || r.top >= mk.bottom - 0.5);
    out.push({ name: nm ? nm.textContent : '', state: st ? st.textContent.trim() : '', inside: inside(nr) && (!sr || inside(sr)),
      nameTop: topAt(nr), stateTop: sr ? topAt(sr) : 'label', overlapMk: overlapMk(nr) || (sr ? overlapMk(sr) : false),
      mark: cs ? cs.textContent : '', fs: nm ? getComputedStyle(nm).fontSize : '' });
  });
  return out; }"""

with sync_playwright() as p:
    br = P.launch(p)
    errs = []
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.add_init_script(CHEST_INIT)
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE, wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=9000)
    except Exception:
        pass
    pg.wait_for_timeout(600)
    shot(pg, OUT + '/v12857-menu-390.png')
    sl = pg.evaluate(SLOT_JS)
    names = [x['name'] for x in sl]
    ok_slots = (names == ['레어', '에픽', '일반', '빈 칸'] and all(x['inside'] and x['nameTop'] == 'label' and (x['stateTop'] in ('label', None)) and not x['overlapMk'] for x in sl))
    check('B1 로비 상자 4칸 라벨(%s): 라벨이 슬롯 안에 온전히 · 문양(.cs-mark)이 라벨을 덮지 않음 · 라벨 중앙 최상위 요소=라벨(가림 0) · 상태문구(%s)' % (
          ', '.join(names), ', '.join(x['state'] or '-' for x in sl)), ok_slots, sl)
    lb = pg.evaluate("""() => { const d = document.documentElement; const over = [];
      document.querySelectorAll('#menu *').forEach((e) => { const r = e.getBoundingClientRect(); if (r.width > 0 && (r.right > innerWidth + 1 || r.left < -1)) over.push((e.id || e.className || e.tagName) + ''); });
      const nm = document.querySelector('#chest-row .cs-name'); const wb = nm ? getComputedStyle(nm).wordBreak : '';
      return { sw: d.scrollWidth, cw: d.clientWidth, over: over.slice(0, 6), menuOn: document.getElementById('app').classList.contains('menu-on'), wb: wb, sg: (document.querySelector('.sg-chip b') ? getComputedStyle(document.querySelector('.sg-chip')).flexWrap : '') }; }""")
    check('B2 로비 390: 가로 넘침 0(%d/%d) · 3D 캔버스 숨김(menu-on %s) · 한글 keep-all(%s)' % (lb['sw'], lb['cw'], lb['menuOn'], lb['wb']),
          lb['sw'] <= lb['cw'] + 1 and len(lb['over']) == 0 and lb['menuOn'] is True and lb['wb'] == 'keep-all', lb)

    ctx2 = br.new_context(viewport={'width': 320, 'height': 568}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx2.add_init_script(CHEST_INIT)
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
    pg2.wait_for_timeout(500)
    shot(pg2, OUT + '/v12857-menu-320.png')
    sl2 = pg2.evaluate(SLOT_JS)
    lb2 = pg2.evaluate("() => { const d = document.documentElement; const over = []; document.querySelectorAll('#menu *').forEach((e) => { const r = e.getBoundingClientRect(); if (r.width > 0 && (r.right > innerWidth + 1 || r.left < -1)) over.push((e.id || e.className || e.tagName) + ''); }); return { sw: d.scrollWidth, cw: d.clientWidth, over: over.slice(0, 6) }; }")
    ok_slots2 = (len(sl2) == 4 and all(x['inside'] and x['nameTop'] == 'label' and not x['overlapMk'] for x in sl2))
    check('B3 로비 320: 상자 라벨 4칸 온전·가림 0(%s) · 가로 넘침 0(%d/%d)' % (', '.join(x['name'] for x in sl2), lb2['sw'], lb2['cw']),
          ok_slots2 and lb2['sw'] <= lb2['cw'] + 1 and len(lb2['over']) == 0, {'slots': sl2, 'lb': lb2})

    # 설정: 스와이프 구질 칩 잘림 0 (390·320)
    def sg_clip(pgx):
        pgx.evaluate("() => { document.getElementById('m-settings').click(); }")
        pgx.wait_for_timeout(320)
        r = pgx.evaluate("""() => { const out = []; document.querySelectorAll('.sg-chip').forEach((c) => { if (c.scrollWidth > c.clientWidth + 1 || c.scrollHeight > c.clientHeight + 1) out.push(c.textContent + ':' + c.scrollWidth + '/' + c.clientWidth); });
          const sc = document.querySelector('.sg-cross'); let txt = sc ? sc.textContent.trim() : '';
          return { n: document.querySelectorAll('.sg-chip').length, clip: out, txt: txt.slice(0, 26), over: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1 }; }""")
        shot(pgx, OUT + '/v12857-settings-%d.png' % pgx.viewport_size['width'])
        pgx.evaluate("() => { const b = document.querySelector('#settings .ov-close, #setup .ov-close, #settings-close, #setup-close'); if (b) b.click(); document.querySelectorAll('.overlay').forEach((o) => { if (o.id !== 'app' && !o.classList.contains('hidden') && o.id !== 'boot') o.classList.add('hidden'); }); }")
        return r
    sg1 = sg_clip(pg)
    sg2 = sg_clip(pg2)
    check('B4 스와이프 구질 칩 잘림 0 — 390: 칩 %d개/잘림 %d · 320: 칩 %d개/잘림 %d' % (sg1['n'], len(sg1['clip']), sg2['n'], len(sg2['clip'])),
          sg1['n'] == 9 and len(sg1['clip']) == 0 and sg2['n'] == 9 and len(sg2['clip']) == 0, {'c390': sg1['clip'], 'c320': sg2['clip']})

    # ================= C. 스매시 4단계 =================
    pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.2); S.setTrophy(120); S.start({ view: '3p' }); S.step(0.4);
      document.getElementById('hud').style.opacity = '0'; const m = document.getElementById('menu'); if (m) m.classList.add('hidden');
      document.getElementById('app').classList.remove('menu-on'); S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show');
      document.getElementById('scene').style.visibility = 'visible'; }""")
    SP = pg.evaluate("""(ps) => { const S = window.__SR; const out = {};
      for (const pv of ps) {
        const h = S.poseLab({ ready: 0, crouch: 0.2, swing: { type: 'smash', p: pv }, scHold: pv * 0.5 }, 30);
        const b = S.body(); const g = b.racketPivot.children[0]; g.updateWorldMatrix(true, false);
        const e = g.matrixWorld.elements; const n = [e[8], e[9], e[10]]; const ln = Math.hypot(n[0], n[1], n[2]);
        out[pv] = { head: h.racketHead, hand: h.hand[0], el: h.elbow[0], sh: h.shoulder[0], ex: h.armL.ex, wr: h.armL.wr, roll: +b.armL.hand.rotation.z.toFixed(2), n: n.map((v) => +(v / ln).toFixed(2)) };
      }
      return out; }""", [0.30, 0.38, 0.44, 0.60, 0.70, 0.80])
    t0, d0, m0, h0, f0, f1 = SP['0.3'], SP['0.38'], SP['0.44'], SP['0.6'], SP['0.7'], SP['0.8']
    ok_trophy = t0['ex'] <= -1.3 and t0['hand'][1] >= t0['el'][1] + 0.15 and t0['head'][1] >= t0['hand'][1] + 0.3 and t0['head'][2] <= -0.5
    ok_drop = d0['head'][1] <= 1.10 and d0['head'][2] <= -0.70 and d0['head'][1] < d0['hand'][1] - 0.05
    ok_rise = m0['head'][1] > d0['head'][1] + 0.15 and m0['head'][2] > d0['head'][2] + 0.05
    ok_hit = h0['n'][2] >= 0.85 and h0['ex'] >= -0.3 and h0['head'][1] >= 1.95 and h0['head'][2] >= 0.75
    ok_follow = f0['n'][1] <= -0.6 and f0['head'][0] >= 0.5 and f0['head'][1] <= 1.05 and f1['head'][0] >= 0.5 and f1['head'][1] <= 0.75 and f1['ex'] <= -0.9
    check('C1 스매시 ① ㄴ자 트로피(p0.30): 팔꿈치 굽힘 %.2frad(≤-1.3 ≈90°) · 전완 위로(손 y %.2f > 팔꿈치 %.2f+0.15) · 라켓 수직(헤드 y %.2f ≥ 손+0.3) · 뒤(z %.2f ≤-0.5)' % (t0['ex'], t0['hand'][1], t0['el'][1], t0['head'][1], t0['head'][2]), ok_trophy, t0)
    check('C2 스매시 ② 등 뒤 드롭(p0.38): 헤드 y %.2f(≤1.10 · 손 %.2f 아래로) · 등 뒤 z %.2f(≤-0.70) → ③ 팔꿈치 먼저 올라 헤드가 앞으로(p0.44 y %.2f · z %.2f)' % (
          d0['head'][1], d0['hand'][1], d0['head'][2], m0['head'][1], m0['head'][2]), ok_drop and ok_rise, {'drop': d0, 'rise': m0})
    check('C3 스매시 ③ 회내 임팩트(p0.60): 라켓 면 법선 (%.2f, %.2f, %.2f) 앞(+z≥0.85) · 팔 폄 ex %.2f(≥-0.3) · 최고 타점 y %.2f(≥1.95) · 앞 z %.2f · roll D %.2f→H %.2f' % (
          h0['n'][0], h0['n'][1], h0['n'][2], h0['ex'], h0['head'][1], h0['head'][2], d0['roll'], h0['roll']), ok_hit, h0)
    check('C4 스매시 ④ 대각선 팔로우스루(p0.70·0.80): 면 법선 아래(%.2f ≤-0.6) · 헤드 왼쪽 아래(x %.2f · y %.2f) → 복귀(x %.2f · y %.2f · ex %.2f)' % (
          f0['n'][1], f0['head'][0], f0['head'][1], f1['head'][0], f1['head'][1], f1['ex']), ok_follow, {'p70': f0, 'p80': f1})

    # 스매시 시퀀스 4프레임 시트 (3인칭 · 3/4 측면)
    frames = [0.30, 0.38, 0.60, 0.72]
    VIEWS = {
        'back': "S.camAt(P.x - 0.35, 1.75, P.z - 2.9, P.x, 1.30, P.z + 0.2, 50);",
        'q34': "S.camAt(P.x - 2.1, 1.55, P.z + 2.0, P.x, 1.35, P.z + 0.05, 46);",
    }
    try:
        from PIL import Image, ImageDraw, ImageFont
        try:
            FNT = ImageFont.truetype('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', 14)
        except Exception:
            FNT = ImageFont.load_default()
        cell = (292, 420)
        sheet = Image.new('RGB', (cell[0] * len(frames), cell[1] * 2), (246, 248, 249))
        dr = ImageDraw.Draw(sheet)
        for ri, (vn, js) in enumerate(VIEWS.items()):
            for ci, pv in enumerate(frames):
                pg.evaluate("(pv) => { const S = window.__SR; S.poseLab({ ready: 0, crouch: 0.2, swing: { type: 'smash', p: pv }, scHold: pv * 0.5 }, 30); }", pv)
                pg.evaluate("() => { const S = window.__SR; const P = S.state().p; %s }" % js)
                pg.evaluate("() => window.__SR.render()")
                f = '/workspace/work/scratch57/v12857-sm-%s-%d.png' % (vn, int(pv * 100))
                shot(pg, f)
                im = Image.open(f).convert('RGB').resize(cell, Image.LANCZOS)
                sheet.paste(im, (ci * cell[0], ri * cell[1]))
                lab = ('%s  p=%.2f' % ('3인칭' if vn == 'back' else '3/4 측면', pv))
                dr.rectangle([ci * cell[0], ri * cell[1], ci * cell[0] + 150, ri * cell[1] + 22], fill=(12, 30, 22))
                dr.text((ci * cell[0] + 5, ri * cell[1] + 2), lab, fill=(220, 255, 160), font=FNT)
        sheet.save(OUT + '/v12857-smash-sequence.png')
        seq_ok = os.path.getsize(OUT + '/v12857-smash-sequence.png') > 30000
    except Exception as ex:
        seq_ok = False
        print('seq err', ex)
    check('C5 스매시 4프레임 시트(v12857-smash-sequence.png): 3인칭·3/4 측면 × [ㄴ자 0.30 · 등 뒤 드롭 0.38 · 회내 임팩트 0.60 · 팔로우스루 0.72]', seq_ok)

    # ================= D. 사이드 수비 =================
    # 스매시 스윙 잔여 상태(발 목표)를 지우고 새 경기 기준 자세로 측정
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.2); S.setTrophy(120); S.start({ view: '3p' }); S.step(0.5); document.getElementById('menu').classList.add('hidden'); document.getElementById('app').classList.remove('menu-on'); document.getElementById('scene').style.visibility = 'visible'; }")
    sd = pg.evaluate("""() => { const S = window.__SR; const out = {};
      for (const d of [1, -1]) {
        const h = S.poseLab({ ready: 1, crouch: 0.2, defend: 1, sideDef: 1, sideDefDir: d }, 150);
        const b = S.body(); const R = b.root; R.updateMatrixWorld(true);
        const my = (m, x, y, z) => m[1] * x + m[5] * y + m[9] * z + m[13];
        // 밑창 최저점(y): 신발 메시 지오메트리 경계 상자 꼭짓점을 월드 행렬로 변환한 최저 높이(THREE 전역 없이)
        const feet = [b.legL.ankle, b.legR.ankle].map((a) => { let mn = 9; a.traverse((m) => { if (!m.isMesh || !m.geometry) return; m.updateWorldMatrix(true, false); if (!m.geometry.boundingBox) m.geometry.computeBoundingBox(); const bb = m.geometry.boundingBox; const M = m.matrixWorld.elements; for (const cx of [bb.min.x, bb.max.x]) for (const cz of [bb.min.z, bb.max.z]) { mn = Math.min(mn, my(M, cx, bb.min.y, cz)); } }); return +mn.toFixed(3); });
        const g = b.racketPivot.children[0]; g.updateWorldMatrix(true, false); const e = g.matrixWorld.elements; const nn = [e[8], e[9], e[10]]; const ln = Math.hypot(nn[0], nn[1], nn[2]); const n = nn.map((v) => +(v / ln).toFixed(2));
        const heel = [b.heelL, b.heelR].map((v) => +(v == null ? 0 : v).toFixed(2));
        out[d] = { kneeL: h.kneeL, kneeR: h.kneeR, hipY: h.hipY, hipX: +b.hips.position.x.toFixed(3), torsoY: h.torsoY, pelvisY: h.pelvis, torsoZ: +(b.torso.rotation.z || 0).toFixed(2), torsoX: +(b.torso.rotation.x || 0).toFixed(2),
          ank: [h.ankle[0], h.ankle[1]], sole: feet, heel: heel, rh: h.racketHead, hd: h.hand[0], sh: h.shoulder[0], n: n,
          armX: h.armL.sx, armZ: h.armL.sz, armWr: h.armL.wr, armRoll: +b.armL.hand.rotation.z.toFixed(2) };
      }
      return out; }""")
    fe, be = sd['1'], sd['-1']

    def leadk(x):
        return x['kneeL'] if x['kneeL'] > x['kneeR'] else x['kneeR']

    def trailk(x):
        return x['kneeR'] if x['kneeL'] > x['kneeR'] else x['kneeL']

    ok_lead = 1.40 <= leadk(fe) <= 1.66 and 1.40 <= leadk(be) <= 1.66 and trailk(fe) <= 0.5 and trailk(be) <= 0.5
    check('D1 사이드 수비 무릎: 리드 포핸드 %.2frad(%.0f°) · 백핸드 %.2frad(%.0f°) (80~95°=1.40~1.66) · 뒷다리 %.2f/%.2f(≤0.5)' % (
          leadk(fe), leadk(fe) * 57.3, leadk(be), leadk(be) * 57.3, trailk(fe), trailk(be)), ok_lead, {'fore': [fe['kneeL'], fe['kneeR']], 'back': [be['kneeL'], be['kneeR']]})
    ok_sym = abs(leadk(fe) - leadk(be)) <= 0.18 and abs(fe['hipY'] - be['hipY']) <= 0.08 and abs(fe['hipX'] + be['hipX']) <= 0.08
    ok_sym = ok_sym and abs(abs(fe['ank'][0][0]) - abs(be['ank'][1][0])) <= 0.05
    check('D2 좌우 대칭: 리드 무릎 차 %.2f(≤0.18) · 골반 높이 %.3f/%.3f(차 ≤0.08) · 골반 x %.3f/%.3f · 리드 발 |x| %.3f/%.3f' % (
          abs(leadk(fe) - leadk(be)), fe['hipY'], be['hipY'], fe['hipX'], be['hipX'], abs(fe['ank'][0][0]), abs(be['ank'][1][0])), ok_sym)
    ok_ground = min(fe['sole']) >= -0.012 and min(be['sole']) >= -0.012 and max(fe['heel']) >= 0.2 and max(be['heel']) >= 0.2
    check('D3 접지·관통 0: 밑창 최저 y 포핸드 %s · 백핸드 %s (≥-0.012) · 뒷발 뒤꿈치 들림 %.2f/%.2f(≥0.2)' % (fe['sole'], be['sole'], max(fe['heel']), max(be['heel'])), ok_ground)
    open_f = abs(fe['torsoY'] + fe['pelvisY'])
    open_b = abs(be['torsoY'] + be['pelvisY'])
    ok_open = 0.31 <= open_f <= 0.49 and 0.31 <= open_b <= 0.49 and fe['torsoZ'] >= 0.2 and be['torsoZ'] <= -0.2 and fe['torsoX'] <= 0.6
    check('D4 몸통 열기·기울기: 골반+몸통 회전 포핸드 %.2frad(%.0f°) · 백핸드 %.2frad(%.0f°) (18~28°=0.31~0.49) · 옆 기울기 %.2f/%.2f · 숙임 %.2f' % (
          open_f, open_f * 57.3, open_b, open_b * 57.3, fe['torsoZ'], be['torsoZ'], fe['torsoX']), ok_open)
    rxf, rxb = abs(fe['rh'][0]), abs(be['rh'][0])
    ok_reach = rxf >= 1.0 and rxb >= 1.0 and max(rxf, rxb) / max(0.01, min(rxf, rxb)) <= 1.32
    ok_face = fe['n'][2] >= 0.4 and be['n'][2] >= 0.4 and fe['n'][1] >= 0.15 and be['n'][1] >= 0.15
    check('D5 라켓 도달·면: 헤드|x| 포핸드 %.2f / 백핸드 %.2f (둘 다 ≥1.0 · 대칭 비 %.2f ≤1.32) · 면 법선 포핸드 (%s) · 백핸드 (%s) 앞·위(z≥0.4 · y≥0.15)' % (
          rxf, rxb, max(rxf, rxb) / max(0.01, min(rxf, rxb)), ', '.join(map(str, fe['n'])), ', '.join(map(str, be['n']))), ok_reach and ok_face, {'fe': [fe['rh'], fe['n']], 'be': [be['rh'], be['n']]})
    # 비교 캡처 시트: 포핸드 | 백핸드 (3인칭 뒤 + 3/4)
    try:
        from PIL import Image, ImageDraw, ImageFont
        try:
            FNT2 = ImageFont.truetype('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', 15)
        except Exception:
            FNT2 = ImageFont.load_default()
        cell = (360, 390)
        sheet = Image.new('RGB', (cell[0] * 2, cell[1] * 2), (246, 248, 249))
        dr = ImageDraw.Draw(sheet)
        V2 = [('3인칭 뒤', "S.camAt(P.x - 0.35, 1.75, P.z - 2.9, P.x, 1.30, P.z + 0.2, 50);"),
              ('3/4 측면', "S.camAt(P.x - 2.1, 1.55, P.z + 2.0, P.x, 1.25, P.z + 0.05, 46);")]
        for ri, (vn, js) in enumerate(V2):
            for ci, d in enumerate([1, -1]):
                pg.evaluate("(d) => { const S = window.__SR; S.poseLab({ ready: 1, crouch: 0.2, defend: 1, sideDef: 1, sideDefDir: d }, 150); }", d)
                pg.evaluate("() => { const S = window.__SR; const P = S.state().p; %s }" % js)
                pg.evaluate("() => window.__SR.render()")
                f = '/workspace/work/scratch57/v12857-sd-%s-%s.png' % ('f' if ri == 0 else 'q', 'L' if d > 0 else 'R')
                shot(pg, f)
                sheet.paste(Image.open(f).convert('RGB').resize(cell, Image.LANCZOS), (ci * cell[0], ri * cell[1]))
                dr.rectangle([ci * cell[0], ri * cell[1], ci * cell[0] + 168, ri * cell[1] + 24], fill=(12, 30, 22))
                dr.text((ci * cell[0] + 5, ri * cell[1] + 2), '%s · %s' % (vn, '포핸드' if d > 0 else '백핸드'), fill=(220, 255, 160), font=FNT2)
        sheet.save(OUT + '/v12857-side-defense-compare.png')
        sd_ok = os.path.getsize(OUT + '/v12857-side-defense-compare.png') > 30000
    except Exception as ex:
        sd_ok = False
        print('sd err', ex)
    check('D6 사이드 수비 비교 시트(v12857-side-defense-compare.png): 포핸드|백핸드 × 3인칭 뒤·3/4 측면', sd_ok)

    # ================= E. 여자 캐릭터 =================
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.3); }")
    pg.wait_for_timeout(200)
    pg.evaluate("() => { document.getElementById('bag-tab').click(); }")
    pg.wait_for_timeout(300)
    shot(pg, OUT + '/v12857-bag-gender-390.png')
    tg = pg.evaluate("""() => { const S = window.__SR; const btns = Array.from(document.querySelectorAll('[data-gender]'));
      const before = S.body().gender; const f = btns.find((x) => x.dataset.gender === 'female'); if (!f) return { nobtn: true };
      f.click(); S.step(0.4); const b = S.body();
      let sv = null; try { sv = JSON.parse(localStorage.getItem('courtsmash.save.v1')).playerGender; } catch (e) {}
      const act = document.querySelector('.gt-btn.active');
      return { btns: btns.length, before: before, gender: b.gender, save: sv, active: act ? act.textContent : '',
        kit: { shirt: b.kitColors.shirt.toString(16), accent: b.kitColors.accent.toString(16), hair: b.kitColors.hair.toString(16) },
        mat: { shirt: b.shirtMat.color.getHexString(), accent: b.accentMat.color.getHexString(), hair: b.hairMat.color.getHexString(), shorts: b.shortsMat.color.getHexString() },
        vis: { hairG: b.hairG.visible, hairF: b.hairF.visible, pony: b.pony.visible, skirt: b.skirt.visible, skirtHem: b.skirtHem.visible },
        spec: (b.faceTx.canvas || b.faceTx.image || {}).__faceSpec, jtex: [b.jerseyTx.tex.image.width, b.jerseyTx.tex.image.height],
        cuffAccent: b.accentMat.color.getHexString() }; }""")
    ok_toggle = (tg.get('btns') == 2 and tg.get('before') == 'male' and tg.get('gender') == 'female' and tg.get('save') == 'female'
                 and '여' in (tg.get('active') or '') and tg['kit']['shirt'] == '16264c' and tg['kit']['accent'] == '1fd1b8' and tg['kit']['hair'] == '2c1b12'
                 and tg['vis'] == {'hairG': False, 'hairF': True, 'pony': True, 'skirt': True, 'skirtHem': True}
                 and tg['spec'].get('female') is True and tg['jtex'] == [1024, 1024])
    check('E1 가방 남/여 토글: 버튼 2개 · male→female · 저장 playerGender=%s · 활성 "%s" · 키트 #%s/#%s/#%s · 포니테일·스커트 켜짐·남자 헤어 꺼짐 · 얼굴 spec female=%s · 유니폼 %s' % (
          tg.get('save'), tg.get('active'), tg['kit']['shirt'], tg['kit']['accent'], tg['kit']['hair'], tg['spec'].get('female'), tg['jtex']), ok_toggle, tg)
    # 근접 캡처 (여자)
    pg.evaluate("""() => { const S = window.__SR; document.getElementById('menu').classList.add('hidden'); document.getElementById('app').classList.remove('menu-on');
      document.getElementById('hud').style.opacity = '0'; S.toMenu(); S.step(0.2); document.getElementById('menu').classList.add('hidden'); document.getElementById('app').classList.remove('menu-on');
      S.heroCloseup({ d: 1.05, side: -0.30, h: 1.53, ty: 1.48, front: true }); }""")
    pg.wait_for_timeout(160)
    shot(pg, OUT + '/v12857-female-closeup-390.png')
    fc = pg.evaluate("() => ({ info: window.__SR.info(), sceneVis: getComputedStyle(document.getElementById('scene')).visibility })")
    try:
        from PIL import Image
        im = Image.open(OUT + '/v12857-female-closeup-390.png').convert('RGB')
        W2, H2 = im.size
        px = list(im.crop((int(W2 * 0.24), int(H2 * 0.52), int(W2 * 0.76), int(H2 * 0.86))).getdata())
        navy = [c for c in px if c[2] > c[0] + 25 and c[2] > c[1] + 8 and c[2] < 150 and c[0] < 90]
        mint = [c for c in px if c[1] > 150 and c[2] > 140 and c[0] < 150 and c[1] > c[0] + 45]
        hpx = list(im.crop((int(W2 * 0.2), int(H2 * 0.26), int(W2 * 0.8), int(H2 * 0.42))).getdata())
        brown = [c for c in hpx if 45 <= c[0] <= 120 and c[0] >= c[1] and c[1] < 85 and c[2] < 70]
        check('E2 여자 근접 캡처(v12857-female-closeup-390.png): 드로우콜 %d(≤360) · 딥 네이비 상의 %d픽셀(≥1500) · 민트 포인트 %d(≥300) · 다크 브라운 포니테일 %d(≥800)' % (
              fc['info']['calls'], len(navy), len(mint), len(brown)),
              fc['sceneVis'] == 'visible' and 0 < fc['info']['calls'] <= 360 and len(navy) >= 1500 and len(mint) >= 300 and len(brown) >= 800,
              {'calls': fc['info']['calls'], 'navy': len(navy), 'mint': len(mint), 'brown': len(brown)})
    except Exception as ex:
        check('E2 여자 근접 캡처 픽셀 실측', False, str(ex))
    # 인게임 3인칭 (여자)
    pg.evaluate("""() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.5); S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show'); S.serve('long'); S.step(0.26); }""")
    pg.wait_for_timeout(120)
    fi = pg.evaluate("""() => { const S = window.__SR; const b = S.body(); return { phase: S.G.phase, info: S.info(), gender: b.gender, kit: b.shirtMat.color.getHexString(), skirt: b.skirt.visible, pony: b.pony.visible, ai: S.G.aiGender || null, opp: S.opp().athlete ? { g: S.opp().athlete.gender, shirt: S.opp().athlete.shirtMat.color.getHexString() } : null }; }""")
    shot(pg, OUT + '/v12857-female-ingame-390.png')
    check('E3 여자 인게임 3인칭(v12857-female-ingame-390.png): phase %s · 드로우콜 %d(≤360) · 성별 %s · 셔츠 #%s · 스커트/포니테일 %s/%s' % (
          fi['phase'], fi['info']['calls'], fi['gender'], fi['kit'], fi['skirt'], fi['pony']),
          fi['phase'] in ('serve', 'rally') and 0 < fi['info']['calls'] <= 360 and fi['gender'] == 'female' and fi['kit'] == '16264c' and fi['skirt'] and fi['pony'], fi)
    # AI 남/여 섞임 (연속 두 경기) + AI 여자는 스타일 키트 색 유지
    ai = pg.evaluate("""() => { const S = window.__SR; const out = [];
      for (let i = 0; i < 4; i++) { S.toMenu(); S.step(0.15); S.setTrophy(120); S.start({ view: '3p' }); S.step(0.2);
        const a = S.opp().athlete; out.push({ i: i, g: S.G.aiGender, ag: a.gender, shirt: a.shirtMat.color.getHexString(), pony: a.pony.visible, hairF: a.hairF.visible, hairG: a.hairG.visible }); }
      return out; }""")
    gs = [x['g'] for x in ai]
    kit_ok = all(x['shirt'] == 'd92d3a' for x in ai)   # 공격형 키트 빨강 유지
    vis_ok = all((x['ag'] == 'female') == (x['pony'] and x['hairF'] and not x['hairG']) for x in ai)
    check('E4 AI 상대 남/여 혼합(4연속 시작): 성별 %s · 여자 AI도 공격형 키트 빨강 #%s 유지 · 여자면 포니테일/스커트만 전환' % (gs, ai[0]['shirt']),
          gs.count('male') == 2 and gs.count('female') == 2 and kit_ok and vis_ok, ai)
    # 새로고침 후 저장 유지
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.save.playerGender = 'female'; try { localStorage.setItem('courtsmash.save.v1', JSON.stringify(S.save)); } catch (e) {} }")
    pg.reload(wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=9000)
    except Exception:
        pass
    pg.wait_for_timeout(500)
    pr = pg.evaluate("""() => { const S = window.__SR; const b = S.body(); return { g: b.gender, shirt: b.shirtMat.color.getHexString(), pony: b.pony.visible, skirt: b.skirt.visible, hairG: b.hairG.visible }; }""")
    check('E5 새로고침 후 저장 유지: playerGender female → 부팅 시 여자(%s) · 셔츠 #%s · 포니테일 %s · 스커트 %s · 남자 헤어 %s' % (
          pr['g'], pr['shirt'], pr['pony'], pr['skirt'], pr['hairG']),
          pr['g'] == 'female' and pr['shirt'] == '16264c' and pr['pony'] and pr['skirt'] and not pr['hairG'], pr)
    # 남자로 되돌리기 (D조 트로피 120 기준 급수 키트 확인)
    pg.evaluate("() => { const S = window.__SR; S.setTrophy(120); S.ui.game.setGender('male'); S.step(0.3); }")
    mb = pg.evaluate("() => { const S = window.__SR; const b = S.body(); return { g: b.gender, shirt: b.shirtMat.color.getHexString(), hair: b.hairMat.color.getHexString(), pony: b.pony.visible, skirt: b.skirt.visible, hairG: b.hairG.visible, spec: (b.faceTx.canvas || {}).__faceSpec }; }")
    check('E6 남자 복귀: 성별 %s · 급수 셔츠 #%s(D조 스카이블루) · 헤어 #%s · 포니테일/스커트 숨김 %s/%s · 얼굴 female=%s' % (
          mb['g'], mb['shirt'], mb['hair'], mb['pony'], mb['skirt'], mb['spec'].get('female')),
          mb['g'] == 'male' and mb['shirt'] == '18a4f0' and mb['hair'] == '24262b' and not mb['pony'] and not mb['skirt'] and mb['hairG'] is True and mb['spec'].get('female') is False, mb)

    # ================= F. 스킨 임팩트 =================
    imp = {}
    for eff in ('goldbolt', 'prism', 'riptide', 'void', 'wind', 'celestial'):
        r = pg.evaluate("""(eff) => { const S = window.__SR, G = S.G;
          S.toMenu(); S.step(0.2); S.save.racket.effect = eff; S.applyRacket();
          S.setTrophy(120); S.start({ view: '3p' }); S.step(0.3);
          S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show');
          const base = S.info().calls;
          S.setupRally({ x: 0.10, y: 1.90, z: -4.40, vx: 0, vy: -1.6, vz: -1.2, px: 0.10, pz: -4.20, from: 'ai' });
          S.gesture('down', 0.92, {});
          for (let i = 0; i < 80 && !(G.matchStats.hits >= 1); i++) S.step(1 / 120);
          const a = S.impact(); const f = S.fxInfo(); const callsHit = S.info().calls;
          S.step(0.09); const b = S.impact();
          return { hit: G.matchStats.hits, base: base, callsHit: callsHit, atHit: a, after: b, fx: f }; }""", eff)
        imp[eff] = r
        print('   impact', eff, 'base', r['base'], 'hit', r['callsHit'], 'tier', r['atHit']['tier'], 'ring3', r['atHit']['ring3Color'], 'core', r['atHit']['core'], 'glow', r['atHit']['glowColor'], 'sparks', r['atHit']['sparks'], flush=True)
        if eff == 'goldbolt':
            pg.evaluate("() => { const S = window.__SR; S.step(0.0); }")
            shot(pg, OUT + '/v12857-impact-390.png')
    ok_imp = True
    bad = []
    for eff, r in imp.items():
        a = r['atHit']
        need = (r['hit'] >= 1 and a['ring'] and a['ring2'] and a['ring3'] and a['core'] and a['glow'] and a['sparks'] >= 10 and a['trail3'] >= 1)
        if not need:
            ok_imp = False
            bad.append(eff)
    check('F1 스매시 임팩트 트리거(6종 스킨): 3겹 충격파(ring·ring2·ring3) + 코어 섬광 + 오라 잔광 + 방사 스파크(≥10) + 3인칭 스윙 리본(trail3≥1) — 실패 %s' % (bad or '없음'), ok_imp, {k: {kk: v['atHit'][kk] for kk in ('ring', 'ring2', 'ring3', 'core', 'glow', 'sparks', 'trail3', 'tier', 'sig')} for k, v in imp.items()})
    cols = {k: (v['atHit']['glowColor'], v['atHit']['ring3Color'], v['atHit']['tier']) for k, v in imp.items()}
    glow_set = set(v['atHit']['glowColor'] for v in imp.values())
    check('F2 스킨 고유 색감: 오라 잔광 색 %s (6종 중 %d종 서로 다름 · 골드/골드프리즘/시안/바이올렛/에메랄드/별빛) · 등급 %s' % (
          {k: v[0] for k, v in cols.items()}, len(glow_set), {k: v[2] for k, v in cols.items()}),
          imp['goldbolt']['atHit']['glowColor'] == '#ffd84a' and imp['prism']['atHit']['glowColor'] == '#ffe07a' and imp['riptide']['atHit']['glowColor'] == '#5ff0e6'
          and imp['void']['atHit']['glowColor'] == '#8f6bff' and imp['wind']['atHit']['glowColor'] == '#45e0b0' and imp['celestial']['atHit']['glowColor'] == '#a9c9ff'
          and len(glow_set) == 6 and imp['prism']['atHit']['tier'] == 'l' and imp['goldbolt']['atHit']['tier'] == 'e'
          and imp['prism']['atHit']['sparks'] > imp['riptide']['atHit']['sparks'], cols)
    base_calls = [v['base'] for v in imp.values()]
    hit_calls = [v['callsHit'] for v in imp.values()]
    ok_calls = max(base_calls) <= 360 and max(hit_calls) <= 360
    check('F3 드로우콜: 기본 3인칭 %d~%d(≤360) · 스매시 임팩트 순간 %d~%d(≤360) — 스파크·파편·번개를 InstancedMesh/단일 버퍼로 합침' % (
          min(base_calls), max(base_calls), min(hit_calls), max(hit_calls)), ok_calls, {'hit': hit_calls, 'base': base_calls})
    try:
        from PIL import Image
        iw = Image.open(OUT + '/v12857-impact-390.png').convert('RGB')
        ipx = list(iw.crop((0, 200, 390, 560)).getdata())
        bright = [c for c in ipx if c[0] > 215 and c[1] > 195 and c[2] > 130]
        check('F4 임팩트 캡처(v12857-impact-390.png): 밝은 골드·화이트 섬광 %d픽셀(≥1500) · 390×844' % len(bright),
              iw.size == (390, 844) and len(bright) >= 1500 and imp['goldbolt']['after']['glow'] is True)
    except Exception as ex:
        check('F4 임팩트 캡처 픽셀 실측', False, str(ex))

    # ================= G. 320×568 인게임 =================
    pg32 = pg2
    pg32.evaluate("""() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.5); S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show'); S.serve('long'); S.step(0.26); }""")
    pg32.wait_for_timeout(100)
    shot(pg32, OUT + '/v12857-ingame-320.png')
    i32 = pg32.evaluate("""() => { const S = window.__SR; const tn = document.querySelector('.tch-name');
      const over = []; document.querySelectorAll('#hud *').forEach((e) => { const r = e.getBoundingClientRect(); if (r.width > 0 && (r.right > innerWidth + 1 || r.left < -1)) over.push((e.id || e.className || e.tagName) + ''); });
      const d = document.documentElement;
      return { phase: S.G.phase, calls: S.info().calls, sw: d.scrollWidth, cw: d.clientWidth, over: over.slice(0, 6),
        tch: tn ? { t: tn.textContent, sw: tn.scrollWidth, cw: tn.clientWidth, ell: getComputedStyle(tn).textOverflow } : null }; }""")
    check('G1 320×568 인게임: phase %s · 드로우콜 %d(≤360) · 가로 넘침 0(%d/%d · %s) · 전술 배지 "%s" 잘림 %s(%d/%d)' % (
          i32['phase'], i32['calls'], i32['sw'], i32['cw'], i32['over'] or '-', (i32['tch'] or {}).get('t', ''),
          (i32['tch'] and i32['tch']['sw'] > i32['tch']['cw'] + 1), (i32['tch'] or {}).get('sw', 0), (i32['tch'] or {}).get('cw', 0)),
          i32['phase'] in ('serve', 'rally') and i32['calls'] <= 360 and i32['sw'] <= i32['cw'] + 1 and len(i32['over']) == 0
          and (i32['tch'] is None or i32['tch']['sw'] <= i32['tch']['cw'] + 1), i32)
    # 320 로비 스와이프 구질 텍스트(설정) 도 이미 B4 확인. 320 가방/상자 시트 캡처
    for nm2, act in (('keychest', "document.getElementById('chest-tab').click();"), ('bag', "document.getElementById('bag-tab').click();")):
        pg32.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.2); document.querySelectorAll('.overlay').forEach((o) => { if (o.id !== 'app' && o.id !== 'boot') o.classList.add('hidden'); }); }")
        pg32.wait_for_timeout(150)
        pg32.evaluate("() => { %s }" % act)
        pg32.wait_for_timeout(320)
        shot(pg32, OUT + '/v12857-%s-320.png' % nm2)
        pg32.evaluate("() => { document.querySelectorAll('.overlay').forEach((o) => { if (o.id !== 'app' && o.id !== 'boot') o.classList.add('hidden'); }); }")
    # v1.28.66 — 가방 6등급 필터 바(.bag-filters)는 가로 스크롤 컨테이너(안쪽 탭은 스크롤로 보임) — 넘침 검사에서 제외
    chk = pg32.evaluate("""() => { const out = []; document.querySelectorAll('#keychest *, #bag-body *').forEach((e) => { if (e.children.length) return; if (e.closest('.bag-filters')) return; const t = (e.textContent || '').trim(); if (!t) return; const r = e.getBoundingClientRect(); if (r.width > 0 && (r.right > innerWidth + 1 || r.left < -1)) out.push(t.slice(0, 14)); const c = getComputedStyle(e); if (/hidden|clip/.test(c.overflow) && (e.scrollWidth > e.clientWidth + 1)) out.push('CLIP:' + t.slice(0, 14)); }); return out.slice(0, 8); }""")
    check('G2 320 열쇠·상자/가방: 텍스트 가로 넘침·잘림 0 (%s)' % (chk or '없음'), len(chk) == 0, chk)

    # ================= H. 오류·한글 =================
    allerr = errs + errs2
    check('H1 콘솔 오류·페이지 예외 0 (390·320·가방 토글·새로고침·임팩트 6종 전 흐름)', len(allerr) == 0, {'errs': allerr[:5]})
    hg = pg.evaluate("""() => { const t = document.body.innerText || ''; let bad = 0; for (const ch of t) if (ch === '\\ufffd' || ch === '\\u25a1') bad++; return { len: t.length, bad: bad, hangul: (t.match(/[가-힣]/g) || []).length }; }""")
    check('H2 한글 깨짐 0: 대체문자·□ %d개 · 한글 %d자' % (hg['bad'], hg['hangul']), hg['bad'] == 0 and hg['hangul'] > 20, hg)

    br.close()

print('\n==== RESULT: %s (%d/%d) ====' % ('PASS' if not fails else 'FAIL', len(res) - len(fails), len(res)))
for f in fails:
    print('  FAIL:', f)
try:
    with open(OUT + '/verify-v12857.json' if not args.live else OUT + '/verify-v12857-live.json', 'w') as fp:
        json.dump({'ver': VER, 'live': bool(args.live), 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'res': res}, fp, ensure_ascii=False)
except Exception:
    pass
sys.exit(1 if fails else 0)
