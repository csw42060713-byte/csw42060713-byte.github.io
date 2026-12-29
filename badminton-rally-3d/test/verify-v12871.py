# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.71 검증 — 경쟁작 비교 분석 후 핵심 타격감·연출 수정

  A. 정적 — 버전 1.28.71 통일 · v1.28.71 마커 · v1.28.70 기능 보존 · 실존 선수 이름 0 · 독립 앱 동기화
  B. 🏆 승리 세리머니 `#victory-ui` 캡션 — 하늘로 던진 라켓과 겹침 0 (390·320) · 하단 가로 알약 · 잘림 0 · 캡처
  C. 🎯 타격 카메라 임펄스 — 히트스톱 유지 + 3인칭 FOV 펀치(kick)·미세 셰이크(shake)·롤 잔상(punch) 실제 적용
     · 1.2초 뒤 모두 0 으로 복귀(punch 무감쇠 버그 수정) · 1인칭도 적용
  D. 💥 스매시 결정구 착지 임팩트 — 상대 코트에 꽂히는 순간 바닥 충격파·스파크·먼지·셰이크 (일반 구질 착지엔 0)
  E. 📣 장랠리 관중 환호 파도 — 10타·15타에 3D 관중 환호(1차) + 0.42초 뒤 2차 파도 (5타엔 0)
  F. 성능 — 드로우콜(기본·스매시·착지) ≤ 360
  G. 글씨 감사 390×844 — 로비·인게임·세리머니·결과 · 잘림/저대비/8px미만/겹침/가로 넘침 0 · 콘솔 오류 0
  H. 320×568 — 세리머니 캡션 겹침 0 · 글씨 감사 · 콘솔 오류 0
  I. 캡처 저장 확인 (+ v1.28.70 대비 전/후 비교 시트)
  K. 라이브(--live) — ?nocache=12871 · /court-smash/?nocache=12871

  python3 test/verify-v12871.py            # 로컬
  python3 test/verify-v12871.py --live     # 라이브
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
SCR = '/workspace/work/scratch71'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
args = AP.parse_args()

PORT = 9396
VER = '1.28.71'
TAG = 'v12871-live' if args.live else 'v12871'
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12871&test=1'
    BASE2 = 'https://csw42060713-byte.github.io/court-smash/?nocache=12871'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12871' % PORT
    BASE2 = 'http://127.0.0.1:%d/court-smash/?nocache=12871&test=1' % PORT

fails = []
res = []


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True)[:620] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path, origin=None):
    org = origin or ORIGIN
    sep = '?' if '?' not in path else '&'
    url = org + path + (sep + ('nocache=12871' if args.live else 'nc=12871') if ('nc=' not in path and 'nocache=' not in path) else '')
    r = urllib.request.urlopen(url, timeout=30)
    return r.status, r.read().decode('utf-8', 'replace')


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
  let textEls=0, solidBgEls=0;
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
    if(bg.solid && bg.c && !e.closest('.rv-overlay')){ solidBgEls++; const fg=parse(cs.color); if(fg){ const cr=ratio(fg,bg.c); const bold=parseInt(cs.fontWeight)>=700; const large=fs>=18.66||(fs>=14&&bold); const need=large?3:4.5; if(cr<need) lowc.push({t:txt.slice(0,28), cls:(e.className||'').toString().slice(0,36), cr:+cr.toFixed(2), need, fs}); } }
  }
  const overlaps=[];
  const boxes=[...scope.querySelectorAll('*')].filter(e=>{ const cs=getComputedStyle(e); if(cs.display==='none'||cs.visibility==='hidden'||parseFloat(cs.opacity)<0.05) return false; if(!e.childElementCount && !(e.textContent||'').trim()) return false; const r=e.getBoundingClientRect(); return r.width>4 && r.height>4 && r.bottom>0 && r.top<vh; });
  const pos=boxes.filter(e=>{ const cs=getComputedStyle(e); if(cs.position!=='absolute'&&cs.position!=='fixed') return false; if(e.parentElement===document.body) return false; if(e.childElementCount) return false; if(e.classList.contains('emote-bubble')||e.id==='hud'||e.id==='app') return false; return true; });
  for(let i=0;i<pos.length;i++) for(let j=i+1;j<pos.length;j++){
    const a=pos[i], b=pos[j]; if(a.contains(b)||b.contains(a)) continue;
    const ra=a.getBoundingClientRect(), rb=b.getBoundingClientRect();
    const ox=Math.min(ra.right,rb.right)-Math.max(ra.left,rb.left), oy=Math.min(ra.bottom,rb.bottom)-Math.max(ra.top,rb.top);
    if(ox>6 && oy>6 && (a.childElementCount===0||b.childElementCount===0)) overlaps.push({a:(a.id||a.className||a.tagName).toString().slice(0,26), b:(b.id||b.className||b.tagName).toString().slice(0,26), ox:Math.round(ox), oy:Math.round(oy)});
  }
  return { sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth, textEls, solidBgEls, clipped:clipped.slice(0,30), lowc:lowc.slice(0,30), tiny:tiny.slice(0,30), overlaps:overlaps.slice(0,20) };
}"""

# ================= A. 정적 =================
if not args.live:
    FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'css/style.css', 'js/config.js', 'js/store.js',
             'js/ui.js', 'js/main.js', 'js/court.js', 'js/effects.js', 'js/online.js']
    texts = {}
    for f in FILES:
        st, t = get(f)
        texts[f] = t
        if st != 200:
            check('A0 파일 응답 ' + f, False, {'http': st})
    html, sw, pkg, css, prv = texts['index.html'], texts['sw.js'], texts['package.json'], texts['css/style.css'], texts['privacy.html']
    cfg, stc, uij, mn, crt, efx, onl = (texts['js/config.js'], texts['js/store.js'], texts['js/ui.js'], texts['js/main.js'],
                                        texts['js/court.js'], texts['js/effects.js'], texts['js/online.js'])

    check('A1 버전 v%s 통일 — index ?v=/footer · sw.js VERSION · package.json · js import 쿼리 · privacy · 구버전 ?v=1.28.70 잔존 0' % VER,
          ('v' + VER) in html and ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html
          and ("VERSION = '%s'" % VER) in sw and ('"version": "%s"' % VER) in pkg and ('v%s' % VER) in prv
          and ('?v=1.28.70' not in (html + sw + uij + mn + stc + cfg + crt + efx + onl)),
          {'sw': ("VERSION = '%s'" % VER) in sw, 'pkg': ('"version": "%s"' % VER) in pkg, 'privacy': ('v' + VER) in prv})
    check('A2 v1.28.71 소스/CSS 마커 — 타격 카메라 임펄스(3인칭 kick·shake·punch 감쇠) · 스매시 착지 임팩트(landImpact) · 관중 환호 파도(crowdWaveAt) · 세리머니 하단 알약',
          'v1.28.71' in mn and 'G.camJit' in mn and 'G.camBaseFov' in mn and 'G.landImpact' in mn and 'G.crowdWaveAt' in mn
          and 'Math.pow(0.004, dt)' in mn and 'shk3' in mn and 'sfx.landHeavy()' in mn
          and 'v1.28.71' in css and 'bottom: calc(22px + var(--sab))' in css and 'width: max-content' in css)
    check('A3 v1.28.70 기능 보존(정적) — 감정표현 6종 · 세리머니 3종 · 출석 마일스톤 · 초보 dropChance 0.36 · 열쇠 골드 구매 폐지 · 히트스톱 유지',
          'EMOTES' in cfg and 'VICTORY_CELEBS' in cfg and 'ATTENDANCE_MILESTONES' in cfg and 'dropChance: 0.36' in cfg
          and "reason: 'disabled'" in stc and 'G.hitstopT > 0' in mn and 'EMOTE_COST = 15' in cfg)
    check('A4 실존 선수 이름 0 (v1.28.71 소스 기준)', not any(nm in (cfg + stc + uij + mn + crt) for nm in ['김원호', '안세영', '서승재']))
    try:
        CS = os.path.join(os.path.dirname(ROOT), 'court-smash')
        sw2 = open(os.path.join(CS, 'sw.js'), encoding='utf-8').read()
        h2 = open(os.path.join(CS, 'index.html'), encoding='utf-8').read()
        ex_js = os.path.exists(os.path.join(CS, 'js', 'app.min.js'))
        ex_css = os.path.exists(os.path.join(CS, 'css', 'style.min.css'))
        check('A5 독립 앱 court-smash 버전 1.28.71 동기화 — sw.js VERSION · dist app.min.js/css/style.min.css 탑재 · index v1.28.71',
              ("VERSION = '%s'" % VER) in sw2 and 'app.min.js' in h2 and 'style.min.css' in h2 and ex_js and ex_css and ('v' + VER) in h2)
    except Exception as ex:
        check('A5 독립 앱 court-smash 접근', False, str(ex)[:120])

# ================= 브라우저 공통 =================
def boot(p, w, h, url=None, tag='390'):
    errs = []
    pg = P.page(br, url or BASE, w, h, errs=errs, tag=tag + '-' + TAG)
    pg.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.save.coins=1500; S.save.keys=20; S.save.trophy=320; S.save.celebs={owned:['racket_toss'], equipped:'racket_toss'}; S.save.settings.emoteBlock=false; S.ui.refreshMenu(); }""")
    return pg, errs


def audit(pg, name, logs):
    pg.wait_for_timeout(160)
    r = pg.evaluate(AUDIT_JS)
    logs.append((name, r))
    return r


def summarize(logs):
    tot_clip = sum(len(x[1]['clipped']) for x in logs)
    tot_low = sum(len(x[1]['lowc']) for x in logs)
    tot_tiny = sum(len(x[1]['tiny']) for x in logs)
    tot_ov = sum(len(x[1]['overlaps']) for x in logs)
    tot_text = sum(x[1]['textEls'] for x in logs)
    tot_solid = sum(x[1]['solidBgEls'] for x in logs)
    over = [x[0] for x in logs if x[1]['sw'] > x[1]['cw']]
    bad = [(n, x['clipped'][:3], x['lowc'][:2], x['tiny'][:2], x['overlaps'][:2]) for n, x in logs if x['clipped'] or x['lowc'] or x['tiny'] or x['overlaps'] or x['sw'] > x['cw']]
    return dict(screens=len(logs), texts=tot_text, solid=tot_solid, clip=tot_clip, low=tot_low, tiny=tot_tiny, overlap=tot_ov, overflow=over, bad=bad)


VIC_LOOP = """() => { const S=window.__SR, G=S.G; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.2); S.score(10,5); S.award('me','IN'); }"""

VIC_FLIGHT = r"""() => { const S=window.__SR, G=S.G; let banner=null, overlapN=0, minGap=1e9, n=0, maxY=0, det=false, airT=-1;
  for(let i=0;i<120;i++){ S.step(0.05); const v=S.celebs.state();
    if(v.phase==='victory'){ const el=document.getElementById('victory-ui'); el.style.animation='none';
      const br=el.getBoundingClientRect(); banner={l:Math.round(br.left),t:Math.round(br.top),r:Math.round(br.right),b:Math.round(br.bottom),w:Math.round(br.width),h:Math.round(br.height),vh:innerHeight,vw:innerWidth};
      const ts=v.toss; if(ts && ts.detached){ det=true; if(ts.phase==='air' && airT<0) airT=+v.t.toFixed(2); if(ts.y>maxY) maxY=ts.y;
        const nd=S.proj(ts.x, ts.y, ts.z); const px=(nd.x*0.5+0.5)*innerWidth, py=(-nd.y*0.5+0.5)*innerHeight;
        const ox=Math.min(br.right, px+12)-Math.max(br.left, px-12), oy=Math.min(br.bottom, py+12)-Math.max(br.top, py-12);
        if(ox>0 && oy>0) overlapN++;
        const gap=Math.max(br.top-py, py-br.bottom); if(gap<minGap) minGap=gap; n++; }
    }
    if(S.state().phase==='over') break;
  }
  const el=document.getElementById('victory-ui'); const kids=[...el.children].map(c=>({t:c.textContent, clip:c.scrollWidth>c.clientWidth+1, r:(()=>{const b=c.getBoundingClientRect();return [Math.round(b.left),Math.round(b.top),Math.round(b.right),Math.round(b.bottom)]})()}));
  return {banner, overlapN, minGap:+minGap.toFixed(1), n, maxY:+maxY.toFixed(2), det, airT, kids, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth}; }"""


with sync_playwright() as p:
    br = P.launch(p)

    # ---------- 390×844 ----------
    pg, errs390 = boot(p, 390, 844, tag='390')
    logs390 = []
    pg.evaluate("() => { const S=window.__SR; S.start({view:'3p'}); S.step(0.3); }")
    pg.wait_for_timeout(150)
    calls_base = pg.evaluate("() => window.__SR.info().calls")
    audit(pg, 'ingame3p-390', logs390)
    pg.evaluate("() => { window.__SR.toMenu(); window.__SR.step(0.1); window.__SR.ui.showPane('play'); window.__SR.ui.refreshMenu(); }")
    audit(pg, 'lobby-390', logs390)

    # ===== B. 승리 세리머니 캡션 =====
    pg.evaluate(VIC_LOOP)
    r0 = pg.evaluate("""() => { const S=window.__SR; for(let i=0;i<120;i++){ S.step(0.05); const v=S.celebs.state(); if(v.phase==='victory' && v.t>=0.80) return {t:+v.t.toFixed(2), phase:v.phase}; } return null; }""")
    pg.wait_for_timeout(140)
    pg.evaluate("""() => { const el=document.getElementById('victory-ui'); el.getAnimations().forEach(a => { try { a.finish(); } catch(e){} }); }""")
    pg.wait_for_timeout(60)
    r = pg.evaluate("""() => { const S=window.__SR; const el=document.getElementById('victory-ui'); const cs=getComputedStyle(el); const b=el.getBoundingClientRect();
      const kids=[...el.children].map(c=>{ const cr=c.getBoundingClientRect(); return {t:c.textContent, clip:c.scrollWidth>c.clientWidth+1, r:[Math.round(cr.left),Math.round(cr.top),Math.round(cr.right),Math.round(cr.bottom)]}; });
      return { op:+cs.opacity, disp:cs.display, rect:[Math.round(b.left),Math.round(b.top),Math.round(b.right),Math.round(b.bottom)], h:Math.round(b.height), w:Math.round(b.width),
        inView: b.left>=0 && b.right<=innerWidth && b.top>=0 && b.bottom<=innerHeight, bottomGap: Math.round(innerHeight-b.bottom), phase:S.state().phase, vt:+S.celebs.state().t.toFixed(2),
        txt: el.innerText.replace(/\\s+/g,' '), kids, radius: cs.borderTopLeftRadius, pos: cs.position, z: cs.zIndex }; }""")
    check('B1 🏆 세리머니 캡션(#victory-ui) 하단 가로 알약 — 화면 안(하단 여백 %dpx) · 1줄(높이 %dpx ≤ 40) · opacity %.0f · 텍스트 "%s"' % (
          r.get('bottomGap', -1), r.get('h', 99), r.get('op', 0), r.get('txt', '')),
          bool(r0) and r['phase'] == 'victory' and r['disp'] != 'none' and r['op'] >= 0.99 and r['pos'] == 'fixed' and r['inView'] and r['h'] <= 40
          and 10 <= r['bottomGap'] <= 40 and r['w'] <= 374 and ('승리' in r['txt']) and ('라켓 하늘로 던지기' in r['txt']) and ('탭하면 결과 보기' in r['txt'])
          and all(not k['clip'] for k in r['kids']), r)
    shot(pg, os.path.join(OUT, 'v12871-victory-toss-390.png'))
    pg.evaluate("() => { const S=window.__SR; for(let i=0;i<60;i++){ S.step(0.05); if(S.state().phase==='over') break; } }")
    pg.wait_for_timeout(120)
    audit(pg, 'result-390', logs390)

    # 던진 라켓 궤적 전체 vs 캡션 겹침 0 (새 게임)
    pg.evaluate(VIC_LOOP)
    f = pg.evaluate(VIC_FLIGHT)
    b = f['banner']
    check('B2 하늘로 던진 라켓 궤적(%d프레임) vs 캡션 겹침 0 — 최소 간격 %.0fpx(≥100) · 라켓 분리·상승 %.1fm(air t=%s) · 캡션 1줄 %dx%dpx · 텍스트 잘림 0' % (
          f['n'], f['minGap'], f['maxY'], f['airT'], b['w'], b['h']),
          f['det'] and f['maxY'] > 2.5 and f['overlapN'] == 0 and f['minGap'] >= 100 and f['n'] >= 10 and b['h'] <= 40
          and b['t'] >= 0 and b['b'] <= 844 and b['l'] >= 0 and b['r'] <= 390 and all(not k['clip'] for k in f['kids']) and f['sw'] == f['cw'], f)
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); }")
    pg.wait_for_timeout(100)

    # ===== C. 타격 카메라 임펄스 =====
    r = pg.evaluate("""() => { const S=window.__SR, G=S.G; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.3);
      S.setupRally({ x: 0.10, y: 1.90, z: -4.40, vx: 0, vy: -1.6, vz: -1.2, px: 0.10, pz: -4.20, from: 'ai' });
      S.gesture('down', 0.92, {});
      let hsMax=0, hit=-1;
      for (let i=0;i<80 && !(G.matchStats.hits>=1); i++){ S.step(1/120); if(G.hitstopT>hsMax) hsMax=G.hitstopT; }
      hit=G.matchStats.hits; const t0=S.lastShot(); const c0=S.camState();
      S.step(0.03); const c1=S.camState();
      S.step(0.10); const c2=S.camState();
      /* 상대 코트 착지 임팩트(셰이크)와 섞이지 않게 셔틀을 내 코트 위로 옮겨 랠리를 끝냅니다(득점은 상대) */
      G.sh.x=0; G.sh.z=-2.0; G.sh.y=2.2; G.sh.vx=0; G.sh.vy=0; G.sh.vz=0;
      S.step(1.2); const c3=S.camState();
      return { hit, type:t0.type, q:t0.quality, hsMax:+hsMax.toFixed(3), land:G.landImpact||0, c0, c1:{kick:+c1.kick.toFixed(3), shake:+c1.shake.toFixed(4), punch:+c1.punch.toFixed(3), fov:+c1.fov.toFixed(2), baseFov:+c1.baseFov.toFixed(2), jit:c1.jit},
        c2:{kick:+c2.kick.toFixed(3), shake:+c2.shake.toFixed(4), punch:+c2.punch.toFixed(3), fov:+c2.fov.toFixed(2), baseFov:+c2.baseFov.toFixed(2), jit:c2.jit},
        c3:{kick:c3.kick, shake:c3.shake, punch:c3.punch, fov:+c3.fov.toFixed(2), baseFov:+c3.baseFov.toFixed(2), jit:c3.jit} }; }""")
    c1, c2, c3 = r['c1'], r['c2'], r['c3']
    check('C1 스매시 타격 카메라 임펄스(3인칭) — 히트스톱 유지(%.0fms) · 직후 kick %.2f·shake %.4f·punch %.2f · 셰이크 오프셋 dx/dy/rz 적용 %s · FOV 펀치 +%.2f°' % (
          r['hsMax'] * 1000, c1['kick'], c1['shake'], c1['punch'], c1['jit'], c1['fov'] - c1['baseFov']),
          r['hit'] == 1 and r['type'] == 'smash' and r['hsMax'] >= 0.02 and c1['kick'] >= 0.08 and c1['shake'] >= 0.004 and c1['punch'] >= 0.25
          and bool(c1['jit']) and (abs(c1['jit']['dx']) + abs(c1['jit']['dy']) + abs(c1['jit']['rz'])) >= 0.002
          and (c1['fov'] - c1['baseFov']) >= 0.4, r)
    check('C2 타격 임펄스 감쇠 복귀 — 0.13초 뒤에도 잔존(kick %.2f·shake %.4f) → 1.2초 뒤 kick·shake·punch 모두 0 · 셰이크 오프셋 해제 · |FOV−기준| %.2f°(<0.25) [punch 무감쇠 버그 수정]' % (
          c2['kick'], c2['shake'], abs(c3['fov'] - c3['baseFov'])),
          c2['kick'] > 0 and c2['shake'] > 0 and c2['punch'] > 0 and c3['kick'] == 0 and c3['shake'] == 0 and c3['punch'] == 0
          and c3['jit'] is None and abs(c3['fov'] - c3['baseFov']) < 0.25, {'c2': c2, 'c3': c3})
    # 1인칭도 kick·shake 적용·복귀
    r = pg.evaluate("""() => { const S=window.__SR, G=S.G; S.toMenu(); S.step(0.1); S.start({view:'1p'}); S.step(0.3);
      S.setupRally({ x: 0.10, y: 1.90, z: -4.40, vx: 0, vy: -1.6, vz: -1.2, px: 0.10, pz: -4.20, from: 'ai' });
      S.gesture('down', 0.92, {});
      for (let i=0;i<80 && !(G.matchStats.hits>=1); i++) S.step(1/120);
      const t0=S.lastShot(); const c0=S.camState(); S.step(0.04); const c1=S.camState(); S.step(1.2); const c2=S.camState();
      return { type:t0.type, a:{kick:+c0.kick.toFixed(3), shake:+c0.shake.toFixed(4)}, b:{kick:+c1.kick.toFixed(3), shake:+c1.shake.toFixed(4), fov:+c1.fov.toFixed(2)}, c:{kick:c2.kick, shake:c2.shake, punch:c2.punch, fov:+c2.fov.toFixed(2)} }; }""")
    check('C3 1인칭도 타격 임펄스 — 직후 kick %.2f·shake %.4f · 1.2초 뒤 모두 0(FOV %.1f° 로 정착)' % (r['a']['kick'], r['a']['shake'], r['c']['fov']),
          r['type'] == 'smash' and r['a']['kick'] >= 0.08 and r['a']['shake'] >= 0.004 and r['c']['kick'] == 0 and r['c']['shake'] == 0 and r['c']['punch'] == 0, r)
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); }")

    # ===== D. 스매시 결정구 착지 임팩트 =====
    r = pg.evaluate("""() => { const S=window.__SR, G=S.G; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.3);
      S.setupRally({ x: 0.10, y: 1.90, z: -4.40, vx: 0, vy: -1.6, vz: -1.2, px: 0.10, pz: -4.20, from: 'ai' });
      S.gesture('down', 0.92, {});
      for (let i=0;i<80 && !(G.matchStats.hits>=1); i++) S.step(1/120);
      const type=(S.lastShot()||{}).type;
      const me0=G.match.points.me;
      G.sh.x=-1.2; G.sh.z=4.2; G.sh.y=0.30; G.sh.vx=0; G.sh.vy=-6.0; G.sh.vz=0.2;
      let imp=0; for (let i=0;i<30; i++){ S.step(1/60); if (G.landImpact>0) { imp=G.landImpact; break; } }
      S.step(1/60); S.step(1/60);
      const f=S.fxInfo(); const cs=S.camState(); const lg=G.log[G.log.length-1]; const calls=S.info().calls;
      return { type, imp, phase:G.phase, me0, me1:G.match.points.me, fx:f, shake:+cs.shake.toFixed(4), kick:+cs.kick.toFixed(3), log:lg, calls }; }""")
    calls_land = r['calls']
    f = r['fx']
    check('D1 💥 스매시 결정구 착지 임팩트 — 상대 코트 IN(x %.1f) · landImpact %d · 바닥 충격파 ring·wave·코어·스파크 %d개·빔 %d줄 · 셰이크 %.3f · 드로우콜 %d(≤360)' % (
          r['log']['x'], r['imp'], f['sparks'], f['streaks'], r['shake'], r['calls']),
          r['type'] == 'smash' and r['imp'] == 1 and r['me1'] == r['me0'] + 1 and r['log']['reason'] == 'IN' and r['log']['shot'] == 'smash'
          and f['ring'] and f['ring3'] and f['core'] and f['wave'] and f['glow'] and f['sparks'] >= 10 and f['streaks'] >= 3
          and r['shake'] >= 0.01 and r['calls'] <= 360, r)
    shot(pg, os.path.join(OUT, 'v12871-smash-land-390.png'))
    check('D1b 캡처 v12871-smash-land-390.png 저장', os.path.exists(os.path.join(OUT, 'v12871-smash-land-390.png')) and os.path.getsize(os.path.join(OUT, 'v12871-smash-land-390.png')) > 5000)

    # 부정 대조 — 일반 구질(클리어) 위닝 착지에는 착지 임팩트 0
    r2 = pg.evaluate("""() => { const S=window.__SR, G=S.G; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.3);
      S.setupRally({ x: 0.10, y: 1.90, z: -4.40, vx: 0, vy: -1.6, vz: -1.2, px: 0.10, pz: -4.20, from: 'ai' });
      S.gesture('down', 0.92, {});
      for (let i=0;i<80 && !(G.matchStats.hits>=1); i++) S.step(1/120);
      G.lastShotType = 'clear';
      G.sh.x=-2.2; G.sh.z=4.7; G.sh.y=0.30; G.sh.vx=0; G.sh.vy=-6.0; G.sh.vz=0.2;
      for (let i=0;i<30; i++){ S.step(1/60); if (G.log.length && G.log[G.log.length-1].shot === 'clear') break; }
      return { imp:G.landImpact||0, lg:G.log[G.log.length-1] }; }""")
    check('D2 부정 대조 — 일반 클리어 위닝 착지에는 착지 임팩트 0 (landImpact %d)' % r2['imp'],
          r2['imp'] == 0 and r2['lg']['reason'] == 'IN' and r2['lg']['shot'] == 'clear', r2)

    # ===== E. 장랠리 관중 환호 파도 =====
    r = pg.evaluate("""() => { const S=window.__SR, G=S.G; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.3);
      S.setupRally({ x: 0.10, y: 1.90, z: -4.40, vx: 0, vy: -1.6, vz: -1.2, px: 0.10, pz: -4.20, from: 'ai' });
      G.rallyShots = 10; G.comboTier = 5;
      S.gesture('down', 0.92, {});
      for (let i=0;i<80 && !(G.matchStats.hits>=1); i++) S.step(1/120);
      const c1=S.arena.crowd(); const w1={n:G.crowdWaveN||0, at:G.crowdWaveAt};
      S.step(0.06); const c1b=S.arena.crowd();
      S.step(0.5); const c2=S.arena.crowd(); const w2={n:G.crowdWaveN||0, n2:G.crowdWave2N||0, at:G.crowdWaveAt};
      return { rally:G.rallyShots, comboTier:G.comboTier, cheer1:+c1.cheer.toFixed(3), arms1:c1.arms, cheer1b:+c1b.cheer.toFixed(3), arms1b:c1b.arms,
        cheer2:+c2.cheer.toFixed(3), arms2:c2.arms, wave1:w1, wave2:w2 }; }""")
    check('E1 📣 장랠리(10타) 관중 환호 파도 — 1차 cheer %.2f·응원 팔 %d · 0.42초 뒤 2차 파도 cheer2 %.2f·팔 %d · crowdWave %d/%d' % (
          r['cheer1'], r['arms1b'], r['cheer2'], r['arms2'], r['wave1']['n'], r['wave2']['n2']),
          r['comboTier'] == 10 and r['cheer1'] >= 0.4 and r['arms1b'] >= 10 and r['wave1']['n'] == 1 and r['wave2']['n2'] == 1
          and r['cheer2'] >= 0.3 and r['arms2'] >= 10, r)
    shot(pg, os.path.join(OUT, 'v12871-rally-crowd-390.png'))
    r = pg.evaluate("""() => { const S=window.__SR, G=S.G; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.3);
      S.setupRally({ x: 0.10, y: 1.90, z: -4.40, vx: 0, vy: -1.6, vz: -1.2, px: 0.10, pz: -4.20, from: 'ai' });
      G.rallyShots = 5; G.comboTier = 0;
      S.gesture('down', 0.92, {});
      for (let i=0;i<80 && !(G.matchStats.hits>=1); i++) S.step(1/120);
      const c=S.arena.crowd(); return { comboTier:G.comboTier, cheer:+c.cheer.toFixed(3), wave:G.crowdWaveN||0, wave2:G.crowdWave2N||0, arms:c.arms }; }""")
    check('E2 부정 대조 — 5타 구간(tier 5)에는 관중 환호 파도 0 (cheer %.2f · wave %d/%d)' % (r['cheer'], r['wave'], r['wave2']),
          r['comboTier'] == 5 and r['cheer'] < 0.05 and r['wave'] == 0 and r['wave2'] == 0, r)

    # ===== F. 드로우콜 =====
    check('F1 드로우콜 — 3인칭 기본 %d(≤360) · 스매시 착지 임팩트 순간 %d(≤360) — fx 풀 재사용으로 증가 없음' % (calls_base, calls_land),
          calls_base <= 360 and calls_land <= 360, {'base': calls_base, 'land': calls_land})

    # ===== G. 글씨 감사 390 =====
    s390 = summarize(logs390)
    check('G1 글씨 감사 390×844 — %d개 화면 · 텍스트 %d개 · 잘림 0 · 저대비 0 · 8px미만 0 · 겹침 0 · 가로 넘침 0' % (s390['screens'], s390['texts']),
          s390['clip'] == 0 and s390['low'] == 0 and s390['tiny'] == 0 and s390['overlap'] == 0 and len(s390['overflow']) == 0,
          {'screens': s390['screens'], 'clip': s390['clip'], 'low': s390['low'], 'tiny': s390['tiny'], 'overlap': s390['overlap'], 'overflow': s390['overflow'], 'bad': s390['bad'][:4]})
    check('G2 390×844 콘솔 오류 0', len(err_filter(errs390)) == 0, errs390[:4])
    pg.close()

    # ---------- 320×568 ----------
    pg, errs320 = boot(p, 320, 568, tag='320')
    logs320 = []
    pg.evaluate("() => { const S=window.__SR; S.ui.showPane('play'); S.ui.refreshMenu(); }")
    audit(pg, 'lobby-320', logs320)
    pg.evaluate(VIC_LOOP)
    pg.evaluate("""() => { const S=window.__SR; for(let i=0;i<120;i++){ S.step(0.05); const v=S.celebs.state(); if(v.phase==='victory' && v.t>=0.82) return v; } return null; }""")
    pg.wait_for_timeout(140)
    pg.evaluate("""() => { const el=document.getElementById('victory-ui'); el.getAnimations().forEach(a => { try { a.finish(); } catch(e){} }); }""")
    pg.wait_for_timeout(60)
    r = pg.evaluate("""() => { const el=document.getElementById('victory-ui'); const cs=getComputedStyle(el); const b=el.getBoundingClientRect();
      const kids=[...el.children].map(c=>({t:c.textContent, clip:c.scrollWidth>c.clientWidth+1, r:(()=>{const x=c.getBoundingClientRect();return [Math.round(x.left),Math.round(x.top),Math.round(x.right),Math.round(x.bottom)]})()}));
      return { rect:[Math.round(b.left),Math.round(b.top),Math.round(b.right),Math.round(b.bottom)], h:Math.round(b.height), w:Math.round(b.width), op:+cs.opacity,
        inView:b.left>=0 && b.right<=320 && b.top>=0 && b.bottom<=568, kids, txt:el.innerText.replace(/\\s+/g,' '), sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth }; }""")
    check('H1 320×568 세리머니 캡션 — 화면 안(%dx%d) · 높이 %dpx(≤3줄) · opacity %.0f · 잘림 0 · 가로 넘침 0' % (r['w'], r['h'], r['h'], r['op']),
          r['inView'] and r['h'] <= 56 and r['w'] <= 312 and r['op'] >= 0.99 and all(not k['clip'] for k in r['kids'])
          and r['sw'] == r['cw'] and ('승리' in r['txt']), r)
    shot(pg, os.path.join(SCR, 'victory-toss-320.png'))
    pg.evaluate("() => { const S=window.__SR; for(let i=0;i<60;i++){ S.step(0.05); if(S.state().phase==='over') break; } }")
    audit(pg, 'result-320', logs320)
    # 320 던진 라켓 궤적 겹침 0
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); }")
    pg.evaluate(VIC_LOOP)
    f = pg.evaluate(VIC_FLIGHT)
    check('H2 320×568 던진 라켓 궤적 vs 캡션 겹침 %d · 최소 간격 %.0fpx(≥60) · 캡션 %dx%dpx · 넘침 0' % (f['overlapN'], f['minGap'], f['banner']['w'], f['banner']['h']),
          f['overlapN'] == 0 and f['minGap'] >= 60 and f['banner']['l'] >= 0 and f['banner']['r'] <= 320 and f['sw'] == f['cw'], f)
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.3); S.ui.hint(''); }")
    pg.wait_for_timeout(1100)   # 서브 콜아웃 타임아웃(실시간)이 끝난 뒤 감사
    audit(pg, 'ingame3p-320', logs320)
    s320 = summarize(logs320)
    check('H3 글씨 감사 320×568 — %d개 화면 · 텍스트 %d개 · 잘림 0 · 저대비 0 · 8px미만 0 · 겹침 0 · 가로 넘침 0' % (s320['screens'], s320['texts']),
          s320['clip'] == 0 and s320['low'] == 0 and s320['tiny'] == 0 and s320['overlap'] == 0 and len(s320['overflow']) == 0,
          {'screens': s320['screens'], 'clip': s320['clip'], 'low': s320['low'], 'tiny': s320['tiny'], 'overlap': s320['overlap'], 'overflow': s320['overflow'], 'bad': s320['bad'][:4]})
    check('H4 320×568 콘솔 오류 0', len(err_filter(errs320)) == 0, errs320[:4])
    pg.close()

    # ===== I. 캡처 =====
    want = ['v12871-victory-toss-390.png', 'v12871-smash-land-390.png', 'v12871-rally-crowd-390.png']
    sz = {f: (os.path.getsize(os.path.join(OUT, f)) if os.path.exists(os.path.join(OUT, f)) else 0) for f in want}
    check('I1 캡처 3종 /workspace/downloads 저장 (>5KB)', all(v > 5000 for v in sz.values()), sz)
    # 전/후 비교 시트 (v1.28.70 세리머니 캡처가 있으면)
    try:
        from PIL import Image, ImageDraw
        before = os.path.join(OUT, 'v12870-victory-toss-390.png')
        after = os.path.join(OUT, 'v12871-victory-toss-390.png')
        if os.path.exists(before) and os.path.exists(after):
            a = Image.open(before).convert('RGB'); bimg = Image.open(after).convert('RGB')
            W = a.width + bimg.width + 30; H = max(a.height, bimg.height) + 46
            sheet = Image.new('RGB', (W, H), (8, 24, 20)); d = ImageDraw.Draw(sheet)
            sheet.paste(a, (10, 40)); sheet.paste(bimg, (a.width + 20, 40))
            d.text((12, 12), 'v1.28.70 (before): caption overlaps flying racket', fill=(255, 220, 140))
            d.text((a.width + 22, 12), 'v1.28.71 (after): bottom pill, overlap 0', fill=(190, 255, 160))
            sheet.save(os.path.join(OUT, 'v12871-compare-victory.png'))
            check('I2 전/후 비교 시트 v12871-compare-victory.png 저장', os.path.getsize(os.path.join(OUT, 'v12871-compare-victory.png')) > 20000,
                  Image.open(os.path.join(OUT, 'v12871-compare-victory.png')).size)
        else:
            check('I2 전/후 비교 시트 (v12870 선행 캡처 없음 — 생략)', True, {'before': os.path.exists(before)})
    except Exception as ex:
        check('I2 전/후 비교 시트', False, str(ex)[:120])

    # ===== K. 라이브 / 독립 앱 =====
    if args.live:
        errsL = []
        pgL = P.page(br, BASE, 390, 844, errs=errsL, tag='live-main')
        r = pgL.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.save.celebs={owned:['racket_toss'], equipped:'racket_toss'};
          const per = document.querySelector('.m-foot'); const ver = per ? per.innerText : '';
          return { ver }; }""")
        f2 = pgL.evaluate("""() => { const S=window.__SR; let out=null; S.start({view:'3p'}); S.step(0.2); S.score(10,5); S.award('me','IN');
          let ov=0, n=0, gap=1e9, banner=null;
          for(let i=0;i<120;i++){ S.step(0.05); const v=S.celebs.state(); if(v.phase==='victory'){ const el=document.getElementById('victory-ui'); el.style.animation='none'; const br=el.getBoundingClientRect();
              banner={t:Math.round(br.top), b:Math.round(br.bottom), h:Math.round(br.height), w:Math.round(br.width)};
              const ts=v.toss; if(ts&&ts.detached){ const nd=S.proj(ts.x,ts.y,ts.z); const px=(nd.x*0.5+0.5)*innerWidth, py=(-nd.y*0.5+0.5)*innerHeight;
                const ox=Math.min(br.right,px+12)-Math.max(br.left,px-12), oy=Math.min(br.bottom,py+12)-Math.max(br.top,py-12); if(ox>0&&oy>0) ov++; const g=Math.max(br.top-py,py-br.bottom); if(g<gap) gap=g; n++; } }
            if(S.state().phase==='over') break; }
          return { ov, n, gap:Math.round(gap), banner }; }""")
        check('K1 라이브 메인 v1.28.71 — footer 버전 · 세리머니 캡션 겹침 %d(0) · 높이 %dpx · 간격 %dpx' % (f2['ov'], f2['banner']['h'], f2['gap']),
              ('v' + VER) in r['ver'] and f2['ov'] == 0 and f2['banner']['h'] <= 40 and f2['gap'] >= 100 and f2['n'] >= 10, {'ver': r['ver'].replace('\n', ' '), 'f': f2})
        check('K2 라이브 메인 콘솔 오류 0', len(err_filter(errsL)) == 0, errsL[:3])
        pgL.close()
        errsS = []
        pgS = P.page(br, BASE2, 390, 844, errs=errsS, tag='live-court')
        r = pgS.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.1); const q=(s)=>document.querySelector(s);
          const ver=(q('.m-foot')||{}).innerText||''; const rk=document.getElementById('victory-ui');
          return { ver, cel:S.celebs.catalog().length, em:S.emotes.catalog().length, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth, booted: !!window.__SR_BOOTED, vicCss: rk ? getComputedStyle(rk).bottom : '' }; }""")
        check('K3 /court-smash/ 독립 앱 1.28.71 — 부팅 · 감정표현 6 · 세리머니 3 · 세리머니 캡션 하단 고정(%s) · 넘침 0' % r.get('vicCss'),
              ('v' + VER) in r['ver'] and r['cel'] == 3 and r['em'] == 6 and r['sw'] == r['cw'] and r['booted'], r)
        check('K4 /court-smash/ 콘솔 오류 0', len(err_filter(errsS)) == 0, errsS[:3])
        pgS.close()

    br.close()

print('\n==== SUMMARY %s ====' % TAG)
print('PASS', len(res) - len(fails), '/', len(res), 'FAIL', len(fails))
for f in fails:
    print(' - FAIL:', f)
sys.exit(1 if fails else 0)
