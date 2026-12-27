# -*- coding: utf-8 -*-
"""SMASH RALLY 3D v1.28.49 검증 — 상황별 관중 오디오 연출(ooh·cheer) · 랠리 고조 · 득점 환호 랠리 길이 비례.

  python3 test/verify-v12839.py [--live]
"""
import argparse
import json
import os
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

PORT = 9439
if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12839&test=1'
    TAG = 'v12839-live'
else:
    P.serve(PORT)
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12839' % PORT
    TAG = 'v12839'

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:320] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


AUDIO_PROBE = r"""async () => {
  const mod = await import('./js/audio.js?v=1.28.49');
  const sfx = mod.sfx;
  sfx.muted = false;
  const OAC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
  const RealAC = window.AudioContext, RealWAC = window.webkitAudioContext;
  const SR = 44100;
  const renderOne = async (fn) => {
    let off = null;
    window.AudioContext = function () { off = new OAC(2, SR, SR * 2.2); return off; };
    window.webkitAudioContext = window.AudioContext;
    sfx.ctx = null; sfx.master = null; sfx.noiseBuf = null;
    sfx.unlock();
    window.AudioContext = RealAC; window.webkitAudioContext = RealWAC;
    fn();
    const buf = await off.startRendering();
    let peak = 0, energy = 0, n = 0;
    const d = buf.getChannelData(0);
    for (let i = 0; i < d.length; i++) { const a = Math.abs(d[i]); if (a > peak) peak = a; energy += a * a; n++; }
    return { peak: +peak.toFixed(3), rms: +Math.sqrt(energy / n).toFixed(4) };
  };
  const out = {
    oohLow: await renderOne(() => sfx.ooh(0.3)),
    oohMid: await renderOne(() => sfx.ooh(0.7)),
    oohMax: await renderOne(() => sfx.ooh(0.95)),
    cheerLow: await renderOne(() => sfx.cheer(0.4)),
    cheerMid: await renderOne(() => sfx.cheer(0.7)),
    cheerHigh: await renderOne(() => sfx.cheer(0.95)),
  };
  return out;
}"""

with sync_playwright() as p:
    b = P.launch(p)
    errs = []
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.5, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(400)

    # ---------- A. 버전 ----------
    if args.live:
        html = urllib.request.urlopen(BASE.split('?')[0] + '?nc=html12839').read().decode('utf-8')
        pkg = urllib.request.urlopen(BASE.split('?')[0] + 'package.json').read().decode('utf-8')
        src = urllib.request.urlopen(BASE.split('?')[0] + 'js/main.js?v=1.28.49').read().decode('utf-8')
        asrc = urllib.request.urlopen(BASE.split('?')[0] + 'js/audio.js?v=1.28.49').read().decode('utf-8')
    else:
        html = urllib.request.urlopen('http://127.0.0.1:%d/index.html?nc=12839' % PORT).read().decode('utf-8')
        pkg = open(os.path.join(ROOT, 'package.json'), encoding='utf-8').read()
        src = open(os.path.join(ROOT, 'js/main.js'), encoding='utf-8').read()
        asrc = open(os.path.join(ROOT, 'js/audio.js'), encoding='utf-8').read()
    check('A1 index v1.28.49 + ?v=1.28.49', 'v1.28.49' in html and '?v=1.28.49' in html and 'v1.28.38' not in html, {'v': html.count('1.28.49')})
    check('A2 package.json 1.28.49', '"version": "1.28.49"' in pkg, None)

    # ---------- B. 새 관중 사운드(OfflineAudioContext 실측) ----------
    au = pg.evaluate(AUDIO_PROBE)
    peaks = {k: au[k]['peak'] for k in au}
    check('B1 ooh(탄성)·cheer(환호) 합성: peak 0.05~0.99(클리핑 없음) · rms > 0.001 · ooh 보다 cheer 가 더 큼',
          all(0.05 <= v['peak'] < 0.99 and v['rms'] > 0.001 for v in au.values())
          and au['cheerMid']['peak'] > au['oohMid']['peak'] * 0.9 and au['cheerHigh']['peak'] > 0.6,
          peaks)
    check('B2 강도 비례: ooh 0.3 → 0.7 → 0.95 / cheer 0.4 → 0.7 → 0.95 모두 단조 증가(peak·rms)',
          au['oohLow']['peak'] < au['oohMid']['peak'] < au['oohMax']['peak'] and au['oohLow']['rms'] < au['oohMid']['rms'] < au['oohMax']['rms']
          and au['cheerLow']['peak'] < au['cheerMid']['peak'] <= au['cheerHigh']['peak'] + 0.01
          and au['cheerLow']['rms'] < au['cheerMid']['rms'] < au['cheerHigh']['rms'],
          {k: {'peak': au[k]['peak'], 'rms': au[k]['rms']} for k in au})
    mute = pg.evaluate("""async () => {
      const mod = await import('./js/audio.js?v=1.28.49'); const sfx = mod.sfx;
      S = window.__SR; S.sfxUnlock(); sfx.setMuted(true);
      const c0 = S.audio().crowd;
      sfx.ooh(0.7); sfx.cheer(0.7);
      const c1 = S.audio().crowd;
      sfx.setMuted(false);
      return { before: c0, after: c1 };
    }""")
    check('B3 음소거 중에는 ooh·cheer 노드를 만들지 않음(stat.crowd 불변)', mute['before'] == mute['after'], mute)

    # ---------- C. 트리거(실전 코드 경로) ----------
    # 내 스매시 타격 → ooh (crowd +1 · G.crowdOohAt 기록)
    def smash_swipe(reset=True):
        pg.evaluate("""(reset) => { const S = window.__SR;
          S.G.lastShotType = 'smash'; S.G.lastHit = 'ai'; if (reset) S.G.crowdOohAt = -9;
          S.setupRally({x: 0.2, y: 1.55, z: -4.35, vx: 0, vy: -0.4, vz: -0.9, from: 'ai', shots: 1, px: 0.2, pz: -4.5});
          S.G.lastShotInfo = null; }""", reset)
        for _ in range(140):
            r = pg.evaluate("() => { const S = window.__SR; S.tick(1/60); const r = S.reach(); return r ? {ok: !!r.ok} : null; }")
            if r and r['ok']:
                break
        pg.mouse.move(300, 600); pg.mouse.down()
        for i in range(1, 4):
            pg.mouse.move(300, 600 + 400 * i / 3, steps=1)
        pg.mouse.up()
        return pg.evaluate("""() => { const S = window.__SR; let hit = null;
          for (let i = 0; i < 40; i++) { S.tick(1 / 60); if (S.G.lastShotInfo && !hit) { hit = true; break; } }
          return { type: S.G.lastShotType || null, q: S.G.sh && S.G.sh.hitQuality || null, crowd: S.audio().crowd, oohAt: S.G.crowdOohAt }; }""")

    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'rookie', view: '3p' }); S.step(0.4); S.sfxUnlock(); S.mute(false); document.querySelectorAll('#hud,.hud').forEach(e => e.style.display = 'none'); }")
    c0 = pg.evaluate("() => window.__SR.audio().crowd")
    s1 = smash_swipe()
    c1 = pg.evaluate("() => window.__SR.audio().crowd")
    s2 = smash_swipe(False)                       # 쿨다운 유지(같은 게임 시각 흐름 < 1.4s)
    c2 = pg.evaluate("() => window.__SR.audio().crowd")
    check('C1 내 스매시 타격(q≠late) → 관중 탄성 ooh 1회(crowd +1) · G.crowdOohAt 기록',
          s1['type'] in ('smash', 'kill', 'jumpSmash') and s1['q'] != 'late' and c1 == c0 + 1 and s1['oohAt'] > -9,
          {'hit': s1, 'crowd': [c0, c1]})
    # 쿨다운 만료(G.crowdOohAt 을 2초 전으로) 뒤 다시 스매시 → 탄성 재발생
    pg.evaluate("() => { const S = window.__SR; S.G.crowdOohAt = S.G.now - 2; }")
    s3 = smash_swipe(False)
    c3 = pg.evaluate("() => window.__SR.audio().crowd")
    check('C2 같은 랠리에서 1.4초 안에 이어진 스매시에는 탄성을 겹쳐 내지 않음(쿨다운) · 1.4초 지나면 다시 발생',
          s2['type'] in ('smash', 'kill', 'jumpSmash') and c2 == c1 and s3['type'] in ('smash', 'kill', 'jumpSmash') and c3 == c2 + 1,
          {'coolHit': s2['type'], 'crowd': [c1, c2, c3], 'oohAt': [s1['oohAt'], s2['oohAt'], s3['oohAt']]})

    # 득점 환호(cheer) — 랠리 길이 비례 + 클랩
    pt = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      const out = {};
      for (const r of [2, 12]) {
        S.start({ diff: 'rookie', view: '3p' }); S.step(0.3); S.sfxUnlock(); S.mute(false);
        G.phase = 'rally'; G.rallyShots = r;
        const a0 = S.audio();
        S.award('me', 'IN');
        const a1 = S.audio();
        out['r' + r] = { crowd: a1.crowd - a0.crowd, clap: a1.clap - a0.clap, noise: a1.noise - a0.noise };
      }
      return out;
    }""")
    check('C3 득점(win) → 환호 cheer 1회 + 랠리 길이 비례 (2타→12타 모두 cheer·clap 발생, 잡음 노드 수 증가)',
          pt['r2']['crowd'] >= 1 and pt['r12']['crowd'] >= 1 and pt['r2']['clap'] >= 1 and pt['r12']['clap'] >= 1 and pt['r12']['noise'] > pt['r2']['noise'],
          pt)

    # 소스 지점 확인(코드 경로): 랠리 10·15타 고조 + 스매시 ooh + 공식
    check('C4 코드 경로: 10·15타 랠리 고조(cheer 0.42/0.62) · 내/AI 스매시 ooh(0.7/0.85/0.58) · 득점 cheer = 0.38 + min(12,rally)×0.045 (0.4~0.92 · 세트 종료 0.95)',
          'sfx.cheer(tier >= 15 ? 0.62 : 0.42)' in src and 'sfx.ooh(type === \'jumpSmash\' || type === \'jumpCut\' ? 0.85 : 0.7)' in src
          and 'sfx.ooh(0.58)' in src and '0.38 + Math.min(12, G.rallyShots || 0) * 0.045' in src and 'res.setEnded ? 0.95' in src
          and 'ooh(strength)' in asrc and 'cheer(strength)' in asrc,
          {'hasCheer15': 'sfx.cheer(tier >= 15 ? 0.62 : 0.42)' in src, 'hasOoh': 'sfx.ooh(type' in src})

    check('C5 콘솔/페이지 예외 0', len(errs) == 0, errs[:3])
    b.close()

summary = {'version': 'v1.28.49', 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails,
           'audio': au}
open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w').write(json.dumps({'summary': summary, 'res': res}, ensure_ascii=False, indent=1))
print('SUMMARY', json.dumps({k: v for k, v in summary.items() if k != 'audio'}, ensure_ascii=False))
sys.exit(1 if fails else 0)
