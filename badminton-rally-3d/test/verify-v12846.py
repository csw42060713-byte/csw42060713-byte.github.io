# -*- coding: utf-8 -*-
"""SMASH RALLY 3D v1.28.46 검증 — 야간 자세·스텝 집중 다듬기 2라운드:
봇 클리어 연타 마라톤 깨기(AI 클리어 연속 감지 → 스매시·드롭 전환 + 무리한 공격 실패 위험) ·
셔틀콕 밝은 배경(천장) 시인성 미세 개선(어두운 후광·테두리 링 강화).

  python3 test/verify-v12846.py [--live]
"""
import argparse
import json
import os
import sys
import urllib.request

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = ROOT + '/downloads'
ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

PORT = 9446
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12846&test=1'
    TAG = 'v12846-live'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12846' % PORT
    TAG = 'v12846'

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:420] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path):
    sep = '&' if '?' in path else '?'
    url = ORIGIN + path + (sep + 'nc=12846' if not path.startswith('http') else '')
    try:
        r = urllib.request.urlopen(url, timeout=30)
        return r.status, r.headers.get('Content-Type', ''), r.read()
    except urllib.error.HTTPError as e:
        return e.code, '', b''


# ================= 정적 파일 =================
st_i, _, html_b = get('index.html')
html = html_b.decode('utf-8', 'replace')
check('A1 index v1.28.46 + ?v=1.28.46 · 이전 ?v=1.28.45 없음',
      st_i == 200 and 'v1.28.46' in html and '?v=1.28.46' in html and '?v=1.28.45' not in html,
      {'http': st_i, 'n46': html.count('1.28.46')})
st_p, _, pkg_b = get('package.json')
check('A2 package.json 1.28.46', st_p == 200 and '"version": "1.28.46"' in pkg_b.decode('utf-8', 'replace'), {'http': st_p})
st_s, _, sw_b = get('sw.js')
sw = sw_b.decode('utf-8', 'replace')
check('A3 sw.js VERSION 1.28.46 · 캐시 smash-rally-3d-v1.28.46', st_s == 200 and "VERSION = '1.28.46'" in sw, {'http': st_s})

st_a, _, ai_b = get('js/ai.js')
ai = ai_b.decode('utf-8', 'replace')
st_m, _, mn_b = get('js/main.js')
mn = mn_b.decode('utf-8', 'replace')
check('A4 ai.js/main.js 소스: 클리어 연속 카운터(clearStreak) · boost 곡선 · 스매시·드롭 전환(smT/dropW) · attackRisk · main.js 공격 실패 위험 블록',
      'this.clearStreak = (ctx && ctx.shotKind === \'clear\')' in ai and 'const boost = this.clearStreak >= 3' in ai
      and 'const smT = Math.min(0.78' in ai and 'this.attackRisk = (boost > 0' in ai
      and 'const atkRisk = (!aiIron && opponent.attackRisk) ? opponent.attackRisk : 0;' in mn
      and 'this.clearStreak = 0; this.attackRisk = 0;' in ai,
      {'ai': st_a, 'main': st_m})

st_v, _, sh_b = get('js/shuttle.js')
shjs = sh_b.decode('utf-8', 'replace')
check('A5 shuttle.js setShadeBoost 강화: 후광 0.46 · 크기 0.178 · 테두리 링 0.74 · 링 크기 0.126 (v1.28.45: 0.38 · 0.168 · 0.62 · 0.115)',
      'this.shade.material.opacity = Math.min(0.70, 0.46 * kk)' in shjs and 'this.shade.scale.setScalar(0.178' in shjs
      and 'Math.min(0.92, 0.74 * (0.9 + 0.14 * kk))' in shjs and 'this.rimRing.scale.setScalar(0.126)' in shjs,
      {'shuttle': st_v})

# ================= 런타임 =================
errors = []
with sync_playwright() as p:
    b = P.launch(p)
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2.0,
                        is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errors.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(300)

    # ---- B. AI 구종 분포: 클리어 연속 전환 ----
    DIST = r"""() => {
      const S = window.__SR;
      S.start({ diff: 'elite', view: '3p' }); S.step(0.2);
      const opp = S.opp();
      const shuttle = { x: 0.5, y: 2.8, z: 3.8 };        // 뒤쪽 높은 공(점프 스매시 가능)
      const trial = (streakBefore, readK, shotKind, N) => {
        const c = {}; let risk = 0; opp.readK = readK;
        for (let i = 0; i < N; i++) {
          opp.clearStreak = streakBefore;
          const k = opp.pickSwingKind(shuttle, { shotKind });
          c[k] = (c[k] || 0) + 1;
          risk += opp.attackRisk || 0;
        }
        const o = {}; for (const k in c) o[k] = +(c[k] / N).toFixed(3);
        return { p: o, risk: +(risk / N).toFixed(3), style: opp.style.key };
      };
      const out = {};
      out.base = trial(0, 0.9, 'drive', 6000);          // 클리어 연속 아님 → 기존 확률
      out.streak3_elite = trial(2, 0.9, 'clear', 6000);
      out.streak3_rookie = trial(2, 0.12, 'clear', 6000);
      out.streak6_elite = trial(5, 0.9, 'clear', 6000); // 6타째(최대 전환)
      out.streak6_reset = trial(5, 0.9, 'drive', 6000); // 다른 구종 → 카운터 리셋·위험 0
      return out;
    }"""
    dist = pg.evaluate(DIST)
    b0 = dist['base']['p']
    check('B1 기본 분포 보존(연속 클리어 아님 · attacker): 스매시 0.385 · 드롭 0.16 · 클리어 0.455 ±0.03 · attackRisk 0',
          abs(b0.get('smash', 0) - 0.385) <= 0.03 and abs(b0.get('drop', 0) - 0.16) <= 0.03 and abs(b0.get('clear', 0) - 0.455) <= 0.03
          and dist['base']['risk'] == 0, dist['base'])
    s6 = dist['streak6_elite']
    check('B2 클리어 6타 연속(elite read .9): 스매시+드롭 ≥ 0.90 · 클리어 ≤ 0.03 · attackRisk ≥ 0.05 (v1.28.45: 스매시 .385/드롭 .16/클리어 .455)',
          s6['p'].get('smash', 0) + s6['p'].get('drop', 0) >= 0.90 and s6['p'].get('clear', 0) <= 0.03 and s6['risk'] >= 0.05,
          s6)
    s3e, s3r = dist['streak3_elite']['p'], dist['streak3_rookie']['p']
    e3 = s3e.get('smash', 0) + s3e.get('drop', 0); r3 = s3r.get('smash', 0) + s3r.get('drop', 0)
    check('B3 전환 강도 난이도 read 비례(3타째): elite 공격 비율 %.3f > rookie %.3f · 둘 다 기본(%.3f)보다 높음' % (e3, r3, b0.get('smash', 0) + b0.get('drop', 0)),
          e3 > r3 > (b0.get('smash', 0) + b0.get('drop', 0)) + 0.05 and dist['streak3_elite']['risk'] > 0 and dist['streak3_rookie']['risk'] > 0,
          {'elite': s3e, 'rookie': s3r})
    check('B4 연속이 끊기면(다른 구종 유입) 공격 위험 0 으로 리셋', dist['streak6_reset']['risk'] == 0, dist['streak6_reset'])

    # ---- B5. 실전: 클리어만 치는 봇 vs 선수(elite) — AI 타구 혼합·랠리 길이 ----
    MATCH = r"""() => {
      const S = window.__SR, G = S.G; const b = S.body();
      const clamp = (v, a, c) => Math.max(a, Math.min(c, v));
      S.start({ diff: 'elite', view: '3p' });
      const ai = {}; const rallies = []; let prevLog = 0, frames = 0, lastT = null, winner = null;
      while (frames < 60000) {
        frames++;
        if (G.phase === 'over') { winner = G.match.winner; break; }
        if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) S.serve('short');
        if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
          const gd = S.guide();
          if (gd && gd.on && gd.in !== false) S.pos(clamp(gd.x, -2.9, 2.9), clamp(gd.z - 0.35, -6.2, -1.15));
          const rr = S.reach();
          if (rr && rr.ok && !b.swingState && G.sh.y > 0.45 && G.sh.y < 2.9) S.swing({ type: 'clear', power: 0.9, aim: 0.45 });
        }
        S.tick(1 / 60);
        if (G.aiTarget && G.aiTarget !== lastT) { lastT = G.aiTarget; ai[G.aiTarget.type] = (ai[G.aiTarget.type] || 0) + 1; }
        if (G.log && G.log.length > prevLog) {
          for (let i = prevLog; i < G.log.length; i++) if (G.log[i].rally > 0) rallies.push(G.log[i].rally);
          prevLog = G.log.length;
        }
      }
      const tot = Object.values(ai).reduce((a, c) => a + c, 0) || 1;
      const atk = (ai.smash || 0) + (ai.drop || 0) + (ai.drive || 0);
      const avg = rallies.length ? rallies.reduce((a, c) => a + c, 0) / rallies.length : 0;
      return { ai, atkShare: +(atk / tot).toFixed(3), avgRally: +avg.toFixed(1), nPts: rallies.length, frames, winner,
               maxRally: rallies.length ? Math.max.apply(null, rallies) : 0 };
    }"""
    mt = pg.evaluate(MATCH)
    check('B5 실전(elite · 클리어만 치는 봇): AI 타구에 스매시·드롭·드라이브 비율 ≥ 40%% (%.0f%%) · 평균 랠리 ≤ 35타 (%.1f타, v1.28.45 60.9타) · 경기 종료 %s' %
          (mt['atkShare'] * 100, mt['avgRally'], mt['winner']),
          mt['atkShare'] >= 0.40 and mt['avgRally'] <= 35 and mt['winner'] == 'me' and mt['nPts'] >= 5,
          mt)

    # ---- C. 셔틀콕 시인성: 런타임 소재 값 + 밝은 천장 배경 1인칭 실측 ----
    VIS = r"""() => {
      const S = window.__SR;
      S.start({ diff: 'rookie', view: '1p' }); S.step(0.3);
      const scene = S.body().root.parent;
      let shade = null, rim = null, glow = null;
      scene.traverse((o) => {
        if (!o.isSprite || !o.material) return;
        const hex = o.material.color ? '#' + o.material.color.getHexString() : '';
        if (hex === '#123040') shade = o;
        else if (hex === '#ffffff' && o.material.blending === 2) glow = o;
        else if (hex === '#ffffff' && o.material.blending !== 2 && o.scale.x < 0.2) rim = o;
      });
      const out = { shade: shade ? { op: +shade.material.opacity.toFixed(3), scale: +shade.scale.x.toFixed(4) } : null,
                    rim: rim ? { op: +rim.material.opacity.toFixed(3), scale: +rim.scale.x.toFixed(4) } : null,
                    glow: glow ? { op: +glow.material.opacity.toFixed(2) } : null };
      S.setupRally({ x: 0.6, y: 3.6, z: 2.0, vx: -0.4, vy: 1.5, vz: -5.2, from: 'ai', shots: 3, px: 0.2, pz: -3.0 });
      S.G.guide.on = true; S.G.guideLive = -1e9;
      let g = 0; while (S.G.sh.z >= 0.0 && g < 140) { S.tick(1 / 60); g++; }
      for (let i = 0; i < 3; i++) S.tick(1 / 60);
      S.render();
      const sh = S.state().sh; out.proj = S.proj(sh.x, sh.y, sh.z); out.sh = sh;
      return out;
    }"""
    vis = pg.evaluate(VIS)
    pg.wait_for_timeout(60)
    shot1p = OUT + '/v12846-vis-%s-1p-high.png' % TAG
    pg.screenshot(path=shot1p)
    check('C1 셔틀뷰 런타임: 체육관 기준 shade opacity 0.46 · scale 0.2136 · rimRing opacity 0.77 · scale 0.126 (v1.28.45: 0.38 · 0.2016 · 0.6448 · 0.115)',
          vis['shade'] is not None and abs(vis['shade']['op'] - 0.46) <= 0.005 and abs(vis['shade']['scale'] - 0.2136) <= 0.002
          and vis['rim'] is not None and abs(vis['rim']['op'] - 0.7696) <= 0.005 and abs(vis['rim']['scale'] - 0.126) <= 0.001,
          vis)

    def dark_stats(path, proj):
        im = Image.open(path).convert('RGB')
        W, H = im.size
        X = (proj['x'] + 1) / 2 * W; Y = (1 - proj['y']) / 2 * H
        px = []
        for x in range(int(X) - 30, int(X) + 30):
            for y in range(int(Y) - 30, int(Y) + 30):
                r, g, b2 = im.getpixel((x, y)); px.append((r + g + b2) / 3)
        px.sort(); n = len(px)
        return {'med': round(px[n // 2]), 'p02': round(px[int(n * 0.02)]), 'dark190': sum(1 for q in px if q < 190), 'dark150': sum(1 for q in px if q < 150)}

    ds = dark_stats(shot1p, vis['proj'])
    check('C2 1인칭 고공 셔틀(천장 배경) 실측: 주변 어두운 픽셀(<190) %d개 ≥ 750 · 짙은(<150) %d개 ≥ 120 · p02 %d (v1.28.45: 633 · 0 · 163)' %
          (ds['dark190'], ds['dark150'], ds['p02']),
          ds['dark190'] >= 750 and ds['dark150'] >= 120 and ds['p02'] <= 150, ds)

    # 3인칭 프레임도 캡처 (시트용)
    pg.evaluate("""() => { const S = window.__SR;
      S.start({ diff: 'mid', view: '3p' }); S.step(0.3);
      S.setupRally({ x: 0.6, y: 3.6, z: 2.0, vx: -0.4, vy: 1.5, vz: -5.2, from: 'ai', shots: 3, px: 0.3, pz: -3.3 });
      S.G.guide.on = true; S.G.guideLive = -1e9;
      let g = 0; while (S.G.sh.z >= 0.0 && g < 140) { S.tick(1 / 60); g++; }
      for (let i = 0; i < 17; i++) S.tick(1 / 60);
      S.render(); }""")
    pg.wait_for_timeout(60)
    shot3p = OUT + '/v12846-vis-%s-3p-mid.png' % TAG
    pg.screenshot(path=shot3p)

    # 시트: 1인칭·3인칭 + 확대 크롭
    a = Image.open(shot1p).convert('RGB').resize((390, 844), Image.LANCZOS)
    c = Image.open(shot3p).convert('RGB').resize((390, 844), Image.LANCZOS)
    im1 = Image.open(shot1p).convert('RGB')
    X = (vis['proj']['x'] + 1) / 2 * im1.size[0]; Y = (1 - vis['proj']['y']) / 2 * im1.size[1]
    zoom = im1.crop((int(X) - 90, int(Y) - 90, int(X) + 90, int(Y) + 90)).resize((390, 390), Image.LANCZOS)
    sheet = Image.new('RGB', (390 * 3, 844), (16, 18, 22))
    sheet.paste(a, (0, 0)); sheet.paste(c, (390, 0)); sheet.paste(zoom, (780, 0))
    sheet.save(OUT + '/v12846-rally-visibility.png')

    ctx.close()
    b.close()

check('E1 콘솔·페이지 예외 0', len(errors) == 0, errors[:3])

summary = {'version': 'v1.28.46', 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails,
           'dist': {k: v for k, v in dist.items()}, 'match': mt, 'vis': {'shade': vis['shade'], 'rim': vis['rim'], 'dark': ds}}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps(summary, ensure_ascii=False)[:1500])
sys.exit(1 if fails else 0)
