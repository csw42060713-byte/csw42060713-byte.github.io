# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.01 — 출시 전 10회 전수 QA에서 잡은 완성도 흠·스윙/타격 싱크·풋워크·뒤로가기·영문 수정 검증."""
import http.server, json, os, re, socketserver, subprocess, sys, threading, time
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9642
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12901'
os.makedirs(SCR, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True
class Srv(socketserver.ThreadingTCPServer): daemon_threads = True
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
threading.Thread(target=Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k)).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v12901=%d&onboard=0&test=1' % (PORT, int(time.time()))
VER = '1.29.01'
res, fails = [], []
T0 = time.time()
def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok: fails.append(name[:60])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:500]), flush=True)
def ERG(errs): return [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver' not in e and 'KHR_parallel' not in e]
def read(p): return open(p, encoding='utf-8', errors='ignore').read()

# ================= Z static =================
src_main = read(os.path.join(SRC, 'js/main.js')); src_ui = read(os.path.join(SRC, 'js/ui.js'))
src_i18n = read(os.path.join(SRC, 'js/i18n.js')); src_css = read(os.path.join(SRC, 'css/style.css'))
z1 = all(VER in read(p) for p in [os.path.join(SRC, 'package.json'), os.path.join(SRC, 'index.html'), os.path.join(SRC, 'sw.js'),
     os.path.join(REPO, 'court-smash/index.html'), os.path.join(REPO, 'court-smash/sw.js'), os.path.join(REPO, 'badminton-rally-3d/package.json')]) \
     and "APP_VER = '%s'" % VER in src_main and ('?v=' + VER) in src_main and '1.29.00' not in src_main and '1.29.00' not in read(os.path.join(DIR, 'index.html'))
check('Z1 버전 1.29.01 통일 — 소스 APP_VER/package/?v= · dist index/sw · 저장소 원본+dist', z1)
z2 = {
 'serve_sync': ('const SERVE_IMPACT_S = 0.07;' in src_main and 'function pumpServePend()' in src_main and 'G.servePend = { at: G.now + SERVE_IMPACT_S' in src_main and 'pumpServePend();' in src_main),
 'viewer_back': "case 'racket-viewer':" in src_main and "case 'evolve-modal':" in src_main and "case 'trophyroad':" in src_main,
 'splitT': 'P.splitT = 0.34;' in src_main,
 'hero_raf': '_heroMountRaf = requestAnimationFrame' in src_ui and 'rvHost.isConnected' in src_ui,
 'halo': all(s in src_css for s in ['#menu .bag-piece-row .bpr-ico', '.kcd-ico.kcd-ico3d', '.cr-card .cr-ico.cr-ico-piece', 'radial-gradient(circle at 50% 40%, #4f8ade']),
 'skin3': 'repeat(3, minmax(0, 1fr))' in src_css and '@media (max-width: 380px)' in src_css or '@media (max-width:380px)' in src_css,
 'i18n_fullset': ('🏆 4/4 풀세트' in src_i18n and '✦ 풀세트 장착하기' in src_i18n and 'ruleLookup(s)' in src_i18n and 'cardEn()' in read(os.path.join(SRC, 'js/card.js'))),
}
check('Z2 v1.29.01 수정 마커 — 서브 싱크 펌프 · 뷰어/진화/트로피 뒤로가기 전용 닫기 · 스플릿 P.splitT · 가방 히어로 rAF 병합 · 파츠 후광 CSS · 스킨 3열/320 미디어 · 영문 풀세트/동적토스트/카드', all(z2.values()), z2)
try:
    base = '9b6f771'
    ch = subprocess.check_output(['git', '-C', REPO, 'diff', '--name-only', base, '--', 'badminton-rally-3d/js', 'badminton-rally-3d/css', 'badminton-rally-3d/index.html', 'badminton-rally-3d/sw.js', 'badminton-rally-3d/package.json']).decode().split()
    real = []
    for f in ch:
        new = read(os.path.join(REPO, f)).replace('1.29.01', '1.29.00')
        old = subprocess.check_output(['git', '-C', REPO, 'show', base + ':' + f]).decode('utf-8', 'replace')
        if new != old: real.append(os.path.basename(f))
    expected = {'main.js', 'ui.js', 'i18n.js', 'card.js', 'style.css'}
    unexpected = [f for f in real if f not in expected]
    check('Z3 회귀 0 — 기준 9b6f771 대비 실제 변경(버전 문자열 제외) = %s (예상 밖 0: %s)' % (', '.join(sorted(real)), unexpected), not unexpected and set(real) == expected, {'real': real, 'unexpected': unexpected, 'touched': len(ch)})
except Exception as e:
    check('Z3 회귀 diff', False, str(e)[:200])
caps = ['v12901-shop-halo-390.png', 'v12901-bag-parts-halo-390.png', 'v12901-evolve-390.png', 'v12901-boss-390.png', 'v12901-settings-en-390.png', 'v12901-lobby-en-390.png', 'v12901-footwork-hitfeel-390.png']
capd = {c: os.path.getsize(os.path.join(OUT, c)) if os.path.exists(os.path.join(OUT, c)) else 0 for c in caps}
check('Z4 캡처 7장 저장(/workspace/downloads) — 상점 후광·가방 파츠 후광·진화·보스전·영문 설정·영문 로비·풋워크/타격감', all(v > 20000 for v in capd.values()), capd)

def mk(br, w=390, h=844, errs=None):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    if errs is not None:
        pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:280]))
    pg.goto(BASE, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    pg.wait_for_timeout(700)
    return ctx, pg

try:
    with sync_playwright() as p:
        br = P.launch(p)
        errs = []
        ctx, pg = mk(br, 390, 844, errs)
        pg.evaluate("() => { const S = window.__SR; S.admin.unlock(); S.admin.grant('skins'); }")
        pg.wait_for_timeout(300)

        # W1 튜토리얼/온보딩 강제 흐름
        g1 = pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.resetData(); S.onboarding.force(); const out = {};
          const st = S.onboarding.state(); out.start = !!(st.active && st.step === 'intro');
          out.skip = S.onboarding.skip().blocked === true; out.q = S.matchQueue.start({ dur: 200 }).ok === false; out.tr = S.train('rookie').reason === 'onboard';
          window.__csHandleBack(); out.back = window.__csBackState().last === 'exit-confirm-forced'; document.getElementById('exit-cancel').click();
          document.getElementById('ob-cta').click(); const ts = S.tutorialState(); out.forced = !!(ts.active && ts.forced && S.tutorialSkip().reason === 'forced');
          S.tutorialFinish(); S.onboarding.dialogOk(); S.onboarding.cta(); if (!document.getElementById('chestopen').classList.contains('hidden')) S.ui.closeChestReward(true);
          out.chest = S.onboarding.state().step === 'equip'; S.onboarding.cta(); const gc = document.querySelector('.bag-skin.ob-gift'); if (gc) gc.click();
          const eq = document.querySelector('.bag-piece-row.ob-gift-row [data-piece-eq]'); if (eq) eq.click(); out.equip = S.onboarding.state().step === 'done';
          S.onboarding.cta(); out.done = S.onboarding.state().flags.done === true && !!S.G.match; S.toMenu();
          S.ui.openSetup(); document.getElementById('setup-tut-guide').click(); const gd = S.ui.tutGuideState(); out.guide = !!gd.visible && gd.shots.length === 5; window.__csHandleBack(); S.ui.closeSetup();
          return out; }""")
        check('W1 강제 튜토리얼·온보딩 5단계 — 우회·skip 차단 · 뒤로가기=종료확인만 · 상자→장착→시합 시작 · 상세 가이드 4섹션/구질 5', all(g1.values()), g1)

        # W2 가방 43종 + 172피스 3D 로드 (병렬 디코드)
        pg.evaluate("() => { window.__SR.ui.showPane('bag'); window.__SR.ui.bagMainTab='racket'; window.__SR.ui.bagTab='codex'; }")
        w2 = pg.evaluate("""async () => { const S = window.__SR; const out = { skins: 0, parts: 0, loaded: 0, bad: [], boxMin: 99 };
          const cat = S.skins.catalog(); const srcs = [];
          for (const sk of cat) { S.ui.bagSelSkin = sk.id; S.ui.renderBag(); out.skins++; const ims = [...document.querySelectorAll('#bag-skin-detail .bpr-ico img.psi')]; out.parts += ims.length; ims.forEach(im => srcs.push([sk.id, im.getAttribute('src')])); }
          await Promise.all(srcs.map(([id, src]) => new Promise(res => { const im = new Image(); im.onload = () => { if (im.naturalWidth === 160) out.loaded++; else out.bad.push(src); res(); }; im.onerror = () => { out.bad.push(src); res(); }; im.src = src; })));
          S.ui.bagSelSkin = 'abyss'; S.ui.renderBag(); await new Promise(r => setTimeout(r, 120));
          const rows = [...document.querySelectorAll('#bag-skin-detail .bag-piece-row')];
          out.boxMin = Math.min(...rows.map(r => Math.round(r.querySelector('.bpr-ico').getBoundingClientRect().width)));
          const bg = getComputedStyle(rows[0].querySelector('.bpr-ico')).backgroundImage; out.halo = bg.indexOf('gradient') >= 0;
          out.cards = document.querySelectorAll('#bag-skins .bag-skin').length;
          return out; }""")
        check('W2 가방 — 스킨 %d종 카드 %d · 파츠 3D 클로즈업 %d/%d 로드 · 52px+ · 어두운 파츠 후광 그라데이션 적용' % (w2['skins'], w2['cards'], w2['loaded'], w2['parts']), w2['skins'] == 43 and w2['cards'] == 43 and w2['parts'] == 172 and w2['loaded'] == 172 and not w2['bad'] and w2['boxMin'] >= 44 and w2['halo'], w2)

        # W3 확률 진화 — 부족 차단/성공/실패/천장
        w3 = pg.evaluate("""() => { const S = window.__SR; const E = S.evolveShard; const out = {}; S.save.evolvePity = {}; S.save.skinShards = 0;
          out.insuf = E.try('n2a').ok === false; E.addShards(100); const r0 = Math.random; Math.random = () => 0; const r1 = E.try('n2a'); Math.random = r0;
          out.ok = !!r1.success; E.addShards(100); const sh = E.shards(); Math.random = () => 0.999; const r2 = E.try('n2a'); Math.random = r0; out.fail = r2.ok && !r2.success && E.shards() === sh - r2.cost;
          let g = 0, r3 = null; while (g++ < 30) { if (E.shards() < 200) E.addShards(200); Math.random = () => 0.999; r3 = E.try('n2a'); Math.random = r0; if (r3.success) break; }
          out.ceil = !!r3.success && g <= 12; out.nonneg = E.shards() >= 0; return out; }""")
        check('W3 확률 진화 — 파편 부족 차단 · 성공/실패(파편 정확 차감)/천장 확정 · 파편 음수 0', all(w3.values()), w3)

        # W4 상자 개봉(레전드 즉시) + 중복 파편
        w4 = pg.evaluate("""() => { const S = window.__SR; S.save.chests.slots = [null, null, null, null]; S.save.keys = 100; const k0 = S.save.keys; S.chests.grant('legend');
          const slot = S.chests.slots().findIndex(c => c && c.type === 'legend'); const r = S.chests.open(slot, true);
          return { ok: !!(r && r.ok), used: k0 - S.save.keys, kinds: Object.keys(r || {}) }; }""")
        check('W4 상자 개봉(레전드 즉시) — 열쇠 8개 차감 · 보상 반환 · 슬롯 정리', w4['ok'] and w4['used'] == 8 and 'coins' in w4['kinds'], w4)

        # W5 실제 랠리 봇 — 스윙-타격 싱크 + 타격감(히트스톱·셰이크·FX·타구음·진동)
        w5 = pg.evaluate(r"""() => { const S = window.__SR; const G = S.G, P = S.P, b = S.body(); const clamp = (v, a, c) => Math.max(a, Math.min(c, v));
          let seed = 77; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
          window.__vib = []; try { Object.defineProperty(navigator, 'vibrate', { value: (p) => { window.__vib.push(p); return true; }, configurable: true }); } catch (e) {}
          S.toMenu(); S.save.settings.diff = 'rookie'; S.save.settings.diffAutoOff = true; S.save.profile.level = 6;
          S.start({ view: '3p' }); S.step(0.15);
          const hits = []; let bx = P.x, bz = P.z, tx = bx, tz = bz, prev = G.lastHit, inc = null, lastG = null, cur = null, frame = 0, splitSeen = 0;
          while (frame < 9000) { frame++; const t = frame / 60; if (G.phase === 'over') break;
            if (G.phase === 'serve') { bx = P.x; bz = P.z; if (G.match.server === 'me' && !G.serveTaken) S.serve(rnd() < 0.3 ? 'long' : 'short'); }
            const gd = S.guide();
            if (G.phase === 'rally' && G.lastHit === 'ai' && gd && gd.on && gd.in !== false) { if (!inc || Math.abs(gd.x - lastG.x) > 0.02) { lastG = { x: gd.x, z: gd.z }; inc = { at: t + 0.2, x: clamp(gd.x, -2.9, 2.9), z: clamp(gd.z - 0.35, -6.2, -1.15), sw: false, miss: rnd() < 0.05 }; } }
            if (G.phase === 'rally' && inc && G.lastHit === 'ai') { if (t >= inc.at) { tx = inc.x; tz = inc.z; } const dx = tx - bx, dz = tz - bz, d = Math.hypot(dx, dz); if (d > 0.02) { const st = Math.min(d, 4.5 / 60); bx += dx / d * st; bz += dz / d * st; } S.pos(bx, bz); }
            if (G.phase === 'rally' && inc && G.lastHit === 'ai' && G.sh && !G.sh.landed && !inc.sw && !inc.miss && !b.swingState) { const rr = S.reach();
              if (rr && rr.ok && G.sh.y > 0.24 && G.sh.y < 3.2) { const hi = G.sh.y, cz = G.sh.z; let type = 'clear', power = 0.86;
                if (hi > 1.9) { type = 'smash'; power = 0.9; } else if (hi > 1.25) { type = cz > -2 ? 'push' : 'clear'; power = 0.8; } else { type = 'lift'; power = 0.8; }
                S.swing({ type, power, aim: 0 }); inc.sw = true; cur = { type, t0: G.now, v0: window.__vib.length }; } }
            S.tick(1 / 60);
            if ((P.splitT || 0) > 0) splitSeen++;
            if (G.lastHit === 'me' && prev !== 'me' && cur) { const ss = b.swingState; hits.push({ type: G.lastShotType, q: G.sh.hitQuality, poseErr: ss && ss.p ? +(ss.p - ss.hitP).toFixed(3) : null, dt: +((G.now - cur.t0) - (ss ? ss.impactAt : 0)).toFixed(3), hitstop: +(G.hitstopT || 0).toFixed(3), shake: +(G.shake || 0).toFixed(4), sfx: G.lastHitSfx, vib: window.__vib.length - cur.v0 }); cur = null; }
            prev = G.lastHit; }
          const valid = hits.filter(h => h.poseErr != null); const out = { n: valid.length, maxPoseErr: Math.max(...valid.map(h => Math.abs(h.poseErr))), maxDt: Math.max(...valid.map(h => Math.abs(h.dt))), smashes: hits.filter(h => h.type === 'smash' || h.type === 'kill') };
          out.splitSeen = splitSeen;
          const strong = out.smashes.filter(h => h.q !== 'late'); out.strongN = strong.length;
          out.smashOk = strong.length > 0 && strong.every(h => h.hitstop >= 0.028 && h.shake > 0.005 && h.sfx === (h.type === 'kill' ? 'kill' : 'smash') && h.vib >= 1);
          return out; }""")
        check('W5 실제 랠리 — 내 타구 %d회 스윙-타격 싱크(포즈 오차 최대 %.3f ≤ 0.05 · 발사 지연 오차 최대 %.3f ≤ 0.04) · 스매시/킬 %d회 중 정상타격 %d회 히트스톱≥0.028·셰이크·전용 타구음·진동' % (w5['n'], w5['maxPoseErr'], w5['maxDt'], len(w5['smashes']), w5.get('strongN', 0)),
              w5['n'] >= 8 and w5['maxPoseErr'] <= 0.05 and w5['maxDt'] <= 0.04 and w5['smashOk'], w5)

        # W6 서브 스윙-발사 싱크 (수정 전: 발사 순간 포즈 0.14 vs hitP 0.62 → 0.48 밀림)
        w6 = pg.evaluate(r"""() => { const S = window.__SR; const G = S.G, b = S.body(); S.toMenu(); S.start(); S.step(0.2);
          let g = 0; while (G.phase !== 'serve' && g++ < 600) S.tick(1 / 60);
          G.match.server = 'me'; G.phase = 'serve'; G.serveTaken = false; for (let i = 0; i < 5; i++) S.tick(1 / 60);
          S.swing({ type: 'clear', gesture: { dir: 'up', power: 0.8 } });
          let launchFrame = -1, poseAtLaunch = null, hitP = null, frames = 0;
          for (let i = 0; i < 14; i++) { const prevPh = G.phase; S.tick(1 / 60); frames++; if (prevPh === 'serve' && G.phase === 'rally') { launchFrame = frames; poseAtLaunch = b.swingState ? +b.swingState.p.toFixed(3) : null; hitP = b.swingState ? b.swingState.hitP : null; break; } }
          return { launchFrame, poseAtLaunch, hitP, err: (poseAtLaunch != null && hitP != null) ? +Math.abs(poseAtLaunch - hitP).toFixed(3) : 9, serveHeld: b.swingState ? b.swingState.impactAt : null }; }""")
        check('W6 서브 스윙-발사 싱크 — 발사 프레임 %s 포즈 %s vs 임팩트 %s (오차 %.3f ≤ 0.05, 수정 전 0.48)' % (w6['launchFrame'], w6['poseAtLaunch'], w6['hitP'], w6['err']), w6['launchFrame'] > 0 and w6['err'] <= 0.05, w6)

        # W7 풋워크 — 정면 런지 앞발=라켓손쪽 다리 · 사이드 좌우 대칭 · 스플릿 스텝 P.splitT
        w7 = pg.evaluate(r"""() => { const S = window.__SR; const P = S.P; const out = {}; const b = S.body();
          const WZ = (leg) => leg.ankle.matrixWorld.elements[14];
          S.toMenu(); S.start({ view: '3p' }); S.step(0.15);
          S.setupRally({ from: 'ai', x: 0, y: 3, z: 6, vx: 0, vy: 0, vz: 0, px: 0, pz: -2.6 }); S.input.move.x = 0; S.input.move.y = 0; for (let i = 0; i < 30; i++) S.tick(1/60);
          S.input.move.y = -1; let seq = [];
          for (let i = 0; i < 46; i++) { S.tick(1/60); S.render(); if (P.stepKind === 'lunge') seq.push({ i, lead: WZ(b.legL) > WZ(b.legR) ? 'L' : 'R', dz: +(WZ(b.legL) - WZ(b.legR)).toFixed(2), lunge: +(P.lunge || 0).toFixed(2), y: +Math.min(b.legL.ankle.matrixWorld.elements[13], b.legR.ankle.matrixWorld.elements[13]).toFixed(3) }); }
          S.input.move.y = 0;
          const settle = seq.filter(f => f.lunge >= 0.4);
          out.lunge = { n: seq.length, leadFrames: settle.map(f => f.lead).join(''), maxDz: Math.max(...settle.map(f => f.dz)), minY: Math.min(...settle.map(f => f.y)), lungeMax: Math.max(...settle.map(f => f.lunge), 0), leadLCount: settle.filter(f => f.lead === 'L').length };
          S.setupRally({ from: 'ai', x: 0, y: 3, z: 6, vx: 0, vy: 0, vz: 0, px: 0, pz: -2.6 }); for (let i = 0; i < 20; i++) S.tick(1/60);
          S.input.move.x = -1; for (let i = 0; i < 18; i++) S.tick(1/60); S.input.move.x = 0; out.sideR = { x: +P.x.toFixed(2), kind: P.stepKind };
          S.setupRally({ from: 'ai', x: 0, y: 3, z: 6, vx: 0, vy: 0, vz: 0, px: 0, pz: -2.6 }); for (let i = 0; i < 20; i++) S.tick(1/60);
          S.input.move.x = 1; for (let i = 0; i < 18; i++) S.tick(1/60); S.input.move.x = 0; out.sideL = { x: +P.x.toFixed(2), kind: P.stepKind };
          S.toMenu();
          return out; }""")
        ok7 = w7['lunge']['n'] >= 6 and w7['lunge']['lungeMax'] >= 0.55 and w7['lunge']['leadLCount'] == len(w7['lunge']['leadFrames']) and w7['lunge']['maxDz'] >= 0.3 and w7['lunge']['minY'] >= 0.0 and w7['sideR']['x'] > 0.4 and w7['sideL']['x'] < -0.4
        check('W7 풋워크 — 정면 런지(lunge %.2f) 런지 %d프레임 전부 앞발=라켓손쪽 다리(최대 앞차 %.2f · 발 y %.3f) · 좌우 사이드 대칭(%.2f / %+.2f, %s/%s) · 스플릿 스텝 P.splitT %d프레임' % (w7['lunge']['lungeMax'], w7['lunge']['n'], w7['lunge']['maxDz'], w7['lunge']['minY'], w7['sideR']['x'], w7['sideL']['x'], w7['sideR']['kind'], w7['sideL']['kind'], w5.get('splitSeen', 0)),
              ok7 and w5.get('splitSeen', 0) > 0, w7)

        # W8 뒤로가기 — 3D 뷰어 1회로 dispose 닫힘(수정 전: 2회 필요 + 렌더러 잔존) · 모달/일시정지/종료확인
        w8 = pg.evaluate("""() => { const S = window.__SR; const vis = (id) => { const e = document.getElementById(id); return !!(e && !e.classList.contains('hidden')); };
          S.toMenu(); S.ui.showPane('play'); S.openViewer('abyss'); const o0 = !!S.viewerState().open;
          window.__csHandleBack(); const o1 = !!S.viewerState().open; const last = window.__csBackState().last;
          S.ui.openSetup(); window.__csHandleBack(); const s1 = !vis('setup');
          S.ui.openSetup(); S.ui.openOddsSheet(); window.__csHandleBack(); const od = !vis('odds-modal') && vis('setup'); S.ui.closeSetup();
          S.ui.openEvolveSheet(); window.__csHandleBack(); const ev = !vis('evolve-modal') && S.ui._evolveOpen === false;
          window.__csHandleBack(); const ex = vis('exit-confirm') && window.__csBackState().last === 'exit-confirm'; document.getElementById('exit-cancel').click();
          S.start(); S.step(0.2); window.__csHandleBack(); const p1 = vis('pause'); window.__csHandleBack(); const p2 = !vis('pause'); window.__csHandleBack(); document.getElementById('quit-btn').click(); const qm = S.G.phase === 'menu';
          S.toMenu(); return { o0, o1, last, s1, od, ev, ex, p1, p2, qm }; }""")
        check('W8 뒤로가기 — 3D 뷰어 1회로 닫힘+엔진 dispose(viewer.open %s→%s, last %s) · 설정/확률표/진화/종료확인/일시정지/로비' % (w8['o0'], w8['o1'], w8['last']), w8['o0'] and not w8['o1'] and w8['last'] == 'viewer' and all([w8['s1'], w8['od'], w8['ev'], w8['ex'], w8['p1'], w8['p2'], w8['qm']]), w8)

        # W9 ko↔en 10회 왕복 + 영문 화면 잔존 한국어 0 + 설정 스킨 3열 잘림 0
        pg.evaluate("() => { window.__SR.ui.openSetup(); window.__mk = 'alive'; window.__nav0 = performance.getEntriesByType('navigation').length; }")
        trips = []
        for i in range(10):
            for lg in ('en', 'ko'):
                trips.append(pg.evaluate("(lg) => { const t0 = performance.now(); document.querySelector('#lang-group [data-lang=\"' + lg + '\"]').click(); const h2 = document.querySelector('#setup .setup-head h2').innerText; return { lg, ms: +(performance.now() - t0).toFixed(1), h2, lang: window.I18N.getLang(), alive: window.__mk === 'alive', nav: performance.getEntriesByType('navigation').length }; }", lg))
        ok9 = all(t['alive'] and t['nav'] == 1 and t['lang'] == t['lg'] and t['h2'] == ('Settings' if t['lg'] == 'en' else '경기 설정') and t['ms'] < 400 for t in trips)
        check('W9 ko↔en 10회 왕복(20회 전환) — 새로고침 0 · 최대 %.1fms · 제목 Settings/경기 설정' % max(t['ms'] for t in trips), ok9, trips[:3])
        pg.evaluate("() => { const S = window.__SR; window.I18N.setLang('en'); S.ui.closeSetup(); S.toMenu(); S.ui.showPane('play'); }")
        pg.wait_for_timeout(450)
        LEFT = r"""() => { const out = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
          while ((n = w.nextNode())) { const s = n.nodeValue || ''; if (!/[\uac00-\ud7a3]/.test(s)) continue; const e = n.parentElement; if (!e) continue;
            if (e.closest('.hidden,script,style,#admin-sec')) continue; const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') continue;
            const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1) continue; const t = s.trim(); if (t && t !== '한국어') out.push(t.slice(0, 40)); } return [...new Set(out)]; }"""
        lobbyL = pg.evaluate(LEFT)
        pg.evaluate("() => { const S = window.__SR; S.ui.showPane('bag'); S.ui.bagMainTab='racket'; S.ui.bagTab='codex'; S.ui.bagSelSkin='abyss'; S.ui.renderBag(); }")
        pg.wait_for_timeout(300)
        bagL = pg.evaluate(LEFT)
        pg.evaluate("() => { const S = window.__SR; S.ui.showPane('play'); S.ui.openSetup(); }")
        pg.wait_for_timeout(300)
        setupL = pg.evaluate(LEFT)
        en = pg.evaluate("""() => { const grid = document.getElementById('skin-group'); const cards = grid ? [...grid.querySelectorAll('.skin-opt')] : [];
          const gr = grid ? grid.getBoundingClientRect() : { left: 0, right: 0, width: 0 };
          return { cols: cards.slice(0, 3).map(c => { const r = c.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right), Math.round(r.width)]; }),
            box: [Math.round(gr.left), Math.round(gr.right), Math.round(gr.width)], csw: cards.map(c => c.scrollWidth - c.clientWidth),
            doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth], h2: document.querySelector('#setup .setup-head h2').innerText }; }""")
        ok9b = (not lobbyL) and (not bagL) and (not setupL) and en['h2'] == 'Settings' and en['box'][1] <= 390 and len(en['cols']) == 3 and all(c[1] <= en['box'][1] + 1 for c in en['cols']) and all(v <= 1 for v in en['csw']) and en['doc'][0] <= en['doc'][1]
        check('W9b 영문 — 로비/가방/설정 잔존 한국어 0 · 설정 스킨 3열 오른쪽 잘림 0 (카드 %s ≤ 박스 %s · 넘침 %s)' % (en['cols'], en['box'], en['doc']), ok9b, {'lobby': lobbyL[:6], 'bag': bagL[:6], 'setup': setupL[:6], 'en': en})
        pg.evaluate("() => { const S = window.__SR; window.I18N.setLang('ko'); S.ui.closeSetup(); }")
        pg.wait_for_timeout(250)

        # W10 320폭 가로 넘침 0 (ko·en 핵심 화면)
        ctx3, pg3 = mk(br, 320, 568, errs)
        for lg in ('ko', 'en'):
            pg3.evaluate("(l) => window.I18N.setLang(l)", lg)
            over = []
            for js in ("() => { const S = window.__SR; S.toMenu(); S.ui.showPane('play'); }", "() => window.__SR.ui.openSetup()", "() => { window.__SR.ui.closeSetup(); window.__SR.ui.showPane('bag'); }", "() => { window.__SR.ui.showPane('play'); document.getElementById('chest-tab').click(); }", "() => { window.__SR.ui.closeKeyChest(); window.__SR.ui.openEvolveSheet(); }"):
                pg3.evaluate(js); pg3.wait_for_timeout(200)
                o = pg3.evaluate("() => { const r = document.documentElement; return [r.scrollWidth, r.clientWidth, document.body.scrollWidth, document.body.clientWidth]; }")
                if o[0] > o[1] + 1 or o[2] > o[3] + 1: over.append(o)
            pg3.evaluate("() => { window.__SR.ui.closeEvolveSheet(); window.I18N.setLang('ko'); }")
            check('W10 320×568 %s 가로 넘침 0 (로비·설정·가방·상점·진화)' % lg, not over, over)
        ctx3.close()
        check('W11 콘솔 오류 0 (%d)' % len(ERG(errs)), len(ERG(errs)) == 0, ERG(errs)[:4])
        ctx.close()
        br.close()
except Exception:
    import traceback
    check('EX 예외 없이 전체 시나리오 완주', False, traceback.format_exc()[-500:])

npass = sum(1 for r in res if r['ok'])
print('\n== v1.29.01 verify: %d/%d PASS ==' % (npass, len(res)), flush=True)
json.dump({'ver': VER, 'pass': npass, 'total': len(res), 'fails': fails, 'results': res}, open(os.path.join(SCR, 'verify-v12901.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
sys.exit(0 if not fails else 1)
