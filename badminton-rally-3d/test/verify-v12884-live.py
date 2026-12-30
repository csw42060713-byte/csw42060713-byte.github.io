# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.84 — 실시간 rAF(프리즈 없음) 로비 톡! 모션 · 인게임 스윙 재점검

  · 실제 프로덕션 경로(비 TESTMODE)로 부팅해 rAF 가 살아 있는 상태에서
    ① 사용자가 로비 캐릭터를 실제 마우스 클릭으로 탭 → 톡! 반응 4종(하린/시우)이
       게임 시간 기준으로 얼마나 오래 또렷하게 유지되는지(frame 별 샘플러)와 자세 차이를 측정
    ② 실제 플레이 카메라(3인칭)에서 스매시·클리어·드롭·헤어핀·백핸드 스매시를 때려
       프레임별 자세(손·라켓·몸통) 차이를 측정 + 피크 캡처

  python3 test/verify-v12884-live.py --part lobby --who siwoo
  python3 test/verify-v12884-live.py --part lobby --who harin
  python3 test/verify-v12884-live.py --part swings
  (--url 로 라이브 https://csw42060713-byte.github.io/court-smash/ 도 측정 가능 · 기본은 로컬 dist)
"""
import argparse
import http.server
import json
import os
import socketserver
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
from PIL import Image, ImageDraw, ImageFont

try:
    KFONT = ImageFont.truetype('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', 16)
except Exception:
    KFONT = None

ap = argparse.ArgumentParser()
ap.add_argument('--part', default='lobby', choices=['lobby', 'swings'])
ap.add_argument('--who', default='siwoo', choices=['siwoo', 'harin'])
ap.add_argument('--url', default=None)
ap.add_argument('--dir', default='/workspace/work/court-smash-dist')
ap.add_argument('--port', type=int, default=9571)
ap.add_argument('--tag', default='local')
a = ap.parse_args()

OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch84/live'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

URL = a.url or 'https://csw42060713-byte.github.io/court-smash/'
server = None
if not a.url:
    socketserver.ThreadingTCPServer.allow_reuse_address = True

    class Srv(socketserver.ThreadingTCPServer):
        daemon_threads = True

    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    server = Srv(('127.0.0.1', a.port), lambda *args, **k: Q(*args, directory=a.dir, **k))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    URL = 'http://127.0.0.1:%d/?live=84&nc=%s' % (a.port, a.tag)

res, fails = [], []
T0 = time.time()


def el():
    return '[t=%.0fs]' % (time.time() - T0)


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(el() + (' PASS ' if ok else ' FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True)[:540] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


ERG = lambda errs: [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver Message' not in e and 'KHR_parallel_shader_compile' not in e]

INIT = r"""
window.__LT = [];
try { new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__LT.push([Math.round(e.startTime), Math.round(e.duration)]); }).observe({ entryTypes: ['longtask'] }); } catch (e) {}
/* v1.28.84 라이브 샘플러 — rAF 프리즈 없이 프레임마다 로비 반응 상태를 기록 */
window.__LIVE_SAMPLER = (function () {
  var rows = [], on = false, raf = 0;
  function loop() {
    raf = requestAnimationFrame(loop);
    if (!on) return;
    var S = window.__SR; if (!S || !S.body) return;
    var b = S.body(); var V = S.vrm(); var a = b.lobbyA;
    var row = { w: Math.round(performance.now()), fr: S.G.lobbyFrames || 0, id: a ? a.id : null, t: a ? +a.t.toFixed(3) : -1, dur: a ? a.dur : 0, blend: 0 };
    if (a) {
      var inK = Math.min(1, a.t / 0.14);
      var holdEnd = Math.max(0.34, a.dur - 0.35);
      var outK = a.t > holdEnd ? Math.min(1, (a.t - holdEnd) / 0.35) : 0;
      row.blend = +Math.max(0, inK - outK).toFixed(3);
    }
    if (V && V.bones && V.bones.rightHand) {
      b.root.updateMatrixWorld(true);
      var rel = function (o) { var v = o.getWorldPosition(o.position.clone()); b.root.worldToLocal(v); return [+v.x.toFixed(3), +v.y.toFixed(3), +v.z.toFixed(3)]; };
      row.rh = rel(V.bones.rightHand); row.lh = rel(V.bones.leftHand); row.head = rel(V.bones.head);
      if (V.racketHead) row.rk = rel(V.racketHead);
      try { var st = V.state(); row.rkVis = st.racketVisible; } catch (e) {}
      row.hidden = !!b.racketHidden;
    }
    rows.push(row);
  }
  requestAnimationFrame(loop);
  return { start: function () { rows = []; on = true; }, stop: function () { on = false; return rows; }, rows: function () { return rows; } };
})();
/* v1.28.84 라이브 스윙 샘플러 — 인게임 rAF 프레임마다 스윙 자세를 기록 */
window.__SW_SAMPLER = (function () {
  var rows = [], on = false, raf = 0;
  function loop() {
    raf = requestAnimationFrame(loop);
    if (!on) return;
    var S = window.__SR; if (!S || !S.body) return;
    var b = S.body(); var sw = b.swingState; var V = S.vrm();
    var row = { w: Math.round(performance.now()), ph: S.G.phase, type: sw ? sw.type : null, bh: !!(sw && sw.backhand), t: sw ? +sw.t.toFixed(3) : -1, dur: sw ? sw.dur : 0, p: sw ? +(sw.t / sw.dur).toFixed(3) : -1,
      bodyY: +(b.body ? b.body.position.y : 0).toFixed(3), lean: +(b.lean || 0).toFixed(3) };
    if (b._swVar) { var v = b._swVar; row.dip = +(v.dip || 0).toFixed(4); row.crunch = +(v.crunch || 0).toFixed(4); row.twist = +(v.twist || 0).toFixed(3); }
    if (V && V.bones && V.bones.rightHand) {
      b.root.updateMatrixWorld(true);
      var rel = function (o) { var p = o.getWorldPosition(o.position.clone()); b.root.worldToLocal(p); return [+p.x.toFixed(3), +p.y.toFixed(3), +p.z.toFixed(3)]; };
      row.rh = rel(V.bones.rightHand); row.lh = rel(V.bones.leftHand); row.head = rel(V.bones.head);
      if (V.racketHead) row.rk = rel(V.racketHead);
    }
    rows.push(row);
  }
  requestAnimationFrame(loop);
  return { start: function () { rows = []; on = true; }, stop: function () { on = false; return rows; }, rows: function () { return rows; } };
})();
"""


def boot(p, tag='L'):
    br = P.launch(p)
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    ctx.add_init_script(INIT)
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console: ' + m.text[:180]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:180]))
    t0 = time.time()
    pg.goto(URL, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=45000)
    t_hidden = round(time.time() - t0, 2)
    pg.wait_for_function("() => { try { return window.__SR.vrmState().status === 'ready'; } catch (e) { return false; } }", timeout=20000)
    pg.wait_for_timeout(400)
    return br, ctx, pg, errs, t_hidden


def perf(pg):
    return pg.evaluate("""() => { const pf = window.__SR_PERF || {}; const n = (performance.getEntriesByType('navigation') || [])[0];
      const lt = window.__LT || [];
      return { firstByte: n ? Math.round(n.responseStart) : 0, bootAt: pf.bootAt, vrmReadyAt: pf.vrmReadyAt, vrmVisibleAt: pf.vrmVisibleAt,
        warmDoneAt: pf.warmDoneAt, splashClosedAt: pf.splashClosedAt || (window.__SPLASH && window.__SPLASH.closedAt) || 0,
        splashHiddenAt: (window.__SPLASH && window.__SPLASH.hiddenAt) || 0, lobbyOpenAt: pf.lobbyOpenAt, firstFrameAt: pf.firstFrameAt,
        maxLT: lt.reduce((m, e) => Math.max(m, e[1]), 0), lt3s: lt.filter(e => e[1] > 3000).length, lt: lt.slice(0, 8),
        phases: (pf.phases || []).map(x => [x.name, x.ms, x.at]) }; }""")


def find_click_pt(pg):
    return pg.evaluate("""() => {
      const mc = document.querySelector('#menu .menu-center'); if (!mc) return null;
      const r = mc.getBoundingClientRect();
      const cands = [];
      for (let y = Math.max(r.top + 10, 150); y <= Math.min(r.bottom - 4, innerHeight * 0.52); y += 6)
        for (let x = 130; x <= innerWidth - 130; x += 6) {
          const el = document.elementFromPoint(x, y); if (!el) continue;
          if (!el.closest('#menu .menu-center')) continue;
          if (el.closest('button, a, .lc-chip, input, select')) continue;
          cands.push([x, y]);
        }
      return cands.length ? cands[Math.floor(cands.length / 2)] : null;
    }""")


def sig(row):
    if not row:
        return None
    return {'rh': row.get('rh'), 'lh': row.get('lh'), 'head': row.get('head'), 'rk': row.get('rk'), 'hidden': row.get('hidden'), 'rkVis': row.get('rkVis')}


def d3(a_, b_):
    return round(((a_[0] - b_[0]) ** 2 + (a_[1] - b_[1]) ** 2 + (a_[2] - b_[2]) ** 2) ** 0.5, 3)


def analyze(rows, rid):
    act = [r for r in rows if r.get('id') == rid]
    if not act:
        return None
    first_w = act[0]['w']
    last_w = act[-1]['w']
    peak = [r for r in act if r['blend'] >= 0.98]
    vis = [r for r in act if r['blend'] >= 0.5]
    # 게임 시간 기준 지속
    hold = round(peak[-1]['t'] - peak[0]['t'], 2) if len(peak) >= 2 else 0
    visSec = round(act[-1]['t'] - act[0]['t'], 2)
    midt = act[0]['dur'] * 0.45
    mid = min(peak or act, key=lambda r: abs(r['t'] - midt))
    return {'id': rid, 'frames': len(act), 'firstT': act[0]['t'], 'lastT': act[-1]['t'], 'dur': act[0]['dur'],
            'peakFrames': len(peak), 'holdSec': hold, 'visSec': visSec, 'totalSec': round(act[-1]['t'], 2),
            'wallMs': last_w - first_w, 'peakBlend': max(r['blend'] for r in act), 'mid': mid, 'sig': sig(mid),
            'rows': act}


def sheet(files, texts, out):
    w, h = 390, 844
    im = Image.new('RGB', (w * len(files), h + 34), (8, 16, 30))
    for i, (f, t) in enumerate(zip(files, texts)):
        if not os.path.exists(f):
            continue
        p = Image.open(f).convert('RGB')
        if p.size != (w, h):
            p = p.resize((w, h))
        im.paste(p, (i * w, 34))
        d = ImageDraw.Draw(im)
        if KFONT:
            d.text((i * w + 8, 8), t, fill=(235, 245, 255), font=KFONT)
    im.save(out)
    return os.path.getsize(out)


with sync_playwright() as p:
    br, ctx, pg, errs, t_hidden = boot(p)
    pf = perf(pg)
    check('L0 실시간(비 TESTMODE) 부팅 — 스플래시 닫힘 %.2fs(숨김 %.2fs) · BOOTED %sms · VRM ready %sms · 최대 롱태스크 %dms(>3s %d) · 콘솔 오류 %d' % (
        round(pf['splashClosedAt'] / 1000.0, 2), round(pf['splashHiddenAt'] / 1000.0, 2), pf['bootAt'], pf['vrmReadyAt'], pf['maxLT'], pf['lt3s'], len(ERG(errs))),
          t_hidden <= 15 and pf['splashHiddenAt'] > 0 and pf['maxLT'] < 3500 and len(ERG(errs)) == 0,
          {'firstByte': pf['firstByte'], 'phases': pf['phases'], 'lt': pf['lt'], 'errs': ERG(errs)[:3]})

    if a.part == 'lobby':
        info = pg.evaluate("() => ({ av: window.__SR.avatar(), st: window.__SR.vrmState().status, bodyVisible: window.__SR.vrmState().bodyVisible, frozen: String(requestAnimationFrame).indexOf('native') >= 0 })")
        check('L1 라이브 로비 — 현재 캐릭터 %s · VRM %s · 구형 도형 노출 %s(false=숨김) · rAF 네이티브(프리즈 아님) %s' % (
            info['av'], info['st'], info['bodyVisible'], info['frozen']),
              info['st'] == 'ready' and info['bodyVisible'] is False and info['frozen'], info)
        tag = '%s-live-lobby-%s' % (a.tag, a.who)
        pg.screenshot(path=os.path.join(SCR, 'lobby_%s.png' % info['av']))
        if info['av'] == 'siwoo':
            pg.screenshot(path=os.path.join(OUT, 'v12884-live-lobby-390.png'))

        if a.who == 'harin' and info['av'] != 'harin':
            pg.evaluate("() => { window.__SR.setAvatar('harin', { toast: false }); }")
            pg.wait_for_function("() => { const v = window.__SR.vrmState(); return v.avatar === 'harin' && v.status === 'ready' && v.bodyVisible === false; }", timeout=45000)
            pg.wait_for_timeout(900)
            pg.screenshot(path=os.path.join(SCR, 'lobby_harin.png'))
            pg.screenshot(path=os.path.join(OUT, 'v12884-live-lobby-390.png'), timeout=20000)
        if a.who == 'siwoo' and info['av'] != 'siwoo':
            pg.evaluate("() => { window.__SR.setAvatar('siwoo', { toast: false }); }")
            pg.wait_for_function("() => { const v = window.__SR.vrmState(); return v.avatar === 'siwoo' && v.status === 'ready' && v.bodyVisible === false; }", timeout=45000)
            pg.wait_for_timeout(900)
            pg.screenshot(path=os.path.join(SCR, 'lobby_siwoo.png'))

        # 로비 톡! 목록
        ids = pg.evaluate("() => window.__SR.lobby.state().body.list")
        print(el() + ' 톡! 목록', ids, flush=True)
        pt = find_click_pt(pg)
        print(el() + ' 실제 클릭 지점', pt, flush=True)
        check('L2 로비 캐릭터 클릭 지점 확보(버튼·칩 아닌 중앙 무대) — %s · 목록 %s' % (pt, ids), pt is not None and len(ids) == 4, {'pt': pt, 'ids': ids})

        seen = []
        reacts = {}
        for k in range(4):
            pg.evaluate("() => window.__LIVE_SAMPLER.start()")
            pg.mouse.click(pt[0], pt[1])
            pg.wait_for_timeout(120)
            st = pg.evaluate("() => window.__SR.lobby.state()")
            rid = (st.get('last') or {}).get('id')
            seen.append(rid)
            # 피크(진입 0.14초 후)까지 대기 → 실시간 캡처
            try:
                pg.wait_for_function("() => { const a = window.__SR.body().lobbyA; return !!a && a.t >= 0.42; }", timeout=30000, polling=40)
            except Exception as ex:
                print('peak wait', str(ex)[:80])
            pg.screenshot(path=os.path.join(SCR, 'react_%s_%s.png' % (a.who, rid)), timeout=20000)
            # 반응이 끝날 때까지(실시간 rAF) 대기
            try:
                pg.wait_for_function("() => !window.__SR.body().lobbyA", timeout=60000, polling=200)
            except Exception as ex:
                print('end wait', str(ex)[:80])
            rows = pg.evaluate("() => window.__LIVE_SAMPLER.stop()")
            an = analyze(rows, rid)
            reacts[rid] = an
            if an:
                print(el() + '  %s: frames %d · 피크유지 %.2fs · 표시 %.2fs · 전체 %.2fs · 월드 %.1fs · peakBlend %.2f' % (
                    rid, an['frames'], an['holdSec'], an['visSec'], an['totalSec'], an['wallMs'] / 1000.0, an['peakBlend']), flush=True)
            pg.wait_for_timeout(250)

        ok_ids = seen == ids
        check('L3 실제 클릭 4번 → 반응 순환 %s (목록 %s)' % (seen, ids), ok_ids, {'seen': seen})

        if a.who == 'harin':
            wh, wb, hg, ex = (reacts.get(x) for x in ['wink_heart', 'wave_both', 'hop_giggle', 'excited'])
            ok_all = all(x is not None for x in (wh, wb, hg, ex))
            if ok_all:
                hd_h = wh['mid']['head'][1]
                hands_gap = d3(wh['mid']['rh'], wh['mid']['lh'])
                ok_wh = hands_gap <= 0.14 and wh['mid']['hidden'] is True and wh['mid'].get('rkVis') is False
                ok_wb = wb['mid']['lh'][1] >= hd_h + 0.05 and wb['mid']['hidden'] is True
                ok_hg = hg['mid']['rh'][1] >= hd_h + 0.05 and hg['mid']['lh'][1] >= hd_h + 0.05 and d3(hg['mid']['rh'], hg['mid']['lh']) >= 0.35
                ok_ex = ex['mid']['rk'] is not None and ex['mid']['rk'][1] >= hd_h + 0.25 and ex['mid']['lh'][1] <= 1.15
                pairs = [('wink_heart', 'wave_both'), ('wink_heart', 'hop_giggle'), ('wink_heart', 'excited'), ('wave_both', 'hop_giggle'), ('wave_both', 'excited'), ('hop_giggle', 'excited')]

                def s_h(r):
                    return (r['mid']['rh'][1], r['mid']['lh'][1], (r['mid']['rk'][1] - r['mid']['head'][1]) if r['mid'].get('rk') else 0.0, d3(r['mid']['rh'], r['mid']['lh']))
                diffs = {x + '~' + y: round(max(abs(s_h(reacts[x])[i] - s_h(reacts[y])[i]) for i in range(4)), 2) for x, y in pairs}
                check('L4 하린 라이브 톡! 4종 자세(실시간 rAF, 프리즈 없음) — 두근두근(양손 간격 %.3f · 라켓 숨김 %s) · 양손살랑(왼손 y%.2f↑ · 숨김 %s) · 총총점프(양손 벌림 %.2f · y%.2f/%.2f) · 신난포즈(허리손 y%.2f · 라켓헤드 머리+%.2f) · 쌍별 차이 %s' % (
                    hands_gap, wh['mid']['hidden'], wb['mid']['lh'][1], wb['mid']['hidden'], d3(hg['mid']['rh'], hg['mid']['lh']), hg['mid']['rh'][1], hg['mid']['lh'][1], ex['mid']['lh'][1], ex['mid']['rk'][1] - hd_h, diffs),
                      ok_wh and ok_wb and ok_hg and ok_ex and all(v >= 0.15 for v in diffs.values()), diffs)
                check('L5 하린 두근두근 유지 시간 — 피크(양팔 하트) 유지 %.2fs(게임시간, 기준 ≥1.20) · 표시 %.2fs · 총 %.2fs · 프레임 %d · harness 월드 %.1fs' % (
                    wh['holdSec'], wh['visSec'], wh['totalSec'], wh['frames'], wh['wallMs'] / 1000.0),
                      wh['holdSec'] >= 1.2 and wh['visSec'] >= 1.6 and wh['frames'] >= 20, {'hold': wh['holdSec'], 'vis': wh['visSec'], 'frames': wh['frames']})
                check('L6 하린 4종 모두 피크 유지 ≥1.2s · 실시간 프레임 진행 확인 — %s' % {k: (v['holdSec'], v['frames']) for k, v in reacts.items()},
                      all(v is not None and v['holdSec'] >= 1.19 and v['frames'] >= 20 for v in reacts.values()),
                      {k: {'hold': v['holdSec'], 'frames': v['frames']} for k, v in reacts.items() if v})
        else:
            fb, ch, rt, cu = (reacts.get(x) for x in ['fist_bump', 'cool_hi', 'racket_tap', 'cheer_up'])
            ok_all = all(x is not None for x in (fb, ch, rt, cu))
            if ok_all:
                hdS = fb['mid']['head'][1]
                ok_fb = 1.15 <= fb['mid']['rh'][1] <= 1.50 and 1.15 <= fb['mid']['lh'][1] <= 1.50 and d3(fb['mid']['rh'], fb['mid']['lh']) <= 0.55
                ok_ch = ch['mid']['lh'][1] >= hdS - 0.05 and ch['mid']['lh'][0] >= 0.15 and ch['mid'].get('rkVis') is True
                ok_rt = rt['mid'].get('rk') is not None and rt['mid']['rk'][2] >= 0.25 and rt['mid'].get('rkVis') is True
                ok_cu = cu['mid']['rh'][1] >= hdS - 0.15 and cu['mid']['lh'][1] >= hdS - 0.15 and cu['mid'].get('rk') is not None and cu['mid']['rk'][1] >= hdS + 0.05
                pairs = [('fist_bump', 'cool_hi'), ('fist_bump', 'racket_tap'), ('fist_bump', 'cheer_up'), ('cool_hi', 'racket_tap'), ('cool_hi', 'cheer_up'), ('racket_tap', 'cheer_up')]

                def s_s(r):
                    return (r['mid']['rh'][1], r['mid']['lh'][1], (r['mid']['rk'][1] - r['mid']['head'][1]) if r['mid'].get('rk') else 0.0)
                diffs = {x + '~' + y: round(max(abs(s_s(reacts[x])[i] - s_s(reacts[y])[i]) for i in range(3)), 2) for x, y in pairs}
                check('L4 시우 라이브 톡! 4종 자세(실시간 rAF, 프리즈 없음) — 주먹불끈(양주먹 y%.2f/%.2f 간격 %.2f) · 쿨한손인사(왼손 y%.2f x%.2f) · 라켓톡톡(헤드 z%.2f y%.2f) · 파이팅(두손 y%.2f/%.2f · 라켓헤드 머리+%.2f) · 쌍별 차이 %s' % (
                    fb['mid']['rh'][1], fb['mid']['lh'][1], d3(fb['mid']['rh'], fb['mid']['lh']), ch['mid']['lh'][1], ch['mid']['lh'][0],
                    rt['mid']['rk'][2], rt['mid']['rk'][1], cu['mid']['rh'][1], cu['mid']['lh'][1], cu['mid']['rk'][1] - hdS, diffs),
                      ok_fb and ok_ch and ok_rt and ok_cu and all(v >= 0.15 for v in diffs.values()), diffs)
                check('L5 시우 4종 모두 피크 유지 ≥1.2s · 실시간 프레임 진행 확인 — %s' % {k: (v['holdSec'], v['frames']) for k, v in reacts.items()},
                      all(v is not None and v['holdSec'] >= 1.19 and v['frames'] >= 20 for v in reacts.values()),
                      {k: {'hold': v['holdSec'], 'frames': v['frames']} for k, v in reacts.items() if v})

        # 4컷 시트
        order = ids
        files = [os.path.join(SCR, 'react_%s_%s.png' % (a.who, r)) for r in order]
        names = {'wink_heart': '두근두근! 양팔 하트', 'wave_both': '양손 살랑', 'hop_giggle': '총총 점프 V', 'excited': '신난 포즈',
                 'fist_bump': '주먹 불끈', 'cool_hi': '쿨한 손인사', 'racket_tap': '라켓 톡톡', 'cheer_up': '파이팅!'}
        texts = ['%s — %s (실시간 rAF)' % ('하린' if a.who == 'harin' else '시우', names.get(r, r)) for r in order]
        sz = sheet(files, texts, os.path.join(OUT, 'v12884-live-%s-reactions.png' % a.who))
        check('L7 캡처 시트 — v12884-live-%s-reactions.png (%dB)' % (a.who, sz), sz > 5000, {'sz': sz})
        check('L8 실시간 로비 콘솔 오류 0', len(ERG(errs)) == 0, ERG(errs)[:4])

        out = {'ver': '1.28.84', 'mode': 'live-' + a.tag, 'who': a.who, 'perf': pf,
               'reactions': {k: {kk: vv for kk, vv in v.items() if kk not in ('rows', 'mid')} for k, v in reacts.items() if v},
               'mid': {k: sig(v['mid']) for k, v in reacts.items() if v},
               'frames': {k: [{'t': r['t'], 'blend': r['blend'], 'w': r['w']} for r in v['rows']] for k, v in reacts.items() if v},
               'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'results': res}
    else:
        # ================= 인게임 스윙 5종 (실시간 rAF · 실제 3인칭 플레이 카메라) =================
        pg.wait_for_timeout(300)
        pg.evaluate("() => { window.__SR.toMenu(); window.__SR.ui.showPane('play'); }")
        pg.wait_for_timeout(200)
        # 실제 버튼 클릭으로 시합 시작
        box = pg.evaluate("() => { const r = document.getElementById('start-btn').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }")
        pg.mouse.click(box[0], box[1])
        pg.wait_for_function("() => { const G = window.__SR.G; return !!G.match && (G.phase === 'serve' || G.phase === 'rally'); }", timeout=30000)
        pg.wait_for_timeout(600)
        st0 = pg.evaluate("() => ({ ph: window.__SR.G.phase, view: window.__SR.state().view, cam: window.__SR.camDir(), lobbyRenders: window.__SR.G.lobbyRenders || 0 })")
        print(el() + ' 시합 시작 상태', st0, flush=True)

        SET = [
            ('smash', {'x': 0.10, 'y': 2.8, 'z': -5.0, 'vx': 0, 'vy': -0.4, 'vz': 0.6, 'px': 0.10, 'pz': -4.2, 'from': 'ai'}, 'down', 0.92),
            ('clear', {'x': 0.10, 'y': 2.6, 'z': -5.0, 'vx': 0, 'vy': -0.6, 'vz': 0.6, 'px': 0.10, 'pz': -4.2, 'from': 'ai'}, 'up', 0.92),
            ('drop', {'x': 0.10, 'y': 2.6, 'z': -5.0, 'vx': 0, 'vy': -0.6, 'vz': 0.6, 'px': 0.10, 'pz': -4.2, 'from': 'ai'}, 'up', 0.30),
            ('hairpin', {'x': 0.10, 'y': 1.35, 'z': -1.05, 'vx': 0, 'vy': -0.3, 'vz': 0.25, 'px': 0.10, 'pz': -1.25, 'from': 'ai'}, 'up', 0.20),
            ('backhand', {'x': 0.72, 'y': 2.8, 'z': -5.0, 'vx': 0, 'vy': -0.4, 'vz': 0.6, 'px': 0.10, 'pz': -4.2, 'from': 'ai'}, 'down', 0.92),
        ]
        swings = {}
        for key, setup, dr, pw in SET:
            # 직전 스윙 쿨다운·버퍼가 완전히 끝난 뒤 스와이프(실시간 rAF 에서 입력 버퍼에 걸리지 않게)
            try:
                pg.wait_for_function("() => { const S = window.__SR; return S.phase !== 'rally' || (!S.P.pending && !(S.P.swingCool > 0) && !S.P.swingBuf); }", timeout=30000, polling=80)
            except Exception as ex:
                print('cool wait', key, str(ex)[:80])
            pg.evaluate("() => { window.__SR.P.swingBuf = null; }")
            r = pg.evaluate("""([setup, dir, pow]) => { const S = window.__SR, G = S.G; Math.random = () => 0.5;
              S.G.match.points.me = 0; S.G.match.points.ai = 0; S.G.match.ended = false;
              S.setupRally(setup); window.__SW_SAMPLER.start();
              const miss0 = G.matchStats.miss || 0;
              const g = S.gesture(dir, pow, {});
              return { pending: g.pending, label: g.label, hits0: G.matchStats.hits || 0, miss0 }; }""", [setup, dr, pw])
            # 피크(스윙 진행률 0.5~0.85)에서 실시간 캡처
            peak_ok = False
            try:
                pg.wait_for_function("() => { const s = window.__SR.body().swingState; return !!s && (s.t / s.dur) >= 0.45; }", timeout=30000, polling=30)
                peak_ok = True
                pg.screenshot(path=os.path.join(SCR, 'swing_%s.png' % key), timeout=20000)
            except Exception as ex:
                print('swing peak wait', key, str(ex)[:80])
            # 스윙 종료 대기
            try:
                pg.wait_for_function("() => { const b = window.__SR.body(); return !b.swingState; }", timeout=40000, polling=150)
            except Exception as ex:
                print('swing end wait', key, str(ex)[:80])
            rows = pg.evaluate("() => window.__SW_SAMPLER.stop()")
            info = pg.evaluate("() => ({ type: (window.__SR.lastShot() || {}).type, hits: window.__SR.G.matchStats.hits || 0, miss: window.__SR.G.matchStats.miss || 0, ph: window.__SR.G.phase })")
            act = [x for x in rows if x.get('type')]
            peak = min(act, key=lambda x: abs(x['p'] - 0.62)) if act else None
            swings[key] = {'peak': peak, 'type': (peak or {}).get('type'), 'lastShot': info.get('type'), 'hits': info.get('hits'), 'hit': info.get('hits', 0) - r['hits0'],
                           'miss': info.get('miss', 0) - r['miss0'], 'frames': len(act), 'bh': bool(peak and peak.get('bh')), 'allP': [x['p'] for x in act]}
            print(el() + '  %s: 스윙타입 %s · bh %s · 적중 +%s · 헛스윙 +%s · 스윙프레임 %d · peak %s' % (key, swings[key]['type'], swings[key]['bh'], swings[key]['hit'], swings[key]['miss'], len(act), json.dumps(peak)), flush=True)
            pg.evaluate("() => { window.requestAnimationFrame(() => {}); }")
            pg.wait_for_timeout(200)

        sm, cl, dr_, hp, bh = (swings[k] for k in ['smash', 'clear', 'drop', 'hairpin', 'backhand'])
        ok_types = (sm['type'] == 'smash' and sm['bh'] is False and cl['type'] == 'clear' and dr_['type'] == 'drop'
                    and hp['type'] == 'hairpin' and bh['type'] == 'smash' and bh['bh'] is True)
        check('S1 실제 3인칭 플레이 카메라 · 실시간 rAF 스윙 5종 — 스매시 %s · 클리어 %s · 드롭 %s · 헤어핀 %s · 백핸드 스매시 %s(bh=%s) · 스윙 프레임 %s · 적중 %s' % (
            sm['type'], cl['type'], dr_['type'], hp['type'], bh['type'], bh['bh'], {k: v['frames'] for k, v in swings.items()}, {k: v['hit'] for k, v in swings.items()}),
              ok_types and all(v['frames'] >= 4 for v in swings.values()), {k: (v['type'], v['bh'], v['hit']) for k, v in swings.items()})

        if all(v['peak'] for v in swings.values()):
            def sv(p):
                return {'rh': p.get('rh'), 'lh': p.get('lh'), 'rk': p.get('rk'), 'bodyY': p.get('bodyY'), 'dip': p.get('dip'), 'crunch': p.get('crunch')}
            sigs = {k: sv(v['peak']) for k, v in swings.items()}
            # 손·라켓·몸통(딥/크런치/높이) 차이
            diffs = {}
            keys = list(sigs)
            for i in range(len(keys)):
                for j in range(i + 1, len(keys)):
                    x, y = keys[i], keys[j]
                    vals = []
                    for fld in ('rh', 'lh', 'rk'):
                        if sigs[x].get(fld) and sigs[y].get(fld):
                            vals.append(d3(sigs[x][fld], sigs[y][fld]))
                    vals.append(abs((sigs[x].get('dip') or 0) - (sigs[y].get('dip') or 0)) * 4)
                    vals.append(abs((sigs[x].get('crunch') or 0) - (sigs[y].get('crunch') or 0)) * 4)
                    diffs[x + '~' + y] = round(max(vals), 3)
            check('S2 스윙 5종 실제 플레이 카메라 자세 차이 — 손·라켓 최대 이동 %s · 몸통 딥 %s · 크런치 %s · 쌍별 차이 %s' % (
                {k: sigs[k]['rh'] for k in sigs}, {k: sigs[k].get('dip') for k in sigs}, {k: sigs[k].get('crunch') for k in sigs}, diffs),
                  all(v >= 0.15 for v in diffs.values()), {'sig': sigs, 'diffs': diffs})
        else:
            check('S2 스윙 5종 자세 차이', False, {k: bool(v['peak']) for k, v in swings.items()})

        keys_order = [('smash', '스매시'), ('clear', '클리어'), ('drop', '드롭'), ('hairpin', '헤어핀'), ('backhand', '백핸드 스매시')]
        # 실제 플레이 카메라 프레임 전체(위) + 같은 프레임의 선수 영역 확대(아래) — 프레임은 가공하지 않음
        w5 = 390 * 5
        sh = Image.new('RGB', (w5, 844 + 34 + 340), (8, 16, 30))
        d = ImageDraw.Draw(sh)
        for i, (k, t) in enumerate(keys_order):
            fp = os.path.join(SCR, 'swing_%s.png' % k)
            if not os.path.exists(fp):
                continue
            im0 = Image.open(fp).convert('RGB')
            if im0.size != (390, 844):
                im0 = im0.resize((390, 844))
            sh.paste(im0, (i * 390, 34))
            crop = im0.crop((40, 380, 350, 720)).resize((390, 340))
            sh.paste(crop, (i * 390, 844 + 34))
            if KFONT:
                d.text((i * 390 + 8, 8), '실제 플레이(3p) — %s' % t, fill=(235, 245, 255), font=KFONT)
        sh.save(os.path.join(OUT, 'v12884-live-swings.png'))
        sz = os.path.getsize(os.path.join(OUT, 'v12884-live-swings.png'))
        check('S3 캡처 시트 — v12884-live-swings.png (%dB)' % sz, sz > 5000, {'sz': sz})
        check('S4 인게임 실시간 콘솔 오류 0', len(ERG(errs)) == 0, ERG(errs)[:4])
        out = {'ver': '1.28.84', 'mode': 'live-swings-' + a.tag, 'perf': pf,
               'swings': {k: {'type': v['type'], 'hit': v['hit'], 'bh': v['bh'], 'frames': v['frames'], 'peak': v['peak']} for k, v in swings.items()},
               'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'results': res}

    ctx.close()
    br.close()

tag = ('%s-%s' % (a.part, a.who)) if a.part == 'lobby' else 'swings'
jp = os.path.join(OUT, 'verify-v12884-live-%s-%s.json' % (tag, a.tag))
json.dump(out, open(jp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n===== v1.28.84 LIVE %s (%s) : %d/%d PASS · FAIL %d =====' % (tag, a.tag, len(res) - len(fails), len(res), len(fails)))
if fails:
    for f in fails:
        print('  FAIL -', f)
sys.exit(1 if fails else 0)
