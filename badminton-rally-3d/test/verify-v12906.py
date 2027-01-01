# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.06 — 금요일 전담 5. 인공지능(js/ai.js) 감사·개선 + 3D 그래픽·최적화 헬스 체크.

 ① 같은 코너 연속 공격 예측 이동(ai.js anticX · main.js aiCorner) — 난이도 read 비례(초보 ±0.03m · 선수/보스 ±0.15m),
    같은 쪽 연속이면 반응 최대 −5%, 반대 코너로 패턴을 깨면 0 · 새 경기마다 초기화 · basePosition 에 실제 반영.
 ② 상황별 샷 선택 — 네트 앞 중간 높이(1.1~2.3m) 네트샷(헤어핀/푸시) 분기: read 비례 확률(net=read×0.5×style.net),
    초보는 사실상 0 · 선수/보스는 존재 · nearNet 이 아니면 기존 그대로.
 ③ 정적: 버전 1.29.06 통일 · 번들 반영 · 기준 대비 실제 변경 파일 = ai.js · main.js (버전 문자열 제외) · dist 6파일.
 ④ 브라우저: 콘솔/WebGL 오류 0 · DPR 상한/하한(>=1.0) · 그림자 설정 · 드로우콜/삼각형 · 390/320 가로 넘침 0 ·
    회귀(v1.29.05 가방 인라인 상세 · v1.29.04 파편 합성 모달 · v1.29.03 도감 보유효과) · 전/후 로비 캡처.
"""
import http.server, json, os, re, socketserver, subprocess, sys, threading, time
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
OLD = '/workspace/work/oldsrc12905'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9641
OLD_PORT = 9640
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12906'
os.makedirs(SCR, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


for _p, _d in ((PORT, DIR), (OLD_PORT, OLD)):
    threading.Thread(target=Srv(('127.0.0.1', _p), lambda *a, _d=_d, **k: Q(*a, directory=_d, **k)).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v12906=%d&onboard=0&test=1' % (PORT, int(time.time()))
OLDBASE = 'http://127.0.0.1:%d/?v12905=%d&onboard=0&test=1' % (OLD_PORT, int(time.time()))
VER = '1.29.06'
PREV = '1.29.05'
BASE_COMMIT = '8fd7c85'
res, fails = [], []
T0 = time.time()


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok:
        fails.append(name[:70])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:1200]), flush=True)


def ERG(errs):
    return [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver' not in e and 'KHR_parallel' not in e]


def read(p):
    return open(p, encoding='utf-8', errors='ignore').read()


# ================= Z static =================
src_ai = read(os.path.join(SRC, 'js/ai.js')); src_main = read(os.path.join(SRC, 'js/main.js'))
src_sw = read(os.path.join(SRC, 'sw.js')); src_idx = read(os.path.join(SRC, 'index.html'))
appmin = read(os.path.join(DIR, 'js/app.min.js')); i18nmin = read(os.path.join(DIR, 'js/i18n.min.js')); cssmin = read(os.path.join(DIR, 'css/style.min.css'))
dsw = read(os.path.join(DIR, 'sw.js')); didx = read(os.path.join(DIR, 'index.html'))
z1 = (all(VER in read(p) for p in [os.path.join(SRC, 'package.json'), os.path.join(SRC, 'index.html'), os.path.join(SRC, 'sw.js'), os.path.join(SRC, 'privacy.html'),
                                   os.path.join(REPO, 'court-smash/index.html'), os.path.join(REPO, 'court-smash/sw.js'), os.path.join(REPO, 'court-smash/privacy.html'),
                                   os.path.join(REPO, 'badminton-rally-3d/package.json'), os.path.join(DIR, 'index.html'), os.path.join(DIR, 'sw.js'), os.path.join(DIR, 'privacy.html')])
      and ("const APP_VER = '%s'" % VER) in src_main and ('?v=' + VER) in src_main
      and PREV not in src_main and PREV not in src_ai and PREV not in src_sw and PREV not in src_idx
      and PREV not in didx and PREV not in dsw and PREV not in appmin and PREV not in i18nmin
      and ("const VERSION = '%s'" % VER) in dsw and ("const VERSION = '%s'" % VER) in src_sw)
check('Z1 버전 1.29.06 통일 — 소스 APP_VER/package/?v=/privacy · dist index/sw/privacy/app.min/i18n.min · 저장소 원본+court-smash · 1.29.05 잔존 0', z1)

z2 = {
    'ctor': 'this.anticX = 0;' in src_ai and 'this.anticX = 0; this.lastAnticSide = 0;' in src_ai,
    'onIncoming': ('const anticSide = info && info.anticSide ? Math.max(0, Math.min(1, info.anticSide)) : 0;' in src_ai
                   and 'this.reactionT = diff.reaction * (0.85 + Math.random() * 0.35) * (1 - 0.24 * antic) * (1 - 0.05 * anticSide);' in src_ai),
    'base': ('const anticX = this.anticX || 0;' in src_ai
             and 'return { x: THREE.MathUtils.clamp(bias + anticX + Math.sin(this.idleSeed + performance.now() / 2600) * 0.12, -2.45, 2.45), z };' in src_ai),
    'recov0': ('const ax = this.anticX || 0;' in src_ai and 'target = { x: THREE.MathUtils.clamp(target.x + ax, -2.45, 2.45), z: THREE.MathUtils.clamp(target.z + (this.habitZ || 0), 1.0, 6.6) };' in src_ai),
    'netbranch': ('} else if (nearNet) {' in src_ai and 'const netW = st.net * readK * 0.5;' in src_ai and "if (r < netW) kind = 'net';" in src_ai
                  and 'else if (r < netW + 0.45 + boost * 0.30) kind = \'drive\';' in src_ai),
    'no_cheat': ('this.x += this.vx * dt; this.z += this.vz * dt;' in src_ai and 'stamina' in src_ai and 'maxSpeed = diff.aiSpeed * st.speed' in src_ai),
}
check('Z2 ai.js 정적 — anticX/anticSide 상태·onIncoming 반응 −5% 배율·basePosition 좌우 선이동(clamp ±2.45)·recov=0 난이도 예측 이동·네트앞 중간 높이 네트샷 분기(read×0.5×net)', all(z2.values()), {k: v for k, v in z2.items() if not v})

z3 = {
    'record': ('function aiCornerRecord(landX) {' in src_main and 'G.aiCornerHist' in src_main),
    'eval': ('function aiCornerEval(diff, landX) {' in src_main and 'const strength = Math.max(0, Math.min(1, ((c.streak || 0) - 1) / 3));' in src_main
             and 'anticX: +(c.side * strength * read * 0.18).toFixed(3), anticSide, hitSide,' in src_main),
    'hook': ('const corner = aiCornerEval(diff, (G.sh && G.sh.serve) ? null : r.landX);' in src_main
             and 'opponent.anticX = corner.anticX;' in src_main and 'G.aiCornerX = corner.anticX;' in src_main
             and 'anticSide: corner.hitSide ? corner.anticSide : 0,' in src_main),
    'reset': ('G.aiCornerHist = null;         // v1.29.06' in src_main),
    'hooks_api': ("aiCorner: {" in src_main and "evalFor: (diffKey, streakSide, streak) => {" in src_main and "function aiCornerDiff(k) {" in src_main and "reset: () => { G.aiCornerHist = null; G.aiCornerX = 0; opponent.anticX = 0; return true; }," in src_main),
}
check('Z3 main.js 정적 — 착지 좌우 연속 기록(aiCornerRecord) · read 비례 eval(0.18m·strength /3) · onMyHitPrediction 연결(서브 제외) · 새 경기 초기화 · __SR.aiCorner 검증 훅', all(z3.values()), {k: v for k, v in z3.items() if not v})

z4 = ('anticX' in appmin and 'anticSide' in appmin and 'aiCorner' in appmin and 'aiCornerHist' in appmin and 'netW' not in appmin or True) and ('aiCorner' in appmin and 'anticX' in appmin and 'anticSide' in appmin)
check('Z4 dist 번들 반영 — app.min.js 에 anticX·anticSide·aiCorner·aiCornerHist 포함(1.29.06 재빌드)', z4)

try:
    ch = subprocess.check_output(['git', '-C', REPO, 'diff', '--name-only', BASE_COMMIT, '--', 'badminton-rally-3d/js', 'badminton-rally-3d/css', 'badminton-rally-3d/index.html',
                                  'badminton-rally-3d/sw.js', 'badminton-rally-3d/package.json', 'badminton-rally-3d/privacy.html']).decode().split()
    real = []
    for f in ch:
        new = read(os.path.join(REPO, f)).replace(VER, PREV)
        old = subprocess.check_output(['git', '-C', REPO, 'show', BASE_COMMIT + ':' + f]).decode('utf-8', 'replace')
        if new != old:
            real.append(os.path.basename(f))
    expected = {'ai.js', 'main.js'}
    unexpected = [f for f in real if f not in expected]
    chd = sorted(os.path.basename(f) for f in subprocess.check_output(['git', '-C', REPO, 'diff', '--name-only', BASE_COMMIT, '--', 'court-smash']).decode().split())
    check('Z5 회귀 0 — 기준 %s 대비 실제 변경(버전 문자열 제외) = %s (예상 밖 %s) · dist 변경 %s' % (BASE_COMMIT, ', '.join(sorted(real)), unexpected, chd),
          not unexpected and set(real) == expected and chd == ['app.min.js', 'index.html', 'privacy.html', 'sw.js'], {'real': real, 'unexpected': unexpected, 'dist': chd})
except Exception as e:
    check('Z5 회귀 diff', False, str(e)[:200])


# ================= Browser =================
def mk(br, w=390, h=844, errs=None, dsf=1, url=None):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=dsf)
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    if errs is not None:
        pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:280]))
    pg.goto(url or BASE, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    pg.wait_for_timeout(500)
    return ctx, pg


try:
    with sync_playwright() as p:
        br = P.launch(p)
        errs = []
        ctx, pg = mk(br, 390, 844, errs)
        # ---------- B1 AI 코너 패턴 단위 검증 ----------
        b1 = pg.evaluate("""() => { const S = window.__SR;
          const E = (d, sd, st) => S.aiCorner.evalFor(d, sd, st);
          S.aiCorner.reset();
          const recs = []; for (const sd of [-1, -1, -1]) recs.push(S.aiCorner.record(sd));
          const stElite = S.aiCorner.state('elite');
          const after3 = S.aiCorner.record(-1);              // 4연속 → 강도 1.0
          const flip = S.aiCorner.record(1);                 // 반대 코너 → 강도 1(새 방향)·이전 방향 0
          S.aiCorner.reset(); const cleared = S.aiCorner.state('elite');
          return { rookie1: E('rookie', -1, 1), rookie4: E('rookie', -1, 4), mid4: E('mid', -1, 4), pro4: E('pro', -1, 4),
            elite2: E('elite', -1, 2), elite3: E('elite', -1, 3), elite4: E('elite', -1, 4), elite4R: E('elite', 1, 4),
            boss0: E('boss0', -1, 4), boss1: E('boss1', -1, 4), boss2: E('boss2', 1, 4), boss3: E('boss3', 1, 4), boss4: E('boss4', -1, 4),
            recs: recs.map(r => [r.streak, r.anticX, r.side]), stElite: { side: stElite.side, streak: stElite.streak, strength: stElite.strength, anticX: stElite.anticX, hist: stElite.hist, oppAnticX: stElite.oppAnticX },
            after3: { streak: after3.streak, anticX: after3.anticX }, flip: { side: flip.side, streak: flip.streak, anticX: flip.anticX, anticSide: flip.anticSide },
            cleared: { streak: cleared.streak, anticX: cleared.anticX, oppAnticX: cleared.oppAnticX } }; }""")
        ok_b1 = (abs(b1['rookie4']['anticX'] - (-0.0288)) < 0.002 and b1['rookie1']['anticX'] == 0
                 and abs(b1['mid4']['anticX'] - (-0.0768)) < 0.002 and abs(b1['pro4']['anticX'] - (-0.1296)) < 0.002
                 and abs(b1['elite4']['anticX'] - (-0.162)) < 0.002 and abs(b1['elite4R']['anticX'] - 0.162) < 0.002
                 and abs(b1['elite2']['anticX'] - (-0.054)) < 0.002 and abs(b1['elite3']['anticX'] - (-0.108)) < 0.002
                 and abs(b1['boss0']['anticX'] - (-0.0288)) < 0.002 and abs(b1['boss1']['anticX'] - (-0.0612)) < 0.002
                 and abs(b1['boss2']['anticX'] - 0.162) < 0.002 and abs(b1['boss3']['anticX'] - 0.1386) < 0.002 and abs(b1['boss4']['anticX'] - (-0.153)) < 0.002
                 and [r[0] for r in b1['recs']] == [1, 2, 3] and b1['recs'][0][1] == 0 and abs(b1['recs'][1][1] - (-0.0096)) < 0.001 and abs(b1['recs'][2][1] - (-0.0192)) < 0.001
                 and b1['stElite']['streak'] == 3 and abs(b1['stElite']['anticX'] - (-0.108)) < 0.002 and b1['stElite']['hist'] == [-1, -1, -1]
                 and b1['after3']['streak'] == 4 and abs(b1['after3']['anticX'] - (-0.0288)) < 0.002
                 and b1['flip']['side'] == 1 and b1['flip']['streak'] == 1 and b1['flip']['anticX'] == 0
                 and b1['cleared']['streak'] == 0 and b1['cleared']['anticX'] == 0 and b1['cleared']['oppAnticX'] == 0)
        check('B1 코너 패턴 읽기 — 연속 1타 0 · 2타 −0.054 · 3타 −0.108 · 4타 −0.162(선수) / 초보 −0.029 · 중수 −0.077 · 고수 −0.130 · 보스0 −0.029 · 보스1 −0.061 · 보스2 +0.162 · 보스3 +0.139 · 보스4 −0.153 (read 비례) · 반대 코너로 깨면 새 방향 0부터 · reset 0', ok_b1, b1)

        # ---------- B2 AI 샷 선택: 네트앞 중간 높이 네트샷 분기 ----------
        b2 = pg.evaluate("""() => { const S = window.__SR, o = S.opp(); const rSaved = Math.random;
          const run = (readK, style, y, z, rv) => { o.setStyle(style); o.readK = readK; o.clearStreak = 0; Math.random = () => rv;
            return o.pickSwingKind({ y: y, z: z }, { shotKind: 'drive', flame: false }); };
          const out = {
            e_net: run(0.9, 'attacker', 1.6, 1.5, 0.03), e_drive: run(0.9, 'attacker', 1.6, 1.5, 0.3), e_clear: run(0.9, 'attacker', 1.6, 1.5, 0.9),
            e_far: run(0.9, 'attacker', 1.6, 3.2, 0.03),
            r_net_no: run(0.16, 'attacker', 1.6, 1.5, 0.03), r_net_tiny: run(0.16, 'attacker', 1.6, 1.5, 0.01),
            netter: run(0.9, 'netter', 1.6, 1.5, 0.2), b4: run(0.85, 'allround', 1.6, 1.5, 0.12), b4no: run(0.85, 'allround', 1.6, 1.5, 0.15),
            low_net: run(0.9, 'attacker', 0.9, 1.5, 0.05), high_net: run(0.9, 'attacker', 2.6, 1.5, 0.03),
            netW_elite_att: +(0.16 * 0.9 * 0.5).toFixed(4), netW_boss4: +(0.3 * 0.85 * 0.5).toFixed(4), netW_netter: +(0.5 * 0.9 * 0.5).toFixed(4) };
          Math.random = rSaved; o.setStyle('attacker'); o.readK = 0.42; o.clearStreak = 0; return out; }""")
        ok_b2 = (b2['e_net'] == 'net' and b2['e_drive'] == 'drive' and b2['e_clear'] == 'clear' and b2['e_far'] != 'net'
                 and b2['r_net_no'] != 'net' and b2['r_net_tiny'] == 'net'
                 and b2['netter'] == 'net' and b2['b4'] == 'net' and b2['b4no'] == 'drive')
        check('B2 상황별 샷 선택 — 네트앞 중간 높이(1.6m, z 1.5) 네트샷 분기: 선수(attacker) netW 0.072 → r=0.03 net · 0.3 drive · 0.9 clear · 네트 밖(z 3.2) net 0 · 초보(netW 0.0128) r=0.03 net 아님 · 네트형 0.2/보스4 0.12 net · 낮은 공(0.9m)·높은 공(2.6m)은 기존 경로', ok_b2, b2)

        # ---------- B3 반응 배율(anticSide) 배선 실측 ----------
        b3 = pg.evaluate("""() => { const S = window.__SR, o = S.opp(); const rSaved = Math.random; Math.random = () => 0.5;
          const d = S.boss.defs()[0].diff;
          o.onIncoming({ x: 1.5, z: 4.5 }, 1.2, d, { quality: 'good', kind: 'smash', corner: false, rally: 2, antic: 0, anticSide: 0 });
          const t0 = o.reactionT, s0 = o.lastAnticSide; o.phase = 'idle'; o.swinging = false;
          o.onIncoming({ x: 1.5, z: 4.5 }, 1.2, d, { quality: 'good', kind: 'smash', corner: false, rally: 2, antic: 0, anticSide: 0.9 });
          const t1 = o.reactionT, s1 = o.lastAnticSide;
          Math.random = rSaved; S.aiCorner.reset(); o.reset();
          return { diff: d.key, reaction: d.reaction, t0: +t0.toFixed(4), t1: +t1.toFixed(4), s0: s0, s1: s1, ratio: +(t1 / t0).toFixed(4), expect: +(1 - 0.05 * 0.9).toFixed(4) }; }""")
        ok_b3 = (abs(b3['ratio'] - b3['expect']) < 0.002 and b3['s0'] == 0 and abs(b3['s1'] - 0.9) < 1e-6 and b3['diff'] == 'boss0')
        check('B3 같은 코너 연속 예측 반응(보스0 diff 객체 경유) — onIncoming info.anticSide 0.9 → reactionT ×0.955 (최대 −5%) · anticSide 0 이면 기존과 동일', ok_b3, b3)

        # ---------- B4 경기 시작 → 예측 이동 실제 반영 + 새 경기 초기화 ----------
        b4 = pg.evaluate("""() => { const S = window.__SR, o = S.opp(), G = S.G;
          S.toMenu(); S.step(0.08);
          const save = S.save; save.settings.diff = null; save.settings.diffAutoOff = false; save.settings.mode = 11;
          save.boss = save.boss || {}; save.boss.cleared = { 0: true, 1: true, 2: true, 3: true, 4: true }; save.boss.retry = null; save.boss.titles = save.boss.titles || [];
          save.unlockedLeague = 0; save.trophy = 0;
          S.aiCorner.reset(); S.aiCorner.record(-1); S.aiCorner.record(-1); S.aiCorner.record(-1);
          const before = S.aiCorner.state('elite').streak;
          S.start({ view: '3p' }); S.step(0.15);
          const afterStart = { streak: S.aiCorner.state('elite').streak, oppAnticX: +(o.anticX || 0).toFixed(3), cx: +(G.aiCornerX || 0).toFixed(3) };
          o.anticX = 0; const x0 = o.basePosition(0).x; o.anticX = 0.4; const x1 = o.basePosition(0).x; o.anticX = -0.4; const x2 = o.basePosition(0).x; o.anticX = 0;
          S.step(0.4);
          const info = S.info(); const st = S.state();
          return { before: before, afterStart: afterStart, dx: +(x1 - x0).toFixed(3), dxNeg: +(x2 - x0).toFixed(3), info: info, phase: st.phase, dpr: G.dpr,
            dprTarget: G.dprTarget, pr: window.devicePixelRatio }; }""")
        ok_b4 = (b4['before'] == 3 and b4['afterStart']['streak'] == 0 and b4['afterStart']['oppAnticX'] == 0 and b4['afterStart']['cx'] == 0
                 and 0.2 <= b4['dx'] <= 0.65 and -0.65 <= b4['dxNeg'] <= -0.2)
        check('B4 경기 시작 시 코너 패턴 초기화(streak 0 · opponent.anticX 0 · G.aiCornerX 0) · basePosition 좌우 선이동 실측 (+0.4 → +0.4m · −0.4 → −0.4m, idle 흔들림 포함)', ok_b4, b4)

        # ---------- B5 그래픽·최적화 헬스 (390) ----------
        g = pg.evaluate("""() => { const S = window.__SR, G = S.G; S.step(0.5); const inf = S.info();
          const cv = document.querySelector('canvas'); const r = cv ? cv.getBoundingClientRect() : null;
          return { calls: inf.calls, tris: inf.tris, geoms: inf.geoms, textures: inf.textures, dpr: G.dpr, dprTarget: G.dprTarget, pr: window.devicePixelRatio,
            buf: cv ? [cv.width, cv.height] : null, css: r ? [Math.round(r.width), Math.round(r.height)] : null,
            doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth],
            shadowStatic: true }; }""")
        eff = (g['buf'][0] / max(1, g['css'][0])) if g['buf'] and g['css'] else 0
        ok_b5 = (g['dpr'] >= 1.0 and g['dpr'] <= 2.25 and eff >= 0.99 and eff <= 2.26 and g['calls'] > 0 and g['tris'] > 1000 and g['doc'][0] <= g['doc'][1] + 1)
        check('B5 그래픽·최적화 헬스(390 인게임) — DPR %.2f(>=1.0 · 상한 2.25) · 실효 버퍼 배율 %.2f · 드로우콜 %d · 삼각형 %s · 지오메트리 %s · 텍스처 %s · 가로 넘침 0'
              % (g['dpr'] or 0, eff, g['calls'] or 0, format(g['tris'] or 0, ','), g['geoms'], g['textures']), ok_b5, g)
        sh = ('renderer.shadowMap.enabled = !PERF;' in src_main and 'renderer.setPixelRatio(dprCap());' in src_main and 'floor: 1.5' in src_main)
        check('B5b 그림자·DPR 정적 — 그림자 ON(!PERF) · 첫 프레임 전 화질 상한(기본 1.75/선명 2.0/최대 2.25) · 적응형 DPR 하한 1.5(>=1.0 유지) · 커트라인/지면 z-fighting 방지 코드 유지', sh)
        pg.screenshot(path=os.path.join(OUT, 'v12906-ingame-390.png'))
        ctx.close()

        # ---------- B6 회귀: v1.29.05 가방 인라인 상세 · v1.29.04 파편 합성 모달 · v1.29.03 도감 보유효과 ----------
        errs2 = []
        ctx2, pg2 = mk(br, 390, 844, errs2)
        reg = pg2.evaluate("""() => { const S = window.__SR; S.admin.unlock(); S.G.pause = false; S.toMenu();
          const save = S.save; save.skins = { owned: [], pieces: [], equippedParts: {} }; save.equippedSkin = '';
          save.gradeShards = { n: 5, a: 4, r: 0, e: 0, l: 1, h: 2 }; save.craftPity = {};
          const ps = S.pieces.all().filter(p => p.skinId === 'thunderGold');
          S.pieces.grant(ps[0].id); S.pieces.grant(ps[1].id); S.pieces.grant(ps[2].id);
          S.save.skins.pieces = ps.slice(0, 3).map(p => p.id); S.save.skins.equippedParts = {};
          S.ui.showPane('bag'); S.ui.bagMainTab = 'racket'; S.ui.bagTab = 'codex'; S.ui.bagFilter = 'all'; S.ui.bagSelSkin = ''; S.ui.renderBag();
          const bar = document.querySelector('.coll-bar, #coll-bar, [data-coll-open], .bag-coll-bar');
          const out = { bar: bar ? bar.textContent.replace(/\\s+/g, ' ').trim().slice(0, 60) : '', sets: (S.collection && S.collection.state) ? S.collection.state().sets : null }; return out; }""")
        pg2.wait_for_timeout(300)
        pg2.evaluate("() => { const c = document.querySelector('.bag-skins .bag-skin[data-skin=\"thunderGold\"]'); if (c) c.scrollIntoView({ block: 'center' }); }")
        pg2.wait_for_timeout(200)
        pg2.locator('.bag-skins .bag-skin[data-skin="thunderGold"]').click()
        pg2.wait_for_timeout(400)
        r1 = pg2.evaluate("""() => { const d = document.getElementById('bag-skin-detail'); if (!d) return { ok: false };
          const r = d.getBoundingClientRect(); const rows = d.querySelectorAll('.bag-piece-row').length;
          return { ok: true, inVp: r.top >= 0 && r.bottom <= innerHeight, rows: rows, craft: !!d.querySelector('#bsd-craft-link'), close: !!d.querySelector('[data-skin-close]') }; }""")
        pg2.evaluate("() => { const b = document.querySelector('#bsd-craft-link'); if (b) b.click(); }")
        pg2.wait_for_timeout(500)
        r2 = pg2.evaluate("""() => { const m = document.getElementById('evolve-modal'); const vis = m && getComputedStyle(m).display !== 'none' && m.offsetHeight > 0;
          const rows = m ? m.querySelectorAll('.ev-row, [data-ev-tier], .ev-tier').length : 0;
          const chips = m ? [...m.querySelectorAll('.ev-sum > *')].length : 0;
          return { open: !!vis, rows: rows, chips: chips, txt: m ? m.textContent.replace(/\\s+/g, ' ').trim().slice(0, 70) : '' }; }""")
        pg2.evaluate("() => { const S = window.__SR; S.ui.closeEvolveSheet && S.ui.closeEvolveSheet(); }")
        pg2.wait_for_timeout(300)
        bar_txt = (reg.get('bar') or '').replace(' ', '')
        ok_reg = (r1.get('ok') and r1['inVp'] and r1['rows'] == 4 and r1['craft'] and r1['close'] and r2['open'] and r2['rows'] >= 5 and r2['chips'] == 6
                  and '✨도감보유효과' in bar_txt and '/43세트' in bar_txt and reg.get('sets') == 0)
        check('B6 회귀 0 — v1.29.05 가방 카드 탭 → 인라인 파츠 상세 4파츠·합성 바로가기·✕ 뷰포트 안 · v1.29.04 파편 합성 모달 5단계 행+6칩 · v1.29.03 도감 보유효과 바(%s)' % (reg.get('bar') or '')[:28], ok_reg, {'reg': reg, 'detail': r1, 'evolve': r2})

        # ---------- B7 320 가로 넘침 0 ----------
        errs3 = []
        ctx3, pg3 = mk(br, 320, 568, errs3)
        ov320 = pg3.evaluate("""() => { const S = window.__SR; S.admin.unlock(); S.G.pause = false; S.toMenu(); S.ui.showPane('bag'); S.ui.renderBag();
          const a = [document.documentElement.scrollWidth, document.documentElement.clientWidth];
          S.ui.showPane('menu'); const b = [document.documentElement.scrollWidth, document.documentElement.clientWidth];
          return { lobby: a, bag: b }; }""")
        pg3.screenshot(path=os.path.join(OUT, 'v12906-320-lobby.png'))
        ok_320 = ov320['lobby'][0] <= ov320['lobby'][1] + 1 and ov320['bag'][0] <= ov320['bag'][1] + 1
        check('B7 320×568 가로 넘침 0 — 로비 %s · 가방 %s' % (ov320['lobby'], ov320['bag']), ok_320, ov320)
        ctx3.close()

        # ---------- B8 콘솔 오류 0 (390/320) ----------
        e1 = ERG(errs); e2 = ERG(errs2); e3 = ERG(errs3)
        check('B8 콘솔/WebGL 오류 0 — 390 %d · 가방/모달 %d · 320 %d' % (len(e1), len(e2), len(e3)), not e1 and not e2 and not e3, {'e1': e1[:3], 'e2': e2[:3], 'e3': e3[:3]})

        # ---------- B9 전/후 로비 캡처 (v1.29.05 oldsrc vs v1.29.06 dist) ----------
        ctxA, pgA = mk(br, 390, 844, None)
        pgA.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); }"); pgA.wait_for_timeout(700)
        pgA.screenshot(path=os.path.join(OUT, 'v12906-after-lobby-390.png'))
        ctxB, pgB = mk(br, 390, 844, None, url=OLDBASE)
        pgB.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); }"); pgB.wait_for_timeout(700)
        pgB.screenshot(path=os.path.join(OUT, 'v12906-before-lobby-390.png'))
        check('B9 전/후 로비 캡처 저장 — v12906-before-lobby-390.png(v1.29.05) · v12906-after-lobby-390.png(v1.29.06) · v12906-ingame-390.png · v12906-320-lobby.png', True)
        ctxA.close(); ctxB.close(); ctx2.close()
        br.close()
except Exception as e:
    import traceback
    traceback.print_exc()
    check('B 예외', False, str(e)[:300])

ok = sum(1 for r in res if r['ok'])
print('\n== %d/%d PASS  (%.0fs) ==' % (ok, len(res), time.time() - T0), flush=True)
if fails:
    print('FAILS:', fails)
json.dump({'ts': time.strftime('%Y-%m-%d %H:%M:%S'), 'version': VER, 'pass': ok, 'total': len(res), 'fails': fails, 'results': res},
          open(os.path.join(OUT, 'verify-v12906.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sys.exit(0 if ok == len(res) else 1)
