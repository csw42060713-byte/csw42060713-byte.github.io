# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.78 검증 — 사파이어 블루·시안·골드 전면 리디자인
  + A25 무렉 Three.js 그래픽 5종 + @zun_it_ 손맛 4종 + 5단계 상자 개봉 연출

  A. 정적 — 버전 1.28.78 · 셔틀릭스 원본 엔진 3파일(racket3d/racketshim/smashsound) 1:1 보존
            · 블루·골드 테마 마커 · 로비 구조(얼굴 아바타·광택 로고·화이트 라인 아이콘 칩·골드 CTA)
            · VS 점수판 아바타 · FEEL 상수 · PBR/볼류메트릭/도시/글로우 · 상자 5단계
  T. 테마·로비·가방·VS 아바타 — 390 실측(이미지 src·색·레이아웃) + 전 화면 감사(넘침/잘림/저대비/8px 미만)
  F. @zun_it_ 손맛 4종 — 히트 플래시 0.08초 · 타구음 피치 0.93~1.07 · 점프/스윙 입력 버퍼 0.12초 · 예고/제곱 셰이크
  R. 그래픽 5종 — PBR roughness/bump · 볼류메트릭 콘 · 도시 야경 밀도(InstancedMesh) · 가짜 네온 글로우 · 잔상 트레일
  C. 상자 5단계 개봉 — 스쿼시 · 히트스톱 0.12초 · 등급별 플래시(1/2/3/4)+무지개 테두리+빛기둥 · 골드 흡입·카운트업 · 한 줄 요약
  P. 인게임·320·드로우콜·콘솔 오류 0 · 필수 캡처

  python3 test/verify-v12878.py            # 로컬
  python3 test/verify-v12878.py --live     # 라이브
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
SCR = '/workspace/work/scratch78'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
args = AP.parse_args()

PORT = 9510
VER = '1.28.78'
TAG = 'v12878-live' if args.live else 'v12878'
LIVE_MAIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
LIVE_CS = 'https://csw42060713-byte.github.io/court-smash/'
if args.live:
    ORIGIN = LIVE_MAIN
    BASE = ORIGIN + '?nocache=12878&test=1'
    BASE2 = LIVE_CS + '?nocache=12878&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12878' % PORT
    BASE2 = 'http://127.0.0.1:%d/court-smash/?nocache=12878&test=1' % PORT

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
    url = org + path + (sep + ('nocache=' + VER.replace('.', '') if args.live else 'nc=12878') if ('nc=' not in path and 'nocache=' not in path) else '')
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
    pg.wait_for_timeout(180)
    return pg.evaluate(AUDIT_JS)


# ================= A. 정적 =================
if not args.live:
    FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'js/main.js', 'js/ui.js', 'js/viewer.js',
             'js/racket3d.js', 'js/racketshim.js', 'js/smashsound.js', 'js/court.js', 'js/audio.js', 'js/config.js',
             'js/effects.js', 'js/ai.js', 'css/style.css']
    texts = {}
    for f in FILES:
        st, t = gett(f)
        texts[f] = t
        if st != 200:
            check('A0 파일 응답 ' + f, False, {'http': st})
    html, sw, pkg, mn, uij, vw = (texts['index.html'], texts['sw.js'], texts['package.json'],
                                  texts['js/main.js'], texts['js/ui.js'], texts['js/viewer.js'])
    r3, shim, ss = texts['js/racket3d.js'], texts['js/racketshim.js'], texts['js/smashsound.js']
    courtj, audj, cfgj, fxj, aij, css = (texts['js/court.js'], texts['js/audio.js'], texts['js/config.js'],
                                         texts['js/effects.js'], texts['js/ai.js'], texts['css/style.css'])

    check('A1 버전 v%s 통일 — index ?v=/footer · sw.js VERSION · package.json · privacy · import 쿼리' % VER,
          ('?v=' + VER) in html and ('v' + VER) in html and ("VERSION = '%s'" % VER) in sw
          and ('"version": "%s"' % VER) in pkg and ('v' + VER) in texts['privacy.html']
          and ('?v=1.28.77' not in html + sw + uij + mn + vw + courtj),
          {'sw': ("VERSION = '%s'" % VER) in sw, 'pkg': ('"version": "%s"' % VER) in pkg})

    check('A2 셔틀릭스 원본 엔진 3파일 1:1 보존 — racket3d.js %d줄(%.0fKB) · racketshim.js %d줄 · smashsound.js %.1fKB' % (
        r3.count('\n'), len(r3.encode()) / 1024, shim.count('\n'), len(ss.encode()) / 1024),
          r3.count('\n') >= 8000 and len(r3.encode()) > 330000 and 'buildRacket' in r3 and 'bandGeometry' in r3
          and 'gripSpiral' in r3 and 'prepareSmash' in r3 and 'buildSetScene' in r3 and 'EXTRA_STOP' in r3
          and 'BM.racket3d' in r3 and 'var REV = ' in r3 and 'VOLUME = 0.72' in ss and 'function signature' in ss
          and 'R3e.create(' in vw and 'api.dispose()' in vw and 'racket3d-shuttlix' in vw,
          {'lines': r3.count('\n'), 'kb': round(len(r3.encode()) / 1024)})

    check('A3 sw.js 셸 — 원본 엔진 3파일 오프라인 캐시 포함', 
          "./js/racket3d.js?v=' + VERSION" in sw and "./js/racketshim.js?v=' + VERSION" in sw and "./js/smashsound.js?v=' + VERSION" in sw, {})

    # --- 테마·로비·VS 아바타 마커 ---
    check('A4 블루·골드 테마 마커 — 사파이어(#091e42~#103b7a/#0a1f48) · 시안 림(#38d6ff/#5ed9ff) · 골드 CTA(#ffd233→#f59e0b) · 유리(rgba(12,35,76))',
          '#091e42' in css and ('#103b7a' in css or '#0a1f48' in css) and '#38d6ff' in css and '#5ed9ff' in css
          and '#ffd233' in css and '#f59e0b' in css and 'rgba(12, 35, 76' in css
          and 'v78-logo' in css and 'v78-ava' in css and 'v78-top' in css,
          {'blue': '#091e42' in css, 'gold': '#ffd233' in css})
    check('A5 타사 로고 0 · 재화는 골드(🪙)·열쇠(🔑) 유지(다이아/하트 교체 없음)',
          not any(nm.lower() in (css + html + uij).lower() for nm in ['yonex', '요넥스', '리닝', 'li-ning', 'lining'])
          and '다이아' not in html and 'top-coins' in html and 'top-keys' in html, {})
    check('A6 로비 구조 — 좌상단 얼굴 아바타(siwoo-thumb·lobby-av·lobby-name) + LV/XP · 상단 중앙 광택 로고(v78-logo·BADMINTON) · 트로피 배지(tier-chip)',
          'id="lobby-av"' in html and 'siwoo-thumb.jpg' in html and 'id="lobby-name"' in html and 'v78-top' in html
          and 'v78-logo' in html and 'BADMINTON' in html and 'v78-tier' in html and 'id="tier-chip"' in html
          and 'lobby-av' in uij and 'siwoo' in uij and '-thumb.jpg' in uij,
          {})
    check('A7 좌/우 컴팩트 화이트 라인 아이콘 유리 칩 — LC_SVG 4종(전술·출석·튜토리얼·연승) 인라인 SVG',
          'LC_SVG' in uij and all(k in uij for k in ["tactic: '<svg", "attend: '<svg", "tutorial: '<svg", "streak: '<svg"])
          and 'LC_SVG.tactic' in uij and 'LC_SVG.attend' in uij and 'LC_SVG.streak' in uij and '<svg viewBox="0 0 24 24"' in html,
          {})
    check('A8 인게임 VS 점수판 얼굴 아바타 — #vs-my-ava · #vs-ai-ava (파랑=내 쪽 · 빨강=상대 쪽) + updateHud 갱신',
          'id="vs-my-ava"' in html and 'id="vs-ai-ava"' in html and 'vs-my-ava-wrap' in html and 'sbt-ava' in css
          and "getElementById('vs-my-ava')" in uij and "getElementById('vs-ai-ava')" in uij, {})

    # --- @zun_it_ 손맛 4종 ---
    check('A9 손맛 상수(FEEL) — 히트 플래시 0.08초 · 피치 0.93~1.07 · 입력 버퍼 0.12초 · 셰이크 지수 2 · 예고 0.16초',
          'export const FEEL' in cfgj and 'HIT_FLASH_S: 0.08' in cfgj and 'PITCH_MIN: 0.93' in cfgj and 'PITCH_MAX: 1.07' in cfgj
          and 'INPUT_BUFFER_S: 0.12' in cfgj and 'SHAKE_EXP: 2' in cfgj and 'TELEGRAPH_S: 0.16' in cfgj, {})
    check('A10 히트 플래시(effects.hitFlashAt) · 타구음 피치 랜덤(_nextHitPitch) · 점프/스윙 버퍼 · 예고 링(telegraph) + 제곱 셰이크(Math.pow(k, SHAKE_EXP))',
          'hitFlashAt(' in fxj and 'this.hitFlash' in fxj and '_nextHitPitch(' in audj and '0.93 + Math.random() * 0.14' in audj
          and 'FEEL.INPUT_BUFFER_S' in mn and 'P.swingBuf' in mn and 'P.jumpQueuedAt' in mn
          and 'fx.telegraph(' in mn and 'Math.pow(k0, FEEL.SHAKE_EXP)' in mn and 'telegraph(' in fxj
          and 'onSwingStart' in mn and 'opponent.onSwingStart' in mn, {})

    # --- 그래픽 5종 ---
    check('A11 그래픽 5종 마커 — PBR(roughnessMap·bumpMap·dataTex·512px) · 볼류메트릭 콘(spot-cones·ConeGeometry·AdditiveBlending) · 도시 밀도(buildCityDensity·InstancedMesh) · 가짜 글로우(addGlowHalos) · 잔상(street ghost/smashGhost)',
          all(k in courtj for k in ['function dataTex(', 'function floorPbrMaps(', 'function matPbrMaps(', 'function netPbrMaps(', 'roughnessMap', 'bumpMap',
                                    'spot-cones', 'new THREE.ConeGeometry(', 'buildCityDensity(', 'addGlowHalos('])
          and 'telegraph(' in fxj and 'new THREE.InstancedMesh' in courtj and "'-beacons'" in courtj
          and 'smashGhostN' in mn and 'shuttleView.trail.widthScale *= 1.22' in mn
          and 'EffectComposer' not in courtj + mn and 'UnrealBloom' not in courtj + mn, {})

    # --- 상자 5단계 ---
    check('A12 상자 5단계 마커 — 스쿼시(squash) · 히트스톱 120ms · 등급별 플래시(_chestFlashSeq·flashN) · 무지개 테두리(rainbow) · 빛기둥(co-beam) · 골드 흡입(_chestCoinArc·co-flycoin) · 한 줄 요약(_chestShowSummary·co-summary) · 사운드(chestCoin·chestFanfare)',
          all(k in uij for k in ['_chestFlashSeq', '_chestCoinArc', '_chestShowSummary', 'chestState()', 'flashN', 'rainbow', 'squashN', 'st.hitstopMs = 120'])
          and all(k in html for k in ['id="co-gold"', 'id="co-beam"', 'id="co-fly"', 'id="co-summary"'])
          and all(k in css for k in ['.co-beam', '.co-flycoin', '.co-summary', '.co-card.rainbow::after', '.co-card.squash', '.co-gold'])
          and 'chestCoin()' in audj and 'chestFanfare(' in audj, {})

    check('A13 A25 최적화 유지 — 픽셀비 상한 1.75(DPR_MOBILE_CAP) · 후처리 Bloom 미사용 · 인게임 드로우콜 ≤ 350',
          'DPR_MOBILE_CAP = 1.75' in mn and 'UnrealBloom' not in css + mn and 'postprocessing' not in mn, {})

# ================= 브라우저 =================
with sync_playwright() as p:
    br = P.launch(p)

    # ---------- T. 로비/테마/VS ----------
    ctx, pg, errs = boot(br, 390, 844, tag='390')
    seed(pg)
    pg.evaluate("() => { const S=window.__SR; S.ui.showPane('play'); S.toMenu(); S.step(0.1); }")
    pg.wait_for_timeout(400)
    lob = pg.evaluate("""() => { const R = (s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) }; };
      const cs = (s, p) => { const e = document.querySelector(s); return e ? getComputedStyle(e)[p] : null; };
      const av = document.getElementById('lobby-av');
      return {
        avSrc: av ? av.getAttribute('src') : '', avVis: av ? av.getBoundingClientRect().width : 0, name: (document.getElementById('lobby-name')||{}).textContent,
        lv: (document.getElementById('lobby-lv')||{}).textContent, xp: (document.getElementById('lobby-xp-txt')||{}).textContent,
        ava: R('.v78-ava'), top: R('.v78-top'), id: R('.v78-id'), logo: R('.v78-logo'), tier: R('#tier-chip'), strip: R('#trophy-strip'),
        head: R('.v78-head'), logoEn: cs('.v78-logo .cs-em-en', 'fontSize'), logoTxt: (document.querySelector('.v78-logo')||{}).textContent, logoTxtEn: (document.querySelector('.v78-logo .cs-em-en')||{}).textContent,
        ctaBg: cs('#start-btn', 'backgroundImage'), ctaColor: cs('#start-btn .pb-main', 'color'), ctaShadow: cs('#start-btn', 'boxShadow'),
        qBg: cs('#growth-btn', 'backgroundImage'), dockBg: cs('#menu .m-tabs.m-dock', 'backgroundImage'),
        chipSvgs: document.querySelectorAll('#menu .lc-chip svg').length, chipN: document.querySelectorAll('#menu .lc-chip').length,
        chipW: R('#tactic-strip'), chipColor: cs('#menu .lc-chip', 'color'),
        menuW: document.documentElement.scrollWidth, vw: innerWidth,
      }; }""")
    check('T1 로비 390 — 좌상단 시우 얼굴 아바타(%s, %dpx) + 이름 %s + %s %s · 로고 %s(%s) · 트로피 배지 y=%s · 헤드 %s' % (
        lob['avSrc'].split('/')[-1].split('?')[0], lob['avVis'], lob['name'], lob['lv'], lob['xp'], lob['logoTxt'], lob['logoEn'], lob['tier']['y'], int(lob['head']['w'])),
          'siwoo-thumb.jpg' in lob['avSrc'] and lob['avVis'] >= 34 and lob['name'] == '시우' and lob['lv'].startswith('LV.')
          and 'COURT' in lob['logoTxtEn'].upper() and 'SMASH' in lob['logoTxtEn'].upper() and 'BADMINTON' in (lob['logoTxt'] or '')
          and lob['tier'] and lob['tier']['x'] >= 0 and lob['logo']['x'] >= 0 and lob['strip']['y'] > lob['tier']['y'], lob)
    check('T2 로비 색 실측 — 골드 CTA(%s) 어두운 글씨(%s) · 스카이 블루 보조(%s) · 딥 사파이어 독(%s) · 유리 칩 글씨 %s · 화이트 라인 SVG 아이콘 %d/%d' % (
        'gold' if ('255, 210, 51' in lob['ctaBg'] or '255, 226, 128' in lob['ctaBg']) else 'other', lob['ctaColor'],
        'sky' if '86, 180, 255' in lob['qBg'] or '47, 128, 230' in lob['qBg'] else 'other',
        'sapphire' if '20, 58, 122' in lob['dockBg'] or 'rgba' in lob['dockBg'] else 'other', lob['chipColor'], lob['chipSvgs'], lob['chipN']),
          ('255, 210, 51' in lob['ctaBg'] or '255, 226, 128' in lob['ctaBg'] or '255, 240, 168' in lob['ctaBg'])
          and ('245, 158, 11' in lob['ctaBg'] or '240, 138, 0' in lob['ctaBg'] or '255, 184, 48' in lob['ctaBg'])
          and any(v in lob['ctaColor'] for v in ['rgb(43, 24, 0)', 'rgb(43,24,0)', 'rgb(58, 22, 0)', 'rgb(58,22,0)'])
          and ('86, 180, 255' in lob['qBg'] or '47, 128, 230' in lob['qBg'])
          and ('20, 58, 122' in lob['dockBg']) and '255, 255, 255' in lob['chipColor']
          and lob['chipSvgs'] >= 4 and lob['chipN'] >= 4, lob)
    check('T3 로비 390 레이아웃 — 넘침 0 · 아바타·로고·배지가 화면 안(%d/%d)' % (lob['menuW'], lob['vw']),
          lob['menuW'] <= lob['vw'] and lob['ava']['x'] >= 0 and lob['logo']['w'] > 150 and lob['tier']['y'] >= 0, lob)
    shot(pg, os.path.join(OUT, 'v12878-lobby-390.png'))

    # 하린으로 바꾸면 좌상단 아바타·이름도 하린
    pg.evaluate("async () => { const S=window.__SR; await S.setAvatar('harin', {toast:false}); S.toMenu(); S.step(0.1); S.ui.refreshMenu(); }")
    pg.wait_for_timeout(500)
    lobh = pg.evaluate("() => { const av=document.getElementById('lobby-av'); return { src: av.getAttribute('src'), name: (document.getElementById('lobby-name')||{}).textContent, ava: document.querySelector('.v78-ava').dataset.avatar }; }")
    check('T4 하린 전환 → 로비 아바타 %s · 이름 %s' % (lobh['src'].split('/')[-1].split('?')[0], lobh['name']),
          'harin-thumb.jpg' in lobh['src'] and lobh['name'] == '하린', lobh)
    pg.evaluate("async () => { const S=window.__SR; await S.setAvatar('siwoo', {toast:false}); S.toMenu(); S.step(0.1); S.ui.refreshMenu(); }")
    pg.wait_for_timeout(600)

    # 전 화면 감사(390) — 로비·가방 4탭·라켓 랩 10탭·열쇠/상자·확인모달·훈련장·1:1·설정·강화
    u390 = []
    pg.evaluate("() => { window.__SR.ui.showPane('play'); window.__SR.toMenu(); window.__SR.step(0.1); }")
    pg.wait_for_timeout(200)
    u390.append(('lobby', audit(pg)))
    for tab, pane in [('racket', None), ('skill', 'skill'), ('court', 'court'), ('gut', 'gut')]:
        pg.evaluate("() => { const b = document.getElementById('bag-tab'); if (b) b.click(); }"); pg.wait_for_timeout(300)
        if pane:
            pg.evaluate("(t) => { const b = document.querySelector('.bmt[data-bagmain=\"' + t + '\"]'); if (b) b.click(); }", pane)
            pg.wait_for_timeout(280)
        u390.append(('bag-' + tab, audit(pg)))
        if tab == 'racket':
            shot(pg, os.path.join(OUT, 'v12878-bag-390.png'))
    pg.evaluate("() => { const b = document.getElementById('bag-back'); if (b) b.click(); }"); pg.wait_for_timeout(200)
    pg.evaluate("() => { const b = document.getElementById('shop-open'); if (b) b.click(); }"); pg.wait_for_timeout(300)
    for tb in ['preset', 'evolve', 'body', 'frame', 'string', 'grip', 'stencil', 'charm', 'effect', 'import']:
        pg.evaluate("(t) => { const b = document.querySelector('#shop .shop-tab[data-tab=\"' + t + '\"]'); if (b) b.click(); }", tb)
        pg.wait_for_timeout(200)
        u390.append(('shop-' + tb, audit(pg)))
        if tb == 'preset':
            shot(pg, os.path.join(SCR, 'v12878-racketlab-390.png'))
        if tb == 'evolve':
            shot(pg, os.path.join(SCR, 'v12878-racketlab-evolve-390.png'))
    pg.evaluate("() => { const b = document.querySelector('#shop .shop-close'); if (b) b.click(); }"); pg.wait_for_timeout(200)
    pg.evaluate("() => { const b = document.getElementById('chest-tab'); if (b) b.click(); }"); pg.wait_for_timeout(300)
    u390.append(('keychest', audit(pg)))
    shot(pg, os.path.join(SCR, 'v12878-keychest-390.png'))
    pg.evaluate("() => { const c = document.querySelector('#keychest .kc-chest.filled'); if (c) c.click(); }"); pg.wait_for_timeout(300)
    u390.append(('chest-confirm', audit(pg)))
    pg.evaluate("() => { const b = document.querySelector('#cc-cancel'); if (b) b.click(); window.__SR.ui.closeKeyChest(); }"); pg.wait_for_timeout(200)
    pg.evaluate("() => { const b = document.getElementById('train-open'); if (b) b.click(); }"); pg.wait_for_timeout(280)
    u390.append(('train', audit(pg)))
    sg_shot = shot(pg, os.path.join(SCR, 'v12878-train-390.png'))
    pg.evaluate("() => { const b = document.getElementById('tr-close'); if (b) b.click(); }"); pg.wait_for_timeout(200)
    pg.evaluate("() => { const b = document.getElementById('online-duel-btn'); if (b) b.click(); }"); pg.wait_for_timeout(280)
    u390.append(('online', audit(pg)))
    shot(pg, os.path.join(SCR, 'v12878-online-390.png'))
    pg.evaluate("() => { const b = document.getElementById('oc-close'); if (b) b.click(); }"); pg.wait_for_timeout(200)
    pg.evaluate("() => { window.__SR.save.flags.adminUnlocked = true; const b = document.getElementById('m-settings'); if (b) b.click(); }"); pg.wait_for_timeout(280)
    u390.append(('settings', audit(pg)))
    shot(pg, os.path.join(SCR, 'v12878-settings-390.png'))
    pg.evaluate("() => { const b = document.getElementById('setup-close'); if (b) b.click(); }"); pg.wait_for_timeout(200)
    pg.evaluate("() => { const b = document.getElementById('growth-btn'); if (b) b.click(); }"); pg.wait_for_timeout(300)
    u390.append(('grow', audit(pg)))
    pg.evaluate("() => { const b = document.getElementById('grow-back'); if (b) b.click(); }"); pg.wait_for_timeout(200)
    bad_u = [(n, len(a['clipped']), len(a['lowc']), len(a['tiny']), len(a['small']), a['sw'] - a['cw']) for n, a in u390
             if a['clipped'] or a['lowc'] or a['tiny'] or a['small'] or a['sw'] > a['cw'] + 1]
    check('T5 390 전 화면 %d곳 감사 — 넘침 0 · 잘림 0 · 저대비 0 · 8px 미만 0 · 28px 미만 버튼 0' % len(u390), not bad_u, bad_u[:5])

    # ---------- 인게임: VS 아바타 + 드로우콜 + 손맛 + 그래픽 ----------
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.5); }")
    pg.wait_for_timeout(500)
    vs = pg.evaluate("""() => { const R = (id) => { const e = document.getElementById(id); if (!e) return null; const r = e.getBoundingClientRect(); return { src: e.getAttribute('src'), w: Math.round(r.width), h: Math.round(r.height), x: Math.round(r.x), y: Math.round(r.y), vis: r.width > 0 }; };
      return { my: R('vs-my-ava'), ai: R('vs-ai-ava'), hud: !document.getElementById('hud').classList.contains('hidden'), calls: window.__SR.info().calls,
        sb: (() => { const r = document.querySelector('#hud .vs-hud').getBoundingClientRect(); return { w: Math.round(r.width), h: Math.round(r.height) }; })() }; }""")
    shot(pg, os.path.join(OUT, 'v12878-ingame-vs-390.png'))
    check('T6 인게임 VS 점수판 — 내 얼굴 %s(%dpx, x=%d) · 상대 얼굴 %s(%dpx, x=%d) · HUD %s · 점수판 %dx%d · 드로우콜 %d(≤350)' % (
        vs['my']['src'].split('/')[-1].split('?')[0] if vs['my'] else '-', vs['my']['w'] if vs['my'] else 0, vs['my']['x'] if vs['my'] else 0,
        vs['ai']['src'].split('/')[-1].split('?')[0] if vs['ai'] else '-', vs['ai']['w'] if vs['ai'] else 0, vs['ai']['x'] if vs['ai'] else 0,
        vs['hud'], vs['sb']['w'], vs['sb']['h'], vs['calls']),
          vs['my'] and vs['ai'] and 'siwoo-thumb.jpg' in vs['my']['src'] and 'harin-thumb.jpg' in vs['ai']['src']
          and vs['my']['w'] >= 28 and vs['ai']['w'] >= 28 and vs['my']['x'] < vs['ai']['x'] and vs['hud']
          and vs['calls'] <= 350 and vs['sb']['w'] <= 374, vs)
    check('T7 390 인게임 콘솔 오류 0', len(ERG(errs)) == 0, ERG(errs)[:4])

    # ---------- F. @zun_it_ 손맛 4종 ----------
    fh = pg.evaluate("""() => { const S = window.__SR;
      S.setupRally({ x: 0.2, y: 1.75, z: -2.3, vx: 0, vy: -3.0, vz: -1.2, px: 0.2, pz: -2.6 });
      const f0 = S.feel();
      S.swing({ type: 'smash', aim: 0, power: 1.0 });
      S.step(0.35);
      const f1 = S.feel();
      return { f0, f1 }; }""")
    f1 = fh['f1']
    check('F1 히트 플래시 — 스매시 임팩트에 0.08초 백색 번쩍(dur %.2fs · power %.1f · count %d · trail %s %.2f배 · 잔상 %d)' % (
        f1['hitFlash']['dur'] if f1['hitFlash'] else -1, f1['hitFlash']['power'] if f1['hitFlash'] else -1,
        f1['hitFlashN'], f1['trail']['kind'], f1['trail']['width'], f1['ghostN']),
          f1['hitFlash'] is not None and abs(f1['hitFlash']['dur'] - 0.08) < 1e-6 and f1['hitFlashConst'] == 0.08 and f1['hitFlashN'] >= 1
          and f1['ghostN'] >= 1 and f1['trail']['kind'] == 'smash' and f1['trail']['width'] > 6.0, f1)
    check('F2 제곱 스크린 셰이크 — 강도 k=%.2f → k²=%.2f · 실제 shake %.4f (약한 공은 잔잔)' % (
        f1['shakeK'] or 0, f1['shakeSq'] or 0, f1['shake']),
          f1['shakeK'] is not None and abs(f1['shakeSq'] - f1['shakeK'] ** 2) < 0.002 and f1['shake'] > 0.004, f1)

    # 타구음 피치 0.93~1.07배 랜덤
    pit = pg.evaluate("""() => { const S = window.__SR; const f = S.ui.game.sfx; try { f.unlock(); } catch (e) {}
      for (let i = 0; i < 20; i++) f.hit('smash', 1, 0);
      for (let i = 0; i < 6; i++) f.hit('clear', 0.8, 0);
      const log = f.hitPitchLog.slice(-26).map(x => x.pitch);
      return { log, min: Math.min(...log), max: Math.max(...log), uniq: new Set(log).size, ctx: f.ctx ? f.ctx.state : null, stat: f.stat }; }""")
    check('F3 타구음 높낮이 랜덤 — %d회 피치 %.3f~%.3f(0.93~1.07 범위) · 고유값 %d개 · ctx %s' % (len(pit['log']), pit['min'], pit['max'], pit['uniq'], pit['ctx']),
          len(pit['log']) == 26 and all(0.93 <= v <= 1.07 for v in pit['log']) and pit['uniq'] >= 20 and pit['min'] <= 0.96 and pit['max'] >= 1.04, pit)

    # 점프·스윙 입력 버퍼 0.12초
    buf = pg.evaluate("""() => { const S = window.__SR;
      S.setupRally({ x: 0.2, y: 2.0, z: -2.3, vx: 0, vy: -2.0, vz: -1.0, px: 0.2, pz: -2.6 });
      const j1 = S.jump(); S.step(0.1); S.P.jy = 0.03; S.P.jvy = -2.2; const j2 = S.jump();
      const a0 = S.feel(); S.step(0.1); const a1 = S.feel();
      const jump = { j1, j2, saved: a1.jumpBufferSaved, hits: a1.jumpBufferHits, jy: +S.P.jy.toFixed(3), air: !!S.P.air };
      S.setupRally({ x: 0.2, y: 1.5, z: -2.3, vx: 0, vy: -1.0, vz: -0.8, px: 0.2, pz: -2.6 });
      S.P.swingCool = 0.08; S.swing({ type: 'clear', aim: 0, power: 0.9 });
      const b0 = S.feel(); S.step(0.12); const b1 = S.feel();
      const sw = { saved0: b0.swingBufSaved, buf0: !!b0.swingBuf, hits: b1.swingBufHits, buf1: !!b1.swingBuf };
      return { jump, sw, bufferS: b1.bufferS }; }""")
    check('F4 입력 버퍼 0.12초 — 점프: 공중 탭 저장 %d → 착지 즉시 실행 %d(재점프 air %s, jy %.2f) · 스윙: 쿨다운 중 스와이프 저장 %d → 즉시 실행 %d' % (
        buf['jump']['saved'], buf['jump']['hits'], buf['jump']['air'], buf['jump']['jy'], buf['sw']['saved0'], buf['sw']['hits']),
          buf['jump']['j1'] and (buf['jump']['j2'] is False) and buf['jump']['saved'] >= 1 and buf['jump']['hits'] >= 1 and buf['jump']['air']
          and buf['sw']['saved0'] >= 1 and buf['sw']['hits'] >= 1 and buf['bufferS'] == 0.12, buf)

    # 상대 강타 예고 링 + 셰이크
    tg = pg.evaluate("""() => { const S = window.__SR;
      S.setupRally({ x: 0.2, y: 1.5, z: -2.3, vx: 0, vy: -1.0, vz: -0.8, px: 0.2, pz: -2.6 });
      const O = S.opp(); O.x = 0.4; O.z = 3.2; O.swinging = false; O.swing('smash');
      const f0 = S.feel(); S.step(0.05); const f1 = S.feel();
      return { t0: f0.telegraph, vis0: f0.telegraphVisible, n0: f0.telegraphN, vis1: f1.telegraphVisible, const: f0.telegraphConst }; }""")
    check('F5 상대 강타 예고 — AI 스매시 준비 순간 광채 ring(%.2fs · count %d · visible %s→%s)' % (
        tg['t0']['dur'] if tg['t0'] else -1, tg['n0'], tg['vis0'], tg['vis1']),
          tg['t0'] is not None and abs(tg['t0']['dur'] - 0.16) < 1e-6 and tg['vis0'] and tg['n0'] >= 1 and tg['const'] == 0.16, tg)

    # ---------- R. 그래픽 5종 (런타임) ----------
    gf = pg.evaluate("""() => { const S = window.__SR; const out = {};
      S.toMenu(); S.step(0.1);
      out.lobbyCalls = S.info().calls;
      out.gym = S.arena.look(); out.sheen = S.arena.sheen();
      S.save.courtsOwned = ['gym','beach','neon','sunset','blossom'];
      S.start({view:'3p'}); S.step(0.5); out.gymCalls = S.info().calls;
      S.courtSkin('neon'); S.step(0.4); out.neon = S.arena.skinLook(); out.neonCalls = S.info().calls;
      S.courtSkin('sunset'); S.step(0.4); out.sunset = S.arena.skinLook(); out.sunsetCalls = S.info().calls;
      S.courtSkin('gym'); S.step(0.4); out.gymCalls2 = S.info().calls;
      return out; }""")
    gp = gf['gym'].get('pbr', {})
    gv = gf['gym'].get('volumetric', {})
    check('R1 PBR 질감 — 마루(rough%s·bump%s·%s) · 매트(rough%s·bump%s·%s) · 네트(rough%s·bump%s·%s) [512px 절차형]' % (
        gp['floor']['rough'], gp['floor']['bump'], gp['floor']['size'], gp['mat']['rough'], gp['mat']['bump'], gp['mat']['size'],
        gp['net']['rough'], gp['net']['bump'], gp['net']['size']),
          gp['floor']['rough'] and gp['floor']['bump'] and gp['mat']['rough'] and gp['mat']['bump'] and gp['net']['rough'] and gp['net']['bump']
          and gp['floor']['size'] == [512, 512] and gp['mat']['size'] == [512, 512], gp)
    check('R2 볼류메트릭 스포트라이트 콘 — %s ×%d · additive %s · opacity %.2f · 높이 %.1f · 반지름 %.2f (드로우콜 1)' % (
        gv.get('name'), gv.get('instances', 0), gv.get('additive'), gv.get('opacity', 0), gv.get('height', 0), gv.get('radius', 0)),
          gv.get('name') == 'spot-cones' and gv.get('instances') == 4 and gv.get('additive') is True and gv.get('opacity', 0) >= 0.2, gv)
    nc = (gf['neon'] or {}).get('city') or {}
    nh = (gf['neon'] or {}).get('halos') or {}
    sc = (gf['sunset'] or {}).get('city') or {}
    sh2 = (gf['sunset'] or {}).get('halos') or {}
    check('R3 도시 야경 밀도 — 나이트 네온 빌딩 %d·안테나 %d·비콘 %d(Instanced %s) · 선셋 빌딩 %d·안테나 %d · 창문 텍스처 %s' % (
        nc.get('buildings', 0), nc.get('antennas', 0), nc.get('beacons', 0), nc.get('instanced'), sc.get('buildings', 0), sc.get('antennas', 0), nc.get('winTex')),
          nc.get('buildings', 0) >= 24 and nc.get('antennas', 0) >= 10 and nc.get('instanced') is True
          and sc.get('buildings', 0) >= 24 and sc.get('antennas', 0) >= 10 and sc.get('instanced') is True
          and nc.get('drawCalls', 9) <= 3 and sc.get('drawCalls', 9) <= 3, {'neon': nc, 'sunset': sc})
    check('R4 가짜 네온 글로우 — 네온 할로 %d개 additive %s · 선셋 할로 %d개 · Bloom/후처리 0' % (nh.get('count', 0), nh.get('additive'), sh2.get('count', 0)),
          nh.get('count', 0) >= 5 and nh.get('additive') is True and nh.get('drawCalls', 9) == 1 and sh2.get('count', 0) >= 2, {'neon': nh, 'sunset': sh2})
    check('R5 왁스 코트 광택 + 잔상 — sheen 매트 %.2f/마루 %.2f · 콘 드로우콜 유지: 로비 %d · 체육관 %d~%d · 네온 %d · 선셋 %d (전부 ≤350)' % (
        gf['sheen']['mat'], gf['sheen']['floor'], gf['lobbyCalls'], gf['gymCalls'], gf['gymCalls2'], gf['neonCalls'], gf['sunsetCalls']),
          gf['sheen']['mat'] > 0.2 and gf['sheen']['floor'] > 0.1 and gf['sheen']['shafts'] >= 3
          and max(gf['lobbyCalls'], gf['gymCalls'], gf['gymCalls2'], gf['neonCalls'], gf['sunsetCalls']) <= 350, gf['sheen'])

    # ---------- C. 상자 5단계 개봉 ----------
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.save.coins = 1000; S.ui.refreshMenu(); }")
    pg.wait_for_timeout(150)
    def fake(grade, rarity_skin):
        return """() => { const S=window.__SR;
          const skin={ id:'aurora', name:'오로라', emoji:'🌌', rarity:'%s', color:'#c6f24e', color2:'#7fd8ff', dup:false };
          const r={ ok:true, type:'legend', coins: 120, bonusCoin: 0, shards: { id:'gale_step', n:2, name:'질풍스텝', icon:'🌪️' }, skin, skinKind:'added', exhausted:false,
            def:{ name:'레전드 상자', color:'#ffd24a', edge:'#ffe9a8', img:'assets/chests/chest-legend.png' } };
          S.save.coins = 1120; S.ui.showChestReward(r); }""" % rarity_skin
    pg.evaluate(fake('h', 'h'))
    pg.wait_for_timeout(80)
    c0 = pg.evaluate("() => window.__SR.ui.chestState()")
    c1a = pg.evaluate("() => { window.__SR.ui.chestTap(); return window.__SR.ui.chestState(); }")
    c1b = pg.evaluate("() => { window.__SR.ui.chestTap(); return window.__SR.ui.chestState(); }")
    check('C1 1단계 기대감 — 탭마다 스쿼시 %d회 · 차징 %.2f→%.2f · --leak %s→%s · 균열 %d→%d단계 · 상단 골드 칸 시작 %s' % (
        c1b['squashN'], c1a['charge'], c1b['charge'], c1a['leak'], c1b['leak'], c1a['crack'], c1b['crack'], c0['goldText']),
          c0['open'] and c0['flow'] == 5 and c0['taps'] == 3 and c1a['squashN'] == 1 and c1b['squashN'] == 2
          and c1a['charge'] < c1b['charge'] and c1b['leak'] == '67' and c1b['crack'] == 2 and c0['goldText'] == '1,000'
          and c0['goldFrom'] == 1000 and c0['goldTo'] == 1120, {'c0': c0, 'c1a': c1a, 'c1b': c1b})
    c2 = pg.evaluate("() => { window.__SR.ui.chestTap(); return window.__SR.ui.chestState(); }")
    shot(pg, os.path.join(SCR, 'v12878-chest-crack-390.png'))
    check('C2 2단계 숨 멈춤 — 마지막 탭 직후 히트스톱 %.0fms · 균열 100%% · 스쿼시 %d회 · flashN %d(전설/히든 4회) · 사운드 탭 %d' % (
        c2['hitstopMs'], c2['squashN'], c2['flashN'], c2['sound']['tap']),
          c2['stage'] == 2 and c2['hitstopMs'] == 120 and c2['leak'] == '100%' and c2['squashN'] == 3 and c2['flashN'] == 4 and c2['sound']['tap'] == 3, c2)
    pg.wait_for_timeout(330)
    shot(pg, os.path.join(OUT, 'v12878-chest-burst-390.png'))
    c3 = pg.evaluate("() => window.__SR.ui.chestState()")
    check('C2b 파열 순간 — 등급별 플래시 %d/%d회 연쇄 · 무지개 테두리 %s · 세로 빛기둥 %s · 사운드 파열 %d·팡파르 %d' % (
        c3['flashShown'], c3['flashN'], c3['rainbow'], c3['beamClass'], c3['sound']['burst'], c3['sound']['fanfare']),
          c3['flashN'] == 4 and c3['flashShown'] >= 2 and c3['rainbow'] and 'show' in c3['beamClass'] and 'prism' in c3['beamClass']
          and c3['sound']['burst'] == 1 and c3['sound']['fanfare'] == 1, c3)
    pg.wait_for_timeout(450)
    shot(pg, os.path.join(SCR, 'v12878-chest-fly-390.png'))
    try:
        pg.wait_for_function("() => { const s = window.__SR.ui.chestState(); return !!s.flyDone; }", timeout=6000)
    except Exception:
        pass
    c4 = pg.evaluate("() => window.__SR.ui.chestState()")
    check('C3 3단계 포물선 분출 → 상단 골드 흡입 카운트업 — 동전 %d개 비행 · 골드 %s → %s(최종 %s, flyDone %s) · 동전 짤랑임 %d' % (
        c4['flyN'], c4['goldFrom'], c4['goldText'], c4['goldTo'], c4['flyDone'], c4['sound']['coin']),
          c4['flyN'] >= 4 and c4['flyDone'] and c4['goldShown'] == 1120 and c4['goldText'] == '1,120' and c4['sound']['coin'] == 1
          and c4['flashShown'] == 4, c4)
    pg.wait_for_function("() => !!document.querySelector('#chest-rewards .cr-card')", timeout=5000)
    pg.wait_for_timeout(200)
    # 카드 3장 모두 공개
    for i in range(3):
        pg.evaluate("() => { const S=window.__SR; if (S.ui._co && S.ui._co.cardIdx < S.ui._co.cards.length) S.ui.chestTap(); }")
        pg.wait_for_timeout(260)
    c5 = pg.evaluate("() => window.__SR.ui.chestState()")
    shot(pg, os.path.join(OUT, 'v12878-chest-summary-390.png'))
    check('C5 5단계 한 줄 정렬 요약 — 카드 %d/%d장 공개 후 요약 %s(%d개 항목 · %s)' % (
        c5['cardIdx'], c5['cardsTotal'], c5['summaryVisible'], c5['summaryItems'], c5['summaryText']),
          c5['cardIdx'] == c5['cardsTotal'] and c5['summaryShown'] and c5['summaryVisible'] and c5['summaryItems'] == c5['cardsTotal'], c5)
    pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
    pg.wait_for_timeout(150)

    # 일반 등급(1탭) → 플래시 1회 · 무지개 없음 · 빛기둥 없음
    cmn = pg.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.save.coins = 500;
      const r={ ok:true, type:'wood', coins: 30, bonusCoin: 0, shards: null, skin:null, skinKind:'none', exhausted:true,
        def:{ name:'일반 상자', color:'#c98a4b', edge:'#e6b57a', img:'assets/chests/chest-wood.png' } };
      S.ui.showChestReward(r); const s0=S.ui.chestState(); S.ui.chestTap(); S.ui.chestTap();
      return { s0 }; }""")['s0']
    pg.wait_for_timeout(320)
    cmn1 = pg.evaluate("() => window.__SR.ui.chestState()")
    pg.wait_for_timeout(1500)
    cmn2 = pg.evaluate("() => window.__SR.ui.chestState()")
    check('C4 일반 등급 — 탭 %d회 · flashN %d회 · 무지개 %s · 빛기둥 %s · 팡파르 없음(%d) · 골드 카운트업 %s' % (
        cmn['taps'], cmn1['flashN'], cmn1['rainbow'], cmn1['beamClass'], cmn1['sound']['fanfare'], cmn2['goldText']),
          cmn['taps'] == 2 and cmn1['flashN'] == 1 and cmn1['rainbow'] is False and 'show' not in cmn1['beamClass']
          and cmn1['sound']['fanfare'] == 0 and cmn2['goldShown'] == 500, {'c0': cmn, 'c1': cmn1, 'c2': cmn2})
    # 에픽 등급 flashN 3회
    pg.evaluate("() => window.__SR.ui.closeChestReward(true)")
    ep = pg.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.save.coins = 800;
      const skin={ id:'spark', name:'스파크', emoji:'⚡', rarity:'e', color:'#a678ff', color2:'#7fd8ff', dup:false };
      const r={ ok:true, type:'epic', coins: 60, bonusCoin: 0, shards: null, skin, skinKind:'added', exhausted:false,
        def:{ name:'에픽 상자', color:'#a678ff', edge:'#c9b2ff', img:'assets/chests/chest-epic.png' } };
      S.ui.showChestReward(r); const s0=S.ui.chestState(); return { flashN: s0.flashN, taps: s0.taps, grade: s0.grade, hi: s0.hi }; }""")
    check('C4b 등급별 플래시 횟수 — 일반 1 · 에픽 %d · 전설/히든 4 (에픽 hi=%s)' % (ep['flashN'], ep['hi']),
          ep['flashN'] == 3 and ep['grade'] == 'e' and (ep['hi'] is False), ep)
    pg.evaluate("() => window.__SR.ui.closeChestReward(true)")

    # ---------- 인게임 결과/회귀 ----------
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.ui.showPane('play'); }")
    pg.wait_for_timeout(200)
    pg.evaluate("() => { const b = document.getElementById('start-btn'); if (b) b.click(); }")
    pg.wait_for_timeout(600)
    st = pg.evaluate("() => ({ phase: window.__SR.G.phase, hud: !document.getElementById('hud').classList.contains('hidden') })")
    pg.click('#btn-pause'); pg.wait_for_timeout(300)
    pz = pg.evaluate("() => !document.getElementById('pause').classList.contains('hidden')")
    pg.click('#resume-btn'); pg.wait_for_timeout(200)
    mres = pg.evaluate("""() => { const S = window.__SR; S.score(10, 3); S.award('me', 'IN'); S.step(1.4);
      return { result: !document.getElementById('result').classList.contains('hidden'),
               score: (document.getElementById('res-score')||{}).textContent||'',
               trophy: (document.getElementById('res-trophy-delta')||{}).textContent||'' }; }""")
    pg.wait_for_timeout(400)
    shot(pg, os.path.join(SCR, 'v12878-result-390.png'))
    check('P1 인게임 회귀 — 시합 시작·일시정지/계속·결과 화면(점수 %s · 트로피 %s)' % (mres['score'], mres['trophy']),
          st['hud'] and pz and mres['result'] and mres['score'].strip() != '' and mres['trophy'] != '+0', {'st': st, 'res': mres, 'pause': pz})
    check('P2 390 콘솔 오류 0 (로비·전 화면·손맛·그래픽·상자·인게임 포함)', len(ERG(errs)) == 0, ERG(errs)[:4])
    ctx.close()

    # ---------- 320×568 ----------
    errs3 = []
    ctx3, pg3, errs3 = boot(br, 320, 568, tag='320', settle=3800)
    seed(pg3)
    a320 = []
    pg3.evaluate("() => { window.__SR.ui.showPane('play'); window.__SR.toMenu(); window.__SR.step(0.1); }")
    pg3.wait_for_timeout(200)
    a320.append(('lobby', audit(pg3)))
    shot(pg3, os.path.join(SCR, 'v12878-lobby-320.png'))
    pg3.click('#bag-tab'); pg3.wait_for_timeout(350)
    for tab in ['racket', 'skill', 'court', 'gut']:
        pg3.evaluate("(t) => { const b = document.querySelector('.bmt[data-bagmain=\"' + t + '\"]'); if (b) b.click(); }", tab)
        pg3.wait_for_timeout(260)
        a320.append(('bag-' + tab, audit(pg3)))
    pg3.evaluate("() => { const b = document.getElementById('bag-back'); if (b) b.click(); }"); pg3.wait_for_timeout(200)
    pg3.evaluate("() => { const b = document.getElementById('shop-open'); if (b) b.click(); }"); pg3.wait_for_timeout(300)
    a320.append(('shop', audit(pg3)))
    pg3.evaluate("() => { const b = document.querySelector('#shop .shop-close'); if (b) b.click(); }"); pg3.wait_for_timeout(200)
    pg3.evaluate("() => { const b = document.getElementById('chest-tab'); if (b) b.click(); }"); pg3.wait_for_timeout(300)
    a320.append(('keychest', audit(pg3)))
    pg3.evaluate("() => { const b = document.querySelector('#kc-close'); if (b) b.click(); window.__SR.ui.closeKeyChest(); }"); pg3.wait_for_timeout(200)
    pg3.evaluate("() => { window.__SR.save.flags.adminUnlocked = true; const b = document.getElementById('m-settings'); if (b) b.click(); }"); pg3.wait_for_timeout(280)
    a320.append(('settings', audit(pg3)))
    pg3.evaluate("() => { const b = document.getElementById('setup-close'); if (b) b.click(); }"); pg3.wait_for_timeout(200)
    bad3 = [(n, len(a['clipped']), len(a['lowc']), len(a['tiny']), len(a['small']), a['sw'] - a['cw']) for n, a in a320
            if a['clipped'] or a['lowc'] or a['tiny'] or a['small'] or a['sw'] > a['cw'] + 1]
    check('P3 320 전 화면 %d곳 감사 — 넘침 0 · 잘림 0 · 저대비 0 · 8px 미만 0 · 28px 미만 버튼 0' % len(a320), not bad3, bad3[:4])
    # 320 인게임 VS 아바타 + 드로우콜
    pg3.evaluate("() => { const S=window.__SR; S.start({view:'3p'}); S.step(0.5); }")
    pg3.wait_for_timeout(300)
    r3 = pg3.evaluate("""() => { const S=window.__SR; const w=(id)=>{ const e=document.getElementById(id); const r=e.getBoundingClientRect(); return Math.round(r.width); };
      return { sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, calls: S.info().calls, avMy: w('vs-my-ava'), avAi: w('vs-ai-ava') }; }""")
    shot(pg3, os.path.join(SCR, 'v12878-ingame-vs-320.png'))
    check('P4 320 인게임 — 넘침 %d/%d · 드로우콜 %d(≤350) · VS 아바타 %d/%dpx' % (r3['sw'], r3['cw'], r3['calls'], r3['avMy'], r3['avAi']),
          r3['sw'] <= r3['cw'] and r3['calls'] <= 350 and r3['avMy'] >= 24 and r3['avAi'] >= 24, r3)
    check('P5 320 콘솔 오류 0', len(ERG(errs3)) == 0, ERG(errs3)[:4])
    ctx3.close()

    # ---------- 라이브 ----------
    if args.live:
        ctx4 = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
        pg4 = ctx4.new_page(); le = []
        pg4.on('console', lambda m: le.append(m.text) if m.type == 'error' else None)
        pg4.on('pageerror', lambda e: le.append(str(e)))
        pg4.goto(BASE2, wait_until='load', timeout=60000)
        pg4.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg4.wait_for_timeout(4000)
        lv = pg4.evaluate("""() => { const S = window.__SR; const av=document.getElementById('lobby-av');
          const ok = { av: av ? av.getAttribute('src') : '', foot: (document.querySelector('.m-foot')||{}).textContent,
            cs: getComputedStyle(document.getElementById('start-btn')).backgroundImage, logo: !!document.querySelector('.v78-logo') }; return ok; }""")
        shot(pg4, os.path.join(SCR, 'live-cs-390.png'))
        check('L1 라이브 /court-smash/ — v1.28.78 · 얼굴 아바타 %s · 광택 로고 %s' % (lv['av'].split('/')[-1].split('?')[0], lv['logo']),
              ('v' + VER) in (lv['foot'] or '') and 'siwoo-thumb' in lv['av'] and lv['logo'], lv)
        check('L2 라이브 /court-smash/ 콘솔 오류 0', len(ERG(le)) == 0, ERG(le)[:4])
        ctx4.close()

    br.close()

# ---------- 전/후 비교 시트 ----------
try:
    from PIL import Image, ImageDraw
    before_l = os.path.join(OUT, 'v12876-lobby-default-siwoo-390.png')
    before_b = os.path.join(OUT, 'v12877-bag-racket-390.png')
    after_l = os.path.join(OUT, 'v12878-lobby-390.png')
    after_b = os.path.join(OUT, 'v12878-bag-390.png')
    ims = [Image.open(p).convert('RGB') for p in (before_l, after_l, before_b, after_b)]
    W0 = 390; H0 = 844
    sheet = Image.new('RGB', (W0 * 4 + 30, H0 + 34), (10, 18, 34))
    dr = ImageDraw.Draw(sheet)
    labels = ['v1.28.76 DEEP GREEN (before)', 'v1.28.78 BLUE GOLD (after)', 'v1.28.77 DEEP GREEN (before)', 'v1.28.78 BLUE GOLD (after)']
    for i, (im, lb) in enumerate(zip(ims, labels)):
        im2 = im.resize((W0, H0))
        sheet.paste(im2, (i * (W0 + 10), 30))
        dr.text((i * (W0 + 10) + 8, 8), lb, fill=(200, 235, 255))
    sheet.save(os.path.join(OUT, 'v12878-compare-before-after.png'))
except Exception as ex:
    print('compare err', ex)

# ---------- 필수 캡처 ----------
need = ['v12878-lobby-390.png', 'v12878-ingame-vs-390.png', 'v12878-bag-390.png', 'v12878-chest-burst-390.png',
        'v12878-chest-summary-390.png', 'v12878-compare-before-after.png']
sizes = {f: os.path.getsize(os.path.join(OUT, f)) for f in need if os.path.exists(os.path.join(OUT, f))}
check('Z1 필수 캡처 %d종 /workspace/downloads' % len(need), len(sizes) == len(need) and all(v > 5000 for v in sizes.values()), sizes)

summary = {'ok': len([r for r in res if r['ok']]), 'fail': len(fails), 'total': len(res), 'fails': fails}
with open(os.path.join(OUT, 'verify-%s.json' % TAG), 'w') as f:
    json.dump({'summary': summary, 'results': res}, f, ensure_ascii=False, indent=1)
print('\n==== SUMMARY %s ====' % TAG)
print('PASS %d / %d  FAIL %d' % (summary['ok'], summary['total'], summary['fail']))
for f_ in fails:
    print(' - FAIL:', f_)
sys.exit(1 if fails else 0)
