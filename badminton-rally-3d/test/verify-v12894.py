# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.94 — 🔊 목요일 사운드 믹싱(클리핑 0 실측 · 샷별 타구음 구분 · 모바일 체감 음량 ·
보스 등장 스팅어 · 프리미엄 박스 팡파르) · 🏆 트로피 로드 그랜드 마스터 칩 문구(👑 최종 황금 칭호) ·
🎁 #chestopen 프리미엄 박스 아트 테두리 마감(라운드 18px + 글로우 + 비네트) 검증/캡처."""
import hashlib
import http.server
import itertools
import json
import os
import re
import socketserver
import subprocess
import sys
import threading
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import numpy as np
from PIL import Image
import _playlib as P

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
PORT = 9606
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch92'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
socketserver.ThreadingTCPServer.allow_reuse_address = True


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


server = Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k))
threading.Thread(target=server.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v94=%d' % (PORT, int(time.time()))

res, fails = [], []
T0 = time.time()
VER = '1.28.94'


def el():
    return '[t=%.0fs]' % (time.time() - T0)


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(el() + (' PASS ' if ok else ' FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))[:520] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


ERG = lambda errs: [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver Message' not in e and 'KHR_parallel_shader_compile' not in e]


def cap(pg, path):
    for k in range(3):
        try:
            pg.screenshot(path=path, timeout=30000)
            return True
        except Exception as e:
            print('shot retry', k, str(e)[:60], flush=True)
            pg.wait_for_timeout(300)
    return False


def new_page(br, w, h, url, errs, dsf=1, init=None):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=dsf)
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    if init:
        ctx.add_init_script(init)
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:280]))
    pg.goto(url, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    return ctx, pg


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


# ============================================================
# Z — 정적 검사
# ============================================================
print('== Z static ==', flush=True)
orig_ok, orig_det = True, {}
for f in ['racket3d.js', 'racketshim.js', 'smashsound.js']:
    wp = os.path.join(SRC, 'js', f)
    h_now = sha(wp)
    try:
        out = subprocess.check_output(['git', '-C', REPO, 'show', 'HEAD:badminton-rally-3d/js/' + f], stderr=subprocess.DEVNULL)
        h_head = hashlib.sha256(out).hexdigest()
    except Exception as e:
        h_head = 'ERR:' + str(e)[:40]
    orig_det[f] = [h_now[:12], h_head[:12]]
    if h_now != h_head:
        orig_ok = False
check('Z1 원본 3파일(racket3d.js·racketshim.js·smashsound.js) diff 0', orig_ok, orig_det)

idx = open(os.path.join(DIR, 'index.html'), encoding='utf-8').read()
appmin = open(os.path.join(DIR, 'js/app.min.js'), encoding='utf-8').read()
dsw = open(os.path.join(DIR, 'sw.js'), encoding='utf-8').read()
ssw = open(os.path.join(SRC, 'sw.js'), encoding='utf-8').read()
dcss = open(os.path.join(DIR, 'css/style.min.css'), encoding='utf-8').read()
scss = open(os.path.join(SRC, 'css/style.css'), encoding='utf-8').read()
main_src = open(os.path.join(SRC, 'js/main.js'), encoding='utf-8').read()
ui_src = open(os.path.join(SRC, 'js/ui.js'), encoding='utf-8').read()
cfg_src = open(os.path.join(SRC, 'js/config.js'), encoding='utf-8').read()
audio_src = open(os.path.join(SRC, 'js/audio.js'), encoding='utf-8').read()
pkg = json.load(open(os.path.join(SRC, 'package.json'), encoding='utf-8'))

z2 = ("1.28.94" in idx and "?v=1.28.93" not in idx and "1.28.93" not in appmin and "VERSION = '1.28.94'" in dsw
      and "VERSION = '1.28.94'" in ssw and str(pkg.get('version', '')).endswith('1.28.94') and "APP_VER = '1.28.94'" in main_src)
check('Z2 버전 1.28.94 — dist index/sw · 소스 sw/main APP_VER · package.json · 1.28.93 빌드 잔존 0', z2,
      {'idx': '1.28.94' in idx, 'app93': appmin.count('1.28.93'), 'dsw': '1.28.94' in dsw, 'ssw': '1.28.94' in ssw, 'pkg': pkg.get('version')})

# Z3 사운드 소스 정적 — 소프트클리퍼(0.88) + ceiling 0.85 · 전용 스팅어/팡파르 · 샷별 주파수 튜닝 · SHOT_SOUND_SPEC
z3_ok = ('ceiling.gain.value = 0.85' in audio_src and "shaper.oversample = '2x'" in audio_src and '0.88 * Math.tanh(3 * x)' in audio_src
         and 'createDynamicsCompressor' not in audio_src
         and 'bossIntro(final)' in audio_src and 'premiumFanfare(tier)' in audio_src
         and "this.noise(0.055, 'lowpass', 780, 1.0, 0.24 * (v || 1), t, 320)" in audio_src
         and "this.noise(0.035, 'bandpass', 3000, 1.6, 0.78 * p, t, 1700)" in audio_src
         and "this.noise(0.03, 'bandpass', 4600, 2.4, 0.56 * p, t, 2800)" in audio_src
         and "this.noise(0.04, 'bandpass', 1200, 1.3, 0.72 * p, t, 640)" in audio_src
         and "this.noise(0.03, 'bandpass', 2350, 1.4, 1.0 * p, t, 1400)" in audio_src
         and "this.noise(0.05, 'bandpass', 1200, 1.1, 0.65 * p, t, 560)" in audio_src
         and "drive:      { noise: 1200, tone: 340" in audio_src and "hairpin:    { noise: 4600, tone: 1700" in audio_src
         and "drop:       { noise: 3000, tone: 800" in audio_src and "clear:      { noise: 1200, tone: 300" in audio_src)
check('Z3 audio.js 정적 — soft-clip 0.88 + 출력 상한 ceiling 0.85(DynamicsCompressor 미사용) · bossIntro/premiumFanfare · 샷별 주파수 튜닝(drop 3000·hairpin 4600·drive 1200·serve 2350·clear 1200·footstep lowpass 780) · SHOT_SOUND_SPEC 동기', z3_ok, {})

# Z4 UI 소스 정적 — 보스 스팅어 호출 · 프리미엄 팡파르 분기 · 그랜드 마스터 칩 태그 👑
z4_ok = ('sfx.bossIntro(!!(boss.final || slot === 4))' in ui_src
         and 'st.def.premium && g.sfx.premiumFanfare' in ui_src and "premiumFanfare(st.def.id === 'grandmaster' ? 3" in ui_src
         and "(u.skinsTag || '라켓')" in ui_src
         and "skinsTag: '👑', skins: '최종 황금 칭호'" in cfg_src)
check('Z4 ui.js/config.js 정적 — showBossIntro→sfx.bossIntro(최종 보스 구분) · _chestBurst 프리미엄 박스→premiumFanfare(등급 1/2/3) · 트로피 로드 칩 skinsTag(👑 최종 황금 칭호)', z4_ok,
      {'bossCall': 'sfx.bossIntro' in ui_src, 'premCall': 'premiumFanfare' in ui_src, 'tag': "skinsTag: '👑'" in cfg_src})

# Z5 CSS 정적 — 프리미엄 박스 테두리 마감(라운드 18px · 마스크 비네트 · 박스섀도 글로우 · 부모 drop-shadow)
z5_ok = ('#chestopen .co-card.premium .co-artwrap' in scss and 'drop-shadow(0 0 12px color-mix(in srgb, var(--gcol, #ffd24a) 55%, transparent))' in scss
         and '#chestopen .co-card.premium .co-img' in scss and '#chestopen .co-card.premium .co-base > img' in scss
         and 'border-radius: 18px;' in scss and 'mask-size: calc(100% + 44px) calc(100% + 44px);' in scss
         and 'radial-gradient(ellipse closest-side at 50% 50%' in scss
         and '.co-card.premium .co-img' in dcss and 'border-radius:18px' in dcss.replace(' ', '')
         and 'mask-size:calc(100% + 44px) calc(100% + 44px)' in dcss and 'co-card.premium .co-artwrap{' in dcss)
check('Z5 CSS 정적 — #chestopen .co-card.premium 아트: border-radius 18px · radial mask 비네트(+44px 여유) · box-shadow 글로우 · .co-artwrap drop-shadow (src+dist)', z5_ok,
      {'src': 'border-radius: 18px;' in scss, 'dist': 'border-radius:18px' in dcss.replace(' ', '')})

# ============================================================
# 컨텍스트 A — 390×844 · dsf=3
# ============================================================
AUDIO_PROBE = r"""
async () => {
  const S = window.__SR;
  const sfx = S.sfx || (S.ui && S.ui.game && S.ui.game.sfx);
  if (!sfx) return { err: 'no sfx' };
  sfx.muted = false;
  const OAC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
  const RealAC = window.AudioContext, RealWAC = window.webkitAudioContext;
  const SR = 44100;
  const mk = (fn, dur) => {
    let off = null;
    window.AudioContext = function () { off = new OAC(2, SR, Math.round(SR * (dur || 1.6))); return off; };
    window.webkitAudioContext = window.AudioContext;
    sfx.ctx = null; sfx.master = null; sfx.noiseBuf = null;
    sfx.unlock();
    window.AudioContext = RealAC; window.webkitAudioContext = RealWAC;
    fn();
    return off.startRendering();
  };
  const fftPow = (re, im) => {
    const n = re.length;
    for (let i = 1, j = 0; i < n; i++) {
      let bit = n >> 1;
      for (; j & bit; bit >>= 1) j ^= bit;
      j ^= bit;
      if (i < j) { let t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; }
    }
    for (let len = 2; len <= n; len <<= 1) {
      const ang = -2 * Math.PI / len; const wr = Math.cos(ang), wi = Math.sin(ang);
      for (let i = 0; i < n; i += len) {
        let cr = 1, ci = 0;
        for (let k = 0; k < len / 2; k++) {
          const ur = re[i + k], ui = im[i + k];
          const vr = re[i + k + len / 2] * cr - im[i + k + len / 2] * ci;
          const vi = re[i + k + len / 2] * ci + im[i + k + len / 2] * cr;
          re[i + k] = ur + vr; im[i + k] = ui + vi;
          re[i + k + len / 2] = ur - vr; im[i + k + len / 2] = ui - vi;
          const ncr = cr * wr - ci * wi; ci = cr * wi + ci * wr; cr = ncr;
        }
      }
    }
  };
  const analyze = (buf) => {
    const d = buf.getChannelData(0); const N = d.length;
    let peak = 0, pidx = 0, sum = 0, clip = 0;
    for (let i = 0; i < N; i++) { const a = Math.abs(d[i]); if (a > peak) { peak = a; pidx = i; } if (a >= 0.999) clip++; sum += d[i] * d[i]; }
    const rms = Math.sqrt(sum / N);
    let t10 = -1, t90 = -1;
    for (let i = 0; i < N; i++) { const a = Math.abs(d[i]); if (t10 < 0 && a >= peak * 0.1) t10 = i; if (t90 < 0 && a >= peak * 0.9) { t90 = i; break; } }
    let last = pidx;
    for (let i = N - 1; i >= pidx; i--) { if (Math.abs(d[i]) >= peak * 0.0316) { last = i; break; } }
    const W = 2048; let st = Math.max(0, t10 - Math.floor(W * 0.15)); if (st + W > N) st = Math.max(0, N - W);
    const re = new Float64Array(W), im = new Float64Array(W);
    for (let i = 0; i < W; i++) { const h = 0.5 - 0.5 * Math.cos(2 * Math.PI * i / (W - 1)); re[i] = (d[st + i] || 0) * h; im[i] = 0; }
    fftPow(re, im);
    let num = 0, den = 0, eLow = 0, eMid = 0, eHigh = 0;
    for (let k = 1; k < W / 2; k++) {
      const f = k * SR / W; const p = re[k] * re[k] + im[k] * im[k];
      num += f * p; den += p;
      if (f < 500) eLow += p; else if (f < 2500) eMid += p; else eHigh += p;
    }
    const tot = eLow + eMid + eHigh || 1; const db = (x) => +(20 * Math.log10(Math.max(1e-6, x))).toFixed(1);
    return { peak: +peak.toFixed(3), rms: +rms.toFixed(4), rmsDb: db(rms), clipSamples: clip,
      attackMs: t10 >= 0 ? +((t90 - t10) / SR * 1000).toFixed(1) : null, decayMs: +((last - pidx) / SR * 1000).toFixed(0),
      centroid: den > 0 ? Math.round(num / den) : 0, low: +(eLow / tot).toFixed(2), mid: +(eMid / tot).toFixed(2), high: +(eHigh / tot).toFixed(2) };
  };
  const one = async (fn, dur) => analyze(await mk(fn, dur));
  const med = (arr) => { const s = arr.slice().sort((a, b) => a - b); return s[Math.floor(s.length / 2)]; };
  const rep = async (fn, dur, n) => {
    const rs = []; for (let i = 0; i < (n || 3); i++) rs.push(await one(fn, dur));
    const out = { peak: Math.max.apply(null, rs.map((r) => r.peak)), rms: med(rs.map((r) => r.rms)), clipSamples: rs.reduce((a, r) => a + r.clipSamples, 0),
      attackMs: med(rs.map((r) => r.attackMs)), decayMs: med(rs.map((r) => r.decayMs)), centroid: med(rs.map((r) => r.centroid)),
      low: med(rs.map((r) => r.low)), mid: med(rs.map((r) => r.mid)), high: med(rs.map((r) => r.high)) };
    out.rmsDb = +(20 * Math.log10(Math.max(1e-6, out.rms))).toFixed(1); out.peakDb = +(20 * Math.log10(Math.max(1e-6, out.peak))).toFixed(1);
    return out;
  };
  const out = { shots: {}, others: {}, mix: {}, master: +sfx.master.gain.value.toFixed(2), ceiling: sfx.ceiling ? +sfx.ceiling.gain.value.toFixed(2) : null,
    hasBoss: typeof sfx.bossIntro === 'function', hasPrem: typeof sfx.premiumFanfare === 'function',
    hasComp: typeof sfx.limiter !== 'undefined' || typeof sfx.compressor !== 'undefined' };
  const kinds = ['smash', 'jumpSmash', 'kill', 'clear', 'drop', 'hairpin', 'cut', 'drive', 'serve', 'push', 'lift', 'crossDrop', 'jumpDrop'];
  for (const k of kinds) out.shots[k] = await rep(() => sfx.hit(k, 1, 0), 1.2, 3);
  out.shots.footstep = await rep(() => sfx.footstep(1), 0.6, 3);
  out.others.cheer = await rep(() => sfx.cheer(1), 2.4, 1);
  out.others.chestFanfare = await rep(() => sfx.chestFanfare(true), 2.4, 1);
  out.others.bossIntro = await rep(() => sfx.bossIntro(false), 2.4, 1);
  out.others.bossIntroFinal = await rep(() => sfx.bossIntro(true), 2.4, 1);
  for (const t of [1, 2, 3]) out.others['premiumFanfare' + t] = await rep(() => sfx.premiumFanfare(t), 2.4, 1);
  out.mix.all = await rep(() => {
    sfx.hit('smash', 1.35, 3); sfx.cheer(1); sfx.ooh(0.85); sfx.chestCoin(); sfx.chestFanfare(true);
    sfx.chestBurst(2); sfx.chestImpact(2); sfx.clap(1); sfx.point(true, 1); sfx.footstep(1); sfx.bossIntro(true);
  }, 2.4, 1);
  out.mix.smashCheerCoin = await rep(() => { sfx.hit('smash', 1.35, 3); sfx.cheer(1); sfx.chestCoin(); sfx.chestFanfare(true); }, 2.4, 1);
  out.mix.bossCheer = await rep(() => { sfx.bossIntro(true); sfx.cheer(1); sfx.crowd(1); }, 2.4, 1);
  out.mix.premium = await rep(() => { sfx.premiumFanfare(3); sfx.chestImpact(2); sfx.chestBurst(2); sfx.clap(1); }, 2.4, 1);
  return out;
}
"""

with sync_playwright() as p:
    br = P.launch(p)
    errsA = []
    ctxA, pg = new_page(br, 390, 844, BASE + '&onboard=0', errsA, dsf=3)
    pg.wait_for_timeout(1400)

    # ---------- B. 트로피 로드 그랜드 마스터 칩 문구 ----------
    try:
        pg.evaluate("""() => { const S=window.__SR; S.setTrophy(5200); S.setUnlockedLeague(4); S.ui.openTrophyRoad('here'); }""")
        pg.wait_for_timeout(600)
        pg.evaluate("""() => { const tr=document.getElementById('tro-road'); const gm=tr.querySelector('.tr-league.tr-gm'); if (gm) tr.scrollTop = Math.max(0, gm.offsetTop - 4); }""")
        pg.wait_for_timeout(400)
        cap(pg, os.path.join(OUT, 'v12894-trophy-chip-390.png'))
        tro = pg.evaluate("""() => { const tr=document.getElementById('tro-road'); const card=document.querySelector('#trophyroad .tr-card');
           const gm=tr.querySelector('.tr-unlock[data-unlock="gm"]'); const others=[...tr.querySelectorAll('.tr-unlock')].filter(e=>e.dataset.unlock!=='gm').map(e=>e.dataset.unlock);
           const dUnlock=tr.querySelector('.tr-unlock[data-unlock="d"]');
           const bars=[...gm.querySelectorAll('.tru-b,.tru-p')].map(e=>({ tag:(e.querySelector('em')||{}).textContent||'', txt:e.innerText.replace(/\\s+/g,' ').trim() }));
           return { chips: bars, full: gm.innerText.replace(/\\s+/g,' ').trim(), html: gm.innerHTML,
             ov: [...gm.children].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.className),
             gmW: Math.round(gm.getBoundingClientRect().width), gmH: Math.round(gm.getBoundingClientRect().height),
             cardSW: card.scrollWidth, cardCW: card.clientWidth, trackSW: tr.scrollWidth, trackCW: tr.clientWidth,
             dRacket: (()=>{ const b=dUnlock.querySelectorAll('.tru-b')[1]; return b ? { tag:b.querySelector('em').textContent, txt:b.innerText.replace(/\\s+/g,' ').trim() } : null; })(),
             nodes: tr.querySelectorAll('.tr-node').length, lgs: tr.querySelectorAll('.tr-league').length,
             hasOld: bars.some(c=>c.txt.indexOf('라켓')>=0 && c.txt.indexOf('최종 황금')>=0), hasNew: bars.some(c=>c.txt === '👑 최종 황금 칭호') }; }""")
        chips = [c['txt'] for c in tro['chips']]
        b1_ok = (tro['hasNew'] is True and tro['hasOld'] is False
                 and chips == ['상자 마스터 · 선수 · 레전드 상자', '👑 최종 황금 칭호', '🎁 잭팟 합계 1.0%']
                 and tro['chips'][1]['tag'] == '👑'
                 and tro['ov'] == [] and tro['nodes'] == 20 and tro['lgs'] == 6
                 and tro['cardSW'] <= tro['cardCW'] + 1 and tro['trackSW'] <= tro['trackCW'] + 1
                 and tro['dRacket'] and tro['dRacket']['tag'] == '라켓' and '스킨' in tro['dRacket']['txt'])
        check('B1 트로피 로드 그랜드 마스터 헤더 칩 — "👑 최종 황금 칭호"(태그 👑) · 구 문구 "라켓 최종 황금 칭호" 0 · 다른 5개 리그 칩 태그 "라켓" 유지 · 20노드·6리그 · 넘침 0',
              b1_ok, {'chips': chips, 'dRacket': tro['dRacket'], 'ov': tro['ov'], 'hasOld': tro['hasOld']})
        pg.evaluate("() => window.__SR.ui.closeTrophyRoad()")
        pg.wait_for_timeout(200)
    except Exception:
        traceback.print_exc()
        check('B 트로피 로드 칩 검증 예외', False, traceback.format_exc()[-400:])

    # ---------- C. 프리미엄 박스 개봉 테두리 + 팡파르 트리거 ----------
    try:
        pg.evaluate("""() => { const S=window.__SR; S.toMenu(); S.save.skins={owned:[],pieces:[],equippedParts:{}};
           S.save.chests.slots=[{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0}];
           S.save.chests.unlocking=-1; const a=S.premium.award('grandmaster'); window.__rw=a.reward; S.ui.showChestReward(a.reward); }""")
        pg.wait_for_timeout(500)
        snd0 = pg.evaluate("() => ({ prem: (window.__SR.ui.game.sfx.stat.premiumFanfare || 0), chest: (window.__SR.ui.game.sfx.stat.chest || 0) })")
        st0 = pg.evaluate("() => window.__SR.ui.chestState()")
        taps = st0['taps'] if st0.get('taps') else 3
        for i in range(taps):
            pg.evaluate("() => window.__SR.ui.chestTap()")
            pg.wait_for_timeout(230 if i < taps - 1 else 620)
        pg.wait_for_timeout(750)
        pg.evaluate("() => window.__SR.ui.chestTap()")
        pg.wait_for_timeout(900)
        cap(pg, os.path.join(OUT, 'v12894-premium-box-blend-390.png'))
        c1 = pg.evaluate("""() => { const S=window.__SR; const st=S.ui.chestState(); const card=document.getElementById('co-card');
           const img=document.getElementById('co-base-img'); const ci=document.getElementById('co-img'); const wrap=document.getElementById('co-artwrap');
           const cs=getComputedStyle(img), cs2=getComputedStyle(ci), cw=getComputedStyle(wrap);
           const r=img.getBoundingClientRect(); const cwv=card.getBoundingClientRect().width || 1;
           const textOv=[...card.querySelectorAll('.cr-card, .cr-card *, #chest-title, .co-head > *, #chest-ok, .chest-view-btn, .co-prompt, .co-summary, .co-countdown')].filter(e=>e.scrollWidth>e.clientWidth+1 && !e.classList.contains('hidden')).map(e=>(e.className||e.id||'').toString().slice(0,30)).slice(0,8);
           return { open: st.open, stage: st.stage, cardIdx: st.cardIdx, cardsTotal: st.cardsTotal, premiumCls: card.classList.contains('premium'),
             src: img.getAttribute('src'), natW: img.naturalWidth, imgW: Math.round(r.width), imgH: Math.round(r.height),
             radius: cs.borderRadius, mask: cs.maskImage || cs.webkitMaskImage || '', maskSize: cs.maskSize || cs.webkitMaskSize || '',
             shadow: cs.boxShadow || 'none', wrapFilter: cw.filter || 'none', ciRadius: cs2.borderRadius, ciMask: (cs2.maskImage || cs2.webkitMaskImage || ''),
             title: document.getElementById('chest-title').textContent,
             cards: [...document.querySelectorAll('#chest-rewards .cr-card')].map(e=>e.innerText.replace(/\\s+/g,' ').trim()),
             cardSW: card.scrollWidth, cardCW: card.clientWidth, cardW: Math.round(cwv), textOv,
             prem: (S.ui.game.sfx.stat.premiumFanfare || 0), chest: (S.ui.game.sfx.stat.chest || 0), fanfareSnd: (S.ui._chestSnd || {}).fanfare || 0 }; }""")
        c1_ok = (c1['open'] is True and c1['stage'] == 3 and c1['premiumCls'] is True and 'box-grandmaster.webp' in c1['src'] and c1['natW'] == 514
                 and c1['radius'] == '18px' and c1['ciRadius'] == '18px'
                 and 'radial-gradient' in c1['mask'] and '44px' in c1['maskSize'] and 'radial-gradient' in c1['ciMask']
                 and c1['shadow'] != 'none' and 'px' in c1['shadow']
                 and 'drop-shadow' in c1['wrapFilter']
                 and c1['prem'] >= snd0['prem'] + 1 and c1['fanfareSnd'] >= 1
                 and c1['textOv'] == [] and '그랜드 마스터 박스' in c1['title'])
        check('C1 프리미엄 박스(그랜드 마스터) 개봉 — border-radius %s · mask 비네트(+44px) · box-shadow 글로우 · co-artwrap drop-shadow · 원본 아트 514px · card.premium · 가로넘침 0 · premiumFanfare 호출(+%d)' % (
            c1['radius'], c1['prem'] - snd0['prem']),
              c1_ok, {'radius': c1['radius'], 'mask': str(c1['mask'])[:70], 'maskSize': c1['maskSize'], 'shadow': str(c1['shadow'])[:80], 'filter': str(c1['wrapFilter'])[:70],
                      'prem': c1['prem'], 'fanfareSnd': c1['fanfareSnd'], 'cards': c1['cards'][:1]})
        pg.evaluate("() => { window.__SR.ui.closeChestReward(true); }")
        pg.wait_for_timeout(300)

        # C2 나머지 프리미엄 박스 2종(프로·챌린저)도 같은 테두리 마감 + 팡파르 등급
        c2 = {}
        for box, tier in [('probox', 2), ('challenger', 1)]:
            pg.evaluate("""(box) => { const S=window.__SR; S.save.skins={owned:[],pieces:[],equippedParts:{}};
               S.save.chests.slots=[{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0}];
               S.save.chests.unlocking=-1; const a=S.premium.award(box); window.__rw=a.reward; S.ui.showChestReward(a.reward); }""", box)
            pg.wait_for_timeout(400)
            st = pg.evaluate("() => window.__SR.ui.chestState()")
            tp = st['taps'] if st.get('taps') else 3
            p0 = pg.evaluate("() => (window.__SR.ui.game.sfx.stat.premiumFanfare || 0)")
            for i in range(tp):
                pg.evaluate("() => window.__SR.ui.chestTap()")
                pg.wait_for_timeout(230 if i < tp - 1 else 620)
            pg.wait_for_timeout(750)
            pg.evaluate("() => window.__SR.ui.chestTap()")
            pg.wait_for_timeout(700)
            c2[box] = pg.evaluate("""() => { const S=window.__SR; const img=document.getElementById('co-base-img'); const cs=getComputedStyle(img); const card=document.getElementById('co-card');
               return { src: img.getAttribute('src'), natW: img.naturalWidth, radius: cs.borderRadius, mask: (cs.maskImage || cs.webkitMaskImage || '').slice(0, 40),
                 shadow: cs.boxShadow !== 'none', prem: (S.ui.game.sfx.stat.premiumFanfare || 0), premiumCls: card.classList.contains('premium') }; }""")
            c2[box]['delta'] = c2[box]['prem'] - p0
            pg.evaluate("() => { window.__SR.ui.closeChestReward(true); }")
            pg.wait_for_timeout(300)
        c2_ok = all(c2[b]['radius'] == '18px' and 'radial-gradient' in c2[b]['mask'] and c2[b]['shadow'] is True and c2[b]['premiumCls'] is True
                    and c2[b]['natW'] > 100 and ('box-pro.webp' in c2[b]['src'] if b == 'probox' else 'box-challenger.webp' in c2[b]['src']) and c2[b]['delta'] == 1
                    for b in ('probox', 'challenger'))
        check('C2 프리미엄 박스 프로·챌린저 — 같은 라운드 18px + 비네트 + 글로우 · 원본 아트(552px/480px) · 등급별 premiumFanfare 1회씩', c2_ok, c2)
    except Exception:
        traceback.print_exc()
        check('C 프리미엄 박스 검증 예외', False, traceback.format_exc()[-400:])

    # ---------- D. 보스 등장 스팅어 트리거 ----------
    try:
        b0 = pg.evaluate("() => (window.__SR.ui.game.sfx.stat.boss || 0)")
        bi = pg.evaluate("""() => { const S=window.__SR; S.ui.showBossIntro({ name:'테스트 보스', tag:'승급전', desc:'시험', icon:'🔥', final:true }, 4);
           const st=S.ui.bossIntroState(); const b=(S.ui.game.sfx.stat.boss||0); S.ui.showBossIntro(null); return { visible: st.visible, text: st.text.slice(0, 60), boss: b }; }""")
        check('D1 승급 보스 인트로 배너 → sfx.bossIntro 스팅어 1회 호출(배너 표시 "%s" · stat.boss %d→%d)' % (bi['text'][:24], b0, bi['boss']),
              bi['visible'] is True and bi['boss'] == b0 + 1 and '테스트 보스' in bi['text'], bi)
    except Exception:
        traceback.print_exc()
        check('D 보스 스팅어 예외', False, traceback.format_exc()[-300:])

    # ---------- E. 사운드 오프라인 실측 ----------
    audio = {}
    try:
        audio = pg.evaluate(AUDIO_PROBE)
        if audio.get('err'):
            check('E0 사운드 프로브 실패', False, audio)
        # E1 클리핑 0 — 최악 동시 발음 4종
        mixes = audio['mix']
        mx = max(v['peak'] for v in mixes.values())
        clip = sum(v['clipSamples'] for v in mixes.values())
        e1_ok = (clip == 0 and mx < 0.90 and all(v['peak'] < 0.90 for v in mixes.values()))
        check('E1 클리핑 0 실측 — 최악 동시 발음 4종 최대 피크 %.3f (v1.28.93 0.983 → 0.85 상한) · 1.0 이상 샘플 %d개 · master %s · ceiling %s' % (mx, clip, audio.get('master'), audio.get('ceiling')),
              e1_ok and audio.get('master') == 1.4 and audio.get('ceiling') == 0.85, mixes)

        # E2 샷별 타구음 구분 — 7종+커트: 두 샷마다 최소 한 지표에서 분명히 다름
        sh = audio['shots']
        classes = ['smash', 'clear', 'drive', 'serve', 'drop', 'hairpin', 'cut', 'footstep']
        weak, ratios = [], []
        for a, b in itertools.combinations(classes, 2):
            x, y = sh[a], sh[b]
            cr = max(x['centroid'], y['centroid']) / max(1, min(x['centroid'], y['centroid']))
            dr = max(x['decayMs'], y['decayMs']) / max(1, min(x['decayMs'], y['decayMs']))
            ar = max(x['attackMs'] or 0.1, y['attackMs'] or 0.1) / max(0.1, min(x['attackMs'] or 0.1, y['attackMs'] or 0.1))
            ld = abs(x['low'] - y['low'])
            ratios.append((a, b, round(cr, 2), round(dr, 2), round(ar, 2), round(ld, 2)))
            if not (cr >= 1.25 or dr >= 1.4 or ar >= 1.5 or ld >= 0.22):
                weak.append(ratios[-1])
        tbl = {k: {'cen': sh[k]['centroid'], 'dec': sh[k]['decayMs'], 'atk': sh[k]['attackMs'], 'low': sh[k]['low'], 'mid': sh[k]['mid'], 'high': sh[k]['high'], 'pk': sh[k]['peak']} for k in classes}
        e2_ok = len(weak) == 0
        check('E2 샷별 타구음 구분 실측 — 8종(스매시·클리어·드라이브·서브·드롭·헤어핀·커트·발소리) 전 28쌍 구분: 음색중심 25%%↑ 또는 여운 1.4배↑ 또는 어택 1.5배↑ 또는 저역비 0.22↑ · 약한 쌍 %d' % len(weak),
              e2_ok, {'weak': weak, 'table': tbl})

        # E3 모바일 체감 음량 — 30초 안에 들리는 조용한 구질(드롭·헤어핀·발소리)의 바닥선 + 전체 찢어짐 없음
        q = {'drop': sh['drop'], 'hairpin': sh['hairpin'], 'footstep': sh['footstep']}
        e3_ok = (sh['drop']['peak'] >= 0.55 and sh['hairpin']['peak'] >= 0.50 and sh['footstep']['peak'] >= 0.33
                 and sh['drop']['rmsDb'] >= -34 and sh['hairpin']['rmsDb'] >= -35 and sh['footstep']['rmsDb'] >= -44
                 and max(v['peak'] for v in sh.values()) < 0.95 and sum(v['clipSamples'] for v in sh.values()) == 0
                 and sh['footstep']['centroid'] < 1100)
        check('E3 모바일 체감 음량 — 드롭 pk %.2f/rms %.1f · 헤어핀 pk %.2f/rms %.1f · 발소리 pk %.2f/rms %.1f(중심 %dHz) · 전 샷 최대 피크 %.2f (<0.95) · 클립 0' % (
            sh['drop']['peak'], sh['drop']['rmsDb'], sh['hairpin']['peak'], sh['hairpin']['rmsDb'], sh['footstep']['peak'], sh['footstep']['rmsDb'], sh['footstep']['centroid'],
            max(v['peak'] for v in sh.values())),
              e3_ok, {k: {'pk': v['peak'], 'rms': v['rmsDb']} for k, v in q.items()})

        # E4 보스 등장 스팅어 · 프리미엄 박스 팡파르 — 웅장한 코드/팡파르가 깨짐 없이
        o = audio['others']
        e4_ok = (audio.get('hasBoss') is True and audio.get('hasPrem') is True
                 and o['bossIntro']['rmsDb'] >= -20 and o['bossIntro']['decayMs'] >= 500 and 0.4 <= o['bossIntro']['peak'] < 0.9 and o['bossIntro']['clipSamples'] == 0
                 and o['bossIntroFinal']['rmsDb'] >= -19 and o['bossIntroFinal']['decayMs'] >= 500 and 0.4 <= o['bossIntroFinal']['peak'] < 0.9 and o['bossIntroFinal']['clipSamples'] == 0
                 and o['premiumFanfare1']['rmsDb'] >= -22 and o['premiumFanfare2']['rmsDb'] >= -22 and o['premiumFanfare3']['rmsDb'] >= -20
                 and o['premiumFanfare3']['rmsDb'] > o['premiumFanfare1']['rmsDb'] and o['premiumFanfare3']['decayMs'] >= 800
                 and all(0.4 <= o['premiumFanfare' + str(t)]['peak'] < 0.9 and o['premiumFanfare' + str(t)]['clipSamples'] == 0 for t in (1, 2, 3)))
        check('E4 보스 등장 스팅어(일반 rms %.1f/여운 %dms · 최종 rms %.1f/여운 %dms) · 프리미엄 팡파르 1~3등급(rms %.1f/%.1f/%.1f · 3등급 여운 %dms) — 피크 0.4~0.9 · 클립 0' % (
            o['bossIntro']['rmsDb'], o['bossIntro']['decayMs'], o['bossIntroFinal']['rmsDb'], o['bossIntroFinal']['decayMs'],
            o['premiumFanfare1']['rmsDb'], o['premiumFanfare2']['rmsDb'], o['premiumFanfare3']['rmsDb'], o['premiumFanfare3']['decayMs']),
              e4_ok, {k: {'pk': o[k]['peak'], 'rms': o[k]['rmsDb'], 'dec': o[k]['decayMs'], 'clip': o[k]['clipSamples']} for k in ['bossIntro', 'bossIntroFinal', 'premiumFanfare1', 'premiumFanfare2', 'premiumFanfare3']})
    except Exception:
        traceback.print_exc()
        check('E 사운드 실측 예외', False, traceback.format_exc()[-500:])

    check('Z6 A(390) 컨텍스트 콘솔 오류 0 (%d)' % len(ERG(errsA)), len(ERG(errsA)) == 0, ERG(errsA)[:5])
    ctxA.close()

    # ============================================================
    # 컨텍스트 S — 320×568
    # ============================================================
    try:
        errsS = []
        ctxS, pgS = new_page(br, 320, 568, BASE + '&onboard=0', errsS, dsf=2)
        pgS.wait_for_timeout(1300)
        pgS.evaluate("""() => { const S=window.__SR; S.setTrophy(5200); S.setUnlockedLeague(4); S.ui.openTrophyRoad('here'); }""")
        pgS.wait_for_timeout(600)
        pgS.evaluate("""() => { const tr=document.getElementById('tro-road'); const gm=tr.querySelector('.tr-league.tr-gm'); if (gm) tr.scrollTop = Math.max(0, gm.offsetTop - 4); }""")
        pgS.wait_for_timeout(400)
        cap(pgS, os.path.join(OUT, 'v12894-trophy-chip-320.png'))
        s1 = pgS.evaluate("""() => { const tr=document.getElementById('tro-road'); const gm=tr.querySelector('.tr-unlock[data-unlock="gm"]'); const card=document.querySelector('#trophyroad .tr-card');
           const chips=[...gm.querySelectorAll('.tru-b,.tru-p')].map(e=>e.innerText.replace(/\\s+/g,' ').trim());
           return { chips, hasNew: chips.indexOf('👑 최종 황금 칭호') >= 0, hasOld: chips.some(c=>c.indexOf('라켓')>=0 && c.indexOf('최종 황금')>=0),
             ov:[...gm.children].filter(e=>e.scrollWidth>e.clientWidth+1).length, gmSW:gm.scrollWidth, gmCW:gm.clientWidth,
             cardSW:card.scrollWidth, cardCW:card.clientWidth, trackSW:tr.scrollWidth, trackCW:tr.clientWidth }; }""")
        check('S1 320×568 트로피 로드 그랜드 마스터 칩 — "👑 최종 황금 칭호" · 칩 가로넘침 %d · card %d/%d · track %d/%d' % (
            s1['ov'], s1['cardSW'], s1['cardCW'], s1['trackSW'], s1['trackCW']),
              s1['hasNew'] is True and s1['hasOld'] is False and s1['ov'] == 0 and s1['gmSW'] <= s1['gmCW'] + 1 and s1['cardSW'] <= s1['cardCW'] + 1 and s1['trackSW'] <= s1['trackCW'] + 1, s1)
        pgS.evaluate("() => window.__SR.ui.closeTrophyRoad()")
        pgS.wait_for_timeout(200)

        pgS.evaluate("""() => { const S=window.__SR; S.toMenu(); S.save.skins={owned:[],pieces:[],equippedParts:{}};
           S.save.chests.slots=[{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0},{type:'wood',state:'locked',endsAt:0}];
           S.save.chests.unlocking=-1; const a=S.premium.award('grandmaster'); window.__rw=a.reward; S.ui.showChestReward(a.reward); }""")
        pgS.wait_for_timeout(400)
        st = pgS.evaluate("() => window.__SR.ui.chestState()")
        tp = st['taps'] if st.get('taps') else 3
        for i in range(tp):
            pgS.evaluate("() => window.__SR.ui.chestTap()")
            pgS.wait_for_timeout(230 if i < tp - 1 else 620)
        pgS.wait_for_timeout(700)
        pgS.evaluate("() => window.__SR.ui.chestTap()")
        pgS.wait_for_timeout(800)
        s2 = pgS.evaluate("""() => { const S=window.__SR; const img=document.getElementById('co-base-img'); const cs=getComputedStyle(img); const card=document.getElementById('co-card');
           const ci=document.getElementById('co-img');
           const textOv=[...card.querySelectorAll('.cr-card, .cr-card *, #chest-title, .co-head > *, #chest-ok, .chest-view-btn, .co-prompt, .co-summary, .co-countdown')].filter(e=>e.scrollWidth>e.clientWidth+1 && !e.classList.contains('hidden')).length;
           return { radius: cs.borderRadius, mask: (cs.maskImage||cs.webkitMaskImage||'').slice(0,40), ciRadius: getComputedStyle(ci).borderRadius,
             src: img.getAttribute('src'), natW: img.naturalWidth, cardW: Math.round(card.getBoundingClientRect().width), textOv, stage: S.ui.chestState().stage }; }""")
        check('S2 320×568 프리미엄 박스 개봉 — 라운드 %s · 비네트 마스크 · 원본 아트 %dpx · 카드 폭 %dpx · 텍스트 가로넘침 %d' % (
            s2['radius'], s2['natW'], s2['cardW'], s2['textOv']),
              s2['radius'] == '18px' and 'radial-gradient' in s2['mask'] and s2['ciRadius'] == '18px' and s2['natW'] == 514 and s2['stage'] == 3 and s2['textOv'] == 0 and s2['cardW'] <= 300, s2)
        pgS.evaluate("() => { window.__SR.ui.closeChestReward(true); }")
        pgS.wait_for_timeout(200)
        check('S3 320 컨텍스트 콘솔 오류 0 (%d)' % len(ERG(errsS)), len(ERG(errsS)) == 0, ERG(errsS)[:5])
        ctxS.close()
    except Exception:
        traceback.print_exc()
        check('S 320 검증 예외', False, traceback.format_exc()[-300:])

    br.close()

# ============================================================
# 캡처 파일 · 사운드 실측 저장 · 최종
# ============================================================
caps = ['v12894-trophy-chip-390.png', 'v12894-premium-box-blend-390.png', 'v12894-trophy-chip-320.png']
sz = {c: (os.path.getsize(os.path.join(OUT, c)) if os.path.exists(os.path.join(OUT, c)) else 0) for c in caps}
check('Z7 필수 캡처 ≥ 8KB (%s)' % ', '.join('%s %dKB' % (c.replace('v12894-', '').replace('.png', ''), v // 1024) for c, v in sz.items()), all(v >= 8000 for v in sz.values()), sz)

if audio and not audio.get('err'):
    json.dump(audio, open(os.path.join(OUT, 'verify-v12894-audio.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

server.shutdown()
ok_n = len([r for r in res if r['ok']])
summary = {'ver': '1.28.94', 'pass': ok_n, 'total': len(res), 'fails': fails, 'results': res, 'ts': time.strftime('%Y-%m-%d %H:%M:%S')}
json.dump(summary, open(os.path.join(OUT, 'verify-v12894.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=lambda o: float(o) if hasattr(o, '__float__') else str(o))
print('==== RESULT %d/%d fails=%s' % (ok_n, len(res), fails), flush=True)
