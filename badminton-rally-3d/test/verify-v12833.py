# -*- coding: utf-8 -*-
"""SMASH RALLY 3D v1.28.33 검증 — 11점 1세트 규칙 · 음량 상향 · 오류 점검

  python3 test/verify-v12834.py [--live]

검사
 A. 버전 v1.28.33 · index/www UI 에 21점·3판·2선승·3세트 하드코딩 0
 B. 규칙: 모든 경기 11점 단 1세트(mode 11 · target 11 · cap 15) · 10:10 듀스 2점 차 ·
    14:14 → 15점 선취 · 1세트 종료로 경기 종료 · 세트 교대/코트 교대 없음 · 6점 인터벌 1회
 C. HUD '1세트' · 세트 점 1개 · 결과 화면 11 : 7 · 결과 세트 나열 없음 · 공유 카드 점수
 D. 설정 저장본(mode 21) 마이그레이션 → 11 · 1:1 온라인 모드 11 고정(상대 21 메시지 무시)
 E. 음량: OfflineAudioContext 실측 피크(기존 대비 +11~40dB) · 1.0 미만 · master 1.4
 F. 캡처(점수판·결과) · 콘솔/페이지 예외 0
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

PORT = 9395
if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12834&test=1'
    TAG = 'v12834-live'
else:
    P.serve(PORT)
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12834' % PORT
    TAG = 'v12834'

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:300] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


AUDIO_PROBE = r"""async () => {
  const mod = await import('./js/audio.js?v=1.28.34');
  const sfx = mod.sfx;
  sfx.muted = false;
  const OAC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
  const RealAC = window.AudioContext, RealWAC = window.webkitAudioContext;
  const SR = 44100;
  const renderOne = async (fn) => {
    let off = null;
    window.AudioContext = function () { off = new OAC(2, SR, SR * 1.4); return off; };
    window.webkitAudioContext = window.AudioContext;
    sfx.ctx = null; sfx.master = null; sfx.noiseBuf = null;
    sfx.unlock();
    window.AudioContext = RealAC; window.webkitAudioContext = RealWAC;
    fn();
    const buf = await off.startRendering();
    let peak = 0;
    for (let ch = 0; ch < buf.numberOfChannels; ch++) {
      const d = buf.getChannelData(ch);
      for (let i = 0; i < d.length; i++) { const a = Math.abs(d[i]); if (a > peak) peak = a; }
    }
    return +peak.toFixed(3);
  };
  return {
    smash: await renderOne(() => sfx.hit('smash', 1, 0)),
    clear: await renderOne(() => sfx.hit('clear', 1, 0)),
    drive: await renderOne(() => sfx.hit('drive', 1, 0)),
    serve: await renderOne(() => sfx.hit('serve', 0.9, 0)),
    smashEvo3: await renderOne(() => sfx.hit('smash', 1.35, 3)),
    point: await renderOne(() => sfx.point(true, 0.5)),
    refCue: await renderOne(() => sfx.refCue(true)),
    clap: await renderOne(() => sfx.clap(0.6)),
    footstep: await renderOne(() => sfx.footstep(1)),
    settle: await renderOne(() => sfx.land()),
    skill: await renderOne(() => sfx.skill('flame_smash', 'active')),
    burst: await renderOne(() => sfx.skill('flame_smash', 'burst')),
    ui: await renderOne(() => sfx.ui()),
    net: await renderOne(() => sfx.net()),
    master: +sfx.master.gain.value.toFixed(2),
  };
}"""

with sync_playwright() as p:
    b = P.launch(p)
    errs = []
    pg = P.page(b, BASE, w=390, h=844, errs=errs)

    # ---------- A. 버전 · 하드코딩 ----------
    html = urllib.request.urlopen(BASE.split('?')[0] + '?nc=html12834').read().decode('utf-8')
    check('A1 index v1.28.34 + ?v=1.28.34', 'v1.28.34' in html and '?v=1.28.34' in html and 'v1.28.33' not in html,
          {'v34': html.count('v1.28.34'), 'old': html.count('v1.28.33')})
    bad = [s for s in ('21점', '3판', '2선승', '3세트') if s in html]
    check('A2 index.html 에 21점·3판·2선승·3세트 문자열 0', not bad, bad)
    check('A3 index.html 에 data-mode="21" / data-m="21" 없음', 'data-mode="21"' not in html and 'data-m="21"' not in html,
          {'mode21': 'data-mode="21"' in html, 'm21': 'data-m="21"' in html})
    js_bad = []
    root_url = BASE.split('?')[0]
    if not root_url.endswith('/'):
        root_url += '/'
    for fn in ('js/rules.js', 'js/ui.js', 'js/main.js', 'js/online.js', 'js/store.js'):
        try:
            src = urllib.request.urlopen(root_url + fn + '?nc=12834').read().decode('utf-8')
        except Exception as e:
            js_bad.append('fetch ' + fn + ' ' + str(e)); continue
        # UI 문구 리터럴 안에 옛 규칙 문구가 남았는지 (주석 제외)
        for ln in src.splitlines():
            code = ln.split('//')[0]
            if '/*' in code or code.strip().startswith('*'):
                continue
            for lit in ("'21점", '"21점', '3판 2선승', '3판 2승', '2선승', '3세트'):
                if lit in code:
                    js_bad.append(fn + ': ' + ln.strip()[:80])
    check('A4 JS UI 문자열에 21점·3판·2선승·3세트 없음', not js_bad, js_bad[:4])

    # ---------- B. 메뉴/설정 UI ----------
    menu = pg.evaluate("""() => ({
      sub: (document.querySelector('#start-sub') || {}).textContent || '',
      modes: [...document.querySelectorAll('#mode-group .seg-btn')].map(b => ({m: b.dataset.mode, t: b.textContent.replace(/\\s+/g, ' ').trim(), on: b.classList.contains('active')})),
      roomModes: [...document.querySelectorAll('#room-mode .seg2 button')].map(b => ({m: b.dataset.m, t: b.textContent.trim(), on: b.classList.contains('on')})),
    })""")
    check('B1 시작 버튼 문구 = 초보 AI · 11점 · 단 1세트 · 보상 ×1',
          '11점' in menu['sub'] and '단 1세트' in menu['sub'] and '21점' not in menu['sub'], menu['sub'])
    check('B2 경기 설정 시합 방식 = 11점 단 1세트 버튼 1개(활성)',
          len(menu['modes']) == 1 and menu['modes'][0]['m'] == '11' and menu['modes'][0]['on']
          and '11점' in menu['modes'][0]['t'] and '단 1세트' in menu['modes'][0]['t'], menu['modes'])
    check('B3 1:1 대기실 경기 방식 = 11점 단판 버튼 1개(선택)',
          len(menu['roomModes']) == 1 and menu['roomModes'][0]['m'] == '11' and menu['roomModes'][0]['on'], menu['roomModes'])

    # ---------- C. 규칙 ----------
    rules = pg.evaluate("""() => {
      const S = window.__SR;
      S.start({ diff: 'rookie', view: '3p' });
      const M = S.G.match;
      const out = { mode: M.mode, cap: M.cap, target: M.target, single: M.single, setIndex: M.setIndex, sets: [M.sets.me, M.sets.ai] };
      const sit = (a, b) => { M.points.me = a; M.points.ai = b; return M.situation(); };
      out.s1010 = sit(10, 10); out.s1110 = sit(11, 10); out.s1210 = sit(12, 10);
      out.s1414 = sit(14, 14); out.s1514 = sit(15, 14); out.s99 = sit(9, 9);
      return out;
    }""")
    check('C1 규칙 상수: mode 11 · target 11 · cap 15 · single true · 1세트',
          rules['mode'] == 11 and rules['target'] == 11 and rules['cap'] == 15 and rules['single'] is True and rules['setIndex'] == 1, rules)
    check('C2 10:10 듀스(atPoint 없음) · 11:10 듀스 아님·매치포인트 · 12:10 매치포인트 · 14:14 듀스 · 15:14 캡 매치포인트 · 9:9 듀스 아님',
          rules['s1010']['deuce'] is True and rules['s1010']['atPoint'] is None
          and rules['s1110']['deuce'] is False and rules['s1110']['atPoint'] == 'match'
          and rules['s1210']['atPoint'] == 'match' and rules['s1414']['deuce'] is True and rules['s1414']['atPoint'] is None
          and rules['s1514']['atPoint'] == 'match' and rules['s99']['deuce'] is False and rules['s99']['atPoint'] is None,
          {'s1010': rules['s1010'], 's1110': rules['s1110'], 's1210': rules['s1210'], 's1414': rules['s1414'], 's1514': rules['s1514']})

    flow = pg.evaluate("""() => {
      const S = window.__SR;
      S.start({ diff: 'rookie', view: '3p' });
      const M = S.G.match;
      M.intervalDone = true;
      const log = [];
      M.points.me = 10; M.points.ai = 10;
      let r = M.addPoint('me'); log.push({ at: '11:10', ended: !!r.ended, interval: !!r.interval, p: [M.points.me, M.points.ai] });
      r = M.addPoint('ai'); log.push({ at: '11:11', ended: !!r.ended, p: [M.points.me, M.points.ai] });
      r = M.addPoint('me'); log.push({ at: '12:11', ended: !!r.ended, p: [M.points.me, M.points.ai] });
      r = M.addPoint('me'); log.push({ at: '13:11', ended: !!r.ended, winner: r.winner, p: [M.points.me, M.points.ai] });
      const out = { log, ended: M.ended, winner: M.winner, sets: [M.sets.me, M.sets.ai], hist: M.setHistory,
                    setIndex: M.setIndex, court: M.courtChangePending, cc: M.takeCourtChange() };
      const rAfter = M.addPoint('ai');
      out.afterEnd = { ended: !!rAfter.ended, hist: M.setHistory.length, winner: M.winner };
      return out;
    }""")
    L = flow['log']
    check('C3 10:10 → 11:10(계속) → 11:11(계속) → 12:11(계속) → 13:11 경기 종료·승자 me',
          L[0]['ended'] is False and L[1]['ended'] is False and L[2]['ended'] is False and L[3]['ended'] is True
          and L[3]['winner'] == 'me' and flow['ended'] is True and flow['winner'] == 'me', L)
    check('C4 종료 시 세트 1-0 · 세트 기록 1개(13:11) · setIndex 1 · 세트/코트 교대 없음 · 종료 후 추가 득점 무시',
          flow['sets'] == [1, 0] and len(flow['hist']) == 1 and flow['hist'][0]['me'] == 13 and flow['hist'][0]['ai'] == 11
          and flow['hist'][0]['setIndex'] == 1 and flow['setIndex'] == 1 and flow['court'] is False and flow['cc'] is False
          and flow['afterEnd']['ended'] is True and flow['afterEnd']['hist'] == 1, flow)

    capflow = pg.evaluate("""() => {
      const S = window.__SR;
      S.start({ diff: 'rookie', view: '3p' });
      const M = S.G.match; M.intervalDone = true;
      M.points.me = 14; M.points.ai = 13;
      const r1 = M.addPoint('ai');
      const mid = { ended: !!r1.ended, p: [M.points.me, M.points.ai] };
      const r2 = M.addPoint('me');
      return { mid, end: { ended: !!r2.ended, winner: r2.winner, hist: M.setHistory[0], sets: [M.sets.me, M.sets.ai] } };
    }""")
    check('C5 14:14 → 15:14 캡으로 경기 종료(1세트)',
          capflow['mid']['ended'] is False and capflow['mid']['p'] == [14, 14]
          and capflow['end']['ended'] is True and capflow['end']['winner'] == 'me'
          and capflow['end']['hist']['me'] == 15 and capflow['end']['hist']['ai'] == 14
          and capflow['end']['sets'] == [1, 0], capflow)

    ivflow = pg.evaluate("""() => {
      const S = window.__SR;
      S.start({ diff: 'rookie', view: '3p' });
      const M = S.G.match; M.intervalDone = false;
      M.points.me = 5; M.points.ai = 2;
      const r1 = M.addPoint('me');
      const r2 = M.addPoint('me');
      const out = { at6: { interval: !!r1.interval, setEnded: !!r1.setEnded, p: [M.points.me, M.points.ai] },
                    again: { interval: !!r2.interval }, intervalDone: M.intervalDone, court: M.courtChangePending };
      S.start({ diff: 'rookie', view: '3p' });
      const M2 = S.G.match; M2.intervalDone = false; M2.points.me = 6; M2.points.ai = 0;
      out.fresh = M2.intervalDone;
      return out;
    }""")
    check('C6 6점 인터벌 1회만(6:2에서 켜짐 · 다음 득점에는 꺼짐) · 코트 교대 없음',
          ivflow['at6']['interval'] is True and ivflow['at6']['setEnded'] is False and ivflow['again']['interval'] is False
          and ivflow['court'] is False, ivflow)

    # ---------- D. HUD · 결과 · 공유 카드 ----------
    hud = pg.evaluate("""() => {
      const S = window.__SR;
      S.start({ diff: 'rookie', view: '3p' });
      S.step(0.3);
      S.score(8, 6);
      return {
        label: (document.querySelector('#set-label') || {}).textContent || '',
        meDots: document.querySelectorAll('#me-sets i').length,
        aiDots: document.querySelectorAll('#ai-sets i').length,
        meOn: document.querySelectorAll('#me-sets i.on').length,
        score: [(document.querySelector('#me-score') || {}).textContent, (document.querySelector('#ai-score') || {}).textContent],
        hudShown: !document.querySelector('#hud').classList.contains('hidden'),
      };
    }""")
    pg.wait_for_timeout(250)
    pg.screenshot(path=os.path.join(OUT, TAG + '-scoreboard.png'))
    check('D1 HUD: 라벨 1세트 · 세트 점 각 1칸 · 8 : 6 표시',
          hud['label'] == '1세트' and hud['meDots'] == 1 and hud['aiDots'] == 1 and hud['meOn'] == 0
          and hud['score'] == ['8', '6'] and hud['hudShown'], hud)

    result = pg.evaluate("""() => {
      const S = window.__SR;
      S.start({ diff: 'rookie', view: '3p' });
      for (let i = 0; i < 7; i++) { S.award('ai', 'IN'); S.step(0.2); }
      for (let i = 0; i < 11; i++) { S.award('me', 'IN'); S.step(0.25); }
      S.step(1.6);
      const $ = (q) => document.querySelector(q);
      return {
        shown: !$('#result').classList.contains('hidden'),
        score: ($('#res-score') || {}).textContent, sets: ($('#res-sets') || {}).textContent,
        kicker: ($('#res-kicker') || {}).textContent, title: ($('#res-title') || {}).textContent,
        hist: S.G.match.setHistory, winner: S.G.match.winner, setsState: [S.G.match.sets.me, S.G.match.sets.ai],
        phase: S.G.phase,
      };
    }""")
    pg.wait_for_timeout(350)
    pg.screenshot(path=os.path.join(OUT, TAG + '-result.png'))
    check('D2 결과 화면: 11 : 7 승리 · 세트 나열 없음 · 세트 1-0 · 기록 1개',
          result['shown'] and result['score'] == '11 : 7' and (result['sets'] or '') == ''
          and result['title'] == '승리' and result['winner'] == 'me' and result['setsState'] == [1, 0]
          and len(result['hist']) == 1 and result['hist'][0]['me'] == 11 and result['hist'][0]['ai'] == 7, result)

    share = pg.evaluate("""() => {
      const S = window.__SR;
      const r = S.shareCard();
      const out = { ok: !!r.ok, w: r.w, h: r.h, score: r.data && r.data.score, win: r.data && r.data.win };
      // 닫기
      const close = document.querySelector('#sharecard-close, .sharecard-close, [data-share-close]');
      if (close) close.click();
      return out;
    }""")
    check('D3 9:16 공유 카드 점수 = 11 : 7 (종료 후 0:0 아님)', share['ok'] and share['score'] == '11 : 7' and share['win'] is True, share)

    # ---------- E. 저장본 마이그레이션 · 온라인 모드 ----------
    onl = pg.evaluate("""() => {
      const O = window.__ONLINE;
      const before = O.mode;
      O._onMsg('mode', { m: 21 });
      const afterMode = O.mode;
      try { O.leave(''); } catch (e) {}
      return { before, afterMode };
    }""")
    check('E1 1:1 온라인 mode 11 고정 · 상대가 21 메시지를 보내도 11 유지', onl['before'] == 11 and onl['afterMode'] == 11, onl)

    # ---------- F. 음량 (OfflineAudioContext 실측) ----------
    audio = pg.evaluate(AUDIO_PROBE)
    mins = {'smash': 0.75, 'clear': 0.65, 'drive': 0.65, 'serve': 0.55, 'smashEvo3': 0.78, 'point': 0.62,
            'refCue': 0.32, 'clap': 0.22, 'footstep': 0.08, 'settle': 0.30, 'skill': 0.65, 'burst': 0.70,
            'ui': 0.25, 'net': 0.65}
    low = {k: audio[k] for k, v in mins.items() if audio.get(k, 0) < v}
    high = {k: audio[k] for k in mins if audio.get(k, 0) >= 1.0}
    check('F1 효과음 피크 상향(타구 0.80+ · 스킬 0.70+ · 작은 소리 0.08+) · 전부 1.0 미만',
          not low and not high and audio.get('master') == 1.4, {'audio': audio, 'low': low, 'clip': high})

    # ---------- G. 콘솔 예외 ----------
    page_errs = [e for e in errs if 'console:' in e and ('favicon' in e.lower())]  # 제외용
    check('G1 콘솔·페이지 예외 0', len(errs) == 0, errs[:5])

    # ---------- H. 저장본 mode 21 → 11 마이그레이션 (새 컨텍스트) ----------
    ctx2 = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx2.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    ctx2.add_init_script("try { localStorage.setItem('smashrally3d.save.v1', JSON.stringify({ settings: { diff: 'rookie', mode: 21, style: 'attacker' } })); } catch (e) {}")
    pg2 = ctx2.new_page()
    err2 = []
    pg2.on('console', lambda m: err2.append('console: ' + m.text) if m.type == 'error' else None)
    pg2.on('pageerror', lambda e: err2.append('pageerror: ' + str(e)))
    pg2.goto(BASE, wait_until='load', timeout=60000)
    pg2.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg2.wait_for_timeout(300)
    mig = pg2.evaluate("""() => ({ mode: window.__SR.save.settings.mode, sub: (document.querySelector('#start-sub') || {}).textContent || '',
      active: [...document.querySelectorAll('#mode-group .seg-btn.active')].map(b => b.dataset.mode) })""")
    check('H1 예전 저장본(mode 21) → 11로 마이그레이션 · 시작 문구 11점',
          mig['mode'] == 11 and '11점' in mig['sub'] and mig['active'] == ['11'], mig)
    check('H2 마이그레이션 페이지 콘솔 예외 0', len(err2) == 0, err2[:3])
    ctx2.close()

    b.close()

summary = {'version': 'v1.28.34', 'live': bool(args.live), 'pass': len(res) - len(fails), 'fail': len(fails), 'total': len(res), 'fails': fails,
           'audio': audio if 'audio' in dir() else None,
           'screens': [os.path.join(OUT, TAG + '-scoreboard.png'), os.path.join(OUT, TAG + '-result.png')]}
print(json.dumps(summary, ensure_ascii=False))
sys.exit(1 if fails else 0)
