# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.76 검증 — 시우·하린 2톱 기본 승격 + 구형 도형 캐릭터 선택창 제거 + 런지 진입 2~3프레임 스무딩

  A. 정적 — 버전 1.28.76 · 기본 avatar 'siwoo' · m→siwoo / f→harin 마이그레이션 · AVATAR_IDS 2종 · 가방 카드 2열 · 런지 스무딩 마커 · v1.28.75 보존 · 독립 앱 동기화
  N. 신규 유저 부팅(390/320) — localStorage 빈 상태 → 스플래시 → 로비 중앙에 시우 VRM(머리끝/발/px/m/얼굴 톤/호흡) · siwoo.vrm 1회 요청 · 콘솔 0
  M. 기존 세이브 마이그레이션 — m→siwoo · f→harin · 미설정→siwoo/harin(playerGender) · siwoo/harin 유지 · 저장 반영
  G. 가방 캐릭터 선택창 — 시우·하린 2종 큰 썸네일 카드(2열)만 · 구형 m/f·[data-gender] 0 · 390/320 감사 0 · 전환(사용 중/탭해서 변경)
  R. AI 라이벌 VRM — 신규 기본(시우) 대전에서 하린 크림슨/블랙 즉시 등장 · 인게임 투샷 캡처 · 드로우콜 ≤ 350 · 콘솔 0
  B. 스프링 블로섬 코트 대비 유지(390/320 ≥ 3.5:1) · 기존 연출 회귀
  F. 풋워크 — 사이드 샤세 · 225프레임 스텝 전환 · 스트로크 4종 · 대각선·런지·후퇴 315프레임 · 대각선 추격→런지 진입 스무딩(≤ 14.6°/f)
  Q. 390/320 글씨 감사 · 콘솔 오류 0 · 드로우콜 ≤ 350
  K. 라이브(--live) — ?nocache=12876 · /court-smash/ · 라이브 브라우저 동작

  python3 test/verify-v12876.py            # 로컬
  python3 test/verify-v12876.py --live     # 라이브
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
SCR = '/workspace/work/scratch76'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
args = AP.parse_args()

PORT = 9446
VER = '1.28.76'
TAG = 'v12876-live' if args.live else 'v12876'
SAVE_KEY = 'courtsmash.save.v1'
LIVE_MAIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
LIVE_CS = 'https://csw42060713-byte.github.io/court-smash/'
if args.live:
    ORIGIN = LIVE_MAIN
    BASE = ORIGIN + '?nocache=12876&test=1'
    BASE2 = LIVE_CS + '?nocache=12876&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12876' % PORT
    BASE2 = 'http://127.0.0.1:%d/court-smash/?nocache=12876&test=1' % PORT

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
    url = org + path + (sep + ('nocache=12876' if args.live else 'nc=12876') if ('nc=' not in path and 'nocache=' not in path) else '')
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


def lum(c):
    f = lambda v: (v / 255) / 12.92 if (v / 255) <= 0.03928 else ((v / 255 + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])


def contrast(a, b):
    L1, L2 = lum(a), lum(b)
    hi, lo = max(L1, L2), min(L1, L2)
    return (hi + 0.05) / (lo + 0.05)


def med(cs):
    return tuple(sorted(c[i] for c in cs)[len(cs) // 2] for i in range(3)) if cs else None


def blossom_contrast(path):
    """코트 안 흰 라인 픽셀과 라인 옆(±10px) 세이지 그린 바닥 픽셀의 중앙값으로 WCAG 대비를 잽니다."""
    from PIL import Image
    im = Image.open(path).convert('RGB')
    W, H = im.size
    lines, floors = [], []
    for y in range(int(H * 0.55), int(H * 0.84), 2):
        for x in range(6, W - 6):
            r, g, b = im.getpixel((x, y))
            if min(r, g, b) >= 195 and max(r, g, b) - min(r, g, b) <= 22:
                for fx in (x - 10, x + 10):
                    if not (0 <= fx < W):
                        continue
                    fr, fg, fb = im.getpixel((fx, y))
                    if fg > fr and fg > fb and fr < 170:
                        lines.append((r, g, b)); floors.append((fr, fg, fb))
    if not lines:
        return None
    lc, fc = med(lines), med(floors)
    return {'line': list(lc), 'floor': list(fc), 'ratio': round(contrast(lc, fc), 2), 'n': len(lines),
            'floorHex': '#%02x%02x%02x' % fc}


def face_warmth(path, box):
    from PIL import Image
    im = Image.open(path).convert('RGB')
    px = [im.getpixel((x, y)) for x in range(box[0], box[2]) for y in range(box[1], box[3])]
    sk = [p for p in px if p[0] > 170 and p[1] > 140 and p[2] > 120 and (max(p) - min(p)) < 70]
    n = len(sk) or 1
    avg = [round(sum(p[i] for p in sk) / n) for i in range(3)]
    return {'n': len(sk), 'avg': avg, 'rg': avg[0] - avg[1], 'rb': avg[0] - avg[2], 'gb': avg[1] - avg[2]}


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


def new_page(br, url, w=390, h=844, errs=None, vrm_track=None, route_abort=None, init_js=None):
    kw = dict(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx = br.new_context(**kw)
    def _route(rt):
        u = rt.request.url
        if any(x in u for x in P.EXT):
            return rt.abort()
        if route_abort and any(k in u for k in route_abort):
            return rt.abort()
        return rt.continue_()
    ctx.route('**/*', _route)
    if init_js:
        ctx.add_init_script(init_js)
    pg = ctx.new_page()
    if errs is not None:
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
    if vrm_track is not None:
        pg.on('request', lambda r: vrm_track.append(r.url) if any(k in r.url for k in VRM_RE) else None)
    pg.goto(url, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=25000)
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

    check('A1 버전 v%s 통일 — index ?v=/footer · sw.js VERSION · package.json · js import 쿼리 · privacy · 1.28.75 잔존 0' % VER,
          ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html and ('v' + VER) in html
          and ("VERSION = '%s'" % VER) in sw and ('"version": "%s"' % VER) in pkg and ('v' + VER) in prv
          and ('1.28.75' not in (html + sw + uij + mn + stc + cfg + ath + courtj + vrmj + physj)),
          {'sw': ("VERSION = '%s'" % VER) in sw, 'pkg': ('"version": "%s"' % VER) in pkg})

    check('A2 시우 기본 승격 + 마이그레이션 마커 — store default avatar siwoo · m→siwoo / f→harin / 미설정→playerGender · playerGender 동기화 · main AVATAR_IDS 2종 · normalizeAvatarId · rivalAvatarIdFor(siwoo↔harin)',
          "avatar: 'siwoo'," in stc and "else if (rawAv === 'f') av = 'harin';" in stc and "else if (rawAv === 'm') av = 'siwoo';" in stc
          and "s.playerGender = av === 'harin' ? 'female' : 'male';" in stc and "gHint === 'female' ? 'harin' : 'siwoo'" in stc
          and "const AVATAR_IDS = ['siwoo', 'harin'];" in mn and "const normalizeAvatarId = (id) => ((id === 'harin' || id === 'f') ? 'harin' : 'siwoo');" in mn
          and "if (id === 'siwoo') return 'harin';" in mn and "if (id === 'harin') return 'siwoo';" in mn
          and "const next = AVATAR_IDS.indexOf(id) >= 0 ? id : normalizeAvatarId(id);" in mn,
          {'store': "avatar: 'siwoo'," in stc, 'ids': "const AVATAR_IDS = ['siwoo', 'harin'];" in mn})

    check('A3 부팅 시우 1회 로딩 + 스플래시 게이트 + fallback — 140ms 후 loadAndAttachVrm(avatarId, toast:false) · _bootVrmSettled · _finishWarm 3.5s 대기 · warmVrmGpu 유지 · 실패 시 playerBody 폴백',
          'loadAndAttachVrm(avatarId(), { toast: false })' in mn and '_bootVrmSettled' in mn and 'setTimeout(once, 3500)' in mn
          and 'function warmVrmGpu(av, cancelled)' in mn and 'await warmVrmGpu(av,' in mn
          and 'playerBody.body.visible = true;' in mn and "if (!isVrmAvatar(next)) return Promise.resolve(next);" in mn,
          {'boot': 'loadAndAttachVrm(avatarId(), { toast: false })' in mn, 'gate': 'setTimeout(once, 3500)' in mn})

    check('A4 가방 캐릭터 2톱 카드 마커 — ui: [\'siwoo\', \'harin\'].map 2장 · 구 카드 data-avatar="m"/"f"·data-gender="male" 제거 · css 2열 그리드 · av-name em 기본 배지 · av-hint',
          "['siwoo', 'harin'].map((id) => {" in uij and 'data-avatar="m"' not in uij and 'data-avatar="f"' not in uij and 'data-gender="male"' not in uij
          and 'grid-template-columns: repeat(2, minmax(0, 1fr))' in css and '.av-name em' in css and '.av-hint' in css
          and "const AVATAR_NAME = { siwoo: '시우', harin: '하린' };" in uij,
          {'map': "['siwoo', 'harin'].map((id) => {" in uij, 'noMf': 'data-avatar="m"' not in uij})

    check('A5 런지 진입 2~3프레임 스무딩 마커 — athlete: ikMix 하강 45/s 램프 · maxD = cap * stepBlend(리미터 실동작) · _ikDropT 0.20s 1→0 · 런지 진입 프레임 감쇠',
          'Math.exp(-45 * dt)' in ath and 'const maxD = cap * stepBlend;' in ath and 'if (this._ikDropT < 0.20)' in ath
          and '1.0 - this._ikDropT / 0.20' in ath and '(ikM > 0.011 ? 0.30 : 0)' in ath,
          {'ramp': 'Math.exp(-45 * dt)' in ath, 'cap': 'const maxD = cap * stepBlend;' in ath})

    check('A6 v1.28.75 보존 — 블로섬 세이지(#588f77·0x8c8c8c·emissive 0.30) · FACE_SKIN_TINT #e0b49a · 로비 menuAnchors/menuProj.vrm · 뱅크 ±0.17 · 샤세 0.72m · 트로피 ±60 · 라이벌 #d93b44 · DPR 1.75 · 실존 선수 이름 0',
          all(k in courtj for k in ("#4c7a61", "#588f77", "#609a84", "#64a088", "#5b9480", "color: 0x8c8c8c, roughness: 0.85", "emissiveIntensity: 0.30"))
          and "const FACE_SKIN_TINT = '#e0b49a'" in vrmj and 'menuAnchors() {' in vrmj and 'vrmCtl.menuAnchors' in mn and 'menuFrame' in mn and 'vrmCtl.def.id' in mn
          and 'Math.max(-0.17, Math.min(0.17, this._bvR' in ath and '0.72 - baseHalf' in ath and 'this._bankT' in ath
          and 'my - 60 + (h % 25) * 5' in mn and "const RIVAL_TINT = { tops: '#d93b44'" in vrmj and 'DPR_MOBILE_CAP = 1.75' in mn
          and 'lobby-chips' in html and not any(nm in (cfg + stc + uij + mn + ath + vrmj + courtj) for nm in ['김원호', '안세영', '서승재']),
          None)

    check('A7 sw.js 프리캐시 — VRM/로더 없음(첫 설치 보호) · 키아트/아이콘 포함', all(k not in sw for k in ('vrm-avatar', 'assets/vrm', 'GLTFLoader')) and 'keyart-splash.jpg' in sw and 'icon-maskable-512.png' in sw, None)

    try:
        CS = os.path.join(os.path.dirname(ROOT), 'court-smash')
        sw2 = open(os.path.join(CS, 'sw.js'), encoding='utf-8').read()
        h2 = open(os.path.join(CS, 'index.html'), encoding='utf-8').read()
        app2 = open(os.path.join(CS, 'js', 'app.min.js'), encoding='utf-8').read()
        css2 = open(os.path.join(CS, 'css', 'style.min.css'), encoding='utf-8').read()
        v2 = open(os.path.join(CS, 'js', 'vrm-avatar.js'), encoding='utf-8').read()
        ic_eq = all(open(os.path.join(CS, 'icons', f), 'rb').read() == open(os.path.join(ROOT, 'icons', f), 'rb').read() for f in ('icon-512.png', 'icon-192.png', 'apple-touch-icon.png', 'icon-maskable-512.png'))
        sp_eq = open(os.path.join(CS, 'assets', 'keyart-splash.jpg'), 'rb').read() == open(os.path.join(ROOT, 'assets', 'keyart-splash.jpg'), 'rb').read()
        ex = {f: os.path.exists(os.path.join(CS, f)) for f in ('js/vrm-avatar.js', 'vendor/GLTFLoader.js', 'assets/vrm/siwoo.vrm', 'assets/vrm/harin.vrm')}
        check('A8 독립 앱 court-smash 1.28.76 동기화 — sw VERSION · index · app.min.js(siwoo 기본·하린·menuAnchors) · style.min.css(2열 아바타 그리드) · vrm-avatar FACE_SKIN_TINT/menuAnchors · 아이콘/키아트 바이트 동일',
              ("VERSION = '%s'" % VER) in sw2 and ('v' + VER) in h2 and 'app.min.js' in h2 and 'style.min.css' in h2
              and 'siwoo' in app2 and 'harin' in app2 and 'menuAnchors' in app2
              and 'repeat(2,minmax(0,1fr))' in css2.replace(' ', '') and 'FACE_SKIN_TINT' in v2 and 'menuAnchors()' in v2
              and ic_eq and sp_eq and all(ex.values()), {'ic_eq': ic_eq, 'sp_eq': sp_eq, 'ex': ex})
    except Exception as ex:
        check('A8 독립 앱 court-smash 동기화', False, str(ex)[:160])

# ================= 라이브 전용: 정적 =================
if args.live:
    st, body = get('sw.js'); swL = body.decode('utf-8', 'replace')
    st, body = get('index.html'); hL = body.decode('utf-8', 'replace')
    st, body = get('js/main.js'); mL = body.decode('utf-8', 'replace')
    st, body = get('js/store.js'); sL = body.decode('utf-8', 'replace')
    st, body = get('js/athlete.js'); aL = body.decode('utf-8', 'replace')
    st, body = get('js/ui.js'); uL = body.decode('utf-8', 'replace')
    check('K1 라이브 메인 정적 — v%s footer/sw · store avatar siwoo/마이그레이션 · main AVATAR_IDS 2종 · athlete 45/s·cap*stepBlend · ui 2카드' % VER,
          ('v' + VER) in hL and ("VERSION = '%s'" % VER) in swL and "avatar: 'siwoo'," in sL
          and "else if (rawAv === 'f') av = 'harin';" in sL and "const AVATAR_IDS = ['siwoo', 'harin'];" in mL
          and 'Math.exp(-45 * dt)' in aL and 'const maxD = cap * stepBlend;' in aL and "['siwoo', 'harin'].map((id) => {" in uL,
          {'h': ('v' + VER) in hL, 'store': "avatar: 'siwoo'," in sL, 'ath': 'const maxD = cap * stepBlend;' in aL})
    try:
        st, body = get('index.html', LIVE_CS); h2 = body.decode('utf-8', 'replace')
        st, body = get('sw.js', LIVE_CS); sw2 = body.decode('utf-8', 'replace')
        st, body = get('js/app.min.js', LIVE_CS); app2 = body.decode('utf-8', 'replace')
        st, body = get('css/style.min.css', LIVE_CS); css2 = body.decode('utf-8', 'replace')
        st, body = get('js/vrm-avatar.js', LIVE_CS); v2 = body.decode('utf-8', 'replace')
        check('K2 라이브 독립 앱 /court-smash/ 정적 — v%s · app.min.js(siwoo·harin) · style.min.css(2열 그리드) · vrm-avatar FACE_SKIN_TINT · sw' % VER,
              ('v' + VER) in h2 and ("VERSION = '%s'" % VER) in sw2 and 'siwoo' in app2 and 'harin' in app2 and 'repeat(2,minmax(0,1fr))' in css2.replace(' ', '') and 'FACE_SKIN_TINT' in v2,
              {'h': ('v' + VER) in h2, 'app': 'siwoo' in app2})
    except Exception as ex:
        check('K2 라이브 독립 앱 정적', False, str(ex)[:120])

# ================= 로컬/라이브 공통: 브라우저 =================
with sync_playwright() as p:
    br = P.launch(p)

    # ---------- N. 신규 유저(빈 localStorage) 부팅 390 ----------
    errs = []
    reqs = []
    ctx, pg = new_page(br, BASE, 390, 844, errs=errs, vrm_track=reqs)
    pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.1); for (let i=0;i<24;i++) S.step(1/30); }""")
    pg.wait_for_timeout(160)
    n0 = pg.evaluate(r"""() => { const S=window.__SR; const v=S.vrmState(); const mp=S.menuProj(); const lc=S.G.lobbyCam;
      const R=(sel)=>{ const e=document.querySelector(sel); if(!e) return null; const b=e.getBoundingClientRect(); return {x:Math.round(b.x),y:Math.round(b.y),w:Math.round(b.width),h:Math.round(b.height),r:Math.round(b.right),b:Math.round(b.bottom)}; };
      const ht=[], ft=[], pm=[]; let hx=0, rk=null;
      for (let i=0;i<50;i++){ S.step(1/30); const m=S.menuProj(); const c=S.G.lobbyCam; if (m.vrm){ ht.push(+m.vrm.headTop.y.toFixed(1)); ft.push(+m.vrm.foot.y.toFixed(1)); pm.push(c.pxPerM); hx += m.vrm.head.x; rk = m.vrm.racket; } }
      ht.sort((a,b)=>a-b); ft.sort((a,b)=>a-b); pm.sort((a,b)=>a-b);
      return { avatar:S.avatar(), saveAv:S.save.avatar, pg:S.save.playerGender, status:v.status, loaded:v.loaded, attached:!!(v.ctl), faceSkin:v.ctl&&v.ctl.mats.faceSkin, tint:v.ctl&&v.ctl.mats.faceSkinTint,
        warm:v.warm, rival:v.rival, span:lc.span, band:lc.band, headR:R('.lobby-head'), calls:S.info().calls, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth,
        headMed: ht[25], headMin: ht[0], headMax: ht[ht.length-1], footMed: ft[25], footMax: ft[ft.length-1], pxMed: pm[25], hx: +(hx/ht.length).toFixed(1), rk }; }""")
    shot(pg, os.path.join(OUT, 'v12876-lobby-default-siwoo-390.png'))
    vrm_req_names = [u.split('/')[-1].split('?')[0] for u in vrm_reqs(reqs)]
    n0['vrm'] = None
    rk = n0.get('rk') or {}
    check('N1 신규 유저 부팅 390 — 기본 캐릭터 %s(저장 %s·%s) · VRM %s(attached %s) · siwoo.vrm 1회 요청 %s · 로비 전신 span %s · 머리끝 중앙 y%.1f(호흡 %.1f~%.1f · 띠 %d~%d) · 발 y%.1f · 머리 x%.0f · px/m 중앙 %.0f(≥200) · 얼굴피부 %s · 드로우콜 %d' % (
        n0['avatar'], n0['saveAv'], n0['pg'], n0['status'], n0['attached'], vrm_req_names, n0['span'], n0['headMed'], n0['headMin'], n0['headMax'], n0['band']['top'], n0['band']['bottom'],
        n0['footMed'], n0['hx'], n0['pxMed'], n0['faceSkin'], n0['calls']),
          n0['avatar'] == 'siwoo' and n0['saveAv'] == 'siwoo' and n0['pg'] == 'male' and n0['status'] == 'ready' and n0['attached']
          and vrm_req_names.count('siwoo.vrm') == 1 and 'harin.vrm' not in vrm_req_names
          and n0['faceSkin'] == 1 and n0['tint'] == '#e0b49a' and n0['warm'] and n0['warm']['n'] >= 8
          and n0['span'] == 'full' and n0['pxMed'] >= 200
          and n0['band']['top'] - 2 <= n0['headMed'] <= n0['band']['top'] + 14
          and n0['headMin'] >= n0['band']['top'] - 18 and n0['headMax'] <= n0['band']['top'] + 20
          and n0['band']['bottom'] - 10 <= n0['footMed'] <= n0['band']['bottom'] + 12 and n0['footMax'] <= n0['band']['bottom'] + 16
          and 60 <= n0['hx'] <= n0['cw'] - 60 and 2 <= (rk.get('x') or -1) <= n0['cw'] - 2
          and n0['sw'] <= n0['cw'] and n0['calls'] <= 350, n0)

    # N2 로비 호흡 + 상단 패널 침범 0
    mot = pg.evaluate(r"""() => { const S=window.__SR; let minTy=1e9,maxTy=-1e9,minHy=1e9,maxHy=-1e9;
      for (let i=0;i<90;i++){ S.step(1/60); const m=S.menuProj(); if(m.vrm){ const h=m.vrm.headTop, hd=m.vrm.head; minTy=Math.min(minTy,h.y); maxTy=Math.max(maxTy,h.y); minHy=Math.min(minHy,hd.y); maxHy=Math.max(maxHy,hd.y); } }
      const headR=document.querySelector('.lobby-head').getBoundingClientRect();
      return { span:+((maxTy-minTy)).toFixed(2), dHead:+(maxHy-minHy).toFixed(2), minTy:+minTy.toFixed(1), maxTy:+maxTy.toFixed(1), headBottom:+headR.bottom.toFixed(1) }; }""")
    check('N2 로비 시우 호흡 모션(1.5초) — 머리끝 y %.1f→%.1f(이동 %.1fpx) · 머리본 %.1fpx · 최소 머리끝 %.1f ≥ 상단 패널 아래 %.1f(침범 0)' % (
        mot['minTy'], mot['maxTy'], mot['span'], mot['dHead'], mot['minTy'], mot['headBottom']),
          mot['span'] >= 2.5 and mot['dHead'] >= 2.0 and mot['minTy'] >= mot['headBottom'] - 3.0, mot)

    # N3 얼굴 피부 톤 실측(시우 로비 캡처)
    try:
        fw_s = face_warmth(os.path.join(OUT, 'v12876-lobby-default-siwoo-390.png'), (186, 228, 236, 278))
        check('N3 신규 기본 시우 얼굴 피부 톤 — %s R−G %d · R−B %d (따뜻한 톤 #e0b49a 유지)' % (fw_s['avg'], fw_s['rg'], fw_s['rb']),
              fw_s['rg'] >= 16 and fw_s['rb'] >= 30, fw_s)
    except Exception as ex:
        check('N3 신규 기본 시우 얼굴 피부 톤', False, str(ex)[:160])

    aud = pg.evaluate(AUDIT_JS)
    check('Q1 로비 390 글씨 감사 — 넘침 %d/%d · 잘림 %d · 저대비 %d · 8px 미만 %d' % (aud['sw'], aud['cw'], len(aud['clipped']), len(aud['lowc']), len(aud['tiny'])),
          aud['sw'] <= aud['cw'] and len(aud['clipped']) == 0 and len(aud['lowc']) == 0 and len(aud['tiny']) == 0, (aud['clipped'][:2] + aud['lowc'][:2] + aud['tiny'][:2]))

    # N4 하린 전환 — 로비 전신 회귀 (px/m ≥ 228 · span full · 호흡)
    pg.evaluate("""async () => { const S=window.__SR; await S.setAvatar('harin', {toast:false}); S.step(0.1); S.ui.refreshMenu(); for (let i=0;i<24;i++) S.step(1/30); }""")
    pg.wait_for_timeout(140)
    hl = pg.evaluate(r"""() => { const S=window.__SR; const mp=S.menuProj(); const lc=S.G.lobbyCam; const v=S.vrmState(); const c=v.ctl;
      return { avatar:S.avatar(), saveAv:S.save.avatar, pg:S.save.playerGender, status:v.status, faceSkin:c&&c.mats.faceSkin, tint:c&&c.mats.faceSkinTint,
        rivalWant:v.rival.want, vrm:mp.vrm, span:lc.span, pxPerM:lc.pxPerM, band:lc.band, calls:S.info().calls }; }""")
    shot(pg, os.path.join(SCR, 'lobby-harin-390.png'))
    hv = hl['vrm'] or {}
    check('N4 하린 전환(390) — avatar %s(%s·%s) · VRM %s · 얼굴피부 %s · rival want %s · span %s · 머리끝 y%.1f · px/m %.0f(≥228) · 드로우콜 %d' % (
        hl['avatar'], hl['saveAv'], hl['pg'], hl['status'], hl['faceSkin'], hl['rivalWant'], hl['span'], (hv.get('headTop') or {}).get('y', -1), hl['pxPerM'], hl['calls']),
          hl['avatar'] == 'harin' and hl['saveAv'] == 'harin' and hl['pg'] == 'female' and hl['status'] == 'ready' and hl['faceSkin'] == 1 and hl['tint'] == '#e0b49a'
          and hl['rivalWant'] == 'siwoo' and hl['span'] == 'full' and hl['pxPerM'] >= 228 and hl['calls'] <= 350, hl)

    # 하린 → 다시 시우 복귀
    pg.evaluate("""async () => { const S=window.__SR; await S.setAvatar('siwoo', {toast:false}); S.step(0.1); S.ui.refreshMenu(); for (let i=0;i<12;i++) S.step(1/30); }""")
    back = pg.evaluate("() => { const S=window.__SR; const v=S.vrmState(); return { av:S.avatar(), status:v.status, want:v.rival.want }; }")
    check('N5 시우 복귀(가방 전환 왕복) — avatar %s · VRM %s · rival want %s' % (back['av'], back['status'], back['want']),
          back['av'] == 'siwoo' and back['status'] == 'ready' and back['want'] == 'harin', back)

    # ---------- G. 가방 캐릭터 2톱 카드 (390) ----------
    pg.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.ui.showPane('bag'); S.ui.bagMainTab='court'; S.ui.renderBag(); S.step(0.05); }""")
    try:
        pg.wait_for_function("() => [...document.querySelectorAll('#bag-panel-court .avatar-grid img')].every(i => i.complete && i.naturalWidth > 0)", timeout=6000)
    except Exception:
        pass
    bg = pg.evaluate(r"""() => { const S=window.__SR;
      const cards=[...document.querySelectorAll('#bag-panel-court .avatar-grid .av-card')].map(e=>{ const b=e.getBoundingClientRect(); const img=e.querySelector('img'); const ib=img?img.getBoundingClientRect():null;
        return { id:e.dataset.avatar, active:e.classList.contains('active'), aria:e.getAttribute('aria-pressed'), t:(e.innerText||'').replace(/\s+/g,' ').trim(), x:Math.round(b.x), y:Math.round(b.y), w:Math.round(b.width), h:Math.round(b.height), r:Math.round(b.right),
          img:{ src: img?img.getAttribute('src'):null, w: img?Math.round(ib.width):0, h: img?Math.round(ib.height):0, ok: img?(img.complete && img.naturalWidth>0):false } }; });
      const legacy=[...document.querySelectorAll('#bag-panel-court [data-gender], #bag-panel-court [data-avatar="m"], #bag-panel-court [data-avatar="f"]')].length;
      const gtxt=(document.querySelector('#bag-panel-court .avatar-grid')||{}).innerText||'';
      return { n:cards.length, cards, legacy, cols:getComputedStyle(document.querySelector('#bag-panel-court .avatar-grid')).gridTemplateColumns, gtxt:gtxt.replace(/\s+/g,' ').trim(),
        hint:(document.querySelector('.av-hint')||{}).innerText, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth }; }""")
    pg.wait_for_timeout(140)
    shot(pg, os.path.join(OUT, 'v12876-bag-2chars-390.png'))
    audb = pg.evaluate(AUDIT_JS)
    c0, c1 = (bg['cards'] + [{}, {}])[:2]
    check('G1 가방 캐릭터 선택창(390) — 카드 %d장 %s (2열 %s · %dx%d · 썸네일 %dx%d) · 구형 m/f·[data-gender] %d · 시우 기본 배지 %s · 넘침 %d/%d · 잘림 %d · 저대비 %d · 8px 미만 %d' % (
        bg['n'], [c['id'] for c in bg['cards']], bg['cols'], c0.get('w', 0), c0.get('h', 0), (c0.get('img') or {}).get('w', 0), (c0.get('img') or {}).get('h', 0), bg['legacy'],
        '기본' in bg['gtxt'], audb['sw'], audb['cw'], len(audb['clipped']), len(audb['lowc']), len(audb['tiny'])),
          bg['n'] == 2 and [c['id'] for c in bg['cards']] == ['siwoo', 'harin'] and bg['legacy'] == 0
          and '남자 선수' not in bg['gtxt'] and '여자 선수' not in bg['gtxt'] and '기본' in bg['gtxt']
          and c0.get('active') and c0.get('aria') == 'true' and '사용 중' in c0.get('t', '') and not c1.get('active') and '탭해서 변경' in c1.get('t', '')
          and c0.get('img', {}).get('ok') and c1.get('img', {}).get('ok') and c0.get('img', {}).get('w', 0) >= 130
          and c1.get('r', 0) <= bg['cw'] and c0.get('w', 0) > 140 and c0.get('h', 0) > 150
          and ('repeat(2' not in bg['cols'] or len(bg['cols'].split()) == 2)
          and bg['sw'] <= bg['cw'] and len(audb['clipped']) == 0 and len(audb['lowc']) == 0 and len(audb['tiny']) == 0,
          {'cards': bg['cards'], 'aud': audb['clipped'][:2] + audb['lowc'][:2] + audb['tiny'][:2]})

    # G2 카드 탭 전환(하린) → 로딩 중 표시 → 완료 후 사용 중/탭해서 변경 갱신 + 저장
    click0 = pg.evaluate(r"""() => { const S=window.__SR; const btn=document.querySelector('#bag-panel-court .av-card[data-avatar="harin"]'); if(!btn) return {ok:false}; btn.click();
      const t=(e)=>(e.innerText||'').replace(/\s+/g,' ').trim();
      const cards=[...document.querySelectorAll('#bag-panel-court .avatar-grid .av-card')].map(e=>({id:e.dataset.avatar, active:e.classList.contains('active'), t:t(e)}));
      return { ok:true, av:S.avatar(), saveAv:S.save.avatar, pg:S.save.playerGender, cards }; }""")
    try:
        pg.wait_for_function("() => window.__SR.vrmState().status === 'ready' && window.__SR.avatar() === 'harin'", timeout=30000)
    except Exception:
        pass
    pg.wait_for_timeout(200)
    click = pg.evaluate(r"""() => { const S=window.__SR; const t=(e)=>(e.innerText||'').replace(/\s+/g,' ').trim();
      const cards=[...document.querySelectorAll('#bag-panel-court .avatar-grid .av-card')].map(e=>({id:e.dataset.avatar, active:e.classList.contains('active'), aria:e.getAttribute('aria-pressed'), t:t(e)}));
      const v=S.vrmState(); return { av:S.avatar(), saveAv:S.save.avatar, pg:S.save.playerGender, status:v.status, cards }; }""")
    check('G2 하린 카드 탭 → 전환 — 탭 직후 avatar %s(로딩 중 표시 %s) · 완료 후 %s · 저장 %s(%s) · 카드 %s' % (
        click0.get('av'), [c['t'] for c in click0.get('cards', [])], click.get('status'), click.get('saveAv'), click.get('pg'), [(c['id'], c['active'], c['t']) for c in click.get('cards', [])]),
          click0.get('ok') and click0.get('av') == 'harin' and click0.get('saveAv') == 'harin' and click0.get('pg') == 'female'
          and click.get('status') == 'ready' and click.get('av') == 'harin'
          and [c['id'] for c in click.get('cards', [])] == ['siwoo', 'harin']
          and click['cards'][1]['active'] and click['cards'][1]['aria'] == 'true' and '사용 중' in click['cards'][1]['t']
          and not click['cards'][0]['active'] and '탭해서 변경' in click['cards'][0]['t'], {'click0': click0, 'click': click})
    pg.evaluate("""async () => { const S=window.__SR; await S.setAvatar('siwoo', {toast:false}); S.step(0.05); S.ui.showPane('play'); }""")
    try:
        pg.wait_for_function("() => window.__SR.vrmState().status === 'ready' && window.__SR.avatar() === 'siwoo'", timeout=30000)
    except Exception:
        pass

    # ---------- R. AI 라이벌 VRM(기본 시우 → 하린 크림슨) ----------
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.25); S.ui.hint(''); }")
    try:
        pg.wait_for_function("() => { const v = window.__SR.vrmState(); return v.status === 'ready' && (v.rival.status === 'ready' || v.rival.status === 'error'); }", timeout=45000)
    except Exception as ex:
        print('rival wait', ex)
    rw = pg.evaluate(r"""() => { const S=window.__SR; S.setupRally({px: 0, pz: -2.6, x: 0.5, y: 2.2, z: 1.6, vx: 0, vy: -2.2, vz: -3.6}); S.step(0.32);
      const o=S.opp(); o.x = -0.35; o.z = 1.75; S.step(0.10);
      const v=S.vrmState(); const c=v.rival.ctl; const mats=c&&c.mats;
      return { me:v.avatar, mstat:v.status, bodyVis:v.bodyVisible, rwant:v.rival.want, rid:v.rival.id, rstat:v.rival.status, ratt:v.rival.attached, rbody:v.rival.bodyVisible,
        tops:mats&&mats.rival&&mats.rival.tops, dark:mats&&mats.rival&&mats.rival.dark, roles:((mats&&mats.rival&&mats.rival.roles)||[]).length, faceSkin:mats&&mats.faceSkin, calls:S.info().calls }; }""")
    pg.wait_for_timeout(140)
    shot(pg, os.path.join(OUT, 'v12876-ingame-duo-390.png'))
    check('R1 기본 대전 AI 라이벌 VRM — 나 %s(%s·내몸숨김 %s) · 상대 want %s → %s %s(attached %s·상대몸숨김 %s) · 크림슨 %s · roles %d · faceSkin %s · 드로우콜 %d(≤350)' % (
        rw['me'], rw['mstat'], not rw['bodyVis'], rw['rwant'], rw['rid'], rw['rstat'], rw['ratt'], not rw['rbody'], rw['tops'], rw['roles'], rw['faceSkin'], rw['calls']),
          rw['me'] == 'siwoo' and rw['mstat'] == 'ready' and rw['bodyVis'] is False
          and rw['rwant'] == 'harin' and rw['rid'] == 'harin' and rw['rstat'] == 'ready' and rw['ratt'] and rw['bodyVis'] is False and rw['rbody'] is False
          and rw['tops'] == '#d93b44' and rw['roles'] >= 3 and rw['faceSkin'] == 1 and rw['calls'] <= 350, rw)

    # 라이벌 얼굴 따뜻한 톤(클로즈업) 회귀
    rw2 = pg.evaluate(r"""() => { const S=window.__SR; const o=S.opp(); const v=S.vrmState(); const c=v.rival.ctl;
      const yaw = o.athlete.root.rotation.y; const fx=Math.sin(yaw), fz=Math.cos(yaw);
      const h = c && c.head ? c.head : [o.x, 1.35, o.z];
      S.camAt(h[0] + fx*1.35, h[1] + 0.04, h[2] + fz*1.35, h[0], h[1] - 0.03, h[2], 24);
      return { rid:v.rival.id, tint:c&&c.mats&&c.mats.faceSkinTint, calls:S.info().calls }; }""")
    pg.wait_for_timeout(120)
    shot(pg, os.path.join(SCR, 'rival-close-390.png'))
    try:
        fw_r = face_warmth(os.path.join(SCR, 'rival-close-390.png'), (160, 320, 245, 430))
        check('R2 라이벌(하린·크림슨) 얼굴 톤 회귀 — rival %s · 얼굴 %s R−G %d · R−B %d · tint %s' % (rw2['rid'], fw_r['avg'], fw_r['rg'], fw_r['rb'], rw2['tint']),
              rw2['rid'] == 'harin' and rw2['tint'] == '#e0b49a' and fw_r['rg'] >= 18 and fw_r['rb'] >= 35, fw_r)
    except Exception as ex:
        check('R2 라이벌 얼굴 톤 회귀', False, str(ex)[:160])
    pg.evaluate("() => { const S=window.__SR; S.orbit(null); S.toMenu(); S.step(0.1); }")

    # ---------- B. 스프링 블로섬 코트 대비 유지 (390) ----------
    pg.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.save.keys = 60; S.ui.refreshMenu(); S.unlockCourt('blossom'); S.ui.refreshMenu();
      S.start({view:'3p'}); S.step(0.6); S.ui.hint(''); }""")
    pg.wait_for_timeout(140)
    shot(pg, os.path.join(SCR, 'blossom-390.png'))
    try:
        bc = blossom_contrast(os.path.join(SCR, 'blossom-390.png'))
        fl = bc['floor']
        check('B1 블로섬 코트 대비 유지(390) — 라인 %s vs 바닥 %s(%s) WCAG %.2f:1 (≥3.5) · 표본 %d · 세이지 계열' % (bc['line'], bc['floor'], bc['floorHex'], bc['ratio'], bc['n']),
              bc['ratio'] >= 3.5 and fl[1] > fl[0] + 20 and fl[1] > fl[2] + 10 and bc['n'] >= 300, bc)
    except Exception as ex:
        check('B1 블로섬 코트 대비 유지', False, str(ex)[:160])
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.courtSkin('gym'); S.ui.refreshMenu(); }")

    # ---------- F. 풋워크 ----------
    # F1. 사이드 샤세(시우 VRM): 간격 · 뱅크 · 이중 뱅크 제거 · VRM 발 정합
    pg.evaluate("""async () => { const S=window.__SR; S.toMenu(); S.step(0.1); await S.setAvatar('siwoo', {toast:false}); S.step(0.1);
      S.courtSkin('gym'); S.start({view:'3p'}); S.step(0.5); S.ui.hint(''); document.getElementById('hud').style.opacity='0';
      document.getElementById('menu').classList.add('hidden'); document.getElementById('app').classList.remove('menu-on');
      S.setupRally({ px: 0, pz: -2.6 }); S.step(0.1); }""")
    sbox = pg.evaluate("() => { const r = document.getElementById('stick').getBoundingClientRect(); return { x: r.x + r.width/2, y: r.y + r.height/2, w: r.width }; }")
    cx, cy, rng = sbox['x'], sbox['y'], sbox['w'] * 0.34
    STEP_JS = """() => { const S = window.__SR, b = S.body(); S.ff(1/60);
      const wp = (o) => { const v = b.root.position.clone(); o.getWorldPosition(v); return [+v.x.toFixed(3), +v.y.toFixed(3), +v.z.toFixed(3)]; };
      const c = S.vrmState().ctl; const st = S.state();
      let holder = null; b.root.traverse((o)=>{ if(o.name && o.name.indexOf('vrm-avatar-')===0) holder = o; });
      return { px:+st.p.x.toFixed(3), pz:+st.p.z.toFixed(3), bank:+b.bank.toFixed(3), rz:+b.body.rotation.z.toFixed(3), hRz: holder ? +holder.rotation.z.toFixed(3) : null,
        roll: c ? c.roll : null, vfL: c ? c.footL : null, vfR: c ? c.footR : null, aL: wp(b.legL.ankle), aR: wp(b.legR.ankle) }; }"""
    seq = []
    pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx + rng, cy, steps=2)
    for i in range(36): seq.append(pg.evaluate(STEP_JS))
    pg.mouse.up()
    for i in range(24): seq.append(pg.evaluate(STEP_JS))
    pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx - rng, cy, steps=2)
    for i in range(30): seq.append(pg.evaluate(STEP_JS))
    pg.mouse.up()
    for i in range(18): seq.append(pg.evaluate(STEP_JS))
    import math
    d2 = lambda a, b: math.hypot(a[0]-b[0], a[2]-b[2])
    seps = [d2(s['vfL'], s['vfR']) for s in seq if s['vfL'] and s['vfR']]
    devs = [max(d2(s['vfL'], s['aR']), d2(s['vfR'], s['aL'])) for s in seq if s['vfL'] and s['vfR']]
    banks = [abs(s['bank']) for s in seq]
    dbl = [abs((s['hRz'] or 0) - s['rz']) for s in seq]
    seps_s = sorted(seps)
    p90 = seps_s[int(len(seps_s) * 0.9)]
    check('F1 사이드 샤세(시우 VRM) — 발 간격 최대 %.2fm(≤1.10 · p90 %.2fm≤0.80) · 뱅크 최대 %.3f(≤0.17) · 홀더−몸통 rz 최대 %.3f(≤0.03) · VRM 발 vs Athlete 발 최대 %.3fm(≤0.17)' % (
        max(seps), p90, max(banks), max(dbl), max(devs)),
          max(seps) <= 1.10 and p90 <= 0.80 and max(banks) <= 0.175 and max(dbl) <= 0.03 and max(devs) <= 0.175, {'maxsep': round(max(seps), 3), 'p90': round(p90, 3), 'bank': max(banks), 'dbl': max(dbl), 'dev': round(max(devs), 3)})

    # F2. 225프레임 스텝 전환 스냅
    pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.2); S.setTrophy(120); S.start({ view: '3p' }); S.step(0.3);
      document.getElementById('menu').classList.add('hidden'); document.getElementById('app').classList.remove('menu-on');
      document.getElementById('scene').style.visibility = 'visible'; S.setupRally({ px: 0, pz: -2.6 }); S.ff(0.12); }""")
    SNAP_JS = """(n) => { const S = window.__SR; const b = S.body(); const out = [];
      for (let i = 0; i < n; i++) { S.ff(1 / 60); const g = S.legs(); const st = S.state();
        out.push({ hipL: g.hipL, hipR: g.hipR, kneeL: g.kneeL, kneeR: g.kneeR, spreadL: g.spreadL, spreadR: g.spreadR, step: g.step.kind, px: st.p.x, pz: st.p.z,
          ikMix: b.ikMix, w: b.ik.w, lunge: g.lunge }); }
      return out; }"""
    allseq = []
    pg.mouse.move(cx, cy); pg.mouse.down()
    pg.mouse.move(cx + rng, cy, steps=2); allseq += pg.evaluate(SNAP_JS, 45)
    pg.mouse.move(cx - rng, cy, steps=2); allseq += pg.evaluate(SNAP_JS, 45)
    pg.mouse.move(cx, cy - rng, steps=2); allseq += pg.evaluate(SNAP_JS, 45)
    pg.mouse.move(cx, cy + rng, steps=2); allseq += pg.evaluate(SNAP_JS, 45)
    pg.mouse.up(); allseq += pg.evaluate(SNAP_JS, 45)
    KEYS = ['hipL', 'hipR', 'kneeL', 'kneeR', 'spreadL', 'spreadR']
    tops = []
    for i in range(1, len(allseq)):
        d = max(abs(allseq[i][k] - allseq[i - 1][k]) for k in KEYS) * 57.2958
        tops.append((round(d, 2), i, allseq[i]['step']))
    tops.sort(reverse=True)
    kinds = sorted(set(s['step'] for s in allseq))
    span = (round(max(s['px'] for s in allseq) - min(s['px'] for s in allseq), 2), round(max(s['pz'] for s in allseq) - min(s['pz'] for s in allseq), 2))
    check('F2 225프레임 스텝 전환 스냅 — 최대 %.1f°/f(≤14.6) · 전환 스텝 %s · 이동 폭 %s m' % (tops[0][0], '/'.join(kinds), span),
          tops[0][0] <= 14.6 and len(kinds) >= 3 and span[0] >= 1.0 and len(allseq) == 225, {'top': tops[:4], 'kinds': kinds, 'span': span})

    # F3. 스트로크 4종 스윙 + 복귀
    REC = """(n) => { const S=window.__SR, b=S.body(); const out=[];
      for (let i=0;i<n;i++){ S.ff(1/60); const g=S.legs(); const st=S.state();
        const wp=(o)=>{ const v=b.root.position.clone(); o.getWorldPosition(v); return [+v.x.toFixed(3),+v.y.toFixed(3),+v.z.toFixed(3)]; };
        const c=S.vrmState().ctl;
        out.push({ hipL:g.hipL, hipR:g.hipR, kneeL:g.kneeL, kneeR:g.kneeR, spreadL:g.spreadL, spreadR:g.spreadR, step:g.step.kind,
          aL:wp(b.legL.ankle), aR:wp(b.legR.ankle), vfL: c?c.footL:null, vfR: c?c.footR:null,
          hits: (S.G.matchStats&&S.G.matchStats.hits)||0, last: S.lastShot().type }); }
      return out; }"""
    strokes = []
    for nm, o, dirn, pw in [
        ('smash', dict(x=0.10, y=1.90, z=-4.40, vx=0, vy=-1.6, vz=-1.2, px=0.10, pz=-4.20), 'down', 0.92),
        ('clear', dict(x=0.10, y=2.10, z=-4.30, vx=0, vy=-1.2, vz=-1.4, px=0.10, pz=-4.10), 'up', 0.80),
        ('drop',  dict(x=0.10, y=2.00, z=-4.10, vx=0, vy=-1.2, vz=-1.4, px=0.10, pz=-3.90), 'down', 0.30),
        ('under', dict(x=0.05, y=0.55, z=-4.40, vx=0, vy=1.4, vz=-0.6, px=0.05, pz=-4.30), 'up', 0.55),
    ]:
        o['from'] = 'ai'
        pg.evaluate("""(o) => { const S=window.__SR; S.toMenu(); S.step(0.05); S.start({view:'3p'}); S.step(0.35); S.ui.hint('');
          S.setupRally(o); S.ff(0.05); }""", o)
        pg.evaluate("([d,p]) => { window.__SR.gesture(d, p, {}); }", [dirn, pw])
        sq = pg.evaluate(REC, 72)
        mx = 0
        for i in range(1, len(sq)):
            dd = max(abs(sq[i][k] - sq[i-1][k]) for k in KEYS) * 57.2958
            if dd > mx: mx = dd
        sep = max((math.hypot(s['vfL'][0]-s['vfR'][0], s['vfL'][2]-s['vfR'][2]) for s in sq if s['vfL']), default=0)
        dev = max((max(math.hypot(s['vfL'][0]-s['aR'][0], s['vfL'][2]-s['aR'][2]), math.hypot(s['vfR'][0]-s['aL'][0], s['vfR'][2]-s['aL'][2])) for s in sq if s['vfL']), default=0)
        strokes.append((nm, round(mx, 1), round(sep, 2), round(dev, 3), sq[-1]['hits'], sq[-1]['last']))
    ok_s = all(mx <= 15.0 and sep <= 1.10 and dev <= 0.20 and hit >= 1 for (_, mx, sep, dev, hit, _l) in strokes)
    check('F3 스트로크 4종(스매시·클리어·드롭·언더) 72프레임 — ' + ' · '.join('%s 스냅 %.1f°/f·간격 %.2fm·VRM발차 %.3f·적중 %d' % (n, mx, sp, dv, h) for (n, mx, sp, dv, h, _l) in strokes),
          ok_s, {'rows': strokes})

    # F4. 대각선·런지·후퇴 315프레임 (v1.28.76: 리미터 실동작 + ikMix 램프 → ≤ 14.6°/f)
    pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.2); S.setTrophy(120); S.start({ view: '3p' }); S.step(0.3);
      document.getElementById('menu').classList.add('hidden'); document.getElementById('app').classList.remove('menu-on');
      document.getElementById('scene').style.visibility = 'visible'; S.setupRally({ px: 0, pz: -2.6 }); S.ff(0.12); }""")
    allseq2 = []
    pg.mouse.move(cx, cy); pg.mouse.down()
    pg.mouse.move(cx + rng, cy, steps=2); allseq2 += pg.evaluate(SNAP_JS, 45)
    pg.mouse.move(cx - rng, cy, steps=2); allseq2 += pg.evaluate(SNAP_JS, 45)
    pg.mouse.move(cx + rng*0.7, cy - rng*0.7, steps=2); allseq2 += pg.evaluate(SNAP_JS, 45)
    pg.mouse.move(cx - rng*0.7, cy - rng*0.7, steps=2); allseq2 += pg.evaluate(SNAP_JS, 45)
    pg.mouse.move(cx, cy - rng, steps=2); allseq2 += pg.evaluate(SNAP_JS, 45)
    pg.mouse.move(cx, cy + rng, steps=2); allseq2 += pg.evaluate(SNAP_JS, 45)
    pg.mouse.up(); allseq2 += pg.evaluate(SNAP_JS, 45)
    tops2 = []
    for i in range(1, len(allseq2)):
        dd = max(abs(allseq2[i][k] - allseq2[i - 1][k]) for k in KEYS) * 57.2958
        tops2.append((round(dd, 2), i, allseq2[i]['step']))
    tops2.sort(reverse=True)
    kinds2 = sorted(set(s['step'] for s in allseq2))
    span2 = (round(max(s['px'] for s in allseq2) - min(s['px'] for s in allseq2), 2), round(max(s['pz'] for s in allseq2) - min(s['pz'] for s in allseq2), 2))
    n_lunge = sum(1 for s in allseq2 if s['step'] == 'lunge')
    check('F4 대각선·런지·후퇴 %d프레임 — 최대 스냅 %.1f°/f(≤14.6 · v1.28.75 실측 26.9) · 스텝 %s · 런지 %d프레임 · 이동 폭 %s m' % (
        len(allseq2), tops2[0][0], '/'.join(kinds2), n_lunge, span2),
          tops2[0][0] <= 14.6 and len(allseq2) >= 250 and span2[0] >= 1.0 and span2[1] >= 1.0, {'top': tops2[:4], 'kinds': kinds2, 'lunge': n_lunge, 'span': span2, 'n': len(allseq2)})

    # F5. 대각선 추격 → 런지 진입 스무딩(전위·대각·가이드 nearBall 3종) — lunge 진입 프레임만 따로 집계
    LUNGE_REC = """(n) => { const S = window.__SR; const b = S.body(); const out = [];
      for (let i = 0; i < n; i++) { S.ff(1 / 60); const g = S.legs(); const st = S.state();
        out.push({ hipL: g.hipL, hipR: g.hipR, kneeL: g.kneeL, kneeR: g.kneeR, spreadL: g.spreadL, spreadR: g.spreadR, step: g.step.kind,
          ikMix: b.ikMix, w: b.ik.w, lunge: g.lunge, drop: b._ikDropT == null ? null : b._ikDropT }); }
      return out; }"""
    lunge_max = 0
    lunge_rows = []
    for sc, setup, moves in [
        ('전위_diag', dict(px=0, pz=-1.55, x=1.2, y=0.9, z=-1.1, vx=0, vy=-0.6, vz=0.2),
         [(1, 0.70, -0.70, 40), (-1, 0.70, -0.70, 40), (1, 0, 0, 40)]),
        ('가이드_near', dict(px=0, pz=-2.3, x=0.65, y=1.25, z=-1.35, vx=0, vy=-1.4, vz=-0.4),
         [(1, 0, 0, 16), (-1, 0, 0, 18), (1, 0.55, -0.55, 30)]),
    ]:
        pg.evaluate("""(o) => { const S = window.__SR; S.toMenu(); S.step(0.15); S.setTrophy(120); S.start({view:'3p'}); S.step(0.35); S.ui.hint('');
          document.getElementById('menu').classList.add('hidden'); document.getElementById('app').classList.remove('menu-on');
          document.getElementById('scene').style.visibility = 'visible'; S.setupRally(o); S.ff(0.05); }""", setup)
        s2 = []
        pg.mouse.move(cx, cy); pg.mouse.down()
        for sx, dx, dy, n in moves:
            pg.mouse.move(cx + sx * rng * (dx if dx else 0.70), cy + dy * rng, steps=2)
            s2 += pg.evaluate(LUNGE_REC, n)
        pg.mouse.up(); s2 += pg.evaluate(LUNGE_REC, 20)
        mx = 0; mi = 0
        for i in range(1, len(s2)):
            dd = max(abs(s2[i][k] - s2[i - 1][k]) for k in KEYS) * 57.2958
            if dd > mx: mx, mi = dd, i
        nl = sum(1 for s in s2 if s['step'] == 'lunge')
        # lunge 진입 전환 프레임(직전 프레임이 lunge 아님 → lunge) 의 스냅
        entry = [round(max(abs(s2[i][k] - s2[i - 1][k]) for k in KEYS) * 57.2958, 1) for i in range(1, len(s2)) if s2[i]['step'] == 'lunge' and s2[i - 1]['step'] != 'lunge']
        lunge_rows.append((sc, round(mx, 1), mi, s2[mi]['step'], nl, entry[:3]))
        lunge_max = max(lunge_max, mx)
    check('F5 대각선 추격→런지 진입 스무딩 2종 — ' + ' · '.join('%s 최대 %.1f°/f(f%d %s) 런지 %d프레임 진입 %s' % (sc, mx, mi, st, nl, ent) for (sc, mx, mi, st, nl, ent) in lunge_rows) + ' (≤14.6 · v1.28.75 26.9°/f)',
          lunge_max <= 14.6 and all(nl >= 10 for (_, _, _, _, nl, _) in lunge_rows), {'rows': lunge_rows})

    check('Q2 메인 390 콘솔 오류 0', len(err_filter(errs)) == 0, err_filter(errs)[:5])

    # ---------- 320×568 ----------
    errs3 = []
    reqs3 = []
    ctx3, pg3 = new_page(br, BASE, 320, 568, errs=errs3, vrm_track=reqs3)
    pg3.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.1); for (let i=0;i<12;i++) S.step(1/30); }""")
    pg3.wait_for_timeout(140)
    pg3.evaluate("""() => { const S=window.__SR; for (let i=0;i<24;i++) S.step(1/30); }""")
    pg3.wait_for_timeout(120)
    lp3 = pg3.evaluate(r"""() => { const S=window.__SR; const lc=S.G.lobbyCam; const v=S.vrmState(); const ht=[], hp=[], pm=[];
      for (let i=0;i<50;i++){ S.step(1/30); const m=S.menuProj(); if (m.vrm){ ht.push(+m.vrm.headTop.y.toFixed(1)); hp.push(+m.vrm.hip.y.toFixed(1)); pm.push(lc.pxPerM); } }
      ht.sort((a,b)=>a-b); hp.sort((a,b)=>a-b); pm.sort((a,b)=>a-b);
      return { avatar:S.avatar(), status:v.status, span:lc.span, band:lc.band, headMed:ht[25], headMin:ht[0], headMax:ht[ht.length-1], hipMed:hp[25], pxMed:pm[25], calls:S.info().calls,
        sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    shot(pg3, os.path.join(SCR, 'lobby-default-320.png'))
    aud3 = pg3.evaluate(AUDIT_JS)
    check('N6 신규 유저 320 시우 로비 — avatar %s · VRM %s · span %s · 머리끝 중앙 y%.1f(호흡 %.1f~%.1f · 띠 %d~%d) · 골반 y%.1f · px/m %.0f · 드로우콜 %d · 넘침 %d/%d · 잘림 %d · 저대비 %d · 8px 미만 %d' % (
        lp3['avatar'], lp3['status'], lp3['span'], lp3['headMed'], lp3['headMin'], lp3['headMax'], lp3['band']['top'], lp3['band']['bottom'], lp3['hipMed'], lp3['pxMed'], lp3['calls'],
        aud3['sw'], aud3['cw'], len(aud3['clipped']), len(aud3['lowc']), len(aud3['tiny'])),
          lp3['avatar'] == 'siwoo' and lp3['status'] == 'ready' and lp3['span'] in ('hip', 'full')
          and lp3['band']['top'] - 2 <= lp3['headMed'] <= lp3['band']['top'] + 14
          and lp3['headMin'] >= lp3['band']['top'] - 18 and lp3['headMax'] <= lp3['band']['top'] + 20
          and lp3['band']['bottom'] - 12 <= lp3['hipMed'] <= lp3['band']['bottom'] + 14
          and aud3['sw'] <= aud3['cw'] and len(aud3['clipped']) == 0 and len(aud3['lowc']) == 0 and len(aud3['tiny']) == 0 and lp3['calls'] <= 350,
          {'band': lp3['band'], 'lp': lp3, 'aud': aud3['clipped'][:2] + aud3['lowc'][:2] + aud3['tiny'][:2]})

    # 320 가방 캐릭터 2톱 카드
    pg3.evaluate("""() => { const S=window.__SR; S.step(0.1); S.ui.showPane('bag'); S.ui.bagMainTab='court'; S.ui.renderBag(); S.step(0.03); }""")
    pg3.wait_for_timeout(160)
    try:
        pg3.wait_for_function("() => [...document.querySelectorAll('#bag-panel-court .avatar-grid img')].every(i => i.complete && i.naturalWidth > 0)", timeout=6000)
    except Exception:
        pass
    pg3.wait_for_timeout(80)
    bg3 = pg3.evaluate(r"""() => { const S=window.__SR; const cards=[...document.querySelectorAll('#bag-panel-court .avatar-grid .av-card')].map(e=>{ const b=e.getBoundingClientRect(); const img=e.querySelector('img'); return { id:e.dataset.avatar, x:Math.round(b.x), y:Math.round(b.y), w:Math.round(b.width), h:Math.round(b.height), r:Math.round(b.right), ok: img?(img.complete && img.naturalWidth>0):false }; });
      const legacy=[...document.querySelectorAll('#bag-panel-court [data-gender], #bag-panel-court [data-avatar="m"], #bag-panel-court [data-avatar="f"]')].length;
      return { n:cards.length, cards, legacy, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth }; }""")
    shot(pg3, os.path.join(OUT, 'v12876-bag-2chars-320.png'))
    aud3b = pg3.evaluate(AUDIT_JS)
    check('G3 가방 캐릭터 2톱 카드(320) — 카드 %d장 %s · 2열(%dx%d · 2번째 x%d r%d≤%d) · 구형 m/f %d · 넘침 %d/%d · 잘림 %d · 저대비 %d · 8px 미만 %d' % (
        bg3['n'], [c['id'] for c in bg3['cards']], bg3['cards'][0]['w'] if bg3['n'] else 0, bg3['cards'][0]['h'] if bg3['n'] else 0,
        bg3['cards'][1]['x'] if bg3['n'] > 1 else -1, bg3['cards'][-1]['r'] if bg3['n'] else -1, bg3['cw'], bg3['legacy'],
        aud3b['sw'], aud3b['cw'], len(aud3b['clipped']), len(aud3b['lowc']), len(aud3b['tiny'])),
          bg3['n'] == 2 and [c['id'] for c in bg3['cards']] == ['siwoo', 'harin'] and bg3['legacy'] == 0
          and bg3['cards'][0]['y'] == bg3['cards'][1]['y'] and bg3['cards'][0]['r'] <= bg3['cards'][1]['x']
          and bg3['cards'][1]['r'] <= bg3['cw'] and all(c['ok'] for c in bg3['cards'])
          and aud3b['sw'] <= aud3b['cw'] and len(aud3b['clipped']) == 0 and len(aud3b['lowc']) == 0 and len(aud3b['tiny']) == 0,
          {'cards': bg3['cards'], 'aud': aud3b['clipped'][:2] + aud3b['lowc'][:2] + aud3b['tiny'][:2]})

    # 320 블로섬 대비 유지
    pg3.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.save.keys = 60; S.ui.refreshMenu(); S.unlockCourt('blossom'); S.ui.refreshMenu();
      S.start({view:'3p'}); S.step(0.6); S.ui.hint(''); }""")
    pg3.wait_for_timeout(140)
    shot(pg3, os.path.join(SCR, 'blossom-320.png'))
    try:
        bc3 = blossom_contrast(os.path.join(SCR, 'blossom-320.png'))
        fl3 = bc3['floor']
        check('B2 블로섬 코트 대비 유지(320) — 라인 %s vs 바닥 %s(%s) WCAG %.2f:1 (≥3.5) · 표본 %d' % (bc3['line'], bc3['floor'], bc3['floorHex'], bc3['ratio'], bc3['n']),
              bc3['ratio'] >= 3.5 and fl3[1] > fl3[0] + 20 and bc3['n'] >= 150, bc3)
    except Exception as ex:
        check('B2 블로섬 코트 대비 유지(320)', False, str(ex)[:160])
    check('Q3 320 콘솔 오류 0', len(err_filter(errs3)) == 0, err_filter(errs3)[:4])
    ctx3.close()

    # ---------- M. 기존 세이브 마이그레이션 ----------
    mig_cases = [
        ('m→siwoo', {'avatar': 'm', 'playerGender': 'male', 'coins': 777}, 'siwoo', 'male', 'siwoo.vrm'),
        ('f→harin', {'avatar': 'f', 'playerGender': 'female', 'coins': 778}, 'harin', 'female', 'harin.vrm'),
        ('미설정(남)→siwoo', {'playerGender': 'male', 'coins': 779}, 'siwoo', 'male', 'siwoo.vrm'),
        ('미설정(여)→harin', {'playerGender': 'female', 'coins': 780}, 'harin', 'female', 'harin.vrm'),
        ('siwoo 유지', {'avatar': 'siwoo', 'coins': 781}, 'siwoo', 'male', 'siwoo.vrm'),
        ('harin 유지', {'avatar': 'harin', 'coins': 782}, 'harin', 'female', 'harin.vrm'),
    ]
    mig_rows = []
    mig_ok = True
    for label, raw_obj, want_av, want_g, want_vrm in mig_cases:
        raw = json.dumps(raw_obj, ensure_ascii=True)
        init = "try { localStorage.setItem('%s', %s); } catch (e) {}" % (SAVE_KEY, json.dumps(raw))
        e_m = []
        rq_m = []
        c_m, p_m = new_page(br, BASE, 390, 844, errs=e_m, vrm_track=rq_m, init_js=init)
        res_m = p_m.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.08);
          const persisted0 = S.save.avatar; S.setTrophy(S.save.trophy); const raw = localStorage.getItem('%s'); const js = raw ? JSON.parse(raw) : null;
          return { av:S.avatar(), saveAv:S.save.avatar, pg:S.save.playerGender, coins:S.save.coins, migrated: !!(S.save.flags && S.save.flags.avatar76Migrated), stored: js && js.avatar, storedPg: js && js.playerGender }; }""" % SAVE_KEY)
        names = [u.split('/')[-1].split('?')[0] for u in vrm_reqs(rq_m)]
        ok = (res_m['av'] == want_av and res_m['saveAv'] == want_av and res_m['pg'] == want_g and res_m['coins'] == raw_obj.get('coins')
              and res_m['stored'] == want_av and res_m['storedPg'] == want_g and names.count(want_vrm) == 1
              and (want_vrm == 'siwoo.vrm' and 'harin.vrm' not in names or want_vrm == 'harin.vrm' and 'siwoo.vrm' not in names)
              and len(err_filter(e_m)) == 0)
        mig_ok = mig_ok and ok
        mig_rows.append({'case': label, 'ok': ok, 'av': res_m['av'], 'pg': res_m['pg'], 'stored': res_m['stored'], 'vrm': names, 'migrated': res_m['migrated'], 'coins': res_m['coins']})
        c_m.close()
    check('M1 기존 세이브 마이그레이션 %d종 — ' % len(mig_cases) + ' · '.join('%s:%s→%s' % (r['case'], 'OK' if r['ok'] else 'FAIL', r['av']) for r in mig_rows),
          mig_ok, mig_rows)

    # ---------- I. 캡처 시트 ----------
    try:
        from PIL import Image, ImageDraw, ImageFont
        try:
            fn = ImageFont.truetype('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', 15)
        except Exception:
            fn = ImageFont.load_default()
        a = Image.open(os.path.join(OUT, 'v12876-lobby-default-siwoo-390.png')).convert('RGB')
        b_ = Image.open(os.path.join(OUT, 'v12876-bag-2chars-390.png')).convert('RGB')
        c_ = Image.open(os.path.join(OUT, 'v12876-ingame-duo-390.png')).convert('RGB')
        sheet = Image.new('RGB', (390 * 3 + 12, 844 + 28), (8, 22, 18)); d = ImageDraw.Draw(sheet)
        sheet.paste(a, (2, 24)); sheet.paste(b_, (398, 24)); sheet.paste(c_, (794, 24))
        d.text((8, 5), 'v1.28.76 default siwoo lobby', fill=(200, 255, 150))
        d.text((404, 5), 'bag: siwoo/harin 2 cards', fill=(200, 255, 150))
        d.text((800, 5), 'default match: siwoo vs rival harin (crimson)', fill=(200, 255, 150))
        sheet.save(os.path.join(OUT, 'v12876-two-top-sheet.png'))
        ok_sheet = os.path.getsize(os.path.join(OUT, 'v12876-two-top-sheet.png')) > 100000
    except Exception as ex:
        ok_sheet = False; print('sheet err', ex)
    check('I1 2톱 승격 3컷 시트 v12876-two-top-sheet.png 저장', ok_sheet, None)

    # ---------- 라이브 브라우저 ----------
    if args.live:
        errsL = []
        reqsL = []
        ctxL, pgL = new_page(br, LIVE_MAIN + '?nocache=12876&test=1', 390, 844, errs=errsL, vrm_track=reqsL)
        pgL.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.ui.refreshMenu(); for (let i=0;i<24;i++) S.step(1/30); }")
        pgL.wait_for_timeout(140)
        rL = pgL.evaluate("""async () => { const S=window.__SR; const foot = (document.querySelector('.m-foot') || {}).textContent;
          const v0 = S.vrmState(); const mp = S.menuProj(); const lc = S.G.lobbyCam;
          const out0 = { foot, avatar:S.avatar(), saveAv:S.save.avatar, status:v0.status, attached:!!v0.ctl, span:lc.span, pxPerM:lc.pxPerM,
            ht: mp.vrm && mp.vrm.headTop, ft: mp.vrm && mp.vrm.foot, band: lc.band, calls:S.info().calls, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth };
          S.toMenu(); S.step(0.1); S.ui.showPane('bag'); S.ui.bagMainTab='court'; S.ui.renderBag();
          out0.cards = [...document.querySelectorAll('#bag-panel-court .avatar-grid .av-card')].map(e=>e.dataset.avatar);
          out0.legacy = document.querySelectorAll('#bag-panel-court [data-gender]').length;
          S.ui.showPane('play'); S.start({view:'3p'}); S.step(0.25);
          return out0; }""")
        try:
            pgL.wait_for_function("() => { const v = window.__SR.vrmState(); return v.status === 'ready' && (v.rival.status === 'ready' || v.rival.status === 'error'); }", timeout=45000)
        except Exception:
            pass
        rL2 = pgL.evaluate("() => { const S=window.__SR; S.step(0.2); const v=S.vrmState(); return { rivalWant:v.rival.want, rivalId:v.rival.id, rivalStat:v.rival.status, calls:S.info().calls }; }")
        shot(pgL, os.path.join(SCR, 'live-main-390.png'))
        check('K3 라이브 메인 v%s — footer · 신규 기본 %s(%s·attached %s) · 로비 span %s · px/m %.0f · 머리끝 y%.0f · 발 y%.0f · 가방 카드 %s(legacy %d) · AI 라이벌 %s %s · 드로우콜 %d · 넘침 %d/%d' % (
            VER, rL['avatar'], rL['status'], rL['attached'], rL['span'], rL['pxPerM'], (rL['ht'] or {}).get('y', -1), (rL['ft'] or {}).get('y', -1), rL['cards'], rL['legacy'],
            rL2['rivalId'], rL2['rivalStat'], rL2['calls'], rL['sw'], rL['cw']),
              ('v' + VER) in rL['foot'] and rL['avatar'] == 'siwoo' and rL['status'] == 'ready' and rL['attached']
              and rL['span'] == 'full' and rL['pxPerM'] >= 200
              and rL['band']['top'] - 6 <= (rL['ht'] or {}).get('y', 999) <= rL['band']['top'] + 14
              and rL['band']['bottom'] - 10 <= (rL['ft'] or {}).get('y', -1) <= rL['band']['bottom'] + 12
              and rL['cards'] == ['siwoo', 'harin'] and rL['legacy'] == 0
              and rL2['rivalId'] == 'harin' and rL2['rivalStat'] == 'ready' and rL['calls'] <= 350 and rL['sw'] <= rL['cw'], {'rL': rL, 'rL2': rL2})
        check('K3b 라이브 메인 콘솔 오류 0', len(err_filter(errsL)) == 0, err_filter(errsL)[:4])
        ctxL.close()

        errsS = []
        reqsS = []
        ctxS, pgS = new_page(br, LIVE_CS + '?nocache=12876&test=1', 390, 844, errs=errsS, vrm_track=reqsS)
        rS = pgS.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.1); for (let i=0;i<20;i++) S.step(1/30);
          const foot = (document.querySelector('.m-foot') || {}).textContent; const v = S.vrmState(); const mp = S.menuProj(); const lc = S.G.lobbyCam;
          S.ui.showPane('bag'); S.ui.bagMainTab='court'; S.ui.renderBag();
          const cards = [...document.querySelectorAll('#bag-panel-court .avatar-grid .av-card')].map(e=>e.dataset.avatar);
          return { foot, avatar:S.avatar(), status:v.status, faceSkin: v.ctl && v.ctl.mats.faceSkin, span:lc.span, pxPerM:lc.pxPerM, ht: mp.vrm && mp.vrm.headTop, cards, calls:S.info().calls,
            sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
        shot(pgS, os.path.join(SCR, 'live-cs-390.png'))
        check('K4 라이브 /court-smash/ v%s — footer · 기본 %s VRM %s(faceSkin %s) · 로비 span %s · px/m %.0f · 머리끝 y%.0f · 카드 %s · 드로우콜 %d · 넘침 %d/%d' % (
            VER, rS['avatar'], rS['status'], rS['faceSkin'], rS['span'], rS['pxPerM'], (rS['ht'] or {}).get('y', -1), rS['cards'], rS['calls'], rS['sw'], rS['cw']),
              ('v' + VER) in rS['foot'] and rS['avatar'] == 'siwoo' and rS['status'] == 'ready' and rS['faceSkin'] == 1 and rS['span'] == 'full' and rS['pxPerM'] >= 200
              and rS['cards'] == ['siwoo', 'harin'] and rS['calls'] <= 350 and rS['sw'] <= rS['cw'], rS)
        check('K4b 라이브 /court-smash/ 콘솔 오류 0', len(err_filter(errsS)) == 0, err_filter(errsS)[:4])
        ctxS.close()

    br.close()

# 필수 캡처
want = ['v12876-lobby-default-siwoo-390.png', 'v12876-bag-2chars-390.png', 'v12876-ingame-duo-390.png', 'v12876-bag-2chars-320.png']
sz = {f: (os.path.getsize(os.path.join(OUT, f)) if os.path.exists(os.path.join(OUT, f)) else 0) for f in want}
check('I2 필수 캡처 4종 /workspace/downloads 저장 (>5KB)', all(v > 5000 for v in sz.values()), sz)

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
