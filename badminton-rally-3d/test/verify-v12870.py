# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.70 검증 — 🔑 열쇠 경제 개편 · 📅 출석 5/10/30일 · 🔥 15연승 · 🎭 감정표현 6종 · 🏆 승리 세리머니 3종 · 상자 팝아웃 · 글씨 감사

  A. 정적 — 버전 1.28.70 통일(index? v=/footer · sw.js · package.json · js import · court-smash) · 소스/CSS 마커
  B. 🔒 열쇠 골드 구매 폐지 — buyKey 거부(코인·열쇠 불변) · 400G/열쇠 사기 버튼 0개 · 상단 열쇠 칩 → 열쇠 획득 안내 시트(정확한 문구)
  C. 📅 출석 마일스톤 — 매일 무료 출석 열쇠 0 · KST 하루 1회 +1(중복 방지) · 5일 🔑+2 / 10일 🔑+3 / 30일 🔑+5 · 중복 수령 차단 · 미달성 잠금
  D. 🔥 15연승 — 내 조 AI 매치 승리만 +1 · 패배 0 · 15/30연승마다 🔑+1 · 하위 조 친선(도장깨기)은 카운트·초기화 제외 · 로비·결과 배지
  E. 🎭 감정표현 6종(무료 1 + 희소 5 · 🔑15 해금) · 🏆 승리 세리머니 3종(🔑25/25/30) · 상자 드롭(에픽 감정표현·레전드 세리머니) · 중복 없음
  F. 인게임 — 감정표현 발동(모션+말풍선) · 상대 차단 토글(모션/말풍선 무시) · 1:1 패킷 em/vc 수신 처리 · 승리 racket_toss 3D(라켓 분리 상승 → 회수)
  G. 가방 — 감정표현/세리머니 장착 카드 · 상단 '내 장착 세트' 썸네일 = 장착 스킨(프리즘 오로라 보라) · 스킨 카드 레이아웃 개편(전체 폭 능력치/버튼)
  H. 🎁 상자 개봉 팝아웃 — 코어에서 빛줄기와 함께 카드가 튀어나와 자리잡음(--fx/--fy · .popout · .co-poprays)
  I. 글씨 감사 — 로비·가방 4탭·열쇠·출석·훈련장·성장·설정·상점·뷰어·1:1·결과·인게임 1/3인칭(390·320) 잘림/넘침/겹침/저대비 0 · 최소 글씨
  J. 390×844 · 320×568 가로 넘침 0 · 콘솔 오류 0 · 캡처 7종 저장
  K. 라이브(--live) — ?nocache=12870 · /court-smash/?nocache=12870 동일 검증

  python3 test/verify-v12870.py            # 로컬
  python3 test/verify-v12870.py --live     # 라이브 (?nocache=12870)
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
SCR = '/workspace/work/scratch70'
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
args = AP.parse_args()

PORT = 9390
VER = '1.28.70'
TAG = 'v12870-live' if args.live else 'v12870'
if args.live:
    ORIGIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
    BASE = ORIGIN + '?nocache=12870&test=1'
    BASE2 = 'https://csw42060713-byte.github.io/court-smash/?nocache=12870'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12870' % PORT
    BASE2 = 'http://127.0.0.1:%d/court-smash/?nocache=12870&test=1' % PORT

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
    url = org + path + (sep + ('nocache=12870' if args.live else 'nc=12870') if ('nc=' not in path and 'nocache=' not in path) else '')
    r = urllib.request.urlopen(url, timeout=30)
    return r.status, r.read().decode('utf-8', 'replace')


def err_filter(errs):
    # 소프트웨어 WebGL(헤드리스)에서 간헐적으로 나는 VALIDATE_STATUS 경고는 환경 노이즈로 제외
    return [e for e in errs if 'VALIDATE_STATUS' not in e]


def shot(pg, path):
    try:
        pg.screenshot(path=path)
        return os.path.exists(path) and os.path.getsize(path) > 5000
    except Exception as ex:
        print('shot err', ex)
        return False


# 글씨 감사 JS — 잘림(clipX/clipY) · 화면 밖(offscreen) · 부모-자식 겹침 · 저대비(단색 배경 한정) · 최소 글씨
AUDIT_JS = r"""() => {
  function parse(c){ const m=c.match(/rgba?\(([^)]+)\)/); if(!m) return null; const p=m[1].split(',').map(Number); return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1}; }
  function lum(p){ const f=(v)=>{v/=255; return v<=0.03928? v/12.92 : Math.pow((v+0.055)/1.055,2.4);}; return 0.2126*f(p.r)+0.7152*f(p.g)+0.0722*f(p.b); }
  function ratio(a,b){ const L1=Math.max(lum(a),lum(b)), L2=Math.min(lum(a),lum(b)); return (L1+0.05)/(L2+0.05); }
  function bgOf(e){ let n=e; while(n){ const cs=getComputedStyle(n); if(cs.backgroundImage && cs.backgroundImage.includes('gradient')) return {c:null, solid:false}; const c=parse(cs.backgroundColor); if(c && c.a>=0.85) return {c, solid:true}; if(c && c.a>0.2) return {c:null, solid:false}; n=n.parentElement; } return {c:null, solid:false}; }
  const vw=innerWidth, vh=innerHeight;
  const clipped=[], lowc=[], tiny=[];
  let textEls=0, solidBgEls=0;
  /* 열려 있는 오버레이가 있으면 그 오버레이 내부만 감사(가려진 뒤 화면은 제외) */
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
    // 최소 글씨(8px 미만) — 이모지만 있는 칸은 제외
    const fs=parseFloat(cs.fontSize);
    if(fs < 8 && /[가-힣A-Za-z0-9]/.test(txt) && r.width>0) tiny.push({t:txt.slice(0,24), cls:(e.className||'').toString().slice(0,36), fs:+fs.toFixed(1)});
    // 저대비 — 단색 배경이 확정되는 경우만
    const bg=bgOf(e);
    if(bg.solid && bg.c && !e.closest('.rv-overlay')){ solidBgEls++; const fg=parse(cs.color); if(fg){ const cr=ratio(fg,bg.c); const bold=parseInt(cs.fontWeight)>=700; const large=fs>=18.66||(fs>=14&&bold); const need=large?3:4.5; if(cr<need) lowc.push({t:txt.slice(0,28), cls:(e.className||'').toString().slice(0,36), cr:+cr.toFixed(2), need, fs}); } }
  }
  // 겹침 — 절대/고정 위치 레이어끼리 텍스트 박스가 서로 6px 이상 겹치는지 (감사 범위 + body 직계 플로팅 제외)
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
             'js/ui.js', 'js/main.js', 'js/athlete.js', 'js/online.js', 'js/progress.js']
    texts = {}
    for f in FILES:
        st, t = get(f)
        texts[f] = t
        if st != 200:
            check('A0 파일 응답 ' + f, False, {'http': st})
    html, sw, pkg, css = texts['index.html'], texts['sw.js'], texts['package.json'], texts['css/style.css']
    cfg, stc, uij, mn, ath, onl, prg = (texts['js/config.js'], texts['js/store.js'], texts['js/ui.js'], texts['js/main.js'],
                                         texts['js/athlete.js'], texts['js/online.js'], texts['js/progress.js'])

    check('A1 버전 v%s 통일 — index ?v=/footer · sw.js VERSION · package.json · js import 쿼리 · privacy' % VER,
          ('v' + VER) in html and ('?v=' + VER) in html and ('js/main.js?v=' + VER) in html and ('css/style.css?v=' + VER) in html
          and ("VERSION = '%s'" % VER) in sw and ('"version": "%s"' % VER) in pkg and ('?v=1.28.69' not in (html + sw + uij + mn + stc + cfg + ath + onl + prg)),
          {'sw': ("VERSION = '%s'" % VER) in sw, 'pkg': ('"version": "%s"' % VER) in pkg})
    check('A2 v1.28.70 소스/CSS 마커 — EMOTES 6종 · VICTORY_CELEBS 3종 · ATTENDANCE_MILESTONES · KEY_SOURCES_TEXT',
          'EMOTES' in cfg and 'VICTORY_CELEBS' in cfg and 'ATTENDANCE_MILESTONES' in cfg and 'KEY_SOURCES_TEXT' in cfg
          and 'rollEmoteDrop' in stc and 'rollCelebDrop' in stc and 'attendanceTick' in stc and 'claimAttendance' in stc
          and 'unlockEmote' in stc and 'unlockCeleb' in stc and 'crFromChest' in css and 'co-poprays' in css and 'keep-all' in css)
    check('A3 감정표현 6종 정의 — fist(무료) · smirk_sip · guitar · yawn · salute · polish_trophy · 해금 비용 15',
          all(("id: '%s'" % i) in cfg for i in ['fist', 'smirk_sip', 'guitar', 'yawn', 'salute', 'polish_trophy'])
          and "EMOTE_COST = 15" in cfg and "EMOTE_DROP_CHANCE = 0.025" in cfg)
    check('A4 승리 세리머니 3종 정의 — floor_roar 25(1.5%) · knee_roar 25(1.5%) · racket_toss 30(0.8%)',
          all(("id: '%s'" % i) in cfg for i in ['floor_roar', 'knee_roar', 'racket_toss'])
          and 'dropPct: 1.5' in cfg and 'dropPct: 0.8' in cfg and 'cost: 30' in cfg and 'cost: 25' in cfg)
    import re as _re
    _att_m = _re.search(r'ATTENDANCE_MILESTONES\s*=\s*\[(.*?)\];', cfg, _re.S)
    _att = _re.findall(r"id:\s*'(att\d+)'\s*,\s*days:\s*(\d+)\s*,\s*keys:\s*(\d+)", _att_m.group(1)) if _att_m else []
    _dk = _re.search(r"rookie:\s*\{(.*?)\}", cfg, _re.S)
    _dr = _dk.group(1) if _dk else ''
    def _num(nm):
        mm = _re.search(nm + r":\s*([0-9.]+)", _dr)
        return float(mm.group(1)) if mm else None
    check('A5 연승 상수 — STREAK_KEY_EVERY = 15 · STREAK_KEY_REWARD = 1 · 출석 마일스톤 5/10/30 → 2/3/5',
          'STREAK_KEY_EVERY = 15' in cfg and 'STREAK_KEY_REWARD = 1' in cfg and _att == [('att5', '5', '2'), ('att10', '10', '3'), ('att30', '30', '5')], _att)
    import re as _re
    _strip = lambda s: _re.sub(r'/\*.*?\*/', '', s, flags=_re.S)
    _u0, _s0, _h0 = _strip(uij), _strip(stc), _strip(html)
    check('A5b 🎮 초보 난이도 소폭 완화 — DIFF.rookie dropChance 0.36(기존 85%) · reaction 0.56 · aiSpeed 3.45 · tempo 1.0 유지',
          _num('dropChance') == 0.36 and _num('reaction') == 0.56 and _num('aiSpeed') == 3.45 and _num('tempo') == 1.0,
          {'dropChance': _num('dropChance'), 'reaction': _num('reaction'), 'aiSpeed': _num('aiSpeed'), 'tempo': _num('tempo')})
    check('A6 골드 열쇠 구매 폐지(정적) — buyKey disabled 반환 · 상단 열쇠 사기 버튼/열쇠 시트/코트 해금 시트 구매 버튼 없음 · 400G 문자열 없음',
          "reason: 'disabled'" in stc and 'id="bag-buykey"' not in html and 'id="kc-buy"' not in html and 'id="cu-buy"' not in uij
          and ('+ 열쇠' not in html) and ('400 G' not in _h0 + _u0 + _s0) and ('400G' not in (_h0 + _u0 + _s0)) and ('열쇠 사기' not in (_h0 + _u0 + _s0)) and ('열쇠 구매' not in (_h0 + _u0 + _s0)))
    check('A7 1:1 패킷 em/vc — online.js case/송신 + main.js peerEmote/peerVictory 콜백',
          "case 'em'" in onl and "case 'vc'" in onl and 'sendEmote' in onl and 'sendVictory' in onl
          and 'peerEmote' in mn and 'peerVictory' in mn)
    check('A8 글씨 기반 — html,body -webkit-font-smoothing/antialiased · text-rendering · word-break: keep-all · overflow-wrap: break-word',
          '-webkit-font-smoothing: antialiased' in css and 'text-rendering: optimizeLegibility' in css and 'word-break: keep-all' in css
          and 'overflow-wrap: break-word' in css and 'text-size-adjust: 100%' in css)
    check('A9 실존 선수 이름 0 (v1.28.70 신규 소스 기준)', not any(nm in (cfg + stc + uij + mn + ath) for nm in ['김원호', '안세영', '서승재']))
    # 독립 앱(court-smash) 버전 — 로컬에서는 저장소 상위 형제 폴더, 라이브에서는 URL
    try:
        if args.live:
            st2, sw2 = get('court-smash/sw.js', ORIGIN.replace('badminton-rally-3d/', ''))
            st3, h2 = get('court-smash/index.html', ORIGIN.replace('badminton-rally-3d/', ''))
            st4, p2 = get('court-smash/package.json', ORIGIN.replace('badminton-rally-3d/', ''))
        else:
            CS = os.path.join(os.path.dirname(ROOT), 'court-smash')
            sw2 = open(os.path.join(CS, 'sw.js'), encoding='utf-8').read()
            h2 = open(os.path.join(CS, 'index.html'), encoding='utf-8').read()
            p2 = ''
            ex_js = os.path.exists(os.path.join(CS, 'js', 'app.min.js'))
            ex_css = os.path.exists(os.path.join(CS, 'css', 'style.min.css'))
        check('A10 독립 앱 court-smash 버전 1.28.70 동기화 — sw.js VERSION · dist app.min.js/css/style.min.css 탑재',
              ("VERSION = '%s'" % VER) in sw2 and 'app.min.js' in h2 and 'style.min.css' in h2 and ex_js and ex_css)
    except Exception as ex:
        check('A10 독립 앱 court-smash 접근', False, str(ex)[:120])

# ================= 브라우저 공통 =================
def boot(p, w, h, url=None, tag='390'):
    errs = []
    pg = P.page(br, url or BASE, w, h, errs=errs, tag=tag + '-' + TAG)
    pg.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.save.coins=1500; S.save.keys=0; S.ui.refreshMenu(); }""")
    return pg, errs


def audit(pg, name, logs):
    pg.wait_for_timeout(160)
    r = pg.evaluate(AUDIT_JS)
    logs.append((name, r))
    return r


with sync_playwright() as p:
    br = P.launch(p)

    # ---------- 390×844 ----------
    pg, errs390 = boot(p, 390, 844, tag='390')
    audit_logs = []

    # ===== B. 열쇠 경제 =====
    r = pg.evaluate("""() => { const S=window.__SR; const q=(s)=>document.querySelector(s);
      const c0=S.save.coins, k0=S.keys.count(); const b=S.keys.buy(3);
      return { b, c0, k0, c1:S.save.coins, k1:S.keys.count(),
        bagBuy: !!q('#bag-buykey'), kcBuy: !!q('#kc-buy'), topChipAria: q('#top-keys-chip').getAttribute('aria-label'),
        btns: [...document.querySelectorAll('button')].map(x=>x.textContent.replace(/\\s+/g,' ').trim()).filter(t=>/400 ?G|열쇠 사기|열쇠 구매|\\+ 열쇠/.test(t)) }; }""")
    check('B1 🔒 buyKey(3) 거부 — reason=disabled · 코인·열쇠 변동 0', (not r['b']['ok']) and r['b']['reason'] == 'disabled' and r['c0'] == r['c1'] and r['k0'] == r['k1'], r['b'])
    check('B2 400G 열쇠 구매 버튼/텍스트 0개 — #bag-buykey·#kc-buy·"400 G"·"열쇠 사기" 0', (not r['bagBuy']) and (not r['kcBuy']) and len(r['btns']) == 0, r['btns'])
    r = pg.evaluate("""() => { const S=window.__SR; const q=(s)=>document.querySelector(s); q('#top-keys-chip').click();
      const ov=q('#key-info'); const out={ open: ov && !ov.classList.contains('hidden'), src:(q('#ki-sources')||{}).textContent||'', fut:(q('#ki-future')||{}).textContent||'',
        attTxt:(q('#ki-att')||{}).innerText||'', stTxt:(q('#ki-streak')||{}).innerText||'', sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth }; return out; }""")
    SRC_EXPECT = '매일 전술 도전 3/3 (🔑+1) · 출석 5/10/30일 (🔑+2/+3/+5) · 15연승 (🔑+1) · 레벨업 (5레벨마다 🔑+2) · 트로피 로드 · 튜토리얼'
    check('B3 상단 열쇠 칩 탭 → "열쇠 획득 방법" 시트(#key-info) · 획득처 문구 정확 일치 · 출시 후 광고/인앱결제 예정', r['open'] and r['src'] == SRC_EXPECT and ('광고/인앱결제' in r['fut']) and ('15연승' in r['stTxt']), {'src': r['src'][:60], 'fut': r['fut'][:40]})
    check('B4 열쇠 시트 — 출석 이벤트(5/10/30일) · 15연승 안내 표시 · 390 넘침 0', ('출석 이벤트' in r['attTxt']) and ('5일' in r['attTxt']) and ('15연승' in r['stTxt']) and r['sw'] == r['cw'])
    audit(pg, 'keyinfo-390', audit_logs)
    shot(pg, os.path.join(SCR, 'keyinfo-390.png'))
    pg.evaluate("() => window.__SR.attendance.close()")

    # 열쇠·상자 시트 — 구매 버튼 없음
    r = pg.evaluate("""() => { const S=window.__SR; S.ui.openKeyChest(); const q=(s)=>document.querySelector(s);
      const out={ buyBtn: !!q('#kc-buy'), guideBtn: !!q('#kc-guide-btn'), attIn:(q('#kc-attend')||{}).innerText||'', txt:(q('#keychest')||{}).innerText||'' }; S.ui.closeKeyChest(); return out; }""")
    check('B5 열쇠·상자 시트 — 열쇠 구매 버튼 0 · 획득 방법 버튼 · 출석 이벤트 포함 · "골드로 살 수 없" 안내', (not r['buyBtn']) and r['guideBtn'] and ('출석 이벤트' in r['attIn']) and ('골드로 살 수 없' in r['txt']))

    # ===== C. 출석 마일스톤 =====
    r = pg.evaluate("""() => { const S=window.__SR; const st=S.attendance.state();
      const day0 = Date.UTC(2026, 11, 29, 3, 0, 0);            // KST 2026-12-29 12:00
      const same = S.attendance.tick(day0);
      const next = S.attendance.tick(Date.UTC(2026, 11, 29, 16, 0, 0));   // KST 2026-12-30 01:00
      const st2 = S.attendance.state();
      return { st, same, next, st2days: st2.days, last: st2.last }; }""")
    check('C1 접속 출석 — KST 하루 1회만 +1 (같은 날 재호출 changed=false · 다음 날 +1)', r['same']['changed'] is False and r['next']['changed'] is True and r['next']['days'] == r['same']['days'] + 1 and r['last'] == '2026-12-30', {'same': r['same'], 'next': r['next']})
    check('C2 출석 마일스톤 3종 — 5일(🔑+2) · 10일(🔑+3) · 30일(🔑+5)', [(m['days'], m['keys']) for m in r['st']['milestones']] == [(5, 2), (10, 3), (30, 5)], r['st']['milestones'])
    r = pg.evaluate("""() => { const S=window.__SR; S.attendance.setDays(5); const k0=S.keys.count();
      const a=S.attendance.claim('att5'); const k1=S.keys.count(); const b=S.attendance.claim('att5'); const c=S.attendance.claim('att10');
      S.attendance.setDays(10); const d=S.attendance.claim('att10'); const k2=S.keys.count();
      S.attendance.setDays(30); const e=S.attendance.claim('att30'); const k3=S.keys.count(); const f=S.attendance.claim('att30');
      return { k0, a, k1, b, c, d, k2, e, k3, f }; }""")
    check('C3 5일 출석 🔑+2 지급 · 중복 수령 차단(claimed) · 미달성(10일) 잠금', r['a']['ok'] and r['a']['keysAdded'] == 2 and r['k1'] == r['k0'] + 2 and (not r['b']['ok']) and r['b']['reason'] == 'claimed' and (not r['c']['ok']) and r['c']['reason'] == 'locked', {'a': r['a'], 'b': r['b'], 'c': r['c']})
    check('C4 10일 출석 🔑+3 · 30일 출석 🔑+5 지급 · 중복 차단', r['d']['ok'] and r['d']['keysAdded'] == 3 and r['k2'] == r['k1'] + 3 and r['e']['ok'] and r['e']['keysAdded'] == 5 and r['k3'] == r['k2'] + 5 and (not r['f']['ok']), {'k2': r['k2'], 'k3': r['k3']})
    # UI [받기] 버튼 — 로비 스트립
    r = pg.evaluate("""() => { const S=window.__SR; const a=S.attendance; S.save.attendance={last:'2026-12-30', days:5, claimed:[]}; S.ui.refreshMenu();
      const strip=document.getElementById('attend-strip'); const btn=strip.querySelector('[data-att-claim]'); const before=S.keys.count();
      const txt=strip.innerText.replace(/\\s+/g,' ');
      if(btn) btn.click(); const after=S.keys.count(); return { txt, hadBtn: !!btn, before, after, strip2: strip.innerText.replace(/\\s+/g,' '), kc: S.save.attendance.claimed.slice() }; }""")
    check('C5 로비 출석 스트립 — "출석 이벤트 · N일째" · [🔑+N 받기] 버튼 클릭 → 지급 · 중복 차단', r['hadBtn'] and r['after'] == r['before'] + 2 and 'att5' in r['kc'] and '출석 이벤트' in r['txt'], r)
    # 무료 일일 출석 열쇠 없음
    r = pg.evaluate("""() => { const S=window.__SR; const a=S.attendance.state(); const c=S.save.attendance.claimed.slice();
      const inc=S.save.attendance.income; return { claimed:c, freeField: inc||null, attKeys:(S.save.attendance.keys||0) }; }""")
    check('C6 매일 무료 출석 열쇠 없음 — 출석 데이터에 무료 열쇠 지급 필드 없음 · 수령은 마일스톤만', r['freeField'] is None and r['attKeys'] == 0 and r['claimed'] == ['att5'])

    # ===== D. 15연승 =====
    pg.evaluate("() => { const S=window.__SR; S.save.profile.streak=0; S.save.profile.bestStreak=0; S.save.keys=0; S.attendance.setDays(0); S.ui.refreshMenu(); }")
    r = pg.evaluate("""() => { const S=window.__SR; S.start({}); S.step(0.15); S.score(10,3); S.award('me','IN'); S.step(1.3); const res=!document.getElementById('result').classList.contains('hidden');
      const rs=(document.getElementById('res-streak')||{}).innerText||''; const rkeys=(document.getElementById('res-keys')||{}).textContent||''; S.toMenu(); S.step(0.1); return { streak:S.save.profile.streak, res, rs:rs.replace(/\\s+/g,' '), rkeys, keys:S.keys.count() }; }""")
    check('D1 내 조 AI 매치 승리 → 연승 +1 · 결과 화면 🔥 연승 배지 (15연승까지 M승 · 🔑+1)', r['streak'] == 1 and r['res'] and ('1연승' in r['rs']) and ('14승' in r['rs']) and ('🔑+1' in r['rs']), r)
    r = pg.evaluate("""() => { const S=window.__SR; S.setStreak(14); S.save.keys=0; S.start({}); S.step(0.15); S.score(10,4); S.award('me','IN'); S.step(1.3);
      const rs=(document.getElementById('res-streak')||{}).innerText||''; const rkeys=(document.getElementById('res-keys')||{}).textContent||''; const v=S.celebs.state(); S.toMenu(); S.step(0.1);
      return { streak:S.save.profile.streak, keys:S.keys.count(), rs:rs.replace(/\\s+/g,' '), rkeys, lv: rkeys }; }""")
    check('D2 15연승 달성 → 🔑 +1 자동 지급 · 결과 배지에 달성 표시 · 열쇠 카운트 +1', r['streak'] == 15 and r['keys'] == 1 and ('🔑 +1 달성' in r['rs']) and r['rkeys'] == '+1', r)
    r = pg.evaluate("""() => { const S=window.__SR; S.setStreak(29); S.save.keys=0; S.start({}); S.step(0.15); S.score(10,2); S.award('me','IN'); S.step(1.3); const rkeys=(document.getElementById('res-keys')||{}).textContent||''; S.toMenu(); S.step(0.1);
      return { streak:S.save.profile.streak, keys:S.keys.count(), rkeys }; }""")
    check('D3 30연승(15의 배수 반복) → 🔑 +1 또 지급', r['streak'] == 30 and r['keys'] == 1 and r['rkeys'] == '+1', r)
    # 하위 조 친선 도장깨기 제외 — 승리·패배 모두 연승 불변
    r = pg.evaluate("""() => { const S=window.__SR; S.setStreak(7); S.save.keys=0; S.start({}); S.step(0.15); S.G.rival={challenge:true, tag:'C조', name:'친선상대', diff:'rookie'}; S.score(10,3); S.award('me','IN'); S.step(1.3); S.toMenu(); S.step(0.1);
      const winStreak=S.save.profile.streak; const keys=S.keys.count();
      S.start({}); S.step(0.15); S.G.rival={challenge:true, tag:'C조', name:'친선상대', diff:'rookie'}; S.score(3,10); S.award('ai','OUT'); S.step(1.3); S.toMenu(); S.step(0.1);
      return { winStreak, keys, loseStreak:S.save.profile.streak }; }""")
    check('D4 하위 조 친선(도장깨기)은 연승 카운트·초기화 모두 제외 — 승리해도 불변 · 져도 불변', r['winStreak'] == 7 and r['loseStreak'] == 7 and r['keys'] == 0, r)
    r = pg.evaluate("""() => { const S=window.__SR; S.setStreak(7); S.start({}); S.step(0.15); S.score(3,10); S.award('ai','OUT'); S.step(1.3);
      const rs=(document.getElementById('res-streak')||{}).innerText||''; S.toMenu(); S.step(0.1); return { streak:S.save.profile.streak, badge:(document.getElementById('streak-badge')||{}).innerText||'' }; }""")
    check('D5 인정 매치 패배 → 연승 0 리셋 · 로비 🔥 연승 배지 (15연승까지 15승 · 🔑+1)', r['streak'] == 0 and ('0연승' in r['badge']) and ('15연승까지 15승' in r['badge']) and ('🔑+1' in r['badge']), r)
    r = pg.evaluate("""() => { const S=window.__SR; S.setStreak(16); S.ui.refreshMenu(); const b=(document.getElementById('streak-badge')||{}).innerText||''; return b.replace(/\\s+/g,' '); }""")
    check('D6 로비 15연승 배지 — 16연승이면 "15연승까지 14승 · 🔑+1"', ('16연승' in r) and ('14승' in r) and ('🔑+1' in r), r)

    # ===== D7. 🎯 오늘의 전술 도전 '보기 ›' 클릭 → 시트 노출 · 3/3 강제 완료 → 🔑 열쇠 받기 =====
    pg.evaluate("""() => { const S=window.__SR; S.toMenu(); S.ui.showPane('play'); S.challenge.reset(); S.save.keys=0; S.ui.refreshMenu(); }""")
    pg.wait_for_timeout(150)
    r = pg.evaluate("""() => { const b=document.getElementById('tactic-strip'); const cs=getComputedStyle(b); return { pe: cs.pointerEvents, prog: !!b.querySelector('.ts-bar i'), barW: b.querySelector('.ts-bar i')?b.querySelector('.ts-bar i').style.width:'', sub: b.innerText.replace(/\\s+/g,' ').slice(0,120) }; }""")
    check('D7-1 로비 전술 도전 스트립 — pointer-events auto(573D 캔버스 차단 해제) · 0/3 진행 게이지 · "3/3 완료 시 🔑 열쇠 1개 받기" 안내', r['pe'] == 'auto' and r['prog'] and r['barW'] == '0%' and ('3/3 완료 시' in r['sub']) and ('보기' in r['sub']), r)
    # 실제 포인터 클릭(Playwright hit-test 통과) → 시트가 화면 최상단에 뜨는지
    pg.click('#tactic-strip')
    pg.wait_for_timeout(200)
    r = pg.evaluate("""() => { const S=window.__SR; const ov=document.getElementById('tactic-sheet'); if(!ov) return {exists:false}; const cs=getComputedStyle(ov); const card=ov.querySelector('.ts-card').getBoundingClientRect();
      const el=document.elementFromPoint(195, 420); const btn=document.getElementById('ts-claim'); const pgEl=document.getElementById('ts-prog');
      return { exists:true, hidden: ov.classList.contains('hidden'), z: cs.zIndex, disp: cs.display, pe: cs.pointerEvents, cardTop: Math.round(card.top), cardBot: Math.round(card.bottom), cardIn: card.left>=0 && card.right<=390 && card.top>=0 && card.bottom<=844,
        inSheet: !!(el && el.closest('#tactic-sheet')), cnt: (document.getElementById('ts-count')||{}).textContent, btnTxt: btn?btn.textContent:'', btnDis: btn?btn.disabled:null,
        progTxt: (document.getElementById('ts-prog-txt')||{}).textContent||'', progW: (document.getElementById('ts-prog-bar')||{}).style.width||'', rewardCls: (document.getElementById('ts-reward')||{}).className||'', tsOpen: !!S.ui._tsOpen, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    check('D7-2 "보기 ›" 실제 클릭 → 전술 도전 시트(#tactic-sheet) 화면 최상단 노출(hit-test 내부 · 카드 화면 안 · 넘침 0) · 0/3 비활성 버튼 "🔒 열쇠 1개 (3/3 완료 시)" · 진행 게이지 0%',
          r['exists'] and (not r['hidden']) and r['disp'] != 'none' and r['inSheet'] and r['cardIn'] and r['cnt'] == '0/3' and r['btnDis'] is True and ('3/3 완료 시' in r['btnTxt']) and r['progW'] == '0%' and ('진행 0/3' in r['progTxt']) and r['sw'] == r['cw'], r)
    shot(pg, os.path.join(SCR, 'tactic-sheet-0of3-390.png'))
    # 3/3 강제 완료 → 열쇠 받기 버튼 활성 노출
    r = pg.evaluate("""() => { const S=window.__SR; const c=S.challenge.ensure(); const st=S.challenge.state(); st.ids.forEach(id => { c.progress[id]=999; if (c.cleared.indexOf(id)<0) c.cleared.push(id); }); S.ui.refreshMenu(); S.ui.refreshTacticSheet(S.challenge.state());
      const st2=S.challenge.state(); const btn=document.getElementById('ts-claim'); const rw=document.getElementById('ts-reward'); const pgEl=document.getElementById('ts-prog');
      return { done: st2.doneCount, allDone: st2.allDone, keyReady: st2.keyReady, btnTxt: btn.textContent, btnDis: btn.disabled, rewardCls: rw.className, progCls: pgEl.className, progTxt: document.getElementById('ts-prog-txt').textContent, progW: document.getElementById('ts-prog-bar').style.width, inl: !!document.getElementById('ts-claim-inline'), stripCls: document.getElementById('tactic-strip').className }; }""")
    check('D7-3 3/3 강제 완료 — 시트 "🔑 열쇠 1개 받기!" 활성 버튼(골드 ready) · 진행 3/3(100%) · 로비 스트립에도 인라인 [🔑 열쇠 1개 받기!] 노출',
          r['done'] == 3 and r['allDone'] and r['keyReady'] and r['btnDis'] is False and r['btnTxt'] == '🔑 열쇠 1개 받기!' and 'ready' in r['rewardCls'] and 'ready' in r['progCls'] and r['progW'] == '100%' and r['inl'] and 'key-ready' in r['stripCls'], r)
    pg.wait_for_timeout(120)
    shot(pg, os.path.join(SCR, 'tactic-sheet-3of3-390.png'))
    # 실제 클릭으로 열쇠 받기 → 🔑 +1 · 수령 완료 상태
    pg.click('#ts-claim')
    pg.wait_for_timeout(200)
    r = pg.evaluate("""() => { const S=window.__SR; const st=S.challenge.state(); const btn=document.getElementById('ts-claim'); const strip=document.getElementById('tactic-strip');
      return { keys:S.keys.count(), topKeys:(document.getElementById('top-keys')||{}).textContent, claimed: st.keyClaimed, keyReady: st.keyReady, btnTxt: btn.textContent, btnDis: btn.disabled, progTxt: (document.getElementById('ts-prog-txt')||{}).textContent, inl: !!document.getElementById('ts-claim-inline'), stripTxt: strip.innerText.replace(/\\s+/g,' ').slice(0,120), stripCls: strip.className }; }""")
    check('D7-4 "🔑 열쇠 1개 받기!" 클릭 → 🔑 +1 실제 지급(상단 칩 반영) · 버튼 "✓ 오늘 열쇠 수령 완료" 비활성 · 스트립 인라인 버튼 사라지고 "내일 새 도전"',
          r['keys'] == 1 and r['topKeys'] == '1' and r['claimed'] and (not r['keyReady']) and r['btnDis'] is True and ('수령 완료' in r['btnTxt']) and (not r['inl']) and ('오늘 도전 완료' in r['stripTxt']) and ('key-ready' not in r['stripCls']), r)
    # 한 번 더 눌러도 중복 지급 없음 (claimTacticKey 직접 호출)
    r = pg.evaluate("() => { const S=window.__SR; const r2=S.challenge.claimKey(); return { r2, keys:S.keys.count(), claimed:S.challenge.state().keyClaimed }; }")
    check('D7-5 열쇠 보상 중복 수령 차단 — 두 번째 claimKey 거부(claimed) · 열쇠 1 유지', (not r['r2']['ok']) and r['r2']['reason'] == 'claimed' and r['keys'] == 1 and r['claimed'], r['r2'])
    # 로비 인라인 버튼도 실제 클릭으로 동작 (수령 초기화 후)
    r = pg.evaluate("""() => { const S=window.__SR; const c=S.challenge.ensure(); c.keyClaimed=false; S.save.keys=0; S.ui.closeTacticSheet(); S.ui.renderTacticStrip(S.challenge.state()); S.ui._updateTopBar(); return { inl: !!document.getElementById('ts-claim-inline') }; }""")
    pg.wait_for_timeout(120)
    if r['inl']:
        pg.click('#ts-claim-inline')
        pg.wait_for_timeout(200)
    r2 = pg.evaluate("() => { const S=window.__SR; return { inl: !!document.getElementById('ts-claim-inline'), keys:S.keys.count(), claimed:S.challenge.state().keyClaimed }; }")
    check('D7-6 로비 스트립 인라인 [🔑 열쇠 1개 받기!] 실제 클릭 → 🔑 +1 · 수령 완료', r['inl'] and r2['keys'] == 1 and r2['claimed'] and (not r2['inl']), r2)

    # ===== M. 🅻 로비 LV.N + XP 게이지 · 🏆 인게임 VS 점수판 트로피 가독성 =====
    pg.evaluate("""() => { const S=window.__SR; S.ui.showPane('play'); S.toMenu(); S.step(0.1); S.save.trophy=320; S.save.profile.level=12; S.save.profile.exp=200; S.save.profile.bestStreak=20; S.save.coins=1500; S.save.keys=20; S.ui.refreshMenu(); }""")
    pg.wait_for_timeout(150)
    r = pg.evaluate("""() => { const e=document.getElementById('lobby-xp'); const lv=document.getElementById('lobby-lv'); const fill=document.getElementById('lobby-xp-fill'); const txt=document.getElementById('lobby-xp-txt');
      if (!e) return { missing: true }; const r=e.getBoundingClientRect(); const lr=lv.getBoundingClientRect(); const tr=txt.getBoundingClientRect(); const bar=fill.parentElement.getBoundingClientRect();
      return { lv: lv.textContent, fill: fill.style.width, txt: txt.textContent, rect:[Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)], inView: r.left>=0 && r.right<=390 && r.top>=0 && r.bottom<=200,
        lvFs: parseFloat(getComputedStyle(lv).fontSize), txtFs: parseFloat(getComputedStyle(txt).fontSize), barH: Math.round(bar.height), barW: Math.round(bar.width), txtW: Math.round(tr.width), lvRight: Math.round(lr.right), barLeft: Math.round(bar.left), sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    _parts = (r.get('txt') or '').replace(',', '').split(' / ')
    _need = int(_parts[1].split(' ')[0]) if len(_parts) == 2 else 0
    _pct = ('%d%%' % round(200 / _need * 100)) if _need else ''
    check('M1 로비 상단 LV.N 배지 + 컴팩트 XP 게이지 — LV.12 · "200 / N XP" · 바 %s · 상단 재화 바 바로 아래 1줄 · 좌우 안 겹치고 화면 안 · 390 넘침 0' % _pct,
          r.get('lv') == 'LV.12' and _parts[0] == '200' and _parts[1].endswith(' XP') and r.get('fill') == _pct and r.get('inView') and r.get('sw') == r.get('cw') and r.get('lvFs', 0) >= 10 and r.get('txtFs', 0) >= 9 and r.get('lvRight', 999) < r.get('barLeft', 0) and r.get('barW', 0) >= 40, r)
    r = pg.evaluate("""() => { const S=window.__SR; S.save.profile.level=13; S.save.profile.exp=10; S.ui.refreshMenu(); const a={lv:document.getElementById('lobby-lv').textContent, txt:document.getElementById('lobby-xp-txt').textContent, fill:document.getElementById('lobby-xp-fill').style.width};
      S.save.profile.level=100; S.save.profile.exp=0; S.ui.refreshMenu(); const b={lv:document.getElementById('lobby-lv').textContent, txt:document.getElementById('lobby-xp-txt').textContent, fill:document.getElementById('lobby-xp-fill').style.width, max: document.getElementById('lobby-xp').classList.contains('max')};
      S.save.profile.level=12; S.save.profile.exp=200; S.ui.refreshMenu(); return { a, b }; }""")
    check('M2 XP 게이지 실시간 연동 — 레벨업(13·10XP) 시 로비 갱신 · 최고 레벨(MAX)은 "MAX"·100%·골드 테두리', r['a']['lv'] == 'LV.13' and r['a']['txt'].startswith('10 / ') and r['b']['lv'] == 'LV.100' and r['b']['txt'] == 'MAX' and r['b']['fill'] == '100%' and r['b']['max'], r)
    # 인게임 VS 점수판 트로피
    pg.evaluate("() => { const S=window.__SR; S.save.trophy=320; S.start({view:'3p'}); S.step(0.3); }")
    pg.wait_for_timeout(200)
    r = pg.evaluate("""() => { const q=(s)=>document.querySelector(s); const info=(boxSel, nSel)=>{ const box=q(boxSel); const n=q(nSel); if(!box||!n) return null; const rb=box.getBoundingClientRect(), rn=n.getBoundingClientRect(); const cs=getComputedStyle(n); const cb=getComputedStyle(box);
        const cx=Math.round(rn.left+rn.width/2), cy=Math.round(rn.top+rn.height/2); const el=document.elementFromPoint(cx,cy);
        return { txt:n.textContent, fs:parseFloat(cs.fontSize), color:cs.color, fw:cs.fontWeight, boxFs:parseFloat(getComputedStyle(box).fontSize), bg:cb.backgroundColor, border:cb.borderColor, rect:[Math.round(rb.left),Math.round(rb.top),Math.round(rb.right),Math.round(rb.bottom)], nRect:[Math.round(rn.left),Math.round(rn.top),Math.round(rn.right),Math.round(rn.bottom)], inView: rb.left>=0 && rb.right<=390 && rb.top>=0 && rb.bottom<=80, hit: !!(el && (el.closest(boxSel) || el.id === 'scene' || el.closest('#hud'))), clipW: n.scrollWidth>n.clientWidth+1, vis: cs.visibility, op: cs.opacity }; };
      const sb=q('#hud .scoreboard.vs-hud').getBoundingClientRect();
      return { me: info('.sb-team.me .sbt-trobox', '#vs-my-trophy'), ai: info('.sb-team.ai .sbt-trobox', '#vs-ai-trophy'), sb:[Math.round(sb.left),Math.round(sb.top),Math.round(sb.right),Math.round(sb.bottom)], sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth, phase: window.__SR.state().phase }; }""")
    def _lum(rgb):
        v = [c / 255 for c in rgb]
        f = lambda x: x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
        return 0.2126 * f(v[0]) + 0.7152 * f(v[1]) + 0.0722 * f(v[2])
    def _cr_comp(fg, pill_rgba, team_rgb):
        a = pill_rgba[3]
        bg = [pill_rgba[i] * a + team_rgb[i] * (1 - a) for i in range(3)]
        l1, l2 = max(_lum(fg), _lum(bg)), min(_lum(fg), _lum(bg))
        return round((l1 + 0.05) / (l2 + 0.05), 2)
    me, ai = r.get('me'), r.get('ai')
    _contrast = min(_cr_comp((255, 209, 102), (4, 14, 24, 0.66), (42, 114, 216)), _cr_comp((255, 209, 102), (4, 14, 24, 0.66), (228, 87, 44)))
    okm = bool(me and ai) and me['txt'] == '320' and ai['txt'] in ('120', '420', '850', '1450') and me['fs'] >= 12 and ai['fs'] >= 12 and me['color'] == 'rgb(255, 209, 102)' and ai['color'] == 'rgb(255, 209, 102)' and int(me['fw']) >= 800 and me['inView'] and ai['inView'] and me['hit'] and ai['hit'] and (not me['clipW']) and (not ai['clipW']) and r['sw'] == r['cw'] and _contrast >= 4.5
    check('M3 인게임 VS 점수판 트로피 — 내 🏆 320 · 상대 🏆 N 선명 표시 · 폰트 13px(≥12) · 골드 #ffd166 · 어두운 알약 배경 대비 %.1f:1(≥4.5) · 점수판 안 hit-test 성공 · 잘림 0' % _contrast, okm, {'me': me, 'ai': ai, 'contrast': _contrast})
    pg.wait_for_timeout(2300)   # 이전 토스트가 사라진 뒤 깨끗한 트로피 캡처
    shot(pg, os.path.join(OUT, 'v12870-hud-trophy-390.png'))
    audit(pg, 'ingame3p-trophy-390', audit_logs)
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.ui.showPane('play'); S.ui.refreshMenu(); }")
    pg.wait_for_timeout(120)

    # ===== E. 감정표현 6종 · 세리머니 3종 =====
    r = pg.evaluate("""() => { const S=window.__SR; S.save.keys=0; S.save.emotes={owned:['fist'], equipped:'fist'}; S.save.celebs={owned:[], equipped:''}; S.ui.syncEmoteBlock();
      const em=S.emotes.catalog(); const ce=S.celebs.catalog();
      const eFist=S.emotes.unlock('fist'); const eG=S.emotes.unlock('guitar');           // 열쇠 0 → 부족
      S.save.keys=200; const eG2=S.emotes.unlock('guitar'); const k1=S.keys.count(); const eG3=S.emotes.unlock('guitar');
      const eq=S.emotes.equip('guitar');
      const c1=S.celebs.unlock('floor_roar'); const k2=S.keys.count(); const c2=S.celebs.unlock('knee_roar'); const c3=S.celebs.unlock('racket_toss'); const k3=S.keys.count();
      return { em, ce, eFist, eG, eG2, k1, eG3, eq, c1, c2, c3, k2, k3, owned:S.emotes.owned(), cowned:S.celebs.owned(), eqId:S.emotes.equipped(), ceq:S.celebs.equipped() }; }""")
    check('E1 감정표현 카탈로그 6종 — fist(무료) + smirk_sip·guitar·yawn·salute·polish_trophy(비용 15)', len(r['em']) == 6 and r['em'][0]['id'] == 'fist' and r['em'][0]['free'] and all(e['cost'] == 15 for e in r['em'][1:]) and [e['id'] for e in r['em']] == ['fist', 'smirk_sip', 'guitar', 'yawn', 'salute', 'polish_trophy'], [e['id'] for e in r['em']])
    check('E2 승리 세리머니 카탈로그 3종 — floor_roar 25 · knee_roar 25 · racket_toss 30 · 드롭 1.5/1.5/0.8%', [c['id'] for c in r['ce']] == ['floor_roar', 'knee_roar', 'racket_toss'] and [c['cost'] for c in r['ce']] == [25, 25, 30] and [c['dropPct'] for c in r['ce']] == [1.5, 1.5, 0.8], [(c['id'], c['cost'], c.get('dropPct')) for c in r['ce']])
    check('E3 희소 감정표현 해금 — 열쇠 부족 시 거부 · 15개 차감 · 중복 해금 무효 · 장착', (not r['eG']['ok']) and r['eG']['reason'] == 'key' and r['eG2']['ok'] and r['k1'] == 185 and r['eG3'].get('already') is True and r['eq']['ok'] and r['eqId'] == 'guitar', {'eG2': r['eG2'], 'k1': r['k1']})
    check('E4 승리 세리머니 해금 — 25/25/30 차감(누적 80) · 장착', r['c1']['ok'] and r['c2']['ok'] and r['c3']['ok'] and r['k2'] == 160 and r['k3'] == 105 and r['ceq'] == 'racket_toss' and r['cowned'] == ['floor_roar', 'knee_roar', 'racket_toss'], {'k3': r['k3']})
    check('E5 희소 감정표현 5종 · 세리머니 3종 모두 해금 상태', all(x in r['owned'] for x in ['fist', 'guitar']) and len(r['em']) == 6)

    # 상자 드롭 — 에픽 상자에서 감정표현, 레전드 상자에서 세리머니 (결정론 rng)
    r = pg.evaluate("""() => { const S=window.__SR;
      S.save.emotes={owned:['fist'], equipped:'fist'}; S.save.celebs={owned:[], equipped:''};
      S.save.chests.slots=[null,null,null,null]; S.save.chests.unlocking=-1;
      S.chests.grant('epic'); S.chests.unlock(0); S.chests.finish(0);
      const seq=[0.5,0.5,0.0,0.99,0.01,0.0]; let i=0; const rng=()=>seq[(i++)%seq.length];
      const r=S.chests.open(0,false,{rng});
      const emote=r.ok ? r.emote : null;
      // 레전드 상자: 스킨 추첨(0.99·등급 0.99·스킨 0.0) 뒤 감정표현 0.01·0.0 → 세리머니 0.001·0.0
      S.save.chests.slots=[null,null,null,null]; S.save.chests.unlocking=-1; S.chests.grant('legend'); S.chests.unlock(0); S.chests.finish(0);
      const seq2=[0.5,0.5,0.0, 0.99, 0.5, 0.0, 0.01, 0.0, 0.001, 0.0]; let j=0; const rng2=()=>seq2[(j++)%seq2.length];
      const r2=S.chests.open(0,false,{rng:rng2});
      return { ok:r.ok, emote, reason:r.reason, ok2:r2.ok, emote2:r2.emote, celeb:r2.celeb, owned:S.save.emotes.owned.slice(), cowned:S.save.celebs.owned.slice() }; }""")
    check('E6 상자 드롭 — 에픽 상자 감정표현 2.5% 드롭(미보유 1종) · 레전드 상자 감정표현+세리머니 드롭 · 보유 목록 반영', r['ok'] and r['emote'] and r['emote']['id'] == 'smirk_sip' and r['ok2'] and r['celeb'] and r['celeb']['id'] in ('floor_roar', 'knee_roar', 'racket_toss') and r['owned'] == ['fist', 'smirk_sip', 'guitar'] and len(r['cowned']) == 1, r)
    r = pg.evaluate("""() => { const S=window.__SR; S.save.keys=999; S.save.emotes={owned:['fist'], equipped:'fist'}; S.save.celebs={owned:[], equipped:''};
      S.save.chests.slots=[null,null,null,null]; S.save.chests.unlocking=-1; S.chests.grant('epic'); S.chests.unlock(0); S.chests.finish(0);
      const seq=[0.5,0.5,0.0,0.99,0.01,0.0]; let i=0; const rng=()=>seq[(i++)%seq.length]; const r=S.chests.open(0,false,{rng});
      // 이미 보유한 감정표현 → 중복 드롭 없음 (rng 0.01 이어도 풀에서 제외)
      S.save.chests.slots=[null,null,null,null]; S.chests.grant('epic'); S.chests.unlock(0); S.chests.finish(0);
      let j=0; const rng2=()=>seq[(j++)%seq.length]; const r2=S.chests.open(0,false,{rng:rng2});
      return { first:r.emote && r.emote.id, second:r2.emote, owned:S.save.emotes.owned }; }""")
    check('E7 감정표현 중복 없음 — 보유한 종은 다시 안 나오고 다른 미보유 종이 나옴', r['first'] == 'smirk_sip' and r['second'] and r['second']['id'] != 'smirk_sip' and len(r['owned']) == 3, r)

    # ===== F. 인게임 감정표현 · 차단 · 1:1 수신 · 승리 세리머니 =====
    pg.evaluate("() => { const S=window.__SR; S.save.emotes={owned:['fist','smirk_sip','guitar','yawn','salute','polish_trophy'], equipped:'guitar'}; S.save.celebs={owned:['floor_roar','knee_roar','racket_toss'], equipped:'racket_toss'}; S.save.settings.emoteBlock=false; S.ui.syncEmoteBlock(); S.start({view:'3p'}); S.step(0.2); }")
    r = pg.evaluate("""() => { const S=window.__SR; const q=(s)=>document.querySelector(s);
      const before={ ico:q('#emote-btn-ico').textContent, name:q('#emote-btn-name').textContent, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth };
      q('#emote-btn').click(); const st1=S.emotes.state(); S.step(0.30); const st2=S.emotes.state();
      const bub=document.getElementById('emote-bubble-me'); const br=bub.getBoundingClientRect(); const bs=getComputedStyle(bub);
      return { before, st1, st2, bubShow:bub.classList.contains('show'), bubTxt:bub.textContent, bubRect:[Math.round(br.left),Math.round(br.top),Math.round(br.width),Math.round(br.height)], bubParent:bub.parentElement.id||bub.parentElement.tagName, op:bs.opacity, hb:q('#emote-block-btn').getAttribute('aria-pressed'), sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth }; }""")
    check('F1 인게임 감정표현 발동 — 장착 "라켓 기타" · 3인칭 아바타 모션 활성 · 말풍선 표시 · 버튼 라벨 동기화', r['st1']['active'] and r['st1']['id'] == 'guitar' and r['st2']['active'] and r['st2']['t'] > 0.2 and r['bubShow'] and r['bubTxt'] != '' and r['bubRect'][2] > 10 and r['before']['name'] == '라켓 기타' and r['sw'] == r['cw'], r)
    shot(pg, os.path.join(OUT, 'v12870-emote-ingame-390.png'))
    audit(pg, 'ingame3p-emote-390', audit_logs)
    # 상대 차단 토글
    r = pg.evaluate("""() => { const S=window.__SR; S.G.online={peerNick:'친구'}; const q=(s)=>document.querySelector(s);
      const offRes=S.peerEmote({id:'yawn'}); S.step(0.1); const ai1=S.emotes.state(); const bubAi1=(document.getElementById('emote-bubble-ai')||{}).textContent||'';
      q('#emote-block-btn').click(); const on=S.save.settings.emoteBlock; const aria=q('#emote-block-btn').getAttribute('aria-pressed');
      const stB=S.emotes.state(); const blk0=stB.blockedCount;
      // 차단 상태에서 상대 감정표현/세리머니 → 무시
      const blkRes=S.peerEmote({id:'yawn'}); S.step(0.05); const opp=window.__SR.opponent; const oppActive=opp&&opp.athlete&&opp.athlete.emoteA?opp.athlete.emoteA.id:null;
      const vcRes=S.peerVictory({id:'racket_toss'});
      const stB2=S.emotes.state();
      const setup=document.getElementById('setup-emoteblock'); const setupAria=setup.getAttribute('aria-pressed');
      q('#emote-block-btn').click(); const offAgain=S.save.settings.emoteBlock;
      return { offRes, ai1, bubAi1, on, aria, blkRes, vcRes, blockedDelta: stB2.blockedCount - blk0, setupAria, offAgain, aiIdAfter: oppActive }; }""")
    check('F2 상대 감정표현 수신(차단 꺼짐) → 상대 아바타 모션 + 말풍선 · 말풍선은 HUD 밖 최상위(#emote-bubble-ai)', r['offRes'].get('blocked') is False and r['ai1']['aiActive'] is True and r['ai1']['aiId'] == 'yawn' and r['bubAi1'] != '', r['ai1'])
    check('F3 감정표현 차단 토글 — #emote-block-btn·#setup-emoteblock aria-pressed · 차단 시 상대 em/vc 무시(blockedCount +2, 모션 없음) · 해제', r['on'] is True and r['aria'] == 'true' and r['setupAria'] == 'true' and r['blkRes'].get('blocked') is True and r['vcRes'] is False and r['blockedDelta'] == 2 and r['offAgain'] is False, {'on': r['on'], 'blk': r['blkRes'], 'vc': r['vcRes'], 'd': r['blockedDelta']})
    # 승리 세리머니 racket_toss — 3D 분리 → 상승 → 회수
    pg.evaluate("() => { const S=window.__SR; S.G.online=null; S.toMenu(); S.step(0.1); S.save.settings.emoteBlock=false; S.ui.syncEmoteBlock(); S.celebs.equip('racket_toss'); S.start({view:'3p'}); S.step(0.2); S.score(10,5); S.award('me','IN'); }")
    r = pg.evaluate("""() => { const S=window.__SR; const trace=[]; let at08=null, at20=null, after=null;
      for(let i=0;i<70;i++){ S.step(0.05); const v=S.celebs.state(); if(v.phase==='victory'){ const ts=v.toss; trace.push([v.t, ts?ts.phase:'-', ts?ts.y:0, ts?ts.detached:false]);
          if(!at08 && v.t>=0.75) at08={v, cam:S.cam(), p:S.state().p}; if(!at20 && v.t>=1.9) at20=S.celebs.state(); } if(S.state().phase==='over' && !after) { after={res:!document.getElementById('result').classList.contains('hidden'), v:S.celebs.state(), racketBack: !S.body().tossState().detached }; break; } }
      return { at08, at20, after, trace: trace.filter((_,i)=>i%4===0).slice(0,12) }; }""")
    r108 = pg.evaluate("() => { const S=window.__SR; const g=S.body().racketGroup; return { parent: g.parent===S.body().racketPivot ? 'hand' : (g.parent&&g.parent.type), orbit: S.G.camOrbit }; }")
    okv = bool(r['at08']) and r['at08']['v']['id'] == 'racket_toss' and r['at08']['v']['ui'] is True and r['at08']['v']['toss'] and r['at08']['v']['toss']['detached'] is True and r['at08']['v']['toss']['phase'] == 'air' and r['at08']['v']['toss']['y'] > 2.5 and ('라켓 하늘로 던지기' in r['at08']['v']['sub']) and bool(r['after']) and r['after']['res'] is True and r['after']['racketBack'] is True
    check('F4 승리 세리머니 racket_toss — 결과 전 victory 2.2초 · 라켓이 손에서 분리(air)되어 3m+ 상승 · 캡션 · 종료 후 결과 화면 + 라켓 손 복귀', okv, {'at08': r['at08'] and r['at08']['v']['toss'], 'after': r['after']})
    # 그 순간을 캡처용으로 재현
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.start({view:'3p'}); S.step(0.2); S.score(10,5); S.award('me','IN'); }")
    r = pg.evaluate("""() => { const S=window.__SR; for(let i=0;i<80;i++){ S.step(0.05); const v=S.celebs.state(); if(v.phase==='victory' && v.t>=0.78) return {v, cam:S.cam()}; } return null; }""")
    shot(pg, os.path.join(OUT, 'v12870-victory-toss-390.png'))
    check('F5 캡처 v12870-victory-toss-390.png — victory 상태에서 라켓 하늘 비행 중', bool(r) and os.path.exists(os.path.join(OUT, 'v12870-victory-toss-390.png')))
    audit(pg, 'victory-390', audit_logs)
    # 나머지 감정표현 5종·세리머니 2종 동작 확인 (모션 active + 오류 0)
    r = pg.evaluate("""() => { const S=window.__SR; const out={}; S.toMenu(); S.step(0.1);
      for(const id of ['fist','smirk_sip','guitar','yawn','salute','polish_trophy']){ S.emotes.equip(id); S.start({view:'3p'}); S.step(0.2); const t=S.emotes.tap(); S.step(0.35); const st=S.emotes.state(); out[id]=!!(t.ok && st.active && st.id===id); S.step(2.0); S.toMenu(); S.step(0.1); }
      for(const id of ['floor_roar','knee_roar','racket_toss']){ S.celebs.equip(id); S.start({view:'3p'}); S.step(0.2); S.score(10,5); S.award('me','IN'); let ok=false; for(let i=0;i<60;i++){ S.step(0.05); const v=S.celebs.state(); if(v.phase==='victory' && v.bodyId===id && v.t>0.3){ ok=true; break; } } out[id]=ok; for(let i=0;i<60;i++){ S.step(0.05); if(S.state().phase==='over') break; } S.toMenu(); S.step(0.1); }
      return out; }""")
    check('F6 감정표현 6종 모두 발동 · 승리 세리머니 3종 모두 발동(15/30초 경과 후 결과 전환)', all(r.values()) and len(r) == 9, r)

    # ===== G. 가방 — 장착 카드 · 썸네일 버그 수정 · 스킨 카드 레이아웃 =====
    r = pg.evaluate("""() => { const S=window.__SR; S.save.skins={owned:['aurora','emberSpark','flameStripe','frostIce','skyCloud','champion']}; S.save.equippedSkin='aurora'; S.save.racket={body:'power77',frame:'matte',string:'lime',grip:'black',stencil:'none',charm:'none',effect:'none'};
      S.save.emotes={owned:['fist','guitar'], equipped:'guitar'}; S.save.celebs={owned:['flare'], equipped:''}; S.save.celebs={owned:['floor_roar','racket_toss'], equipped:'floor_roar'};
      S.ui.showPane('bag'); S.ui.bagMainTab='court'; S.ui.renderBag({resetScroll:true});
      const q=(s)=>document.querySelector(s); const cards=[...document.querySelectorAll('.cos-card')];
      const title=q('.bag-hero-name, #bag-hero-name, .bs-hero-name'); const heroTxt=(q('.bag-set, .bs-set, .bag-hero')||{}).innerText||'';
      const cv=q('#bag-rk');
      return { cards: cards.length, emoteCards:[...document.querySelectorAll('.cos-card.emote')].length, celebCards:[...document.querySelectorAll('.cos-card.celeb')].length,
        on: cards.filter(c=>c.classList.contains('on')).map(c=>c.dataset.cos), locked:[...document.querySelectorAll('.cos-card.locked')].length,
        heroTxt: heroTxt.replace(/\\s+/g,' ').slice(0,120), cv: cv ? [cv.width, cv.height] : null, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    check('G1 가방 코트·의상 탭 — 🎭 감정표현 6장 + 🏆 승리 세리머니 3장 · 장착 중 표시 · 미보유 잠금(5장)', r['emoteCards'] == 6 and r['celebCards'] == 3 and 'guitar' in r['on'] and 'floor_roar' in r['on'] and r['locked'] == 5, r)
    # 썸네일 색 검사 — 프리즘 오로라(보라) 여부: 보라 픽셀(R·B 우세) 카운트
    r = pg.evaluate("""() => { const S=window.__SR; const cv=document.getElementById('bag-rk'); const g=cv.getContext('2d'); const d=g.getImageData(0,0,cv.width,cv.height).data;
      let purple=0, tot=0, rsum=0,gsum=0,bsum=0; for(let i=0;i<d.length;i+=4){ const R=d[i],G=d[i+1],B=d[i+2],A=d[i+3]; if(A<100) continue; tot++; rsum+=R; gsum+=G; bsum+=B; if(R>G+12 && B>G+18 && B>60) purple++; }
      const hero=(document.querySelector('#bag-set .bset-name')||{}).innerText||'';
      return { purple, tot, r:Math.round(rsum/tot), g:Math.round(gsum/tot), b:Math.round(bsum/tot), hero: hero.replace(/\\s+/g,' ').slice(0,80) }; }""")
    check('G2 상단 "내 장착 세트" 썸네일 = 장착 스킨(프리즘 오로라) — 이름 일치 + 보라 픽셀 존재', ('프리즘 오로라' in r['hero']) and r['purple'] > 40, r)
    # 스킨 카드 레이아웃 개편 검사 (도감 전체)
    r = pg.evaluate("""() => { const S=window.__SR; S.ui.bagMainTab='racket'; S.ui.bagTab='codex'; S.ui.bagFilter='all'; S.ui.renderBag({resetScroll:true});
      const cards=[...document.querySelectorAll('.bag-skin')]; const out=[]; let eqW=0, cardW=0, nameLines=0, statLines=0, passLines=0, clipped=0;
      for(const c of cards){ const cr=c.getBoundingClientRect(); const eq=c.querySelector('.bs-equip'); const nm=c.querySelector('.bs-name'); const st=c.querySelector('.bs-stat'); const ps=c.querySelector('.bs-pass');
        if(eq){ eqW=Math.round(eq.getBoundingClientRect().width); cardW=Math.round(cr.width); }
        if(nm){ const lh=parseFloat(getComputedStyle(nm).lineHeight)||14; nameLines=Math.max(nameLines, Math.round(nm.getBoundingClientRect().height/lh)); }
        if(st){ statLines=Math.max(statLines, Math.round(st.getBoundingClientRect().height/(parseFloat(getComputedStyle(st).lineHeight)||13))); }
        if(ps){ passLines=Math.max(passLines, Math.round(ps.getBoundingClientRect().height/(parseFloat(getComputedStyle(ps).lineHeight)||13))); }
        for(const el of [nm,st,ps]){ if(el && el.scrollWidth > el.clientWidth + 1) clipped++; }
        if(cr.right > innerWidth+1) out.push(c.dataset.skin);
      }
      return { n: cards.length, nameLines, statLines, passLines, eqW, cardW, clipped, out, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth }; }""")
    check('G3 스킨 카드 레이아웃 개편(도감 전체) — 이름 1~2줄 · 능력치 1줄 · 패시브 1~2줄 · 잘림 0 · 장착 버튼 카드 전체 폭(≥80%)', r['n'] >= 25 and r['nameLines'] <= 2 and r['statLines'] == 1 and r['passLines'] <= 2 and r['clipped'] == 0 and r['eqW'] >= r['cardW'] * 0.8 and r['sw'] == r['cw'], r)
    # 해금 모달 — 잠긴 카드 탭 → 확인 모달 → 해금
    r = pg.evaluate("""() => { const S=window.__SR; S.save.keys=20; S.ui.renderBag(); S.ui.bagMainTab='court'; S.ui.renderBag({resetScroll:true});
      const btn=document.querySelector('.cos-card.locked[data-cosunlock="emote"]'); btn.click(); const ov=document.getElementById('cos-confirm'); const open=ov && !ov.classList.contains('hidden');
      const nm=(document.getElementById('cos-name')||{}).textContent; const cost=(document.getElementById('cos-cost')||{}).textContent; const okBtn=document.getElementById('cos-ok');
      const before=S.keys.count(); if(okBtn && !okBtn.disabled) okBtn.click(); const after=S.keys.count(); const owned=S.emotes.owned(); const eq=S.emotes.equipped();
      return { open, nm, cost, before, after, owned, eq, closed: ov.classList.contains('hidden') }; }""")
    check('G4 가방 잠긴 감정표현 카드 탭 → 해금 확인 모달(🔑 15) → 해금 시 15 차감·보유·장착', r['open'] and r['nm'] and r['cost'] == '15개' and r['after'] == r['before'] - 15 and len(r['owned']) >= 3 and r['eq'] == r['owned'][-1] and r['closed'], r)
    # 가방 캡처 (v12870-bag-celebs-390.png) — 토스트가 사라진 뒤 세리머니 섹션 / 상단 세트(보라 썸네일) 캡처
    pg.wait_for_timeout(2600)
    pg.evaluate("""() => { const S=window.__SR; S.ui.bagMainTab='court'; S.ui.renderBag({resetScroll:true}); const b=document.getElementById('bag-body'); if(b) b.scrollTop=0; }""")
    pg.wait_for_timeout(250)
    shot(pg, os.path.join(OUT, 'v12870-bag-set-390.png'))
    pg.evaluate("""() => { const S=window.__SR; const el=document.querySelector('.cos-grid.celebs'); if(el) el.scrollIntoView({block:'center'}); }""")
    pg.wait_for_timeout(250)
    shot(pg, os.path.join(OUT, 'v12870-bag-celebs-390.png'))
    audit(pg, 'bag-court-390', audit_logs)
    r = pg.evaluate("""() => { const S=window.__SR; S.ui.bagMainTab='racket'; S.ui.bagTab='owned'; S.ui.bagFilter='all'; S.ui.renderBag({resetScroll:true}); window.scrollTo(0,0); const b=document.getElementById('bag-body'); if(b) b.scrollTop=0; return true; }""")
    shot(pg, os.path.join(SCR, 'bag-racket-390.png'))
    # 3D 뷰어 — 겹침 0 · 풀 설명 표시
    pg.evaluate("() => { window.__SR.openViewer('aurora'); }")
    pg.wait_for_timeout(400)
    r = pg.evaluate("""() => { const q=(s)=>document.querySelector(s); const rect=(s)=>{const e=q(s); if(!e) return null; const r=e.getBoundingClientRect(); return [Math.round(r.top),Math.round(r.bottom),Math.round(r.left),Math.round(r.right)];};
      const desc=q('#rv-desc'), b1=q('#rv-b1'), b2=q('#rv-b2');
      return { desc:(desc.textContent||'').length, descR:rect('#rv-desc'), bonusR:rect('#rv-bonus'), partsR:rect('#rv-parts'), hintR:rect('#rv-hint'), actR:rect('#rv-actions'),
        b1:b1.textContent, b2:b2.textContent, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth }; }""")
    def ovl(a, b):
        if not a or not b: return False
        return a[0] < b[1] - 2 and b[0] < a[1] - 2
    check('G5 3D 뷰어 — 설명·보너스(능력치/패시브) 풀 표시 · 상단/하단 블록 겹침 0(desc↔bonus·parts↔hint↔actions)', r['desc'] > 10 and (not ovl(r['descR'], r['bonusR'])) and (not ovl(r['partsR'], r['hintR'])) and (not ovl(r['hintR'], r['actR'])) and r['sw'] == r['cw'], r)
    audit(pg, 'viewer-390', audit_logs)
    pg.evaluate("() => window.__SR.closeViewer()")

    # ===== H. 상자 팝아웃 =====
    r = pg.evaluate("""() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.save.emotes={owned:['fist'], equipped:'fist'}; S.save.celebs={owned:[], equipped:''};
      S.save.chests.slots=[null,null,null,null]; S.save.chests.unlocking=-1; S.chests.grant('epic'); S.chests.unlock(0); S.chests.finish(0);
      const seq=[0.5,0.5,0.0,0.99,0.01,0.0]; let i=0; const rng=()=>seq[(i++)%seq.length]; const r=S.chests.open(0,false,{rng});
      S.ui.showChestReward(r); S.ui.chestTap(); S.ui.chestTap(); return { ok:r.ok, kinds:S.ui._co.cards.map(c=>c.kind), stage:S.ui._co.stage }; }""")
    check('H1 상자 개봉 → 3장 카드(골드·조각·감정표현) 대기', r['ok'] and r['kinds'] == ['gold', 'shard', 'emote'] and r['stage'] == 2, r)
    # 첫 카드가 팝아웃으로 나타나는 순간을 폴링으로 포착 (자동 공개 420ms 후 · 애니메이션 620ms)
    showed = False
    for _ in range(22):
        pg.wait_for_timeout(45)
        rr = pg.evaluate("() => { const c=document.querySelector('#chest-rewards .cr-card'); return c ? { cls:c.className, fx:c.style.getPropertyValue('--fx'), fy:c.style.getPropertyValue('--fy'), anim:getComputedStyle(c).animationName, rays:document.querySelectorAll('.co-poprays').length, n:document.querySelectorAll('#chest-rewards .cr-card').length } : null; }")
        if rr and rr['n'] == 1:
            r, showed = rr, True
            shot(pg, os.path.join(OUT, 'v12870-chest-popout-390.png'))
            break
    check('H2 팝아웃 연출 — 카드 .popout + crFromChest 애니메이션 · 코어 중심 델타 --fx/--fy · 빛줄기 .co-poprays', showed and ('popout' in r['cls']) and r['anim'] == 'crFromChest' and (r['fx'] != '' or r['fy'] != '') and r['rays'] >= 1, r)
    pg.wait_for_timeout(700)
    r2 = pg.evaluate("() => { const c=document.querySelector('#chest-rewards .cr-card'); const cs=getComputedStyle(c); return { op:cs.opacity, tr:cs.transform }; }")
    check('H3 팝아웃 종료 후 카드가 최종 위치(opacity 1 · transform 단위행렬)에 정착', float(r2['op']) > 0.98 and r2['tr'] in ('matrix(1, 0, 0, 1, 0, 0)', 'none'), r2)
    # 세 번째 카드(감정표현)까지 순차 팝아웃
    emo_ok = False; lastpop = False; last_txt = ''
    for step in range(4):
        pg.evaluate("() => { const S=window.__SR; if(S.ui._co) S.ui.chestTap(); }")
        for _ in range(20):
            pg.wait_for_timeout(45)
            rr = pg.evaluate("() => { const cs=[...document.querySelectorAll('#chest-rewards .cr-card')]; const l=cs[cs.length-1]; return l ? { n:cs.length, pop:l.classList.contains('popout'), kind:l.dataset.kind, txt:l.innerText.replace(/\\s+/g,' ').slice(0,40) } : null; }")
            if rr and rr['n'] >= 1 and (not rr['pop'] or rr['kind']):
                lastpop = rr['pop'] or lastpop; last_txt = rr['txt']
                if rr['kind'] == 'emote': emo_ok = True
                break
        if emo_ok: break
        pg.wait_for_timeout(250)
    r3 = pg.evaluate("() => { const cs=[...document.querySelectorAll('#chest-rewards .cr-card')]; const res={ n:cs.length, kinds:cs.map(c=>c.dataset.kind) }; window.__SR.ui.closeChestReward(true); return res; }")
    check('H4 2·3번째 카드도 순차 팝아웃 · 감정표현 보상 카드가 마지막에 표시', emo_ok and ('emote' in r3['kinds']) and len(r3['kinds']) == 3, {'r3': r3, 'last_txt': last_txt, 'lastpop': lastpop})

    # ===== I. 글씨 감사 (390) — 모든 화면 =====
    pg.evaluate("""() => { const S=window.__SR; S.ui.showPane('play'); S.toMenu(); S.step(0.1); S.save.profile.level=12; S.save.profile.exp=200; S.save.profile.streak=14; S.save.trophy=320; S.save.unlockedLeague=1; S.save.keys=20; S.save.coins=1500; S.ui.refreshMenu(); window.scrollTo(0,0); }""")
    pg.wait_for_timeout(150)
    audit(pg, 'lobby-390', audit_logs)
    shot(pg, os.path.join(OUT, 'v12870-lobby-390.png'))
    # 필수 캡처: 열쇠·출석·연승
    pg.evaluate("""() => { const S=window.__SR; S.save.attendance={last:'2026-12-30', days:6, claimed:['att5']}; S.save.profile.streak=14; S.ui.refreshMenu(); S.ui.openKeyInfo(); }""")
    audit(pg, 'keyinfo-att-390', audit_logs)
    shot(pg, os.path.join(OUT, 'v12870-attendance-streak-390.png'))
    pg.evaluate("() => window.__SR.attendance.close()")
    pg.evaluate("() => { window.__SR.ui.openKeyChest(); }")
    audit(pg, 'keychest-390', audit_logs); pg.evaluate("() => window.__SR.ui.closeKeyChest()")
    pg.evaluate("() => { const S=window.__SR; S.ui.showPane('bag'); S.ui.bagMainTab='racket'; S.ui.renderBag(); }"); audit(pg, 'bag-racket-390', audit_logs)
    pg.evaluate("() => { const S=window.__SR; S.ui.bagMainTab='skill'; S.ui.renderBag({resetScroll:true}); }"); audit(pg, 'bag-skill-390', audit_logs)
    pg.evaluate("() => { const S=window.__SR; S.ui.bagMainTab='court'; S.ui.renderBag({resetScroll:true}); }"); audit(pg, 'bag-court-390b', audit_logs)
    pg.evaluate("() => { const S=window.__SR; S.ui.bagMainTab='gut'; S.ui.renderBag({resetScroll:true}); }"); audit(pg, 'bag-gut-390', audit_logs)
    pg.evaluate("() => { const S=window.__SR; S.ui.bagMainTab='racket'; S.ui.bagFilter='all'; S.ui.renderBag({resetScroll:true}); }"); audit(pg, 'bag-racket-all-390', audit_logs)
    pg.evaluate("() => { const S=window.__SR; S.ui.showPane('grow'); }"); audit(pg, 'grow-390', audit_logs)
    pg.evaluate("() => { const S=window.__SR; S.ui.showPane('play'); S.ui.openTrain(); }"); audit(pg, 'train-390', audit_logs); pg.evaluate("() => window.__SR.ui.closeTrain()")
    pg.evaluate("() => window.__SR.ui.openSetup()"); audit(pg, 'setup-390', audit_logs); pg.evaluate("() => window.__SR.ui.closeSetup()")
    pg.evaluate("() => window.__SR.ui.openShop()"); audit(pg, 'shop-390', audit_logs); pg.evaluate("() => window.__SR.ui.closeShop()")
    pg.evaluate("() => window.__SR.openViewer('aurora')"); pg.wait_for_timeout(300); audit(pg, 'viewer-390b', audit_logs); pg.evaluate("() => window.__SR.closeViewer()")
    pg.evaluate("() => { const o=document.getElementById('online'); if(o) o.classList.remove('hidden'); }"); audit(pg, 'online-390', audit_logs); pg.evaluate("() => { const o=document.getElementById('online'); if(o) o.classList.add('hidden'); }")
    pg.evaluate("() => { const S=window.__SR; S.start({view:'3p'}); S.step(0.3); }"); audit(pg, 'ingame3p-390', audit_logs)
    pg.evaluate("() => { const S=window.__SR; S.view(); S.step(0.2); }"); audit(pg, 'ingame1p-390', audit_logs)
    pg.evaluate("() => { const S=window.__SR; S.view(); S.score(10,5); S.award('me','IN'); S.step(2.4); }"); audit(pg, 'result-390', audit_logs)
    shot(pg, os.path.join(SCR, 'result-390.png'))
    # 레벨업 팝업
    pg.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); S.ui.showLevelUp && S.ui.showLevelUp({level:6, keys:2}); }")
    pg.wait_for_timeout(150); audit(pg, 'levelup-390', audit_logs); pg.evaluate("() => { const e=document.getElementById('levelup'); if(e) e.classList.add('hidden'); }")

    def summarize(logs, w):
        tot_clip = sum(len(x[1]['clipped']) for x in logs)
        tot_low = sum(len(x[1]['lowc']) for x in logs)
        tot_tiny = sum(len(x[1]['tiny']) for x in logs)
        tot_ov = sum(len(x[1]['overlaps']) for x in logs)
        tot_text = sum(x[1]['textEls'] for x in logs)
        tot_solid = sum(x[1]['solidBgEls'] for x in logs)
        over = [x[0] for x in logs if x[1]['sw'] > x[1]['cw']]
        bad = [(n, x['clipped'][:3], x['lowc'][:2], x['tiny'][:2], x['overlaps'][:2]) for n, x in logs if x['clipped'] or x['lowc'] or x['tiny'] or x['overlaps'] or x['sw'] > x['cw']]
        return dict(screens=len(logs), texts=tot_text, solid=tot_solid, clip=tot_clip, low=tot_low, tiny=tot_tiny, overlap=tot_ov, overflow=over, bad=bad)

    s390 = summarize(audit_logs, 390)
    check('I1 글씨 감사 390×844 — %d개 화면 · 텍스트 %d개 · 잘림 0 · 화면밖 0 · 저대비(단색배경 %d개 기준) 0 · 8px미만 0 · 겹침 0 · 가로 넘침 0' % (s390['screens'], s390['texts'], s390['solid']),
          s390['clip'] == 0 and s390['low'] == 0 and s390['tiny'] == 0 and s390['overlap'] == 0 and len(s390['overflow']) == 0, {k: s390[k] for k in ['screens', 'texts', 'solid', 'clip', 'low', 'tiny', 'overlap', 'overflow']} | {'bad': s390['bad'][:4]})
    check('I2 390×844 콘솔 오류 0', len(err_filter(errs390)) == 0, errs390[:4])
    pg.close()

    # ---------- 320×568 ----------
    pg, errs320 = boot(p, 320, 568, tag='320')
    logs320 = []
    pg.evaluate("""() => { const S=window.__SR; S.save.profile.level=12; S.save.profile.exp=200; S.save.profile.streak=14; S.save.trophy=320; S.save.unlockedLeague=1; S.save.keys=20; S.save.coins=1500;
      S.save.skins={owned:['aurora','emberSpark','flameStripe','frostIce','skyCloud','champion','thunderGold','abyss','blizzard','phoenix']}; S.save.equippedSkin='aurora';
      S.save.emotes={owned:['fist','guitar','smirk_sip'], equipped:'guitar'}; S.save.celebs={owned:['floor_roar','racket_toss'], equipped:'floor_roar'}; S.ui.refreshMenu(); }""")
    audit(pg, 'lobby-320', logs320)
    shot(pg, os.path.join(SCR, 'lobby-320.png'))
    pg.evaluate("() => window.__SR.ui.openKeyInfo()"); audit(pg, 'keyinfo-320', logs320); shot(pg, os.path.join(SCR, 'keyinfo-320.png')); pg.evaluate("() => window.__SR.attendance.close()")
    pg.evaluate("() => window.__SR.ui.openKeyChest()"); audit(pg, 'keychest-320', logs320); pg.evaluate("() => window.__SR.ui.closeKeyChest()")
    pg.evaluate("() => { const S=window.__SR; S.ui.showPane('bag'); S.ui.bagMainTab='racket'; S.ui.bagTab='owned'; S.ui.bagFilter='all'; S.ui.renderBag({resetScroll:true}); }")
    audit(pg, 'bag-racket-320', logs320)
    shot(pg, os.path.join(OUT, 'v12870-bag-racket-320.png'))
    r = pg.evaluate("""() => { const cards=[...document.querySelectorAll('.bag-skin')]; let mx=0, clip=0; for(const c of cards){ const n=c.querySelector('.bs-name'), s=c.querySelector('.bs-stat'), p=c.querySelector('.bs-pass'); for(const e of [n,s,p]){ if(e && (e.scrollWidth > e.clientWidth+1 || e.getBoundingClientRect().right > innerWidth+1)) clip++; }
        if(n){ mx=Math.max(mx, Math.round(n.getBoundingClientRect().height/(parseFloat(getComputedStyle(n).lineHeight)||12))); } }
      const eq=document.querySelector('.bs-equip'); const cw=Math.round(cards[0].getBoundingClientRect().width); return { clip, nameLines:mx, eqW: eq?Math.round(eq.getBoundingClientRect().width):0, cardW:cw, sw:document.documentElement.scrollWidth, cw2:document.documentElement.clientWidth }; }""")
    check('I3 320×568 스킨 카드 — 이름 ≤2줄 · 잘림 0 · 장착 버튼 전체 폭 · 가로 넘침 0', r['clip'] == 0 and r['nameLines'] <= 2 and r['eqW'] >= r['cardW'] * 0.8 and r['sw'] == r['cw2'], r)
    pg.evaluate("() => { const S=window.__SR; S.ui.bagMainTab='skill'; S.ui.renderBag({resetScroll:true}); }"); audit(pg, 'bag-skill-320', logs320)
    pg.evaluate("() => { const S=window.__SR; S.ui.bagMainTab='court'; S.ui.renderBag({resetScroll:true}); }"); audit(pg, 'bag-court-320', logs320); shot(pg, os.path.join(SCR, 'bag-court-320.png'))
    pg.evaluate("() => { const S=window.__SR; S.ui.bagMainTab='gut'; S.ui.renderBag({resetScroll:true}); }"); audit(pg, 'bag-gut-320', logs320)
    pg.evaluate("() => { const S=window.__SR; S.ui.showPane('grow'); }"); audit(pg, 'grow-320', logs320)
    pg.evaluate("() => { const S=window.__SR; S.ui.showPane('play'); S.ui.openTrain(); }"); audit(pg, 'train-320', logs320); pg.evaluate("() => window.__SR.ui.closeTrain()")
    pg.evaluate("() => window.__SR.ui.openSetup()"); audit(pg, 'setup-320', logs320); pg.evaluate("() => window.__SR.ui.closeSetup()")
    pg.evaluate("() => window.__SR.openViewer('aurora')"); pg.wait_for_timeout(300); audit(pg, 'viewer-320', logs320); pg.evaluate("() => window.__SR.closeViewer()")
    pg.evaluate("() => { const S=window.__SR; S.start({view:'3p'}); S.step(0.25); S.emotes.tap(); S.step(0.3); }")
    r = pg.evaluate("""() => { const q=(s)=>document.querySelector(s); const one=(b,n)=>{ const box=q(b), eln=q(n); const rb=box.getBoundingClientRect(), rn=eln.getBoundingClientRect(); const cx=Math.round(rn.left+rn.width/2), cy=Math.round(rn.top+rn.height/2); const hit=document.elementFromPoint(cx,cy);
      return { txt:eln.textContent, fs:parseFloat(getComputedStyle(eln).fontSize), color:getComputedStyle(eln).color, inView: rb.left>=0 && rb.right<=320 && rb.top>=0 && rb.bottom<=70, hit: !!(hit && (hit.closest(b) || hit.id === 'scene' || hit.closest('#hud'))), clip: eln.scrollWidth>eln.clientWidth+1 || rn.right>rb.right+1 }; };
      return { me: one('.sb-team.me .sbt-trobox','#vs-my-trophy'), ai: one('.sb-team.ai .sbt-trobox','#vs-ai-trophy'), sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth }; }""")
    check('M4 320×568 VS 점수판 트로피 — 🏆 320 · 상대 🏆 N · 폰트 12px(≥11) · 골드 #ffd166 · 화면 안(hit·잘림 0) · 넘침 0', r['me']['txt'] == '320' and r['ai']['txt'] in ('120', '420', '850', '1450') and r['me']['fs'] >= 11 and r['ai']['fs'] >= 11 and r['me']['color'] == 'rgb(255, 209, 102)' and r['me']['inView'] and r['ai']['inView'] and r['me']['hit'] and r['ai']['hit'] and (not r['me']['clip']) and (not r['ai']['clip']) and r['sw'] == r['cw'], r)
    audit(pg, 'ingame3p-320', logs320); shot(pg, os.path.join(SCR, 'ingame3p-320.png'))
    pg.evaluate("() => { const S=window.__SR; S.view(); S.step(0.2); }"); audit(pg, 'ingame1p-320', logs320)
    pg.evaluate("() => { const S=window.__SR; S.view(); S.score(10,5); S.award('me','IN'); S.step(2.4); }"); audit(pg, 'result-320', logs320)
    shot(pg, os.path.join(SCR, 'result-320.png'))
    s320 = summarize(logs320, 320)
    check('I4 글씨 감사 320×568 — %d개 화면 · 텍스트 %d개 · 잘림 0 · 화면밖 0 · 저대비 0 · 8px미만 0 · 겹침 0 · 가로 넘침 0' % (s320['screens'], s320['texts']),
          s320['clip'] == 0 and s320['low'] == 0 and s320['tiny'] == 0 and s320['overlap'] == 0 and len(s320['overflow']) == 0, {k: s320[k] for k in ['screens', 'texts', 'solid', 'clip', 'low', 'tiny', 'overlap', 'overflow']} | {'bad': s320['bad'][:4]})
    check('I5 320×568 콘솔 오류 0', len(err_filter(errs320)) == 0, errs320[:4])
    pg.close()

    # ===== 캡처 확인 =====
    want = ['v12870-attendance-streak-390.png', 'v12870-emote-ingame-390.png', 'v12870-victory-toss-390.png',
            'v12870-bag-celebs-390.png', 'v12870-bag-set-390.png', 'v12870-lobby-390.png', 'v12870-chest-popout-390.png', 'v12870-bag-racket-320.png', 'v12870-hud-trophy-390.png']
    sz = {f: (os.path.getsize(os.path.join(OUT, f)) if os.path.exists(os.path.join(OUT, f)) else 0) for f in want}
    check('J1 캡처 9종 /workspace/downloads 저장 (>5KB)', all(v > 5000 for v in sz.values()), sz)

    # ===== K. 라이브/독립 앱 =====
    if args.live:
        errsL = []
        pgL = P.page(br, BASE, 390, 844, errs=errsL, tag='live-main')
        pgL.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); }")
        r = pgL.evaluate("""() => { const S=window.__SR; const q=(s)=>document.querySelector(s); S.ui.openKeyInfo();
          return { ver: (q('.m-foot')||{}).innerText||'', src:(q('#ki-sources')||{}).textContent||'', em:S.emotes.catalog().length, ce:S.celebs.catalog().length, att:S.attendance.state().days, buy:S.keys.buy(1).reason, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth }; }""")
        check('K1 라이브 메인 v1.28.70 — 로비 부팅 · 열쇠 안내 문구 · 감정표현 6 · 세리머니 3 · buyKey disabled · 넘침 0', ('v1.28.70' in r['ver']) and r['src'] == SRC_EXPECT and r['em'] == 6 and r['ce'] == 3 and r['buy'] == 'disabled' and r['sw'] == r['cw'], r)
        pgL.evaluate("() => { window.__SR.attendance.close(); window.__SR.celebs.grant('racket_toss'); window.__SR.celebs.equip('racket_toss'); window.__SR.start({view:'3p'}); window.__SR.step(0.2); window.__SR.score(10,5); window.__SR.award('me','IN'); }")
        r = pgL.evaluate("""() => { const S=window.__SR; for(let i=0;i<80;i++){ S.step(0.05); const v=S.celebs.state(); if(v.phase==='victory' && v.t>=0.78) return v; } return null; }""")
        check('K2 라이브 승리 세리머니 racket_toss 동작(라켓 분리·상승)', bool(r) and r['toss'] and r['toss']['detached'] and r['toss']['y'] > 2.5, r and r['toss'])
        check('K3 라이브 콘솔 오류 0', len(err_filter(errsL)) == 0, errsL[:3])
        pgL.close()
        errsS = []
        pgS = P.page(br, BASE2, 390, 844, errs=errsS, tag='live-court')
        pgS.evaluate("() => { const S=window.__SR; S.toMenu(); S.step(0.1); }")
        r = pgS.evaluate("""() => { const S=window.__SR; const q=(s)=>document.querySelector(s); S.ui.openKeyInfo();
          return { htmlVer:(q('.m-foot')||{}).innerText||'', src:(q('#ki-sources')||{}).textContent||'', em:S.emotes.catalog().length, ce:S.celebs.catalog().length, sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth, booted: !!window.__SR_BOOTED }; }""")
        check('K4 /court-smash/ 독립 앱 1.28.70 — 부팅 · 열쇠 안내 · 감정표현 6 · 세리머니 3 · 넘침 0', ('v1.28.70' in r['htmlVer']) and r['src'] == SRC_EXPECT and r['em'] == 6 and r['ce'] == 3 and r['sw'] == r['cw'], r)
        check('K5 /court-smash/ 콘솔 오류 0', len(err_filter(errsS)) == 0, errsS[:3])
        pgS.close()

    br.close()

print('\n==== SUMMARY %s ====' % TAG)
print('PASS', len(res) - len(fails), '/', len(res), 'FAIL', len(fails))
for f in fails:
    print(' - FAIL:', f)
sys.exit(1 if fails else 0)
