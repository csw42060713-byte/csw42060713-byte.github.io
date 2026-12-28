"""SMASH RALLY 3D — 실제 손가락(포인터) 조작으로 플레이하는 공용 드라이버 (v1.28.1 작업용)

  - 화면의 조이스틱을 실제 포인터로 끌어 이동하고, 링 밖을 실제 스와이프로 그어 타격합니다.
  - 서브·스킬·점프·결과·재대결도 실제 버튼 클릭으로 진행합니다.
  - 게임 상태는 읽기만 하고(위치·도달 판정·점수) 조작은 전부 입력 이벤트로 합니다.
"""
import http.server
import json
import os
import random
import socketserver
import threading
import time
import urllib.request

from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = ('/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:'
       '/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:'
       '/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu')
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')


def serve(port):
    socketserver.TCPServer.allow_reuse_address = True

    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    httpd = socketserver.TCPServer(('127.0.0.1', port),
                                   lambda *a, **k: Q(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def launch(p):
    return p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                             args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                   '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])


def page(browser, url, w=390, h=844, errs=None, tag='', storage=None):
    ctx = browser.new_context(viewport={'width': w, 'height': h}, is_mobile=True,
                              has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
    if storage:
        ctx.add_init_script(storage)
    pg = ctx.new_page()
    if errs is not None:
        pg.on('console', lambda m: errs.append(tag + ' console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(tag + ' pageerror: ' + str(e)))
    pg.goto(url, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    # v1.28.54 — 키아트 로딩 스플래시가 페이드아웃해 사라질 때까지 기다립니다(테스트 공통)
    try:
        pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=6000)
    except Exception:
        pass
    pg.wait_for_timeout(400)
    return pg


ST = """() => {
  const S = window.__SR, G = S.G, m = G.match, O = window.__ONLINE;
  const sh = G.sh;
  return {
    ph: G.phase, bits: G.phaseTime == null ? null : +G.phaseTime.toFixed(2),
    pts: m ? [m.points.me, m.points.ai] : null,
    sets: m ? [m.sets.me, m.sets.ai] : null,
    ended: m ? !!m.ended : null, winner: m ? m.winner : null,
    server: m ? m.server : null, rally: G.rallyShots || 0, lastHit: G.lastHit || null,
    sh: sh ? { x: +sh.x.toFixed(2), y: +sh.y.toFixed(2), z: +sh.z.toFixed(2),
               vx: +sh.vx.toFixed(2), vy: +sh.vy.toFixed(2), vz: +sh.vz.toFixed(2),
               landed: !!sh.landed } : null,
    me: { x: +S.P.x.toFixed(2), z: +S.P.z.toFixed(2) },
    guide: (() => { try { const g = S.guide(); return g ? { on: !!g.on, x: g.x, z: g.z } : null; } catch (e) { return null; } })(),
    result: !document.getElementById('result').classList.contains('hidden'),
    serveUi: !document.getElementById('serve-ui').classList.contains('hidden'),
    skill: (() => { try { return S.skillState(); } catch (e) { return null; } })(),
    onl: O ? O.state : null,
  };
}"""


class Driver:
    """실제 포인터 조작으로 한 명의 선수를 플레이합니다."""

    def __init__(self, pg, log=None):
        self.pg = pg
        self.log = log if log is not None else []
        self.stick_box = None
        self.rng = random.Random(7)

    # ---------- 상태 ----------
    def st(self):
        return self.pg.evaluate(ST)

    def reach(self):
        return self.pg.evaluate("() => { const r = window.__SR.reach(); return r ? {ok:!!r.ok, hd:r.hd, reach:r.reach, dy:r.dy} : null; }")

    def swing_state(self):
        return self.pg.evaluate("() => { const b = window.__SR.body(); return b && b.swingState ? b.swingState : null; }")

    # ---------- 화면 좌표 ----------
    def stick(self, force=False):
        if force:
            self.stick_box = None
        if not self.stick_box or self.stick_box.get('w', 0) < 10:
            b = self.pg.evaluate("""() => { const e = document.getElementById('stick');
              const r = e.getBoundingClientRect();
              return {x: r.x + r.width/2, y: r.y + r.height/2, w: r.width, h: r.height}; }""")
            self.stick_box = b
        return self.stick_box

    # ---------- 조이스틱 이동 ----------
    def hold(self, dx, dy, ms):
        """조이스틱을 원하는 방향으로 dx,dy(정규화 -1..1)만큼 기울여 ms 동안 유지"""
        s = self.stick()
        rng = 40
        self.pg.mouse.move(s['x'], s['y'])
        self.pg.mouse.down()
        tx, ty = s['x'] + dx * rng, s['y'] + dy * rng
        self.pg.mouse.move(tx, ty, steps=3)
        self.pg.wait_for_timeout(ms)
        self.pg.mouse.up()

    def steer_to(self, tx, tz, budget_ms=1400, tol=0.35, on_frame=None):
        """실제 조이스틱으로 목표 코트 좌표(x,z)까지 이동 (매 40ms 마다 방향 갱신)"""
        t0 = time.time()
        s = self.stick()
        rng = 40
        self.pg.mouse.move(s['x'], s['y'])
        self.pg.mouse.down()
        last = None
        while (time.time() - t0) * 1000 < budget_ms:
            me = self.pg.evaluate("() => ({x: window.__SR.P.x, z: window.__SR.P.z})")
            dx, dz = tx - me['x'], tz - me['z']
            if abs(dx) < tol and abs(dz) < tol:
                break
            # 코트 z는 음수가 앞(네트) 쪽. 화면 dy는 아래가 +
            vx = max(-1, min(1, -dx * 1.6))
            vy = max(-1, min(1, -dz * 1.6))
            n = max(1.0, (vx * vx + vy * vy) ** 0.5)
            cx, cy = s['x'] + vx / n * rng, s['y'] + vy / n * rng
            self.pg.mouse.move(cx, cy, steps=2)
            if on_frame:
                on_frame()
            self.pg.wait_for_timeout(40)
        self.pg.mouse.up()

    # ---------- 스와이프 타격 ----------
    def swipe(self, direction, power=0.8, start=None, length=150, ms=70):
        """링 밖에서 실제 스와이프. direction: 'up' | 'down' | 'left' | 'right' | 'upleft' ...
        power: 0..1 (그은 길이·속도)"""
        if start is None:
            start = (300, 560)
        dx, dy = {
            'up': (0, -1), 'down': (0, 1), 'left': (-1, 0), 'right': (1, 0),
            'upleft': (-0.7, -0.7), 'upright': (0.7, -0.7), 'downleft': (-0.7, 0.7),
            'downright': (0.7, 0.7), 'downsteep': (0.12, 1), 'upsteep': (-0.12, -1),
        }[direction]
        L = length * (0.55 + 0.65 * power)
        sx, sy = start
        self.pg.mouse.move(sx, sy)
        self.pg.mouse.down()
        self.pg.mouse.move(sx + dx * L * 0.45, sy + dy * L * 0.45, steps=2)
        self.pg.mouse.move(sx + dx * L, sy + dy * L, steps=2)
        self.pg.wait_for_timeout(ms)
        self.pg.mouse.up()


class TickDriver(Driver):
    """?test=1 모드 — 실제 포인터 조작 + 60Hz 수동 시계(헤드리스 렌더 6fps 우회)"""

    def tick(self, n=1):
        self.pg.evaluate("(n) => { for (let i = 0; i < n; i++) window.__SR.tick(1 / 60); }", n)

    def render(self):
        self.pg.evaluate("() => { try { window.__SR.render(); } catch (e) {} }")

    def shot(self, path):
        self.render()
        self.pg.screenshot(path=path)
        return path

    def steer_ticks(self, tx, tz, frames=6, tol=0.3):
        """조이스틱을 잡고 frames 프레임(60Hz) 동안 목표(x,z) 쪽으로 이동"""
        s = self.stick()
        me = self.pg.evaluate("() => ({x: window.__SR.P.x, z: window.__SR.P.z})")
        dx, dz = tx - me['x'], tz - me['z']
        if abs(dx) < tol and abs(dz) < tol:
            self.tick(frames)
            return
        # 3인칭 카메라가 +z 쪽을 바라보므로 화면 오른쪽 = 월드 -x
        vx = max(-1, min(1, -dx * 1.5))
        vy = max(-1, min(1, -dz * 1.5))
        n = max(1.0, (vx * vx + vy * vy) ** 0.5)
        self.pg.mouse.move(s['x'], s['y'])
        self.pg.mouse.down()
        self.pg.mouse.move(s['x'] + vx / n * 40, s['y'] + vy / n * 40, steps=2)
        self.tick(frames)
        self.pg.mouse.up()


READ = """() => {
  const S = window.__SR, G = S.G, m = G.match, sh = G.sh;
  let guide = null, reach = null;
  try { const g = S.guide(); guide = g ? { on: !!g.on, x: g.x, z: g.z } : null; } catch (e) {}
  try { const r = S.reach(); reach = r ? { ok: !!r.ok, hd: r.hd, reach: r.reach } : null; } catch (e) {}
  let sk = null;
  try { sk = S.skillState(); } catch (e) {}
  const el = (id) => document.getElementById(id);
  return {
    ph: G.phase, pts: m ? [m.points.me, m.points.ai] : null, sets: m ? [m.sets.me, m.sets.ai] : null,
    ended: m ? !!m.ended : null, winner: m ? m.winner : null, rally: G.rallyShots || 0,
    lastHit: G.lastHit || null,
    sh: sh ? { x: +sh.x.toFixed(2), y: +sh.y.toFixed(2), z: +sh.z.toFixed(2),
               vx: +sh.vx.toFixed(2), vy: +sh.vy.toFixed(2), vz: +sh.vz.toFixed(2),
               landed: !!sh.landed } : null,
    me: { x: +S.P.x.toFixed(2), z: +S.P.z.toFixed(2) },
    guide, reach,
    serveUi: el('serve-ui') ? !el('serve-ui').classList.contains('hidden') : false,
    result: el('result') ? !el('result').classList.contains('hidden') : false,
    skill: sk ? { id: sk.id, cd: sk.cd, cast: !!sk.cast, active: sk.active } : null,
    callout: el('callout') ? el('callout').textContent : '',
  };
}"""


class Stick:
    """조이스틱을 한 포인터로 계속 잡고 방향만 바꾸는 도우미 (스와이프 전 잠깐 뗌)"""

    def __init__(self, d):
        self.d = d
        self.down = False
        self.s = d.stick()

    def press(self):
        if not self.s or self.s.get('w', 0) < 10:
            self.s = self.d.stick(force=True)   # 로비에서 잰 0 크기 rect 방지
        if not self.down:
            self.d.pg.mouse.move(self.s['x'], self.s['y'])
            self.d.pg.mouse.down()
            self.down = True

    def push(self, dx, dz):
        if not self.s or self.s.get('w', 0) < 10:
            self.s = self.d.stick(force=True)
        # 화면 오른쪽 = 월드 -x (3인칭 카메라가 +z를 봄)
        vx = max(-1, min(1, -dx))
        vy = max(-1, min(1, -dz))
        n = max(1.0, (vx * vx + vy * vy) ** 0.5)
        self.press()
        self.d.pg.mouse.move(self.s['x'] + vx / n * 40, self.s['y'] + vy / n * 40, steps=1)

    def up(self):
        if self.down:
            self.d.pg.mouse.up()
            self.down = False


POWER_TABLE = [
    (0.72, 190, 40), (0.58, 190, 75), (0.45, 150, 100), (0.32, 140, 140), (0.0, 110, 190),
]


def swipe_power(pg, direction, power, start=(300, 580), steps=4):
    """목표 세기(power)에 맞춘 실제 스와이프 — 2026-12-17 캘리브레이션 표 사용"""
    dx, dy = {'up': (0, -1), 'down': (0, 1), 'flat': (1, 0), 'downsteep': (0.12, 1),
              'upsteep': (-0.12, -1), 'left': (-1, 0), 'right': (1, 0)}[direction]
    L, T = 150, 100
    for thr, l, t in POWER_TABLE:
        if power >= thr:
            L, T = l, t
            break
    sx, sy = start
    pg.mouse.move(sx, sy)
    pg.mouse.down()
    per = T / steps
    for i in range(1, steps + 1):
        pg.mouse.move(sx + dx * L * i / steps, sy + dy * L * i / steps, steps=1)
        if i < steps:
            pg.wait_for_timeout(per)
    pg.wait_for_timeout(8)
    pg.mouse.up()
