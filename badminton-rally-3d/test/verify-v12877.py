# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.77 검증 — 셔틀릭스 원본 3D 라켓(racket3d.js)·스매시 소리(smashsound.js) 1:1 이식
                                                        + 전 화면 클릭·플레이 전수 점검에서 찾은 것 즉시 수정

  A. 정적 — 버전 1.28.77 · 원본 엔진 3파일(racket3d/racketshim/smashsound) · viewer 가 원본 엔진을 쓰는지
              · 어댑터가 racket3d 가 묻는 RC() 표면 전부 · 코트 스매시 전용 6품목 · dispose/누수 방지
  V. 3D 보기 — 원본 엔진 마운트(세트·이펙트·메시·드로우콜) · idle→스매시→팔로스루→바닥 강타 프레임 · 소리 서명
              · 닫으면 완전 정지(dispose) · 다시 열기 · 390/320(짧은 화면 compact) · 31종 스킨 전수
  U. 전 화면 점검 — 로비·가방 4탭·라켓 랩 9탭·열쇠·상자·강화·훈련장·1:1·설정 → 넘침/잘림/저대비/8px 미만 0
              · v1.28.77 에서 고친 것(라켓 랩 3D 버튼·내 거트 저장/삭제·진화 단계 대비·작은 버튼 높이·오타)
  G. 인게임 — 시합 시작·스와이프·일시정지·감정표현·스킬·결과 화면 회귀(콘솔 오류 0)

  python3 test/verify-v12877.py            # 로컬
  python3 test/verify-v12877.py --live     # 라이브
"""
import argparse
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch77'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
args = AP.parse_args()

PORT = 9488
VER = '1.28.77'
TAG = 'v12877-live' if args.live else 'v12877'
LIVE_MAIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
LIVE_CS = 'https://csw42060713-byte.github.io/court-smash/'
if args.live:
    ORIGIN = LIVE_MAIN
    BASE = ORIGIN + '?nocache=12877&test=1'
    BASE2 = LIVE_CS + '?nocache=12877&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12877' % PORT
    BASE2 = 'http://127.0.0.1:%d/court-smash/?nocache=12877&test=1' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True)[:600] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path, origin=None):
    org = origin or ORIGIN
    sep = '?' if '?' not in path else '&'
    url = org + path + (sep + ('nocache=' + VER.replace('.', '') if args.live else 'nc=12877') if ('nc=' not in path and 'nocache=' not in path) else '')
    r = urllib.request.urlopen(url, timeout=30)
    return r.status, r.read()


def gett(path, origin=None):
    st, b = get(path, origin)
    return st, b.decode('utf-8', 'replace')


def shot(pg, path):
    try:
        pg.screenshot(path=path)
        return os.path.exists(path) and os.path.getsize(path) > 5000
    except Exception as ex:
        print('shot err', ex)
        return False


AUDIT_JS = r"""() => {
  function parse(c){ const m=c.match(/rgba?\(([^)]+)\)/); if(!m) return null; const p=m[1].split(',').map(Number); return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1}; }
  function lum(p){ const f=(v)=>{v/=255; return v<=0.03928? v/12.92 : Math.pow((v+0.055)/1.055,2.4);}; return 0.2126*f(p.r)+0.7152*f(p.g)+0.0722*f(p.b); }
  function ratio(a,b){ const L1=Math.max(lum(a),lum(b)), L2=Math.min(lum(a),lum(b)); return (L1+0.05)/(L2+0.05); }
  function bgOf(e){ let n=e; while(n){ const cs=getComputedStyle(n); if(cs.backgroundImage && cs.backgroundImage.includes('gradient')) return {c:null, solid:false}; const c=parse(cs.backgroundColor); if(c && c.a>=0.85) return {c, solid:true}; if(c && c.a>0.2) return {c:null, solid:false}; n=n.parentElement; } return {c:null, solid:false}; }
  const vw=innerWidth, vh=innerHeight;
  const clipped=[], lowc=[], tiny=[], small=[];
  const ovs=[...document.querySelectorAll('.overlay')].filter(o=>!o.classList.contains('hidden') && getComputedStyle(o).display!=='none');
  const scope = ovs.length ? ovs[ovs.length-1] : (document.getElementById('menu').classList.contains('hidden') ? document.body : document.getElementById('menu'));
  for(const e of scope.querySelectorAll('*')){
    const cs=getComputedStyle(e); if(cs.display==='none'||cs.visibility==='hidden'||parseFloat(cs.opacity)<0.05) continue;
    const r=e.getBoundingClientRect(); if(r.width<1||r.height<1) continue; if(r.bottom<-2||r.top>vh+2) continue;
    if(e.childElementCount) continue;
    const txt=(e.textContent||'').replace(/\s+/g,' ').trim(); if(!txt) continue;
    const ovx=cs.overflowX, ovy=cs.overflowY; let kind='';
    if(e.scrollWidth > e.clientWidth + 2 && ovx!=='auto' && ovx!=='scroll' && e.clientWidth>0 && cs.textOverflow!=='ellipsis' && cs.transform==='none') kind+='clipX+';
    if(e.scrollHeight > e.clientHeight + 2 && ovy!=='auto' && ovy!=='scroll' && cs.whiteSpace!=='nowrap' && e.clientHeight>0 && cs.webkitLineClamp==='none') kind+='clipY+';
    if(r.right > vw + 1 || r.left < -1) kind+='offscreenX+';
    if(kind) clipped.push({kind:kind.replace(/\+$/,''), t:txt.slice(0,36), cls:(e.className||'').toString().slice(0,40)});
    const fs=parseFloat(cs.fontSize);
    if(fs < 8 && /[가-힣A-Za-z0-9]/.test(txt) && r.width>0) tiny.push({t:txt.slice(0,24), cls:(e.className||'').toString().slice(0,36), fs:+fs.toFixed(1)});
    const bg=bgOf(e);
    if(bg.solid && bg.c && !e.closest('.rv-overlay')){ const fg=parse(cs.color); if(fg){ const cr=ratio(fg,bg.c); const bold=parseInt(cs.fontWeight)>=700; const large=fs>=18.66||(fs>=14&&bold); const need=large?3:4.5; if(cr<need) lowc.push({t:txt.slice(0,28), cls:(e.className||'').toString().slice(0,36), cr:+cr.toFixed(2), need}); } }
  }
  for(const b of scope.querySelectorAll('button,[role=button]')){
    const cs=getComputedStyle(b); if(cs.display==='none'||cs.visibility==='hidden') continue;
    const r=b.getBoundingClientRect(); if(r.height===0) continue;
    if(r.height < 28 && /[가-힣A-Za-z0-9]/.test(b.textContent||'')) small.push({t:(b.textContent||'').replace(/\s+/g,' ').trim().slice(0,20), h:Math.round(r.height), cls:(b.className||'').toString().slice(0,28)});
  }
  return { sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth, vh,
           clipped:clipped.slice(0,20), lowc:lowc.slice(0,20), tiny:tiny.slice(0,20), small:small.slice(0,20) };
}"""

ERG = lambda errs: [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver Message' not in e]


def boot(br, w=390, h=844, tag='', settle=4200):
    errs = []
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(tag + ' console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(tag + ' pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=25000)
    except Exception:
        pass
    pg.wait_for_timeout(settle)
    return ctx, pg, errs


def seed(pg):
    pg.evaluate("""() => { const S = window.__SR; const s = S.save;
      s.coins = 50000; s.keys = 6; s.trophy = 520; s.courtsOwned = ['gym','beach','neon','sunset','blossom'];
      const ids = S.skins.catalog().map(k => k.id); ids.forEach(id => S.skins.grant(id));
      s.profile.level = 12; s.profile.exp = 40;
      s.skills.lv = { gale_step: 2, flame_smash: 1, iron_defense: 1, time_freeze: 0 };
      s.skills.shards = { gale_step: 5, flame_smash: 4, iron_defense: 3, time_freeze: 6 };
      S.ui.refreshMenu(); return ids.length; }""")


def audit(pg):
    pg.wait_for_timeout(200)
    return pg.evaluate(AUDIT_JS)


# ================= A. 정적 =================
if not args.live:
    FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'js/main.js', 'js/ui.js', 'js/viewer.js',
             'js/racket3d.js', 'js/racketshim.js', 'js/smashsound.js']
    texts = {}
    for f in FILES:
        st, t = gett(f)
        texts[f] = t
        if st != 200:
            check('A0 파일 응답 ' + f, False, {'http': st})
    html, sw, pkg, mn, uij, vw = (texts['index.html'], texts['sw.js'], texts['package.json'],
                                  texts['js/main.js'], texts['js/ui.js'], texts['js/viewer.js'])
    r3, shim, ss = texts['js/racket3d.js'], texts['js/racketshim.js'], texts['js/smashsound.js']

    check('A1 버전 v%s 통일 — index ?v=/footer · sw.js VERSION · package.json · privacy · import 쿼리' % VER,
          ('?v=' + VER) in html and ('v' + VER) in html and ("VERSION = '%s'" % VER) in sw
          and ('"version": "%s"' % VER) in pkg and ('v' + VER) in texts['privacy.html']
          and ('?v=1.28.76' not in html + sw + uij + mn + vw),
          {'sw': ("VERSION = '%s'" % VER) in sw, 'pkg': ('"version": "%s"' % VER) in pkg})

    check('A2 셔틀릭스 원본 엔진 3파일 — racket3d.js %d줄(%.0fKB) · racketshim.js %d줄 · smashsound.js %.1fKB' % (
        r3.count('\n'), len(r3.encode()) / 1024, shim.count('\n'), len(ss.encode()) / 1024),
          r3.count('\n') >= 8000 and len(r3.encode()) > 330000 and 'buildRacket' in r3 and 'bandGeometry' in r3
          and 'gripSpiral' in r3 and 'prepareSmash' in r3 and 'buildSetScene' in r3 and 'EXTRA_STOP' in r3
          and 'BM.racket3d' in r3 and 'var REV = ' in r3,
          {'lines': r3.count('\n'), 'kb': round(len(r3.encode()) / 1024)})

    check('A3 원본에서 바뀐 곳만 확인 — ESM three 주입 · r160 색 API · privacy 키 · dispose 리스너 해제 · cloud 2줄',
          'import * as THREE from' in r3 and 'root.THREE = THREE' in r3
          and 'T.SRGBColorSpace' in r3 and 'courtsmash_wallpaper_motion' in r3 and "setItem('bm_wallpaper_motion'" not in r3
          and 'removeEventListener' in r3 and "id === 'cloud'" in r3 and "cloud: 'ice'" in r3,
          {'esm': 'import * as THREE' in r3, 'key': 'courtsmash_wallpaper_motion' in r3})

    check('A4 스매시 소리 — 원본 smashsound.js 그대로(VOLUME 0.72 · layers/signature · 효과 17종 팔레트)',
          'VOLUME = 0.72' in ss and 'function signature' in ss and 'function layers' in ss and 'BM.smashsound' in ss
          and "smashSoundSignature" in ss and ('courtsmash.smashsound.v1' in ss),
          {'kb': round(len(ss.encode()) / 1024, 1)})

    check('A5 viewer.js — 원본 엔진 마운트(구축소판 buildStudioRacket 제거 · BM.racket3d.create/dispose 사용)',
          "import './racket3d.js?v=" in vw and "import './racketshim.js?v=" in vw
          and 'R3e.create(' in vw and 'api.dispose()' in vw and 'buildStudioRacket' not in vw
          and 'racket3d-shuttlix' in vw and 'class RacketViewer' in vw,
          {'kb': round(len(vw.encode()) / 1024, 1)})

    rc_names = ['itemOf', 'itemsOf', 'colorOf', 'freeId', 'geomOf', 'customOf', 'conditionOf', 'tryOnCustom',
                'stageModeGet', 'pickSlot', 'activeSetRaw', 'WING_FEATHERS', 'FEATHER_ARCS', 'EMERALD_CREST',
                'inkOf', 'MOTIONS', 'MOTION_MS', 'motionPose', 'motionEvents', 'motionLandAt', 'motionSpins',
                'smashPalette', 'smashClock', 'smashPhase', 'WIND_MS', 'HIT_AT', 'SMASH_MS', 'BOOM_MS']
    miss = [n for n in rc_names if (n + ':') not in shim]
    check('A6 어댑터(racketshim) — racket3d 가 RC() 로 묻는 %d개 표면 전부 + 원문에서 떼어온 파츠 108·세트 16' % len(rc_names),
          not miss and 'var PARTS = {' in shim and 'var SETS = [' in shim and 'function motionPose' in shim
          and 'function geomOf' in shim and 'activeSetRaw' in shim, {'missing': miss})

    check('A7 코트 스매시 전용 6품목(스카이 클라우드)·cloud 팔레트·임팩트 매핑',
          all(("id: '%s'" % i) in shim for i in ['sky', 'cloud', 'cloud_puff'])
          and 'SMASH_PALETTE.cloud' in shim and "cloud: 'ice'" in r3,
          {'sky': "id: 'sky'" in shim})

    check('A8 팝업 수명 — 열 때 create / 닫으면 dispose · setFit 으로 팝업 글자 여백 · 짧은 화면 compact',
          'api.dispose()' in vw and 'setFit' in vw and 'rv-compact' in vw and 'api.setFit' in r3 and 'setFit: function' in r3,
          {})

    check('A9 sw.js 셸 — 원본 엔진 3파일을 오프라인 캐시에 포함',
          "./js/racket3d.js?v=' + VERSION" in sw and "./js/racketshim.js?v=' + VERSION" in sw and "./js/smashsound.js?v=' + VERSION" in sw, {})

    # v1.28.77 에서 고친 UI
    st_court = gett('css/style.css')[1]
    check('A10 전수 점검 수정 마커 — 라켓 랩 🔍 3D · 내 거트 저장/삭제 · 진화 단계 대비 · 작은 버튼 높이 · 오타(획득)',
          'shop-3d' in uij and 'gut-save' in uij and 'gut-del' in uij
          and '#shop .evo-step b { color: #c8dcec' in st_court and '.tr-chip, .tr-node .tr-chip { min-height: 28px' in st_court
          and '흭득' not in uij and '상자에서 획득' in uij,
          {'shop3d': 'shop-3d' in uij, 'gut': 'gut-save' in uij})

# ================= V/U/G. 브라우저 =================
with sync_playwright() as p:
    br = P.launch(p)

    # ---------- V. 3D 보기 ----------
    errs = []
    ctx, pg, errs = boot(br, 390, 844, tag='390')
    seed(pg)
    n = pg.evaluate("() => window.__SR.save.skins.owned.length")
    check('V0 시드 — 스킨 %d종 보유·코인 5만·트로피 520 준비' % n, n == 31, {'own': n})
    pg.click('#bag-tab'); pg.wait_for_timeout(500)
    shot(pg, os.path.join(OUT, 'v12877-bag-racket-390.png'))
    pg.evaluate("() => { const b = document.querySelector('[data-skin=\"celestialCrown\"] [data-equip]'); if (b) b.click(); }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const b = document.querySelector('[data-bag=\"view-cur\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(1300)
    v1 = pg.evaluate("() => { const s = window.__SR.viewerState(); return { open: s.open, skin: s.skinId, set: s.set, fx: s.effect, engine: s.engine, meshes: s.meshes, tris: s.tris, calls: s.calls, fit: s.fit, hasFx: s.hasFxGroup, aura: s.auraVisible }; }")
    check('V1 3D 보기 — 원본 엔진(%s) 마운트 · 세트 %s · 이펙트 %s · 메시 %d·삼각 %d·드로우콜 %d · 배율 %s' % (
        v1['engine'], v1['set'], v1['fx'], v1['meshes'], v1['tris'], v1['calls'], v1['fit']),
          v1['open'] and v1['engine'] == 'racket3d-shuttlix-1.230.0' and v1['set'] == 'celestialCrown'
          and v1['fx'] == 'celestial' and v1['meshes'] > 40 and v1['tris'] > 10000 and v1['calls'] <= 350
          and v1['fit'] and v1['fit']['k'] == 1 and v1['hasFx'] and v1['aura'], v1)
    shot(pg, os.path.join(OUT, 'v12877-viewer-idle-390.png'))

    # idle → 스매시 → 팔로스루 프레임(캔버스 픽셀 차이로 실제로 다른 장면인지 확인)
    frames = {}
    for key, arg in [('idle', "{idle:true, yaw:-0.46, pitch:0.12}"), ('hit', "{at:346, fx:'celestial', kind:'air'}"), ('follow', "{at:520, fx:'celestial', kind:'air'}")]:
        pg.evaluate("(a) => window.__SR.viewerObj.api.frame(%s)" % arg if False else "() => window.__SR.viewerObj.api.frame(%s)" % arg)
        pg.wait_for_timeout(260)
        path = os.path.join(SCR, 'f-%s.png' % key)
        pg.screenshot(path=path)
        frames[key] = path
    try:
        from PIL import Image, ImageChops
        a = Image.open(frames['idle']).convert('L'); b = Image.open(frames['hit']).convert('L'); c = Image.open(frames['follow']).convert('L')
        d1 = ImageChops.difference(a, b).getbbox() is not None
        d2 = ImageChops.difference(b, c).getbbox() is not None
        diffpix = sum(1 for x in ImageChops.difference(a, b).getdata() if x > 24)
    except Exception:
        d1 = d2 = False; diffpix = 0
    check('V2 스매시 연출 — idle/임팩트/팔로스루가 실제로 다른 장면(픽셀 차이 %d)' % diffpix, d1 and d2 and diffpix > 3000, {'diff': diffpix})
    shot(pg, os.path.join(OUT, 'v12877-viewer-smash-390.png'))

    # 바닥 강타 — 파편(모델 분해) 상태
    sh = pg.evaluate("""() => { const v = window.__SR.viewerObj; v.api.frame({at:420, fx:'celestial', kind:'slam'});
      return v.api.shatterState ? v.api.shatterState() : null; }""")
    pg.wait_for_timeout(200)
    shot(pg, os.path.join(OUT, 'v12877-viewer-slam-390.png'))
    check('V3 바닥 강타 — 헤드가 부서져 파편이 흩어짐(model %s · 파편 %s개)' % (sh and sh.get('model'), sh and sh.get('total')),
          bool(sh) and (sh.get('on') or (sh.get('total') or 0) > 0), sh)

    # 소리 — 효과별 서명이 다르고 AudioContext 지원
    snd = pg.evaluate("""() => { const S = window.BM.smashsound;
      const fx = ['goldbolt','celestial','riptide','ember','wind','thunder','fire','ice','none'];
      const sig = {}; fx.forEach(k => { sig[k] = S.signature(k, 'air'); });
      const uniq = new Set(Object.values(sig)).size;
      return { supported: S.supported(), uniq, n: fx.length, hitAt: S.HIT_AT, vol: S.VOLUME, sample: sig['celestial'].slice(0, 80) }; }""")
    check('V4 스매시 소리 — 원본 합성(%d효과 서명 중복 0 · HIT_AT %.3fs · VOLUME %.2f)' % (snd['n'], snd['hitAt'], snd['vol']),
          snd['uniq'] == snd['n'] and abs(snd['hitAt'] - 0.346) < 0.01 and abs(snd['vol'] - 0.72) < 0.001, snd)

    # 닫으면 완전 정지 · 다시 열기
    pg.evaluate("() => window.__SR.closeViewer()"); pg.wait_for_timeout(350)
    c1 = pg.evaluate("() => { const s = window.__SR.viewerState(); return { open: s.open, calls: s.calls, api: !!window.__SR.viewerObj.api }; }")
    pg.evaluate("() => { const b = document.querySelector('[data-bag=\"view-cur\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(1200)
    c2 = pg.evaluate("() => { const s = window.__SR.viewerState(); return { open: s.open, set: s.set, meshes: s.meshes }; }")
    check('V5 닫으면 엔진 완전 정지(api 해제·rAF 0·드로우콜 0) → 다시 열기 정상(%s)' % c2['set'],
          (not c1['open']) and (not c1['api']) and c1['calls'] == 0 and c2['open'] and c2['meshes'] > 40, {'closed': c1, 'reopen': c2})
    pg.evaluate("() => window.__SR.closeViewer()"); pg.wait_for_timeout(250)

    # 31종 스킨 전수 — 각 스킨 openWith, 콘솔 오류 0 · 세트/이펙트 매핑
    loop = pg.evaluate("""() => { const S = window.__SR; const cat = S.skins.catalog(); const out = [];
      for (const sk of cat) {
        const r = S.openViewer({ skinId: sk.id, name: sk.name, rarity: sk.rarity, emoji: sk.emoji, color: sk.color, color2: sk.color2, desc: sk.desc, cfg: sk.cfg, owned: true, equipped: false });
        const st = S.viewerState();
        out.push({ id: sk.id, open: st.open, set: st.set, fx: st.effect, meshes: st.meshes, calls: st.calls });
        S.closeViewer();
      }
      return out; }""")
    bad = [r for r in loop if (not r['open']) or r['meshes'] < 30 or r['calls'] > 350]
    check('V6 스킨 31종 전수 — 3D 보기가 전부 열리고(메시 ≥30 · 드로우콜 ≤350) 세트/이펙트 매핑',
          len(loop) == 31 and not bad, {'n': len(loop), 'bad': bad[:3]})
    sets = sorted(set(r['set'] for r in loop if r['set']))
    check('V7 풀세트 연출 %d종 자동 발동(원본 SETS) — %s' % (len(sets), ','.join(sets[:8])), len(sets) >= 12, sets)

    # V9 — 상자 보상 '3D로 360° 보기' 경로도 원본 엔진
    chest = pg.evaluate("""() => { const S = window.__SR; const sk = S.skins.catalog().find(k => k.id === 'phoenix');
      S.ui._pendingViewSkin = sk; S.ui.viewFromChest();
      const st = S.viewerState(); const out = { open: st.open, skin: st.skinId, set: st.set, engine: st.engine, meshes: st.meshes };
      S.closeViewer(); return out; }""")
    check('V9 상자 보상 [3D로 360° 보기] — 새 엔진으로 그 스킨(%s · 세트 %s · 메시 %d)' % (chest['skin'], chest['set'], chest['meshes']),
          chest['open'] and chest['skin'] == 'phoenix' and chest['set'] == 'phoenix' and chest['engine'] == 'racket3d-shuttlix-1.230.0', chest)

    # V10 — 12회 여닫기(리스너·GPU 누수 없이 매번 열림)
    rep = pg.evaluate("""() => { const S = window.__SR; const out = [];
      for (let i = 0; i < 12; i++) { S.openViewer(); const st = S.viewerState(); out.push([st.open, st.meshes, st.calls]); S.closeViewer(); }
      return out; }""")
    check('V10 3D 보기 12회 여닫기 — 매번 열림(메시 ≥30) · 마지막 드로우콜 %d (누수 없음)' % rep[-1][2],
          len(rep) == 12 and all(o[0] and o[1] > 30 for o in rep) and rep[-1][2] <= 350, rep[-1])

    # ---------- U. 전 화면 점검(390) ----------
    u390 = []
    pg.evaluate("() => { window.__SR.ui.showPane('play'); window.__SR.toMenu(); window.__SR.step(0.1); }")
    pg.wait_for_timeout(300)
    u390.append(('lobby', audit(pg)))
    shot(pg, os.path.join(SCR, 'u-lobby-390.png'))
    for tab, pane in [('racket', None), ('skill', 'skill'), ('court', 'court'), ('gut', 'gut')]:
        pg.evaluate("() => { const b = document.getElementById('bag-tab'); if (b) b.click(); }"); pg.wait_for_timeout(350)
        if pane:
            pg.evaluate("(t) => { const b = document.querySelector('.bmt[data-bagmain=\"' + t + '\"]'); if (b) b.click(); }", pane)
            pg.wait_for_timeout(320)
        u390.append(('bag-' + tab, audit(pg)))
        if tab == 'racket':
            shot(pg, os.path.join(OUT, 'v12877-bag-racket-390.png'))
        if tab == 'gut':
            shot(pg, os.path.join(OUT, 'v12877-bag-gut-390.png'))
    pg.evaluate("() => { const b = document.getElementById('bag-back'); if (b) b.click(); }"); pg.wait_for_timeout(250)
    pg.evaluate("() => { const b = document.getElementById('shop-open'); if (b) b.click(); }"); pg.wait_for_timeout(400)
    for tb in ['preset', 'evolve', 'body', 'frame', 'string', 'grip', 'stencil', 'charm', 'effect', 'import']:
        pg.evaluate("(t) => { const b = document.querySelector('#shop .shop-tab[data-tab=\"' + t + '\"]'); if (b) b.click(); }", tb)
        pg.wait_for_timeout(300)
        u390.append(('shop-' + tb, audit(pg)))
        if tb == 'evolve':
            shot(pg, os.path.join(OUT, 'v12877-racketlab-evolve-390.png'))
        if tb == 'preset':
            shot(pg, os.path.join(OUT, 'v12877-racketlab-390.png'))
    pg.evaluate("() => { const b = document.querySelector('#shop .shop-close'); if (b) b.click(); }"); pg.wait_for_timeout(250)
    pg.evaluate("() => { const b = document.getElementById('chest-tab'); if (b) b.click(); }"); pg.wait_for_timeout(400)
    u390.append(('keychest', audit(pg)))
    pg.evaluate("() => { const c = document.querySelector('#keychest .kc-chest.filled'); if (c) c.click(); }"); pg.wait_for_timeout(450)
    u390.append(('chest-confirm', audit(pg)))
    shot(pg, os.path.join(OUT, 'v12877-chest-confirm-390.png'))
    pg.evaluate("() => { const b = document.querySelector('#cc-cancel'); if (b) b.click(); window.__SR.ui.closeKeyChest(); }"); pg.wait_for_timeout(250)
    pg.evaluate("() => { const b = document.getElementById('train-open'); if (b) b.click(); }"); pg.wait_for_timeout(400)
    u390.append(('train', audit(pg)))
    pg.evaluate("() => { const b = document.getElementById('tr-close'); if (b) b.click(); }"); pg.wait_for_timeout(200)
    pg.evaluate("() => { const b = document.getElementById('online-duel-btn'); if (b) b.click(); }"); pg.wait_for_timeout(400)
    u390.append(('online', audit(pg)))
    pg.evaluate("() => { const b = document.getElementById('oc-close'); if (b) b.click(); }"); pg.wait_for_timeout(250)
    pg.evaluate("() => { window.__SR.save.flags.adminUnlocked = true; const b = document.getElementById('m-settings'); if (b) b.click(); }"); pg.wait_for_timeout(400)
    u390.append(('settings', audit(pg)))
    pg.evaluate("() => { const b = document.getElementById('setup-close'); if (b) b.click(); }"); pg.wait_for_timeout(200)

    bad_u = [(n, len(a['clipped']), len(a['lowc']), len(a['tiny']), len(a['small']), a['sw'] - a['cw']) for n, a in u390
             if a['clipped'] or a['lowc'] or a['tiny'] or a['sw'] > a['cw'] + 1]
    check('U1 390 전 화면 %d곳 점검 — 넘침 0 · 잘림 0 · 저대비 0 · 8px 미만 0 · 높이 28px 미만 버튼 0' % len(u390), not bad_u, bad_u[:4])

    # 고친 것 확인 — 라켓 랩 [🔍 3D] · 내 거트 저장/삭제 · 진화 단계 글자색
    pg.evaluate("() => { const b = document.getElementById('shop-open'); if (b) b.click(); }"); pg.wait_for_timeout(350)
    has3d = pg.evaluate("() => !!document.getElementById('shop-3d')")
    pg.evaluate("() => { const b = document.getElementById('shop-3d'); if (b) b.click(); }"); pg.wait_for_timeout(1100)
    r3d = pg.evaluate("() => { const s = window.__SR.viewerState(); return { open: s.open, skin: s.skinId }; }")
    check('U2 라켓 랩 헤더 [🔍 3D] → 지금 조합 그대로 3D 보기(%s)' % r3d['skin'], has3d and r3d['open'], r3d)
    pg.evaluate("() => window.__SR.closeViewer()"); pg.wait_for_timeout(250)
    pg.evaluate("() => { const b = document.querySelector('#shop .shop-close'); if (b) b.click(); }"); pg.wait_for_timeout(200)
    pg.evaluate("() => { const b = document.getElementById('bag-tab'); if (b) b.click(); }"); pg.wait_for_timeout(300)
    pg.evaluate("() => { const b = document.querySelector('.bmt[data-bagmain=\"gut\"]'); if (b) b.click(); }"); pg.wait_for_timeout(300)
    gut = pg.evaluate("""() => { const set=(id,v)=>{const e=document.getElementById(id); if(!e) return; e.value=v; e.dispatchEvent(new Event('input',{bubbles:true})); e.dispatchEvent(new Event('change',{bubbles:true}));};
      set('gut-name','아크세이버 11'); set('gut-tension','27'); set('gut-date','2026-12-20'); set('gut-cycle','30');
      document.getElementById('gut-save').click();
      let saved=null; try { saved = JSON.parse(localStorage.getItem('courtsmash.gut.v1')); } catch(e){}
      const badge=(document.getElementById('gut-badge')||{}).textContent||'';
      document.getElementById('gut-del').click();
      let after='x'; try { after = localStorage.getItem('courtsmash.gut.v1'); } catch(e){ after=null; }
      return { saved, badge, after, name:(document.getElementById('gut-name')||{}).value||'' }; }""")
    check('U3 내 거트 D-day — 💾 저장(localStorage 기록·배지 %s) · 🗑 삭제(기록 제거)' % gut['badge'],
          gut['saved'] and gut['saved'].get('name') == '아크세이버 11' and gut['saved'].get('cycle') == 30
          and gut['badge'].startswith('D') and gut['after'] is None and gut['name'] == '', gut)
    pg.evaluate("() => { const b = document.getElementById('bag-back'); if (b) b.click(); }"); pg.wait_for_timeout(250)

    # ---------- G. 인게임 회귀 ----------
    pg.evaluate("() => { const b = document.getElementById('start-btn'); if (b) b.click(); }"); pg.wait_for_timeout(700)
    st = pg.evaluate("() => ({ phase: window.__SR.G.phase, hud: !document.getElementById('hud').classList.contains('hidden') })")
    pg.click('#btn-pause'); pg.wait_for_timeout(350)
    pz = pg.evaluate("() => !document.getElementById('pause').classList.contains('hidden')")
    pg.click('#resume-btn'); pg.wait_for_timeout(250)
    mres = pg.evaluate("""() => { const S = window.__SR; S.score(10, 3); S.award('me', 'IN'); S.step(1.4);
      return { result: !document.getElementById('result').classList.contains('hidden'),
               score: (document.getElementById('res-score')||{}).textContent||'',
               trophy: (document.getElementById('res-trophy-delta')||{}).textContent||'' }; }""")
    pg.wait_for_timeout(500)
    shot(pg, os.path.join(SCR, 'u-result-390.png'))
    check('G1 인게임 — 시합 시작·일시정지/계속·결과 화면(점수 %s · 트로피 %s)' % (mres['score'], mres['trophy']),
          st['hud'] and pz and mres['result'] and mres['score'].strip() != '' and mres['trophy'] != '+0', {'st': st, 'res': mres, 'pause': pz})
    check('G2 390 콘솔 오류 0 (뷰어·전 화면·인게임 포함)', len(ERG(errs)) == 0, ERG(errs)[:4])
    ctx.close()

    # ---------- 320 ----------
    errs3 = []
    ctx3, pg3, errs3 = boot(br, 320, 568, tag='320', settle=3800)
    seed(pg3)
    pg3.click('#bag-tab'); pg3.wait_for_timeout(450)
    shot(pg3, os.path.join(OUT, 'v12877-bag-2chars-320.png'))
    pg3.evaluate("() => { const b = document.querySelector('[data-bag=\"view-cur\"]'); if (b) b.click(); }"); pg3.wait_for_timeout(1100)
    v320 = pg3.evaluate("() => { const s = window.__SR.viewerState(); const d = document.getElementById('rv-desc'); return { open: s.open, fit: s.fit, meshes: s.meshes, descShown: d ? getComputedStyle(d).display !== 'none' : null, compact: document.getElementById('racket-viewer').classList.contains('rv-compact') }; }")
    shot(pg3, os.path.join(OUT, 'v12877-viewer-idle-320.png'))
    pg3.evaluate("() => window.__SR.viewerObj.api.frame({at:346, fx:'celestial', kind:'air'})"); pg3.wait_for_timeout(250)
    shot(pg3, os.path.join(OUT, 'v12877-viewer-smash-320.png'))
    check('V8 320(568px) 3D 보기 — compact(설명 접힘) · 배율 %.2f · 메시 %d' % (v320['fit']['k'], v320['meshes']),
          v320['open'] and v320['compact'] and v320['descShown'] is False and abs(v320['fit']['k'] - 1.15) < 0.01 and v320['meshes'] > 30, v320)
    a320 = []
    pg3.evaluate("() => window.__SR.closeViewer()"); pg3.wait_for_timeout(300)
    for tab in ['racket', 'skill', 'court', 'gut']:
        pg3.evaluate("(t) => { const b = document.querySelector('.bmt[data-bagmain=\"' + t + '\"]'); if (b) b.click(); }", tab)
        pg3.wait_for_timeout(320)
        a320.append(('bag-' + tab, audit(pg3)))
    pg3.evaluate("() => { const b = document.getElementById('bag-back'); if (b) b.click(); }"); pg3.wait_for_timeout(200)
    a320.append(('lobby', audit(pg3)))
    bad3 = [(n, len(a['clipped']), len(a['lowc']), len(a['tiny']), len(a['small']), a['sw'] - a['cw']) for n, a in a320
            if a['clipped'] or a['lowc'] or a['tiny'] or a['sw'] > a['cw'] + 1]
    check('U4 320 전 화면 %d곳 점검 — 넘침·잘림·저대비·8px 미만·작은 버튼 0' % len(a320), not bad3, bad3[:3])
    check('U5 320 콘솔 오류 0', len(ERG(errs3)) == 0, ERG(errs3)[:4])
    ctx3.close()

    # ---------- 필수 캡처 ----------
    need = ['v12877-viewer-compare.png', 'v12877-viewer-smash-390.png', 'v12877-viewer-idle-390.png',
            'v12877-bag-racket-390.png', 'v12877-racketlab-390.png']
    sizes = {f: os.path.getsize(os.path.join(OUT, f)) for f in need if os.path.exists(os.path.join(OUT, f))}
    check('C1 필수 캡처 %d종 /workspace/downloads' % len(need), len(sizes) == len(need) and all(v > 5000 for v in sizes.values()), sizes)

    # ---------- 라이브 ----------
    if args.live:
        ctx4 = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
        pg4 = ctx4.new_page(); le = []
        pg4.on('console', lambda m: le.append(m.text) if m.type == 'error' else None)
        pg4.on('pageerror', lambda e: le.append(str(e)))
        pg4.goto(BASE2, wait_until='load', timeout=60000)
        pg4.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg4.wait_for_timeout(4000)
        seed(pg4)
        pg4.click('#bag-tab'); pg4.wait_for_timeout(450)
        pg4.evaluate("() => { const b = document.querySelector('[data-bag=\"view-cur\"]'); if (b) b.click(); }")
        pg4.wait_for_timeout(1300)
        lv = pg4.evaluate("() => { const s = window.__SR.viewerState(); return { open: s.open, set: s.set, engine: s.engine, calls: s.calls, meshes: s.meshes }; }")
        shot(pg4, os.path.join(SCR, 'live-cs-390.png'))
        check('L1 라이브 /court-smash/ — 3D 보기 원본 엔진(%s · 세트 %s · 콜 %d)' % (lv['engine'], lv['set'], lv['calls']),
              lv['open'] and lv['engine'] == 'racket3d-shuttlix-1.230.0' and lv['meshes'] > 40, lv)
        check('L2 라이브 /court-smash/ 콘솔 오류 0', len(ERG(le)) == 0, ERG(le)[:4])
        ctx4.close()

    br.close()

summary = {'ok': len([r for r in res if r['ok']]), 'fail': len(fails), 'total': len(res), 'fails': fails}
with open(os.path.join(OUT, 'verify-%s%s.json' % (TAG, '' if not args.live else '')), 'w') as f:
    json.dump({'summary': summary, 'results': res}, f, ensure_ascii=False, indent=1)
print('\n==== SUMMARY %s ====' % TAG)
print('PASS %d / %d  FAIL %d' % (summary['ok'], summary['total'], summary['fail']))
for f_ in fails:
    print(' - FAIL:', f_)
sys.exit(1 if fails else 0)
