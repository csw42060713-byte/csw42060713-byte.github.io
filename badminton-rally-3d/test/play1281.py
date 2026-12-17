"""SMASH RALLY 3D v1.28.1 — 실제 손가락 조작으로 11점 단판을 끝까지 플레이 (AI 대전)
  python3 test/play1281.py --games 10 --diff rookie --mode ai
결과: downloads/play1281-*.json, 캡처 downloads/play1281-*.png
"""
import argparse
import json
import os
import random
import time

import sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

ap = argparse.ArgumentParser()
ap.add_argument('--games', type=int, default=1)
ap.add_argument('--diff', default='rookie')
ap.add_argument('--mode', default='ai', choices=['ai', 'online'])
ap.add_argument('--points', default='11')
ap.add_argument('--tag', default='a')
ap.add_argument('--maxsec', type=float, default=300)
ap.add_argument('--shots', type=int, default=6)
args = ap.parse_args()

OUT = os.path.join(P.ROOT, 'downloads')
PORT = 9211
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?nc=play1281' % PORT


def shot(pg, name):
    path = os.path.join(OUT, name)
    pg.screenshot(path=path)
    return path


class Player:
    """실제 조이스틱·스와이프로 한 선수를 플레이"""

    def __init__(self, drv, rng):
        self.d = drv
        self.rng = rng
        self.shots_taken = {'clear': 0, 'drop': 0, 'smash': 0, 'drive': 0, 'hairpin': 0, 'under': 0, 'lift': 0}
        self.misses = 0

    def serve(self, pg):
        # 실제 버튼 클릭 (숏/롱 번갈아)
        btn = '#serve-long' if self.rng.random() < 0.35 else '#serve-short'
        try:
            pg.click(btn, timeout=800)
        except Exception:
            pass

    def rally_step(self, pg):
        st = self.d.st()
        g = st['guide']
        if g and g['on']:
            self.d.steer_to(g['x'], g['z'] - 0.42, budget_ms=300, tol=0.28)
        r = self.d.reach()
        if not r or not r['ok']:
            return None
        sh = st['sh']
        me = st['me']
        # 구역: 내 코트 z<0 (네트 0, 뒤 -6.2)
        rear = me['z'] < -3.4
        front = me['z'] > -1.7
        high = sh['y'] > 1.7
        mid = sh['y'] > 0.95
        roll = self.rng.random()
        if front and not mid:
            # 앞쪽 낮은 공: 살짝 위 = 헤어핀, 세게 위 = 언더
            if roll < 0.5:
                kind, dirn, pw = 'hairpin', 'up', 0.3
            else:
                kind, dirn, pw = 'under', 'upsteep', 0.75
        elif rear and high:
            # 뒤쪽 높은 공: 위로 = 클리어, 살짝 아래 = 드롭, 세게 아래 = 스매시
            if roll < 0.42:
                kind, dirn, pw = 'clear', 'upsteep', 0.95
            elif roll < 0.74:
                kind, dirn, pw = 'drop', 'downsteep', 0.3
            else:
                kind, dirn, pw = 'smash', 'downsteep', 0.95
        elif mid and not high:
            # 가운데 낮은 공: 드라이브/리프트
            if roll < 0.5:
                kind, dirn, pw = 'drive', 'down', 0.6
            else:
                kind, dirn, pw = 'lift', 'up', 0.8
        else:
            # 애매한 위치: 높으면 위로 띄우기, 낮으면 살짝 위
            if sh['y'] > 1.2:
                kind, dirn, pw = 'clear', 'upsteep', 0.9
            else:
                kind, dirn, pw = 'lift', 'up', 0.7
        self.d.swipe(dirn, pw, start=self.rng.choice([(295, 600), (320, 520), (120, 470)]))
        self.shots_taken[kind] = self.shots_taken.get(kind, 0) + 1
        return kind


def play_game(pg, drv, rng, tag, want_shots=6, maxsec=300, capture=True):
    pl = Player(drv, rng)
    t0 = time.time()
    log = []
    shots = []
    nshot = 0
    last_pts = None
    last_rally = 0
    last_ph = None
    picked_skill = False
    jumped = False
    while time.time() - t0 < maxsec:
        st = drv.st()
        if st['result']:
            break
        ph = st['ph']
        pts = st['pts']
        if pts != last_pts:
            if last_pts is not None:
                log.append({'t': round(time.time() - t0, 1), 'pts': pts, 'prev': last_pts,
                            'rally': last_rally, 'lastHit': st['lastHit']})
            last_pts = pts
        if st['rally'] != last_rally:
            last_rally = st['rally']
        if ph == 'serve':
            if st['serveUi']:
                if capture and nshot < want_shots:
                    shots.append(shot(pg, 'play1281-%s-g-serve.png' % tag)); nshot += 1
                pl.serve(pg)
            pg.wait_for_timeout(220)
        elif ph == 'rally':
            # 가끔 스킬/점프 버튼도 실제로 눌러 본다
            sk = st['skill'] or {}
            if not picked_skill and sk.get('cd', 1) <= 0 and sk.get('cast') is None and st['rally'] >= 2:
                try:
                    pg.click('#skill-btn', timeout=600)
                except Exception:
                    pass
                picked_skill = True
            elif not jumped and st['rally'] >= 1 and rng.random() < 0.06:
                try:
                    pg.click('#jump-btn', timeout=600)
                except Exception:
                    pass
                jumped = True
            pl.rally_step(pg)
            if capture and nshot < want_shots and rng.random() < 0.05:
                shots.append(shot(pg, 'play1281-%s-g-rally%d.png' % (tag, nshot))); nshot += 1
            pg.wait_for_timeout(55)
        else:
            # 판정·세트브레이크·포인트
            if capture and ph == 'point' and nshot < want_shots and rng.random() < 0.5:
                shots.append(shot(pg, 'play1281-%s-g-point%d.png' % (tag, nshot))); nshot += 1
            pg.wait_for_timeout(180)
    st = drv.st()
    if st['result'] and capture:
        shots.append(shot(pg, 'play1281-%s-g-result.png' % tag))
    return {'game': tag, 'pts': st['pts'], 'sets': st['sets'], 'winner': st['winner'],
            'ended': st['ended'], 'sec': round(time.time() - t0, 1), 'points': log,
            'shots_mine': pl.shots_taken, 'caps': shots,
            'ph': st['ph'], 'result': st['result']}


def main():
    errs = []
    out = []
    with sync_playwright() as p:
        b = P.launch(p)
        pg = P.page(b, BASE, errs=errs, tag=args.tag)
        drv = P.Driver(pg)
        # 설정: 11점 단판 + 난이도
        pg.click('#m-settings')
        pg.wait_for_timeout(300)
        pg.click('#mode-group button[data-mode="%s"]' % args.points)
        pg.wait_for_timeout(150)
        pg.click('#setup-close')
        pg.wait_for_timeout(200)
        pg.click('#diff-group button[data-diff="%s"]' % args.diff)
        pg.wait_for_timeout(200)
        first = True
        for gi in range(args.games):
            if first:
                pg.click('#start-btn')
                first = False
            else:
                # 결과 화면에서 실제 '재대결' 버튼
                pg.click('#rematch-btn')
            pg.wait_for_timeout(900)
            res = play_game(pg, drv, random.Random(100 + gi), '%s%d' % (args.tag, gi + 1), args.shots, args.maxsec)
            print(json.dumps({k: res[k] for k in ('game', 'pts', 'sets', 'winner', 'sec', 'ph', 'result')}, ensure_ascii=False), flush=True)
            out.append(res)
        b.close()
    print('ERRS', json.dumps(errs[:10], ensure_ascii=False), flush=True)
    path = os.path.join(OUT, 'play1281-%s.json' % args.tag)
    json.dump({'games': out, 'errs': errs}, open(path, 'w'), ensure_ascii=False, indent=1)
    print('SAVED', path)


main()
