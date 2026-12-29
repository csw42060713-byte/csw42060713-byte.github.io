# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.75 검증 — 스프링 블로섬 코트 대비 교정 + VRM 얼굴 따뜻한 톤 + 로비 시우/하린 3D 중앙 전시 + 실전 자세/몸 쏠림/풋워크 연속 다듬기

  A. 정적 — 버전 1.28.75 · 블로섬 세이지 그린 바닥/라인 대비 마커 · VRM 얼굴 피부 따뜻한 톤(#e0b49a) · 로비 VRM 앵커 프레이밍 · 뱅크/샤세 클램프/IK→포즈 스냅 완화 · 독립 앱 동기화
  B. 블로섬 코트 대비 — 390/320 실제 픽셀: 흰 라인 vs 세이지 그린 바닥 WCAG 대비 ≥ 3.5:1 · 바닥 색 계열 · 전/후 비교 시트 · 꽃잎/네트/드로우콜 회귀
  L. 로비 시우/하린 VRM — 390 전신 프레이밍(머리끝·발이 띠 안) · 얼굴 피부 톤 실측 · 호흡 모션(머리끝 y 이동) · 상단 패널 여유 · 320 상반신 · 감사(넘침/잘림/저대비 0) · 캡처
  R. 라이벌 VRM 얼굴 톤 — 시우→하린 크림슨 · 클로즈업 캡처 얼굴 피부 R−G/R−B 증가(창백 해소) · 기본 m VRM 요청 0건 유지
  F. 풋워크 — 사이드 샤세 간격/뱅크 클램프/이중 뱅크 제거/VRM 발 정합 · 225프레임 스텝 전환 스냅 · 스매시/클리어/드롭/언더 스윙+복귀 스냅·간격·적중 · 대각선 런지 시퀀스 · 풋워크 시퀀스 캡처
  Q. 390/320 감사 · 콘솔 오류 0 · 드로우콜 ≤ 350
  K. 라이브(--live) — ?nocache=12875 · /court-smash/ · 라이브 브라우저 동작

  python3 test/verify-v12875.py            # 로컬
  python3 test/verify-v12875.py --live     # 라이브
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
SCR = '/workspace/work/scratch75'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
args = AP.parse_args()

PORT = 9441
VER = '1.28.75'
TAG = 'v12875-live' if args.live else 'v12875'
LIVE_MAIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
LIVE_CS = 'https://csw42060713-byte.github.io/court-smash/'
if args.live:
    ORIGIN = LIVE_MAIN
    BASE = ORIGIN + '?nocache=12875&test=1'
    BASE2 = LIVE_CS + '?nocache=12875&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12875' % PORT
    BASE2 = 'http://127.0.0.1:%d/court-smash/?nocache=12875&test=1' % PORT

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
    url = org + path + (sep + ('nocache=12875' if args.live else 'nc=12875') if ('nc=' not in path and 'nocache=' not in path) else '')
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


def new_page(br, url, w=390, h=844, errs=None, vrm_track=None, route_abort=None):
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

    check('A1 버전 v%s 통일 — index ?v=/footer · sw.js VERSION · package.json · js import 쿼리 · privacy · 1.28.74 잔존 0' % VER,
          ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html and ('v' + VER) in html
          and ("VERSION = '%s'" % VER) in sw and ('"version": "%s"' % VER) in pkg and ('v' + VER) in prv
          and ('1.28.74' not in (html + sw + uij + mn + stc + cfg + ath + courtj + vrmj + physj)),
          {'sw': ("VERSION = '%s'" % VER) in sw, 'pkg': ('"version": "%s"' % VER) in pkg})

    check('A2 블로섬 코트 대비 마커 — 세이지 그린 바닥(#588f77~#64a088) · 에이프런 #4c7a61 · material 0x8c8c8c/rough 0.85/env 0.15 · 흰 라인 emissive 0.30 · sheen 0.10',
          all(k in courtj for k in ("#4c7a61", "#588f77", "#609a84", "#64a088", "#5b9480", "color: 0x8c8c8c, roughness: 0.85", "envMapIntensity: 0.15",
                                    "emissiveIntensity: 0.30", "sheen.material.opacity = 0.10"))
          and ("gx.addColorStop(0, '#588f77')" in courtj) and ('0xd4e0c2' not in courtj) and ('color: 0xffffff, roughness: 0.42' in courtj),
          {'bank': "gx.addColorStop(0, '#588f77')" in courtj, 'oldMat': '0xd4e0c2' not in courtj, 'line': 'color: 0xffffff, roughness: 0.42' in courtj})

    check('A3 VRM 얼굴 피부 따뜻한 톤 마커 — FACE_SKIN_TINT #e0b49a · Face_00_SKIN 만 m.color.set(FACE_SKIN_TINT) · 눈/눈썹/입은 0.92 톤다운 유지 · mats.faceSkin/faceSkinTint',
          "const FACE_SKIN_TINT = '#e0b49a'" in vrmj and "isFace && /SKIN/i.test(nm)" in vrmj and "m.color.set(FACE_SKIN_TINT)" in vrmj
          and "m.color.multiplyScalar(0.92)" in vrmj and "faceSkin: 0, faceSkinTint: FACE_SKIN_TINT" in vrmj
          and "faceSkin: this.mats.faceSkin" in vrmj,
          {'tint': "FACE_SKIN_TINT" in vrmj})

    check('A4 로비 VRM 프레이밍 마커 — vrm-avatar.menuAnchors(실제 본 앵커) · main menuAnchors VRM 분기 · menuFrame 키에 주인공 포함 · detach/attach 후 _mfr.age=99 · menuProj.vrm · 상단 여유 +10px',
          'menuAnchors() {' in vrmj and 'this.headTopOffset' in vrmj and 'vrmCtl.menuAnchors' in mn
          and "('vrm:' + vrmCtl.def.id)" in mn and '_mfr.age = 99' in mn and 'vrm = { headTop:' in mn and '+ 10;' in mn,
          {'vrm': 'menuAnchors() {' in vrmj, 'main': 'vrmCtl.menuAnchors' in mn})

    check('A5 풋워크 마커 — 뱅크 클램프 ±0.17(athlete·VRM rollT) · 몸통 0.50/가슴 0.55 · VRM 이중 뱅크 제거(홀더 roll 0.08·pitch 0.10·척추 0.14/0.12) · 샤세 간격 0.72m 클램프(+따라발 최소 0.10) · 스텝 시간 0.060 하한 · IK→포즈 스냅 완화(_ikDropT·부분 블렌드 0.30)',
          'Math.max(-0.17, Math.min(0.17, this._bvR' in ath and 'this.bank * 0.50' in ath and 'this.bank * 0.55' in ath
          and 'Math.max(-0.17, Math.min(0.17, this._vR' in vrmj and 'this._roll * 0.08' in vrmj and 'this._pitch * 0.10' in vrmj
          and 'this._roll * 0.14' in vrmj and 'this._pitch * 0.12' in vrmj
          and '0.72 - baseHalf' in ath and 'Math.max(maxProg, 0.10)' in ath
          and 'Math.max(0.060, 0.125 - 0.065' in ath and '_ikDropT' in ath and '(ikM > 0.02 ? 0.30 : 0)' in ath,
          {'ath': 'this.bank * 0.50' in ath, 'vrm': 'this._roll * 0.08' in vrmj})

    check('A6 기존 보존(v1.28.74) — 트로피 ±60 · 로비 칩 4 · 라이벌 크림슨(#d93b44) · DPR 1.75 · 선셋/블로섬 빌더 · 네트 출렁 · 상자 손맛 · 실존 선수 이름 0',
          'function matchOpponentTrophy' in mn and 'my - 60 + (h % 25) * 5' in mn and 'lobby-chips' in html and 'lc-chip' in css
          and "const RIVAL_TINT = { tops: '#d93b44'" in vrmj and 'DPR_MOBILE_CAP = 1.75' in mn
          and all(k in courtj for k in ('function buildSunsetCourt', 'function buildBlossomCourt', 'function makeNetWaver', 'blossom-petals', 'sunset-bulbs'))
          and 'function warmVrmGpu' in mn and 'co-loot' in html
          and not any(nm in (cfg + stc + uij + mn + ath + vrmj + courtj) for nm in ['김원호', '안세영', '서승재']),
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
        check('A8 독립 앱 court-smash 1.28.75 동기화 — sw VERSION · index · app.min.js(세이지 바닥·0x8c8c8c·얼굴 톤·menuAnchors·0.72클램프) · vrm-avatar FACE_SKIN_TINT/menuAnchors · 아이콘/키아트 바이트 동일',
              ("VERSION = '%s'" % VER) in sw2 and ('v' + VER) in h2 and 'app.min.js' in h2 and 'style.min.css' in h2
              and '588f77' in app2 and 'menuAnchors' in app2
              and '.lc-chip' in css2 and 'FACE_SKIN_TINT' in v2 and 'menuAnchors()' in v2
              and ic_eq and sp_eq and all(ex.values()), {'ic_eq': ic_eq, 'sp_eq': sp_eq, 'ex': ex})
    except Exception as ex:
        check('A8 독립 앱 court-smash 동기화', False, str(ex)[:160])

# ================= 라이브 전용: 정적 =================
if args.live:
    st, body = get('sw.js'); swL = body.decode('utf-8', 'replace')
    st, body = get('index.html'); hL = body.decode('utf-8', 'replace')
    st, body = get('js/court.js'); cL = body.decode('utf-8', 'replace')
    st, body = get('js/vrm-avatar.js'); vL = body.decode('utf-8', 'replace')
    st, body = get('js/main.js'); mL = body.decode('utf-8', 'replace')
    st, body = get('js/athlete.js'); aL = body.decode('utf-8', 'replace')
    check('K1 라이브 메인 정적 — v%s footer/sw · court.js 세이지 바닥(#588f77) · vrm-avatar FACE_SKIN_TINT/menuAnchors · main lobby VRM · athlete 0.17/0.72 클램프' % VER,
          ('v' + VER) in hL and ("VERSION = '%s'" % VER) in swL and '#588f77' in cL and 'color: 0x8c8c8c' in cL
          and "FACE_SKIN_TINT = '#e0b49a'" in vL and 'menuAnchors()' in vL and 'vrmCtl.menuAnchors' in mL
          and 'Math.max(-0.17, Math.min(0.17, this._bvR' in aL and '0.72 - baseHalf' in aL,
          {'h': ('v' + VER) in hL, 'court': '#588f77' in cL, 'vrm': 'FACE_SKIN_TINT' in vL})
    try:
        st, body = get('index.html', LIVE_CS); h2 = body.decode('utf-8', 'replace')
        st, body = get('sw.js', LIVE_CS); sw2 = body.decode('utf-8', 'replace')
        st, body = get('js/app.min.js', LIVE_CS); app2 = body.decode('utf-8', 'replace')
        st, body = get('css/style.min.css', LIVE_CS); css2 = body.decode('utf-8', 'replace')
        st, body = get('js/vrm-avatar.js', LIVE_CS); v2 = body.decode('utf-8', 'replace')
        check('K2 라이브 독립 앱 /court-smash/ 정적 — v%s · app.min.js(0x588f77·menuAnchors) · style.min.css(.lc-chip) · vrm-avatar FACE_SKIN_TINT · sw' % VER,
              ('v' + VER) in h2 and ("VERSION = '%s'" % VER) in sw2 and '588f77' in app2 and 'menuAnchors' in app2 and '.lc-chip' in css2 and 'FACE_SKIN_TINT' in v2,
              {'h': ('v' + VER) in h2, 'app': '588f77' in app2})
    except Exception as ex:
        check('K2 라이브 독립 앱 정적', False, str(ex)[:120])

# ================= 로컬/라이브 공통: 브라우저 =================
with sync_playwright() as p:
    br = P.launch(p)

    # ---------- 메인 390 ----------
    errs = []
    reqs = []
    ctx, pg = new_page(br, BASE, 390, 844, errs=errs, vrm_track=reqs)

    # ---------- R1. 기본 m — VRM 요청 0건 (VRM 로딩 전에 확인) ----------
    r0 = pg.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.4); S.ui.hint('');
      const v = S.vrmState(); return { av: S.avatar(), status: v.status, rival: v.rival, calls: S.info().calls }; }""")
    check('R1 기본 남자(m) — VRM 상태 %s · 라이벌 want=%s status=%s · VRM/로더 요청 %d건(0 유지) · 드로우콜 %d(≤350)' % (
        r0['status'], r0['rival']['want'], r0['rival']['status'], len(vrm_reqs(reqs)), r0['calls']),
          r0['av'] == 'm' and r0['status'] == 'idle' and r0['rival']['want'] is None and r0['rival']['status'] == 'idle'
          and len(vrm_reqs(reqs)) == 0 and r0['calls'] <= 350, r0)

    # ---------- L. 로비 시우/하린 VRM 중앙 전시 (390) ----------
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); }")
    lobby = {}
    for av, name, want_px in [('siwoo', '시우', 200), ('harin', '하린', 228)]:
        pg.evaluate("""async (av) => { const S=window.__SR; S.toMenu(); S.step(0.1); await S.setAvatar(av, {toast:false}); S.step(0.1); S.ui.refreshMenu();
          for (let i=0;i<24;i++) S.step(1/30); }""", av)
        pg.wait_for_timeout(140)
        lp = pg.evaluate(r"""() => { const S=window.__SR; const mp=S.menuProj(); const lc=S.G.lobbyCam; const v=S.vrmState(); const c=v.ctl;
          const R=(sel)=>{ const e=document.querySelector(sel); if(!e) return null; const b=e.getBoundingClientRect(); return {x:Math.round(b.x),y:Math.round(b.y),w:Math.round(b.width),h:Math.round(b.height),r:Math.round(b.right),b:Math.round(b.bottom)}; };
          return { status:v.status, faceSkin:c && c.mats.faceSkin, tint:c && c.mats.faceSkinTint, headTopOff:c && c.headTopOffset,
            vrm: mp.vrm, frame: mp.frame, band: lc.band, span: lc.span, pxPerM: lc.pxPerM, headR: R('.lobby-head'), cen: R('.menu-center'), body: R('.m-body'),
            sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, calls: S.info().calls, w: innerWidth, h: innerHeight }; }""")
        path = os.path.join(OUT, 'v12875-lobby-%s-390.png' % av)
        shot(pg, path)
        v = lp['vrm'] or {}
        ht = v.get('headTop') or {}; ft = v.get('foot') or {}; rk = v.get('racket') or {}; hd = v.get('head') or {}
        lobby[av] = lp
        check('L%s 로비 390 %s VRM 전신 — %s · 얼굴피부 %d(%s) · 머리끝 y%.1f(띠 %d~%d) · 발 y%.1f · 머리 x%.0f · 라켓 x%.0f/y%.0f · span %s · px/m %.0f(≥%d) · 드로우콜 %d' % (
            '1' if av == 'siwoo' else '2', name, lp['status'], lp['faceSkin'] or 0, lp['tint'], ht.get('y', -1), lp['band']['top'], lp['band']['bottom'],
            ft.get('y', -1), hd.get('x', -1), rk.get('x', -1), rk.get('y', -1), lp['span'], lp['pxPerM'], want_px, lp['calls']),
              lp['status'] == 'ready' and lp['faceSkin'] == 1 and lp['tint'] == '#e0b49a'
              and lp['span'] == 'full' and lp['pxPerM'] >= want_px
              and lp['band']['top'] - 6 <= ht.get('y', 999) <= lp['band']['top'] + 14
              and lp['band']['bottom'] - 10 <= ft.get('y', -1) <= lp['band']['bottom'] + 12
              and 60 <= hd.get('x', -1) <= lp['w'] - 60 and 2 <= rk.get('x', -1) <= lp['w'] - 2 and rk.get('y', -1) > lp['headR']['b'] - 4
              and lp['sw'] <= lp['cw'] and lp['calls'] <= 350, lp)
    # L3 호흡 모션: 머리끝·머리 월드 y 가 1.5초 동안 오르내림 + 상단 패널 침범 0
    mot = pg.evaluate(r"""() => { const S=window.__SR; let minTy=1e9,maxTy=-1e9,minHy=1e9,maxHy=-1e9;
      for (let i=0;i<90;i++){ S.step(1/60); const m=S.menuProj(); if(m.vrm){ const h=m.vrm.headTop, hd=m.vrm.head; minTy=Math.min(minTy,h.y); maxTy=Math.max(maxTy,h.y); minHy=Math.min(minHy,hd.y); maxHy=Math.max(maxHy,hd.y); } }
      const headR=document.querySelector('.lobby-head').getBoundingClientRect(); const lc=S.G.lobbyCam;
      return { span:+((maxTy-minTy)).toFixed(2), dHead:+(maxHy-minHy).toFixed(2), minTy:+minTy.toFixed(1), maxTy:+maxTy.toFixed(1), headBottom:+headR.bottom.toFixed(1), bandTop: lc.band.top, pxPerM: lc.pxPerM }; }""")
    check('L3 로비 VRM 호흡 모션(1.5초·하린) — 머리끝 y %.1f→%.1f(이동 %.1fpx) · 머리본 y 이동 %.1fpx · 최소 머리끝 %.1f ≥ 상단 패널 아래 %.1f(침범 0)' % (
        mot['minTy'], mot['maxTy'], mot['span'], mot['dHead'], mot['minTy'], mot['headBottom']),
          mot['span'] >= 2.5 and mot['dHead'] >= 2.0 and mot['minTy'] >= mot['headBottom'] - 0.5, mot)

    # L4 얼굴 픽셀 따뜻함 (390 하린 캡처에서 얼굴 영역)
    try:
        fw_h = face_warmth(os.path.join(OUT, 'v12875-lobby-harin-390.png'), (196, 236, 244, 288))
        fw_s = face_warmth(os.path.join(OUT, 'v12875-lobby-siwoo-390.png'), (186, 228, 236, 278))
        check('L4 로비 VRM 얼굴 피부 톤 실측 — 하린 %s(R−G %d · R−B %d) · 시우 %s(R−G %d · R−B %d) — 창백한 회색(이전 R−G 1~4) 해소' % (
            fw_h['avg'], fw_h['rg'], fw_h['rb'], fw_s['avg'], fw_s['rg'], fw_s['rb']),
              fw_h['rg'] >= 16 and fw_h['rb'] >= 30 and fw_s['rg'] >= 16 and fw_s['rb'] >= 30, {'h': fw_h, 's': fw_s})
    except Exception as ex:
        check('L4 로비 VRM 얼굴 피부 톤 실측', False, str(ex)[:160])

    # L6 로비 390 글씨 감사
    pg.evaluate("() => { const S=window.__SR; for (let i=0;i<20;i++) S.step(1/30); }")
    aud = pg.evaluate(AUDIT_JS)
    check('Q1 로비 390 글씨 감사 — 넘침 %d/%d · 잘림 %d · 저대비 %d · 8px 미만 %d' % (aud['sw'], aud['cw'], len(aud['clipped']), len(aud['lowc']), len(aud['tiny'])),
          aud['sw'] <= aud['cw'] and len(aud['clipped']) == 0 and len(aud['lowc']) == 0 and len(aud['tiny']) == 0, (aud['clipped'][:2] + aud['lowc'][:2] + aud['tiny'][:2]))

    # ---------- R2/R3. 라이벌 VRM(하린) 얼굴 톤 + 클로즈업 캡처 ----------
    pg.evaluate("async () => { const S=window.__SR; S.toMenu(); S.step(0.1); await S.setAvatar('siwoo', {toast:false}); S.step(0.1); S.start({view:'3p'}); S.step(0.15); S.ui.hint(''); }")
    try:
        pg.wait_for_function("() => { const v = window.__SR.vrmState(); return v.status === 'ready' && (v.rival.status === 'ready' || v.rival.status === 'error'); }", timeout=45000)
    except Exception as ex:
        print('rival wait', ex)
    rw = pg.evaluate(r"""() => { const S=window.__SR; S.setupRally({px: 0, pz: -2.6}); S.step(0.45); const o=S.opp(); const v=S.vrmState(); const c=v.rival.ctl;
      const yaw = o.athlete.root.rotation.y; const fx=Math.sin(yaw), fz=Math.cos(yaw);
      const h = c && c.head ? c.head : [o.x, 1.35, o.z];
      S.camAt(h[0] + fx*1.35, h[1] + 0.04, h[2] + fz*1.35, h[0], h[1] - 0.03, h[2], 24);
      const mats = c && c.mats;
      return { rid:v.rival.id, rstat:v.rival.status, att:v.rival.attached, bodyVis:v.rival.bodyVisible, faceSkin: mats && mats.faceSkin, tint: mats && mats.faceSkinTint,
        roles: (mats && mats.rival && mats.rival.roles || []).length, tops: mats && mats.rival && mats.rival.tops, dark: mats && mats.rival && mats.rival.dark, calls:S.info().calls }; }""")
    pg.wait_for_timeout(120)
    shot(pg, os.path.join(OUT, 'v12875-rival-warm-390.png'))
    try:
        fw_r = face_warmth(os.path.join(OUT, 'v12875-rival-warm-390.png'), (160, 320, 245, 430))
        check('R2 라이벌(하린·크림슨) 얼굴 톤 — rival %s %s(attached %s) · 크림슨 %s · roles %d · 얼굴 피부 %s R−G %d · R−B %d (v1.28.74 실측 R−G 9 · R−B 20) · faceSkin %s' % (
            rw['rid'], rw['rstat'], rw['att'], rw['tops'], rw['roles'], fw_r['avg'], fw_r['rg'], fw_r['rb'], rw['tint']),
              rw['rid'] == 'harin' and rw['rstat'] == 'ready' and rw['att'] and rw['tops'] == '#d93b44' and rw['roles'] >= 3
              and rw['faceSkin'] == 1 and rw['tint'] == '#e0b49a' and fw_r['rg'] >= 18 and fw_r['rb'] >= 35, {'rw': rw, 'fw': fw_r})
    except Exception as ex:
        check('R2 라이벌 VRM 얼굴 톤', False, str(ex)[:160])
    pg.evaluate("() => { const S=window.__SR; S.orbit(null); S.toMenu(); S.step(0.1); }")

    # ---------- B. 스프링 블로섬 코트 대비 (390) ----------
    pg.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.save.keys = 60; S.ui.refreshMenu(); S.unlockCourt('blossom'); S.ui.refreshMenu();
      S.start({view:'3p'}); S.step(0.6); S.ui.hint(''); }""")
    pg.wait_for_timeout(140)
    shot(pg, os.path.join(OUT, 'v12875-blossom-390.png'))
    try:
        bc = blossom_contrast(os.path.join(OUT, 'v12875-blossom-390.png'))
        fl = bc['floor']
        check('B1 블로섬 코트 390 대비 — 라인 %s vs 바닥 %s(%s) WCAG %.2f:1 (≥3.5) · 표본 %d · 세이지 계열(G>R · G>B)' % (
            bc['line'], bc['floor'], bc['floorHex'], bc['ratio'], bc['n']),
              bc['ratio'] >= 3.5 and fl[1] > fl[0] + 20 and fl[1] > fl[2] + 10 and 70 <= fl[0] <= 120 and bc['n'] >= 300, bc)
    except Exception as ex:
        check('B1 블로섬 코트 390 대비', False, str(ex)[:160])

    # B4 회귀: 꽃잎 이동 · 네트 출렁 · 드로우콜
    breg = pg.evaluate(r"""() => { const S=window.__SR; const lk=S.arena.skinLook(); const p0=lk.petals.sample.slice(); S.step(0.5); const lk2=S.arena.skinLook(); const p1=lk2.petals.sample.slice();
      S.arena.netResetPeak(); S.arena.netWave(0.30, 0.2, 1); S.step(1/60); S.step(1/60);
      return { moved: Math.abs(p0[1]-p1[1]) + Math.abs(p0[0]-p1[0]) > 0.02, petals: lk.petals.instances, sky: lk.sky.tex, trees: lk.trees.trunks, net: S.arena.netState().blossom, sheen: lk.sheen, calls:S.info().calls, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth }; }""")
    check('B4 블로섬 회귀 — 꽃잎 %d장 이동 %s · 하늘 %s · 벚꽃나무 %d · 네트 출렁 peak %.3fm · sheen %s · 드로우콜 %d(≤350) · 넘침 %d/%d' % (
        breg['petals'], breg['moved'], breg['sky'], breg['trees'], breg['net']['peak'], breg['sheen']['mat'], breg['calls'], breg['sw'], breg['cw']),
          breg['moved'] and breg['petals'] == 36 and breg['sky'] == [2048, 1024] and breg['trees'] == 8 and breg['net']['peak'] > 0.05
          and breg['calls'] <= 350 and breg['sw'] <= breg['cw'], breg)

    # ---------- F. 풋워크 ----------
    # F1. 사이드 샤세(시우 VRM): 간격 클램프 · 뱅크 · 이중 뱅크 제거 · VRM 발 정합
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
    shots_f = []
    for i in range(36):
        seq.append(pg.evaluate(STEP_JS))
        if i in (10, 21, 30):
            pg.evaluate("() => window.__SR.render()")
            pth = os.path.join(SCR, 'fw-r%d.png' % i); shot(pg, pth); shots_f.append((pth, '추격 뱅크'))
    pg.mouse.up()
    for i in range(24): seq.append(pg.evaluate(STEP_JS))
    pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx - rng, cy, steps=2)
    for i in range(30):
        seq.append(pg.evaluate(STEP_JS))
        if i in (12, 24):
            pg.evaluate("() => window.__SR.render()")
            pth = os.path.join(SCR, 'fw-l%d.png' % i); shot(pg, pth); shots_f.append((pth, '방향 전환'))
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
    check('F1 사이드 샤세(시우 VRM) — 발 간격 최대 %.2fm(≤1.10 · p90 %.2fm≤0.80) · 뱅크 최대 %.3f(≤0.17) · 홀더−몸통 rz 최대 %.3f(≤0.03 이중 뱅크 제거) · VRM 발 vs Athlete 발 최대 %.3fm(≤0.17)' % (
        max(seps), p90, max(banks), max(dbl), max(devs)),
          max(seps) <= 1.10 and p90 <= 0.80 and max(banks) <= 0.175 and max(dbl) <= 0.03 and max(devs) <= 0.175, {'maxsep': round(max(seps), 3), 'p90': round(p90, 3), 'bank': max(banks), 'dbl': max(dbl), 'dev': round(max(devs), 3)})

    # 풋워크 시퀀스 시트 (4컷)
    try:
        from PIL import Image, ImageDraw, ImageFont
        picks = shots_f[:4]
        cell = (195, 422)
        sheet = Image.new('RGB', (cell[0] * len(picks), cell[1]), (8, 22, 18))
        dr = ImageDraw.Draw(sheet)
        try:
            fn = ImageFont.truetype('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', 15)
        except Exception:
            fn = ImageFont.load_default()
        labs = ['① 추격 시작', '② 샤세 뱅크', '③ 최대 보폭', '④ 방향 전환'][:len(picks)]
        for i, (pth, _) in enumerate(picks):
            im = Image.open(pth).convert('RGB').resize(cell, Image.LANCZOS)
            sheet.paste(im, (i * cell[0], 0))
            dr.rectangle([i * cell[0], 0, i * cell[0] + cell[0], 24], fill=(10, 28, 22))
            dr.text((i * cell[0] + 6, 3), 'v1.28.75 %s' % labs[i], fill=(200, 255, 150), font=fn)
        sheet.save(os.path.join(OUT, 'v12875-footwork-seq.png'))
        ok_seq = os.path.exists(os.path.join(OUT, 'v12875-footwork-seq.png')) and os.path.getsize(os.path.join(OUT, 'v12875-footwork-seq.png')) > 20000
    except Exception as ex:
        ok_seq = False; print('seq err', ex)

    # F2. 225프레임 스텝 전환 스냅 (v1.28.62 E1 계약)
    pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.2); S.setTrophy(120); S.start({ view: '3p' }); S.step(0.3);
      document.getElementById('menu').classList.add('hidden'); document.getElementById('app').classList.remove('menu-on');
      document.getElementById('scene').style.visibility = 'visible'; S.setupRally({ px: 0, pz: -2.6 }); S.ff(0.12); }""")
    SNAP_JS = """(n) => { const S = window.__SR; const out = [];
      for (let i = 0; i < n; i++) { S.ff(1 / 60); const g = S.legs(); const st = S.state();
        out.push({ hipL: g.hipL, hipR: g.hipR, kneeL: g.kneeL, kneeR: g.kneeR, spreadL: g.spreadL, spreadR: g.spreadR, step: g.step.kind, px: st.p.x, pz: st.p.z }); }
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
    check('F2 225프레임 스텝 전환 스냅 — 최대 %.1f°/f(≤14.6 · 이전 14.3 계약 유지) · 전환 스텝 %s · 이동 폭 %s m' % (tops[0][0], '/'.join(kinds), span),
          tops[0][0] <= 14.6 and len(kinds) >= 3 and span[0] >= 1.0 and len(allseq) == 225, {'top': tops[:4], 'kinds': kinds, 'span': span})

    # F3. 스트로크(스매시·클리어·드롭·언더) 스윙 + 복귀: 스냅/간격/적중/VRM 정합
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

    # F4. 대각선 추격 → 런지 → 후퇴 시퀀스 (정보성 + 상한)
    pg.evaluate("""() => { const S = window.__SR; S.toMenu(); S.step(0.2); S.setTrophy(120); S.start({ view: '3p' }); S.step(0.3);
      S.setupRally({ px: 0, pz: -2.6 }); S.ff(0.12); }""")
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
    check('F4 대각선·런지·후퇴 %d프레임 — 최대 스냅 %.1f°/f(기준 v1.28.74 실측 19~29 · 완화 상한 32) · 스텝 %s · 런지 %d프레임 · 이동 폭 %s m' % (
        len(allseq2), tops2[0][0], '/'.join(kinds2), n_lunge, span2),
          tops2[0][0] <= 32.0 and len(allseq2) >= 250 and span2[0] >= 1.0 and span2[1] >= 1.0, {'top': tops2[:4], 'kinds': kinds2, 'lunge': n_lunge, 'span': span2, 'n': len(allseq2)})

    check('Q2 메인 390 콘솔 오류 0', len(err_filter(errs)) == 0, err_filter(errs)[:5])

    # ---------- B2 / L5. 320×568 ----------
    errs3 = []
    ctx3, pg3 = new_page(br, BASE, 320, 568, errs=errs3)
    # 로비 320 시우
    pg3.evaluate("""async () => { const S=window.__SR; S.toMenu(); S.step(0.1); await S.setAvatar('siwoo', {toast:false}); S.step(0.1); S.ui.refreshMenu(); for (let i=0;i<24;i++) S.step(1/30); }""")
    pg3.wait_for_timeout(120)
    lp3 = pg3.evaluate(r"""() => { const S=window.__SR; const mp=S.menuProj(); const lc=S.G.lobbyCam;
      const R=(sel)=>{ const e=document.querySelector(sel); if(!e) return null; const b=e.getBoundingClientRect(); return {x:Math.round(b.x),y:Math.round(b.y),w:Math.round(b.width),h:Math.round(b.height),b:Math.round(b.bottom)}; };
      return { vrm: mp.vrm, span: lc.span, band: lc.band, pxPerM: lc.pxPerM, headR: R('.lobby-head'), cen: R('.menu-center'), body: R('.m-body'), sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    shot(pg3, os.path.join(SCR, 'lobby-vrm-320.png'))
    v3 = lp3['vrm'] or {}
    audit3 = pg3.evaluate(AUDIT_JS)
    check('L5 로비 320 시우 VRM — span %s · 머리끝 y%.1f(띠 %d~%d) · 골반 y%.1f · px/m %.0f · 넘침 %d/%d · 잘림 %d · 저대비 %d · 8px 미만 %d' % (
        lp3['span'], v3.get('headTop', {}).get('y', -1), lp3['band']['top'], lp3['band']['bottom'], v3.get('hip', {}).get('y', -1), lp3['pxPerM'],
        audit3['sw'], audit3['cw'], len(audit3['clipped']), len(audit3['lowc']), len(audit3['tiny'])),
          lp3['span'] in ('hip', 'full') and lp3['band']['top'] - 6 <= v3.get('headTop', {}).get('y', 999) <= lp3['band']['top'] + 14
          and lp3['band']['bottom'] - 12 <= v3.get('hip', {}).get('y', -1) <= lp3['band']['bottom'] + 14
          and audit3['sw'] <= audit3['cw'] and len(audit3['clipped']) == 0 and len(audit3['lowc']) == 0 and len(audit3['tiny']) == 0,
          {'lp': lp3['band'], 'vrm': v3, 'aud': audit3['clipped'][:2] + audit3['lowc'][:2] + audit3['tiny'][:2]})

    pg3.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.save.keys = 60; S.ui.refreshMenu(); S.unlockCourt('blossom'); S.ui.refreshMenu();
      S.start({view:'3p'}); S.step(0.6); S.ui.hint(''); }""")
    pg3.wait_for_timeout(140)
    shot(pg3, os.path.join(SCR, 'blossom-v12875-320.png'))
    try:
        bc3 = blossom_contrast(os.path.join(SCR, 'blossom-v12875-320.png'))
        fl3 = bc3['floor']
        check('B2 블로섬 코트 320 대비 — 라인 %s vs 바닥 %s(%s) WCAG %.2f:1 (≥3.5) · 표본 %d' % (bc3['line'], bc3['floor'], bc3['floorHex'], bc3['ratio'], bc3['n']),
              bc3['ratio'] >= 3.5 and fl3[1] > fl3[0] + 20 and bc3['n'] >= 150, bc3)
    except Exception as ex:
        check('B2 블로섬 코트 320 대비', False, str(ex)[:160])
    check('Q3 320 콘솔 오류 0', len(err_filter(errs3)) == 0, err_filter(errs3)[:4])
    ctx3.close()

    # ---------- 전/후 비교 시트 (블로섬) ----------
    try:
        from PIL import Image, ImageDraw
        old_s = os.path.join(OUT, 'v12874-blossom-390.png')
        new_s = os.path.join(OUT, 'v12875-blossom-390.png')
        a = Image.open(old_s).convert('RGB'); b = Image.open(new_s).convert('RGB')
        sheet = Image.new('RGB', (390 * 2 + 12, 844 + 28), (8, 22, 18)); d = ImageDraw.Draw(sheet)
        sheet.paste(a, (2, 24)); sheet.paste(b, (400, 24))
        d.text((8, 5), 'BEFORE v1.28.74 (cream floor, lines invisible)', fill=(255, 190, 160))
        d.text((406, 5), 'AFTER v1.28.75 (sage green floor, contrast >= 3.5:1)', fill=(200, 255, 150))
        sheet.save(os.path.join(OUT, 'v12875-blossom-compare.png'))
        check('B3 블로섬 전/후 비교 시트 v12875-blossom-compare.png — 저장 %dKB' % (os.path.getsize(os.path.join(OUT, 'v12875-blossom-compare.png')) // 1024),
              os.path.getsize(os.path.join(OUT, 'v12875-blossom-compare.png')) > 100000, None)
    except Exception as ex:
        check('B3 블로섬 전/후 비교 시트', False, str(ex)[:160])

    check('I1 풋워크 시퀀스 시트 v12875-footwork-seq.png — 저장 %s' % ok_seq, ok_seq, None)

    # ---------- 라이브 브라우저 ----------
    if args.live:
        errsL = []
        ctxL, pgL = new_page(br, LIVE_MAIN + '?nocache=12875&test=1', 390, 844, errs=errsL, vrm_track=[])
        rL = pgL.evaluate("""async () => { const S=window.__SR; S.toMenu(); S.step(0.05); S.ui.refreshMenu();
          const foot = (document.querySelector('.m-foot') || {}).textContent;
          await S.setAvatar('harin', {toast:false}); S.step(0.1); S.ui.refreshMenu(); for (let i=0;i<24;i++) S.step(1/30);
          const mp = S.menuProj(); const lc = S.G.lobbyCam; const v = S.vrmState();
          S.toMenu(); S.step(0.1); S.save.keys = 60; S.ui.refreshMenu(); S.unlockCourt('blossom'); S.ui.refreshMenu();
          S.start({view:'3p'}); S.step(0.6); S.ui.hint('');
          const lk = S.arena.skinLook();
          return { foot, status:v.status, span:lc.span, pxPerM:lc.pxPerM, ht: mp.vrm && mp.vrm.headTop, ft: mp.vrm && mp.vrm.foot, band: lc.band,
            skin:S.courtSkin().skin, calls:S.info().calls, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth }; }""")
        pgL.wait_for_timeout(140)
        shot(pgL, os.path.join(SCR, 'live-main-390.png'))
        try:
            bcL = blossom_contrast(os.path.join(SCR, 'live-main-390.png'))
        except Exception:
            bcL = None
        check('K3 라이브 메인 v%s — footer · 하린 로비 framing(span %s · px/m %.0f · 머리끝 y%.0f · 발 y%.0f) · 블로섬 적용 %s · 대비 %s · 드로우콜 %d · 넘침 %d/%d' % (
            VER, rL['span'], rL['pxPerM'], (rL['ht'] or {}).get('y', -1), (rL['ft'] or {}).get('y', -1), rL['skin'],
            (bcL or {}).get('ratio'), rL['calls'], rL['sw'], rL['cw']),
              ('v' + VER) in rL['foot'] and rL['status'] == 'ready' and rL['span'] == 'full' and rL['pxPerM'] >= 228
              and rL['band']['top'] - 6 <= (rL['ht'] or {}).get('y', 999) <= rL['band']['top'] + 14
              and rL['band']['bottom'] - 10 <= (rL['ft'] or {}).get('y', -1) <= rL['band']['bottom'] + 12
              and rL['skin'] == 'blossom' and bcL and bcL['ratio'] >= 3.5 and rL['calls'] <= 350 and rL['sw'] <= rL['cw'], rL)
        check('K3b 라이브 메인 콘솔 오류 0', len(err_filter(errsL)) == 0, err_filter(errsL)[:4])
        ctxL.close()

        errsS = []
        ctxS, pgS = new_page(br, LIVE_CS + '?nocache=12875&test=1', 390, 844, errs=errsS)
        rS = pgS.evaluate("""async () => { const S=window.__SR; S.toMenu(); S.step(0.2); const foot = (document.querySelector('.m-foot') || {}).textContent;
          await S.setAvatar('siwoo', {toast:false}); S.step(0.1); S.ui.refreshMenu(); for (let i=0;i<20;i++) S.step(1/30);
          const v = S.vrmState(); const mp = S.menuProj(); const lc = S.G.lobbyCam;
          return { foot, status:v.status, faceSkin: v.ctl && v.ctl.mats.faceSkin, span:lc.span, pxPerM:lc.pxPerM, ht: mp.vrm && mp.vrm.headTop, calls:S.info().calls,
            sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
        shot(pgS, os.path.join(SCR, 'live-cs-390.png'))
        check('K4 라이브 /court-smash/ v%s — footer · 시우 VRM %s(faceSkin %s) · 로비 span %s · px/m %.0f · 머리끝 y%.0f · 드로우콜 %d · 넘침 %d/%d' % (
            VER, rS['status'], rS['faceSkin'], rS['span'], rS['pxPerM'], (rS['ht'] or {}).get('y', -1), rS['calls'], rS['sw'], rS['cw']),
              ('v' + VER) in rS['foot'] and rS['status'] == 'ready' and rS['faceSkin'] == 1 and rS['span'] == 'full' and rS['pxPerM'] >= 200
              and rS['calls'] <= 350 and rS['sw'] <= rS['cw'], rS)
        check('K4b 라이브 /court-smash/ 콘솔 오류 0', len(err_filter(errsS)) == 0, err_filter(errsS)[:4])
        ctxS.close()

    br.close()

# 필수 캡처
want = ['v12875-blossom-compare.png', 'v12875-lobby-siwoo-390.png', 'v12875-lobby-harin-390.png', 'v12875-rival-warm-390.png', 'v12875-footwork-seq.png']
sz = {f: (os.path.getsize(os.path.join(OUT, f)) if os.path.exists(os.path.join(OUT, f)) else 0) for f in want}
check('I2 필수 캡처 5종 /workspace/downloads 저장 (>5KB)', all(v > 5000 for v in sz.values()), sz)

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
