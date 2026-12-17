"""온라인 대전 디버그 — 호스트 서브 후 두 페이지의 셔틀·페이즈·수신 상태 추적"""
import json, sys, time
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9235
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=ondbg' % PORT

DBG = """() => { const S = window.__SR, G = S.G, O = window.__ONLINE;
  return { ph: G.phase, rally: G.rallyShots, pts: G.match ? [G.match.points.me, G.match.points.ai] : null,
    server: G.match ? G.match.server : null, serveUi: !document.getElementById('serve-ui').classList.contains('hidden'),
    sh: { x: +G.sh.x.toFixed(2), y: +G.sh.y.toFixed(2), z: +G.sh.z.toFixed(2), landed: !!G.sh.landed, hold: !!G.sh.serveHold },
    me: { x: +S.P.x.toFixed(2), z: +S.P.z.toFixed(2) },
    rtt: O.rtt, pend: !!S.P.pending, lastHit: G.lastHit,
    peer: !!O.peer, state: O.state, round: O._round,
    lateHits: (G.online && G.online.lateHits) || 0, jit: G.online && G.online.jit,
  }; }"""

with sync_playwright() as p:
    b = P.launch(p)
    b2 = P.launch(p)
    H = P.page(b, BASE)
    G = P.page(b2, BASE)
    H.click('#online-duel-btn'); H.wait_for_timeout(300); H.fill('#oc-nick', 'A')
    G.click('#online-duel-btn'); G.wait_for_timeout(300); G.fill('#oc-nick', 'B')
    H.click('#oc-create')
    code = ''
    for i in range(40):
        H.wait_for_timeout(250)
        code = H.evaluate("() => document.getElementById('room-code').textContent")
        if code and '·' not in code:
            break
    G.fill('#oc-code', code); G.click('#oc-join')
    H.wait_for_timeout(1500)
    for pg in (H, G):
        try:
            pg.click('#room-mode button[data-m="11"]', timeout=1500)
        except Exception:
            pass
    H.click('#room-ready'); G.click('#room-ready')
    H.wait_for_timeout(3000)
    hd, gd = P.TickDriver(H), P.TickDriver(G)
    # 패킷 계측
    for pg, tag in ((H, 'H'), (G, 'G')):
        pg.evaluate("""() => { window.__HITS = []; window.__SENT = [];
          const O = window.__ONLINE, g = O.game;
          const og = g; const oh = g.peerHit; g.peerHit = function (h) { window.__HITS.push({ k: h.kind, sv: !!h.serve, r: h.rally }); return oh.call(og, h); };
          const os = O.sendHit; O.sendHit = function (h) { window.__SENT.push({ k: h.kind, sv: !!h.serve }); return os.call(this, h); };
          window.__RECV = []; window.__SENDN = [];
          const om = O._onMsg.bind(O); O._onMsg = (n, d) => { window.__RECV.push(n); return om(n, d); };
          if (O.room) { const rs = O.room.send.bind(O.room); O.room.send = function (n, d, o) { window.__SENDN.push(n); return rs(n, d, o); }; }
        }""")
    # 호스트 서브까지 대기
    for k in range(120):
        hd.tick(6); gd.tick(6); time.sleep(0.06)
        st = H.evaluate(DBG)
        if st['serveUi']:
            print('serve ready at', k, flush=True)
            break
    for k in range(30):
        st = H.evaluate(DBG)
        if st['ph'] == 'rally':
            print('served at', k, flush=True)
            break
        try:
            H.click('#serve-short', timeout=900)
        except Exception as e:
            print('click fail', e)
        hd.tick(4); gd.tick(4); time.sleep(0.05)
    for k in range(120):
        hd.tick(6); gd.tick(6); time.sleep(0.06)
        if k % 4 == 0:
            sh = H.evaluate(DBG); sg = G.evaluate(DBG)
            print(k, 'z', sh['sh']['z'], '|', sg['sh']['z'], 'y', sh['sh']['y'], '|', sg['sh']['y'], 'lag', H.evaluate("() => (window.__SR.G.online||{}).hitLag"), G.evaluate("() => (window.__SR.G.online||{}).hitLag"), flush=True)
            continue
            print(k, 'H', sh['ph'], sh['rally'], 'Hsent', H.evaluate('() => window.__SENT.slice(-2)'), 'Hrecv', H.evaluate('() => window.__HITS.slice(-2)'),
                  'G', sg['ph'], sg['rally'], 'GrecvNames', G.evaluate('() => { const c = {}; (window.__RECV||[]).forEach((n) => c[n] = (c[n]||0)+1); return c; }'), 'HsendNames', H.evaluate('() => { const c = {}; (window.__SENDN||[]).forEach((n) => c[n] = (c[n]||0)+1); return c; }'), 'state', sg['state'],
                  'Greach', G.evaluate("() => { const r = window.__SR.reach(); return r ? [r.ok, r.hd] : null; }"), flush=True)
    b.close(); b2.close()
