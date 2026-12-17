"""SMASH RALLY 3D — 1:1 온라인 대전을 실제 UI·제스처로 끝까지 (2브라우저, 두 화면 같은 시계로 진행)

  python3 test/online1281.py --tag on --port 9230

· 로비(닉네임·방 만들기·코드 입장) → 대기실(11점 단판·준비 완료) → 3·2·1 → 랠리
  → 결과 → 재대결까지 실제 버튼 클릭.
· 양쪽 모두 실제 조이스틱·스와이프로 플레이하며, 두 페이지를 같은 프레임 수로 진행합니다.
"""
import argparse
import json
import os
import random
import sys
import time

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

ap = argparse.ArgumentParser()
ap.add_argument('--games', type=int, default=1)
ap.add_argument('--tag', default='on')
ap.add_argument('--port', type=int, default=9230)
ap.add_argument('--shots', type=int, default=8)
ap.add_argument('--maxticks', type=int, default=120000)
ap.add_argument('--maxsec', type=float, default=240)
ap.add_argument('--pace', type=float, default=1.0)
ap.add_argument('--nick1', default='승우')
ap.add_argument('--nick2', default='친구')
args = ap.parse_args()

OUT = os.path.join(P.ROOT, 'downloads')
P.serve(args.port)
BASE = 'http://127.0.0.1:%d/?test=1&nc=on1281' % args.port

NET = """() => { const O = window.__ONLINE; return { state: O.state, role: O.role, peer: !!O.peer,
  willingMe: O.willing && O.willing.me, willingPeer: O.willing && O.willing.peer,
  rtt: O.rtt == null ? null : +O.rtt.toFixed(1), round: O._round,
  roomCode: (document.getElementById('room-code') || {}).textContent || '',
  roomMeta: (document.getElementById('room-meta') || {}).textContent || '',
  banner: (document.getElementById('netbanner-txt') || {}).textContent || '',
  bannerShown: !document.getElementById('netbanner').classList.contains('hidden'),
  counting: !document.getElementById('netcount').classList.contains('hidden'),
  peerName: (document.getElementById('rv-peer-name') || {}).textContent || '',
  peerState: (document.getElementById('rv-peer-state') || {}).textContent || '',
}; }"""


def pick_shot(st, rng):
    me, sh = st['me'], st['sh']
    rear = me['z'] < -3.3
    front = me['z'] > -1.8
    high = sh['y'] > 1.7
    low = sh['y'] < 0.95
    r = rng.random()
    if front and low:
        return ('hairpin', 'up', 0.28) if r < 0.5 else ('under', 'upsteep', 0.62)
    if rear and high:
        if r < 0.36:
            return ('clear', 'upsteep', 0.78)
        if r < 0.66:
            return ('drop', 'downsteep', 0.28)
        return ('smash', 'downsteep', 0.8)
    if high:
        return ('clear', 'upsteep', 0.72) if r < 0.55 else ('smash', 'downsteep', 0.78)
    if low:
        return ('lift', 'up', 0.7) if r < 0.6 else ('drive', 'flat', 0.5)
    return ('clear', 'upsteep', 0.7) if sh['y'] > 1.3 else ('lift', 'up', 0.66)


class Side:
    def __init__(self, pg, tag, rng):
        self.pg = pg
        self.tag = tag
        self.d = P.TickDriver(pg)
        self.stick = P.Stick(self.d)
        self.rng = rng
        self.count = {}
        self.swing_gap = 0
        self.misses = 0

    def read(self):
        return self.pg.evaluate(P.READ)

    def act(self, st):
        """한 프레임 분량의 '입력'만 냅니다 (시간 진행은 호출자가 양쪽 함께)"""
        ph = st['ph']
        if ph == 'serve':
            self.stick.up()
            if st['serveUi']:
                self.pg.click('#serve-long' if self.rng.random() < 0.3 else '#serve-short')
                return 18
            return 6
        if ph != 'rally':
            self.stick.up()
            return 6
        sh = st['sh'] or {}
        g = st['guide']
        if sh and sh.get('z', 0) < -0.3 and not sh.get('landed'):
            near = ((sh['x'] - st['me']['x']) ** 2 + (sh['z'] - st['me']['z']) ** 2) ** 0.5
            tgt = (sh['x'], min(-1.25, sh['z'] - 0.05))
            frames = 2 if near < 2.2 else 5
        elif g and g['on']:
            tgt = (g['x'], g['z'] - 0.42)
            frames = 5
        else:
            tgt = None
            frames = 6
        r = st['reach']
        early = bool(r) and (r['hd'] < r['reach'] + 1.15) and sh.get('z', 0) < -0.15 and 0.3 < sh.get('y', 0) < 3.2
        if r and (r['ok'] or early) and not sh.get('landed') and self.swing_gap <= 0:
            self.stick.up()
            kind, dirn, pw = pick_shot(st, self.rng)
            P.swipe_power(self.pg, dirn, pw, start=self.rng.choice([(300, 600), (330, 505), (105, 470)]))
            self.count[kind] = self.count.get(kind, 0) + 1
            self.swing_gap = 10
            return 5
        if tgt:
            self.stick.push(tgt[0] - st['me']['x'], tgt[1] - st['me']['z'])
        self.swing_gap -= 1
        return frames


def boot(pg, nick):
    pg.wait_for_timeout(200)
    pg.click('#online-duel-btn')
    pg.wait_for_timeout(400)
    pg.fill('#oc-nick', nick)
    return


def play_round(H, G, hs, gs, tag, want_shots, maxticks, maxsec):
    t0 = time.time()
    ticks = 0
    caps = []
    ns = 0
    prev = None
    pts_log = []
    reasons = []
    while ticks < maxticks and time.time() - t0 < maxsec:
        h = hs.read()
        if h['result']:
            break
        g = gs.read()
        fh = hs.act(h)
        fg = gs.act(g)
        n = max(fh, fg, 4)
        hs.d.tick(n)
        gs.d.tick(n)
        if args.pace > 0:
            time.sleep((n / 60.0) / args.pace)
        ticks += n
        if ticks < 420 and ticks % 12 < 6:
            print('   t', ticks, 'H', h['ph'], h['rally'], 'sh', h['sh']['z'], h['sh']['y'], 'me', h['me'], 'reach', h['reach'], 'gap', hs.swing_gap,
                  '| G', g['ph'], 'sh', g['sh']['z'], g['sh']['y'], 'me', g['me'], flush=True)
        if False:
            hl = H.evaluate("() => window.__SR.G.online || null")
            gl = G.evaluate("() => window.__SR.G.online || null")
            print('   t', ticks, 'H', h['ph'], h['rally'], h['sh']['z'], h['sh']['y'], '| G', g['ph'], g['rally'], g['sh']['z'], g['sh']['y'],
                  'Honline', {k: hl.get(k) for k in ('hitLag', 'interpDelay', 'rtt') if hl},
                  'Gonline', {k: gl.get(k) for k in ('hitLag', 'interpDelay', 'rtt') if gl}, flush=True)
        if ns < want_shots and random.random() < 0.05:
            caps.append(hs.d.shot(os.path.join(OUT, 'online-%s-%d.png' % (tag, ns))))
            ns += 1
        pts = h['pts']
        if pts != prev:
            if prev is not None:
                pts_log.append({'pts': pts, 'prev': prev, 'rally': h['rally'], 't': round(time.time() - t0, 1)})
            prev = pts
    h = hs.read()
    if h['result']:
        caps.append(hs.d.shot(os.path.join(OUT, 'online-%s-result-host.png' % tag)))
        caps.append(gs.d.shot(os.path.join(OUT, 'online-%s-result-guest.png' % tag)))
    glog = H.evaluate("() => (window.__SR.G.log || []).slice(-30)")
    return {'host': {k: h[k] for k in ('pts', 'sets', 'winner', 'ended', 'result', 'ph')},
            'guest': {k: v for k, v in gs.read().items() if k in ('pts', 'sets', 'winner', 'ended', 'result', 'ph')},
            'pts_log': pts_log, 'log': glog, 'shots_h': hs.count, 'shots_g': gs.count,
            'caps': caps, 'ticks': ticks, 'sec': round(time.time() - t0, 1)}


def main():
    errs = []
    rounds = []
    with sync_playwright() as p:
        b = P.launch(p)
        H = P.page(b, BASE, errs=errs, tag='H')
        G = P.page(b, BASE, errs=errs, tag='G')
        boot(H, args.nick1)
        boot(G, args.nick2)
        hs = Side(H, 'H', random.Random(11))
        gs = Side(G, 'G', random.Random(22))
        H.click('#oc-create')
        code = ''
        for i in range(60):
            H.wait_for_timeout(300)
            code = H.evaluate("() => (document.getElementById('room-code') || {}).textContent || ''")
            if code and '·' not in code:
                break
        print('room', code, flush=True)
        G.fill('#oc-code', code.strip())
        G.click('#oc-join')
        H.wait_for_timeout(2000)
        for pg in (H, G):
            try:
                pg.click('#room-mode button[data-m="11"]', timeout=2000)
            except Exception:
                pass
        H.wait_for_timeout(300)
        H.click('#room-ready')
        G.click('#room-ready')
        H.wait_for_timeout(2600)
        print('host net', json.dumps(H.evaluate(NET), ensure_ascii=False)[:260], flush=True)
        for gi in range(args.games):
            if gi > 0:
                # 재대결: 두 화면 모두 '다시 한 판'
                try:
                    H.click('#rematch-btn', timeout=2500)
                except Exception:
                    pass
                try:
                    G.click('#rematch-btn', timeout=2500)
                except Exception:
                    pass
                H.wait_for_timeout(2600)
            r = play_round(H, G, hs, gs, '%s%d' % (args.tag, gi + 1), args.shots, args.maxticks, args.maxsec)
            print(json.dumps({'game': gi + 1, 'host': r['host'], 'guest': r['guest'], 'sec': r['sec'],
                              'shots': r['shots_h']}, ensure_ascii=False), flush=True)
            print('  pts', json.dumps(r['pts_log'], ensure_ascii=False)[:400], flush=True)
            rounds.append(r)
        b.close()
    print('ERRS', json.dumps(errs[:8], ensure_ascii=False), flush=True)
    json.dump({'rounds': rounds, 'errs': errs}, open(os.path.join(OUT, 'online1281-%s.json' % args.tag), 'w'),
              ensure_ascii=False, indent=1)
    print('SAVED', os.path.join(OUT, 'online1281-%s.json' % args.tag))


main()
