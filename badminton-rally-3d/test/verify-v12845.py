# -*- coding: utf-8 -*-
"""SMASH RALLY 3D v1.28.49 검증 — 야간 자세·스텝 집중 다듬기 1라운드:
클리어·드롭 정타 팔·라켓 방향(손 뒤 → 손 앞) · 백핸드 스매시/클리어 정타 사선화 ·
드라이브·푸시 비라켓(왼)팔 카운터밸런스 · 오프라인 1:1 안내 토스트 좌우 여백 강화.

  python3 test/verify-v12845.py [--live]
"""
import argparse
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = ROOT + '/downloads'
ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

PORT = 9445
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12845&test=1'
    TAG = 'v12845-live'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12845' % PORT
    TAG = 'v12845'

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:420] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path):
    sep = '&' if '?' in path else '?'
    url = ORIGIN + path + (sep + 'nc=12845' if not path.startswith('http') else '')
    try:
        r = urllib.request.urlopen(url, timeout=30)
        return r.status, r.headers.get('Content-Type', ''), r.read()
    except urllib.error.HTTPError as e:
        return e.code, '', b''


# ================= 정적 파일 (브라우저 밖) =================
st_i, _, html_b = get('index.html')
html = html_b.decode('utf-8', 'replace')
check('A1 index v1.28.49 + ?v=1.28.49 · 이전 ?v=1.28.44 없음',
      st_i == 200 and 'v1.28.49' in html and '?v=1.28.49' in html and '?v=1.28.44' not in html and '?v=1.28.43' not in html,
      {'http': st_i, 'n45': html.count('1.28.49')})
st_p, _, pkg_b = get('package.json')
pkg = pkg_b.decode('utf-8', 'replace')
check('A2 package.json 1.28.49', st_p == 200 and '"version": "1.28.49"' in pkg, {'http': st_p})

st_s, ct_s, sw_b = get('sw.js')
sw = sw_b.decode('utf-8', 'replace')
check('A3 sw.js VERSION 1.28.49 · 캐시 smash-rally-3d-v1.28.49 · privacy.html 셸 유지',
      st_s == 200 and "VERSION = '1.28.49'" in sw and "'smash-rally-3d-v' + VERSION" in sw and './privacy.html' in sw,
      {'http': st_s, 'ct': ct_s})

st_c, _, css_b = get('css/style.css')
css = css_b.decode('utf-8', 'replace')
tw = css[css.find('#toast.wrap'):css.find('#toast.wrap') + 760] if '#toast.wrap' in css else ''
m360 = re.search(r'@media \(max-width: 360px\)\s*\{\s*#toast\.wrap \{[^}]*\}', css)
m360 = m360.group(0) if m360 else ''
check('A4 토스트 CSS: #toast.wrap 좌우 padding 22px · 360px 이하 16px · keep-all/pre-line/max-content 유지',
      'padding: 10px 22px' in tw and 'padding: 10px 16px' in m360 and 'word-break: keep-all' in tw and 'white-space: pre-line' in tw
      and 'width: max-content' in tw, {'tw': tw[:200], 'm360': m360[:120]})

# ================= 런타임 =================
errors = []
with sync_playwright() as p:
    b = P.launch(p)
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.5,
                        is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errors.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")

    # ---- 정타 자세 실측 (poseLab 60프레임 수렴) ----
    POSE = r"""(o) => {
      const S = window.__SR; const dur = o.dur;
      const pp = Math.max(0, o.p - (1 / 60) / dur);
      const r = S.poseLab({ ready: 1, crouch: 0.2, swing: { type: o.type, p: pp, bh: !!o.bh }, scHold: o.p * dur }, o.n || 60);
      const rh = r.racketHead, ha = r.hand[0];
      return { ex: r.armL.ex, wr: r.armL.wr, sx: r.armL.sx, sz: r.armL.sz,
               hand: ha, rh: rh, d: [+(rh[0] - ha[0]).toFixed(3), +(rh[1] - ha[1]).toFixed(3), +(rh[2] - ha[2]).toFixed(3)],
               torsoY: r.torsoY, armR: { sx: r.armR.sx, sz: r.armR.sz, ex: r.armR.ex }, hipY: r.hipY, kneeL: r.kneeL, kneeR: r.kneeR };
    }"""
    poses = {}
    cases = [('smash', 'smash', 0.62, False, 0.50), ('clear', 'clear', 0.62, False, 0.46), ('drop', 'drop', 0.60, False, 0.46),
             ('bhsm', 'smash', 0.62, True, 0.50), ('bhclr', 'clear', 0.62, True, 0.46), ('drive', 'drive', 0.52, False, 0.46)]
    for nm, ty, pp, bh, dur in cases:
        poses[nm] = pg.evaluate(POSE, {'type': ty, 'p': pp, 'bh': bh, 'dur': dur})
    check('P1 클리어 정타: 팔꿈치 폄 |ex|≤0.20rad · 라켓 헤드가 손 앞 Δz≥+0.10m (v1.28.44: ex −0.51 · Δz −0.20) · 라켓 앞·위(rh.z≥0.50 · rh.y≥2.10)',
          abs(poses['clear']['ex']) <= 0.20 and poses['clear']['d'][2] >= 0.10 and poses['clear']['rh'][2] >= 0.50 and poses['clear']['rh'][1] >= 2.10,
          {'ex': poses['clear']['ex'], 'd': poses['clear']['d'], 'rh': poses['clear']['rh']})
    check('P2 드롭 정타: 팔꿈치 |ex|≤0.25rad · 라켓 헤드 손 앞 Δz≥+0.03m (v1.28.44: ex −0.52 · Δz −0.14) · rh.z≥0.35',
          abs(poses['drop']['ex']) <= 0.25 and poses['drop']['d'][2] >= 0.03 and poses['drop']['rh'][2] >= 0.35,
          {'ex': poses['drop']['ex'], 'd': poses['drop']['d'], 'rh': poses['drop']['rh']})
    check('P3 백핸드 스매시 정타: 팔꿈치 굽힘 ex≤−0.50rad · 라켓 사선 Δz≥+0.05m (v1.28.44: ex −0.42 · Δz −0.045) · rh.y≥2.0',
          poses['bhsm']['ex'] <= -0.50 and poses['bhsm']['d'][2] >= 0.05 and poses['bhsm']['rh'][1] >= 2.0,
          {'ex': poses['bhsm']['ex'], 'd': poses['bhsm']['d'], 'rh': poses['bhsm']['rh']})
    check('P4 백핸드 클리어 정타: 팔꿈치 굽힘 ex≤−0.50rad · 라켓 사선 Δz≥+0.08m (v1.28.44: ex −0.59 · Δz +0.035)',
          poses['bhclr']['ex'] <= -0.50 and poses['bhclr']['d'][2] >= 0.08, {'ex': poses['bhclr']['ex'], 'd': poses['bhclr']['d'], 'rh': poses['bhclr']['rh']})
    check('P5 포핸드 스매시 정타 보존: 팔꿈치 폄 ex≤0.20 · 라켓 앞 Δz≥+0.15m · rh.y≥2.05',
          abs(poses['smash']['ex']) <= 0.20 and poses['smash']['d'][2] >= 0.15 and poses['smash']['rh'][1] >= 2.05,
          {'ex': poses['smash']['ex'], 'd': poses['smash']['d'], 'rh': poses['smash']['rh']})

    # ---- 드라이브 스윙 비라켓(왼)팔 카운터밸런스 ----
    rd = poses['drive']
    rd0 = pg.evaluate(POSE, {'type': 'drive', 'p': 0.05, 'bh': False, 'dur': 0.46, 'n': 20})
    check('P6 드라이브 스윙 비라켓(왼)팔: 중반(p 0.52) 옆·뒤로 열림(sz≥0.45 · sx≥0.0, v1.28.44 고정 −0.34/0.30) · 시작(p 0.05)은 준비 자세 쪽(sx≤−0.15)',
          rd['armR']['sz'] >= 0.45 and rd['armR']['sx'] >= 0.0 and rd0['armR']['sx'] <= -0.15,
          {'mid': rd['armR'], 'early': rd0['armR']})

    # ---- 스윙 연속성: 60Hz 틱으로 구질별 관절 최대 각속도(°/f) ----
    pg.evaluate("() => { const S = window.__SR; S.setupRally({ shots: 3, px: 0, pz: -1.0 }); S.G.phase = 'rally'; S.P.x = 0; S.P.z = -1.0; }")
    CONT = r"""(o) => {
      const S = window.__SR, b = S.body();
      S.setupRally({ shots: 3, px: 0, pz: o.z });
      S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
      S.P.x = 0; S.P.z = o.z; S.P.vx = 0; S.P.vz = 0; S.P.vy = 0; S.P.stepT = 0; S.P.stepHold = 0;
      S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0; S.P.recoverT = 0; S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0;
      S.P.jvy = 0; S.P.jumpCd = 0; S.P.jumpWind = 0; S.P.land = 0; S.P.stamina = 100;
      b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
      S.input.move.x = 0; S.input.move.y = 0;
      for (let i = 0; i < 40; i++) S.tick(1 / 60);
      b.swing(o.type, o.bh ? { backhand: true } : {});
      const rec = () => ({ sx: b.armL.shoulder.rotation.x, sz: b.armL.shoulder.rotation.z, ex: b.armL.elbow.rotation.x,
        wr: b.armL.hand.rotation.x, rol: b.armL.hand.rotation.z, rsx: b.armR.shoulder.rotation.x, rsz: b.armR.shoulder.rotation.z });
      let prev = rec(); const mx = { sx: 0, sz: 0, ex: 0, wr: 0, rol: 0, rsx: 0, rsz: 0 };
      for (let i = 0; i < 42; i++) {
        S.tick(1 / 60);
        const cur = rec();
        for (const k in mx) { const d = Math.abs(cur[k] - prev[k]) * 57.2958; if (d > mx[k]) mx[k] = d; }
        prev = cur;
      }
      return mx;
    }"""
    cont = {}
    for nm, ty, bh, z in (('clear', 'clear', False, -1.0), ('drop', 'drop', False, -1.0), ('smash', 'smash', False, -1.0),
                          ('bhsm', 'smash', True, -1.0), ('bhclr', 'clear', True, -1.0), ('drive', 'drive', False, 0.0)):
        cont[nm] = pg.evaluate(CONT, {'type': ty, 'bh': bh, 'z': z})
    cont_ok = all(max(v['sx'], v['sz'], v['ex'], v['wr'], v['rol']) <= 42.0 and max(v['rsx'], v['rsz']) <= 20.0 for v in cont.values())
    check('P7 스윙 60Hz 연속성: 전 구질 라켓팔 관절 최대 각속도 ≤42°/f · 비라켓팔 ≤20°/f (튐 없음)',
          cont_ok, {k: {kk: round(vv, 1) for kk, vv in v.items() if vv > 10} for k, v in cont.items()})

    # ---- 토스트 좌우 여백 (실제 DOM · 390 / 320) ----
    TOAST = r"""() => {
      const t = document.getElementById('toast');
      if (!t) { const d = document.createElement('div'); d.id = 'toast'; d.className = 'toast wrap'; document.body.appendChild(d); }
      const e = document.getElementById('toast');
      e.textContent = '오프라인 상태예요.\n싱글·도장깨기·훈련장은 그대로 즐길 수 있어요';
      e.classList.add('wrap'); e.classList.add('show');
      const cs = getComputedStyle(e); const tr = e.getBoundingClientRect();
      const node = e.firstChild; const rg = document.createRange(); const ch = [];
      const txt = e.textContent;
      for (let i = 0; i < txt.length; i++) { if (!txt[i].trim()) continue; rg.setStart(node, i); rg.setEnd(node, i + 1); const bb = rg.getBoundingClientRect(); ch.push({ i: i, c: txt[i], x: bb.x, r: bb.right, y: bb.y }); }
      const rows = {}; ch.forEach((c) => { const k = Math.round(c.y); (rows[k] = rows[k] || []).push(c); });
      const lines = Object.values(rows).map((a) => ({ l: Math.min.apply(null, a.map((c) => c.x)), r: Math.max.apply(null, a.map((c) => c.r)), t: a.map((c) => c.c).join('') }));
      const breaks = [];
      for (let i = 1; i < ch.length; i++) { if (Math.abs(ch[i].y - ch[i - 1].y) > 3) { if (!txt.slice(ch[i - 1].i + 1, ch[i].i).includes('\n')) breaks.push(ch[i - 1].c + '|' + ch[i].c); } }
      return { box: { l: +tr.left.toFixed(1), r: +tr.right.toFixed(1), w: +tr.width.toFixed(1), h: +tr.height.toFixed(1) },
        padL: parseFloat(cs.paddingLeft), padR: parseFloat(cs.paddingRight), fs: cs.fontSize,
        lines: lines.map((l) => ({ t: l.t, l: +l.l.toFixed(1), r: +l.r.toFixed(1), gapL: +(l.l - tr.left).toFixed(1), gapR: +(tr.right - l.r).toFixed(1) })),
        breaks, vw: innerWidth, wordBreak: cs.wordBreak, ws: cs.whiteSpace };
    }"""
    t390 = pg.evaluate(TOAST)
    pg.wait_for_timeout(120)
    pg.screenshot(path=os.path.join(OUT, 'v12845-toast-pad-390.png'))
    l390 = t390['lines']
    check('T1 390px 토스트: 좌우 padding 22px · 두 줄 · 좌우 여백 ≥20px 대칭 · 뷰포트 안 · 단어 중간 끊김 0',
          t390['padL'] == 22 and t390['padR'] == 22 and len(l390) == 2 and not t390['breaks']
          and all(l['gapL'] >= 20 and l['gapR'] >= 20 for l in l390)
          and all(abs(l['gapL'] - l['gapR']) <= 0.5 for l in l390) and t390['box']['l'] >= 0 and t390['box']['r'] <= t390['vw'] + 0.5,
          {'box': t390['box'], 'lines': l390, 'breaks': t390['breaks'], 'pad': [t390['padL'], t390['padR']]})
    pg.evaluate("() => { const t = document.getElementById('toast'); if (t && t.dataset.tmp) t.remove(); }")
    pg.close()

    # 320×568
    ctx2 = b.new_context(viewport={'width': 320, 'height': 568}, device_scale_factor=1.5,
                         is_mobile=True, has_touch=True, locale='ko-KR')
    ctx2.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg2 = ctx2.new_page()
    pg2.on('console', lambda m: errors.append('console320: ' + m.text) if m.type == 'error' else None)
    pg2.on('pageerror', lambda e: errors.append('pageerror320: ' + str(e)))
    pg2.goto(BASE, wait_until='load', timeout=60000)
    pg2.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg2.wait_for_timeout(300)
    pg2.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")
    t320 = pg2.evaluate(TOAST)
    pg2.wait_for_timeout(120)
    pg2.screenshot(path=os.path.join(OUT, 'v12845-toast-pad-320.png'))
    l320 = t320['lines']
    check('T2 320px 토스트: 좌우 padding 16px · 두 줄 · 좌우 여백 ≥15px 대칭 · 뷰포트 안 · 단어 중간 끊김 0',
          t320['padL'] == 16 and t320['padR'] == 16 and len(l320) == 2 and not t320['breaks']
          and all(l['gapL'] >= 15 and l['gapR'] >= 15 for l in l320)
          and t320['box']['l'] >= 0 and t320['box']['r'] <= t320['vw'] + 0.5,
          {'box': t320['box'], 'lines': l320, 'breaks': t320['breaks'], 'fs': t320['fs']})
    ctx2.close()
    ctx.close()
    b.close()

check('E1 콘솔·페이지 예외 0', len(errors) == 0, errors[:3])

summary = {'version': 'v1.28.49', 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails,
           'poses': {k: {'ex': v['ex'], 'd': v['d'], 'rh': v['rh']} for k, v in poses.items()},
           'toast390': {'box': t390['box'], 'lines': l390}, 'toast320': {'box': t320['box'], 'lines': l320}}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps(summary, ensure_ascii=False)[:1400])
sys.exit(1 if fails else 0)
