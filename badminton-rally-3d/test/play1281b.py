"""SMASH RALLY 3D — 실제 포인터 조작 + 60Hz 시계로 11점 단판 완주 (AI 대전)

  python3 test/play1281b.py --games 3 --diff rookie --tag ai

· 목록 → 설정(11점 단판) → 시합 시작 → 서브/리시브/스텝 → 결과 → 재대결까지 실제 버튼·스와이프.
· 조이스틱은 실제 포인터로 계속 잡고 방향만 바꾸며, 타격은 실제 스와이프로 합니다.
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
ap.add_argument('--diff', default='rookie')
ap.add_argument('--points', default='11')
ap.add_argument('--tag', default='ai')
ap.add_argument('--shots', type=int, default=8)
ap.add_argument('--maxticks', type=int, default=200000)
ap.add_argument('--play', default='mixed')
ap.add_argument('--skill', default='1')
ap.add_argument('--port', type=int, default=9217)
args = ap.parse_args()

OUT = os.path.join(P.ROOT, 'downloads')
P.serve(args.port)
BASE = 'http://127.0.0.1:%d/?test=1&nc=play1281' % args.port


class Player:
    def __init__(self, rng, style='mixed'):
        self.rng = rng
        self.style = style
        self.count = {}

    def choose(self, st):
        me, sh = st['me'], st['sh']
        rear = me['z'] < -3.3
        front = me['z'] > -1.8
        high = sh['y'] > 1.7
        low = sh['y'] < 0.95
        r = self.rng.random()
        if front and low:
            return ('hairpin', 'up', 0.28) if r < 0.5 else ('under', 'upsteep', 0.62)
        if rear and high:
            if self.style == 'defend':
                return ('clear', 'upsteep', 0.78) if r < 0.7 else ('drop', 'downsteep', 0.28)
            if r < 0.34:
                return ('clear', 'upsteep', 0.78)
            if r < 0.64:
                return ('drop', 'downsteep', 0.28)
            return ('smash', 'downsteep', 0.8)
        if high:
            if front:
                return ('drop', 'downsteep', 0.3) if r < 0.5 else ('smash', 'downsteep', 0.8)
            return ('clear', 'upsteep', 0.72) if r < 0.55 else ('smash', 'downsteep', 0.78)
        if low:
            return ('lift', 'up', 0.72) if r < 0.6 else ('drive', 'flat', 0.5)
        return ('clear', 'upsteep', 0.72) if sh['y'] > 1.3 else ('lift', 'up', 0.66)


def play_game(pg, d, rng, tag, want_shots=8, maxticks=200000, use_skill=True, style='mixed'):
    pl = Player(rng, style)
    stick = P.Stick(d)
    swing_gap = 0
    stall_at = 0
    stall_log = []
    t0 = time.time()
    ticks = 0
    pts_log = []
    caps = []
    ns = 0
    prev = None
    skill_done = jump_done = False
    rallies = []
    cur_rally = 0
    while ticks < maxticks and time.time() - t0 < 260:
        st = d.pg.evaluate(P.READ)
        if st['result']:
            break
        ph = st['ph']
        if ph == 'serve':
            stick.up()
            if st['serveUi']:
                if ns < want_shots:
                    caps.append(d.shot(os.path.join(OUT, 'play1281-%s-serve.png' % tag)))
                    ns += 1
                pg.click('#serve-long' if rng.random() < 0.3 else '#serve-short')
                d.tick(18); ticks += 18
            else:
                d.tick(10); ticks += 10
        elif ph == 'rally':
            sk = st['skill'] or {}
            if use_skill and not skill_done and st['rally'] >= 2 and (sk.get('cd') or 0) <= 0 and not sk.get('cast'):
                try:
                    pg.click('#skill-btn', timeout=800)
                except Exception:
                    pass
                skill_done = True
            if not jump_done and st['rally'] >= 1 and rng.random() < 0.03:
                try:
                    pg.click('#jump-btn', timeout=600)
                except Exception:
                    pass
                jump_done = True
            sh = st['sh'] or {}
            g = st['guide']
            if sh and sh.get('z', 0) > 0.6 and not sh.get('landed') and swing_gap <= 0:
                # 공이 상대 코트에 있는 동안은 크게 건너뜁니다(내 선수는 대기)
                d.tick(14); ticks += 14; swing_gap -= 1
                pts = st['pts']
                continue
            if sh and sh.get('z', 0) < -0.3 and not sh.get('landed'):
                near = ((sh['x'] - st['me']['x']) ** 2 + (sh['z'] - st['me']['z']) ** 2) ** 0.5
                tgt = (sh['x'], min(-1.25, sh['z'] - 0.05))
                frames = 2 if near < 2.2 else 5
            elif g and g['on']:
                tgt = (g['x'], g['z'] - 0.42)
                near = 9
                frames = 5
            else:
                tgt = None
                frames = 8
            r = st['reach']
            if r and r['ok'] and not sh.get('landed') and swing_gap <= 0:
                # 실제 스와이프 타격 (스틱에서 손을 뗀 뒤)
                stick.up()
                kind, dirn, pw = pl.choose(st)
                P.swipe_power(pg, dirn, pw, start=pl.rng.choice([(300, 600), (330, 505), (105, 470)]))
                pl.count[kind] = pl.count.get(kind, 0) + 1
                if ns < want_shots and pl.rng.random() < 0.12:
                    d.tick(3)
                    caps.append(d.shot(os.path.join(OUT, 'play1281-%s-rally%d-%s.png' % (tag, ns, kind))))
                    ns += 1
                swing_gap = 7
                d.tick(8); ticks += 8
            else:
                if tgt:
                    stick.push(tgt[0] - st['me']['x'], tgt[1] - st['me']['z'])
                d.tick(frames); ticks += frames
            if st['rally'] > cur_rally:
                cur_rally = st['rally']
        else:
            stick.up()
            d.tick(6); ticks += 6
        swing_gap -= 1
        if st['rally'] > 0 and st['rally'] == stall_at:
            if stall_log and stall_log[-1]['rally'] == st['rally']:
                stall_log[-1]['n'] += 1
            else:
                stall_log.append({'rally': st['rally'], 'n': 1})
        else:
            stall_at = st['rally']
            stall_log = []
        show = [x for x in stall_log if x['n'] > 400]
        if show and ns < want_shots + 2:
            caps.append(d.shot(os.path.join(OUT, 'play1281-%s-stall-%d.png' % (tag, st['rally']))))
            print('  !! STALL', tag, st['rally'], st['pts'], st['sh'], flush=True)
        pts = st['pts']
        if pts != prev:
            if prev is not None:
                pts_log.append({'pts': pts, 'prev': prev, 'rally': st['rally'], 'lastHit': st['lastHit'],
                                't': round(time.time() - t0, 1)})
                rallies.append(st['rally'])
            prev = pts
    stick.up()
    st = d.pg.evaluate(P.READ)
    if st['result']:
        caps.append(d.shot(os.path.join(OUT, 'play1281-%s-result.png' % tag)))
    return {'game': tag, 'pts': st['pts'], 'sets': st['sets'], 'winner': st['winner'], 'ended': st['ended'],
            'sec': round(time.time() - t0, 1), 'ticks': ticks, 'points': pts_log, 'rallies': rallies,
            'shots_mine': pl.count, 'caps': caps, 'result': st['result'], 'ph': st['ph']}


def main():
    errs = []
    out = []
    with sync_playwright() as p:
        b = P.launch(p)
        pg = P.page(b, BASE, errs=errs, tag=args.tag)
        d = P.TickDriver(pg)
        pg.wait_for_timeout(200)
        pg.click('#m-settings'); pg.wait_for_timeout(200)
        pg.click('#mode-group button[data-mode="%s"]' % args.points); pg.wait_for_timeout(80)
        pg.click('#setup-close'); pg.wait_for_timeout(100)
        pg.click('#diff-group button[data-diff="%s"]' % args.diff); pg.wait_for_timeout(100)
        first = True
        for gi in range(args.games):
            if first:
                pg.click('#start-btn'); first = False
            else:
                pg.click('#rematch-btn')
            d.tick(30)
            pg.wait_for_timeout(80)
            res = play_game(pg, d, random.Random(400 + gi), '%s%d' % (args.tag, gi + 1),
                            args.shots, args.maxticks, args.skill == '1', args.play)
            print(json.dumps({k: res[k] for k in ('game', 'pts', 'sets', 'winner', 'ended', 'sec', 'ticks', 'result')},
                             ensure_ascii=False), flush=True)
            print('  rallies', res['rallies'], 'shots', json.dumps(res['shots_mine'], ensure_ascii=False), flush=True)
            out.append(res)
        b.close()
    print('ERRS', json.dumps(errs[:8], ensure_ascii=False), flush=True)
    path = os.path.join(OUT, 'play1281-%s.json' % args.tag)
    json.dump({'games': out, 'errs': errs, 'diff': args.diff, 'mode': args.points}, open(path, 'w'),
              ensure_ascii=False, indent=1)
    print('SAVED', path)


main()
