# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.74 검증 — 트로피 매칭 수정 + 시원한 로비 리뉴얼(3단 구조·컴팩트 칩)
 + AI 상대 시우/하린 라이벌 VRM(크림슨 틴트) + Galaxy A25 초반 렉 최적화(픽셀비 1.75·프리웜업·VRM 텍스처 분산)
 + 새 코트 아레나 2종(선셋 루프탑 · 스프링 블로섬, 3 → 5종)

  A. 정적 — 버전 1.28.74 · 트로피 매칭 마커 · 로비 칩 마크업/CSS · 라이벌 VRM 마커 · 픽셀비 1.75/웜업/텍스처 분산 · 코트 5종
  T. 트로피 매칭 — save.trophy=500 → 상대 트로피 440~560(5단위) · 경기 중 고정 · 매판 변화 · 도전/승급 태그는 기존 기준값 유지 · 캡처
  L. 로비(390/320) — 넓게 빈 중앙 띠에 주인공 프레이밍 · 좌/우 컴팩트 칩 4개 · 탭하면 기존 시트 오픈 · 글씨 감사 · 캡처
  R. 라이벌 VRM — 기본 m VRM 요청 0건 · 시우→하린/하린→시우 크림슨 틴트 · 실패 시 절차형 폴백 · 캡처
  P. 성능 — DPR 3 기기에서 픽셀비 상한 1.75 · 스플래시 닫히기 전 compile+프라임 · VRM 텍스처 목록 분산 업로드
  C. 새 코트 2종 — 선셋 루프탑(2048 하늘·스카이라인·석양 sheen·스트링 라이트) · 스프링 블로섬(벚꽃·꽃잎 파티클) · 네트 출렁 · 드로우콜 ≤ 350 · 캡처
  B. 가방 코트·의상 탭 코트 카드 5종 (390/320) · 오버플로/잘림 0
  Q. 390/320 감사 · 콘솔 오류 0 · 전/후 비교 시트 · 필수 캡처 6종
  K. 라이브(--live) — ?nocache=12874 · /court-smash/ · 라이브 브라우저 동작

  python3 test/verify-v12874.py            # 로컬
  python3 test/verify-v12874.py --live     # 라이브
"""
import argparse
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P

ROOT = P.ROOT
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch74'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
args = AP.parse_args()

PORT = 9416
VER = '1.28.74'
TAG = 'v12874-live' if args.live else 'v12874'
LIVE_MAIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
LIVE_CS = 'https://csw42060713-byte.github.io/court-smash/'
if args.live:
    ORIGIN = LIVE_MAIN
    BASE = ORIGIN + '?nocache=12874&test=1'
    BASE2 = LIVE_CS + '?nocache=12874&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12874' % PORT
    BASE2 = 'http://127.0.0.1:%d/court-smash/?nocache=12874&test=1' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True)[:640] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path, origin=None):
    org = origin or ORIGIN
    sep = '?' if '?' not in path else '&'
    url = org + path + (sep + ('nocache=12874' if args.live else 'nc=12874') if ('nc=' not in path and 'nocache=' not in path) else '')
    r = urllib.request.urlopen(url, timeout=30)
    return r.status, r.read()


def gett(path, origin=None):
    st, b = get(path, origin)
    return st, b.decode('utf-8', 'replace')


def err_filter(errs):
    return [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e]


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
  const clipped=[], lowc=[], tiny=[];
  let textEls=0;
  const ovs=[...document.querySelectorAll('.overlay')].filter(o=>!o.classList.contains('hidden') && getComputedStyle(o).display!=='none');
  const scope = ovs.length ? ovs[ovs.length-1] : document.body;
  for(const e of scope.querySelectorAll('*')){
    const cs=getComputedStyle(e); if(cs.display==='none'||cs.visibility==='hidden'||parseFloat(cs.opacity)<0.05) continue;
    const r=e.getBoundingClientRect(); if(r.width<1||r.height<1) continue; if(r.bottom<-2||r.top>vh+2) continue;
    if(e.childElementCount) continue;
    const txt=(e.textContent||'').replace(/\s+/g,' ').trim(); if(!txt) continue;
    textEls++;
    const ovx=cs.overflowX, ovy=cs.overflowY;
    let kind='';
    if(e.scrollWidth > e.clientWidth + 2 && ovx!=='auto' && ovx!=='scroll' && e.clientWidth>0 && cs.textOverflow!=='ellipsis' && cs.transform==='none') kind+='clipX+';
    if(e.scrollHeight > e.clientHeight + 2 && ovy!=='auto' && ovy!=='scroll' && cs.whiteSpace!=='nowrap' && e.clientHeight>0 && cs.webkitLineClamp==='none') kind+='clipY+';
    if(r.right > vw + 1 || r.left < -1) kind+='offscreenX+';
    if(kind) clipped.push({kind:kind.replace(/\+$/,''), t:txt.slice(0,36), cls:(e.className||'').toString().slice(0,40), sw:e.scrollWidth, cw:e.clientWidth, sh:e.scrollHeight, ch:e.clientHeight});
    const fs=parseFloat(cs.fontSize);
    if(fs < 8 && /[가-힣A-Za-z0-9]/.test(txt) && r.width>0) tiny.push({t:txt.slice(0,24), cls:(e.className||'').toString().slice(0,36), fs:+fs.toFixed(1)});
    const bg=bgOf(e);
    if(bg.solid && bg.c && !e.closest('.rv-overlay')){ const fg=parse(cs.color); if(fg){ const cr=ratio(fg,bg.c); const bold=parseInt(cs.fontWeight)>=700; const large=fs>=18.66||(fs>=14&&bold); const need=large?3:4.5; if(cr<need) lowc.push({t:txt.slice(0,28), cls:(e.className||'').toString().slice(0,36), cr:+cr.toFixed(2), need, fs}); } }
  }
  return { sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth, textEls, clipped:clipped.slice(0,20), lowc:lowc.slice(0,20), tiny:tiny.slice(0,20) };
}"""

VRM_RE = ('vrm-avatar.js', 'GLTFLoader.js', 'BufferGeometryUtils.js', '.vrm')


def vrm_reqs(reqs):
    return [u for u in reqs if any(k in u for k in VRM_RE)]


def new_page(br, url, w=390, h=844, errs=None, vrm_track=None, route_abort=None, dsf=None):
    kw = dict(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
    if dsf:
        kw['device_scale_factor'] = dsf
    ctx = br.new_context(**kw)
    def _route(rt):
        u = rt.request.url
        if any(x in u for x in P.EXT):
            return rt.abort()
        if route_abort and any(k in u for k in route_abort):
            return rt.abort()
        return rt.continue_()
    ctx.route('**/*', _route)
    pg = ctx.new_page()
    if errs is not None:
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
    if vrm_track is not None:
        pg.on('request', lambda r: vrm_track.append(r.url) if any(k in r.url for k in VRM_RE) else None)
    pg.goto(url, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=15000)
    except Exception:
        pass
    pg.wait_for_timeout(350)
    return ctx, pg


# ================= A. 정적 =================
if not args.live:
    FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'css/style.css', 'js/court.js', 'js/main.js', 'js/ui.js',
             'js/athlete.js', 'js/physics.js', 'js/vrm-avatar.js', 'js/store.js', 'js/config.js']
    texts = {}
    for f in FILES:
        st, t = gett(f)
        texts[f] = t
    html, sw, pkg, css, prv = texts['index.html'], texts['sw.js'], texts['package.json'], texts['css/style.css'], texts['privacy.html']
    courtj, mn, uij, ath, physj, vrmj, stc, cfg = texts['js/court.js'], texts['js/main.js'], texts['js/ui.js'], texts['js/athlete.js'], texts['js/physics.js'], texts['js/vrm-avatar.js'], texts['js/store.js'], texts['js/config.js']

    check('A1 버전 v%s 통일 — index ?v=/footer · sw.js VERSION · package.json · js import 쿼리 · privacy · 1.28.73 잔존 0' % VER,
          ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html and ('v' + VER) in html
          and ("VERSION = '%s'" % VER) in sw and ('"version": "%s"' % VER) in pkg and ('v' + VER) in prv
          and ('1.28.73' not in (html + sw + uij + mn + stc + cfg + ath + courtj + vrmj + physj)),
          {'sw': ("VERSION = '%s'" % VER) in sw, 'pkg': ('"version": "%s"' % VER) in pkg})

    check('A2 트로피 매칭 수정 마커 — matchOpponentTrophy(±60 · h%25 · 5단위 · h>>>=0) · G.matchNo 매판 +1 · 도전/승급 태그 기준값 유지 · rookie:120 고정 버그 제거',
          'function matchOpponentTrophy' in mn and 'return matchOpponentTrophy();' in mn
          and 'my - 60 + (h % 25) * 5' in mn and 'h >>>= 0' in mn and 'G.matchNo = (G.matchNo || 0) + 1' in mn
          and "['체전급', 1450]" in mn and "['C조', 420]" in mn
          and "({ rookie: 120, mid: 420, pro: 850, elite: 1450 })[dk]" not in mn,
          {'noRookieBug': "({ rookie: 120" not in mn})

    check('A3 로비 리뉴얼 마크업/CSS — .lobby-head(엠블렘+트로피) · .lobby-chips(좌/우) · 4개 lc-chip(전술·출석·튜토리얼·연승) · 배지/점(.lc-badge/.lc-dot) · 기존 시트 오픈 함수 유지',
          all(k in html for k in ('lobby-head', 'lobby-chips', 'id="tactic-strip" class="lc-chip lc-tactic"', 'id="attend-strip" class="lc-chip lc-attend"',
                                  'id="tutorial-banner" class="lc-chip lc-tut hidden"', 'id="streak-badge" class="lc-chip lc-streak"'))
          and all(k in css for k in ('.lobby-head', '.lobby-chips', '.lc-chip', '.lc-badge', '.lc-dot', '.lc-bar', '.lc-ico', '.lc-lbl'))
          and all(k in uij for k in ('class="lc-ico"', 'class="lc-badge"', 'class="lc-dot"', 'class="lc-bar"', 'openTacticSheet()', 'openKeyInfo()'))
          and ('class="tactic-strip" id="tactic-strip"' not in html) and ('<div class="ts-chips">' not in uij),
          {'html': 'lobby-chips' in html, 'css': '.lc-chip' in css, 'ui': 'lc-badge' in uij})

    check('A4 라이벌 VRM 마커 — RIVAL_TINT(#d93b44 크림슨·다크 차콜) · recolorTex(휘도→색 램프) · rivalAvatarIdFor(시우↔하린) · syncRivalVrm/loadRivalVrm · rival:true · 절차형 폴백',
          'RIVAL_TINT' in vrmj and "'#d93b44'" in vrmj and "'#1f2229'" in vrmj and 'recolorTex' in vrmj and 'isRival' in vrmj and 'rival: rivalRole' in vrmj
          and all(k in mn for k in ('function rivalAvatarIdFor', 'function syncRivalVrm', 'function loadRivalVrm', 'function detachRivalVrm', 'rival: true', 'syncRivalVrm();'))
          and "rivalVrmStatus = 'error'" in mn and 'opponent.athlete.body.visible = true' in mn,
          {'vrm': 'RIVAL_TINT' in vrmj, 'main': 'function loadRivalVrm' in mn})

    check('A5 Galaxy A25 최적화 마커 — 모바일 픽셀비 상한 1.75(DPR_MOBILE_CAP · dprCap · setPixelRatio(dprCap())) · 스플래시 전 compile+프라임(compileBeforeSplash) · VRM 텍스처 분산(renderer.initTexture · rAF · 540000 예산)',
          'DPR_MOBILE_CAP = 1.75' in mn and 'Math.min(window.devicePixelRatio || 1, DPR_MOBILE_CAP)' in mn and 'renderer.setPixelRatio(dprCap());' in mn
          and 'compileBeforeSplash' in mn and "if (!TESTMODE) warmShaders();" in mn and 'renderer.compile(scene, camera)' in mn
          and 'renderer.initTexture(t)' in mn and 'requestAnimationFrame(step)' in mn and '540000' in mn and 'function warmVrmGpu' in mn,
          {'dpr': 'DPR_MOBILE_CAP = 1.75' in mn})

    check('A6 새 코트 아레나 2종 마커 — config COURT_SKINS 5종(선셋 루프탑 🌇 · 스프링 블로섬 🌸 · cost 10) · court.js 빌더/페인터/지연 생성/조명/SKY/네트/꽃잎/석양 sheen/스트링 라이트 · warmSkins 4종',
          all(k in cfg for k in ("id: 'sunset'", "id: 'blossom'", "name: '선셋 루프탑'", "name: '스프링 블로섬'", "icon: '🌇'", "icon: '🌸'"))
          and all(k in courtj for k in ('function buildSunsetCourt', 'function buildBlossomCourt', 'function paintSunsetSky', 'function paintSunsetScape',
                                        'function paintBlossomSky', 'function paintBlossomScape', 'function ensureSunset', 'function ensureBlossom',
                                        'sunset-sheen', 'blossom-sheen', 'sunset-bulbs', 'sunset-rails', 'blossom-petals', 'lightSunset', 'lightBlossom',
                                        'function lightBlossom', 'ensureSunset(); ensureBlossom();'))
          and '2048, 1024, paintSunsetSky' in courtj and '2048, 1024, paintBlossomSky' in courtj
          and "sunset: { bg: 0xff9a56" in courtj and "blossom: { bg: 0xbfe3ff" in courtj
          and '종 · 열쇠 10개로 영구 해금' in uij,
          {'cfg': "id: 'sunset'" in cfg, 'court': 'function buildBlossomCourt' in courtj})

    check('A7 기존 보존(v1.28.73) — 네트 출렁·접지 그림자·sheen·상자 손맛(_chestLoot) · 타격 카메라/착지 임팩트 · VRM Toon·지연 로딩 · 실존 선수 이름 0',
          'function makeNetWaver' in courtj and 'contact-shadows' in courtj and 'sheenTexShared' in courtj
          and 'G.camJit' in mn and 'G.landImpact' in mn and 'G.crowdWaveAt' in mn
          and "import('./vrm-avatar.js?v=' + APP_VER)" in mn and 'MeshToonMaterial' in vrmj and 'VRMC_vrm' in vrmj
          and 'co-loot' in html and '_chestLoot' in uij
          and "from '@pixiv/three-vrm'" not in vrmj
          and not any(nm in (cfg + stc + uij + mn + ath + vrmj + courtj) for nm in ['김원호', '안세영', '서승재']),
          None)
    check('A8 sw.js 프리캐시 — VRM/로더 없음(첫 설치 보호) · 키아트/아이콘 포함', all(k not in sw for k in ('vrm-avatar', 'assets/vrm', 'GLTFLoader')) and 'keyart-splash.jpg' in sw and 'icon-maskable-512.png' in sw, None)

    try:
        CS = os.path.join(os.path.dirname(ROOT), 'court-smash')
        sw2 = open(os.path.join(CS, 'sw.js'), encoding='utf-8').read()
        h2 = open(os.path.join(CS, 'index.html'), encoding='utf-8').read()
        app2 = open(os.path.join(CS, 'js', 'app.min.js'), encoding='utf-8').read()
        css2 = open(os.path.join(CS, 'css', 'style.min.css'), encoding='utf-8').read()
        v2 = open(os.path.join(CS, 'js', 'vrm-avatar.js'), encoding='utf-8').read()
        ic_eq = all(open(os.path.join(CS, 'icons', f), 'rb').read() == open(os.path.join(ROOT, 'icons', f), 'rb').read() for f in ('icon-512.png', 'icon-192.png', 'apple-touch-icon.png', 'icon-maskable-512.png'))
        sp_eq = open(os.path.join(CS, 'assets', 'keyart-splash.jpg'), 'rb').read() == open(os.path.join(ROOT, 'assets', 'keyart-splash.jpg'), 'rb').read()
        ex = {f: os.path.exists(os.path.join(CS, f)) for f in ('js/vrm-avatar.js', 'vendor/GLTFLoader.js', 'assets/vrm/siwoo.vrm', 'assets/vrm/harin.vrm', 'assets/chests/chest-epic.png')}
        check('A9 독립 앱 court-smash 1.28.74 동기화 — sw VERSION · index · app.min.js(선셋·블로섬 빌더·로비 라이벌·±60) · style.min.css(.lc-chip) · vrm-avatar RIVAL_TINT · 아이콘/키아트 바이트 동일',
              ("VERSION = '%s'" % VER) in sw2 and ('v' + VER) in h2 and 'app.min.js' in h2 and 'style.min.css' in h2
              and 'sunset-backdrop' in app2 and 'blossom-petals' in app2 and 'sunset-sheen' in app2 and 'blossom-sheen' in app2
              and 'rival' in app2 and 'function' in app2
              and '.lc-chip' in css2 and '.lobby-chips' in css2
              and 'RIVAL_TINT' in v2 and '#d93b44' in v2
              and ic_eq and sp_eq and all(ex.values()), {'ic_eq': ic_eq, 'sp_eq': sp_eq, 'ex': ex})
    except Exception as ex:
        check('A9 독립 앱 court-smash 동기화', False, str(ex)[:160])

# ================= 라이브 전용: 정적 =================
if args.live:
    st, body = get('sw.js'); swL = body.decode('utf-8', 'replace')
    st, body = get('index.html'); hL = body.decode('utf-8', 'replace')
    st, body = get('js/court.js'); cL = body.decode('utf-8', 'replace')
    st, body = get('js/vrm-avatar.js'); vL = body.decode('utf-8', 'replace')
    st, body = get('js/main.js'); mL = body.decode('utf-8', 'replace')
    check('K1 라이브 메인 정적 — v%s footer/sw · index 로비 칩(lobby-chips·lc-chip) · court.js 선셋/블로섬 빌더 · vrm-avatar RIVAL_TINT · main ±60/1.75' % VER,
          ('v' + VER) in hL and ("VERSION = '%s'" % VER) in swL and 'lobby-chips' in hL and 'lc-chip' in hL
          and 'function buildSunsetCourt' in cL and 'function buildBlossomCourt' in cL and 'sunset-bulbs' in cL
          and 'RIVAL_TINT' in vL and '#d93b44' in vL and 'function matchOpponentTrophy' in mL and 'DPR_MOBILE_CAP = 1.75' in mL,
          {'h': 'lobby-chips' in hL, 'court': 'buildSunsetCourt' in cL, 'vrm': 'RIVAL_TINT' in vL})
    try:
        st, body = get('index.html', LIVE_CS); h2 = body.decode('utf-8', 'replace')
        st, body = get('sw.js', LIVE_CS); sw2 = body.decode('utf-8', 'replace')
        st, body = get('js/app.min.js', LIVE_CS); app2 = body.decode('utf-8', 'replace')
        st, body = get('css/style.min.css', LIVE_CS); css2 = body.decode('utf-8', 'replace')
        st, body = get('js/vrm-avatar.js', LIVE_CS); v2 = body.decode('utf-8', 'replace')
        check('K2 라이브 독립 앱 /court-smash/ 정적 — v%s · app.min.js(선셋·블로섬) · style.min.css(.lc-chip) · vrm-avatar RIVAL_TINT · sw' % VER,
              ('v' + VER) in h2 and ("VERSION = '%s'" % VER) in sw2 and 'sunset-backdrop' in app2 and 'blossom-petals' in app2 and '.lc-chip' in css2 and 'RIVAL_TINT' in v2,
              {'h': ('v' + VER) in h2, 'app': 'sunset-backdrop' in app2})
    except Exception as ex:
        check('K2 라이브 독립 앱 정적', False, str(ex)[:120])

# ================= 로컬/라이브 공통: 브라우저 =================
with sync_playwright() as p:
    br = P.launch(p)

    # ---------- 메인 390 ----------
    errs = []
    reqs = []
    ctx, pg = new_page(br, BASE, 390, 844, errs=errs, vrm_track=reqs)

    # ---------- T. 트로피 매칭 ----------
    t = pg.evaluate(r"""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.setTrophy(500); S.start({view:'3p'}); S.step(0.4); S.ui.hint('');
      const opp1 = S.ui.game.opponentTrophy(); S.step(0.3); const opp2 = S.ui.game.opponentTrophy();
      const dom = (document.getElementById('vs-ai-trophy') || {}).textContent; const my = (document.getElementById('vs-my-trophy') || {}).textContent;
      return { opp1, opp2, dom, my, no: S.G.matchNo, trophy: S.save.trophy, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    pg.wait_for_timeout(80)
    shot(pg, os.path.join(OUT, 'v12874-trophy-match-390.png'))
    check('T1 트로피 500 일반 랭크전 — 상대 트로피 %s(내 %s) · 440~560 범위·5단위 · 경기 중 고정(%s→%s) · VS 점수판 표시 "%s" vs "%s"' % (
        t['opp1'], t['my'], t['opp1'], t['opp2'], t['my'], t['dom']),
          440 <= t['opp1'] <= 560 and t['opp1'] % 5 == 0 and t['opp1'] == t['opp2'] and t['dom'] == str(t['opp1']) and t['my'] == '500'
          and t['trophy'] == 500 and t['sw'] <= t['cw'], t)

    tv = pg.evaluate(r"""() => { const S=window.__SR; const vals = [];
      for (let i = 0; i < 8; i++) { S.toMenu(); S.step(0.05); S.start({view:'3p'}); S.step(0.1); vals.push(S.ui.game.opponentTrophy()); }
      /* 도전/승급 태그 상대는 기존 기준값 유지 */
      S.toMenu(); S.step(0.05); S.rival({ id: 't-ch', name: 'C조 도전 상대', tag: 'C조 · 도전', style: 'defender', diff: 'mid' }); S.step(0.1);
      const tagC = S.ui.game.opponentTrophy();
      S.toMenu(); S.step(0.05); S.rival({ id: 't-pm', name: 'B~A조 승급 도전', tag: 'B~A조 · 승급 도전전', style: 'allround', diff: 'pro' }); S.step(0.1);
      const tagB = S.ui.game.opponentTrophy();
      /* 다른 트로피에서도 ±60 유지 */
      S.toMenu(); S.step(0.05); S.setTrophy(1200); S.start({view:'3p'}); S.step(0.1); const v1200 = S.ui.game.opponentTrophy();
      S.toMenu(); S.step(0.05); S.setTrophy(0); S.start({view:'3p'}); S.step(0.1); const v0 = S.ui.game.opponentTrophy();
      return { vals, tagC, tagB, v1200, v0 }; }""")
    allr = all(440 <= v <= 560 and v % 5 == 0 for v in tv['vals'])
    check('T2 매판 변형·태그 기준값 — 트로피 500 × 8판 %s (모두 440~560·5단위 %s · 서로 다른 값 %d종) · C조 도전=%s(420) · B~A조 승급=%s(850) · 1200→%s(1140~1260) · 0→%s(0~60)' % (
        tv['vals'], allr, len(set(tv['vals'])), tv['tagC'], tv['tagB'], tv['v1200'], tv['v0']),
          allr and len(set(tv['vals'])) >= 3 and tv['tagC'] == 420 and tv['tagB'] == 850
          and 1140 <= tv['v1200'] <= 1260 and 0 <= tv['v0'] <= 60, tv)

    # ---------- L. 로비 리뉴얼 (390) ----------
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.05); S.ui.refreshMenu(); }")
    pg.wait_for_timeout(60)
    lp = pg.evaluate(r"""() => { const S=window.__SR; for (let i = 0; i < 20; i++) S.step(1 / 30);
      const R=(sel)=>{ const e=document.querySelector(sel); if(!e) return null; const b=e.getBoundingClientRect(); return {x:Math.round(b.x),y:Math.round(b.y),w:Math.round(b.width),h:Math.round(b.height),r:Math.round(b.right),b:Math.round(b.bottom)}; };
      const pr = S.menuProj(); const lc = S.G.lobbyCam;
      const chips = [...document.querySelectorAll('#lobby-chips .lc-chip')].map((e) => ({ id: e.id, hidden: e.classList.contains('hidden'), r: e.getBoundingClientRect() }));
      return { head: R('.lobby-head'), cen: R('.menu-center'), body: R('.m-body'), tac: R('#tactic-strip'), att: R('#attend-strip'), tut: R('#tutorial-banner'), stk: R('#streak-badge'),
        cam: lc, headY: +pr.headTop.y.toFixed(1), footY: +pr.foot.y.toFixed(1), racketY: +pr.racket.y.toFixed(1), span: lc.span, band: lc.band, pxPerM: lc.pxPerM,
        chips: chips.length, visChips: chips.filter((c) => !c.hidden).length,
        tacTxt: document.getElementById('tactic-strip').innerText.replace(/\s+/g, ' ').trim(),
        attTxt: document.getElementById('attend-strip').innerText.replace(/\s+/g, ' ').trim(),
        stkTxt: document.getElementById('streak-badge').innerText.replace(/\s+/g, ' ').trim(),
        sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    shot(pg, os.path.join(OUT, 'v12874-lobby-clean-390.png'))
    bandH = lp['body']['y'] - lp['head']['b']
    check('L1 로비 390 3단 구조 — 머리(엠블렘+트로피) %d..%d · 넓게 빈 중앙 %dpx(≥330) · 하단 패널 %d~ · 주인공 전신 span=%s (머리 y%.0f · 발 y%.0f, 띠 %d..%d) · 상대 숨김 %s' % (
        lp['head']['y'], lp['head']['b'], bandH, lp['body']['y'], lp['span'], lp['headY'], lp['footY'], lp['band']['top'], lp['band']['bottom'], not lp['cam']['oppVisible']),
          lp['head']['b'] < lp['cen']['y'] + 2 and bandH >= 330 and lp['cam']['heroVisible'] and (not lp['cam']['oppVisible'])
          and lp['span'] == 'full' and lp['band']['top'] - 10 <= lp['headY'] <= lp['band']['top'] + 70
          and lp['band']['bottom'] - 40 <= lp['footY'] <= lp['band']['bottom'] + 14 and lp['sw'] <= lp['cw'], lp)

    check('L2 로비 컴팩트 아이콘 칩 4개(390) — 좌: 전술 "%s" · 출석 "%s" / 우: 튜토리얼 · 연승 "%s" · 가장자리(x %d, right %d) · 중앙(가운데) 비움 · 넘침 %d/%d' % (
        lp['tacTxt'], lp['attTxt'], lp['stkTxt'], lp['tac']['x'], lp['stk']['r'], lp['sw'], lp['cw']),
          lp['chips'] == 4 and lp['visChips'] == 4 and '전술 0/3' in lp['tacTxt'] and '출석' in lp['attTxt'] and '연승 0' in lp['stkTxt']
          and lp['tac']['x'] <= 24 and lp['att']['x'] <= 24 and lp['stk']['r'] >= 366 and lp['tut']['r'] >= 366
          and lp['tac']['w'] <= 64 and lp['att']['y'] >= lp['cen']['y'] and lp['att']['b'] <= lp['cen']['b']
          and lp['stk']['b'] <= lp['cen']['b'] and lp['sw'] <= lp['cw'], lp)

    taps = pg.evaluate(r"""() => { const S=window.__SR; const out = {};
      document.getElementById('tactic-strip').click();
      out.tac = !document.getElementById('tactic-sheet').classList.contains('hidden');
      out.tacTitle = (document.getElementById('ts-title') || {}).textContent;
      S.ui.closeTacticSheet(); out.tacClosed = document.getElementById('tactic-sheet').classList.contains('hidden');
      document.getElementById('attend-strip').click();
      out.att = !document.getElementById('key-info').classList.contains('hidden');
      S.ui.closeKeyInfo();
      document.getElementById('streak-badge').click();
      out.str = !document.getElementById('key-info').classList.contains('hidden');
      S.ui.closeKeyInfo();
      return out; }""")
    check('L3 칩 탭 → 기존 시트 100%% 오픈 — 전술 도전(%s · "%s") → 닫힘(%s) · 출석(%s) · 연승(%s)' % (
        taps['tac'], taps['tacTitle'], taps['tacClosed'], taps['att'], taps['str']),
          taps['tac'] and taps['tacClosed'] and taps['att'] and taps['str'] and ('도전' in (taps['tacTitle'] or '')), taps)

    tut = pg.evaluate(r"""() => { const S=window.__SR; document.getElementById('tutorial-banner').click();
      const started = !!S.G.tutorial; const ph = S.G.phase; const step = S.G.tutorial && S.G.tutorial.step;
      S.tutorialSkip();
      return { started, ph, step, backMenu: S.G.phase === 'menu', tutNull: !S.G.tutorial }; }""")
    check('L4 튜토리얼 칩 탭 → 실전 튜토리얼 시작(step %s · phase %s) → 건너뛰기 → 메뉴 복귀 %s' % (tut['step'], tut['ph'], tut['backMenu']),
          tut['started'] and tut['backMenu'] and tut['tutNull'], tut)

    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.ui.refreshMenu(); }")
    pg.wait_for_timeout(80)
    aud = pg.evaluate(AUDIT_JS)
    check('Q1 로비 390 글씨 감사 — 넘침 %d/%d · 잘림 %d · 저대비 %d · 8px 미만 %d' % (aud['sw'], aud['cw'], len(aud['clipped']), len(aud['lowc']), len(aud['tiny'])),
          aud['sw'] <= aud['cw'] and len(aud['clipped']) == 0 and len(aud['lowc']) == 0 and len(aud['tiny']) == 0, (aud['clipped'][:2] + aud['lowc'][:2] + aud['tiny'][:2]))

    # ---------- R. 라이벌 VRM ----------
    r0 = pg.evaluate(r"""() => { const S=window.__SR; S.setTrophy(0); S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.4); S.ui.hint('');
      const v = S.vrmState(); return { av: S.avatar(), status: v.status, rival: v.rival, calls: S.info().calls }; }""")
    check('R1 기본 남자(m) — VRM 상태 %s · 라이벌 요청 want=%s status=%s · VRM/로더 요청 %d건(0 유지) · 드로우콜 %d(≤350)' % (
        r0['status'], r0['rival']['want'], r0['rival']['status'], len(vrm_reqs(reqs)), r0['calls']),
          r0['av'] == 'm' and r0['status'] == 'idle' and r0['rival']['want'] is None and r0['rival']['status'] == 'idle'
          and len(vrm_reqs(reqs)) == 0 and r0['calls'] <= 350, r0)

    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); }")
    pg.evaluate("async () => { const S=window.__SR; await S.setAvatar('siwoo', {toast:false}); S.step(0.1); S.start({view:'3p'}); S.step(0.15); S.ui.hint(''); }")
    try:
        pg.wait_for_function("() => { const v = window.__SR.vrmState(); return v.status === 'ready' && (v.rival.status === 'ready' || v.rival.status === 'error'); }", timeout=45000)
    except Exception as ex:
        print('rival wait', ex)
    rv = pg.evaluate(r"""() => { const S=window.__SR; S.step(0.3); const v = S.vrmState(); const c = v.rival.ctl;
      const roles = (c && c.mats && c.mats.rival && c.mats.rival.roles) || [];
      const tones = (c && c.mats && c.mats.skinTonals) || [];
      const tops = tones.find((t) => t.rival === 'tops'); const bots = tones.find((t) => t.rival === 'bottoms');
      return { av: S.avatar(), status: v.status, warm: v.warm, rival: { want: v.rival.want, id: v.rival.id, status: v.rival.status, attached: v.rival.attached, bodyVisible: v.rival.bodyVisible, error: v.rival.error },
        ctl: c && { id: c.id, rival: c.rival, attached: c.attached, scale: c.scale, matsRival: c.mats.rival, tops, bots },
        calls: S.info().calls, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    rr = rv['rival']
    rrival = (rv['ctl'] or {}).get('matsRival') or {}
    check('R2 시우 선택 → AI 하린 라이벌 VRM — rival %s %s(attached %s · 절차형 몸 숨김 %s) · 크림슨 상의 %s · 다크 차콜 하의 %s · 재채색 역할 %d개 · 드로우콜 %d(≤350) · VRM 요청 %d건' % (
        rr['id'], rr['status'], rr['attached'], not rr['bodyVisible'], rrival.get('tops'), rrival.get('dark'), len(rrival.get('roles') or []), rv['calls'], len(vrm_reqs(reqs))),
          rv['av'] == 'siwoo' and rv['status'] == 'ready' and rr['id'] == 'harin' and rr['status'] == 'ready' and rr['attached'] and not rr['bodyVisible']
          and rrival.get('on') is True and rrival.get('tops') == '#d93b44' and rrival.get('dark') == '#1f2229'
          and (rv['ctl'] or {}).get('rival') is True
          and len(rrival.get('roles') or []) >= 3 and all(x.get('recolored') for x in (rrival.get('roles') or []))
          and rv['calls'] <= 350 and rv['sw'] <= rv['cw'], rv)

    # 라이벌 클로즈업 캡처 + 크림슨 픽셀 실측
    pg.evaluate(r"""() => { const S=window.__SR; const o = S.opp(); S.step(0.2);
      S.orbit(Math.PI, 2.2, 1.22, 1.02, 40, o.x, o.z); for (let i = 0; i < 36; i++) S.step(1 / 60); S.render(); }""")
    pg.wait_for_timeout(120)
    shot(pg, os.path.join(OUT, 'v12874-rival-vrm-390.png'))
    try:
        from PIL import Image
        im = Image.open(os.path.join(OUT, 'v12874-rival-vrm-390.png')).convert('RGB')
        px = [im.getpixel((x, y)) for x in range(0, 390, 2) for y in range(180, 640, 2)]
        crimson = [p for p in px if p[0] > 140 and (p[0] - p[1]) > 70 and (p[0] - p[2]) > 60]
        dark = [p for p in px if max(p) < 70]
        check('R3 라이벌 클로즈업 캡처 — 크림슨 픽셀 %d개(표본 %d) · 짙은 차콜 픽셀 %d개 · 평균 크림슨 RGB %s' % (
            len(crimson), len(px), len(dark), [round(sum(p[i] for p in crimson) / max(1, len(crimson))) for i in range(3)]),
              len(crimson) >= 250 and len(dark) >= 200, {'crimson': len(crimson), 'dark': len(dark)})
    except Exception as ex:
        check('R3 라이벌 클로즈업 캡처', False, str(ex)[:140])
    pg.evaluate("() => { const S=window.__SR; S.orbit(null); S.toMenu(); S.step(0.1); }")

    # 하린 선택 → AI 시우 라이벌
    pg.evaluate("async () => { const S=window.__SR; S.toMenu(); S.step(0.1); await S.setAvatar('harin', {toast:false}); S.step(0.1); S.start({view:'3p'}); S.step(0.15); S.ui.hint(''); }")
    try:
        pg.wait_for_function("() => { const v = window.__SR.vrmState(); return v.status === 'ready' && (v.rival.status === 'ready' || v.rival.status === 'error'); }", timeout=45000)
    except Exception as ex:
        print('rival wait2', ex)
    rh = pg.evaluate("() => { const S=window.__SR; S.step(0.25); const v=S.vrmState(); return { av:S.avatar(), status:v.status, rid:v.rival.id, rstat:v.rival.status, att:v.rival.attached, tops: v.rival.ctl && v.rival.ctl.mats.rival && v.rival.ctl.mats.rival.tops, calls:S.info().calls }; }")
    check('R4 하린 선택 → AI 시우 라이벌 — rival %s(%s · attached %s) · 크림슨 %s · 드로우콜 %d(≤350)' % (
        rh['rid'], rh['rstat'], rh['att'], rh['tops'], rh['calls']),
          rh['av'] == 'harin' and rh['status'] == 'ready' and rh['rid'] == 'siwoo' and rh['rstat'] == 'ready' and rh['att'] and rh['tops'] == '#d93b44' and rh['calls'] <= 350, rh)

    # 기본 m 으로 되돌리면 라이벌 VRM 해제
    rb = pg.evaluate("async () => { const S=window.__SR; S.toMenu(); S.step(0.1); await S.setAvatar('m', {toast:false}); S.step(0.1); S.start({view:'3p'}); S.step(0.2); const v=S.vrmState(); return { av:S.avatar(), status:v.status, rid:v.rival.id, rstat:v.rival.status, bodyVis:v.rival.bodyVisible, attached:v.rival.attached }; }")
    check('R5 기본 남자로 복귀 — 내 VRM 해제(%s) · 라이벌 해제(id %s status %s attached %s) · 절차형 AI 몸 표시 %s' % (
        rb['status'], rb['rid'], rb['rstat'], rb['attached'], rb['bodyVis']),
          rb['av'] == 'm' and rb['status'] == 'idle' and rb['rid'] is None and rb['rstat'] == 'idle' and (not rb['attached']) and rb['bodyVis'], rb)

    check('Q2 메인 390 콘솔 오류 0', len(err_filter(errs)) == 0, err_filter(errs)[:5])

    # ---------- C. 새 코트 아레나 2종 ----------
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.save.keys = 60; S.ui.refreshMenu(); }")
    su = pg.evaluate(r"""() => { const S=window.__SR; const before = S.courtSkin().state.map((c) => c.id + ':' + c.cost).join(',');
      const u = S.unlockCourt('sunset'); S.ui.refreshMenu();
      S.start({view:'3p'}); S.step(0.6); S.ui.hint('');
      const lk = S.arena.skinLook(); const ns = S.arena.netState();
      return { before, u: { ok: u.ok, already: u.already, skin: u.skin, saved: u.saved, keys: u.keys }, skin: S.courtSkin().skin, lk, calls: S.info().calls,
        sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, net: ns.skin }; }""")
    pg.wait_for_timeout(120)
    shot(pg, os.path.join(OUT, 'v12874-sunset-390.png'))
    sl = su['lk'] or {}
    check('C1 선셋 루프탑 해금·적용 — 🔑10 해금(ok %s · keys %s) → skin %s · 하늘 %s · 스카이라인 %s(창문 %d · 타워 %d) · 관중 %s · 난간 %d · 전구 %d · 석양 sheen %s %s · 드로우콜 %d(≤350)' % (
        su['u']['ok'], su['u']['keys'], su['skin'], sl.get('sky', {}).get('tex'), sl.get('backdrop', {}).get('tex'), sl.get('backdrop', {}).get('windows', 0),
        sl.get('backdrop', {}).get('towers', 0), sl.get('crowd', {}).get('name'), sl.get('rails', {}).get('instances', 0), sl.get('bulbs', {}).get('instances', 0),
        sl.get('sheen', {}).get('mat'), sl.get('sheen', {}).get('color'), su['calls']),
          su['u']['ok'] and su['skin'] == 'sunset' and su['u']['keys'] == 50
          and sl.get('sky', {}).get('tex') == [2048, 1024] and sl.get('backdrop', {}).get('tex') == [2048, 1024]
          and sl.get('backdrop', {}).get('windows', 0) > 150 and sl.get('backdrop', {}).get('towers', 0) > 20
          and sl.get('rails', {}).get('instances') == 6 and sl.get('bulbs', {}).get('instances') == 36
          and sl.get('sheen', {}).get('mat', 0) >= 0.25 and sl.get('sheen', {}).get('color') == '#ffb26b'
          and sl.get('net', {}).get('tapeMap') is True and su['calls'] <= 350 and su['sw'] <= su['cw'], su)

    sn = pg.evaluate(r"""() => { const S=window.__SR; S.arena.netResetPeak(); S.arena.netWave(0.30, 0.2, 1); S.step(1 / 60); S.step(1 / 60);
      return { st: S.arena.netState().sunset, active: S.arena.netState().skin }; }""")
    check('C2 선셋 루프탑 네트 출렁 — peak %.3fm(>0.05) · active %s · skin %s' % (sn['st']['peak'], sn['st']['active'], sn['active']),
          sn['st']['peak'] > 0.05 and sn['st']['active'] and sn['active'] == 'sunset', sn)

    bl = pg.evaluate(r"""() => { const S=window.__SR; S.toMenu(); S.step(0.1); const u = S.unlockCourt('blossom'); S.ui.refreshMenu();
      S.start({view:'3p'}); S.step(0.6); S.ui.hint('');
      const lk = S.arena.skinLook(); const p0 = lk.petals.sample.slice(); S.step(0.5); const lk2 = S.arena.skinLook(); const p1 = lk2.petals.sample.slice();
      return { u: { ok: u.ok, skin: u.skin, keys: u.keys }, skin: S.courtSkin().skin, lk, p0, p1, calls: S.info().calls, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    pg.wait_for_timeout(120)
    shot(pg, os.path.join(OUT, 'v12874-blossom-390.png'))
    blk = bl['lk'] or {}
    moved = abs(bl['p0'][1] - bl['p1'][1]) + abs(bl['p0'][0] - bl['p1'][0]) > 0.02
    check('C3 스프링 블로섬 해금·적용 — 🔑10 해금(ok %s · keys %s) → skin %s · 하늘 %s(꽃잎 %d) · 벚꽃 배경(나무 %d · 꽃무리 %d) · 3D 나무(줄기 %d·꽃 %d) · 꽃잎 파티클 %d장(1콜 · 이동 %s %s→%s) · sheen %s · 드로우콜 %d(≤350)' % (
        bl['u']['ok'], bl['u']['keys'], bl['skin'], blk.get('sky', {}).get('tex'), blk.get('sky', {}).get('petals', 0), blk.get('backdrop', {}).get('trees', 0),
        blk.get('backdrop', {}).get('blobs', 0), blk.get('trees', {}).get('trunks', 0), blk.get('trees', {}).get('canopies', 0),
        blk.get('petals', {}).get('instances', 0), moved, bl['p0'], bl['p1'], blk.get('sheen', {}).get('mat'), bl['calls']),
          bl['u']['ok'] and bl['skin'] == 'blossom'
          and blk.get('sky', {}).get('tex') == [2048, 1024] and blk.get('backdrop', {}).get('tex') == [2048, 1024]
          and blk.get('backdrop', {}).get('trees', 0) >= 8 and blk.get('backdrop', {}).get('blobs', 0) >= 60
          and blk.get('trees', {}).get('trunks', 0) == 8 and blk.get('trees', {}).get('canopies', 0) == 40
          and blk.get('petals', {}).get('instances') == 36 and blk.get('petals', {}).get('calls') == 1 and moved
          and blk.get('sheen', {}).get('mat', 0) >= 0.12 and blk.get('net', {}).get('tapeMap') is True
          and bl['calls'] <= 350 and bl['sw'] <= bl['cw'], bl)

    bn = pg.evaluate(r"""() => { const S=window.__SR; S.arena.netResetPeak(); S.arena.netWave(0.30, 0.2, 1); S.step(1 / 60); S.step(1 / 60);
      return { st: S.arena.netState().blossom, active: S.arena.netState().skin }; }""")
    check('C4 스프링 블로섬 네트 출렁 — peak %.3fm(>0.05) · active %s · skin %s' % (bn['st']['peak'], bn['st']['active'], bn['active']),
          bn['st']['peak'] > 0.05 and bn['st']['active'] and bn['active'] == 'blossom', bn)

    # 체육관 복귀 + 기존 코트(해변·네온) 회귀
    back = pg.evaluate(r"""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.save.keys = 40; S.ui.refreshMenu();
      S.unlockCourt('beach'); S.unlockCourt('neon'); S.ui.refreshMenu();
      const r1 = S.courtSkin('gym'); S.start({view:'3p'}); S.step(0.4); const cg = S.info().calls; const skg = S.courtSkin().skin;
      S.toMenu(); S.step(0.05); const r2 = S.courtSkin('beach'); S.start({view:'3p'}); S.step(0.5); const cb = S.info().calls; const lb = S.arena.skinLook();
      S.toMenu(); S.step(0.05); const r3 = S.courtSkin('neon'); S.start({view:'3p'}); S.step(0.5); const cn = S.info().calls; const ln = S.arena.skinLook();
      S.toMenu(); S.step(0.05); S.courtSkin('gym'); S.ui.refreshMenu();
      return { skg, cg, r2: r2.ok, cb, lbName: lb && lb.backdrop && lb.backdrop.name, r3: r3.ok, cn, lnName: ln && ln.backdrop && ln.backdrop.name, list: S.courtSkin().list }; }""")
    check('C5 코트 5종 목록·기존 회귀 — list %s · gym 드로우콜 %d · beach %s(%d) · neon %s(%d)' % (
        back['list'], back['cg'], back['lbName'], back['cb'], back['lnName'], back['cn']),
          back['list'] == ['gym', 'beach', 'neon', 'sunset', 'blossom'] and back['skg'] == 'gym' and back['cg'] <= 350
          and back['r2'] and back['cb'] <= 350 and 'beach' in (back['lbName'] or '') and back['r3'] and back['cn'] <= 350 and 'neon' in (back['lnName'] or ''), back)

    # ---------- B. 가방 코트·의상 탭 — 코트 카드 5종 ----------
    bg = pg.evaluate(r"""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.ui.showPane('bag'); S.ui.bagMainTab = 'court'; S.ui.renderBag();
      const cards = [...document.querySelectorAll('.bag-outfits.bag-courts3 .bag-outfit')].map((e) => { const b = e.getBoundingClientRect(); return { id: e.dataset.court, t: (e.innerText || '').replace(/\s+/g, ' ').trim(), x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), r: Math.round(b.right) }; });
      return { n: cards.length, cards, head: (document.querySelector('#bag-panel-court .bag-subhead') || {}).innerText, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    pg.wait_for_timeout(100)
    shot(pg, os.path.join(SCR, 'bag-court-390.png'))
    audb = pg.evaluate(AUDIT_JS)
    check('B1 가방 코트·의상(390) — 코트 카드 %d종 %s · 3+2 그리드(1행 y%d · 2행 y%d) · 넘침 %d/%d · 잘림 %d · 저대비 %d · 8px 미만 %d' % (
        bg['n'], [c['id'] for c in bg['cards']], bg['cards'][0]['y'] if bg['cards'] else -1, bg['cards'][3]['y'] if bg['n'] > 3 else -1,
        audb['sw'], audb['cw'], len(audb['clipped']), len(audb['lowc']), len(audb['tiny'])),
          bg['n'] == 5 and [c['id'] for c in bg['cards']] == ['gym', 'beach', 'neon', 'sunset', 'blossom']
          and all(c['r'] <= bg['cw'] for c in bg['cards']) and bg['sw'] <= bg['cw']
          and len(audb['clipped']) == 0 and len(audb['lowc']) == 0 and len(audb['tiny']) == 0
          and '5종' in (bg['head'] or ''), {'cards': bg['cards'], 'aud': audb['clipped'][:2] + audb['lowc'][:2]})
    pg.evaluate("() => { const S=window.__SR; S.ui.showPane('play'); }")
    pg.wait_for_timeout(60)

    # ---------- P. 성능 (DPR 3 기기) ----------
    e3 = []
    ctxp, pgp = new_page(br, BASE, 390, 844, errs=e3, dsf=3)
    pf = pgp.evaluate(r"""() => { const S=window.__SR; S.toMenu(); S.step(0.1); const c = document.getElementById('scene'); const P = window.__SR_PERF || {};
      return { dpr: window.devicePixelRatio, canvasW: c.width, canvasWcss: +c.style.width.replace('px', ''), G_dpr: S.G.dpr, perfDpr: P.dpr, cap: P.dprCap,
        tasks: P.tasks, phases: P.phases.map((x) => x.name), compileBeforeSplash: P.compileBeforeSplash, warmDone: window.__SR_WARM_DONE, splashHidden: !!(window.__SPLASH && window.__SPLASH.hidden), hc: navigator.hardwareConcurrency }; }""")
    ratio = pf['canvasW'] / (pf['canvasWcss'] or 390)
    phase_order = pf['phases'] or []
    check('P1 Galaxy A25 최적화(DPR 3 기기) — devicePixelRatio %s → 렌더 픽셀비 %.3f(상한 1.75) · 캔버스 %dx(390 CSS) · G.dpr %s · __SR_PERF.dpr %s' % (
        pf['dpr'], ratio, pf['canvasW'], pf['G_dpr'], pf['perfDpr']),
          pf['dpr'] == 3 and abs(ratio - 1.75) < 0.01 and pf['G_dpr'] == 1.75 and pf['perfDpr'] == 1.75 and pf['cap'] == 1.75, pf)
    check('P2 스플래시 닫히기 전 사전 웜업 — tasks %s · phases %s · compileBeforeSplash %s · warmDone %s · splashHidden %s' % (
        pf['tasks'], phase_order, pf['compileBeforeSplash'], pf['warmDone'], pf['splashHidden']),
          pf['tasks'] == ['env', 'deferred-tex', 'lazy-courts', 'compile'] and phase_order[-1] == 'compilePrime'
          and pf['compileBeforeSplash'] is True and pf['warmDone'] is True and pf['splashHidden'] is True, pf)
    vr = pgp.evaluate(r"""async () => { const S=window.__SR; S.toMenu(); S.step(0.1);
      const t0 = performance.now(); await S.setAvatar('siwoo', {toast:false}); const ms = performance.now() - t0;
      const v = S.vrmState(); return { status: v.status, warm: v.warm, ms: Math.round(ms) }; }""")
    check('P3 VRM 텍스처 초기화 분산 — 시우 로딩 %s · 텍스처 %d장 %s모드 (ms %s) · warmVrmGpu 가 프레임 예산으로 나눠 renderer.initTexture' % (
        vr['status'], (vr['warm'] or {}).get('n', 0), (vr['warm'] or {}).get('mode'), (vr['warm'] or {}).get('ms')),
          vr['status'] == 'ready' and (vr['warm'] or {}).get('n', 0) >= 8 and (vr['warm'] or {}).get('mode') in ('sync', 'spread'), vr)
    check('P4 DPR3 콘솔 오류 0', len(err_filter(e3)) == 0, err_filter(e3)[:4])
    ctxp.close()

    # ---------- 320×568 ----------
    errs3 = []
    ctx3, pg3 = new_page(br, BASE, 320, 568, errs=errs3)
    pg3.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.05); S.ui.refreshMenu(); for (let i = 0; i < 20; i++) S.step(1 / 30); }")
    pg3.wait_for_timeout(80)
    lp3 = pg3.evaluate(r"""() => { const S=window.__SR; const R=(sel)=>{ const e=document.querySelector(sel); if(!e) return null; const b=e.getBoundingClientRect(); return {x:Math.round(b.x),y:Math.round(b.y),w:Math.round(b.width),h:Math.round(b.height),r:Math.round(b.right),b:Math.round(b.bottom)}; };
      const pr = S.menuProj(); const lc = S.G.lobbyCam;
      return { head: R('.lobby-head'), cen: R('.menu-center'), body: R('.m-body'), tac: R('#tactic-strip'), att: R('#attend-strip'), tut: R('#tutorial-banner'), stk: R('#streak-badge'),
        span: lc.span, band: lc.band, headY: +pr.headTop.y.toFixed(1), hipY: +pr.hip.y.toFixed(1), sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    shot(pg3, os.path.join(SCR, 'lobby-new-320.png'))
    bandH3 = lp3['body']['y'] - lp3['head']['b']
    aud3 = pg3.evaluate(AUDIT_JS)
    check('Q3 로비 320×568 — 중앙 띠 %dpx(≥130) · span %s(머리 y%.0f · 골반 y%.0f · 띠 %d..%d) · 칩 4개(%d,%d / %d,%d) · 넘침 %d/%d · 잘림 %d · 저대비 %d · 8px 미만 %d' % (
        bandH3, lp3['span'], lp3['headY'], lp3['hipY'], lp3['band']['top'], lp3['band']['bottom'], lp3['tac']['x'], lp3['tac']['y'], lp3['stk']['r'], lp3['stk']['y'],
        aud3['sw'], aud3['cw'], len(aud3['clipped']), len(aud3['lowc']), len(aud3['tiny'])),
          bandH3 >= 130 and lp3['span'] in ('full', 'hip') and lp3['band']['top'] - 10 <= lp3['headY'] <= lp3['band']['top'] + 60
          and lp3['tac']['x'] <= 20 and lp3['stk']['r'] >= 300 and lp3['att']['b'] <= lp3['cen']['b'] and lp3['stk']['b'] <= lp3['cen']['b']
          and aud3['sw'] <= aud3['cw'] and len(aud3['clipped']) == 0 and len(aud3['lowc']) == 0 and len(aud3['tiny']) == 0,
          {'lp': lp3, 'aud': aud3['clipped'][:2] + aud3['lowc'][:2] + aud3['tiny'][:2]})

    b3 = pg3.evaluate(r"""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.ui.showPane('bag'); S.ui.bagMainTab = 'court'; S.ui.renderBag();
      const cards = [...document.querySelectorAll('.bag-outfits.bag-courts3 .bag-outfit')].map((e) => { const b = e.getBoundingClientRect(); return { id: e.dataset.court, x: Math.round(b.x), r: Math.round(b.right), w: Math.round(b.width) }; });
      return { n: cards.length, cards, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    pg3.wait_for_timeout(90)
    shot(pg3, os.path.join(SCR, 'bag-court-320.png'))
    audb3 = pg3.evaluate(AUDIT_JS)
    check('B2 가방 코트·의상(320) — 카드 %d종 · 가장 오른쪽 %d ≤ 320 · 넘침 %d/%d · 잘림 %d · 저대비 %d · 8px 미만 %d' % (
        b3['n'], max((c['r'] for c in b3['cards']), default=0), audb3['sw'], audb3['cw'], len(audb3['clipped']), len(audb3['lowc']), len(audb3['tiny'])),
          b3['n'] == 5 and all(c['r'] <= 320 for c in b3['cards']) and audb3['sw'] <= audb3['cw']
          and len(audb3['clipped']) == 0 and len(audb3['lowc']) == 0 and len(audb3['tiny']) == 0, {'b3': b3, 'aud': audb3['clipped'][:2]})
    pg3.evaluate("() => { const S=window.__SR; S.ui.showPane('play'); }")

    r3 = pg3.evaluate("() => { const S=window.__SR; S.start({view:'3p'}); S.step(0.5); return { sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, calls: S.info().calls, sheen: S.arena.sheen().mat }; }")
    check('Q4 320×568 인게임 — 넘침 %d/%d · 드로우콜 %d(≤350) · sheen %.2f' % (r3['sw'], r3['cw'], r3['calls'], r3['sheen']),
          r3['sw'] <= r3['cw'] and r3['calls'] <= 350 and r3['sheen'] > 0.2, r3)
    check('Q5 320 콘솔 오류 0', len(err_filter(errs3)) == 0, err_filter(errs3)[:4])
    ctx3.close()

    # ---------- 라이벌 폴백: 반대 모델(하린) 요청 차단 → 절차형 AI 로 진행 ----------
    e4 = []
    ctx4, pg4 = new_page(br, BASE, 390, 844, errs=e4, route_abort=('harin.vrm',))
    pg4.evaluate("async () => { const S=window.__SR; S.toMenu(); S.step(0.1); await S.setAvatar('siwoo', {toast:false}); S.step(0.1); S.start({view:'3p'}); S.step(0.2); S.ui.hint(''); }")
    try:
        pg4.wait_for_function("() => { const v = window.__SR.vrmState(); return v.rival.status === 'error' || v.rival.status === 'ready'; }", timeout=30000)
    except Exception as ex:
        print('fallback wait', ex)
    fb = pg4.evaluate("() => { const S=window.__SR; S.step(0.3); const v=S.vrmState(); return { pstatus:v.status, rid:v.rival.id, rstat:v.rival.status, err:v.rival.error, bodyVis:v.rival.bodyVisible, attached:v.rival.attached, calls:S.info().calls, phase:S.G.phase }; }")
    check('R6 폴백(하린 VRM 차단) — 내 시우 %s · 라이벌 status %s(id %s · err "%s") · 절차형 AI 몸 표시 %s · 경기 진행 phase %s · 드로우콜 %d(≤350)' % (
        fb['pstatus'], fb['rstat'], fb['rid'], (fb['err'] or '')[:40], fb['bodyVis'], fb['phase'], fb['calls']),
          fb['pstatus'] == 'ready' and fb['rstat'] == 'error' and fb['rid'] == 'harin' and fb['bodyVis'] and not fb['attached']
          and fb['phase'] in ('serve', 'rally', 'point') and fb['calls'] <= 350, fb)
    ctx4.close()

    # ---------- 전/후 비교 시트 + 필수 캡처 ----------
    try:
        from PIL import Image, ImageDraw
        old_s = os.path.join(OUT, 'v12870-lobby-390.png')
        new_s = os.path.join(OUT, 'v12874-lobby-clean-390.png')
        a = Image.open(old_s).convert('RGB'); b = Image.open(new_s).convert('RGB')
        sheet = Image.new('RGB', (390 * 2 + 12, 844 + 28), (8, 22, 18)); d = ImageDraw.Draw(sheet)
        sheet.paste(a, (2, 24)); sheet.paste(b, (400, 24))
        d.text((8, 5), 'BEFORE v1.28.70 (4 banner rows in center)', fill=(255, 190, 160))
        d.text((406, 5), 'AFTER v1.28.74 (open 3D hero + edge chips)', fill=(200, 255, 150))
        sheet.save(os.path.join(OUT, 'v12874-lobby-compare.png'))
        # 중앙 배너 높이 감소 실측: 전 이미지 중앙(좌우 여백 제외) 밝은/어두운 패널 비율 대신 — 새 로비 주인공 영역 대비
        check('V1 로비 전/후 비교 시트 v12874-lobby-compare.png — 저장 %dKB' % (os.path.getsize(os.path.join(OUT, 'v12874-lobby-compare.png')) // 1024), os.path.getsize(os.path.join(OUT, 'v12874-lobby-compare.png')) > 100000, None)
    except Exception as ex:
        check('V1 로비 전/후 비교 시트', False, str(ex)[:160])

    # ---------- 라이브 브라우저 ----------
    if args.live:
        errsL = []
        ctxL, pgL = new_page(br, LIVE_MAIN + '?nocache=12874&test=1', 390, 844, errs=errsL, vrm_track=[])
        rL = pgL.evaluate(r"""() => { const S=window.__SR; S.toMenu(); S.step(0.05); S.ui.refreshMenu(); for (let i = 0; i < 16; i++) S.step(1 / 30);
          const foot = (document.querySelector('.m-foot') || {}).textContent;
          const lc = S.G.lobbyCam; const pr = S.menuProj();
          const chips = document.querySelectorAll('#lobby-chips .lc-chip').length;
          S.setTrophy(500); S.start({view: '3p'}); S.step(0.4); S.ui.hint('');
          const ot = S.ui.game.opponentTrophy(); const dom = (document.getElementById('vs-ai-trophy') || {}).textContent;
          return { foot, chips, hero: lc.heroVisible, span: lc.span, headY: +pr.headTop.y.toFixed(1), ot, dom, calls: S.info().calls, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
        check('K3 라이브 메인 v%s — footer · 로비 칩 %d · 주인공 표시 %s(span %s · 머리 y%s) · 트로피 500 상대 %s(DOM "%s") · 드로우콜 %d(≤350) · 넘침 %d/%d' % (
            VER, rL['chips'], rL['hero'], rL['span'], rL['headY'], rL['ot'], rL['dom'], rL['calls'], rL['sw'], rL['cw']),
              ('v' + VER) in rL['foot'] and rL['chips'] == 4 and rL['hero'] and rL['span'] == 'full'
              and 440 <= rL['ot'] <= 560 and rL['dom'] == str(rL['ot']) and rL['calls'] <= 350 and rL['sw'] <= rL['cw'], rL)
        rLv = pgL.evaluate(r"""async () => { const S=window.__SR; S.toMenu(); S.step(0.1); await S.setAvatar('siwoo', {toast: false}); S.step(0.1);
          S.start({view: '3p'}); S.step(0.15); return { status: S.vrmState().status }; }""")
        try:
            pgL.wait_for_function("() => { const v = window.__SR.vrmState(); return v.rival.status === 'ready' || v.rival.status === 'error'; }", timeout=45000)
        except Exception as ex:
            print('live rival wait', ex)
        rLr = pgL.evaluate("() => { const S=window.__SR; S.step(0.2); const v=S.vrmState(); return { rid:v.rival.id, rstat:v.rival.status, attached:v.rival.attached, tops: v.rival.ctl && v.rival.ctl.mats.rival && v.rival.ctl.mats.rival.tops, calls:S.info().calls }; }")
        check('K4 라이브 라이벌 VRM — 시우→%s(%s · attached %s) · 크림슨 %s · 드로우콜 %d(≤350)' % (rLr['rid'], rLr['rstat'], rLr['attached'], rLr['tops'], rLr['calls']),
              rLv['status'] == 'ready' and rLr['rid'] == 'harin' and rLr['rstat'] == 'ready' and rLr['attached'] and rLr['tops'] == '#d93b44' and rLr['calls'] <= 350, rLr)
        check('K4b 라이브 메인 콘솔 오류 0', len(err_filter(errsL)) == 0, err_filter(errsL)[:4])
        ctxL.close()

        errsS = []
        ctxS, pgS = new_page(br, LIVE_CS + '?nocache=12874&test=1', 390, 844, errs=errsS)
        rS = pgS.evaluate(r"""() => { const S=window.__SR; S.toMenu(); S.step(0.2); const foot = (document.querySelector('.m-foot') || {}).textContent;
          S.save.keys = 20; S.ui.refreshMenu(); const u = S.unlockCourt('sunset'); S.start({view: '3p'}); S.step(0.6); S.ui.hint('');
          const lk = S.arena.skinLook(); return { foot, u: u.ok, skin: S.courtSkin().skin, sky: lk && lk.sky && lk.sky.tex, bulbs: lk && lk.bulbs && lk.bulbs.instances, calls: S.info().calls,
            sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
        shot(pgS, os.path.join(SCR, 'live-cs-390.png'))
        check('K5 라이브 /court-smash/ v%s — footer · 선셋 해금(%s→%s) · 하늘 %s · 전구 %s · 드로우콜 %d(≤350) · 넘침 %d/%d' % (
            VER, rS['u'], rS['skin'], rS['sky'], rS['bulbs'], rS['calls'], rS['sw'], rS['cw']),
              ('v' + VER) in rS['foot'] and rS['u'] and rS['skin'] == 'sunset' and rS['sky'] == [2048, 1024] and rS['bulbs'] == 36 and rS['calls'] <= 350 and rS['sw'] <= rS['cw'], rS)
        check('K5b 라이브 /court-smash/ 콘솔 오류 0', len(err_filter(errsS)) == 0, err_filter(errsS)[:4])
        ctxS.close()

    br.close()

# 필수 캡처
want = ['v12874-lobby-clean-390.png', 'v12874-lobby-compare.png', 'v12874-rival-vrm-390.png', 'v12874-sunset-390.png', 'v12874-blossom-390.png', 'v12874-trophy-match-390.png']
sz = {f: (os.path.getsize(os.path.join(OUT, f)) if os.path.exists(os.path.join(OUT, f)) else 0) for f in want}
check('I1 필수 캡처 6종 /workspace/downloads 저장 (>5KB)', all(v > 5000 for v in sz.values()), sz)

try:
    with open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w', encoding='utf-8') as fp:
        json.dump({'tag': TAG, 'ver': VER, 'pass': len(res) - len(fails), 'total': len(res), 'fails': fails, 'res': res}, fp, ensure_ascii=False, indent=1)
except Exception as _ex:
    print('json dump err', _ex)

print('\n==== SUMMARY %s ====' % TAG)
print('PASS', len(res) - len(fails), '/', len(res), 'FAIL', len(fails))
for f in fails:
    print(' - FAIL:', f)
sys.exit(1 if fails else 0)
