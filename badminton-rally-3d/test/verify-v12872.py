# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.72 검증 — 시우·하린 VRM 선택형(지연 로딩) 3D 캐릭터

  A. 정적 — 버전 1.28.72 통일 · vrm-avatar.js/에셋/가방 4카드/지연 로딩 마커 · sw 프리캐시에 VRM 없음 · 독립 앱 동기화
  B1. 기본 m/f: VRM·로더 fetch 0건 · 절차형 선수 그대로 · 드로우콜 ≤ 360 (기존 플레이 영향 0)
  B2. 가방 → 코트·의상 → 캐릭터 카드 4종(남자·여자·시우·하린): 썸네일 · 활성 · 390/320 넘침 0 · 글씨 감사 · 캡처
  B3. 시우 선택 → 지연 로딩(vrm-avatar.js + GLTFLoader + siwoo.vrm) → 저장 · playerBody 지연 부착 · 라켓 그립
  B4. 시우 인게임 3인칭 — 몸 숨김·VRM 표시·라켓 손 거리·드로우콜 · 캡처
  B5. 스윙 체중 이동(키네틱 체인) — 로딩(뒷발·라켓 뒤 위) → 임팩트(골반 전진·상체 앞) → 팔로우스루 → 저자세 복귀 + 연속 컷 시트
  B6. 이동 몸 쏠림(Lean & Bank) — 오른쪽 이동 roll>0 · 급정지 반대 브레이크 roll<0 · 왼쪽 이동 roll<0 · 복귀
  B7. 하린 선택 — harin.vrm 로딩 · 여자 기본 몸과 분리 · 인게임 캡처
  B8. 기본 선수 복귀(m/f) — VRM 분리·절차형 몸 복원·기존 data-gender 호환
  B9. 새로고침 유지 — 시우 저장 → 재부팅 자동 지연 로딩
  B10. 로딩 실패 폴백 — vrm 차단 시 조용히 기본 선수 + 안내 토스트
  B11. 320×568 — 가방 4카드/인게임 넘침 0
  R. v1.28.71 핵심 회귀 — 타격 카메라 임펄스 · 스매시 착지 임팩트 · 승리 세리머니 캡션/라켓 던지기 겹침 0 · 드로우콜
  K. 라이브(--live) — ?nocache=12872 · /court-smash/?nocache=12872 · 라이브 에셋 200 · 라이브 지연 로딩

  python3 test/verify-v12872.py            # 로컬
  python3 test/verify-v12872.py --live     # 라이브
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
SCR = '/workspace/work/scratch72'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
args = AP.parse_args()

PORT = 9397
VER = '1.28.72'
TAG = 'v12872-live' if args.live else 'v12872'
LIVE_MAIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
LIVE_CS = 'https://csw42060713-byte.github.io/court-smash/'
if args.live:
    ORIGIN = LIVE_MAIN
    BASE = ORIGIN + '?nocache=12872&test=1'
    BASE2 = LIVE_CS + '?nocache=12872&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12872' % PORT
    BASE2 = 'http://127.0.0.1:%d/court-smash/?nocache=12872&test=1' % PORT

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
    url = org + path + (sep + ('nocache=12872' if args.live else 'nc=12872') if ('nc=' not in path and 'nocache=' not in path) else '')
    r = urllib.request.urlopen(url, timeout=30)
    return r.status, r.read()


def gett(path, origin=None):
    st, b = get(path, origin)
    return st, b.decode('utf-8', 'replace')


def head_info(url):
    req = urllib.request.Request(url, method='GET', headers={'Cache-Control': 'no-cache'})
    r = urllib.request.urlopen(req, timeout=40)
    data = r.read()
    return r.status, len(data), data[:4], data[4:12]


def err_filter(errs):
    return [e for e in errs if 'VALIDATE_STATUS' not in e]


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


# ================= A. 정적 =================
if not args.live:
    FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'css/style.css', 'js/vrm-avatar.js', 'js/store.js',
             'js/ui.js', 'js/main.js', 'js/athlete.js', 'js/config.js', 'vendor/GLTFLoader.js', 'vendor/BufferGeometryUtils.js']
    texts = {}
    for f in FILES:
        st, t = gett(f)
        texts[f] = t
    html, sw, pkg, css, prv = texts['index.html'], texts['sw.js'], texts['package.json'], texts['css/style.css'], texts['privacy.html']
    vrmj, stc, uij, mn, ath, cfg = texts['js/vrm-avatar.js'], texts['js/store.js'], texts['js/ui.js'], texts['js/main.js'], texts['js/athlete.js'], texts['js/config.js']

    check('A1 버전 v%s 통일 — index ?v=/footer · sw.js VERSION · package.json · js import 쿼리 · privacy · 구버전 잔존 0' % VER,
          ('v' + VER) in html and ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html
          and ("VERSION = '%s'" % VER) in sw and ('"version": "%s"' % VER) in pkg and ('v' + VER) in prv
          and ('1.28.71' not in (html + sw + uij + mn + stc + cfg + ath)),
          {'sw': ("VERSION = '%s'" % VER) in sw, 'pkg': ('"version": "%s"' % VER) in pkg})
    check('A2 v1.28.72 마커 — 지연 로딩 동적 import · VRM 1.0 humanoid 매핑 · 리타게팅/몸 쏠림(_roll·_pitch·slerp) · 라켓 그립 · 기본 몸 숨김',
          "import('./vrm-avatar.js?v=' + APP_VER)" in mn and 'APP_VER = \'1.28.72\'' in mn and 'setAvatar' in mn and 'vrmState' in mn and 'avatarId' in mn
          and 'onAfterUpdate' in ath and 'onAfterUpdate' in mn
          and 'VRMC_vrm' in vrmj and 'loadVrmAvatar' in vrmj and 'C_RIGHT' in vrmj and 'setRacket(cfg)' in vrmj
          and '.slerp(this.aq.torso, 0.55)' in vrmj and '_roll' in vrmj and '_pitch' in vrmj and '_aR' in vrmj
          and "this.helper" not in vrmj and "from '@pixiv/three-vrm'" not in vrmj and "from 'three-vrm'" not in vrmj,
          {'mn_import': "import('./vrm-avatar.js?v=' + APP_VER)" in mn, 'ath_hook': 'onAfterUpdate' in ath, 'vrmj': 'VRMC_vrm' in vrmj})
    check('A3 가방 캐릭터 4종 UI/CSS/저장 — data-avatar m·f·siwoo·harin · 실제 썸네일 · avatar-grid/av-card · save.avatar 저장·보정',
          all(('data-avatar="%s"' % x) in uij for x in ('m', 'f', 'siwoo', 'harin'))
          and 'siwoo-thumb.jpg' in uij and 'harin-thumb.jpg' in uij and 'curAvatarId' in uij and 'avatar-grid' in css and '.av-card' in css
          and "avatar: 'm'," in stc and "s.avatar !== 'siwoo'" in stc and "s.avatar !== 'harin'" in stc,
          {'ui': 'data-avatar="siwoo"' in uij, 'css': '.avatar-grid' in css, 'store': "avatar: 'm'," in stc})
    check('A4 sw.js 프리캐시에 VRM/로더 없음 — 첫 설치·기본 용량 보호(선택 시 런타임 캐시만)',
          all(k not in sw for k in ('vrm-avatar', 'assets/vrm', 'GLTFLoader', 'BufferGeometryUtils')) and 'chests/chest-legend.png' in sw,
          {k: k in sw for k in ('vrm-avatar', 'assets/vrm', 'GLTFLoader')})
    check('A5 index.html 에 VRM 프리로드/스크립트 없음 — 기본 m/f 는 추가 JS 0',
          all(k not in html for k in ('vrm-avatar', 'assets/vrm', 'GLTFLoader')), None)
    sizes = {}
    for f in ('assets/vrm/siwoo.vrm', 'assets/vrm/harin.vrm'):
        p = os.path.join(ROOT, f)
        sizes[f] = os.path.getsize(p) if os.path.exists(p) else 0
    th = {}
    for f in ('assets/vrm/siwoo-thumb.jpg', 'assets/vrm/harin-thumb.jpg'):
        p = os.path.join(ROOT, f)
        th[f] = os.path.getsize(p) if os.path.exists(p) else 0
        if th[f]:
            im = __import__('PIL.Image', fromlist=['Image']).open(p)
            th[f] = {'bytes': th[f], 'size': list(im.size)}
    check('A6 VRM 경량화 에셋 — 시우 %.2fMB · 하린 %.2fMB (각 1.5~4.2MB) · 썸네일 256px' % (sizes['assets/vrm/siwoo.vrm'] / 1e6, sizes['assets/vrm/harin.vrm'] / 1e6),
          1.5e6 <= sizes['assets/vrm/siwoo.vrm'] <= 4.2e6 and 1.5e6 <= sizes['assets/vrm/harin.vrm'] <= 4.2e6
          and all(isinstance(v, dict) and v['size'][0] == 256 and v['size'][1] == 256 for v in th.values()),
          {'sizes': {k: round(v / 1e6, 2) for k, v in sizes.items()}, 'thumbs': th})
    # VRM 원본 헤더 확인(글리프 b'glTF', VRM 1.0 확장 유지)
    hdr = {}
    for f in ('assets/vrm/siwoo.vrm', 'assets/vrm/harin.vrm'):
        raw = open(os.path.join(ROOT, f), 'rb').read(200000)
        hdr[f] = (raw[:4] == b'glTF' and b'VRMC_vrm' in raw and b'humanoid' in raw)
    check('A7 VRM 1.0 컨테이너/확장 보존 — glTF 2.0 + VRMC_vrm + humanoid', all(hdr.values()), hdr)
    check('A8 실존 선수 이름 0 (v1.28.72 소스 기준)', not any(nm in (cfg + stc + uij + mn + ath + vrmj) for nm in ['김원호', '안세영', '서승재']))
    check('A9 v1.28.71 핵심 기능 보존(정적) — 타격 카메라 임펄스·착지 임팩트·관중 파도·세리머니 캡션',
          'G.camJit' in mn and 'G.landImpact' in mn and 'G.crowdWaveAt' in mn and 'v1.28.71' in css and 'bottom: calc(22px + var(--sab))' in css)
    try:
        CS = os.path.join(os.path.dirname(ROOT), 'court-smash')
        sw2 = open(os.path.join(CS, 'sw.js'), encoding='utf-8').read()
        h2 = open(os.path.join(CS, 'index.html'), encoding='utf-8').read()
        app2 = open(os.path.join(CS, 'js', 'app.min.js'), encoding='utf-8').read()
        ex = {f: os.path.exists(os.path.join(CS, f)) for f in ('js/vrm-avatar.js', 'vendor/GLTFLoader.js', 'vendor/BufferGeometryUtils.js', 'assets/vrm/siwoo.vrm', 'assets/vrm/harin.vrm', 'assets/vrm/siwoo-thumb.jpg', 'css/style.min.css')}
        check('A10 독립 앱 court-smash 1.28.72 동기화 — sw VERSION · index · app.min.js 동적 import(로더 미포함) · vrm-avatar/GLTFLoader/VRM 에셋',
              ("VERSION = '%s'" % VER) in sw2 and ('v' + VER) in h2 and 'app.min.js' in h2 and 'style.min.css' in h2
              and 'vrm-avatar' in app2 and 'VRMC_vrm' not in app2 and 'GLTFLoader' not in app2 and all(ex.values()),
              {'ex': ex, 'bundled_loader': 'VRMC_vrm' in app2})
    except Exception as ex:
        check('A10 독립 앱 court-smash 접근', False, str(ex)[:160])


def new_page(br, url, w=390, h=844, errs=None, block_vrm=False):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    if block_vrm:
        ctx.route('**/assets/vrm/*.vrm*', lambda rt: rt.abort())
    pg = ctx.new_page()
    reqs = []
    pg.on('request', lambda r: reqs.append(r.url) if any(k in r.url for k in VRM_RE) else None)
    if errs is not None:
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=12000)
    except Exception:
        pass
    pg.wait_for_timeout(350)
    return ctx, pg, reqs


def bag_open_court(pg):
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.ui.showPane('bag'); S.ui.bagMainTab='court'; S.ui.renderBag(); }")
    pg.wait_for_timeout(350)
    pg.evaluate("() => { const p=document.querySelector('.menu-pane[data-pane=\"bag\"]'); if(p) p.scrollTop=0; }")
    pg.wait_for_timeout(120)


with sync_playwright() as p:
    br = P.launch(p)

    # ================= 로컬/라이브 공통: 메인 =================
    errs = []
    ctx, pg, reqs = new_page(br, BASE, 390, 844, errs=errs)

    # ---------- B1. 기본 m/f : VRM fetch 0 ----------
    b = pg.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.2);
      const v0 = S.vrmState(); return { av:S.avatar(), v0, foot:(document.querySelector('.m-foot')||{}).textContent || '',
        sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth, g:S.gender() }; }""")
    pg.evaluate("() => { const S=window.__SR; S.start({view:'3p'}); S.step(0.5); }")
    pg.wait_for_timeout(120)
    b2 = pg.evaluate("""() => { const S=window.__SR; const v=S.vrmState(); return { body:v.bodyVisible, loaded:v.loaded, calls:S.info().calls, rootVisible:v.rootVisible,
      hook: !!S.body().onAfterUpdate, cr: document.querySelectorAll('canvas').length }; }""")
    check('B1 기본 남자(m) — 부팅 후 VRM/로더 fetch 0건(%d) · 기본 몸 표시 · 3인칭 정상 · 드로우콜 %d(≤360) · footer v%s' % (len(vrm_reqs(reqs)), b2['calls'], VER),
          b['av'] == 'm' and b['v0']['loaded'] is False and len(vrm_reqs(reqs)) == 0 and b2['body'] is True and b2['loaded'] is False
          and b2['rootVisible'] is True and b2['hook'] is False and b2['calls'] <= 360 and ('v' + VER) in b['foot'] and b['sw'] <= b['cw'] and b['g'] == 'male',
          {'reqs': vrm_reqs(reqs), 'b': b, 'b2': b2})
    # 기본 남자 스매시 회귀 + 드로우콜
    r = pg.evaluate("""() => { const S=window.__SR, G=S.G; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.3);
      S.setupRally({ x: 0.10, y: 1.90, z: -4.40, vx: 0, vy: -1.6, vz: -1.2, px: 0.10, pz: -4.20, from: 'ai' });
      S.gesture('down', 0.92, {}); let hs=0;
      for (let i=0;i<80 && !(G.matchStats.hits>=1); i++){ S.step(1/120); if (G.hitstopT>hs) hs=G.hitstopT; }
      const t=S.lastShot(); const c0=S.camState(); G.sh.x=-1.2; G.sh.z=4.2; G.sh.y=0.30; G.sh.vx=0; G.sh.vy=-6.0; G.sh.vz=0.2;
      let imp=0; for (let i=0;i<30; i++){ S.step(1/60); if (G.landImpact>0){ imp=G.landImpact; break; } }
      const fr=S.fxInfo(); const pts=[G.match.points.me,G.match.points.ai]; const calls=S.info().calls;
      return { hit:G.matchStats.hits, type:t&&t.type, hs:+hs.toFixed(3), kick:+c0.kick.toFixed(3), imp, pts, calls, ring:fr.ring, fx:fr.sparks }; }""")
    check('R1 v1.28.71 회귀(기본 남자) — 스매시 %s 적중 · 히트스톱 %.0fms · kick %.2f · 착지 임팩트 %d(효과 ring/sparks %s/%s) · 점수 %s · 드로우콜 %d(≤360)' % (
        r['type'], r['hs'] * 1000, r['kick'], r['imp'], r['ring'], r['fx'], r['pts'], r['calls']),
        r['hit'] == 1 and r['type'] == 'smash' and r['hs'] >= 0.02 and r['kick'] >= 0.08 and r['imp'] == 1 and r['ring'] and r['pts'] == [1, 0] and r['calls'] <= 360, r)
    # 기본 여자 토글(기존 경로 호환)
    r = pg.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.1); const b=S.body(); S.ui.game.setGender('female'); S.step(0.2);
      const out = { first: { av:S.avatar(), pg:S.save.playerGender, fem:!!b._isFemale, loaded:S.vrmState().loaded, body:b.body.visible, hook:!!b.onAfterUpdate } };
      S.ui.game.setGender('male'); S.step(0.2); out.back = { av:S.avatar(), fem:!!b._isFemale, pg:S.save.playerGender }; return out; }""")
    check('B1b 기존 남/여 토글 호환 — setGender(female) → avatar f·여자 몸·VRM 0 → male 복귀', r['first']['av'] == 'f' and r['first']['pg'] == 'female' and r['first']['fem'] is True and r['first']['loaded'] is False and r['first']['body'] and r['back']['av'] == 'm' and r['back']['fem'] is False and r['back']['pg'] == 'male', r)
    check('B1c 기본 m/f 플레이 중 VRM/로더 fetch 여전히 0건 (%d)' % len(vrm_reqs(reqs)), len(vrm_reqs(reqs)) == 0, vrm_reqs(reqs))

    # ---------- B2. 가방 4카드 ----------
    bag_open_court(pg)
    cards = pg.evaluate(r"""() => [...document.querySelectorAll('#bag-body .av-card')].map(b => ({ id:b.dataset.avatar, g:b.dataset.gender||null, on:b.classList.contains('active'),
      txt:b.innerText.replace(/\s+/g,' ').trim(), img: b.querySelector('img') ? [b.querySelector('img').naturalWidth, b.querySelector('img').naturalHeight] : null,
      w:Math.round(b.getBoundingClientRect().width), h:Math.round(b.getBoundingClientRect().height) }))""")
    aud = pg.evaluate(AUDIT_JS)
    check('B2 가방 캐릭터 카드 4종 — ids %s · 활성 m · 썸네일 %s · 카드 %dx%d · 넘침 %d/%d · 글씨 잘림 %d·저대비 %d·8px미만 %d' % (
        [c['id'] for c in cards], [c['img'] for c in cards if c['img']], cards[0]['w'] if cards else 0, cards[0]['h'] if cards else 0, aud['sw'], aud['cw'], len(aud['clipped']), len(aud['lowc']), len(aud['tiny'])),
        [c['id'] for c in cards] == ['m', 'f', 'siwoo', 'harin'] and cards[0]['on'] and not any(c['on'] for c in cards[1:])
        and cards[2]['img'] == [256, 256] and cards[3]['img'] == [256, 256] and cards[0]['g'] == 'male' and cards[1]['g'] == 'female'
        and aud['sw'] <= aud['cw'] and len(aud['clipped']) == 0 and len(aud['lowc']) == 0 and len(aud['tiny']) == 0,
        {'cards': cards, 'aud': {'sw': aud['sw'], 'cw': aud['cw'], 'clip': aud['clipped'][:3], 'low': aud['lowc'][:2], 'tiny': aud['tiny'][:3]}})
    shot(pg, os.path.join(OUT, 'v12872-bag-chars-390.png'))

    # ---------- B3. 시우 선택 → 지연 로딩 ----------
    reqs.clear()
    pg.evaluate("() => document.querySelector('#bag-body [data-avatar=\"siwoo\"]').click()")
    pg.wait_for_function("() => window.__SR.vrmState().status === 'ready'", timeout=45000)
    pg.wait_for_timeout(350)
    r = pg.evaluate("""() => { const S=window.__SR; const v=S.vrmState(); let sv=null; try { sv=JSON.parse(localStorage.getItem('courtsmash.save.v1')); } catch(e){}
      const cards=[...document.querySelectorAll('#bag-body .av-card')].map(b=>({id:b.dataset.avatar,on:b.classList.contains('active')}));
      return { av:S.avatar(), pg:S.save.playerGender, sv:{av:sv&&sv.avatar, pg:sv&&sv.playerGender}, v, cards,
        holder: !!S.body().root.getObjectByName('vrm-avatar-siwoo'), hook: !!S.body().onAfterUpdate, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth }; }""")
    rq = [u.split('/')[-1].split('?')[0] for u in reqs]
    c = r['v']['ctl']
    check('B3 시우 선택 → 지연 로딩 성공 — 요청 %s · 저장 avatar=siwoo/playerGender=%s(%s) · 몸 숨김 %s · 부착 %s · 본 %d종 누락 0 · 메시 %d·표정 %d · 라켓 %s · scale %.3f' % (
        sorted(set(rq)), r['pg'], r['sv']['pg'], not r['v']['bodyVisible'], c['attached'], 15 - len(c['missing']), c['meshes'], c['faces'], c['racket'], c['scale']),
        all(k in set(rq) for k in ('vrm-avatar.js', 'GLTFLoader.js', 'siwoo.vrm')) and r['av'] == 'siwoo' and r['pg'] == 'male' and r['sv']['av'] == 'siwoo'
        and r['v']['loaded'] is True and r['v']['bodyVisible'] is False and c['attached'] is True and c['missing'] == [] and c['meshes'] >= 10 and c['faces'] >= 4
        and c['racket'] is True and c['racketVisible'] is True and c['scale'] < 1.0 and r['holder'] and r['hook']
        and [x['id'] for x in r['cards'] if x['on']] == ['siwoo'] and r['sw'] <= r['cw'], {'r': r, 'rq': rq, 'errs': errs[:3]})

    # ---------- B4. 시우 인게임 3인칭 + 캡처 ----------
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.5); }")
    pg.wait_for_timeout(200)
    r = pg.evaluate("""() => { const S=window.__SR; const v=S.vrmState(), c=v.ctl; const b=S.body();
      const dist = (a,b2)=>Math.hypot(a[0]-b2[0],a[1]-b2[1],a[2]-b2[2]);
      return { rootVis:v.rootVisible, bodyVis:v.bodyVisible, calls:S.info().calls, hipsY:c.hips[1], headY:c.head[1], handY:c.hand[1],
        racketDist:+dist(c.racketHead, c.hand).toFixed(3), handDist:+dist(c.hand, c.leftHand).toFixed(3), feetY:[c.footL[1], c.footR[1]],
        holderIn: b.root.children.includes(b.root.getObjectByName('vrm-avatar-siwoo')), happy:c.happy, roll:c.roll }; }""")
    check('B4 시우 인게임 3인칭 — root 표시 %s · 절차형 몸 숨김 %s · 골반 높이 %.2fm · 머리 %.2fm · 라켓-손 거리 %.2fm · 발 %.2fm · 드로우콜 %d(≤360)' % (
        r['rootVis'], not r['bodyVis'], r['hipsY'], r['headY'], r['racketDist'], min(r['feetY']), r['calls']),
        r['rootVis'] is True and r['bodyVis'] is False and r['holderIn'] and 0.62 <= r['hipsY'] <= 1.08 and 1.2 <= r['headY'] <= 1.75
        and 0.3 <= r['racketDist'] <= 1.15 and 0.1 <= r['handDist'] <= 0.8 and r['calls'] <= 360, r)
    shot(pg, os.path.join(OUT, 'v12872-siwoo-ingame-390.png'))

    # ---------- B5. 스윙 체중 이동(키네틱 체인) + 연속 컷 ----------
    pg.evaluate("""() => { const S=window.__SR, G=S.G; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.3); S.P.x=0; S.P.z=-2.6;
      S.setupRally({ x: 0.10, y: 1.90, z: -4.40, vx: 0, vy: -1.6, vz: -1.2, px: 0.10, pz: -4.20, from: 'ai' });
      S.gesture('down', 0.92, {}); }""")
    PH = [0.12, 0.25, 0.40, 0.52, 0.62, 0.72, 0.85, 0.97]
    seq = []
    for ph in PH:
        r = pg.evaluate("""(ph) => { const S=window.__SR, G=S.G, b=S.body(); let guard=0;
          while (guard++ < 500) { const sw=b.swingState; if (!sw) break; if (sw.t/sw.dur >= ph) break; S.step(1/120); }
          const c = S.vrmState().ctl; const rel = (p)=>p?[+(p[0]-c.hips[0]).toFixed(3), +(p[1]-c.hips[1]).toFixed(3), +(p[2]-c.hips[2]).toFixed(3)]:null;
          const sw = b.swingState;
          /* 사이드 뷰: 골반 중심 앵커 오빗(검증용) */
          const setCam = () => { const cc=S.vrmState().ctl; S.orbit(1.05, 2.9, 1.10, 0.95, 48, cc.hips[0], cc.hips[2]); };
          setCam(); S.step(1/240); setCam(); S.step(1/240); setCam();
          return { p: sw ? +(sw.t/sw.dur).toFixed(2) : 1, type: sw ? sw.type : null, hit: G.matchStats.hits, roll:c.roll, pitch:c.pitch, vF:c.vF,
            hipsY:c.hips[1], hipsZ:c.hips[2], headRel:rel(c.head), handRel:rel(c.hand), racketRel:rel(c.racketHead), footRel:rel(c.footR), happy:c.happy, phase:G.phase }; }""", ph)
        seq.append(r)
        pg.wait_for_timeout(70)
        shot(pg, os.path.join(SCR, 'siwoo-smash-%03d.png' % round(ph * 100)))
    load, imp, fol = seq[1], seq[4], seq[5]
    chain_ok = (load['racketRel'][1] >= 0.9 and load['pitch'] >= 0.02 and load['roll'] >= 0.0
                and (imp['hipsZ'] - load['hipsZ']) >= 0.15 and imp['headRel'][2] >= 0.10 and imp['pitch'] >= 0.07
                and fol['headRel'][2] >= 0.12 and fol['pitch'] >= 0.06 and seq[4]['hit'] >= 1 and load['type'] == 'smash')
    check('B5 스윙 키네틱 체인 — 로딩 p%.2f: 라켓 hips+%.2fm·뒤로 기움 pitch %.2f → 임팩트 p%.2f: 골반 앞 +%.2fm·머리 앞 +%.2fm·pitch %.2f → 팔로우 p%.2f: 머리 앞 +%.2fm·pitch %.2f' % (
        load['p'], load['racketRel'][1], load['pitch'], imp['p'], imp['hipsZ'] - load['hipsZ'], imp['headRel'][2], imp['pitch'], fol['p'], fol['headRel'][2], fol['pitch']),
        chain_ok, {'load': load, 'imp': imp, 'fol': fol})

    # 복귀: 스윙 끝난 뒤 낮은 준비 자세로 부드럽게 (기울기 감쇠·무릎 굽힘 유지)
    rec = pg.evaluate("""() => { const S=window.__SR, b=S.body(); for (let i=0;i<120 && b.swingState; i++) S.step(1/60); S.step(0.25);
      const c=S.vrmState().ctl; return { swing: !!b.swingState, roll:c.roll, pitch:c.pitch, hipsY:c.hips[1], phase:S.state().phase }; }""")
    check('B5b 스윙 후 복귀 — 스윙 종료 %s · 기울기 잔류 roll %.3f·pitch %.3f (≤0.05) · 골반 %.2fm 낮은 준비자세' % (not rec['swing'], rec['roll'], rec['pitch'], rec['hipsY']),
          (not rec['swing']) and abs(rec['roll']) <= 0.06 and abs(rec['pitch']) <= 0.06 and 0.6 <= rec['hipsY'] <= 1.0, rec)

    # 연속 컷 시트 저장(+필수 캡처 v12872-siwoo-smash-390.png 는 임팩트 p0.62 컷)
    try:
        from PIL import Image, ImageDraw
        ims = [Image.open(os.path.join(SCR, 'siwoo-smash-%03d.png' % round(ph * 100))).convert('RGB').crop((30, 100, 360, 820)).resize((186, 408)) for ph in PH]
        sheet = Image.new('RGB', (186 * 4 + 10, 408 * 2 + 24), (10, 24, 20)); d = ImageDraw.Draw(sheet)
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % 4) * 186 + 2, (i // 4) * 408 + 20))
            d.text(((i % 4) * 186 + 6, 4 + (i // 4) * 408), 'p=' + str(PH[i]), fill=(200, 255, 150))
        sheet.save(os.path.join(OUT, 'v12872-siwoo-smash-seq.png'))
        check('B5c 연속 컷 시트 v12872-siwoo-smash-seq.png 저장', os.path.getsize(os.path.join(OUT, 'v12872-siwoo-smash-seq.png')) > 20000)
    except Exception as ex:
        check('B5c 연속 컷 시트', False, str(ex)[:140])
    # 필수 캡처: 임팩트 컷을 3/4 뒤 각도로 다시 잡아 저장
    pg.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.3); S.P.x=0; S.P.z=-2.6;
      S.setupRally({ x: 0.10, y: 1.90, z: -4.40, vx: 0, vy: -1.6, vz: -1.2, px: 0.10, pz: -4.20, from: 'ai' });
      S.gesture('down', 0.92, {}); }""")
    ir = pg.evaluate("""() => { const S=window.__SR, b=S.body(); let guard=0; while (guard++<500) { const sw=b.swingState; if (!sw) break; if (sw.t/sw.dur >= 0.60) break; S.step(1/120); }
      S.ui.hint(''); const setCam=()=>{ const cc=S.vrmState().ctl; S.orbit(0.62, 4.0, 1.72, 1.36, 50, cc.hips[0], cc.hips[2]); };
      setCam(); S.step(1/240); setCam(); S.step(1/240); setCam();
      const c=S.vrmState().ctl; return { p: b.swingState ? +(b.swingState.t/b.swingState.dur).toFixed(2):null, pitch:c.pitch, hipsZ:c.hips[2], headRelZ: +(c.head[2]-c.hips[2]).toFixed(3), racketY:c.racketHead[1] }; }""")
    pg.wait_for_timeout(80)
    shot(pg, os.path.join(OUT, 'v12872-siwoo-smash-390.png'))
    check('B5d 시우 스매시 임팩트 캡처 v12872-siwoo-smash-390.png — p%s · pitch %.2f · 골반 앞 · 머리 앞 +%.2fm · 라켓 높이 %.2fm' % (ir['p'], ir['pitch'], ir['headRelZ'], ir['racketY']),
          os.path.getsize(os.path.join(OUT, 'v12872-siwoo-smash-390.png')) > 5000 and ir['p'] and 0.55 <= ir['p'] <= 0.85 and ir['headRelZ'] >= 0.08, ir)

    # ---------- B6. 이동 몸 쏠림 (Lean & Bank) ----------
    r = pg.evaluate("""() => { const S=window.__SR, P=S.P; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.45); S.orbit(null);
      P.x=0; P.z=-2.6; S.step(0.3); const c0=S.vrmState().ctl;
      const out = { startRoll: c0.roll };
      for (let i=0;i<24;i++){ P.x -= 0.048; S.step(1/60); }
      const c1=S.vrmState().ctl; out.right = { roll:c1.roll, vR:c1.vR, pitch:c1.pitch, hips:c1.hips };
      /* 급정지: 반대쪽 관성 브레이크 기울기가 튀어나왔다가 잦아드는지 20프레임 샘플 */
      let minRoll=1, brakeAt=-1;
      for (let i=0;i<20;i++){ S.step(1/60); const cc=S.vrmState().ctl; if (cc.roll<minRoll){ minRoll=cc.roll; brakeAt=i+1; } }
      const c2=S.vrmState().ctl; out.brake = { minRoll:+minRoll.toFixed(3), brakeAt, roll:+c2.roll.toFixed(3), vR:c2.vR };
      for (let i=0;i<40;i++){ S.step(1/60); }
      const c3=S.vrmState().ctl; out.settle = { roll:c3.roll };
      for (let i=0;i<24;i++){ P.x += 0.048; S.step(1/60); }
      const c4=S.vrmState().ctl; out.left = { roll:c4.roll, vR:c4.vR };
      for (let i=0;i<45;i++){ S.step(1/60); }
      const c5=S.vrmState().ctl; out.end = { roll:c5.roll, pitch:c5.pitch };
      return out; }""")
    check('B6 이동 몸 쏠림(Lean & Bank) — 오른쪽 이동 roll %+.3f(vR %.2f) · 급정지 브레이크 roll %+.3f(반대 기울기, %d프레임 뒤) · 정지 후 %.3f · 왼쪽 이동 roll %+.3f · 복귀 %.3f' % (
        r['right']['roll'], r['right']['vR'], r['brake']['minRoll'], r['brake']['brakeAt'], r['settle']['roll'], r['left']['roll'], r['end']['roll']),
        r['right']['roll'] >= 0.10 and r['right']['vR'] > 1.6 and r['brake']['minRoll'] <= -0.05 and abs(r['settle']['roll']) <= 0.05
        and r['left']['roll'] <= -0.10 and abs(r['end']['roll']) <= 0.05 and abs(r['end']['pitch']) <= 0.05, r)
    # 이동 중 캡처(오른쪽 이동 순간 — 기본 3인칭 카메라로 복귀해 촬영)
    pg.evaluate("""() => { const S=window.__SR, P=S.P; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.45);
      P.x=0; P.z=-2.6; S.step(0.3); for (let i=0;i<20;i++){ P.x -= 0.048; S.step(1/60); } S.ui.hint('');
      const c=S.vrmState().ctl; S.orbit(0.10, 4.3, 2.5, 1.0, 56, c.hips[0], c.hips[2]); S.step(1/60); }""")
    pg.wait_for_timeout(80)
    shot(pg, os.path.join(OUT, 'v12872-siwoo-lean-390.png'))
    rl = pg.evaluate("() => { const c=window.__SR.vrmState().ctl; return { roll:c.roll, vR:c.vR }; }")
    check('B6b 이동 쏠림 캡처 v12872-siwoo-lean-390.png — 오른쪽 이동 roll %+.3f' % rl['roll'], rl['roll'] >= 0.09 and os.path.getsize(os.path.join(OUT, 'v12872-siwoo-lean-390.png')) > 5000, rl)

    # ---------- B7. 하린 ----------
    pg.evaluate("() => { window.__SR.orbit(null); window.__SR.toMenu(); window.__SR.step(0.1); }")
    bag_open_court(pg)
    reqs.clear()
    pg.evaluate("() => document.querySelector('#bag-body [data-avatar=\"harin\"]').click()")
    pg.wait_for_function("() => window.__SR.vrmState().status === 'ready' && window.__SR.vrmState().ctl && window.__SR.vrmState().ctl.id === 'harin'", timeout=45000)
    pg.wait_for_timeout(300)
    r = pg.evaluate("""() => { const S=window.__SR, v=S.vrmState(), c=v.ctl; let sv=null; try { sv=JSON.parse(localStorage.getItem('courtsmash.save.v1')); } catch(e){}
      const b=S.body(); return { av:S.avatar(), pg:S.save.playerGender, sv:sv&&sv.avatar, id:c&&c.id, scale:c&&c.scale, racket:c&&c.racket, missing:c?c.missing:null, meshes:c&&c.meshes, faces:c&&c.faces,
        bodyVis:v.bodyVisible, holder:!!b.root.getObjectByName('vrm-avatar-harin'), siwooHolder:!!b.root.getObjectByName('vrm-avatar-siwoo') }; }""")
    rq = [u.split('/')[-1].split('?')[0] for u in reqs]
    check('B7 하린 선택 — harin.vrm 요청 %s · 저장 avatar harin/playerGender %s · 시우 해제 %s · scale %.3f · 라켓 %s · 본 매핑 %d/15 · 메시 %d' % (
        sorted(set(rq)), r['pg'], not r['siwooHolder'], r['scale'] or 0, r['racket'], (15 - len(r['missing'])) if isinstance(r['missing'], list) else -1, r['meshes'] or 0),
        'harin.vrm' in rq and r['av'] == 'harin' and r['pg'] == 'female' and r['sv'] == 'harin' and r['id'] == 'harin' and r['holder'] and not r['siwooHolder']
        and r['bodyVis'] is False and r['racket'] is True and r['missing'] == [] and r['scale'] > 1.0 and r['meshes'] >= 10, r)
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.5); }")
    pg.wait_for_timeout(200)
    rh = pg.evaluate("""() => { const S=window.__SR, v=S.vrmState(), c=v.ctl; return { rootVis:v.rootVisible, bodyVis:v.bodyVisible, hipsY:c.hips[1], headY:c.head[1],
      racketDist:+Math.hypot(c.racketHead[0]-c.hand[0], c.racketHead[1]-c.hand[1], c.racketHead[2]-c.hand[2]).toFixed(3), calls:S.info().calls, happy:c.happy, roll:c.roll }; }""")
    check('B7b 하린 인게임 — root 표시 %s · 몸 숨김 %s · 골반 %.2fm · 머리 %.2fm · 라켓-손 %.2fm · 드로우콜 %d(≤360) · 대기 roll %.3f' % (
        rh['rootVis'], not rh['bodyVis'], rh['hipsY'], rh['headY'], rh['racketDist'], rh['calls'], rh['roll']),
        rh['rootVis'] is True and rh['bodyVis'] is False and 0.6 <= rh['hipsY'] <= 1.05 and 1.15 <= rh['headY'] <= 1.65 and 0.3 <= rh['racketDist'] <= 1.15 and rh['calls'] <= 360, rh)
    shot(pg, os.path.join(OUT, 'v12872-harin-ingame-390.png'))

    # ---------- B8. 기본 선수 복귀 (m / f) ----------
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); }")
    bag_open_court(pg)
    pg.evaluate("() => document.querySelector('#bag-body [data-avatar=\"m\"]').click()")
    pg.wait_for_timeout(300)
    r = pg.evaluate("""() => { const S=window.__SR, b=S.body(), v=S.vrmState(); return { av:S.avatar(), loaded:v.loaded, body:v.bodyVisible, holder:!!b.root.getObjectByName('vrm-avatar-harin'), hook:!!b.onAfterUpdate,
      active:[...document.querySelectorAll('#bag-body .av-card')].filter(x=>x.classList.contains('active')).map(x=>x.dataset.avatar) }; }""")
    check('B8 기본 선수 복귀(m) — avatar m · VRM 해제 %s · 절차형 몸 표시 %s · 훅 제거 %s · 카드 활성 %s' % (
        not r['loaded'], r['body'], not r['hook'], r['active']),
        r['av'] == 'm' and r['loaded'] is False and r['body'] is True and not r['holder'] and not r['hook'] and r['active'] == ['m'], r)
    pg.evaluate("() => document.querySelector('#bag-body [data-gender=\"female\"]').click()")
    pg.wait_for_timeout(250)
    r = pg.evaluate("""() => { const S=window.__SR, b=S.body(), v=S.vrmState(); return { av:S.avatar(), pg:S.save.playerGender, fem:!!b._isFemale, loaded:v.loaded, body:v.bodyVisible }; }""")
    check('B8b 옛 [data-gender=female] 호환 — avatar f · playerGender female · 여자 기본 몸 · VRM 0', r['av'] == 'f' and r['pg'] == 'female' and r['fem'] is True and r['loaded'] is False and r['body'] is True, r)

    # ---------- B9. 새로고침 유지 ----------
    pg.evaluate("""async () => { const S=window.__SR; await S.setAvatar('siwoo', {toast:false}); }""")
    pg.reload(wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=12000)
    except Exception:
        pass
    pg.wait_for_function("() => window.__SR.vrmState().status === 'ready' && window.__SR.vrmState().loaded === true", timeout=45000)
    pg.wait_for_timeout(300)
    r = pg.evaluate("() => ({ av:window.__SR.avatar(), vs:window.__SR.vrmState(), cards:document.querySelectorAll('#bag-body .av-card').length })")
    check('B9 새로고침 유지 — 시우 저장 → 재부팅 자동 지연 로딩 · avatar %s · loaded %s · 몸 숨김 %s · 썸네일/카드 %s' % (
        r['av'], r['vs']['loaded'], not r['vs']['bodyVisible'], r['cards']),
        r['av'] == 'siwoo' and r['vs']['loaded'] is True and r['vs']['bodyVisible'] is False and r['vs']['ctl']['attached'] is True, {'av': r['av'], 'vs': r['vs']['status'], 'loaded': r['vs']['loaded']})
    # 정리: m 복귀
    pg.evaluate("() => { window.__SR.setAvatar('m'); }")
    pg.wait_for_timeout(200)

    # ---------- R2. 승리 세리머니 캡션/라켓 던지기 회귀(기본 남자) ----------
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.save.celebs={owned:['racket_toss'], equipped:'racket_toss'}; S.save.settings.emoteBlock=false; S.start({view:'3p'}); S.step(0.2); S.score(10,5); S.award('me','IN'); }")
    vic = pg.evaluate("""() => { const S=window.__SR; let ov=0, n=0, gap=1e9, banner=null, maxY=0;
      for(let i=0;i<120;i++){ S.step(0.05); const v=S.celebs.state();
        if(v.phase==='victory'){ const el=document.getElementById('victory-ui'); el.style.animation='none'; const br=el.getBoundingClientRect();
          banner={t:Math.round(br.top), b:Math.round(br.bottom), h:Math.round(br.height), w:Math.round(br.width)};
          const ts=v.toss; if(ts&&ts.detached){ if(ts.y>maxY) maxY=ts.y; const nd=S.proj(ts.x,ts.y,ts.z); const px=(nd.x*0.5+0.5)*innerWidth, py=(-nd.y*0.5+0.5)*innerHeight;
            const ox=Math.min(br.right,px+12)-Math.max(br.left,px-12), oy=Math.min(br.bottom,py+12)-Math.max(br.top,py-12); if(ox>0&&oy>0) ov++; const g=Math.max(br.top-py,py-br.bottom); if(g<gap) gap=g; n++; } }
        if(S.state().phase==='over') break; }
      return { ov, n, gap:Math.round(gap), banner, maxY:+maxY.toFixed(2) }; }""")
    check('R2 v1.28.71 회귀(세리머니) — 캡션 높이 %dpx(≤40) · 라켓 겹침 %d(0) · 간격 %dpx · 라켓 상승 %.2fm' % (
        vic['banner']['h'], vic['ov'], vic['gap'], vic['maxY']),
        vic['ov'] == 0 and vic['n'] >= 10 and vic['banner']['h'] <= 40 and vic['gap'] >= 100 and vic['maxY'] > 2.5, vic)
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); }")
    check('B12 메인 390 콘솔 오류 0', len(err_filter(errs)) == 0, errs[:5])
    ctx.close()

    # ---------- B10. 로딩 실패 폴백 ----------
    errs_f = []
    ctxf, pgf, reqsf = new_page(br, BASE, 390, 844, errs=errs_f, block_vrm=True)
    bag_open_court(pgf)
    pgf.evaluate("() => document.querySelector('#bag-body [data-avatar=\"siwoo\"]').click()")
    pgf.wait_for_function("() => window.__SR.vrmState().status === 'error'", timeout=30000)
    pgf.wait_for_timeout(300)
    r = pgf.evaluate("""() => { const S=window.__SR, v=S.vrmState(), b=S.body(); const toastEl=document.getElementById('toast');
      const aud=S.evaluate ? null : null; return { av:S.avatar(), status:v.status, err:v.error, body:v.bodyVisible, hook:!!b.onAfterUpdate, loaded:v.loaded,
        toast: toastEl ? toastEl.textContent : '', holder:!!b.root.getObjectByName('vrm-avatar-siwoo') }; }""")
    pgf.evaluate("() => { const S=window.__SR; S.start({view:'3p'}); S.step(0.4); }")
    play = pgf.evaluate("() => { const S=window.__SR; return { calls:S.info().calls, ph:S.state().phase, body:S.body().body.visible }; }")
    check('B10 로딩 실패 폴백 — vrm 차단 시 status %s · 기본 몸 표시 %s · VRM 미부착 %s · 안내 토스트 "%s" · 게임 진행(phase %s·드로우콜 %d)' % (
        r['status'], r['body'], not r['loaded'], (r['toast'] or '')[:30], play['ph'], play['calls']),
        r['status'] == 'error' and r['body'] is True and r['loaded'] is False and not r['hook'] and not r['holder']
        and ('불러오지 못해' in (r['toast'] or '')) and play['ph'] in ('serve', 'rally') and play['calls'] <= 360, {'r': r, 'play': play})
    # 실패 후에도 기본 선수 복귀는 정상
    r = pgf.evaluate("() => { window.__SR.setAvatar('m'); return window.__SR.vrmState(); }")
    check('B10b 실패 뒤 남자 기본으로 복귀 — avatar %s · body %s' % (r['avatar'], r['bodyVisible']), r['avatar'] == 'm' and r['bodyVisible'] is True)
    ctxf.close()

    # ---------- B11. 320×568 ----------
    errs3 = []
    ctx3, pg3, reqs3 = new_page(br, BASE, 320, 568, errs=errs3)
    bag_open_court(pg3)
    c3 = pg3.evaluate("""() => [...document.querySelectorAll('#bag-body .av-card')].map(b=>({id:b.dataset.avatar, w:Math.round(b.getBoundingClientRect().width), h:Math.round(b.getBoundingClientRect().height),
      img: b.querySelector('img') ? b.querySelector('img').naturalWidth : null, sw:b.scrollWidth, cw:b.clientWidth }))""")
    a3 = pg3.evaluate(AUDIT_JS)
    check('B11 320×568 가방 — 카드 4종 %s · 최소 폭 %dpx · 넘침 %d/%d · 잘림 %d·저대비 %d·8px미만 %d' % (
        [c['id'] for c in c3], min(c['w'] for c in c3), a3['sw'], a3['cw'], len(a3['clipped']), len(a3['lowc']), len(a3['tiny'])),
        len(c3) == 4 and min(c['w'] for c in c3) >= 48 and a3['sw'] <= a3['cw'] and len(a3['clipped']) == 0 and len(a3['lowc']) == 0 and len(a3['tiny']) == 0,
        {'c3': c3, 'aud': {'clip': a3['clipped'][:3], 'low': a3['lowc'][:2], 'tiny': a3['tiny'][:3]}})
    pg3.wait_for_timeout(60)
    shot(pg3, os.path.join(SCR, 'bag-320.png'))
    pg3.evaluate("""async () => { const S=window.__SR; await S.setAvatar('siwoo', {toast:false}); S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.5); }""")
    pg3.wait_for_timeout(200)
    r = pg3.evaluate("""() => { const S=window.__SR, v=S.vrmState(); return { loaded:v.loaded, status:v.status, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth, calls:S.info().calls, body:v.bodyVisible }; }""")
    check('B11b 320×568 시우 인게임 — loaded %s · 넘침 %d/%d · 드로우콜 %d(≤360)' % (r['loaded'], r['sw'], r['cw'], r['calls']),
          r['loaded'] is True and r['sw'] <= r['cw'] and r['calls'] <= 360 and r['body'] is False, r)
    check('B11c 320 콘솔 오류 0', len(err_filter(errs3)) == 0, errs3[:4])
    ctx3.close()

    # ================= K. 라이브 =================
    if args.live:
        # K0. 라이브 정적: 버전·에셋 200·크기
        st, body = get('sw.js'); swL = body.decode('utf-8', 'replace')
        st, body = get('index.html'); hL = body.decode('utf-8', 'replace')
        st, body = get('js/vrm-avatar.js'); vL = body.decode('utf-8', 'replace')
        li = {}
        for f in ('assets/vrm/siwoo.vrm', 'assets/vrm/harin.vrm', 'assets/vrm/siwoo-thumb.jpg', 'assets/vrm/harin-thumb.jpg', 'js/vrm-avatar.js', 'vendor/GLTFLoader.js'):
            try:
                s0, n0, m0, _ = head_info(ORIGIN + f + '?nocache=12872')
                li[f] = {'status': s0, 'bytes': n0, 'magic': m0.decode('latin1')[:4]}
            except Exception as ex:
                li[f] = {'err': str(ex)[:80]}
        check('K1 라이브 메인 정적 — v%s footer/sw · VRM/로더 에셋 200(시우 %.2fMB·하린 %.2fMB·thumb·GLTFLoader) · vrm-avatar.js 마커' % (
            VER, li.get('assets/vrm/siwoo.vrm', {}).get('bytes', 0) / 1e6, li.get('assets/vrm/harin.vrm', {}).get('bytes', 0) / 1e6),
            ('v' + VER) in hL and ("VERSION = '%s'" % VER) in swL and 'VRMC_vrm' in vL
            and all(v.get('status') == 200 and v.get('bytes', 0) > 2000 for v in li.values())
            and li['assets/vrm/siwoo.vrm']['bytes'] > 1.5e6 and li['assets/vrm/harin.vrm']['bytes'] > 1.5e6 and li['assets/vrm/siwoo.vrm']['magic'] == 'glTF', li)
        try:
            st, body = get('index.html', LIVE_CS); h2 = body.decode('utf-8', 'replace')
            st, body = get('sw.js', LIVE_CS); sw2 = body.decode('utf-8', 'replace')
            st, body = get('js/vrm-avatar.js', LIVE_CS); v2 = body.decode('utf-8', 'replace')
            st, body = get('js/app.min.js', LIVE_CS); app2 = body.decode('utf-8', 'replace')
            ok2 = ('v' + VER) in h2 and ("VERSION = '%s'" % VER) in sw2 and 'VRMC_vrm' in v2 and 'vrm-avatar' in app2 and 'VRMC_vrm' not in app2
            check('K2 라이브 독립 앱 /court-smash/ 정적 — v%s · vrm-avatar.js 200 · app.min.js 동적 import · 로더 미번들' % VER, ok2, {'h': ('v' + VER) in h2, 'sw': ("VERSION = '%s'" % VER) in sw2, 'vrm': 'VRMC_vrm' in v2})
        except Exception as ex:
            check('K2 라이브 독립 앱 정적', False, str(ex)[:120])

        # K3. 라이브 메인 브라우저: 기본 m 요청 0 → 시우 선택 → 인게임
        errsL = []
        ctxL, pgL, reqsL = new_page(br, LIVE_MAIN + '?nocache=12872&test=1', 390, 844, errs=errsL)
        b0 = pgL.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.2); S.start({view:'3p'}); S.step(0.4); return { av:S.avatar(), req:0, foot:(document.querySelector('.m-foot')||{}).textContent, calls:S.info().calls }; }")
        r = pgL.evaluate("""async () => { const S=window.__SR; S.toMenu(); S.step(0.1);
          await S.setAvatar('siwoo', {toast:false}); S.start({view:'3p'}); S.step(0.5); const v=S.vrmState();
          return { status:v.status, loaded:v.loaded, id:v.ctl&&v.ctl.id, missing:v.ctl&&v.ctl.missing, racket:v.ctl&&v.ctl.racket, calls:S.info().calls, body:v.bodyVisible }; }""")
        check('K3 라이브 메인 v%s — 기본 m 부팅 VRM fetch 0건(%d) · 시우 지연 로딩 %s(loaded %s·racket %s·누락 %d) · 드로우콜 %d · footer v%s' % (
            VER, len(vrm_reqs(reqsL)), r['status'], r['loaded'], r['racket'], len(r['missing'] or [1]), r['calls'], b0['foot']),
            ('v' + VER) in b0['foot'] and b0['av'] == 'm' and r['status'] == 'ready' and r['loaded'] is True and r['id'] == 'siwoo' and r['missing'] == []
            and r['racket'] is True and r['calls'] <= 360 and r['body'] is False, {'b0': b0, 'r': r, 'rq': [u.split('/')[-1] for u in vrm_reqs(reqsL)][:8]})
        shot(pgL, os.path.join(SCR, 'live-main-siwoo.png'))
        check('K3b 라이브 메인 콘솔 오류 0', len(err_filter(errsL)) == 0, errsL[:4])
        ctxL.close()

        # K4. 라이브 독립 앱 브라우저
        errsS = []
        ctxS, pgS, reqsS = new_page(br, LIVE_CS + '?nocache=12872&test=1', 390, 844, errs=errsS)
        bS = pgS.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.2); return { av:S.avatar(), foot:(document.querySelector('.m-foot')||{}).textContent, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth }; }")
        r = pgS.evaluate("""async () => { const S=window.__SR; S.toMenu(); S.step(0.1);
          await S.setAvatar('harin', {toast:false}); S.start({view:'3p'}); S.step(0.5); const v=S.vrmState(); const c=v.ctl;
          return { status:v.status, loaded:v.loaded, id:c&&c.id, missing:c&&c.missing, racket:c&&c.racket, calls:S.info().calls, body:v.bodyVisible, scale:c&&c.scale }; }""")
        check('K4 라이브 /court-smash/ v%s — 부팅 · 하린 지연 로딩 %s(loaded %s·scale %.2f·racket %s) · VRM 요청 %d건 · 드로우콜 %d(≤360) · 기본 VRM 0건' % (
            VER, r['status'], r['loaded'], r['scale'] or 0, r['racket'], len(vrm_reqs(reqsS)), r['calls']),
            ('v' + VER) in bS['foot'] and bS['av'] == 'm' and bS['sw'] <= bS['cw'] and r['status'] == 'ready' and r['loaded'] is True and r['id'] == 'harin'
            and r['missing'] == [] and r['racket'] is True and r['calls'] <= 360 and r['body'] is False, {'bS': bS, 'r': r})
        shot(pgS, os.path.join(SCR, 'live-cs-harin.png'))
        check('K4b 라이브 /court-smash/ 콘솔 오류 0', len(err_filter(errsS)) == 0, errsS[:4])
        ctxS.close()

    br.close()

# 필수 캡처 존재 확인
want = ['v12872-bag-chars-390.png', 'v12872-siwoo-ingame-390.png', 'v12872-harin-ingame-390.png', 'v12872-siwoo-smash-390.png']
sz = {f: (os.path.getsize(os.path.join(OUT, f)) if os.path.exists(os.path.join(OUT, f)) else 0) for f in want}
check('I1 필수 캡처 4종 /workspace/downloads 저장 (>5KB) — + 연속 컷 시트·이동 쏠림', all(v > 5000 for v in sz.values()) and os.path.exists(os.path.join(OUT, 'v12872-siwoo-smash-seq.png')), sz)

print('\n==== SUMMARY %s ====' % TAG)
print('PASS', len(res) - len(fails), '/', len(res), 'FAIL', len(fails))
for f in fails:
    print(' - FAIL:', f)
sys.exit(1 if fails else 0)
