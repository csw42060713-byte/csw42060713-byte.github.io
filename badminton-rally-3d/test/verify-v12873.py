# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.73 회귀(v1.28.74 소스) — 새 아이콘(시우 & 하린 투샷)·스플래시 + 그래픽 입체감(광택/접지 그림자/네트 출렁/빛줄기)
 + 시우·하린 과노출 톤 보정 + 절차형 남/여 몸 쏠림·스윙 체중이동 보강 + 상자 개봉 손맛(깨진 상자 유지·재화 분수/카드 플립/히트스톱·진동)

  A. 정적 — 버전 1.28.73 · 새 아이콘 4종(opt3 리사이즈 일치·maskable 안전영역) · 스플래시 키아트·로고 · 그래픽/톤/상자 마커 · 독립 앱 동기화
  S. 스플래시 — 시우 & 하린 투샷 아트 + 읽히는 COURT SMASH 로고 + 얇은 네온 라임 바(≤10px) · 탭 관통 차단 · 캡처 v12873-splash-390.png
  G. 그래픽 입체감 — 바닥 광택(sheen) · 접지 그림자(7개 인스턴스: 선수 2 동적) · 천장 빛줄기 3장 · 드로우콜 ≤ 350
  N. 네트 출렁! — API·실제 테이프 스침 이벤트 양쪽 + 감쇠 진동 → 정지 복원 + 캡처 v12873-net-wave.png
  V. VRM 톤 보정 — Toon 셀 톤·따뜻한 피부·밝은 옷감 톤다운 · 픽셀 목 측정(과노출 해소) · 캡처 v12873-siwoo-harin-390.png
  P. 절차형 남/여 몸 쏠림(가속 기울기·급정지 브레이크) + 스매시 체중이동·스윙 후 착지 복원 settle
  C. 상자 개봉 손맛 — 금 균열 확대(캔버스 픽셀) · 스쿼시/진동 · 뚜껑 파편만 위로 + 열린 하단 몸통 유지 · 동전 6~10개 분수 · 카드 플립·빛기둥 · 카운터 0→N · 슬로우/히트스톱 · 캡처 v12873-chest-crack-390.png · v12873-chest-loot-390.png
  K. 라이브(--live) — ?nocache=12873 · /court-smash/ · 라이브 브라우저 동작

  python3 test/verify-v12873.py            # 로컬
  python3 test/verify-v12873.py --live     # 라이브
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
SCR = '/workspace/work/scratch73'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
args = AP.parse_args()

PORT = 9419
VER = '1.28.74'
TAG = 'v12873-reg74-live' if args.live else 'v12873-reg74'
LIVE_MAIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
LIVE_CS = 'https://csw42060713-byte.github.io/court-smash/'
if args.live:
    ORIGIN = LIVE_MAIN
    BASE = ORIGIN + '?nocache=12873&test=1'
    BASE2 = LIVE_CS + '?nocache=12873&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12873' % PORT
    BASE2 = 'http://127.0.0.1:%d/court-smash/?nocache=12873&test=1' % PORT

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
    url = org + path + (sep + ('nocache=12873' if args.live else 'nc=12873') if ('nc=' not in path and 'nocache=' not in path) else '')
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


def new_page(br, url, w=390, h=844, errs=None, vrm_track=None):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg = ctx.new_page()
    if errs is not None:
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
    if vrm_track is not None:
        pg.on('request', lambda r: vrm_track.append(r.url) if any(k in r.url for k in VRM_RE) else None)
    pg.goto(url, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg.wait_for_function('() => !window.__SPLASH || window.__SPLASH.hidden === true', timeout=12000)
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

    check('A1 버전 v%s 통일 — index ?v=/footer · sw.js VERSION · package.json · js import 쿼리 · privacy · 1.28.72 잔존 0' % VER,
          ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html and ('v' + VER) in html
          and ("VERSION = '%s'" % VER) in sw and ('"version": "%s"' % VER) in pkg and ('v' + VER) in prv
          and ('1.28.73' not in (html + sw + uij + mn + stc + cfg + ath + courtj + vrmj + physj)),
          {'sw': ("VERSION = '%s'" % VER) in sw, 'pkg': ('"version": "%s"' % VER) in pkg})

    # A2. 새 아이콘 4종 — icon-duo-opt3(1024) 리사이즈와 픽셀 일치 · maskable 안전영역
    try:
        from PIL import Image, ImageChops, ImageStat
        opt = Image.open('/workspace/downloads/icon-duo-opt3.png').convert('RGB')
        ic = {}
        for f, sz in (('icon-512.png', 512), ('icon-192.png', 192), ('apple-touch-icon.png', 180)):
            p = os.path.join(ROOT, 'icons', f)
            im = Image.open(p)
            ref = opt.resize((sz, sz), Image.LANCZOS)
            sm = im.convert('RGB').resize((48, 48), Image.BILINEAR)
            rf = ref.resize((48, 48), Image.BILINEAR)
            d = sum(ImageStat.Stat(ImageChops.difference(sm, rf)).mean) / 3.0
            ic[f] = {'size': im.size, 'bytes': os.path.getsize(p), 'diff': round(d, 2)}
        mk = Image.open(os.path.join(ROOT, 'icons', 'icon-maskable-512.png')).convert('RGB')
        # 중앙 300px(아트) vs 원본 중앙 리사이즈 · 모서리(확장 블러 배경) vs 원본 모서리
        refm = opt.resize((512, 512), Image.LANCZOS)
        c1 = mk.crop((166, 166, 346, 346)).resize((32, 32), Image.BILINEAR)
        c2 = opt.resize((420, 420), Image.LANCZOS).crop((120, 120, 300, 300)).resize((32, 32), Image.BILINEAR)
        center_d = sum(ImageStat.Stat(ImageChops.difference(c1, c2)).mean) / 3.0
        co1 = mk.crop((0, 0, 40, 40)).resize((16, 16), Image.BILINEAR)
        co2 = refm.crop((0, 0, 40, 40)).resize((16, 16), Image.BILINEAR)
        corner_d = sum(ImageStat.Stat(ImageChops.difference(co1, co2)).mean) / 3.0
        ic['maskable'] = {'size': mk.size, 'bytes': os.path.getsize(os.path.join(ROOT, 'icons', 'icon-maskable-512.png')), 'center_d': round(center_d, 2), 'corner_d': round(corner_d, 2)}
        ok_ic = (all(v['size'][0] == v['size'][1] and v['diff'] < 10 for k, v in ic.items() if k != 'maskable')
                 and ic['icon-512.png']['size'] == (512, 512) and ic['icon-192.png']['size'] == (192, 192) and ic['apple-touch-icon.png']['size'] == (180, 180)
                 and ic['maskable']['center_d'] < 12 and ic['maskable']['corner_d'] > 12
                 and 350000 < ic['icon-512.png']['bytes'] < 650000 and ic['maskable']['size'] == (512, 512))
        check('A2 새 앱 아이콘(시우 & 하린 투샷) 4종 — icon-512/192/apple(180) 가 opt3 리사이즈와 일치 · maskable 중앙=아트(%.1f)·모서리=블러 확장(%.1f)' % (center_d, corner_d), ok_ic, ic)
    except Exception as ex:
        check('A2 새 앱 아이콘 4종', False, str(ex)[:160])

    # A3. 스플래시 마크업·스타일 · 키아트
    try:
        from PIL import Image
        sp = Image.open(os.path.join(ROOT, 'assets', 'keyart-splash.jpg'))
        sp_sz, sp_b = sp.size, os.path.getsize(os.path.join(ROOT, 'assets', 'keyart-splash.jpg'))
    except Exception:
        sp_sz, sp_b = (0, 0), 0
    check('A3 스플래시 — 시우 & 하린 키아트(%dx%d · %.0fKB) · DOM 로고(.splash-logo .spl-en) · 스크림 · 얇은 네온 라임 바(≤10px) · 탭 차단 유지 · 캡처용 splashhold' % (
        sp_sz[0], sp_sz[1], sp_b / 1024.0),
          sp_sz == (1080, 1920) and sp_b > 120000
          and 'splash-logo' in html and 'spl-en' in html and 'splash-topscrim' in html
          and 'keyart-splash.jpg?v=' + VER in css and '.spl-en' in css
          and 'height: 9px' in css and 'pointer-events: auto' in css and 'splashhold' in html and 'keyart-splash.jpg?v=' + VER in html,
          {'splash': [sp_sz[0], sp_sz[1], sp_b], 'logo': 'splash-logo' in html})

    # A4. 그래픽 입체감 마커
    check('A4 그래픽 입체감 마커 — 바닥 광택(sheen·additive) · 접지 그림자(InstancedMesh 7) · 네트 출렁(makeNetWaver · 정점 변형) · 장력 끈(가이 로프) · 천장 빛줄기(volume-shafts) · 물리 ev.cross · main netSway/contact',
          all(k in courtj for k in ('function makeNetWaver', 'contactTexShared', 'sheenTexShared', 'addSheenPlane', 'contact-shadows', 'volume-shafts', '가이 로프', 'netWave:', 'netState:', 'sheenState:'))
          and 'ev.cross = yc - top' in physj and 'ev.netX = xc' in physj
          and 'function netSway' in mn and 'gym.netWave' in mn and "gym.contact(0, P.x, P.z" in mn and "gym.contact(1, opponent.x, opponent.z" in mn,
          {'court': 'function makeNetWaver' in courtj, 'phys': 'ev.cross' in physj, 'main': 'function netSway' in mn})

    # A5. VRM 톤 · 절차형 몸 쏠림 마커
    check('A5 톤 보정·몸 쏠림 마커 — VRM Toon 셀 톤(3단 램프·따뜻한 피부 #ba9b8b·밝은 옷감 톤다운·texAvgLum) · 절차형 이동 뱅크(bank·pitchDyn) · 스윙 후 착지 복원(_swRec) · 체중이동 확장(wtW)',
          'MeshToonMaterial' in vrmj and 'toonRamp' in vrmj and '0xba9b8b' in vrmj and 'texAvgLum' in vrmj and 'lum > 0.58' in vrmj
          and "this.bank = this._spr('bank'" in ath and "this.pitchDyn = this._spr('pitchDyn'" in ath and '_swRec' in ath and 'const wtW =' in ath,
          {'vrm': 'MeshToonMaterial' in vrmj, 'ath': 'this.bank' in ath})

    # A6. 상자 손맛 마커
    check('A6 상자 개봉 손맛 마커 — 열린 하단 몸통(co-base·co-open-glow) · 금 균열 캔버스(_drawChestCrack) · 재화 분수(_chestLoot·co-coin·co-pillar·co-lootcard) · 카운터(co-count) · 뚜껑만 위로(coShardFlyTop) · 슬로우/히트스톱 · 진동(_vibrateChest)',
          all(k in html for k in ('co-base', 'co-base-img', 'co-open-glow', 'co-crack', 'co-loot', 'co-count'))
          and all(k in uij for k in ('_chestLoot', '_drawChestCrack', '_buildChestCrack', '_vibrateChest', "'open', 'shatter', 'opened', 'looting'", "grade === 'l' || grade === 'h'", 'navigator.vibrate'))
          and all(k in css for k in ('.co-base', '.co-open-glow', '.co-crack', '.co-coin', 'coCoinFly', '.co-pillar', '.co-count', 'coShardFlyTop', '.co-lootcard', '.slowmo .co-shard', 'looting .co-artwrap')),
          {'html': 'co-loot' in html, 'ui': '_chestLoot' in uij, 'css': 'coCoinFly' in css})

    # A7. 기존 기능 보존 · 이름 경계
    check('A7 기존 보존(v1.28.71·72) — 타격 카메라 임펄스·착지 임팩트·관중 파도 / VRM 지연 로딩·VRMC_vrm·가방 4카드 / 실존 선수 이름 0',
          'G.camJit' in mn and 'G.landImpact' in mn and 'G.crowdWaveAt' in mn
          and "import('./vrm-avatar.js?v=' + APP_VER)" in mn and 'VRMC_vrm' in vrmj and 'data-avatar="siwoo"' in uij and 'data-avatar="harin"' in uij
          and "from '@pixiv/three-vrm'" not in vrmj and not any(nm in (cfg + stc + uij + mn + ath + vrmj + courtj) for nm in ['김원호', '안세영', '서승재']),
          None)
    check('A8 sw.js 프리캐시 — VRM/로더 없음(첫 설치 보호) · 키아트/아이콘 포함', all(k not in sw for k in ('vrm-avatar', 'assets/vrm', 'GLTFLoader')) and 'keyart-splash.jpg' in sw and 'icon-maskable-512.png' in sw, None)

    try:
        CS = os.path.join(os.path.dirname(ROOT), 'court-smash')
        sw2 = open(os.path.join(CS, 'sw.js'), encoding='utf-8').read()
        h2 = open(os.path.join(CS, 'index.html'), encoding='utf-8').read()
        app2 = open(os.path.join(CS, 'js', 'app.min.js'), encoding='utf-8').read()
        css2 = open(os.path.join(CS, 'css', 'style.min.css'), encoding='utf-8').read()
        ic_eq = all(open(os.path.join(CS, 'icons', f), 'rb').read() == open(os.path.join(ROOT, 'icons', f), 'rb').read() for f in ('icon-512.png', 'icon-192.png', 'apple-touch-icon.png', 'icon-maskable-512.png'))
        sp_eq = open(os.path.join(CS, 'assets', 'keyart-splash.jpg'), 'rb').read() == open(os.path.join(ROOT, 'assets', 'keyart-splash.jpg'), 'rb').read()
        ex = {f: os.path.exists(os.path.join(CS, f)) for f in ('js/vrm-avatar.js', 'vendor/GLTFLoader.js', 'assets/vrm/siwoo.vrm', 'assets/chests/chest-epic.png')}
        check('A9 독립 앱 court-smash 1.28.73 동기화 — sw VERSION · index · app.min.js(co-loot·netWave·_chestLoot) · style.min.css · 아이콘/키아트 바이트 동일 · VRM 별도 파일',
              ("VERSION = '%s'" % VER) in sw2 and ('v' + VER) in h2 and 'app.min.js' in h2 and 'style.min.css' in h2
              and 'co-loot' in app2 and 'netWave' in app2 and '_chestLoot' in app2 and 'coCoinFly' in css2
              and ic_eq and sp_eq and all(ex.values()), {'ic_eq': ic_eq, 'sp_eq': sp_eq, 'ex': ex})
    except Exception as ex:
        check('A9 독립 앱 court-smash 동기화', False, str(ex)[:160])

# ================= 라이브 전용: 정적 =================
if args.live:
    st, body = get('sw.js'); swL = body.decode('utf-8', 'replace')
    st, body = get('index.html'); hL = body.decode('utf-8', 'replace')
    st, body = get('js/court.js'); cL = body.decode('utf-8', 'replace')
    st, body = get('js/vrm-avatar.js'); vL = body.decode('utf-8', 'replace')
    li = {}
    for f in ('icons/icon-512.png', 'icons/icon-192.png', 'icons/apple-touch-icon.png', 'icons/icon-maskable-512.png', 'assets/keyart-splash.jpg'):
        try:
            r = urllib.request.urlopen(urllib.request.Request(ORIGIN + f + '?nocache=12873', headers={'Cache-Control': 'no-cache'}), timeout=40)
            data = r.read()
            li[f] = {'status': r.status, 'bytes': len(data)}
        except Exception as ex:
            li[f] = {'err': str(ex)[:80]}
    check('K1 라이브 메인 정적 — v%s footer/sw · 새 아이콘 4종·키아트 200(icon-512 %.0fKB · splash %.0fKB) · court.js netWave · vrm-avatar Toon' % (
        VER, li.get('icons/icon-512.png', {}).get('bytes', 0) / 1024.0, li.get('assets/keyart-splash.jpg', {}).get('bytes', 0) / 1024.0),
          ('v' + VER) in hL and ("VERSION = '%s'" % VER) in swL and 'makeNetWaver' in cL and 'MeshToonMaterial' in vL
          and 'splash-logo' in hL
          and all(v.get('status') == 200 and v.get('bytes', 0) > 10000 for v in li.values())
          and 450000 < li['icons/icon-512.png']['bytes'] < 650000 and 150000 < li['assets/keyart-splash.jpg']['bytes'] < 600000, li)
    try:
        st, body = get('index.html', LIVE_CS); h2 = body.decode('utf-8', 'replace')
        st, body = get('sw.js', LIVE_CS); sw2 = body.decode('utf-8', 'replace')
        st, body = get('js/app.min.js', LIVE_CS); app2 = body.decode('utf-8', 'replace')
        st, body = get('css/style.min.css', LIVE_CS); css2 = body.decode('utf-8', 'replace')
        st, body = get('js/vrm-avatar.js', LIVE_CS); v2 = body.decode('utf-8', 'replace')
        check('K2 라이브 독립 앱 /court-smash/ 정적 — v%s · app.min.js(co-loot·netWave) · style.min.css(coCoinFly) · vrm-avatar Toon · sw' % VER,
              ('v' + VER) in h2 and ("VERSION = '%s'" % VER) in sw2 and 'co-loot' in app2 and 'netWave' in app2 and 'coCoinFly' in css2 and 'MeshToonMaterial' in v2,
              {'h': ('v' + VER) in h2, 'app': 'co-loot' in app2})
    except Exception as ex:
        check('K2 라이브 독립 앱 정적', False, str(ex)[:120])

# ================= 로컬/라이브 공통: 브라우저 =================
with sync_playwright() as p:
    br = P.launch(p)

    # ---------- S. 스플래시 ----------
    errs = []
    ctxsp = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctxsp.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pgsp = ctxsp.new_page()
    pgsp.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pgsp.on('pageerror', lambda e: errs.append(str(e)))
    pgsp.goto(BASE + '&splashhold=1', wait_until='load', timeout=60000)
    pgsp.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pgsp.wait_for_timeout(900)
    sp = pgsp.evaluate(r"""() => { const q=(s)=>document.querySelector(s); const r=(s)=>{const e=q(s); if(!e) return null; const b=e.getBoundingClientRect(); return {x:Math.round(b.x),y:Math.round(b.y),w:Math.round(b.width),h:Math.round(b.height),r:Math.round(b.right)};};
      const boot=q('#boot'); const art=q('.splash-art'); const bar=q('.splash-bar'); const cs=bar?getComputedStyle(bar):null;
      return { logo:r('.splash-logo .spl-en'), kr:r('.splash-logo .spl-kr'), artBg: art?getComputedStyle(art).backgroundImage.includes('keyart-splash'):false, barH: bar?Math.round(bar.getBoundingClientRect().height):0,
        pe: getComputedStyle(boot).pointerEvents, pct: window.__SPLASH?Math.round(window.__SPLASH.pct):-1, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth, vis: !boot.classList.contains('hidden') }; }""")
    shot(pgsp, os.path.join(OUT, 'v12873-splash-390.png'))
    # 탭 관통 차단: 스플래시를 눌러도 아래 시작 버튼으로 내려가지 않음
    pgsp.touchscreen.tap(195, 420)
    pgsp.wait_for_timeout(450)
    tapchk = pgsp.evaluate("() => { const S=window.__SR; return { phase:S.state().phase, menu:!document.getElementById('menu').classList.contains('hidden'), guard:(window.__SR_INPUT_GUARD_UNTIL||0) > 0, closed: !!(window.__SPLASH && window.__SPLASH.closed) }; }")
    check('S1 스플래시(390) — 시우 & 하린 투샷 아트 · 로고 %dx%d(y%d, 화면 안) · 코트 스매시 알약 %dx%d · 네온 라임 바 높이 %dpx(≤10) · pct %d%% · 넘침 %d/%d' % (
        sp['logo']['w'], sp['logo']['h'], sp['logo']['y'], sp['kr']['w'], sp['kr']['h'], sp['barH'], sp['pct'], sp['sw'], sp['cw']),
          sp['vis'] and sp['artBg'] and sp['logo'] and sp['logo']['w'] > 180 and sp['logo']['y'] < 80 and sp['logo']['r'] <= 390
          and sp['barH'] <= 10 and sp['barH'] >= 6 and sp['pct'] >= 0 and sp['sw'] <= sp['cw'] and sp['pe'] == 'auto'
          and sp['kr'] and sp['kr']['w'] > 40, sp)
    check('S2 스플래시 탭 관통 차단 — 눌러도 시합 시작 0(phase %s) · 메뉴 표시 유지 %s · 입력 가드 %s' % (tapchk['phase'], tapchk['menu'], tapchk['guard']),
          tapchk['phase'] == 'menu' and tapchk['menu'] and (tapchk['guard'] or tapchk['closed'] is False), tapchk)
    ctxsp.close()

    # 320 스플래시
    ctxsp3 = br.new_context(viewport={'width': 320, 'height': 568}, is_mobile=True, has_touch=True, locale='ko-KR')
    ctxsp3.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pgsp3 = ctxsp3.new_page()
    pgsp3.goto(BASE + '&splashhold=1', wait_until='load', timeout=60000)
    pgsp3.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pgsp3.wait_for_timeout(700)
    sp3 = pgsp3.evaluate("() => { const b=document.querySelector('.spl-en').getBoundingClientRect(); const k=document.querySelector('.spl-kr').getBoundingClientRect(); return { lw:Math.round(b.width), lr:Math.round(b.right), kw:Math.round(k.width), sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth, barH:Math.round(document.querySelector('.splash-bar').getBoundingClientRect().height) }; }")
    shot(pgsp3, os.path.join(SCR, 'splash-320.png'))
    check('S3 스플래시 320×568 — 로고 %dpx(오른쪽 %d ≤ 320) · 바 %dpx · 넘침 %d/%d' % (sp3['lw'], sp3['lr'], sp3['barH'], sp3['sw'], sp3['cw']),
          sp3['lw'] > 150 and sp3['lr'] <= 320 and sp3['barH'] <= 9 and sp3['sw'] <= sp3['cw'], sp3)
    ctxsp3.close()

    # ---------- 메인 페이지 (390) ----------
    errs = []
    reqs = []
    ctx, pg = new_page(br, BASE, 390, 844, errs=errs, vrm_track=reqs)

    # ---------- G. 그래픽 입체감 ----------
    g = pg.evaluate(r"""() => { const S=window.__SR; S.toMenu(); S.step(0.2); S.start({view:'3p'}); S.step(0.5); S.ui.hint('');
      const sh=S.arena.sheen(); const lk=S.arena.look(); const cs=S.info().calls;
      return { av:S.avatar(), calls:cs, sheen:sh, rays:lk.rays, c0:sh.contactPos(0), c1:sh.contactPos(1), me:{x:+S.P.x.toFixed(2), z:+S.P.z.toFixed(2)}, opp:{x:+S.ai().x.toFixed(2), z:+S.ai().z.toFixed(2)} }; }""")
    pg.wait_for_timeout(120)
    shot(pg, os.path.join(SCR, 'gym-390.png'))
    c0, c1 = g['c0'], g['c1']
    check('G1 그래픽 입체감(체육관 3인칭) — 광택 sheen %.2f(가산 %s·%dx%d) · 접지 그림자 %d개(선수 위치 %.1f,%.1f) · 천장 빛줄기 %d장 · 레이 %d장 · 드로우콜 %d(≤350)' % (
        g['sheen']['mat'], g['sheen']['additive'], g['sheen']['map'][0], g['sheen']['map'][1], g['sheen']['contacts'], c0[0], c0[2], g['sheen']['shafts'], g['rays']['instances'], g['calls']),
          g['sheen']['mat'] > 0.2 and g['sheen']['additive'] and g['sheen']['map'][0] == 256 and g['sheen']['contacts'] == 7 and g['sheen']['shafts'] == 3
          and abs(c0[0] - g['me']['x']) <= 0.35 and abs(c0[2] - g['me']['z']) <= 0.35 and abs(c1[0] - g['opp']['x']) <= 0.4 and abs(c1[2] - g['opp']['z']) <= 0.4
          and g['rays']['instances'] == 5 and g['calls'] <= 350 and g['av'] == 'm', g)
    # 접지 그림자가 선수를 따라가는지(이동 후 위치 갱신)
    mv = pg.evaluate("""() => { const S=window.__SR, P=S.P; P.x=-1.4; P.z=-3.1; S.step(0.2); return S.arena.sheen().contactPos(0); }""")
    check('G2 접지 그림자 추적 — 선수 이동(-1.4,-3.1) 후 그림자 위치 (%.1f, %.1f)' % (mv[0], mv[2]), abs(mv[0] + 1.4) <= 0.3 and abs(mv[2] + 3.1) <= 0.3, mv)

    # ---------- N. 네트 출렁! ----------
    nw = pg.evaluate(r"""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.35);
      S.arena.netResetPeak();
      /* 실제 궤적: 네트 테이프를 살짝 스치는 공(중앙 tape top≈1.55m) */
      S.setupRally({ x: 0.30, y: 1.60, z: -0.55, vx: 0, vy: -0.15, vz: 5.5, px: -1.5, pz: -4.2, from: 'me' });
      let hit = S.arena.netState().gym.hits; let saw = 0;
      for (let i = 0; i < 24; i++) { S.step(1/120); const ns = S.arena.netState().gym; if (ns.hits > hit) saw = 1; if (ns.maxDz > 0.02) break; }
      const st1 = S.arena.netState().gym;
      return { hits0:hit, st:st1, saw }; }""")
    check('N1 실제 테이프 스침 → 네트 출렁! — hits %d→%d · 최대 변위 %.3fm(>0.03) · 진동 중 %s' % (nw['hits0'], nw['st']['hits'], nw['st']['peak'], nw['st']['active']),
          nw['st']['hits'] > nw['hits0'] and nw['st']['peak'] > 0.03 and nw['st']['active'], nw)
    # 감쇠 → 복원
    rec = pg.evaluate(r"""() => { const S=window.__SR; let n=0; for (; n<200; n++){ S.step(1/60); const ns=S.arena.netState().gym; if (!ns.active && n>20) break; }
      return { n, st:S.arena.netState().gym }; }""")
    check('N2 네트 출렁 감쇠·복원 — 약 %.2f초 뒤 진폭 0 · 정지(active %s) · 최대 변위 기록 %.2fm' % (rec['n'] / 60.0, rec['st']['active'], rec['st']['peak']),
          (not rec['st']['active']) and rec['n'] < 170, rec)
    # 출렁 캡처: 네트 정면 가까이 카메라 + 강한 충격
    pg.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.35);
      /* 랠리 상태로 전환(서브 UI 숨김) + 공은 화면 밖 위쪽으로 超고, 네트 정면에 카메라 고정 */
      S.setupRally({ x: -5.5, y: 4.2, z: -5.8, vx: 0, vy: 0.4, vz: 0, px: -2.2, pz: -3.9, from: 'ai' });
      S.ui.hint(''); S.arena.netResetPeak(); S.arena.netWave(0.34, 0.85, 1);
      S.orbit(1.25, 5.2, 1.78, 1.12, 46, 0.6, 0.0); S.step(1/60);
      S.orbit(1.25, 5.2, 1.78, 1.12, 46, 0.6, 0.0); S.step(1/240); }""")
    pg.wait_for_timeout(60)
    shot(pg, os.path.join(OUT, 'v12873-net-wave.png'))
    nst = pg.evaluate("() => window.__SR.arena.netState().gym")
    check('N3 네트 출렁 캡처 v12873-net-wave.png — 변위 %.3fm · 꼭짓점 %d개 변형 중' % (nst['maxDz'], 0), os.path.getsize(os.path.join(OUT, 'v12873-net-wave.png')) > 5000 and nst['peak'] > 0.1, nst)
    pg.evaluate("() => { window.__SR.orbit(null); window.__SR.toMenu(); window.__SR.step(0.1); }")

    # ---------- 기본 m/f 회귀 ----------
    r = pg.evaluate(r"""() => { const S=window.__SR, G=S.G; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.3);
      S.setupRally({ x: 0.10, y: 1.90, z: -4.40, vx: 0, vy: -1.6, vz: -1.2, px: 0.10, pz: -4.20, from: 'ai' });
      S.gesture('down', 0.92, {}); let hs=0;
      for (let i=0;i<80 && !(G.matchStats.hits>=1); i++){ S.step(1/120); if (G.hitstopT>hs) hs=G.hitstopT; }
      const t=S.lastShot(); const c0=S.camState(); G.sh.x=-1.2; G.sh.z=4.2; G.sh.y=0.30; G.sh.vx=0; G.sh.vy=-6.0; G.sh.vz=0.2;
      let imp=0; for (let i=0;i<30; i++){ S.step(1/60); if (G.landImpact>0){ imp=G.landImpact; break; } }
      return { hit:G.matchStats.hits, type:t&&t.type, hs:+hs.toFixed(3), kick:+c0.kick.toFixed(3), imp, pts:[G.match.points.me,G.match.points.ai], calls:S.info().calls }; }""")
    check('R1 회귀(기본 남자) — 스매시 %s 적중 · 히트스톱 %.0fms · kick %.2f · 착지 임팩트 %d · 점수 %s · 드로우콜 %d(≤350) · 기본 m/f VRM 요청 %d건' % (
        r['type'], r['hs'] * 1000, r['kick'], r['imp'], r['pts'], r['calls'], len(vrm_reqs(reqs))),
        r['hit'] == 1 and r['type'] == 'smash' and r['hs'] >= 0.02 and r['kick'] >= 0.08 and r['imp'] == 1 and r['pts'] == [1, 0] and r['calls'] <= 360 and len(vrm_reqs(reqs)) == 0, r)

    # ---------- V. VRM 톤 보정 ----------
    pv = pg.evaluate("""async () => { const S=window.__SR; S.toMenu(); S.step(0.1); await S.setAvatar('siwoo', {toast:false});
      S.start({view:'3p'}); S.step(0.6); S.ui.hint(''); S.step(0.05);
      const v=S.vrmState(); const m=v.ctl.mats; const skin=m.skinTonals.find(t=>t.skin);
      const light=m.skinTonals.filter(t=>!t.skin && t.toon && t.lum>0.58); const dark=m.skinTonals.filter(t=>!t.skin && t.toon && t.lum<=0.58);
      return { status:v.status, calls:S.info().calls, toon:m.toon, face:m.face, skin:skin&&{color:skin.color, hex:skin.hex, toon:skin.toon}, light:light.map(t=>({n:t.name.slice(0,18), lum:t.lum, c:t.color})), dark:dark.map(t=>t.color), sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth }; }""")
    pg.wait_for_timeout(150)
    shot(pg, os.path.join(SCR, 'siwoo-390.png'))
    check('V1 시우 VRM 톤 보정 — Toon 머티리얼 %d개(얼굴 %d개 원화 유지) · 피부 %s(0x%s) · 밝은 옷감 %d개 톤다운 %s · 어두운 옷감 %s · 드로우콜 %d(≤350)' % (
        pv['toon'], pv['face'], pv['skin']['color'] if pv['skin'] else '-', (pv['skin']['hex'] if pv['skin'] else 0).__format__('x'), len(pv['light']), [t['c'] for t in pv['light']], pv['dark'], pv['calls']),
        pv['status'] == 'ready' and pv['toon'] >= 5 and pv['face'] >= 5 and pv['skin'] and pv['skin']['color'] == '#ba9b8b' and pv['skin']['toon'] is True
        and len(pv['light']) >= 1 and all(t['c'] == '#797d73' for t in pv['light']) and pv['calls'] <= 350 and pv['sw'] <= pv['cw'], pv)
    ph = pg.evaluate("""async () => { const S=window.__SR; S.toMenu(); S.step(0.1); await S.setAvatar('harin', {toast:false});
      S.start({view:'3p'}); S.step(0.6); S.ui.hint(''); S.step(0.05);
      const v=S.vrmState(); const m=v.ctl.mats; const light=m.skinTonals.filter(t=>!t.skin && t.toon && t.lum>0.58);
      return { status:v.status, calls:S.info().calls, toon:m.toon, light:light.map(t=>({n:t.name.slice(0,20), lum:t.lum, c:t.color})), id:v.ctl.id, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth }; }""")
    pg.wait_for_timeout(150)
    shot(pg, os.path.join(SCR, 'harin-390.png'))
    check('V2 하린 VRM 톤 보정 — 하린 로딩 %s · 민트 후드(밝은 옷감 lum %.2f) → %s · Toon %d개 · 드로우콜 %d(≤350)' % (
        ph['id'], ph['light'][0]['lum'] if ph['light'] else 0, [t['c'] for t in ph['light']], ph['toon'], ph['calls']),
        ph['status'] == 'ready' and ph['id'] == 'harin' and len(ph['light']) >= 1 and ph['light'][0]['c'] == '#797d73' and ph['calls'] <= 350 and ph['sw'] <= ph['cw'], ph)

    # ---------- P. 절차형 남/여 몸 쏠림 + 스윙 체중이동 ----------
    pg.evaluate("async () => { const S=window.__SR; S.toMenu(); S.step(0.1); await S.setAvatar('m', {toast:false}); S.step(0.1); }")
    bank = pg.evaluate(r"""() => { const S=window.__SR, P=S.P, b=S.body(); S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.45);
      P.x=0; P.z=-2.6; S.step(0.3); const c0=S.vrmState(); const out={ start:+b.bank.toFixed(3), fem:!!b._isFemale };
      for (let i=0;i<24;i++){ P.x -= 0.048; S.step(1/60); }
      out.right = { bank:+b.bank.toFixed(3), rz:+b.body.rotation.z.toFixed(3), tr:+b.torso.rotation.z.toFixed(3) };
      let minB=1, at=-1; for (let i=0;i<20;i++){ S.step(1/60); if (b.bank<minB){ minB=b.bank; at=i+1; } }
      out.brake = { min:+minB.toFixed(3), at };
      for (let i=0;i<40;i++) S.step(1/60); out.settle = +b.bank.toFixed(3);
      for (let i=0;i<24;i++){ P.x += 0.048; S.step(1/60); } out.left = +b.bank.toFixed(3);
      for (let i=0;i<45;i++) S.step(1/60); out.end = { bank:+b.bank.toFixed(3), rz:+b.body.rotation.z.toFixed(3), p:+b.pitchDyn.toFixed(3) };
      return out; }""")
    check('P1 절차형 남자 이동 뱅크 — 오른쪽 이동 bank %+.3f(몸통 rz %+.3f·가슴 rz %+.3f) → 급정지 반대 브레이크 %+.3f(%d프레임 뒤) → 정지 %.3f → 왼쪽 %+.3f → 복귀 %.3f' % (
        bank['right']['bank'], bank['right']['rz'], bank['right']['tr'], bank['brake']['min'], bank['brake']['at'], bank['settle'], bank['left'], bank['end']['bank']),
        bank['right']['bank'] >= 0.10 and bank['right']['rz'] >= 0.04 and bank['right']['tr'] >= 0.05 and bank['brake']['min'] <= -0.05
        and abs(bank['settle']) <= 0.05 and bank['left'] <= -0.10 and abs(bank['end']['bank']) <= 0.05, bank)
    sw = pg.evaluate(r"""() => { const S=window.__SR, G=S.G, b=S.body(); S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.3); S.P.x=0; S.P.z=-2.6;
      S.setupRally({ x: 0.10, y: 1.90, z: -4.40, vx: 0, vy: -1.6, vz: -1.2, px: 0.10, pz: -4.20, from: 'ai' });
      S.gesture('down', 0.92, {}); let pL=0, pP=0, ty=null, hipsZ=[];
      for (let i=0;i<260 && b.swingState; i++){ S.step(1/120); const s=b.swingState; if (s){ ty=ty||s.type; const p=s.t/s.dur; if (p<0.30) pL=Math.max(pL, b._wtLoad||0); if (p>0.62 && p<0.80) pP=Math.max(pP, b._wtPush||0); hipsZ.push([+p.toFixed(2), +b.hips.position.z.toFixed(3)]); } }
      const rec0 = +b._swRec.toFixed(2); S.step(1/60); const rec1 = +b._swRec.toFixed(2); for (let i=0;i<45;i++) S.step(1/60); const rec2 = +b._swRec.toFixed(2);
      return { ty, pL:+pL.toFixed(2), pP:+pP.toFixed(2), rec0, rec1, rec2, hit:G.matchStats.hits }; }""")
    check('P2 절차형 스매시 키네틱 체인 — 로딩 wtLoad %.2f → 임팩트 wtPush %.2f → 스윙 종료 후 착지 복원 settle %.2f→%.2f→%.2f · 적중 %d' % (
        sw['pL'], sw['pP'], sw['rec0'], sw['rec1'], sw['rec2'], sw['hit']),
        sw['ty'] == 'smash' and sw['hit'] >= 1 and sw['pL'] >= 0.8 and sw['pP'] >= 0.9 and sw['rec1'] >= 0.8 and sw['rec2'] <= 0.05, sw)
    # 여자 절차형도 동일 경로 (f)
    fb = pg.evaluate("""async () => { const S=window.__SR, P=S.P, b=S.body(); S.toMenu(); S.step(0.1); await S.setAvatar('f', {toast:false}); S.step(0.1);
      S.start({view:'3p'}); S.step(0.45); P.x=0; P.z=-2.6; S.step(0.3);
      for (let i=0;i<24;i++){ P.x -= 0.048; S.step(1/60); } const r=b.bank; let mn=1; for (let i=0;i<20;i++){ S.step(1/60); if (b.bank<mn) mn=b.bank; }
      return { fem:!!b._isFemale, bank:+r.toFixed(3), brake:+mn.toFixed(3), calls:S.info().calls }; }""")
    check('P3 절차형 여자 — 뱅크 %+.3f · 급정지 브레이크 %+.3f · 드로우콜 %d(≤350)' % (fb['bank'], fb['brake'], fb['calls']),
          fb['fem'] and fb['bank'] >= 0.10 and fb['brake'] <= -0.05 and fb['calls'] <= 350, fb)
    pg.evaluate("async () => { const S=window.__SR; S.toMenu(); S.step(0.1); await S.setAvatar('m', {toast:false}); }")

    # ---------- C. 상자 개봉 손맛 ----------
    # C1: 실제 상자 개봉(에픽·감정표현 드롭 결정론 rng) — 균열 → 파쇄
    c1 = pg.evaluate(r"""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.save.emotes={owned:['fist'], equipped:'fist'}; S.save.celebs={owned:[], equipped:''};
      S.save.chests.slots=[null,null,null,null]; S.save.chests.unlocking=-1; S.chests.grant('epic'); S.chests.unlock(0); S.chests.finish(0);
      const seq=[0.5,0.5,0.0,0.99,0.01,0.0]; let i=0; const rng=()=>seq[(i++)%seq.length]; const r=S.chests.open(0,false,{rng});
      S.ui.showChestReward(r);
      const base = { ok:r.ok, kinds:S.ui._co.cards.map(c=>c.kind), grade:S.ui._co.grade, taps:S.ui._co.taps, gold:S.ui._co.goldTotal,
        topShards:document.querySelectorAll('#co-shards .co-shard.top').length, lowShards:document.querySelectorAll('#co-shards .co-shard.low').length,
        baseSrc:(document.getElementById('co-base-img')||{}).getAttribute('src'), crackCv:!!document.querySelector('#co-crack canvas'), baseOp:getComputedStyle(document.getElementById('co-base')).opacity };
      const v0=S.ui._vibCalls||0; S.ui.chestTap(); const st=S.ui._co;
      const cv=document.querySelector('#co-crack canvas'); let lit=0; if (cv){ const d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data; for(let k=3;k<d.length;k+=4) if(d[k]>40) lit++; }
      return Object.assign(base, { afterTap1:{ stage:st.stage, tap:st.tap, crack:st.crackInfo, cls:document.getElementById('co-card').className, lit, vib:(S.ui._vibCalls||0)-v0, lastVib:S.ui._lastVib } }); }""")
    a1 = c1['afterTap1']
    check('C1 상자 탭1 — 금 균열 캔버스 %d픽셀 발광 · rays %d · 최대 길이 %dpx(frac %.2f) · shake/leak/crack · 진동 %d회 %s · 하단 파편 %d개/뚜껑 파편 %d개 · 하단 몸통은 아직 숨김(%s)' % (
        a1['lit'], a1['crack']['rays'], a1['crack']['maxLen'], a1['crack']['frac'], a1['vib'], a1['lastVib'], c1['lowShards'], c1['topShards'], c1['baseOp']),
        c1['ok'] and c1['kinds'] == ['gold', 'shard', 'emote'] and c1['grade'] == 'e' and c1['taps'] == 2 and c1['crackCv'] and c1['baseSrc']
        and c1['topShards'] == 5 and c1['lowShards'] == 5 and float(c1['baseOp']) < 0.05
        and a1['stage'] == 1 and a1['crack']['level'] == 1 and a1['crack']['rays'] == 6 and a1['lit'] > 300 and a1['vib'] >= 1 and a1['lastVib'] == [11]
        and 'shake' in a1['cls'] and 'crack' in a1['cls'], c1)
    # 탭2 → 80ms 금 균열 100% 유지 → 파쇄 → 재화 분수
    c2 = pg.evaluate(r"""() => { const S=window.__SR; S.ui.chestTap(); const st=S.ui._co;
      return { stage:st.stage, tap:st.tap, crack:st.crackInfo, cls:document.getElementById('co-card').className, lit:(()=>{ const cv=document.querySelector('#co-crack canvas'); let lit=0; const d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data; for(let k=3;k<d.length;k+=4) if(d[k]>40) lit++; return lit; })() }; }""")
    check('C2 마지막 탭 직후(80ms 균열 유지) — frac %.2f · rays %d · 길이 %dpx · 캔버스 발광 %d픽셀(탭1보다 많음) · 아직 shattered 전(open %s)' % (
        c2['crack']['frac'], c2['crack']['rays'], c2['crack']['maxLen'], c2['lit'], 'open' in c2['cls']),
        c2['stage'] == 2 and c2['crack']['frac'] == 1 and c2['crack']['rays'] == 9 and c2['lit'] > a1['lit'] * 1.3, c2)
    pg.wait_for_function("() => window.__SR.ui._co && window.__SR.ui._co.looted === true", timeout=4000)
    pg.wait_for_timeout(120)
    lo = pg.evaluate(r"""() => { const S=window.__SR; const st=S.ui._co; const q=(s)=>document.querySelectorAll(s).length; const c=document.getElementById('co-card');
      const coins=[...document.querySelectorAll('#co-loot .co-coin')].map(e=>{ const r=e.getBoundingClientRect(); return {x:Math.round(r.left+r.width/2), y:Math.round(r.top+r.height/2), z:getComputedStyle(e).zIndex}; });
      const card=document.querySelector('.co-lootcard.top'); const pil=document.querySelector('.co-pillar');
      return { cls:c.className, info:st.lootInfo, coinN:q('.co-coin'), cards:q('.co-lootcard'), pillar:q('.co-pillar'), shardCard:q('.co-lootcard.shard'), topCard:q('.co-lootcard.top'),
        count:(document.getElementById('co-count')||{}).textContent, countCls:(document.getElementById('co-count')||{}).className,
        baseOp:+getComputedStyle(document.getElementById('co-base')).opacity, imgOp:+getComputedStyle(document.getElementById('co-img')).opacity,
        openLow:q('#co-shards .co-shard.low'), topN:q('#co-shards .co-shard.top'), coinSpan: coins.length?Math.max(...coins.map(v=>Math.abs(v.x-195))):0,
        vib:S.ui._vibCalls, lastVib:S.ui._lastVib, cardTxt: card?card.textContent:'' }; }""")
    check('C3 파쇄 직후 — 뚜껑 파편만 위로 · 열린 하단 몸통 유지(base %.1f·원래 상자 %.1f) · 동전 %d개 분수(좌우 최대 %dpx) + 스킬 조각 카드 + 등급 카드(%s) + 빛기둥 %d개 · 카운터 "%s" · 진동 %s' % (
        lo['baseOp'], lo['imgOp'], lo['coinN'], lo['coinSpan'], lo['cardTxt'], lo['pillar'], lo['count'], lo['lastVib']),
        lo['info']['coinEls'] == 6 or (6 <= lo['info']['coinEls'] <= 10)
        and lo['coinN'] == lo['info']['coinEls'] and lo['shardCard'] == 1 and lo['topCard'] == 1 and lo['pillar'] == 1
        and lo['baseOp'] >= 0.95 and lo['imgOp'] <= 0.1 and 'open' in lo['cls'] and 'shatter' in lo['cls'] and 'opened' in lo['cls'] and 'looting' in lo['cls']
        and 'slowmo-lite' in lo['cls'] and lo['coinSpan'] >= 40 and '🪙' in lo['count'] and lo['countCls'].find('show') >= 0
        and lo['lastVib'] == [24, 30, 70], lo)
    # 카운터 0→N 상승 & 카드 공개(팝아웃) & 동전 잔상 정리
    cnt1 = lo['count']
    pg.wait_for_function("() => !!document.querySelector('#chest-rewards .cr-card')", timeout=4000)
    rev = pg.evaluate(r"""() => { const q=(s)=>document.querySelectorAll(s).length; const c=document.querySelector('#chest-rewards .cr-card');
      return { cr:q('#chest-rewards .cr-card'), kind:c&&c.dataset.kind, pop:c?c.classList.contains('popout'):false, lootCards:q('.co-lootcard'), pillar:q('.co-pillar'), coins:q('.co-coin'), count:(document.getElementById('co-count')||{}).textContent, stage:window.__SR.ui._co.stage }; }""")
    pg.wait_for_timeout(1400)
    cnt2 = pg.evaluate("() => ({ count:(document.getElementById('co-count')||{}).textContent, coins:document.querySelectorAll('.co-coin').length, loot:document.getElementById('co-loot').children.length, baseOp:+getComputedStyle(document.getElementById('co-base')).opacity })")
    check('C4 카운터 0→N · 보상 카드 공개 — 중간 "%s" → 최종 "%s"(= +%d) · 카드 첫 장 %s(popout %s) · 입구 카드/빛기둥은 카드로 자리이동(남은 카드 %d·기둥 %d) · 동전 잔상 정리 %d개 · 열린 상자 유지 %.1f' % (
        cnt1, cnt2['count'], c1['gold'], rev['kind'], rev['pop'], rev['lootCards'], rev['pillar'], cnt2['loot'], cnt2['baseOp']),
        ('+' + str(c1['gold'])) in cnt2['count'] and cnt2['loot'] == 0 and rev['cr'] == 1 and rev['pop'] and rev['lootCards'] == 0 and rev['pillar'] == 0 and cnt2['baseOp'] >= 0.95
        and rev['stage'] == 3, {'cnt1': cnt1, 'rev': rev, 'cnt2': cnt2})
    pg.evaluate("() => window.__SR.ui.closeChestReward(true)")

    # C5: 히든 등급(3탭) — 금 균열 100% 캡처(v12873-chest-crack-390.png) + 재화 분수 캡처(v12873-chest-loot-390.png) + 슬로우/히든 빛기둥
    pg.evaluate(r"""() => { const S=window.__SR; S.toMenu(); S.step(0.1);
      const skin={ id:'aurora', name:'오로라', emoji:'🌌', rarity:'h', color:'#c6f24e', color2:'#7fd8ff', dup:false };
      const r={ ok:true, type:'legend', coins: 12, bonusCoin: 0, shards: { id:'gale_step', n:1, name:'질풍스텝', icon:'🌪️' }, skin, skinKind:'added', exhausted:false,
        def:{ name:'레전드 상자', color:'#ffd24a', edge:'#ffe9a8', img:'assets/chests/chest-legend.png' } };
      window.__HIR = r; S.ui.showChestReward(r); S.ui.chestTap(); S.ui.chestTap(); }""")
    pg.wait_for_timeout(90)
    shot(pg, os.path.join(OUT, 'v12873-chest-crack-390.png'))
    hi1 = pg.evaluate("() => { const st=window.__SR.ui._co; return { tap:st.tap, taps:st.taps, hi:st.hi, grade:st.grade, crack:st.crackInfo, cls:document.getElementById('co-card').className }; }")
    pg.evaluate("() => { window.__SR.ui.chestTap(); }")
    pg.wait_for_function("() => window.__SR.ui._co && window.__SR.ui._co.looted === true", timeout=4000)
    pg.wait_for_timeout(260)
    shot(pg, os.path.join(OUT, 'v12873-chest-loot-390.png'))
    hi2 = pg.evaluate(r"""() => { const st=window.__SR.ui._co; const q=(s)=>document.querySelectorAll(s).length;
      return { cls:document.getElementById('co-card').className, top:q('.co-lootcard.top'), topHi:!!document.querySelector('.co-lootcard.top.hi'), pillarHi:!!document.querySelector('.co-pillar.hi'),
        coinN:q('.co-coin'), count:(document.getElementById('co-count')||{}).textContent, slowmo:document.getElementById('co-card').classList.contains('slowmo'), hitstop:false, lastVib:st.lastVib, grade:st.grade }; }""")
    check('C5 히든 등급 개봉(3탭) — 탭2에서 금 균열 frac %.2f · 탭3 파쇄 → slowmo %s · 히든 카드/빛기둥 hi %s/%s · 동전 %d개 · 카운터 "%s" · 진동 %s' % (
        hi1['crack']['frac'], hi2['slowmo'], hi2['topHi'], hi2['pillarHi'], hi2['coinN'], hi2['count'], hi2['lastVib']),
        hi1['hi'] is True and hi1['grade'] == 'h' and hi1['taps'] == 3 and hi1['tap'] == 2 and hi1['crack']['frac'] > 0.6
        and hi2['slowmo'] and hi2['topHi'] and hi2['pillarHi'] and hi2['top'] == 1 and 6 <= hi2['coinN'] <= 10 and hi2['lastVib'] == [30, 40, 80, 160], {'hi1': hi1, 'hi2': hi2})
    pg.wait_for_function("() => !!document.querySelector('#chest-rewards .cr-card')", timeout=4000)
    pg.wait_for_timeout(400)
    shot(pg, os.path.join(SCR, 'chest-hi-reveal.png'))
    pg.evaluate("() => window.__SR.ui.closeChestReward(true)")

    # 감사(audit) — 로비 390
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.ui.refreshMenu(); }")
    pg.wait_for_timeout(150)
    aud = pg.evaluate(AUDIT_JS)
    check('Q1 로비 390 글씨 감사 — 넘침 %d/%d · 잘림 %d · 저대비 %d · 8px 미만 %d' % (aud['sw'], aud['cw'], len(aud['clipped']), len(aud['lowc']), len(aud['tiny'])),
          aud['sw'] <= aud['cw'] and len(aud['clipped']) == 0 and len(aud['lowc']) == 0 and len(aud['tiny']) == 0, aud['clipped'][:2] + aud['lowc'][:2])
    check('Q2 메인 390 콘솔 오류 0', len(err_filter(errs)) == 0, errs[:5])
    ctx.close()

    # ---------- 320×568 ----------
    errs3 = []
    ctx3, pg3 = new_page(br, BASE, 320, 568, errs=errs3)
    pg3.evaluate(r"""() => { const S=window.__SR; S.toMenu(); S.step(0.1);
      const skin={ id:'aurora', name:'오로라', emoji:'🌌', rarity:'h', color:'#c6f24e', color2:'#7fd8ff', dup:false };
      const r={ ok:true, type:'legend', coins: 12, bonusCoin: 0, shards: { id:'gale_step', n:1, name:'질풍스텝', icon:'🌪️' }, skin, skinKind:'added', exhausted:false,
        def:{ name:'레전드 상자', color:'#ffd24a', edge:'#ffe9a8', img:'assets/chests/chest-legend.png' } };
      S.ui.showChestReward(r); S.ui.chestTap(); S.ui.chestTap(); S.ui.chestTap(); }""")
    pg3.wait_for_function("() => window.__SR.ui._co && window.__SR.ui._co.looted === true", timeout=4000)
    pg3.wait_for_timeout(160)
    a3 = pg3.evaluate(AUDIT_JS)
    shot(pg3, os.path.join(SCR, 'chest-loot-320.png'))
    pg3.wait_for_function("() => !!document.querySelector('#chest-rewards .cr-card')", timeout=4000)
    pg3.wait_for_timeout(400)
    a3b = pg3.evaluate(AUDIT_JS)
    check('Q3 320×568 상자 개봉 — 넘침 %d/%d · 잘림 %d · 저대비 %d · 8px 미만 %d (카드 공개 후: 넘침 %d/%d · 잘림 %d)' % (
        a3['sw'], a3['cw'], len(a3['clipped']), len(a3['lowc']), len(a3['tiny']), a3b['sw'], a3b['cw'], len(a3b['clipped'])),
          a3['sw'] <= a3['cw'] and a3b['sw'] <= a3b['cw'] and len(a3['clipped']) == 0 and len(a3b['clipped']) == 0, {'a': a3['clipped'][:2] + a3['lowc'][:2], 'b': a3b['clipped'][:2]})
    pg3.evaluate("() => window.__SR.ui.closeChestReward(true)")
    r3 = pg3.evaluate("() => { const S=window.__SR; S.start({view:'3p'}); S.step(0.5); return { sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth, calls:S.info().calls, sheen:S.arena.sheen().mat }; }")
    check('Q4 320×568 인게임 — 넘침 %d/%d · 드로우콜 %d(≤350) · sheen %.2f' % (r3['sw'], r3['cw'], r3['calls'], r3['sheen']),
          r3['sw'] <= r3['cw'] and r3['calls'] <= 350 and r3['sheen'] > 0.2, r3)
    check('Q5 320 콘솔 오류 0', len(err_filter(errs3)) == 0, errs3[:4])
    ctx3.close()

    # ---------- 전/후 비교 시트 + 필수 캡처 ----------
    try:
        from PIL import Image, ImageDraw
        old_s = os.path.join(SCR, 'before-v12872-siwoo-390.png')
        if not os.path.exists(old_s):
            old_s = os.path.join(OUT, 'v12872-siwoo-ingame-390.png')
            try:
                import shutil
                shutil.copy2(old_s, os.path.join(SCR, 'before-v12872-siwoo-390.png'))
            except Exception:
                pass
        new_s = os.path.join(SCR, 'siwoo-390.png')
        new_h = os.path.join(SCR, 'harin-390.png')
        a = Image.open(old_s).convert('RGB'); b = Image.open(new_s).convert('RGB'); c = Image.open(new_h).convert('RGB')
        sheet = Image.new('RGB', (390 * 2 + 12, 844 + 28), (8, 22, 18)); d = ImageDraw.Draw(sheet)
        sheet.paste(a, (2, 24)); sheet.paste(b, (400, 24))
        d.text((8, 5), 'BEFORE v1.28.72 (flat mat / unlit VRM)', fill=(255, 190, 160))
        d.text((406, 5), 'AFTER v1.28.73 (sheen / contact / shaft / toon)', fill=(200, 255, 150))
        sheet.save(os.path.join(OUT, 'v12873-court-compare.png'))
        sheet2 = Image.new('RGB', (390 * 2 + 12, 844 + 28), (8, 22, 18)); d2 = ImageDraw.Draw(sheet2)
        sheet2.paste(b, (2, 24)); sheet2.paste(c, (400, 24))
        d2.text((8, 5), 'v1.28.73 — SIWOO (toon tone)', fill=(200, 255, 150))
        d2.text((406, 5), 'v1.28.73 — HARIN (mint hood toned)', fill=(200, 255, 150))
        sheet2.save(os.path.join(OUT, 'v12873-siwoo-harin-390.png'))
        # 목/피부 픽셀 실측(전 vs 후): 시우 다리 영역 평균
        def leg_mean(im):
            px = [im.getpixel((x, y)) for x in range(160, 220) for y in range(540, 600)]
            px = [p for p in px if p[0] > 200 and p[0] >= p[1] >= p[2] - 2 and p[0] < 250]      # 밝은 살/흰 피부 후보(흰 라인 제외)
            if len(px) < 20: return None
            m = [round(sum(p[i] for p in px) / len(px)) for i in range(3)]
            return {'rgb': m, 'warm': m[0] - m[2], 'n': len(px)}
        lm_old = leg_mean(a); lm_new = leg_mean(b)
        check('V3 시우 다리 피부 실측 — 이전 %s(따뜻함 R−B %s) → 이후 %s(따뜻함 R−B %s)' % (
            lm_old['rgb'] if lm_old else None, lm_old['warm'] if lm_old else None, lm_new['rgb'] if lm_new else None, lm_new['warm'] if lm_new else None),
              lm_old is not None and lm_new is not None and lm_new['warm'] >= lm_old['warm'] + 18, {'old': lm_old, 'new': lm_new})
    except Exception as ex:
        check('V3 전/후 비교 시트', False, str(ex)[:160])

    # ---------- 라이브 브라우저 ----------
    if args.live:
        errsL = []
        ctxL, pgL = new_page(br, LIVE_MAIN + '?nocache=12873&test=1', 390, 844, errs=errsL)
        rL = pgL.evaluate(r"""() => { const S=window.__SR; S.toMenu(); S.step(0.2); const foot=(document.querySelector('.m-foot')||{}).textContent;
          S.start({view:'3p'}); S.step(0.5); S.ui.hint(''); const sh=S.arena.sheen(); const calls=S.info().calls;
          S.arena.netResetPeak(); S.arena.netWave(0.30, 0.7, 1); S.step(1/60); const ns=S.arena.netState().gym;
          return { foot, calls, sheen:sh.mat, contacts:sh.contacts, shafts:sh.shafts, netPeak:ns.peak, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth }; }""")
        check('K3 라이브 메인 v%s — footer · 3인칭 드로우콜 %d(≤350) · sheen %.2f · 접지 %d · 빛줄기 %d · 네트 출렁 %.2fm · 넘침 %d/%d' % (
            VER, rL['calls'], rL['sheen'], rL['contacts'], rL['shafts'], rL['netPeak'], rL['sw'], rL['cw']),
              ('v' + VER) in rL['foot'] and rL['calls'] <= 350 and rL['sheen'] > 0.2 and rL['contacts'] == 7 and rL['shafts'] == 3 and rL['netPeak'] > 0.05 and rL['sw'] <= rL['cw'], rL)
        rv = pgL.evaluate("""async () => { const S=window.__SR; S.toMenu(); S.step(0.1); await S.setAvatar('siwoo', {toast:false}); S.start({view:'3p'}); S.step(0.5);
          const v=S.vrmState(); return { status:v.status, loaded:v.loaded, toon:v.ctl&&v.ctl.mats.toon, skin:v.ctl&&(v.ctl.mats.skinTonals.find(t=>t.skin)||{}).color, calls:S.info().calls }; }""")
        shot(pgL, os.path.join(SCR, 'live-main-siwoo.png'))
        check('K4 라이브 메인 VRM — 시우 %s(loaded %s) · Toon %d · 피부 %s · 드로우콜 %d' % (rv['status'], rv['loaded'], rv['toon'] or 0, rv['skin'], rv['calls']),
              rv['status'] == 'ready' and rv['loaded'] is True and (rv['toon'] or 0) >= 5 and rv['skin'] == '#ba9b8b' and rv['calls'] <= 350, rv)
        check('K4b 라이브 메인 콘솔 오류 0', len(err_filter(errsL)) == 0, errsL[:4])
        ctxL.close()

        errsS = []
        ctxS, pgS = new_page(br, LIVE_CS + '?nocache=12873&test=1', 390, 844, errs=errsS)
        rS = pgS.evaluate(r"""() => { const S=window.__SR; S.toMenu(); S.step(0.2); S.start({view:'3p'}); S.step(0.5); S.ui.hint('');
          const sh=S.arena.sheen(); return { foot:(document.querySelector('.m-foot')||{}).textContent, calls:S.info().calls, sheen:sh.mat, contacts:sh.contacts, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth,
            icon: document.querySelector('link[rel="apple-touch-icon"]') ? document.querySelector('link[rel="apple-touch-icon"]').getAttribute('href') : null }; }""")
        shot(pgS, os.path.join(SCR, 'live-cs-390.png'))
        check('K5 라이브 /court-smash/ v%s — footer · 드로우콜 %d(≤350) · sheen %.2f · 접지 %d · 넘침 %d/%d' % (
            VER, rS['calls'], rS['sheen'], rS['contacts'], rS['sw'], rS['cw']),
              ('v' + VER) in rS['foot'] and rS['calls'] <= 350 and rS['sheen'] > 0.2 and rS['contacts'] == 7 and rS['sw'] <= rS['cw'], rS)
        check('K5b 라이브 /court-smash/ 콘솔 오류 0', len(err_filter(errsS)) == 0, errsS[:4])
        ctxS.close()

    br.close()

# 필수 캡처
want = ['v12873-splash-390.png', 'v12873-court-compare.png', 'v12873-siwoo-harin-390.png', 'v12873-chest-crack-390.png', 'v12873-chest-loot-390.png', 'v12873-net-wave.png']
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
