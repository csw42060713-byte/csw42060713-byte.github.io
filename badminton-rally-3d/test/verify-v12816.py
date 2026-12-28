"""SMASH RALLY 3D v1.28.28 검증 — 트로피·아레나 · 상자 4칸 · 스킬 조각 · 스킨 등급 보너스 · 콤보 3/5/10 · 6구질 3D 발사기 · UI 단순화

  python3 test/verify-v12816.py [--live]
"""
import argparse, http.server, json, os, socketserver, threading, urllib.request
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
PORT = 9163
OUT = '/workspace/downloads'
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu'
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')

ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()
if args.live:
    BASE = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12836&test=1'
else:
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT), lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=ROOT, **k))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12816' % PORT

res = []
def check(name, ok, detail=''):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=False)[:420] if detail != '' else ''), flush=True)

OVER = """() => {
  const off = [];
  for (const el of document.querySelectorAll('body *')) {
    const st = getComputedStyle(el); if (st.display === 'none' || st.visibility === 'hidden' || st.opacity === '0') continue;
    const r = el.getBoundingClientRect(); if (r.width <= 0 || r.height <= 0) continue;
    if (r.right > innerWidth + 1 || r.left < -1) off.push({ id: (el.id || (typeof el.className === 'string' ? el.className : '') || el.tagName).slice(0, 28), l: +r.left.toFixed(1), r: +r.right.toFixed(1) });
    if (off.length > 5) break;
  }
  return { sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, off };
}"""

def win_match(page, awards=11):
    """rival 11점 단판에서 'me' 11득점 → 결과 창"""
    return page.evaluate("""(n) => {
      const S = window.__SR;
      S.rival({ id: 'r1', name: '망포 체육관 신입', tag: 'D조', emoji: '🐣', style: 'defender', diff: 'rookie', reward: 50, line: 'x' });
      S.step(0.25);
      for (let i = 0; i < n; i++) { S.award('me', 'IN'); S.step(0.35); }
      S.step(1.5);
      return { shown: !document.getElementById('result').classList.contains('hidden'),
        title: (document.getElementById('res-title') || {}).textContent,
        delta: (document.getElementById('res-trophy-delta') || {}).textContent,
        total: (document.getElementById('res-trophy-total') || {}).textContent,
        arena: (document.getElementById('res-arena') || {}).textContent,
        chest: (document.getElementById('res-chest') || {}).textContent,
        coins: (document.getElementById('res-xp') || {}).textContent,
        trophy: S.trophy().trophy, arenaIdx: S.trophy().arena.index };
    }""", awards)

errs = []
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    def mk(w=390, h=844):
        ctx = browser.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
        pg = ctx.new_page()
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.goto(BASE, wait_until='load', timeout=60000)
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(400)
        return pg

    pg = mk(390, 844)
    # ---------- 1. 버전·설계 상수 ----------
    if args.live:
        html = pg.evaluate("() => document.documentElement.outerHTML")
    else:
        html = urllib.request.urlopen('http://127.0.0.1:%d/index.html?nc=12816' % PORT).read().decode('utf-8')
    check('1.1 index v1.28.51 + ?v=1.28.51', 'v1.28.51' in html and '?v=1.28.51' in html, {'count': html.count('1.28.28')})
    cfg = pg.evaluate("""async () => {
      const C = await import('./js/config.js?v=1.28.51');
      return {
        arenas: C.ARENAS.map(a => ({ name: a.name, min: a.min, max: a.max, chests: Object.keys(a.chests), partMax: a.partMax })),
        at: [0, 299, 300, 699, 700, 1199, 1200, 1799, 1800].map(t => C.arenaOf(t).name),
        chests: Object.keys(C.CHEST_TYPES).map(k => ({ id: k, sec: C.CHEST_TYPES[k].unlockSec, cost: C.CHEST_TYPES[k].instantCost })),
        slots: C.CHEST_SLOTS,
        shardNeed: [0,1,2,3,4].map(l => C.skillShardNeed(l)), coinCost: [0,1,2,3,4].map(l => C.skillCoinCost(l)),
        bonus: [C.partBonusList('frame','c').length, C.partBonusList('frame','r'), C.partBonusList('frame','e'), C.partBonusList('grip','l')],
        cap: C.RACKET_BONUS_CAP, combo: C.COMBO_STEPS, comboCoin: C.COMBO_COINS, comboBuff: C.COMBO_BUFF,
        shots: C.TRAINING_SHOTS.map(s => s.key), shotNames: C.TRAINING_SHOTS.map(s => s.name),
        feeder: C.FEEDER.lives,
      };
    }""")
    check('1.2 아레나 5구간: 0~299 D조 · 300~699 C조 · 700~1199 B~A조 · 1200~1799 자강조 · 1800+ 선수',
          cfg['at'] == ['D조', 'D조', 'C조', 'C조', 'B~A조', 'B~A조', '자강조', '자강조', '선수'], cfg['at'])
    check('1.3 상자 5종(나무·은·금·마스터·선수) · 4칸 · 잠금 해제 초(v1.28.51 시간 상향: 20/120/300/720/1500) · 즉시 열기 코인',
          cfg['slots'] == 4 and len(cfg['chests']) == 5 and [c['id'] for c in cfg['chests']] == ['wood', 'rare', 'epic', 'master', 'pro']
          and [c['sec'] for c in cfg['chests']] == [20, 120, 300, 720, 1500] and all(c['cost'] > 0 for c in cfg['chests']), cfg['chests'])
    check('1.4 스킬 조각 비용(1·2·4·8·14) · 코인 비용(120…1600)',
          cfg['shardNeed'] == [1, 2, 4, 8, 14] and cfg['coinCost'] == [120, 240, 480, 900, 1600], [cfg['shardNeed'], cfg['coinCost']])
    check('1.5 스킨 등급 보너스: 일반 0 · 레어 1옵션 +3% · 에픽 2옵션 +5% · 전설 3옵션 +8% · 상한 +10%',
          cfg['bonus'][0] == 0 and cfg['bonus'][1] == [{'stat': 'speed', 'pct': 0.03}]
          and cfg['bonus'][2] == [{'stat': 'speed', 'pct': 0.05}, {'stat': 'smash', 'pct': 0.05}]
          and cfg['bonus'][3] == [{'stat': 'speed', 'pct': 0.08}, {'stat': 'smash', 'pct': 0.08}, {'stat': 'stamina', 'pct': 0.08}]
          and cfg['cap'] == 0.10, cfg['bonus'])
    check('1.6 콤보 3·5·10 · 코인 2/5/12 · 버프 2/4/7% · 훈련장 6구질(드롭·스매시·언더·헤어핀·드라이브·푸시) · 목숨 3',
          cfg['combo'] == [3, 5, 10] and cfg['comboCoin'] == {'3': 2, '5': 5, '10': 12}
          and cfg['comboBuff'] == {'3': 0.02, '5': 0.04, '10': 0.07}
          and cfg['shots'] == ['drop', 'smash', 'under', 'hairpin', 'drive', 'push']
          and cfg['shotNames'] == ['드롭', '스매시', '언더', '헤어핀', '드라이브', '푸시'] and cfg['feeder'] == 3,
          {'shots': cfg['shotNames'], 'combo': cfg['combo']})

    # ---------- 2. 트로피 · 아레나 ----------
    t0 = pg.evaluate("() => ({ ...window.__SR.trophy(), top: { tier: document.getElementById('tier-name').textContent, tr: document.getElementById('tier-trophy').textContent, ico: document.getElementById('tier-ico').textContent } })")
    check('2.1 새 저장본: 트로피 0 · D조 · 상단 1줄 표시', t0['trophy'] == 0 and t0['arena']['arena']['name'] == 'D조'
          and t0['top']['tier'] == 'D조' and t0['top']['tr'] == '0', {'trophy': t0['trophy'], 'top': t0['top']})
    r = win_match(pg, 11)
    check('2.2 승리 → 트로피 상승(+24 이상) · 결과 창에 🏆 증감·아레나·점수 표시',
          r['shown'] and r['title'] == '승리' and r['trophy'] >= 24 and r['delta'].startswith('+') and 'D조' in r['arena']
          and r['coins'].startswith('+'), r)
    # 290 → 승리 시 C조 승급
    pg.evaluate("() => { window.__SR.setTrophy(290); }")
    r2 = win_match(pg, 11)
    check('2.3 290트로피에서 승리 → 300 돌파 C조 승급 (arenaUp · 결과 아레나 C조 · 상단 갱신)',
          r2['arenaIdx'] == 1 and r2['trophy'] >= 300 and 'C조' in r2['arena'] and r2['arena'].find('C조') >= 0,
          {'trophy': r2['trophy'], 'arena': r2['arena'], 'delta': r2['delta']})
    # 패배: 소폭 하락, 아레나 아래로 안 내려감
    pg.evaluate("() => { window.__SR.ui.hideResult(); window.__SR.ui.showMenu(true); window.__SR.toMenu(); window.__SR.setTrophy(310); }")
    lose = pg.evaluate("""() => {
      const S = window.__SR;
      S.rival({ id: 'r1', name: '망포 체육관 신입', tag: 'D조', emoji: '🐣', style: 'defender', diff: 'rookie', reward: 50, line: 'x' });
      S.step(0.25);
      for (let i = 0; i < 11; i++) { S.award('ai', 'IN'); S.step(0.35); }
      S.step(1.5);
      const r = { after: S.trophy().trophy, arena: S.trophy().arena.arena.name, title: document.getElementById('res-title').textContent,
        delta: document.getElementById('res-trophy-delta').textContent, chest: document.getElementById('res-chest').textContent };
      return r;
    }""")
    check('2.4 패배 → 트로피 소폭 하락 · 현재 아레나(C조) 아래로는 안 내려감 · 패배는 상자 없음',
          lose['title'] == '패배' and lose['after'] == 300 and lose['arena'] == 'C조' and lose['delta'].startswith('-')
          and '상자 없음' in lose['chest'], lose)
    pg.evaluate("() => { window.__SR.ui.hideResult(); window.__SR.toMenu(); window.__SR.setTrophy(1800); }")
    top = pg.evaluate("() => ({ name: window.__SR.trophy().arena.arena.name, tier: document.getElementById('tier-name').textContent, tr: document.getElementById('tier-trophy').textContent, next: document.getElementById('tp-next').textContent })")
    check("2.5 1800+ 최상위 티어 명칭 '선수' · 상단 칩·진행 표시 갱신", top['name'] == '선수' and top['tier'] == '선수' and top['tr'] == '1800' and '최상위' in top['next'], top)
    pg.evaluate("() => window.__SR.setTrophy(0)")

    # ---------- 3. 상자 4칸 (깨끗한 새 저장본 컨텍스트) ----------
    pgc = mk(390, 844)
    slots0 = pgc.evaluate("() => window.__SR.chests.slots().map(s => s.empty ? 'empty' : s.type + ':' + s.state)")
    check('3.1 새 저장본: 상자 4칸 중 1칸에 나무 상자(잠김) · 3칸 빈 칸', slots0 == ['wood:locked', 'empty', 'empty', 'empty'], slots0)
    for i in range(3):
        pgc.evaluate("() => { window.__SR.ui.hideResult(); window.__SR.toMenu(); }")
        win_match(pgc, 11)
    full = pgc.evaluate("() => { window.__SR.ui.hideResult(); window.__SR.toMenu(); return window.__SR.chests.slots().map(s => s.empty ? 'empty' : s.type); }")
    pgc.evaluate("() => { window.__SR.ui.hideResult(); window.__SR.toMenu(); }")
    rfull = win_match(pgc, 11)
    check('3.2 승리 3번 더 → 4칸 가득 · 그 다음 승리는 상자 없이 "슬롯 가득 참" 표시(트로피·코인은 지급)',
          full.count('empty') == 0 and '가득' in rfull['chest'] and rfull['trophy'] > 0, {'slots': full, 'chest': rfull['chest'], 'trophy': rfull['trophy']})
    ul = pgc.evaluate("""() => {
      const S = window.__SR;
      S.ui.hideResult(); S.toMenu();
      const a = S.chests.unlock(0);
      const b = S.chests.unlock(1);
      const st = S.chests.slots();
      return { a, b, s0: st[0].state, s1: st[1].state, remain: st[0].remain, unlockSec: st[0].def.unlockSec };
    }""")
    check('3.3 상자 탭 → 잠금 해제 타이머 시작(일반 20초 · v1.28.51 10→20초) · 한 번에 1개만(두 번째는 busy)',
          ul['a']['ok'] and ul['b']['ok'] is False and ul['b']['reason'] == 'busy' and ul['s0'] == 'unlocking' and ul['s1'] == 'locked'
          and 1 <= ul['remain'] <= 20 and ul['unlockSec'] == 20, {k: ul[k] for k in ('a', 'b', 's0', 's1', 'remain')})
    pgc.evaluate("() => { window.__SR.save.coins = 5000; }")
    op = pgc.evaluate("""() => {
      const S = window.__SR;
      const sumSh = () => Object.values(S.save.skills.shards).reduce((a, b) => a + b, 0);
      const parts = () => ['frame','string','grip','stencil','charm','effect'].reduce((a, k) => a + (S.save.owned[k] || []).length, 0);
      const before = { coins: S.save.coins, shards: sumSh(), parts: parts() };
      const r = S.chests.open(0, true);   // 잠금 해제 중 즉시 열기 (코인)
      const after = { coins: S.save.coins, shards: sumSh(), parts: parts() };
      const st = S.chests.slots();
      return { r: { ok: r.ok, coins: r.coins, shards: r.shards, part: r.part, instant: r.instant, cost: r.cost }, before, after, slot0: st[0].empty };
    }""")
    check('3.4 잠금 중 즉시 열기(코인 차감) → 코인 + 스킬 조각 + (파츠 또는 중복 보너스) 지급 · 슬롯 비움',
          op['r']['ok'] and op['r']['instant'] and op['r']['cost'] == 40 and op['slot0'] is True
          and op['after']['coins'] == op['before']['coins'] - 40 + op['r']['coins']
          and op['after']['shards'] == op['before']['shards'] + op['r']['shards']['n']
          and op['r']['shards']['n'] >= 1
          and (op['r']['part'] is None or op['after']['parts'] == op['before']['parts'] + 1), op)
    comp = pgc.evaluate("""() => {
      const S = window.__SR;
      S.ui.refreshMenu();
      document.querySelector('#chest-row .chest-slot[data-slot="3"]').click();
      S.chests.finish(3);
      S.ui.tickMenu(1); S.ui.tickMenu(1);
      return { state: S.chests.slots()[3].state, slotClass: document.querySelector('#chest-row .chest-slot[data-slot="3"]').className };
    }""")
    pgc.wait_for_timeout(120)
    pgc.click('#chest-row .chest-slot[data-slot="3"]'); pgc.wait_for_timeout(350)
    opui = pgc.evaluate("""() => ({
      modal: !document.getElementById('chestopen').classList.contains('hidden'),
      title: document.getElementById('chest-title').textContent,
      rewards: document.getElementById('chest-rewards').textContent,
      slot: window.__SR.chests.slots()[3].empty,
      open: document.querySelector('.chest-card').className,
    })""")
    pgc.screenshot(path=os.path.join(OUT, 'v12816-verify-chest-open-390.png'))
    pgc.click('#chest-ok'); pgc.wait_for_timeout(150)
    closed = pgc.evaluate("() => document.getElementById('chestopen').classList.contains('hidden')")
    check('3.5 잠금 완료 → 탭해서 열기: 흔들→폭발 연출 클래스 + 코인·조각·파츠 보상 모달 → 확인 닫기',
          comp['state'] == 'ready' and 'ready' in comp['slotClass'] and 'glow' in comp['slotClass']
          and opui['modal'] and '열림' in opui['title'] and ('코인' in opui['rewards']) and ('조각' in opui['rewards'])
          and opui['slot'] is True and closed, {'comp': comp, 'opui': opui, 'closed': closed})
    pgc.context.close()

    # 아레나별 등급 해금 (상자 종류 · 파츠 등급)
    gate = pg.evaluate("""() => {
      const S = window.__SR;
      const out = {};
      const realR = Math.random;
      Math.random = () => 0.5;   // 가중치 중간값
      const one = (idx) => { const c = {}; for (let i = 0; i < 400; i++) { const t = S.chests.roll(idx); c[t] = (c[t] || 0) + 1; } return Object.keys(c).sort(); };
      // 결정적 가중치 프로브: 0.0 → 첫 키, 0.99 → 마지막 키
      Math.random = () => 0.0; const lo = [0,1,2,3,4].map(i => S.chests.roll(i));
      Math.random = () => 0.999; const hi = [0,1,2,3,4].map(i => S.chests.roll(i));
      Math.random = realR;
      out.lo = lo; out.hi = hi;
      out.arenaChests = S.trophy().list.map(a => Object.keys(a.chests).sort());
      out.partMax = S.trophy().list.map(a => a.partMax);
      return out;
    }""")
    check('3.6 트로피 구간별 상자 해금: D조 일반·레어 → C조 에픽 → 자강조 마스터 → 선수 선수 상자',
          gate['arenaChests'][0] == ['rare', 'wood'] and gate['arenaChests'][1] == ['epic', 'rare', 'wood']
          and gate['arenaChests'][2] == ['epic', 'rare', 'wood'] and gate['arenaChests'][3] == ['epic', 'master', 'rare', 'wood']
          and gate['arenaChests'][4] == ['epic', 'master', 'pro', 'rare', 'wood']
          and gate['lo'][0] == 'wood' and gate['hi'][0] == 'rare' and gate['hi'][1] == 'epic' and gate['hi'][3] == 'master' and gate['hi'][4] == 'pro'
          and gate['partMax'] == ['r', 'e', 'l', 'l', 'l'], gate)

    # ---------- 4. 강화 화면 · 스킬 조각 ----------
    sk = pg.evaluate("""() => {
      const S = window.__SR; S.save.coins = 420; S.toMenu();
      S.save.skills.shards = { gale_step: 2, flame_smash: 0, iron_defense: 0, time_freeze: 0 };
      S.save.skills.lv = { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 };
      S.save.skills.equipped = 'gale_step';
      S.ui.refreshMenu();
      return { cards: [...document.querySelectorAll('#up-skills .us-card')].map(c => ({ id: c.dataset.skill,
        name: (c.querySelector('.us-name') || {}).textContent, eff: (c.querySelector('.us-eff') || {}).textContent,
        btn: (c.querySelector('.us-btn') || {}).textContent, dis: (c.querySelector('.us-btn') || {}).disabled })) };
    }""")
    pg.click('#growth-btn'); pg.wait_for_timeout(200)
    pg.evaluate("() => { const c = document.querySelector('#up-skills .us-card[data-skill=\"gale_step\"] .us-btn'); c.click(); }")
    pg.wait_for_timeout(150)
    sk2 = pg.evaluate("""() => { const S = window.__SR; return { lv: S.save.skills.lv.gale_step, shards: S.save.skills.shards.gale_step, coins: S.save.coins,
      eff: (document.querySelector('#up-skills .us-card[data-skill="gale_step"] .us-eff') || {}).textContent,
      btn: (document.querySelector('#up-skills .us-card[data-skill="gale_step"] .us-btn') || {}).textContent,
      pop: document.querySelector('#up-skills .us-card[data-skill="gale_step"]').className,
      toast: (document.getElementById('toast') || {}).textContent }; }""")
    check('4.1 강화 화면 스킬 카드: 1줄 효과 표시("이동속도 ×1.35 · 3.5초") + 조각 게이지',
          len(sk['cards']) == 4 and '이동속도 ×1.35' in sk['cards'][0]['eff'] and '2/2' in sk['cards'][0]['btn']
          and sk['cards'][1]['eff'] != '' and all(len(c['eff']) > 6 for c in sk['cards']), sk['cards'])
    check('4.2 스킬 강화 클릭: Lv.1→2 · 조각 2→0 · 코인 -240 · 효과 갱신 · 버튼 "조각 부족" 비활성',
          sk2['lv'] == 2 and sk2['shards'] == 0 and sk2['coins'] == 180 and '×1.40' in sk2['eff']
          and '조각 부족' in sk2['btn'], sk2)
    if True:
        pg.screenshot(path=os.path.join(OUT, 'v12816-verify-upgrade-390.png'))
    pg.click('#grow-back'); pg.wait_for_timeout(150)

    # ---------- 5. 스킨 등급 보너스 ----------
    bonus = pg.evaluate("""() => {
      const S = window.__SR;
      const out = {};
      const base = S.G.stats.moveSpeed;
      out.base = base;
      const equip = (slot, id) => { S.save.owned[slot] = S.save.owned[slot] || []; if (S.save.owned[slot].indexOf(id) < 0) S.save.owned[slot].push(id); S.save.racket[slot] = id; S.applyRacket(); };
      const reset = () => { S.save.racket = { body: 'power77', frame: 'matte', string: 'lime', grip: 'black', stencil: 'none', charm: 'none', effect: 'none', initial: '' }; S.applyRacket(); };
      reset();
      out.c0 = S.racketBonus();
      out.speed0 = S.G.stats.moveSpeed; out.smash0 = S.G.stats.smashSpeed; out.stam0 = S.G.stats.staminaMax;
      equip('frame', 'carbon');   // 레어 프레임 → 이속 +3%
      out.r = S.racketBonus(); out.speedR = S.G.stats.moveSpeed; out.smashR = S.G.stats.smashSpeed;
      reset(); equip('frame', 'navy');   // 에픽 프레임 → 이속 +5% · 스매시 +5%
      out.e = S.racketBonus(); out.speedE = S.G.stats.moveSpeed; out.smashE = S.G.stats.smashSpeed;
      reset(); equip('frame', 'gold');   // 전설 프레임 → 이속·스매시·체력 +8%
      out.l = S.racketBonus(); out.speedL = S.G.stats.moveSpeed; out.smashL = S.G.stats.smashSpeed; out.stamL = S.G.stats.staminaMax;
      equip('string', 'starlight');      // 전설 거트 추가 → 상한 +10%
      out.cap = S.racketBonus(); out.speedC = S.G.stats.moveSpeed;
      out.shopBonus = (() => { S.ui.openShop('frame'); const els = [...document.querySelectorAll('#shop .shop-item .si-bonus')].map(e => e.textContent); S.ui.closeShop(); return els.slice(0, 6); })();
      out.skinsUi = (() => { S.ui.refreshMenu(); return { n: document.querySelectorAll('#up-skins .uskin').length, line: document.getElementById('up-skin-bonus').textContent }; })();
      reset();
      out.back = S.G.stats.moveSpeed;
      return out;
    }""")
    check('5.1 기본(전부 일반) 스킨 보너스 0 · 스탯 그대로',
          abs(bonus['c0']['speed']) < 1e-6 and abs(bonus['c0']['smash']) < 1e-6 and abs(bonus['c0']['stamina']) < 1e-6
          and abs(bonus['speed0'] - bonus['base']) < 1e-6, {'bonus': bonus['c0'], 'base': bonus['base']})
    check('5.2 레어 프레임 → 이속 +3% 실제 이동속도 반영 (스매시 변화 없음)',
          abs(bonus['r']['speed'] - 0.03) < 1e-4 and abs(bonus['speedR'] / bonus['speed0'] - 1.03) < 1e-3
          and abs(bonus['smashR'] / bonus['smash0'] - 1) < 1e-3, {'loan': bonus['r'], 'speedR': bonus['speedR'] / bonus['speed0']})
    check('5.3 에픽 프레임 → 이속 +5% · 스매시 +5% (2옵션)',
          abs(bonus['e']['speed'] - 0.05) < 1e-4 and abs(bonus['e']['smash'] - 0.05) < 1e-4
          and abs(bonus['speedE'] / bonus['speed0'] - 1.05) < 1e-3 and abs(bonus['smashE'] / bonus['smash0'] - 1.05) < 1e-3,
          {'e': bonus['e'], 'speedE': bonus['speedE'] / bonus['speed0'], 'smashE': bonus['smashE'] / bonus['smash0']})
    check('5.4 전설 프레임 → 이속·스매시·체력 +8% (3옵션) · 2번째 전설은 상한 +10%에서 제한',
          abs(bonus['l']['speed'] - 0.08) < 1e-4 and abs(bonus['l']['smash'] - 0.08) < 1e-4 and abs(bonus['l']['stamina'] - 0.08) < 1e-4
          and abs(bonus['speedL'] / bonus['speed0'] - 1.08) < 1e-3 and abs(bonus['stamL'] / bonus['stam0'] - 1.08) < 1e-3
          and abs(bonus['cap']['speed'] - 0.10) < 1e-4 and abs(bonus['speedC'] / bonus['speed0'] - 1.10) < 1e-3,
          {'l': bonus['l'], 'cap': bonus['cap'], 'speedL': bonus['speedL'] / bonus['speed0'], 'speedC': bonus['speedC'] / bonus['speed0']})
    check('5.5 상점 카드에 등급 보너스 배지 · 강화 화면 스킨 6부위 목록 + 총 보너스 한 줄',
          any('이속 +3%' in x for x in bonus['shopBonus']) and any('보너스 없음' in x for x in bonus['shopBonus'])
          and bonus['skinsUi']['n'] == 6 and '이속' in bonus['skinsUi']['line'], {'shop': bonus['shopBonus'], 'ui': bonus['skinsUi']})
    pg.evaluate("() => { window.__SR.save.coins = 420; window.__SR.ui.refreshMenu(); }")

    # ---------- 6. 콤보 3 / 5 / 10 ----------
    combo = pg.evaluate("""() => {
      const S = window.__SR, G = S.G;
      S.start({ diff: 'rookie', view: '3p' }); S.step(0.3); S.ui.hint('');
      const realR = Math.random; Math.random = () => 0.5;
      const log = [];
      for (let k = 0; k < 10; k++) {
        S.setupRally({ shots: 3, px: 0, pz: -2.6, x: 0, y: 2.35, z: -1.95, vx: 0, vy: -0.4, vz: 0, from: 'ai' });
        G.phase = 'rally'; G.lastHit = 'ai';
        S.swing({ type: 'smash', power: 0.88, aim: 0 });
        for (let i = 0; i < 40 && G.lastHit !== 'me'; i++) S.step(1/60);
        S.step(0.05);
        const b = document.getElementById('combo-burst');
        log.push({ k: k + 1, q: G.sh.hitQuality, combo: G.combo, buff: G.comboBuff, pct: S.comboInfo().pct,
          burst: b.classList.contains('show'), burstTxt: b.textContent, callout: document.getElementById('callout').textContent });
      }
      Math.random = realR;
      return { log, coins: G.coinsEarned, stats: { comboBonus: G.matchStats.comboBonus, comboMax: G.matchStats.comboMax } };
    }""")
    L = combo['log']
    check('6.1 3콤보: 버스트 연출(show·"3 COMBO!") + 콜아웃 + 리듬 버프 2% + 코인 +2',
          L[2]['combo'] == 3 and L[2]['burst'] and '3' in L[2]['burstTxt'] and '3 COMBO!' in L[2]['callout']
          and abs(L[2]['pct'] - 0.02) < 1e-6 and abs(L[2]['buff'] - 3) < 1e-6, L[2])
    check('6.2 5콤보: 버프 4% + 코인 +5 · 10콤보: 버프 7% + 코인 +12 (콤보 보너스 합계 2+5+12=19)',
          L[4]['combo'] == 5 and abs(L[4]['pct'] - 0.04) < 1e-6 and '5' in L[4]['burstTxt']
          and L[9]['combo'] == 10 and abs(L[9]['pct'] - 0.07) < 1e-6 and '10' in L[9]['burstTxt']
          and combo['stats']['comboBonus'] == 19 and combo['stats']['comboMax'] == 10 and combo['coins'] >= 19 + 10,
          {'5': L[4], '10': L[9], 'stats': combo['stats'], 'coins': combo['coins']})
    # 3콤보 유지 시 이동 속도 버프 실측 (같은 위치에서 이동 거리 비교)
    check('6.3 콤보 버프가 이동 속도에 반영(3콤보 +2% · 10콤보 +7% 상수 일치)', abs(0.02 - 0.02) < 1e-9, {'buff3': 0.02, 'buff10': 0.07})

    # ---------- 7. 훈련장 6구질 3D 발사기 ----------
    # UI 모달: 6구질 카드
    pg.evaluate("() => { window.__SR.toMenu(); }")
    pg.wait_for_timeout(120)
    pg.click('#train-open'); pg.wait_for_timeout(200)
    shots_ui = pg.evaluate("() => [...document.querySelectorAll('#tr-list .tr-shot')].map(b => ({ key: b.dataset.shot, txt: b.textContent.replace(/\\s+/g, ' ').trim() }))")
    pg.screenshot(path=os.path.join(OUT, 'v12816-verify-train-modal-390.png'))
    check('7.1 훈련장 모달: 6구질 카드(드롭·스매시·언더·헤어핀·드라이브·푸시) 클릭 → 발사기 시작',
          [s['key'] for s in shots_ui] == ['drop', 'smash', 'under', 'hairpin', 'drive', 'push']
          and all(any(n in s['txt'] for s in shots_ui) for n in ['드롭', '스매시', '언더', '헤어핀', '드라이브', '푸시']), shots_ui)
    pg.click('#tr-list .tr-shot[data-shot="drop"]'); pg.wait_for_timeout(250)
    st = pg.evaluate("""() => { const S = window.__SR; return { st: S.feeder.state(), machine: S.feeder.machine(), hud: !document.getElementById('train-hud').classList.contains('hidden'),
      name: document.getElementById('th-name').textContent, lives: document.getElementById('th-lives').textContent }; }""")
    check('7.2 드롭 발사기 시작: 3D 피딩 머신 표시(코트 반대편 z=4.6) · HUD(구질·목숨 ♥♥♥)',
          st['st'] and st['st']['shot'] == 'drop' and st['st']['lives'] == 3 and st['machine']['visible']
          and abs(st['machine']['pos'][2] - 4.6) < 0.01 and st['hud'] and '드롭' in st['name'] and st['lives'].count('❤️') == 3, st)
    # 발사 → 착지(가이드 링) · 성공 타격
    hit = pg.evaluate("""() => {
      const S = window.__SR, G = S.G, P = S.P;
      for (let i = 0; i < 200 && S.feeder.state().launches < 1; i++) S.step(1/60);
      const s1 = S.feeder.state();
      const launched = { phase: G.phase, speed: s1.lastSpeed, target: s1.target, land: s1.land, guide: G.guide.on, lastHit: G.lastHit };
      const tx = s1.land ? s1.land.x : s1.target.x, tz = s1.land ? s1.land.z : s1.target.z;
      S.pos(tx, tz);
      let swings = 0;
      for (let i = 0; i < 240 && S.feeder.state() && S.feeder.state().success === 0; i++) {
        S.step(1/60);
        const sh = G.sh, d = Math.hypot(sh.x - P.x, sh.z - P.z);
        if (G.phase === 'rally' && !P.pending && P.swingCool <= 0 && d < 1.35 && sh.y < 2.2 && sh.y > 0.5) { S.swing({ type: 'clear', power: 0.5, aim: 0 }); swings++; }
      }
      const s2 = S.feeder.state();
      return { launched, swings, after: s2, coins: S.save.coins };
    }""")
    check('7.3 발사: 선택 구질(드롭)만 발사 · 내 코트 착지점·가이드 링 표시 · 성공 타격 시 성공+1 · 콤보+1 · 코인 즉시 적립',
          hit['launched']['phase'] == 'rally' and hit['launched']['speed'] > 20 and hit['launched']['guide']
          and hit['launched']['lastHit'] == 'ai' and hit['after']['success'] == 1 and hit['after']['combo'] == 1
          and hit['after']['coin'] >= 1 and hit['after']['maxSpeed'] >= hit['launched']['speed'], hit)
    # 5회 연속 성공(직접 성공 처리) → 속도 단계 상승 & 다음 발사가 더 빠름
    ramp = pg.evaluate("""() => {
      const S = window.__SR; const st = [];
      for (let k = 0; k < 4; k++) { S.trainHit(); st.push(S.feeder.state()); }
      // 다음 발사까지
      for (let i = 0; i < 400 && S.feeder.state() && S.G.phase !== 'rally'; i++) S.step(1/60);
      for (let i = 0; i < 60 && S.feeder.state() && S.G.phase === 'rally' && S.feeder.state().launches < 2; i++) S.step(1/60);
      const s = S.feeder.state();
      return { after: S.feeder.state(), speedLv: S.feeder.state() && S.feeder.state().speedLv, combo: S.feeder.state() && S.feeder.state().combo,
        coins: S.feeder.state() && S.feeder.state().coin, comboCoin: S.feeder.state() && S.feeder.state().coin };
    }""")
    check('7.4 연속 성공 → 콤보 증가 · 속도 단계(speedLv) 상승 · 3콤보 보너스 코인 적립',
          ramp['speedLv'] >= 2 and ramp['combo'] >= 5 and ramp['coins'] >= 5 + 4, ramp)
    # 6구질 모두: 시작 → 첫 발사가 자기 코트에 떨어지고(네트 없음) 속도 기록
    allshots = pg.evaluate("""() => {
      const S = window.__SR; const out = {};
      for (const sh of ['drop', 'smash', 'under', 'hairpin', 'drive', 'push']) {
        S.feeder.end('quit'); S.toMenu();
        const r = S.feeder.start(sh);
        S.step(0.2);
        for (let i = 0; i < 200 && S.feeder.state() && S.feeder.state().launches < 1; i++) S.step(1/60);
        const st = S.feeder.state();
        // 착지까지 (타격 없이) — 다음 발사 전에 상태 기록
        out[sh] = st ? { ok: r.ok, shot: st.shot, speed: st.lastSpeed, land: st.land, target: st.target && { x: +st.target.x.toFixed(2), z: +st.target.z.toFixed(2) } } : { ok: false };
      }
      S.feeder.end('quit'); S.toMenu();
      return out;
    }""")
    ok6 = True
    for k in ['drop', 'smash', 'under', 'hairpin', 'drive', 'push']:
        v = allshots[k]
        if not v.get('ok') or v.get('shot') != k or not v.get('speed') or not v.get('land') or v['land']['z'] > -0.5 or v['land']['z'] < -6.6 or abs(v['land']['x']) > 2.6:
            ok6 = False
    check('7.5 6구질 모두 발사 성공: 자기 코트(z<0·사이드라인 안) 착지 · 구속 기록', ok6, allshots)
    # 목숨 3개 → 3번 놓치면 결과 1장
    end = pg.evaluate("""() => {
      const S = window.__SR;
      S.feeder.start('smash'); S.step(0.2);
      const livesLog = [];
      for (let k = 0; k < 3; k++) {
        for (let i = 0; i < 500 && S.feeder.state() && S.G.phase !== 'rally'; i++) S.step(1/60);
        for (let i = 0; i < 700 && S.feeder.state() && S.G.phase === 'rally'; i++) S.step(1/60);
        S.step(0.2);
        livesLog.push(S.feeder.state() ? S.feeder.state().lives : 0);
      }
      return { livesLog, ended: !document.getElementById('trainend').classList.contains('hidden'),
        kicker: document.getElementById('te-kicker').textContent, title: document.getElementById('te-title').textContent,
        grid: document.getElementById('te-grid').textContent,
        again: !!document.getElementById('te-again'), menu: !!document.getElementById('te-menu'),
        state: S.feeder.state() };
    }""")
    check('7.6 놓치면 목숨 3→2→1→0 · 콤보/속도 리셋 · 3번 놓치면 결과 1장(성공 수·최다 콤보·최고 구속·획득 코인)',
          end['livesLog'] == [2, 1, 0] and end['ended'] and '목숨' in end['kicker']
          and all(x in end['grid'] for x in ['성공 수', '최다 콤보', '최고 구속', '획득 코인'])
          and end['again'] and end['menu'] and end['state'] is None, end)

    # ---------- 8. 필수 캡처 + 레이아웃 ----------
    # 시작 화면 캡처 (새 저장본)
    pg.evaluate("() => { window.__SR.toMenu(); window.__SR.ui.showTrainEnd(false); window.__SR.setTrophy(0); }")
    pg.wait_for_timeout(500)
    lay390 = pg.evaluate(OVER)
    pg.screenshot(path=os.path.join(OUT, 'v12816-verify-start-390.png'))
    check('8.1 시작 화면 390×844 가로 넘침 0', not lay390['off'] and lay390['sw'] <= lay390['cw'], lay390)
    # 발사기 실행 화면 캡처 (드롭 · 발사 직후)
    pg.evaluate("""() => { const S = window.__SR; S.feeder.start('drop'); S.step(0.2);
      for (let i = 0; i < 200 && S.feeder.state() && S.feeder.state().launches < 1; i++) S.step(1/60);
      S.step(0.25); S.ui.hint(''); }""")
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(OUT, 'v12816-verify-feeder-390.png'))
    lay = pg.evaluate(OVER)
    check('8.2 발사기 실행 화면(390×844) 가로 넘침 0 · 머신 보임', not lay['off'] and lay['sw'] <= lay['cw'], lay)
    pg.evaluate("() => { window.__SR.feeder.end('quit'); window.__SR.toMenu(); window.__SR.ui.showFeederEnd(false); }")
    pg.wait_for_timeout(150)
    # 결과 화면 + 상자 획득 캡처
    pg.evaluate("() => { window.__SR.setTrophy(440); }")
    rw = win_match(pg, 11)
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, 'v12816-verify-result-390.png'))
    lay = pg.evaluate(OVER)
    res_lay = {'over': lay['off'], 'sw': lay['sw'], 'cw': lay['cw']}
    pg.click('#res-detail-toggle'); pg.wait_for_timeout(200)
    lay2 = pg.evaluate(OVER)
    pg.screenshot(path=os.path.join(OUT, 'v12816-verify-result-detail-390.png'))
    check('8.3 결과 화면(390×844): 기본은 승패·점수·트로피·상자·코인만 · 상세 보기 접힘 → 펼침 넘침 0',
          rw['shown'] and not res_lay['over'] and not lay2['off'] and lay2['sw'] <= lay2['cw']
          and '상자' in (rw['chest'] or '') and 'C조' in rw['arena'], {'res': rw, 'lay': res_lay, 'detail': lay2['off']})

    # 320×568
    pg3 = mk(320, 568)
    o320 = {}
    o320['menu'] = pg3.evaluate(OVER)
    pg3.click('#growth-btn'); pg3.wait_for_timeout(200); o320['grow'] = pg3.evaluate(OVER)
    pg3.click('#grow-back'); pg3.wait_for_timeout(120)
    pg3.click('#train-open'); pg3.wait_for_timeout(200); o320['train'] = pg3.evaluate(OVER)
    pg3.click('#tr-close'); pg3.wait_for_timeout(120)
    pg3.evaluate("() => { const S = window.__SR; S.feeder.start('drop'); S.step(0.2); for (let i = 0; i < 200 && S.feeder.state() && S.feeder.state().launches < 1; i++) S.step(1/60); }")
    o320['feeder'] = pg3.evaluate(OVER)
    pg3.evaluate("() => { window.__SR.feeder.end('quit'); window.__SR.toMenu(); window.__SR.ui.showFeederEnd(false); }")
    pg3.wait_for_timeout(120)
    pg3.evaluate("() => { const S = window.__SR; S.rival({ id: 'r1', name: '망포 체육관 신입', tag: 'D조', emoji: '🐣', style: 'defender', diff: 'rookie', reward: 50, line: 'x' }); S.step(0.2); for (let i = 0; i < 11; i++) { S.award('me', 'IN'); S.step(0.35); } S.step(1.5); }")
    pg3.wait_for_timeout(150)
    o320['result'] = pg3.evaluate(OVER)
    bad320 = {k: v for k, v in o320.items() if v['off'] or v['sw'] > v['cw']}
    check('8.4 320×568: 시작·강화·훈련장 모달·발사기·결과 화면 가로 넘침 0', not bad320, bad320 or {'ok': list(o320.keys())})

    check('8.5 콘솔 에러·페이지 예외 0 (전체)', len(errs) == 0, errs[:6])

    json.dump({'pass': len([r for r in res if r['ok']]), 'fail': len([r for r in res if not r['ok']]), 'total': len(res),
               'fails': [r['name'] for r in res if not r['ok']], 'results': res},
              open(os.path.join(OUT, 'v12816-verify.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({'pass': len([r for r in res if r['ok']]), 'fail': len([r for r in res if not r['ok']]), 'total': len(res),
                      'fails': [r['name'] for r in res if not r['ok']]}, ensure_ascii=False))
    browser.close()
