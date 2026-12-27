"""SMASH RALLY 3D v1.28.2 검증 — 액티브 스킬 시스템 (SP·해금·1개 장착·시전 시간·4종 스킬·AI·1:1 온라인 동기화·레이아웃)

  python3 test/verify-v1280.py [--live]

검사
 A. SP 지급·강화·Lv 해금 티어(1/3/5/8)·1개 장착 제한·기존 저장본 소급 SP·스킬 모달 UI
 B. 4종 스킬: 시전 게이지/충전 오라(시전 중 이동 가능) → 발동 이펙트 → 쿨타임 → 지속시간/감속/자동수비/불꽃 타구
    · 싱글 AI 난이도별 대표 스킬(초보 없음 · 중수 불꽃 · 고수 철벽 · 선수 시간정지)
 C. 390×844 · 320×568 레이아웃(스킬 모달 · HUD 스킬 버튼 · 시전 게이지 겹침 없음)
 D. 1:1 온라인(실제 2브라우저 WebSocket): 시전 시작·발동 동기화, 상대 배너/오라, 불꽃 타구 fx, 시간정지 감속,
    재대결 시 쿨타임·상태 초기화 · 콘솔/페이지 예외 0
"""
import argparse
import http.server
import json
import os
import socketserver
import threading
import time
import urllib.request

from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9162
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')
BOT = open(os.path.join(ROOT, 'test', '_bot.js'), encoding='utf-8').read()

ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12836&test=1'
else:
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT),
                                   lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    BASE = 'http://127.0.0.1:%d/?test=1&nc=1280' % PORT

res = []


def check(name, ok, detail=''):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name +
          ('  ' + json.dumps(detail, ensure_ascii=False)[:520] if detail != '' else ''), flush=True)


def wait_for(fn, timeout=20, step=0.1):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if fn():
            return True
        time.sleep(step)
    return False


ST = "() => window.__SR.skillState()"

OVERLAP = """() => {
  const vis = (sel) => {
    const e = typeof sel === 'string' && sel[0] !== '#' && sel[0] !== '.' ? document.getElementById(sel) : document.querySelector(sel);
    if (!e) return null;
    if (e.classList.contains('hidden')) return null;
    const st = getComputedStyle(e);
    if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity) === 0) return null;
    const r = e.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0) return null;
    return { x: +r.x.toFixed(1), y: +r.y.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1), r: +r.right.toFixed(1), b: +r.bottom.toFixed(1) };
  };
  const items = {
    skillBtn: vis('#skill-btn'), jumpBtn: vis('#jump-btn'), stick: vis('#stick'), vitals: vis('.vitals'),
    skillCast: vis('#skill-cast'), topActions: vis('.top-actions'), scoreboard: vis('.scoreboard'),
    specialStack: vis('.special-stack'), serveUi: vis('#serve-ui'), trainHud: vis('#train-hud'),
  };
  const hit = (a, b) => a && b && !(a.r <= b.x || b.r <= a.x || a.b <= b.y || b.b <= a.y);
  const keys = Object.keys(items).filter((k) => items[k]);
  const pairs = [];
  for (let i = 0; i < keys.length; i++) for (let j = i + 1; j < keys.length; j++) if (hit(items[keys[i]], items[keys[j]])) pairs.push([keys[i], keys[j]]);
  const off = [];
  for (const k of keys) { const r = items[k]; if (r.x < -1 || r.r > innerWidth + 1 || r.y < -1 || r.b > innerHeight + 1) off.push([k, r]); }
  return { items, pairs, off, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth };
}"""

MODAL = """() => {
  const box = document.getElementById('skills');
  if (!box || box.classList.contains('hidden')) return { open: false };
  const card = box.querySelector('.overlay-card');
  const rows = [...box.querySelectorAll('#sk-list .sk-row')].map((r) => ({
    id: r.dataset.skill, cls: r.className,
    title: (r.querySelector('.sk-title') || {}).textContent || '',
    tag: (r.querySelector('.sk-tag') || {}).textContent || '',
    lvl: (r.querySelector('.sk-lvl') || {}).textContent || '',
    pips: r.querySelectorAll('.sk-pips i.on').length,
    cmp: (r.querySelector('.sk-cmp') || {}).textContent || '',
    meta: (r.querySelector('.sk-meta') || {}).textContent || '',
    up: (r.querySelector('.sk-up') || {}).textContent || '',
    upDisabled: !!(r.querySelector('.sk-up') || {}).disabled,
    eq: (r.querySelector('.sk-eq') || {}).textContent || '',
    eqDisabled: !!(r.querySelector('.sk-eq') || {}).disabled,
  }));
  return { open: true, sp: (document.getElementById('sk-sp') || {}).textContent,
    lv: (document.getElementById('sk-lv') || {}).textContent,
    rows, equipped: rows.filter((r) => r.cls.indexOf('equipped') >= 0).map((r) => r.id),
    scrollW: card.scrollWidth, clientW: card.clientWidth, h: +card.getBoundingClientRect().height.toFixed(1) };
}"""


def mk(browser, tag, w=390, h=844, init_script=None, errs=None):
    ctx = browser.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
    if init_script:
        ctx.add_init_script(init_script)
    pg = ctx.new_page()
    if errs is not None:
        pg.on('console', lambda m: errs.append(tag + ' console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(tag + ' pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(350)
    return pg


def snap(pg, path):
    try:
        pg.evaluate("() => { try { window.__SR.ui.hint(''); } catch (e) {} }")
    except Exception:
        pass
    pg.screenshot(path=path)


def set_skill(pg, level=10, sp=0, lv=None, equipped=None, shards=None, coins=None):
    # v1.28.28 — 스킬은 조각 + 코인으로 강화 (SP 화폐 제거). sp 인자는 옛 호출 호환용으로 무시.
    pg.evaluate("""([level, lv, eq, shards, coins]) => {
      const S = window.__SR;
      S.save.profile.level = level;
      if (shards) { for (const k of Object.keys(shards)) S.save.skills.shards[k] = shards[k]; }
      if (coins != null) S.save.coins = coins;
      if (lv) { for (const k of Object.keys(lv)) S.save.skills.lv[k] = lv[k]; }
      if (eq) S.save.skills.equipped = eq;
      if (S.ui && S.ui.refreshMenu) S.ui.refreshMenu();
    }""", [level, lv or {}, equipped, shards or {}, coins])


errs = []
screens = {}
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                      '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])

    # ================= A. SP · 해금 · 1개 장착 · 모달 =================
    pg = mk(browser, 'A', 390, 844, errs=errs)
    if args.live:
        html = pg.evaluate("() => document.documentElement.outerHTML")
    else:
        html = urllib.request.urlopen('http://127.0.0.1:%d/index.html?nc=1280' % PORT).read().decode('utf-8')
    check('A1 index v1.28.44 + ?v=1.28.44', 'v1.28.44' in html and '?v=1.28.44' in html,
          {'v1284': html.count('v1.28.28'), 'files': html.count('v=1.28.3')})
    st0 = pg.evaluate(ST)
    check('A2 기본 저장본: Lv.1 · 질풍스텝 Lv.1 장착 · 질풍스텝 조각 2 · 나머지 0(잠김)',
          st0['level'] == 1 and st0['equipped'] == 'gale_step'
          and st0['shards'] == {'gale_step': 2, 'flame_smash': 0, 'iron_defense': 0, 'time_freeze': 0}
          and st0['lvMap'] == {'gale_step': 1, 'flame_smash': 0, 'iron_defense': 0, 'time_freeze': 0},
          {k: st0[k] for k in ('level', 'shards', 'equipped', 'lvMap')})

    pg.click('#growth-btn')
    pg.wait_for_timeout(150)
    pg.click('#skill-open')
    pg.wait_for_timeout(180)
    md = pg.evaluate(MODAL)
    rows = {r['id']: r for r in md.get('rows', [])}
    ok_locked = (len(rows) == 4 and rows['gale_step']['cls'].find('equipped') >= 0 and rows['gale_step']['lvl'].startswith('Lv 1')
                 and 'locked' in rows['flame_smash']['cls'] and 'Lv.16 해금' in rows['flame_smash']['tag'] and 'Lv.16 해금' in rows['flame_smash']['up']
                 and 'locked' in rows['iron_defense']['cls'] and 'Lv.30 해금' in rows['iron_defense']['tag']
                 and 'locked' in rows['time_freeze']['cls'] and 'Lv.44 해금' in rows['time_freeze']['tag']
                 and all(rows[k]['eqDisabled'] for k in ('flame_smash', 'iron_defense', 'time_freeze')))
    check('A3 스킬 모달(실제 클릭): 4종 · Lv.1은 질풍스텝만 열림 · 잠긴 스킬 Lv.16/30/44 해금 배지',
          md.get('open') and ok_locked, {k: {kk: rows[k][kk] for kk in ('cls', 'tag', 'lvl', 'up', 'eq')} for k in rows})
    screens['modal_def'] = os.path.join(OUT, 'v1280-skill-modal-390.png')
    snap(pg, screens['modal_def'])

    # A4 조각+코인 강화: 질풍스텝 Lv.1→2 (조각 2 → 0 · 코인 300 → 60)   [v1.28.44]
    pg.click('#sk-list .sk-row[data-skill="gale_step"] .sk-up')
    pg.wait_for_timeout(120)
    a4 = pg.evaluate("() => ({ st: window.__SR.skillState(), md: (" + MODAL + ")() })")
    a4r = {r['id']: r for r in a4['md']['rows']}
    check('A4-1 조각+코인 강화(실제 버튼): 질풍스텝 Lv.1→2 · 조각 2→0 · 코인 -240 · 조각 부족 비활성',
          a4['st']['lvMap']['gale_step'] == 2 and a4['st']['shards']['gale_step'] == 0
          and a4['st']['coins'] == 60 and a4r['gale_step']['pips'] == 2   # v1.28.44 — 시작 코인 420→300: 300-240=60
          and a4r['gale_step']['upDisabled'] and '조각 부족' in a4r['gale_step']['up'],
          {'lvMap': a4['st']['lvMap'], 'shards': a4['st']['shards'], 'coins': a4['st']['coins'],
           'up': a4r['gale_step']['up'], 'dis': a4r['gale_step']['upDisabled']})

    # A4-2 Lv.30: 불꽃스매시·철벽수비 해금 가능(조각+코인) · 시간정지는 Lv.44 잠김 유지
    set_skill(pg, level=30, shards={'gale_step': 0, 'flame_smash': 1, 'iron_defense': 1, 'time_freeze': 0}, coins=5000)
    pg.evaluate("() => window.__SR.ui.openSkills()")
    pg.wait_for_timeout(120)
    m5 = pg.evaluate(MODAL)
    r5 = {r['id']: r for r in m5['rows']}
    check('A4-2 Lv.30: 불꽃스매시·철벽수비 해금 가능 · 시간정지 Lv.44 잠김 유지',
          'locked' not in r5['flame_smash']['cls'] and '해금' in r5['flame_smash']['up']
          and 'locked' not in r5['iron_defense']['cls'] and 'locked' in r5['time_freeze']['cls'] and 'Lv.44 해금' in r5['time_freeze']['tag'],
          {k: {kk: r5[k][kk] for kk in ('cls', 'tag', 'up')} for k in ('flame_smash', 'iron_defense', 'time_freeze')})

    # 불꽃스매시 해금(조각1+코인240) → 장착
    pg.click('#sk-list .sk-row[data-skill="flame_smash"] .sk-up')
    pg.wait_for_timeout(100)
    pg.click('#sk-list .sk-row[data-skill="flame_smash"] .sk-eq')
    pg.wait_for_timeout(100)
    a4b = pg.evaluate("() => ({ st: window.__SR.skillState(), md: (" + MODAL + ")() })")
    check('A4-3 불꽃스매시 해금(조각1+🪙120) + 장착 → 장착 1개 · 기존 질풍스텝 장착 해제',
          a4b['st']['lvMap']['flame_smash'] == 1 and a4b['st']['shards']['flame_smash'] == 0
          and a4b['st']['coins'] == 4880 and a4b['st']['equipped'] == 'flame_smash'
          and a4b['md']['equipped'] == ['flame_smash'],
          {'lvMap': a4b['st']['lvMap'], 'shards': a4b['st']['shards'], 'coins': a4b['st']['coins'], 'equipped': a4b['md']['equipped']})
    # Lv.2~5 강화에 필요한 조각(2+4+8+14=28)과 코인을 채우고 4번 강화 → Lv.5 MAX · CD 11초
    pg.evaluate("() => { const S = window.__SR; S.save.skills.shards.flame_smash = 28; S.save.coins = 10000; S.ui.openSkills(); }")
    pg.wait_for_timeout(80)
    for _ in range(4):
        pg.click('#sk-list .sk-row[data-skill="flame_smash"] .sk-up')
        pg.wait_for_timeout(70)
    a4c = pg.evaluate("() => ({ st: window.__SR.skillState(), md: (" + MODAL + ")() })")
    r4c = {r['id']: r for r in a4c['md']['rows']}
    check('A4-4 불꽃스매시 Lv.5 MAX · 조각 28→0 · 쿨타임 15→11초 · 버튼 MAX',
          a4c['st']['lvMap']['flame_smash'] == 5 and a4c['st']['shards']['flame_smash'] == 0 and r4c['flame_smash']['pips'] == 5
          and 'MAX' in r4c['flame_smash']['up'] and '쿨 11.0초' in r4c['flame_smash']['meta']
          and 'max' in r4c['flame_smash']['cls'],
          {'lv': a4c['st']['lvMap']['flame_smash'], 'shards': a4c['st']['shards']['flame_smash'], 'meta': r4c['flame_smash']['meta'], 'up': r4c['flame_smash']['up']})
    pg.evaluate("() => { const t = document.getElementById('toast'); if (t) t.classList.remove('show'); }")
    pg.wait_for_timeout(60)
    screens['modal_unlocked'] = os.path.join(OUT, 'v1280-skill-modal-unlocked-390.png')
    snap(pg, screens['modal_unlocked'])
    # 장착 1개 토글: 질풍스텝으로 다시 장착 → 불꽃스매시 해제
    pg.click('#sk-list .sk-row[data-skill="gale_step"] .sk-eq')
    pg.wait_for_timeout(100)
    a4d = pg.evaluate(MODAL)
    check('A4-5 장착 토글: 질풍스텝 장착 시 불꽃스매시 자동 해제(항상 1개)',
          a4d['equipped'] == ['gale_step'], {'equipped': a4d['equipped']})
    pg.click('#sk-close')
    pg.wait_for_timeout(100)
    pg.click('#grow-back')
    pg.wait_for_timeout(100)

    # A5 레벨 미달 해금 거부
    a5 = pg.evaluate("""() => {
      const S = window.__SR;
      S.save.profile.level = 1; S.save.coins = 9999;
      S.save.skills.shards = { gale_step: 5, flame_smash: 5, iron_defense: 5, time_freeze: 5 };
      S.save.skills.lv = { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 };
      S.save.skills.equipped = 'gale_step';
      const out = {};
      for (const id of ['flame_smash', 'iron_defense', 'time_freeze']) out[id] = S.skills.up(id);
      out.rows = S.skills.rows().map((r) => ({ id: r.id, locked: r.locked, canUnlock: r.canUnlock, lockLabel: r.lockLabel, lv: r.level }));
      out.shards = Object.assign({}, S.save.skills.shards);
      return out;
    }""")
    check('A5 레벨 미달 스킬 투자 거부(Lv.16/30/44 해금 조건)',
          all(a5[k]['ok'] is False and a5[k]['reason'] == 'level' for k in ('flame_smash', 'iron_defense', 'time_freeze'))
          and a5['shards']['flame_smash'] == 5 and a5['shards']['time_freeze'] == 5
          and a5['flame_smash']['level'] == 16 and a5['iron_defense']['level'] == 30 and a5['time_freeze']['level'] == 44
          and all(r['locked'] for r in a5['rows'] if r['id'] != 'gale_step'),
          {k: a5[k] for k in ('flame_smash', 'iron_defense', 'time_freeze', 'shards')})

    # A6 레벨업마다 스킬 조각 +1 (v1.28.28 — SP 화폐 제거)
    a6 = pg.evaluate("""async () => {
      const P = await import('./js/progress.js?v=1.28.44');
      const S = window.__SR;
      S.save.profile.level = 1; S.save.profile.exp = 0;
      S.save.skills.shards = { gale_step: 0, flame_smash: 0, iron_defense: 0, time_freeze: 0 };
      S.save.skills.lv = { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 };
      const e = P.addExp(2810);
      const tot = Object.values(S.save.skills.shards).reduce((a, b) => a + b, 0);
      return { level: S.save.profile.level, total: tot, shards: S.save.skills.shards, sp: S.save.skills.sp, ups: e.levelUps };
    }""")
    check('A6 레벨업마다 스킬 조각 +1 지급(누적 레벨업 2회 → 조각 +2 · SP 화폐 없음)',
          a6['level'] == 3 and a6['total'] == 2 and a6['sp'] == 0 and len(a6['ups']) == 2 and all(u.get('shard') for u in a6['ups']),
          a6)

    # A7 기존 저장본(스킬·상자 필드 없음 · Lv.46) → 소급: SP 46 → 조각 92(4종 균등 23) · 기존 rating 1000 → 트로피 100 · 상자 1칸
    old_save = json.dumps({'v': 2, 'coins': 500,
                           'profile': {'level': 46, 'exp': 0, 'totalExp': 0, 'tokens': 0},
                           'settings': {'diff': 'rookie', 'mode': 11, 'style': 'attacker'}})
    pg_old = mk(browser, 'Aold', 390, 844, errs=errs,
                init_script="localStorage.setItem('smashrally3d.save.v1', %s);" % json.dumps(old_save))
    st_old = pg_old.evaluate(ST)
    pg_old.click('#growth-btn')
    pg_old.wait_for_timeout(150)
    pg_old.click('#skill-open')
    pg_old.wait_for_timeout(150)
    md_old = pg_old.evaluate(MODAL)
    rold = {r['id']: r for r in md_old['rows']}
    pg_old.click('#sk-list .sk-row[data-skill="time_freeze"] .sk-up')
    pg_old.wait_for_timeout(100)
    pg_old.click('#sk-list .sk-row[data-skill="time_freeze"] .sk-eq')
    pg_old.wait_for_timeout(100)
    st_old2 = pg_old.evaluate(ST)
    mig = pg_old.evaluate("() => ({ trophy: window.__SR.save.trophy, chests: window.__SR.save.chests.slots.map(c => c ? c.type : null), coins: window.__SR.save.coins })")
    check('A7 기존 저장본(Lv.46·스킬/상자 없음) 마이그레이션: SP→조각 92 균등 배분 · 트로피 100 · 나무상자 1칸 · 시간정지 즉시 해금/장착',
          st_old['level'] == 46 and st_old['shards'] == {'gale_step': 23, 'flame_smash': 23, 'iron_defense': 23, 'time_freeze': 23}
          and st_old['equipped'] == 'gale_step'
          and st_old['lvMap'] == {'gale_step': 1, 'flame_smash': 0, 'iron_defense': 0, 'time_freeze': 0}
          and 'locked' not in rold['time_freeze']['cls'] and st_old2['lvMap']['time_freeze'] == 1
          and st_old2['shards']['time_freeze'] == 22 and st_old2['coins'] == 380 and st_old2['equipped'] == 'time_freeze'
          and mig['trophy'] == 100 and mig['chests'] == ['wood', None, None, None],
          {'before': {k: st_old[k] for k in ('level', 'shards', 'equipped', 'lvMap')},
           'tfRow': {kk: rold['time_freeze'][kk] for kk in ('cls', 'up', 'tag')},
           'after': {k: st_old2[k] for k in ('shards', 'coins', 'equipped', 'lvMap')}, 'mig': mig})
    pg_old.context.close()

    # ================= B. 인게임 스킬 =================
    # B1 레이아웃(390) — 레일리 상태에서 모든 HUD 요소 겹침 없음
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'rookie', view: '3p' }); S.step(0.3); }")
    set_skill(pg, level=10, sp=0, lv={'gale_step': 1, 'flame_smash': 0, 'iron_defense': 0, 'time_freeze': 0}, equipped='gale_step')
    pg.evaluate("() => { const S = window.__SR, G = S.G; S.start({ diff: 'rookie', view: '3p' }); S.step(0.25); S.setupRally({ shots: 3, px: 0, pz: -2.6 }); G.phase = 'rally'; G.sh.serveHold = true; S.step(0.05); }")
    lay390 = pg.evaluate(OVERLAP)
    check('B1-1 390×844 인게임: 스킬 버튼·점프·스틱·특수버튼·점수판 등 겹침 0 · 가로 넘침 0',
          not lay390['pairs'] and not lay390['off'] and lay390['sw'] <= lay390['cw'] and lay390['items']['skillBtn'] is not None,
          {'pairs': lay390['pairs'], 'off': lay390['off'], 'skillBtn': lay390['items']['skillBtn'], 'sw': lay390['sw']})

    # B2 질풍스텝: 버튼 클릭 → 시전 게이지/충전 오라 → (시전 중 이동) → 발동 → 쿨타임
    gale = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      S.save.skills.lv = { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 };
      S.save.skills.equipped = 'gale_step'; S.save.profile.level = 46;
      S.start({ diff: 'rookie', view: '3p' }); S.step(0.2); S.ui.hint('');
      S.setupRally({ shots: 3, px: 0, pz: -2.6 }); G.phase = 'rally'; G.sh.serveHold = true; G.lastHit = 'ai';
      return S.skillState();
    }""")
    pg.click('#skill-btn')
    a0 = pg.evaluate(ST)
    check('B2-1 스킬 버튼 클릭 → 즉시 발동 아님: 시전 시작(0.45초) · 상단 시전 게이지 · 충전 오라 · 버튼 시전 상태',
          a0['cast'] and a0['cast']['id'] == 'gale_step' and abs(a0['cast']['dur'] - 0.45) < 0.01
          and a0['active'] is None and a0['castBar'] and '시전 중' in a0['castBarText'] and 'gale' not in (a0['castBarText'] or '').lower()
          and '질풍스텝' in a0['castBarText'] and a0['auraMe'] and a0['auraMeMode'] == 'charge' and a0['auraMeColor'] == '#ffd166'
          and 'casting' in a0['btnClass'],
          {k: a0[k] for k in ('cast', 'active', 'castBar', 'castBarText', 'auraMe', 'auraMeMode', 'auraMeColor', 'btnClass')})
    pg.wait_for_timeout(60)
    screens['ingame_cast'] = os.path.join(OUT, 'v1280-ingame-cast-390.png')
    snap(pg, screens['ingame_cast'])
    mid = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      S.step(0.2);
      window.__fillEl = document.getElementById('skill-cast-fill');
      window.__barEl = document.querySelector('#skill-cast .sc-bar');
      return { styleW: window.__fillEl.style.width, st: S.skillState() };
    }""")
    pg.wait_for_timeout(90)
    mid2 = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      const fillW = window.__fillEl.getBoundingClientRect().width;
      const barW = window.__barEl.getBoundingClientRect().width;
      const st = S.skillState();
      // 시전 중 이동 가능 확인: 왼쪽 스틱으로 0.2초 이동
      const x0 = S.P.x, z0 = S.P.z, si0 = S.P.stepIndex || 0;
      S.input.move.x = 1; S.input.move.y = 0;
      S.step(0.18);
      S.input.move.x = 0; S.input.move.y = 0;
      const st2 = S.skillState();
      return { frac: st.cast && st.cast.frac, fillPct: Math.round(100 * fillW / barW), styleW: st.styleW, castBar: st.castBar,
        moved: +Math.hypot(S.P.x - x0, S.P.z - z0).toFixed(2), steps: (S.P.stepIndex || 0) - si0,
        stillCasting: !!st2.cast, castT: st2.cast && st2.cast.t, legs: S.legs() };
    }""")
    mid['frac'] = mid2['frac'] if False else mid['st']['cast']['frac']
    ok_legs = all(isinstance(mid2['legs'][k], (int, float)) and mid2['legs'][k] == mid2['legs'][k] for k in ('hipL', 'hipR', 'kneeL', 'kneeR'))
    check('B2-2 시전 중: 게이지가 차오르고(약 44%) · 이동·스텝 가능(자세 유지) · 아직 발동 전',
          mid['st']['castBar'] and 20 <= mid2['fillPct'] <= 80 and mid2['moved'] > 0.15 and mid2['steps'] >= 1
          and mid2['stillCasting'] and mid2['castT'] >= 0.35 and ok_legs,
          {'frac': mid['st']['cast']['frac'], 'styleW': mid['styleW'], 'fillPct': mid2['fillPct'], 'moved': mid2['moved'], 'steps': mid2['steps'],
           'stillCasting': mid2['stillCasting'], 'castT': mid2['castT'], 'legs': {k: mid2['legs'][k] for k in ('hipL', 'hipR', 'kneeL', 'kneeR')}})
    act = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      S.step(0.3);
      const st = S.skillState();
      return st;
    }""")
    check('B2-3 시전 종료 → 질풍스텝 발동: 3.5초 지속 · 쿨타임 12초 · 청록 활성 오라 · 버튼 active',
          act['cast'] is None and act['active'] and act['active']['id'] == 'gale_step' and abs(act['active']['dur'] - 3.5) < 0.01
          and abs(act['cdMax'] - 12) < 0.01 and 11.5 < act['cd'] <= 12.0 and act['auraMe'] and act['auraMeMode'] == 'active'
          and act['auraMeColor'] == '#1fa88c' and 'active' in act['btnClass'] and not act['castBar'],
          {k: act[k] for k in ('cast', 'active', 'cd', 'cdMax', 'auraMeColor', 'auraMeMode', 'btnClass', 'castBar')})
    screens['ingame_gale'] = os.path.join(OUT, 'v1280-ingame-gale-390.png')
    snap(pg, screens['ingame_gale'])
    # 같은 스킬 재입력 → 쿨타임 차단
    pg.click('#skill-btn')
    blk = pg.evaluate("() => ({ st: window.__SR.skillState(), callout: document.getElementById('callout').textContent })")
    check('B2-4 쿨타임 중 재입력 차단(시전 안 됨 · 재사용 대기 안내)',
          blk['st']['cast'] is None and blk['st']['cd'] > 0 and '재사용 대기' in blk['callout'],
          {'cd': blk['st']['cd'], 'callout': blk['callout']})

    # B2-5 질풍스텝 이동 속도 실측(정상 vs 버프) + 스텝/자세
    move = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      const run = (cast) => {
        S.save.skills.lv.gale_step = 1; S.save.skills.equipped = 'gale_step'; S.save.profile.level = 46;
        S.start({ diff: 'rookie', view: '3p' }); S.step(0.15);
        S.setupRally({ shots: 3, px: 0, pz: -2.6 }); G.phase = 'rally'; G.sh.serveHold = true; G.lastHit = 'ai';
        if (cast) { S.skillTap(); S.step(0.5); }
        S.P.x = 0; S.P.z = -2.6; S.P.vx = 0; S.P.vz = 0; S.P.stepT = 0; S.P.stepHold = 0; S.P.smx = 0; S.P.smz = 0;
        S.input.move.x = 1; S.input.move.y = 0;
        const x0 = S.P.x; let stepDurs = [], steps0 = S.P.stepIndex || 0, lastIdx = steps0;
        for (let i = 0; i < 30; i++) { S.step(1 / 60); if ((S.P.stepIndex || 0) !== lastIdx) { lastIdx = S.P.stepIndex; stepDurs.push(S.P.stepDur); } }
        S.input.move.x = 0;
        return { d: +Math.abs(S.P.x - x0).toFixed(3), steps: (S.P.stepIndex || 0) - steps0, minStepT: Math.min(...stepDurs), maxStepT: Math.max(...stepDurs),
          active: S.skillState().active && S.skillState().active.id };
      };
      const base = run(false); const gale = run(true);
      return { base: base.d, gale: gale.d, ratio: +(gale.d / base.d).toFixed(3), baseSteps: base.steps, galeSteps: gale.steps,
        minStepT: +gale.minStepT.toFixed(3), maxStepT: +gale.maxStepT.toFixed(3) };
    }""")
    check('B2-5 질풍스텝 이동 속도 ×1.35 실측 · 스텝 시간이 정상 범위(0.125~0.21초) · 발 끊김 없음',
          1.24 <= move['ratio'] <= 1.48 and move['galeSteps'] >= 2 and 0.12 <= move['minStepT'] <= move['maxStepT'] <= 0.22,
          move)

    # 질풍스텝 발동 중 스텝(이동) 자세 캡처 — 자세·발 순서가 무너지지 않는지 눈으로 확인용
    pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      S.save.skills.lv = { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 };
      S.save.skills.equipped = 'gale_step'; S.save.profile.level = 46;
      S.start({ diff: 'rookie', view: '3p' }); S.step(0.15); S.ui.hint('');
      S.setupRally({ shots: 3, px: 0, pz: -2.6 }); G.phase = 'rally'; G.sh.serveHold = true; G.lastHit = 'ai';
      S.skillTap(); S.step(0.5);
      S.P.x = -0.8; S.P.z = -2.4; S.input.move.x = 1; S.input.move.y = 0.35;
      for (let i = 0; i < 9; i++) S.step(1 / 60);
      S.input.move.x = 0; S.input.move.y = 0;
    }""")
    pg.wait_for_timeout(80)
    screens['ingame_gale_step'] = os.path.join(OUT, 'v1280-ingame-gale-step-390.png')
    snap(pg, screens['ingame_gale_step'])

    # B3 불꽃스매시: 시전 → 활성 오라 → 결정적(deterministic) 타구 속도 비교
    flame = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      const realR = Math.random;
      // 기준 스매시 (스킬 없음)
      S.save.skills.lv = { gale_step: 1, flame_smash: 1, iron_defense: 0, time_freeze: 0 };
      S.save.skills.equipped = 'gale_step'; S.save.profile.level = 46;
      S.start({ diff: 'rookie', view: '3p' }); S.step(0.15);
      Math.random = () => 0.5;
      S.setupRally({ shots: 2, px: 0, pz: -2.6, x: 0, y: 2.35, z: -1.95, vx: 0, vy: -0.4, vz: 0, from: 'ai' });
      G.phase = 'rally'; G.lastHit = 'ai';
      S.swing({ type: 'smash', power: 0.88, aim: 0 });
      let baseInfo = null;
      for (let i = 0; i < 30; i++) { S.step(1 / 60); baseInfo = S.lastShotInfo(); if (baseInfo && baseInfo.type === 'smash') break; }
      Math.random = realR;
      const baseSpeed = baseInfo ? baseInfo.speed : 0;
      // 불꽃스매시: 장착 → 시전(게이지/충전 오라) → 발동
      S.save.skills.equipped = 'flame_smash';
      S.start({ diff: 'rookie', view: '3p' }); S.step(0.15); S.ui.hint('');
      S.setupRally({ shots: 2, px: 0, pz: -2.6 }); G.phase = 'rally'; G.sh.serveHold = true; G.lastHit = 'ai';
      S.skillTap();
      const c0 = S.skillState();
      S.step(0.25); const c1 = S.skillState();
      S.step(0.3); const c2 = S.skillState();
      return { baseSpeed, cast: { id: c0.cast && c0.cast.id, dur: c0.cast && c0.cast.dur, bar: c0.castBar, text: c0.castBarText, aura: c0.auraMe, mode: c0.auraMeMode },
        mid: { frac: c1.cast && c1.cast.frac, bar: c1.castBar, aura: c1.auraMe }, active: c2.active, cd: c2.cd, cdMax: c2.cdMax,
        auraColor: c2.auraMeColor, btn: c2.btnClass };
    }""")
    check('B3-1 불꽃스매시 시전(0.5초): 시전 게이지·충전 오라 → 발동(6초 유지 · 쿨 15초 · 주황 오라)',
          flame['cast']['id'] == 'flame_smash' and abs(flame['cast']['dur'] - 0.5) < 0.01 and flame['cast']['bar']
          and '시전 중' in flame['cast']['text'] and flame['cast']['aura'] and flame['cast']['mode'] == 'charge'
          and 0.3 <= flame['mid']['frac'] <= 0.7 and flame['mid']['bar']
          and flame['active'] and flame['active']['id'] == 'flame_smash' and abs(flame['active']['dur'] - 6) < 0.01
          and abs(flame['cdMax'] - 15) < 0.01 and flame['auraColor'] == '#e0562f' and 'active' in flame['btn'],
          {'cast': flame['cast'], 'mid': flame['mid'], 'active': flame['active'], 'cdMax': flame['cdMax'], 'auraColor': flame['auraColor']})
    screens['ingame_flame_aura'] = os.path.join(OUT, 'v1280-ingame-flame-aura-390.png')
    pg.wait_for_timeout(120)
    snap(pg, screens['ingame_flame_aura'])
    fh = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      const realR = Math.random; Math.random = () => 0.5;
      S.setupRally({ shots: 2, px: 0, pz: -2.6, x: 0, y: 2.35, z: -1.95, vx: 0, vy: -0.4, vz: 0, from: 'ai' });
      G.phase = 'rally'; G.lastHit = 'ai';
      const pre = S.skillState();
      S.swing({ type: 'smash', power: 0.88, aim: 0 });
      let hitState = null, info = null;
      for (let i = 0; i < 30; i++) {
        S.step(1 / 60); info = S.lastShotInfo(); const st = S.skillState();
        if (st.flameUsed > 0) { hitState = st; break; }
      }
      for (let i = 0; i < 3; i++) S.step(1 / 60);
      const after = S.skillState();
      Math.random = realR;
      return { preActive: pre.active, fuel: after.flameUsed, shFx: after.shFx, k: after.lastFlameK,
        activeAfter: after.active, cd: after.cd, hitSpeed: info && info.speed, flameFlag: !!(info && info.flame), type: info && info.type };
    }""")
    screens['ingame_flame'] = os.path.join(OUT, 'v1280-ingame-flame-390.png')
    pg.wait_for_timeout(90)
    snap(pg, screens['ingame_flame'])
    check('B3-2 불꽃스매시 타구: 기준 스매시보다 초고속(×1.28 이내 코트 안 보정) · 불꽃 궤적 · 1회 소모',
          fh['fuel'] == 1 and fh['shFx'] == 'flame' and fh['activeAfter'] is None and fh['k'] >= 1.2
          and fh['hitSpeed'] > flame['baseSpeed'] * 1.1 and fh['flameFlag'] and fh['cd'] > 0,
          {'baseSpeed': flame['baseSpeed'], 'flameSpeed': fh['hitSpeed'], 'ratio': round(fh['hitSpeed'] / max(1, flame['baseSpeed']), 3),
           'k': fh['k'], 'shFx': fh['shFx'], 'fuel': fh['fuel'], 'activeAfter': fh['activeAfter']})

    # B4 철벽수비: 시전 → 황금 방패 오라 → 코트 구석 공 자동 추적·리턴
    iron = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      S.save.skills.lv = { gale_step: 1, flame_smash: 0, iron_defense: 1, time_freeze: 0 };
      S.save.skills.equipped = 'iron_defense'; S.save.profile.level = 46;
      S.start({ diff: 'rookie', view: '3p' }); S.step(0.15); S.ui.hint('');
      S.setupRally({ shots: 2, px: 0, pz: -2.6 }); G.phase = 'rally'; G.sh.serveHold = true; G.lastHit = 'ai';
      S.skillTap();
      const c0 = S.skillState(); S.step(0.25); const c1 = S.skillState(); S.step(0.3); const c2 = S.skillState();
      return { cast: { id: c0.cast && c0.cast.id, dur: c0.cast && c0.cast.dur, bar: c0.castBar, text: c0.castBarText, aura: c0.auraMe, mode: c0.auraMeMode },
        midFrac: c1.cast && c1.cast.frac, active: c2.active, cd: c2.cd, cdMax: c2.cdMax, auraColor: c2.auraMeColor, btn: c2.btnClass };
    }""")
    check('B4-1 철벽수비 시전(0.5초): 게이지/충전 오라 → 발동(3.0초 · 쿨 16초 · 황금 방패 오라)',
          iron['cast']['id'] == 'iron_defense' and abs(iron['cast']['dur'] - 0.5) < 0.01 and iron['cast']['bar']
          and '시전 중' in iron['cast']['text'] and iron['cast']['aura'] and iron['cast']['mode'] == 'charge'
          and 0.3 <= iron['midFrac'] <= 0.7 and iron['active'] and iron['active']['id'] == 'iron_defense'
          and abs(iron['active']['dur'] - 3.0) < 0.01 and abs(iron['cdMax'] - 16) < 0.01
          and iron['auraColor'] == '#d99b1a' and 'active' in iron['btn'],
          {'cast': iron['cast'], 'midFrac': iron['midFrac'], 'active': iron['active'], 'cdMax': iron['cdMax'], 'auraColor': iron['auraColor']})
    screens['ingame_iron'] = os.path.join(OUT, 'v1280-ingame-iron-390.png')
    pg.wait_for_timeout(120)
    snap(pg, screens['ingame_iron'])
    isave = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      const hits0 = G.matchStats.hits, miss0 = G.matchStats.miss;
      // 코트 구석으로 강하게 떨어지는 공 (플레이어는 센터에 있음)
      S.setupRally({ shots: 2, px: 0, pz: -2.6, x: 1.9, y: 2.0, z: -3.6, vx: 0.25, vy: -1.6, vz: -1.6, from: 'ai' });
      G.phase = 'rally'; G.lastHit = 'ai';
      let saved = null;
      for (let i = 0; i < 150; i++) {
        S.step(1 / 60);
        if (G.matchStats.hits > hits0) { saved = { hits: G.matchStats.hits, save: S.skillState().ironSaves, px: +S.P.x.toFixed(2), pz: +S.P.z.toFixed(2), info: S.lastShotInfo(), q: G.sh.hitQuality, phase: G.phase, body: S.poseInfo() }; break; }
        if (G.phase !== 'rally') break;
      }
      return { saved, missDelta: G.matchStats.miss - miss0, moved: saved ? Math.hypot(saved.px, saved.pz + 2.6) : 0 };
    }""")
    sv = isave['saved']
    check('B4-2 철벽수비: 구석 공을 자동 추적·자동 리턴(힛 +1 · 미스 0 · 코트 안 리턴)',
          bool(sv) and isave['missDelta'] == 0 and sv['save'] >= 1 and isave['moved'] > 0.8
          and sv['info'] and abs(sv['info']['targetX']) <= 2.6 and 0 <= sv['info']['targetZ'] <= 6.5
          and sv['info']['type'] in ('clear', 'lift'),
          {'saved': sv and {k: sv[k] for k in ('hits', 'save', 'px', 'pz', 'q', 'phase')}, 'info': sv and sv['info'], 'missDelta': isave['missDelta'], 'moved': round(isave['moved'], 2)})

    pg.wait_for_timeout(50)
    screens['ingame_iron_hit'] = os.path.join(OUT, 'v1280-ingame-iron-hit-390.png')
    snap(pg, screens['ingame_iron_hit'])

    # B5 시간정지: 시전 → 슬로우(셔틀 0.35배 · AI 0.35배) · 비네트 · 오라
    freeze = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      S.save.skills.lv = { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 1 };
      S.save.skills.equipped = 'time_freeze'; S.save.profile.level = 46;
      // 기준 셔틀 비행 거리 (0.5초)
      S.start({ diff: 'rookie', view: '3p' }); S.step(0.15);
      S.setupRally({ shots: 3, x: 0, y: 2.6, z: 1.0, vx: 0.5, vy: 2.0, vz: -4.0, from: 'ai' }); G.phase = 'rally'; G.lastHit = 'ai';
      const x0 = G.sh.x, z0 = G.sh.z; for (let i = 0; i < 30; i++) S.step(1 / 60);
      const baseD = Math.hypot(G.sh.x - x0, G.sh.z - z0);
      // 시전
      S.start({ diff: 'rookie', view: '3p' }); S.step(0.15); S.ui.hint('');
      S.setupRally({ shots: 3, px: 0, pz: -2.6 }); G.phase = 'rally'; G.sh.serveHold = true; G.lastHit = 'ai';
      S.skillTap();
      const c0 = S.skillState(); S.step(0.3); const c1 = S.skillState(); S.step(0.4); const c2 = S.skillState();
      return { baseD: +baseD.toFixed(3),
        cast: { id: c0.cast && c0.cast.id, dur: c0.cast && c0.cast.dur, bar: c0.castBar, text: c0.castBarText, aura: c0.auraMe, mode: c0.auraMeMode },
        midFrac: c1.cast && c1.cast.frac, active: c2.active, cd: c2.cd, cdMax: c2.cdMax, auraColor: c2.auraMeColor, btn: c2.btnClass,
        freezeShuttle: c2.freezeShuttle, freezeOpp: c2.freezeOpp, slowMe: c2.slowMe, vignette: c2.vignette };
    }""")
    screens['ingame_freeze'] = os.path.join(OUT, 'v1280-ingame-freeze-390.png')
    pg.wait_for_timeout(160)
    snap(pg, screens['ingame_freeze'])
    frz = pg.evaluate("""(baseD) => {
      const S = window.__SR, G = S.G;
      // 발동 중 셔틀 비행 거리 (0.5초)
      S.setupRally({ shots: 3, x: 0, y: 2.6, z: 1.0, vx: 0.5, vy: 2.0, vz: -4.0, from: 'ai' }); G.phase = 'rally'; G.lastHit = 'ai';
      const x0 = G.sh.x, z0 = G.sh.z; for (let i = 0; i < 30; i++) S.step(1 / 60);
      const frzD = Math.hypot(G.sh.x - x0, G.sh.z - z0);
      const stF = S.skillState();
      // AI 이동 감속 실측: 발동 중 0.4초 vs 종료 후 0.4초
      const oppRun = () => { const o = S.opponent; o.x = 0; o.z = 3.0; o.vx = 0; o.vz = 0; o.predicted = { x: 2.4, z: 4.0, t: 1 }; o.phase = 'chase'; o.reactionT = 0; G.phase = 'rally'; G.sh.serveHold = true; G.lastHit = 'ai'; const sx = o.x, sz = o.z; for (let i = 0; i < 24; i++) S.tick(1 / 60); return Math.hypot(o.x - sx, o.z - sz); };
      G.skill.freezeOpp = Math.max(G.skill.freezeOpp, 1.6);
      const oppSlow = oppRun();
      S.step(1.8);
      const oppFast = oppRun();
      return { baseD, frzD: +frzD.toFixed(3), ratio: +(frzD / baseD).toFixed(3),
        freezeShuttle: stF.freezeShuttle, freezeOpp: stF.freezeOpp, slowMe: stF.slowMe, vignette: stF.vignette,
        oppSlow: +oppSlow.toFixed(2), oppFast: +oppFast.toFixed(2), oppRatio: +(oppSlow / Math.max(0.01, oppFast)).toFixed(3) };
    }""", freeze['baseD'])
    check('B5-1 시간정지 시전(0.55초): 게이지/충전 오라 → 발동(2.2초 · 쿨 20초 · 청보라 오라 · 비네트)',
          freeze['cast']['id'] == 'time_freeze' and abs(freeze['cast']['dur'] - 0.55) < 0.01 and freeze['cast']['bar']
          and '시전 중' in freeze['cast']['text'] and freeze['cast']['aura'] and freeze['cast']['mode'] == 'charge'
          and 0.3 <= freeze['midFrac'] <= 0.75 and freeze['active'] and freeze['active']['id'] == 'time_freeze'
          and abs(freeze['active']['dur'] - 2.2) < 0.01 and abs(freeze['cdMax'] - 20) < 0.01
          and freeze['auraColor'] == '#5f6dff' and freeze['vignette'] > 0.4 and 'active' in freeze['btn'],
          {'cast': freeze['cast'], 'midFrac': freeze['midFrac'], 'active': freeze['active'], 'cdMax': freeze['cdMax'], 'auraColor': freeze['auraColor'], 'vignette': freeze['vignette']})
    check('B5-2 시간정지 발동: 셔틀콕 0.35배 슬로우 모션 · AI 이동 0.35배 감속 실측',
          0.26 <= frz['ratio'] <= 0.44 and frz['freezeShuttle'] > 0 and frz['freezeOpp'] > 0
          and 0.26 <= frz['oppRatio'] <= 0.44,
          {'baseD': frz['baseD'], 'frzD': frz['frzD'], 'shuttleRatio': frz['ratio'],
           'oppSlow': frz['oppSlow'], 'oppFast': frz['oppFast'], 'oppRatio': frz['oppRatio'],
           'freezeShuttle': frz['freezeShuttle'], 'freezeOpp': frz['freezeOpp'], 'slowMe': frz['slowMe']})

    # B6 AI 난이도별 대표 스킬
    ai = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      const out = {};
      for (const k of ['rookie', 'mid', 'pro', 'elite']) {
        S.start({ diff: k, view: '3p' }); S.step(0.1);
        const a0 = S.skillState().ai;
        S.setupRally({ shots: 3, px: 0, pz: -2.6, x: 0.4, y: 2.4, z: -1.2, vx: 0, vy: -1, vz: -2, from: 'me' });
        G.phase = 'rally'; G.lastHit = 'me'; G.rallyShots = 2;
        if (G.skill.ai) G.skill.ai.cd = 0;
        const rr = Math.random; Math.random = () => 0;
        S.step(0.1); const cast = S.skillState().ai && S.skillState().ai.cast;
        S.step(0.65); const st = S.skillState();
        Math.random = rr;
        out[k] = { a0: a0 ? { id: a0.id, lv: a0.lv } : null, cast: cast ? { dur: cast.dur } : null,
          active: st.ai && st.ai.active, uses: st.ai && st.ai.uses, slowMe: st.slowMe, freezeOpp: st.freezeOpp,
          freezeShuttle: st.freezeShuttle, vignette: st.vignette, auraOpp: st.auraOpp, auraOppColor: st.auraOppColor };
      }
      return out;
    }""")
    check('B6 싱글 AI: 초보 스킬 없음 · 중수 불꽃스매시(Lv.2) · 고수 철벽수비(Lv.3) · 선수 시간정지(Lv.4)',
          ai['rookie']['a0'] is None and ai['rookie']['uses'] is None
          and ai['mid']['a0'] == {'id': 'flame_smash', 'lv': 2} and ai['mid']['active'] and ai['mid']['active']['id'] == 'flame_smash' and ai['mid']['auraOppColor'] == '#e0562f'
          and ai['pro']['a0'] == {'id': 'iron_defense', 'lv': 3} and ai['pro']['active'] and ai['pro']['active']['id'] == 'iron_defense' and ai['pro']['auraOppColor'] == '#d99b1a'
          and ai['elite']['a0'] == {'id': 'time_freeze', 'lv': 4} and ai['elite']['active'] and ai['elite']['active']['id'] == 'time_freeze'
          and ai['elite']['slowMe'] > 0 and ai['elite']['freezeShuttle'] > 0 and ai['elite']['vignette'] > 0.4 and ai['elite']['auraOppColor'] == '#5f6dff',
          {k: {kk: ai[k][kk] for kk in ('a0', 'active', 'uses', 'slowMe', 'vignette', 'auraOppColor')} for k in ai})

    # ================= C. 320×568 레이아웃 =================
    pg_s = mk(browser, 'C', 320, 568, errs=errs)
    pg_s.click('#growth-btn')
    pg_s.wait_for_timeout(150)
    pg_s.click('#skill-open')
    pg_s.wait_for_timeout(150)
    md320 = pg_s.evaluate(MODAL)
    snap(pg_s, os.path.join(OUT, 'v1280-skill-modal-320.png'))
    pg_s.click('#sk-close')
    pg_s.evaluate("""() => {
      const S = window.__SR, G = S.G;
      S.save.profile.level = 46; S.save.skills.lv = { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 1 };
      S.save.skills.equipped = 'time_freeze';
      S.start({ diff: 'rookie', view: '3p' }); S.step(0.2); S.ui.hint('');
      S.setupRally({ shots: 3, px: 0, pz: -2.6 }); G.phase = 'rally'; G.sh.serveHold = true; G.lastHit = 'ai';
      S.skillTap(); S.step(0.25);
    }""")
    pg_s.wait_for_timeout(80)
    lay320 = pg_s.evaluate(OVERLAP)
    snap(pg_s, os.path.join(OUT, 'v1280-ingame-cast-320.png'))
    pg_s.evaluate("() => { const S = window.__SR; S.step(0.35); }")
    pg_s.wait_for_timeout(60)
    snap(pg_s, os.path.join(OUT, 'v1280-ingame-freeze-320.png'))
    check('C1 320×568: 스킬 모달 가로 넘침 0',
          md320.get('open') and md320['scrollW'] <= md320['clientW'], {'sw': md320.get('scrollW'), 'cw': md320.get('clientW'), 'h': md320.get('h')})
    check('C2 320×568 인게임: 스킬 버튼·시전 게이지 겹침 0 · 가로 넘침 0',
          not lay320['pairs'] and not lay320['off'] and lay320['sw'] <= lay320['cw']
          and lay320['items']['skillBtn'] is not None and lay320['items']['skillCast'] is not None,
          {'pairs': lay320['pairs'], 'off': lay320['off'], 'skillBtn': lay320['items']['skillBtn'], 'skillCast': lay320['items']['skillCast'], 'sw': lay320['sw']})

    # ================= D. 1:1 온라인(실제 2브라우저 WebSocket) =================
    H = mk(browser, 'host', 390, 844, errs=errs)
    Gp = mk(browser, 'guest', 390, 844, errs=errs)
    for pgx, (sid, lv) in [(H, ('flame_smash', 1)), (Gp, ('time_freeze', 1))]:
        pgx.evaluate("""([sid, lv]) => {
          const S = window.__SR; S.save.profile.level = 46; S.save.skills.sp = 5;
          S.save.skills.lv = { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 };
          S.save.skills.lv[sid] = lv; S.save.skills.equipped = sid;
          localStorage.setItem('smashrally3d.save.v1', JSON.stringify(S.save));
        }""", [sid, lv])
    H.reload(wait_until='load'); H.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000); H.wait_for_timeout(300)
    Gp.reload(wait_until='load'); Gp.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000); Gp.wait_for_timeout(300)
    H.click('#online-duel-btn'); H.wait_for_timeout(250); H.fill('#oc-nick', '호스트'); H.click('#oc-create')
    wait_for(lambda: H.evaluate("() => !document.getElementById('room').classList.contains('hidden')"))
    code = H.evaluate("() => document.getElementById('room-code').textContent.trim()")
    Gp.click('#online-duel-btn'); Gp.wait_for_timeout(250); Gp.fill('#oc-nick', '게스트'); Gp.fill('#oc-code', code); Gp.click('#oc-join')
    wait_for(lambda: Gp.evaluate("() => !document.getElementById('room').classList.contains('hidden')"))
    wait_for(lambda: H.evaluate("() => !!window.__ONLINE.peer") and Gp.evaluate("() => !!window.__ONLINE.peer"))
    Gp.click('#room-ready'); H.wait_for_timeout(120); H.click('#room-ready')

    def stepbot(n=1, cap=99, miss=0.0):
        H.evaluate(BOT, {'n': n, 'miss': miss, 'cap': cap}); Gp.evaluate(BOT, {'n': n, 'miss': miss, 'cap': cap})

    def tick(n=1):
        H.evaluate("(n) => { for (let i = 0; i < n; i++) window.__SR.tick(1 / 60); }", n)
        Gp.evaluate("(n) => { for (let i = 0; i < n; i++) window.__SR.tick(1 / 60); }", n)

    t0 = time.time()
    while time.time() - t0 < 20:
        stepbot(1)
        if H.evaluate("() => window.__ONLINE.state") == 'playing' and Gp.evaluate("() => window.__ONLINE.state") == 'playing':
            break
        time.sleep(1 / 60)
    # 실제 봇으로 잠깐 정상 랠리 확인
    max_rally = 0; sides = set(); t0 = time.time()
    while time.time() - t0 < 4.0:
        stepbot(1); time.sleep(1 / 60)
        hs = H.evaluate("() => ({ r: window.__SR.G.rallyShots || 0, lh: window.__SR.G.lastHit, ph: window.__SR.G.phase })")
        max_rally = max(max_rally, hs['r']); sides.add(hs['lh'])
        if max_rally >= 2 and len(sides) >= 2:
            break
    D0 = {'maxRally': max_rally, 'sides': sorted(x for x in sides if x), 'eqH': H.evaluate(ST)['equipped'], 'eqG': Gp.evaluate(ST)['equipped']}
    check('D1 1:1 매칭(실제 클릭·방 코드·준비·카운트다운) 후 실제 랠리 진행 · 양쪽 장착 스킬 확인',
          D0['maxRally'] >= 2 and len(D0['sides']) >= 2 and D0['eqH'] == 'flame_smash' and D0['eqG'] == 'time_freeze', D0)

    # 안정적 검증을 위해 서브를 손에 든 채 랠리 상태 유지(실제 스킬 패킷은 WebSocket 으로 오갑니다)
    ctrl = "() => { const S = window.__SR, G = S.G; G.phase = 'rally'; G.serveTaken = true; G.sh.serveHold = true; G.lastHit = 'ai'; G.rallyShots = 3; }"
    H.evaluate(ctrl); Gp.evaluate(ctrl)

    # D2 호스트 불꽃스매시: 실제 버튼 클릭 → 게스트에 시전(충전 오라·게이지) → 발동 동기화
    H.click('#skill-btn')
    h0 = H.evaluate(ST)
    tick(6); time.sleep(0.05); tick(2)
    g_cast = Gp.evaluate(ST)
    t0 = time.time(); h_act = None; g_act = None
    while time.time() - t0 < 1.8:
        tick(1); time.sleep(0.015)
        h_act = H.evaluate(ST); g_act = Gp.evaluate(ST)
        if h_act['active'] and g_act['remoteActive']:
            break
    tick(2); time.sleep(0.03)
    h_act = H.evaluate(ST); g_act = Gp.evaluate(ST)
    check('D2-1 호스트 시전 시작: 호스트 시전 게이지/충전 오라 · 게스트 화면에 "상대 불꽃스매시 시전 중..." 게이지 + 충전 오라',
          h0['cast'] and h0['cast']['id'] == 'flame_smash' and h0['castBar'] and '시전 중' in h0['castBarText']
          and h0['auraMe'] and h0['auraMeMode'] == 'charge'
          and g_cast['remote'] and g_cast['remote']['id'] == 'flame_smash' and g_cast['castBar'] and g_cast['castBarRemote']
          and '상대 불꽃스매시 시전 중' in g_cast['castBarText'] and g_cast['auraOpp'] and g_cast['auraOppColor'] == '#ffd166' and g_cast['auraOppMode'] == 'charge',
          {'host': {k: h0[k] for k in ('cast', 'castBarText', 'auraMeMode')},
           'guest': {k: g_cast[k] for k in ('remote', 'castBarText', 'castBarRemote', 'auraOppColor', 'auraOppMode')}})
    check('D2-2 시전 종료 → 호스트 발동(쿨 15초 · 주황 오라) · 게스트 화면에도 발동 배너/오라 반영',
          h_act['cast'] is None and h_act['active'] and h_act['active']['id'] == 'flame_smash' and abs(h_act['cdMax'] - 15) < 0.01
          and h_act['auraMeColor'] == '#e0562f' and h_act['btnClass'].find('active') >= 0
          and g_act['remote'] is None and g_act['remoteActive'] and g_act['remoteActive']['id'] == 'flame_smash'
          and g_act['auraOpp'] and g_act['auraOppColor'] == '#e0562f' and g_act['auraOppMode'] == 'active' and not g_act['castBar'],
          {'host': {k: h_act[k] for k in ('active', 'cd', 'cdMax', 'auraMeColor', 'btnClass')},
           'guest': {k: g_act[k] for k in ('remote', 'remoteActive', 'auraOppColor', 'auraOppMode', 'castBar')}})
    snap(H, os.path.join(OUT, 'v1280-online-host-flame-390.png'))
    snap(Gp, os.path.join(OUT, 'v1280-online-guest-flame-390.png'))

    # D3 호스트 불꽃 타구 → 게스트 화면에도 불꽃 궤적/폭발(fx)
    H.evaluate("""() => { const S = window.__SR, G = S.G; G.serveTaken = true; G.sh.serveHold = false;
      G.sh.x = 0; G.sh.y = 2.35; G.sh.z = -1.95; G.sh.vx = 0; G.sh.vy = -0.4; G.sh.vz = 0;
      G.sh.landed = false; G.sh.net = false; G.sh.caught = false; G.lastHit = 'ai'; S.P.x = 0; S.P.z = -2.6;
      S.swing({ type: 'smash', power: 0.88, aim: 0 }); }""")
    Gp.evaluate("""() => { const S = window.__SR, G = S.G; G.serveTaken = true; G.sh.serveHold = false;
      G.sh.x = 0; G.sh.y = 2.35; G.sh.z = 1.95; G.sh.vx = 0; G.sh.vy = -0.4; G.sh.vz = 0; G.sh.landed = false; G.lastHit = 'ai'; }""")
    flame_sync = None
    for i in range(45):
        tick(1); time.sleep(0.012)
        hs = H.evaluate(ST); gs = Gp.evaluate(ST)
        if (gs['shFx'] == 'flame' or gs['flameUsed'] > 0) and hs['flameUsed'] > 0:
            flame_sync = {'tick': i, 'host': {k: hs[k] for k in ('flameUsed', 'shFx', 'lastFlameK')},
                          'guest': {k: gs[k] for k in ('shFx', 'flameUsed')}}
            break
    check('D3 불꽃스매시 타구 동기화: 호스트 초고속 불꽃 타구 → 게스트 화면에도 불꽃 궤적(fx) 표시',
          bool(flame_sync) and flame_sync['host']['flameUsed'] >= 1 and flame_sync['host']['lastFlameK'] >= 1.2
          and flame_sync['guest']['shFx'] == 'flame', flame_sync or {})

    # D4 게스트 시간정지: 실제 버튼 클릭 → 호스트 화면 시전 게이지/충전 오라 → 발동 시 호스트 감속 + 비네트
    H.evaluate(ctrl); Gp.evaluate(ctrl)
    Gp.click('#skill-btn')
    g0 = Gp.evaluate(ST)
    tick(6); time.sleep(0.05); tick(2)
    h_cast = H.evaluate(ST)
    t0 = time.time(); h_frz = None; g_frz = None
    while time.time() - t0 < 1.6:
        tick(1); time.sleep(0.015)
        h_frz = H.evaluate(ST); g_frz = Gp.evaluate(ST)
        if h_frz['slowMe'] > 0 and h_frz['remoteActive'] and g_frz['active']:
            break
    tick(2); time.sleep(0.03)
    h_frz = H.evaluate(ST); g_frz = Gp.evaluate(ST)
    screens['online_guest_freeze'] = os.path.join(OUT, 'v1280-online-host-freeze-390.png')
    snap(H, screens['online_guest_freeze'])
    check('D4-1 게스트(시간정지) 시전: 호스트 화면에 "상대 시간정지 시전 중..." 게이지 + 충전 오라',
          g0['cast'] and g0['cast']['id'] == 'time_freeze' and g0['castBar'] and '시전 중' in g0['castBarText']
          and g0['auraMe'] and g0['auraMeMode'] == 'charge'
          and h_cast['remote'] and h_cast['remote']['id'] == 'time_freeze' and h_cast['castBar'] and h_cast['castBarRemote']
          and '상대 시간정지 시전 중' in h_cast['castBarText'] and h_cast['auraOpp'] and h_cast['auraOppColor'] == '#ffd166',
          {'guest': {k: g0[k] for k in ('cast', 'castBarText', 'auraMeMode')},
           'host': {k: h_cast[k] for k in ('remote', 'castBarText', 'castBarRemote', 'auraOppColor', 'auraOppMode')}})
    check('D4-2 시간정지 발동 동기화: 호스트 감속·셔틀 감속·비네트 · 게스트(시전자)는 정상 이동 · 쿨 20초',
          h_frz['slowMe'] > 1.5 and h_frz['freezeShuttle'] > 1.5 and h_frz['vignette'] > 0.4
          and h_frz['remoteActive'] and h_frz['remoteActive']['id'] == 'time_freeze' and h_frz['auraOppColor'] == '#5f6dff'
          and g_frz['slowMe'] == 0 and g_frz['vignette'] > 0.4 and g_frz['active'] and g_frz['active']['id'] == 'time_freeze'
          and abs(g_frz['cdMax'] - 20) < 0.01 and g_frz['auraMeColor'] == '#5f6dff',
          {'host': {k: h_frz[k] for k in ('slowMe', 'freezeShuttle', 'vignette', 'remoteActive', 'auraOppColor')},
           'guest': {k: g_frz[k] for k in ('active', 'cd', 'cdMax', 'slowMe', 'vignette', 'auraMeColor')}})
    # 이동 감속 실측(호스트): slowMe 남은 동안 이동 거리 vs 종료 후 같은 시간 이동 거리
    slow_move = H.evaluate("""() => {
      const S = window.__SR, G = S.G;
      const run = () => {
        S.P.x = 0; S.P.z = -2.6; S.P.vx = 0; S.P.vz = 0; S.P.stepT = 0; S.P.stepHold = 0; S.P.smx = 0; S.P.smz = 0;
        S.input.move.x = 1; S.input.move.y = 0;
        const x0 = S.P.x; for (let i = 0; i < 24; i++) S.tick(1 / 60);
        S.input.move.x = 0; return Math.abs(S.P.x - x0);
      };
      G.serveTaken = true; G.sh.serveHold = true; G.phase = 'rally';
      if (G.skill.slowMe <= 0.5) G.skill.slowMe = 1.2;
      const slowD = run();
      let guard = 0; while (G.skill.slowMe > 0 && guard < 240) { S.tick(1 / 60); guard++; }
      const fastD = run();
      return { slowD: +slowD.toFixed(3), fastD: +fastD.toFixed(3), slowMe: G.skill.slowMe, ratio: +(slowD / Math.max(0.01, fastD)).toFixed(3) };
    }""")
    check('D4-3 시간정지에 걸린 호스트 이동 속도 0.35배 실측',
          0.25 <= slow_move['ratio'] <= 0.45 and slow_move['slowMe'] == 0,
          slow_move)

    # D5 재대결: 경기 종료 → 양쪽 다시 한 판 → 스킬 쿨타임·상태 초기화(장착 유지) + 새 판 즉시 시전 가능
    H.evaluate("() => { const S = window.__SR; S.score(10, 0); S.award('me', 'IN'); }")
    ended = False; t0 = time.time()
    while time.time() - t0 < 12:
        tick(2); time.sleep(0.02)
        hs = H.evaluate("() => ({ ph: window.__SR.G.phase, res: !document.getElementById('result').classList.contains('hidden') })")
        gs = Gp.evaluate("() => ({ ph: window.__SR.G.phase, res: !document.getElementById('result').classList.contains('hidden') })")
        if hs['res'] and gs['res']:
            ended = True; break
    r_before = H.evaluate("() => window.__ONLINE._round")
    rb = {}
    rb['host'] = H.evaluate("() => { const b = document.getElementById('rematch-btn'); if (!b) return 'nobtn'; if (document.getElementById('result').classList.contains('hidden')) return 'hidden'; b.click(); return 'ok'; }")
    Gp.wait_for_timeout(250)
    rb['guest'] = Gp.evaluate("() => { const b = document.getElementById('rematch-btn'); if (!b) return 'nobtn'; if (document.getElementById('result').classList.contains('hidden')) return 'hidden'; b.click(); return 'ok'; }")
    new_round = False; t0 = time.time()
    while time.time() - t0 < 25:
        tick(2); time.sleep(0.02)
        hs = H.evaluate("() => ({ st: window.__ONLINE.state, round: window.__ONLINE._round, ph: window.__SR.G.phase })")
        gs = Gp.evaluate("() => ({ st: window.__ONLINE.state, round: window.__ONLINE._round, ph: window.__SR.G.phase })")
        if hs['st'] == 'playing' and gs['st'] == 'playing' and hs['ph'] != 'over' and gs['ph'] != 'over':
            new_round = True; break
    tick(3); time.sleep(0.05); tick(3)
    hs = H.evaluate(ST); gs = Gp.evaluate(ST)
    def reset_ok(s, eq):
        return (s['cd'] == 0 and s['active'] is None and s['cast'] is None and s['slowMe'] == 0
                and s['freezeShuttle'] == 0 and s['freezeOpp'] == 0 and s['remote'] is None and s['remoteActive'] is None
                and s['equipped'] == eq and 'ready' in s['btnClass'])
    ok_reset = new_round and reset_ok(hs, 'flame_smash') and reset_ok(gs, 'time_freeze')
    # 새 판에서 즉시 시전 가능(쿨 리셋 증명) — 랠리 상태로 만든 뒤 호스트 버튼 클릭
    H.evaluate(ctrl); Gp.evaluate(ctrl)
    H.click('#skill-btn')
    tick(4); time.sleep(0.04); tick(2)
    hs2 = H.evaluate(ST); gs2 = Gp.evaluate(ST)
    ok_recast = bool(hs2['cast'] and hs2['cast']['id'] == 'flame_smash') and bool(gs2['remote'] and gs2['remote']['id'] == 'flame_smash')
    check('D5 재대결: 새 라운드 시작 · 양쪽 스킬 쿨타임/시전/발동/감속/원격 상태 전부 초기화 · 장착 유지 · 즉시 재시전 가능',
          ended and ok_reset and ok_recast and rb['host'] == 'ok' and rb['guest'] == 'ok',
          {'ended': ended, 'clicks': rb, 'roundBefore': r_before, 'newRound': new_round,
           'hostReset': {k: hs[k] for k in ('cd', 'active', 'cast', 'slowMe', 'freezeShuttle', 'remote', 'remoteActive', 'equipped', 'btnClass')},
           'guestReset': {k: gs[k] for k in ('cd', 'active', 'cast', 'slowMe', 'freezeShuttle', 'remote', 'remoteActive', 'equipped', 'btnClass')},
           'recast': ok_recast})

    check('D6 콘솔·페이지 예외 0 (전체 페이지)', len(errs) == 0, errs[:8])

    # ================= 결과 저장 =================
    out = {'live': bool(args.live), 'at': time.strftime('%Y-%m-%d %H:%M:%S'),
           'pass': sum(1 for r in res if r['ok']), 'fail': sum(1 for r in res if not r['ok']), 'total': len(res),
           'fails': [r['name'] for r in res if not r['ok']], 'checks': res, 'screens': screens}
    rep_path = os.path.join(OUT, 'v1280-verify%s.json' % ('-live' if args.live else ''))
    with open(rep_path, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps({'pass': out['pass'], 'fail': out['fail'], 'total': out['total'], 'fails': out['fails'],
                      'report': rep_path, 'screens': list(screens.values())}, ensure_ascii=False))
    try:
        browser.close()
    except Exception:
        pass
    raise SystemExit(0 if out['fail'] == 0 else 1)
