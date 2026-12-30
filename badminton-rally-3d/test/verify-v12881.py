# -*- coding: utf-8 -*-
"""코트 스매시 (COURT SMASH) v1.28.81 검증 —
   ① 실사급 코트 텍스처(원목 마루 · 녹색 PVC 매트 WebP 512² · 타일 이음새 · 라인 대비 ≥ 3.5:1 · 다른 스킨 4종/무대 색조 보존)
   ② 로비 상단 대청소(중복 줄 제거 · 슬림 1줄 트로피 바 · 390/320 겹침·잘림 0)
   ③ 내 닉네임 변경 모달(최대 10자 · 공백만/특수문자 과다/금칙어 필터 · 로비/VS/1:1 페이로드 · localStorage 영속)
   ④ 라켓 랩 프리셋 카드 3D WebP 썸네일 통일
   ⑤ 플레이 심사 전수 점검(상표·실존 선수명 0 · 개인정보처리방침 200 · VRM 라이선스 기록) + 전 화면 390/320 콘솔 0·오버플로 0

  python3 test/verify-v12881.py            # 로컬
  python3 test/verify-v12881.py --live     # 라이브
"""
import argparse
import hashlib
import http.server
import io
import json
import os
import re
import socketserver
import sys
import threading
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
from PIL import Image, ImageDraw, ImageFont
import numpy as np

try:
    KFONT = ImageFont.truetype('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', 14)
except Exception:
    KFONT = None

ROOT = P.ROOT
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch81'
BEFORE = os.path.join(SCR, 'before12880', 'badminton-rally-3d')
os.makedirs(SCR, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
AP = argparse.ArgumentParser()
AP.add_argument('--live', action='store_true')
args = AP.parse_args()

PORT = 9513
VER = '1.28.81'
TAG = 'v12881-live' if args.live else 'v12881'
LIVE_MAIN = 'https://csw42060713-byte.github.io/badminton-rally-3d/'
LIVE_CS = 'https://csw42060713-byte.github.io/court-smash/'
if args.live:
    ORIGIN = LIVE_MAIN
    BASE = ORIGIN + '?nocache=12881&test=1'
else:
    P.serve(PORT)
    ORIGIN = 'http://127.0.0.1:%d/' % PORT
    BASE = 'http://127.0.0.1:%d/?test=1&nc=12881' % PORT

fails = []
res = []
T0 = time.time()


def el():
    return '[t=%.0fs]' % (time.time() - T0)


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(el() + (' PASS ' if ok else ' FAIL ') + name + ('  ' + json.dumps(detail, ensure_ascii=True)[:700] if detail is not None else ''), flush=True)
    if not ok:
        fails.append(name)


def get(path, origin=None):
    org = origin or ORIGIN
    sep = '?' if '?' not in path else '&'
    url = org + path + (sep + ('nocache=' + VER.replace('.', '') if args.live else 'nc=12881') if ('nc=' not in path and 'nocache=' not in path) else '')
    r = urllib.request.urlopen(url, timeout=30)
    return r.status, r.read()


def gett(path, origin=None):
    st, b = get(path, origin)
    return st, b.decode('utf-8', 'replace')


def shot(pg, path):
    for k in range(3):
        try:
            pg.evaluate("() => { window.__SR.render(); }")
            pg.wait_for_timeout(50)
            pg.screenshot(path=path, timeout=20000)
            return os.path.exists(path) and os.path.getsize(path) > 5000
        except Exception as ex:
            print('shot err', ex)
            pg.wait_for_timeout(150)
    return False


def final_path(name):
    """로컬 모드에서만 /workspace/downloads 최종 캡처를 갱신(라이브 모드는 SCR 로)."""
    return os.path.join(OUT if not args.live else SCR, name)


ERG = lambda errs: [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e and 'GL Driver Message' not in e]


def boot(br, w=390, h=844, tag='', settle=700, wait_vrm=True, init=None, base=None):
    print(el() + ' boot %s ...' % tag, flush=True)
    errs = []
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR')
    if init:
        ctx.add_init_script(init)
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(tag + ' console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(tag + ' pageerror: ' + str(e)))
    pg.goto(base or BASE, wait_until='load', timeout=60000)
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg.evaluate("() => { const sp = window.__SPLASH; if (sp && sp.finish) sp.finish(); else if (sp && sp.close) sp.close(); }")
    except Exception:
        pass
    pg.wait_for_timeout(settle)
    if wait_vrm:
        try:
            pg.wait_for_function("() => { const v = window.__SR.vrmState(); return v.status === 'ready' || v.status === 'error'; }", timeout=45000)
        except Exception:
            pass
    return ctx, pg, errs


def seed(pg):
    return pg.evaluate("""() => { const S = window.__SR; const s = S.save;
      s.coins = 50000; s.keys = 6; s.trophy = 520; s.courtsOwned = ['gym','beach','neon','sunset','blossom'];
      s.profile.level = 12; s.profile.exp = 40;
      s.skills.lv = { gale_step: 2, flame_smash: 1, iron_defense: 1, time_freeze: 0 };
      s.skills.shards = { gale_step: 5, flame_smash: 4, iron_defense: 3, time_freeze: 6 };
      S.ui.refreshMenu(); return S.skins.catalog().length; }""")


TEX_WAIT = "() => { const t = window.__SR && window.__SR.arena && window.__SR.arena.srTex ? window.__SR.arena.srTex() : null; return !!(t && t.wood && t.mat && t.wood.loaded && t.mat.loaded); }"


def wait_tex(pg, timeout=20000):
    try:
        pg.wait_for_function(TEX_WAIT, timeout=timeout)
        return True
    except Exception:
        return False


def lum(rgb):
    a = np.asarray(rgb, dtype=np.float64) / 255.0
    a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def contrast_stats(img_path, region):
    """region=(y0,y1,x0,x1) — 흰 라인(상위 3% 휘도) vs 매트(하위 85% 평균) WCAG 대비 + 채도"""
    a = np.asarray(Image.open(img_path).convert('RGB')).astype(np.float32)
    y0, y1, x0, x1 = region
    reg = a[y0:y1, x0:x1]
    L = lum(reg)
    thr = float(np.percentile(L, 97))
    line = float(L[L >= thr].mean())
    mask = L < np.percentile(L, 85)
    mat = float(L[mask].mean())
    mx = reg.max(axis=2); mn = reg.min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    return {'contrast': round((line + 0.05) / (mat + 0.05), 2), 'lineL': round(line, 3), 'matL': round(mat, 3),
            'matRGB': [round(float(v), 1) for v in reg[mask].mean(axis=0)], 'sat': round(float(sat[mask].mean()), 2)}


def seam_stats(path):
    arr = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    lr = float(np.abs(arr[:, 0] - arr[:, -1]).mean())
    lri = float(np.abs(arr[:, 1] - arr[:, 0]).mean())
    tb = float(np.abs(arr[0, :] - arr[-1, :]).mean())
    tbi = float(np.abs(arr[1, :] - arr[0, :]).mean())
    return {'lr': round(lr, 2), 'lr_in': round(lri, 2), 'tb': round(tb, 2), 'tb_in': round(tbi, 2)}


# ================= A. 정적 =================
if not args.live:
    FILES = ['index.html', 'sw.js', 'package.json', 'privacy.html', 'manifest.webmanifest', 'js/main.js', 'js/ui.js',
             'js/court.js', 'js/store.js', 'js/online.js', 'js/config.js', 'js/vrm-avatar.js', 'js/racket3d.js',
             'js/racketshim.js', 'js/smashsound.js', 'css/style.css']
    texts = {}
    for f in FILES:
        try:
            st, t = gett(f)
            texts[f] = t
        except Exception as ex:
            texts[f] = ''
            check('A0 파일 응답 ' + f, False, {'err': str(ex)})
    html, sw, pkg, mn, uij, vw = (texts['index.html'], texts['sw.js'], texts['package.json'], texts['js/main.js'],
                                  texts['js/ui.js'], texts['js/vrm-avatar.js'])
    cj, css, r3, shim, ss = texts['js/court.js'], texts['css/style.css'], texts['js/racket3d.js'], texts['js/racketshim.js'], texts['js/smashsound.js']

    check('A1 버전 v%s 통일 — index ?v=/footer · sw.js VERSION · package.json · privacy · import 쿼리 · APP_VER' % VER,
          ('?v=' + VER) in html and ('v' + VER) in html and ("VERSION = '%s'" % VER) in sw
          and ('"version": "%s"' % VER) in pkg and ('v' + VER) in texts['privacy.html']
          and ('?v=1.28.80' not in html + sw + uij + mn + cj + css)
          and ('?v=' + VER) in mn and ('?v=' + VER) in cj and ("APP_VER = '%s'" % VER) in mn,
          {'sw': ("VERSION = '%s'" % VER) in sw, 'pkg': ('"version": "%s"' % VER) in pkg, 'app': ("APP_VER = '%s'" % VER) in mn})

    md5 = lambda s: hashlib.md5(s.encode('utf-8')).hexdigest()
    check('A2 v1.28.77 원본 3D 엔진 3파일 1:1 보존 — racket3d.js · racketshim.js · smashsound.js md5 동일',
          md5(r3) == '4ab6a89e9bbf285abdd7c11a32d182d8' and md5(shim) == 'f7a240056c75a35c6e645fe89d9cbebc'
          and md5(ss) == '820dae898f32ac2f3d65fe343024ebac',
          {'r3': md5(r3), 'shim': md5(shim), 'ss': md5(ss)})

    check('A3 v1.28.78~80 기능 마커 보존 — 31종 썸네일 · 5단계 상자 · 스킬 · 물 마시기/도발 · 연승 · 서브 위치 · 관중',
          all(k in uij for k in ['bs-thumb', 'skinId', '_chestShowSummary', 'chestState()', 'chestTap()'])
          and all(k in mn for k in ['FEEL.INPUT_BUFFER_S', 'EMOTE_LINES', 'aiTaunt(', 'streakTrophyBonus(', 'serveSpot:'])
          and all(k in cj for k in ['lobby-contact', 'crowd-bokeh', 'CAP_HALF = 0.278', 'paintCourtDecal'])
          and all(k in css for k in ['#091e42', '.co-beam', '.co-summary', '.bag-skin .bs-swatch', '.bs-thumb'])
          and 'openChestDirect' in texts['js/store.js'], {})

    # ---- ① 실사 텍스처 자산 ----
    import glob
    tex_dir = os.path.join(ROOT, 'assets', 'textures')
    tex_report = {}
    ok_tex = True
    for fn, lo, hi in [('gym-wood.webp', 30 * 1024, 80 * 1024), ('bwf-mat.webp', 30 * 1024, 80 * 1024)]:
        fp = os.path.join(tex_dir, fn)
        if not os.path.exists(fp):
            ok_tex = False
            tex_report[fn] = 'missing'
            continue
        b = open(fp, 'rb').read()
        im = Image.open(io.BytesIO(b))
        st = seam_stats(fp)
        tex_report[fn] = {'bytes': len(b), 'size': list(im.size), 'riff': b[:4] == b'RIFF' and b[8:12] == b'WEBP',
                          'seam': st,
                          'mean': [round(float(v), 1) for v in np.asarray(im.convert('RGB')).reshape(-1, 3).mean(axis=0)]}
        if not (lo <= len(b) <= hi and im.size == (512, 512) and b[:4] == b'RIFF' and b[8:12] == b'WEBP'):
            ok_tex = False
        if max(st['lr'], st['tb']) > 8.0:      # 8/255(≈3%) 이하 — 눈에 보이는 이음새 없음
            ok_tex = False
    check('A4 실사 코트 텍스처 512×512 WebP 2종 (30~80KB · RIFF/WEBP · 이음새 경계 ≤ 8) — %s' % (
        {k: (v if v == 'missing' else (v['bytes'], v['size'], v['seam'])) for k, v in tex_report.items()}), ok_tex, tex_report)

    pres = {}
    for pid in ['presetBasic', 'presetNeon', 'presetChampion']:
        fp = os.path.join(ROOT, 'assets', 'rackets', pid + '.webp')
        if os.path.exists(fp):
            b = open(fp, 'rb').read()
            im = Image.open(io.BytesIO(b))
            pres[pid] = {'bytes': len(b), 'size': list(im.size), 'riff': b[:4] == b'RIFF' and b[8:12] == b'WEBP'}
        else:
            pres[pid] = 'missing'
    n_rackets = len(glob.glob(os.path.join(ROOT, 'assets', 'rackets', '*.webp')))
    check('A5 자산 — 텍스처 2종 + 프리셋 3D 썸네일 3종(RIFF/WEBP · 256×308) + 라켓 썸네일 총 %d종 · sw 셸 캐시 포함' % n_rackets,
          all(isinstance(v, dict) and v['riff'] and v['size'] == [256, 308] and v['bytes'] >= 5000 for v in pres.values())
          and n_rackets == 34
          and "SR_REPEAT = { wood: [10, 12], mat: [2, 4] }" in cj and 'SR_TEX_URL' in cj
          and 'srTexState:' in cj and 'srGreen' in cj and '_paintMatPhoto' in cj and 'paintCourtDecal(' in cj.split('function _paintMatPhoto')[1].split('return t;')[0]
          and './assets/textures/gym-wood.webp' in sw and './assets/textures/bwf-mat.webp' in sw
          and './assets/rackets/presetBasic.webp' in sw and './assets/rackets/presetNeon.webp' in sw and './assets/rackets/presetChampion.webp' in sw
          and 'SR_FLOOR_TINT' in cj and 'SR_MAT_TINT' in cj,
          {'pres': pres, 'n_rackets': n_rackets})

    # ---- ② 로비 상단 대청소 ----
    head_html = html.split('class="lobby-head v78-head v81-slim"')[1].split('<!-- v1.28.76 — 중앙은')[0] if 'v81-slim' in html else ''
    order_ok = all(k in head_html for k in ['id="trophy-strip"', 'tro-medal', 'tro-num', 'tro-barbox', 'tro-go', 'id="tro-next"']) \
        and head_html.index('tro-medal') < head_html.index('tro-num') < head_html.index('tro-barbox') < head_html.index('tro-go') < head_html.index('id="tro-next"')
    check('A6 로비 대청소 정적 — 중복 줄(#tier-chip · .v78-logo) 제거 · #tp-next/.tro-footline 제거 · 슬림 1줄 트로피 바(v81-slim/v81-tro) · CSS · 플라잉 트로피 가드',
          head_html != '' and 'id="tier-chip"' not in html and 'v78-logo' not in html.split('class="lobby-head v78-head v81-slim"')[1].split('<!-- v1.28.76 — 중앙은')[0]
          and 'id="tp-next"' not in html and 'tro-footline' not in html and 'v81-tro' in html and order_ok
          and '.tier-progress.tro-strip.v81-tro' in css and '.lobby-head.v81-slim' in css
          and 'if (!fl || !fill || !big) return false;' in uij, {'order': order_ok})

    # ---- ③ 내 닉네임 변경 ----
    check('A7 내 닉네임 변경 정적 — #nickmodal/#nick-input(maxlength 10) · validateNick(공백/특수문자/금칙어) · saveNickModal/resetNick · onNickChange · privacy 문구',
          all(k in html for k in ['id="nickmodal"', 'id="nick-input"', 'maxlength="10"', 'id="nick-save"', 'id="nick-reset"', 'id="nick-close"', 'id="lobby-ava" role="button"', 'id="lobby-name" role="button"'])
          and all(k in uij for k in ['validateNick(', 'saveNickModal(', 'resetNick(', 'applyNickChange(', 'defaultNick()', "NICK_BAD = [", 'openNickModal()', '특수문자는 2개까지만'])
          and all(k in mn for k in ['onNickChange:', 'nick: () => save.profile.nick', 'setNick: (n) =>', 'online.room.announce(n || \'\''])
          and '로비 프로필에서 바꾸는 최대 10자' in texts['privacy.html'], {})

    # ---- ④ 프리셋 3D WebP 썸네일 ----
    pres_block = uij.split("if (this.shopTab === 'preset')")[1].split("if (this.shopTab === 'body')")[0]
    check('A8 라켓 랩 프리셋 3D WebP 통일 — PRESET_THUMB 3종 img.preset-thumb · 구형 drawRacket(cv, p.c) 제거 · CSS',
          "const PRESET_THUMB = ['presetBasic', 'presetNeon', 'presetChampion'];" in pres_block
          and 'im.className = \'preset-thumb\'' in pres_block and 'assets/rackets/' in pres_block and '.webp?v=' in pres_block
          and 'drawRacket(cv, p.c' not in pres_block and 'document.createElement(\'canvas\')' not in pres_block
          and '#shop .preset-btn .preset-thumb' in css, {})

    # ---- ⑤ 심사 전수 점검 ----
    audit_files = []
    for f in ['index.html', 'privacy.html', 'manifest.webmanifest', 'sw.js', 'package.json', 'css/style.css']:
        audit_files.append(os.path.join(ROOT, f))
    audit_files += glob.glob(os.path.join(ROOT, 'js', '*.js'))
    audit_files += glob.glob(os.path.join(ROOT, '*.md'))
    BAD_RE = re.compile(r'요넥스|yonex|\b빅터\b|\bVictor\b|li-?ning|리닝|김원호|서승재|안세영|이용대|정쓰웨이', re.I)
    BWF_RE = re.compile(r'\bBWF\b')
    hits_bad, hits_bwf = [], []
    for fp in audit_files:
        if not os.path.exists(fp):
            continue
        try:
            t = open(fp, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        for m in BAD_RE.finditer(t):
            hits_bad.append((os.path.relpath(fp, ROOT), m.group(0)))
        for m in BWF_RE.finditer(t):
            hits_bwf.append(os.path.relpath(fp, ROOT))
    # 화면에 보이는 문자열(HTML 텍스트·UI 문자열)에 타사 로고/브랜드 문구 0
    vis_text = re.sub(r'<script.*?</script>', '', html, flags=re.S)
    vis_text = re.sub(r'<[^>]+>', ' ', vis_text)
    vis_bad = BAD_RE.findall(vis_text) + BWF_RE.findall(vis_text)
    check('A9 심사 grep — 타사 상표(요넥스/빅터/리닝 등)·실존 선수 실명·BWF 대문자 0 (소스·HTML·CSS·문서 %d개 파일) · 화면 문자열 0' % len(audit_files),
          len(hits_bad) == 0 and len(hits_bwf) == 0 and len(vis_bad) == 0,
          {'bad': hits_bad[:8], 'bwf': hits_bwf[:8], 'vis': vis_bad[:8], 'files': len(audit_files)})

    st_pv, pvb = get('privacy.html')
    pv = pvb.decode('utf-8', 'replace')
    check('A10 개인정보처리방침 링크 — index 경기 설정 .setup-legal → ./privacy.html · 접근 %d · 본문 "닉네임"·"개인정보"·v%s · SW 셸 포함' % (st_pv, VER),
          'href="./privacy.html"' in html and 'setup-legal' in html and st_pv == 200 and '닉네임' in pv and '개인정보' in pv
          and ('v' + VER) in pv and './privacy.html' in sw and 'privacy' in pv.lower(), {'status': st_pv})

    lic_path = os.path.join(ROOT, 'assets', 'vrm', 'VRM_LICENSE_NOTES.md')
    lic = open(lic_path, encoding='utf-8').read() if os.path.exists(lic_path) else ''
    check('A11 harin.vrm 메타 라이선스 안내 기록 — VRM_LICENSE_NOTES.md (authors pixiv VRoid Project · avatarPermission onlyAuthor · commercialUsage personalNonProfit · modification prohibited · 배포 전 확인 항목)',
          os.path.exists(lic_path) and all(k in lic for k in ['harin.vrm', 'pixiv VRoid Project', 'avatarPermission', 'onlyAuthor',
                                                            'commercialUsage', 'personalNonProfit', 'modification', 'prohibited', 'allowRedistribution']),
          {'bytes': len(lic)})


# ================= 브라우저 =================
with sync_playwright() as p:
    br = P.launch(p)

    # ---------- 1) 로비(390) — 슬림 트로피 바 · 닉네임 모달 · 텍스처 ----------
    ctx, pg, errs = boot(br, 390, 844, tag='L', settle=700)
    seed(pg)
    tex_ok = wait_tex(pg, 20000)
    check('T0 실사 텍스처 로드 — wood.loaded %s · mat.loaded %s (512² WebP 비동기 로드)' % (tex_ok, tex_ok), tex_ok)
    pg.evaluate("""() => { const S = window.__SR;
      S.setUnlockedLeague(1); S.setTrophy(520);
      S.save.trophyRoad = { claimed: S.trophyRoad().filter(r => r.state === 'claimable' || r.state === 'claimed').map(r => r.id) };
      S.ui.showPane('play'); S.toMenu(); for (let k = 0; k < 20; k++) S.tick(1/60);
      S.ui.setEmoteBubble('me', '', false); S.G.emoteFxSelf = { me: 0, ai: 0, meIcon: '', aiIcon: '', meTxt: '', aiTxt: '' };
      const t = document.getElementById('toast'); if (t) t.remove();
      S.ui.refreshMenu(); }""")
    pg.wait_for_timeout(150)
    pg.evaluate("() => { window.__SR.render(); }")

    LOBBY_JS = r"""() => {
      const S = window.__SR;
      const head = document.querySelector('#menu .lobby-head');
      const strip = document.getElementById('trophy-strip');
      const R = (e) => { if (!e) return null; const r = e.getBoundingClientRect(); return { x: +r.x.toFixed(1), y: +r.y.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1), r: +r.right.toFixed(1), b: +r.bottom.toFixed(1), cy: +(r.y + r.height/2).toFixed(1) }; };
      const kids = [...strip.children].filter(e => getComputedStyle(e).display !== 'none' && !e.classList.contains('hidden'));
      const kr = kids.map(e => ({ cls: String(e.className || e.id || '').slice(0, 22), ...R(e) }));
      const sr = R(strip), hr = R(head);
      const srR = strip.getBoundingClientRect(), hrR = head.getBoundingClientRect();
      const clip = (id) => { const e = document.getElementById(id); return e ? [e.scrollWidth, e.clientWidth] : null; };
      const menu = document.getElementById('menu');
      return {
        headH: hr.h, headY: hr.y, headB: hr.b,
        strip: sr, kids: kr,
        rowSpread: +(Math.max(...kr.map(k => k.cy)) - Math.min(...kr.map(k => k.cy))).toFixed(1),
        overlap: kr.slice().sort((a, b) => a.x - b.x).some((k, i, arr) => i > 0 && arr[i - 1].r > k.x + 1.0),
        inside: kr.every(k => k.x >= sr.x - 1.5 && k.r <= sr.r + 1.5 && k.y >= sr.y - 1.5 && k.b <= sr.b + 1.5),
        stripClip: [strip.scrollWidth, strip.clientWidth], stripH: sr.h,
        goTxt: document.querySelector('#trophy-strip .tro-go').textContent,
        nextTxt: document.getElementById('tro-next-txt').textContent,
        medal: document.getElementById('tro-medal-ico').textContent,
        bigTxt: document.getElementById('tro-big').textContent,
        hasTierChip: !!document.getElementById('tier-chip'), hasLogo: !!document.querySelector('#menu .lobby-head .v78-logo'),
        hasNext: !!document.getElementById('tp-next'), hasFoot: !!document.querySelector('#menu .tro-footline'),
        headText: (head.textContent || '').replace(/\s+/g, ' ').trim(),
        clip: { go: clip('tro-next-txt'), next: clip('tro-next'), big: clip('tro-big') },
        doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth],
        centerH: Math.round(S.G && document.querySelector('#menu .menu-center') ? document.querySelector('#menu .menu-center').getBoundingClientRect().height : 0),
        calls: S.info().calls, contact: (S.lobby.state().contact || {}),
        vrm: (S.menuProj && S.menuProj().vrm) ? { headTop: S.menuProj().vrm.headTop.y, foot: S.menuProj().vrm.foot.y } : null,
      };
    }"""
    lob = pg.evaluate(LOBBY_JS)
    kc = lob['clip']
    no_clip = (lob['stripClip'][0] <= lob['stripClip'][1] + 1
               and all(v is None or v[0] <= v[1] + 1 for v in kc.values())
               and lob['doc'][0] <= lob['doc'][1])
    check('L1 로비 대청소(390) — 중복 줄 제거(tier-chip %s · v78-logo %s · tp-next %s · footline %s) · 머리 높이 %.0fpx · 1줄(중심 편차 %.1fpx) · 겹침 %s · 바 안 포함 %s' % (
        lob['hasTierChip'], lob['hasLogo'], lob['hasNext'], lob['hasFoot'], lob['headH'], lob['rowSpread'], lob['overlap'], lob['inside']),
          (not lob['hasTierChip']) and (not lob['hasLogo']) and (not lob['hasNext']) and (not lob['hasFoot'])
          and lob['headH'] <= 46 and lob['rowSpread'] <= 8 and (not lob['overlap']) and lob['inside']
          and 'BADMINTON' not in lob['headText'] and '다음' not in lob['headText'], lob)
    check('L2 슬림 1줄 트로피 바 구성 — 메달 "%s" · 🏆 %s · 게이지 · "%s" · 보상 "%s" · 잘림 0 · 넘침 %s/%s · 드로우콜 %d(≤350)' % (
        lob['medal'], lob['bigTxt'], lob['goTxt'], lob['nextTxt'], lob['doc'][0], lob['doc'][1], lob['calls']),
          lob['medal'] in ('🥉', '🥈', '🥇', '🏆', '👑') and lob['bigTxt'] == '520' and lob['goTxt'].startswith('보기')
          and re.match(r'^(\+\d+G|완료)$', lob['nextTxt']) is not None and no_clip and lob['calls'] <= 350, {'clip': kc, 'next': lob['nextTxt']})
    shot(pg, final_path('v12881-lobby-clean-390.png'))

    # 320 리사이즈
    pg.set_viewport_size({'width': 320, 'height': 568})
    pg.wait_for_timeout(350)
    pg.evaluate("() => { const S = window.__SR; for (let k = 0; k < 8; k++) S.tick(1/60); S.render(); }")
    lob320 = pg.evaluate(LOBBY_JS)
    kc320 = lob320['clip']
    no_clip320 = (lob320['stripClip'][0] <= lob320['stripClip'][1] + 1
                  and all(v is None or v[0] <= v[1] + 1 for v in kc320.values())
                  and lob320['doc'][0] <= lob320['doc'][1])
    check('L3 로비 대청소(320×568) — 머리 높이 %.0fpx · 1줄(중심 편차 %.1fpx) · 겹침 %s · 바 안 포함 %s · 잘림 0 · 넘침 %s/%s · 드로우콜 %d' % (
        lob320['headH'], lob320['rowSpread'], lob320['overlap'], lob320['inside'], lob320['doc'][0], lob320['doc'][1], lob320['calls']),
          lob320['headH'] <= 44 and lob320['rowSpread'] <= 8 and (not lob320['overlap']) and lob320['inside']
          and no_clip320 and lob320['calls'] <= 350 and lob320['bigTxt'] == '520', lob320)
    shot(pg, final_path('v12881-lobby-clean-320.png'))
    pg.set_viewport_size({'width': 390, 'height': 844})
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const S = window.__SR; for (let k = 0; k < 8; k++) S.tick(1/60); }")

    # ---------- ② 닉네임 모달 ----------
    box = pg.evaluate("() => { const r = document.getElementById('lobby-ava').getBoundingClientRect(); return [r.x + r.width/2, r.y + r.height/2]; }")
    pg.mouse.click(box[0], box[1])
    pg.wait_for_timeout(220)
    nm0 = pg.evaluate("""() => ({ open: !document.getElementById('nickmodal').classList.contains('hidden'),
      val: document.getElementById('nick-input').value, maxlen: document.getElementById('nick-input').getAttribute('maxlength'),
      cnt: document.getElementById('nick-count').textContent, lobby: document.getElementById('lobby-name').textContent,
      stored: window.__SR.save.profile.nick, modalW: Math.round(document.querySelector('#nickmodal .nick-card').getBoundingClientRect().width),
      doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth],
      inputFont: getComputedStyle(document.getElementById('nick-input')).fontSize })""")
    pg.evaluate("() => { window.__SR.render(); }")
    pg.wait_for_timeout(60)
    shot(pg, os.path.join(SCR, 'v12881-nick-modal.png'))
    check('N1 프로필 클릭 → 닉네임 모달 — 열림 %s · 기본값 "%s"(기존 표시 유지) · 최대 10자(maxlength=%s) · %s · 카드 %.0fpx · 입력 %s' % (
        nm0['open'], nm0['val'], nm0['maxlen'], nm0['cnt'], nm0['modalW'], nm0['inputFont']),
          nm0['open'] and nm0['val'] == '시우' and nm0['maxlen'] == '10' and nm0['cnt'] == '2/10'
          and nm0['stored'] == '' and nm0['modalW'] <= 360 and nm0['doc'][0] <= nm0['doc'][1], nm0)

    vals = pg.evaluate("""() => { const ui = window.__SR.ui;
      const T = ['', '   ', '!!!@@@###', '시발123', 'ㅅㅂ', 'abcdefghijkl', '승우 짱!', '승우짱', '가나다라마바사아자차카'];
      return T.map(t => { const v = ui.validateNick(t); return { t, ok: v.ok, val: v.value, msg: v.msg }; }); }""")
    vmap = {v['t']: v for v in vals}
    ok_val = (vmap['']['ok'] is False and vmap['   ']['ok'] is False
              and vmap['!!!@@@###']['ok'] is False and vmap['시발123']['ok'] is False and vmap['ㅅㅂ']['ok'] is False
              and vmap['abcdefghijkl']['ok'] is True and vmap['abcdefghijkl']['val'] == 'abcdefghij'
              and vmap['승우 짱!']['ok'] is True and vmap['승우 짱!']['val'] == '승우 짱'
              and vmap['승우짱']['ok'] is True and vmap['가나다라마바사아자차카']['val'] == '가나다라마바사아자차')
    check('N2 닉네임 검증 — 공백만/기호만/금칙어(시발·ㅅㅂ) 거절 · 10자 초과 잘림 · "승우 짱!"→"승우 짱" 정제 · 메시지 "%s"' % (
        vmap['시발123']['msg']), ok_val, vals)

    # 실제 입력 → 저장(클릭)
    pg.evaluate("""() => { const inp = document.getElementById('nick-input'); inp.value = '승우짱'; inp.dispatchEvent(new Event('input')); }""")
    pg.click('#nick-save')
    pg.wait_for_timeout(250)
    sv = pg.evaluate("""() => ({ open: !document.getElementById('nickmodal').classList.contains('hidden'),
      lobby: document.getElementById('lobby-name').textContent, nick: window.__SR.save.profile.nick,
      ls: (JSON.parse(localStorage.getItem('courtsmash.save.v1') || '{}').profile || {}).nick,
      vs: document.getElementById('vs-my-name').textContent, ocNick: document.getElementById('oc-nick').value,
      toast: (document.getElementById('toast') || {}).textContent, calls: window.__SR.info().calls })""")
    check('N3 닉네임 저장 → 즉시 반영 — 모달 닫힘 %s · 로비 "%s" · save.profile.nick "%s" · localStorage "%s" · VS "나" "%s" · 1:1 페이로드(oc-nick) "%s"' % (
        not sv['open'], sv['lobby'], sv['nick'], sv['ls'], sv['vs'], sv['ocNick']),
          (not sv['open']) and sv['lobby'] == '승우짱' and sv['nick'] == '승우짱' and sv['ls'] == '승우짱'
          and sv['vs'] == '승우짱' and sv['ocNick'] == '승우짱' and '승우짱' in (sv['toast'] or ''), sv)
    shot(pg, os.path.join(SCR, 'v12881-lobby-nick.png'))

    # 인게임 VS 점수판 확인
    pg.evaluate("() => { const S = window.__SR; S.setTrophy(120); S.start({view:'3p'}); S.step(0.45); S.ui.hint(''); for (let i=0;i<20;i++) S.tick(1/60); }")
    pg.wait_for_timeout(200)
    vs = pg.evaluate("() => ({ vs: document.getElementById('vs-my-name').textContent, calls: window.__SR.info().calls, phase: window.__SR.G.phase })")
    pg.evaluate("() => { window.__SR.render(); }")
    pg.wait_for_timeout(60)
    pg.screenshot(path=os.path.join(SCR, 'v12881-ingame-vs.png'), timeout=20000)
    check('N4 인게임 VS 점수판 "나" 이름 = "%s" · 콜 %d(≤350)' % (vs['vs'], vs['calls']), vs['vs'] == '승우짱' and vs['calls'] <= 350, vs)

    # ---- TEX: 텍스처 실측(학교 무대) + 라인 대비 + 스킨/무대 보존 ----
    st = pg.evaluate("() => window.__SR.arena.srTex()")
    check('TEX1 실사 텍스처 상태(school) — wood 512² map=%s 반복%s 색%s · mat photo=%s map=%s(%s) 반복%s 색%s · 원본 평균 %s · 엠블렘 %s' % (
        st['wood']['map'], st['wood']['repeat'], st['wood']['color'], st['mat']['photo'], st['mat']['map'], st['mat']['mapSize'],
        st['mat']['repeat'], st['mat']['color'], st['mat']['photoMean'], st['mat']['emblem']),
          st['wood']['loaded'] and st['wood']['map'] and st['wood']['w'] == 512 and st['wood']['repeat'] == [10.0, 12.0]
          and st['mat']['floorMapSize'] == [512, 512] and st['mat']['loaded'] and st['mat']['photo'] and st['mat']['map'] == 'photo'
          and st['mat']['mapSize'] == [512, 1024] and st['mat']['repeat'] == [2, 4] and st['mat']['emblem'] is True
          and st['mat']['photoMean'][1] > st['mat']['photoMean'][0] and st['mat']['photoMean'][1] > st['mat']['photoMean'][2]
          and st['mat']['color'] == '#1a6a4f' and st['wood']['color'] == '#a27a4e', st)

    # 무대(급수)별 색조 — 녹색 무대(school/local)만 실사 매트, 파랑/네이비/청록은 기존 절차형 + 무대 색조
    stage_res = pg.evaluate("""() => { const S = window.__SR; const out = {};
      for (const [tr, name] of [[120, 'school'], [320, 'local'], [720, 'national'], [1300, 'arena'], [1900, 'champ']]) {
        S.setTrophy(tr); const t = S.arena.srTex();
        out[name] = { stage: t['stage'], map: t['mat']['map'], color: t['mat']['color'] };
      }
      S.setTrophy(120); return out; }""")
    check('TEX2 무대(급수)별 보존 — school %s/%s · local %s/%s(실사) · national %s/%s · arena %s/%s · champ %s/%s (기존 절차형+색조)' % (
        stage_res['school']['map'], stage_res['school']['color'], stage_res['local']['map'], stage_res['local']['color'],
        stage_res['national']['map'], stage_res['national']['color'], stage_res['arena']['map'], stage_res['arena']['color'],
        stage_res['champ']['map'], stage_res['champ']['color']),
          stage_res['school']['map'] == 'photo' and stage_res['local']['map'] == 'photo' and stage_res['school']['color'] == '#1a6a4f'
          and stage_res['national']['map'] == 'base' and stage_res['national']['color'] == '#1f62a4'
          and stage_res['arena']['map'] == 'base' and stage_res['arena']['color'] == '#1f4f88'
          and stage_res['champ']['map'] == 'base' and stage_res['champ']['color'] == '#11946c', stage_res)

    # 다른 코트 스킨 4종 보존
    skin_res = pg.evaluate("""() => { const S = window.__SR; const out = {};
      for (const id of ['beach', 'neon', 'sunset', 'blossom']) {
        S.toMenu(); S.step(0.1); const r = S.courtSkin(id); S.step(0.2); S.start({view:'3p'}); S.step(0.45);
        out[id] = { ok: r.ok, skin: S.arena.srTex().skin, look: !!S.arena.skinLook(), calls: S.info().calls };
        S.toMenu(); S.step(0.1);
      }
      S.courtSkin('gym'); S.step(0.2);
      out.gym = { skin: S.arena.srTex().skin, map: S.arena.srTex().mat.map, calls: S.info().calls };
      return out; }""")
    check('TEX3 다른 코트 스킨 4종 보존 — ' + ' · '.join('%s(%s look=%s 콜%s)' % (k, v.get('skin'), v.get('look'), v.get('calls')) for k, v in skin_res.items() if k != 'gym') + ' · gym 복귀 %s/%s' % (
        skin_res['gym']['skin'], skin_res['gym']['map']),
          all(skin_res[k]['ok'] and skin_res[k]['skin'] == k and skin_res[k]['look'] and skin_res[k]['calls'] <= 350 for k in ['beach', 'neon', 'sunset', 'blossom'])
          and skin_res['gym']['skin'] == 'gym' and skin_res['gym']['map'] == 'photo', skin_res)

    # 인게임 3p 캡처 + 넓은 비교뷰(라인 대비 실측)
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.12); S.save.trophy = 120; S.setTrophy(120); S.start({view:'3p'}); S.step(0.5); S.ui.hint(''); for (let i=0;i<30;i++) S.tick(1/60); }")
    pg.wait_for_timeout(250)
    shot(pg, final_path('v12881-ingame-tex-390.png'))
    pg.evaluate("() => { const h = document.getElementById('hud'); if (h) h.style.visibility = 'hidden'; const sv = document.getElementById('serve-ui'); if (sv) sv.style.visibility = 'hidden'; window.__SR.camAt(0.0, 10.5, -12.5, 0.0, 0.0, -0.7, 55); }")
    pg.wait_for_timeout(150)
    pg.evaluate("() => { window.__SR.render(); }")
    pg.wait_for_timeout(80)
    wide_after = os.path.join(SCR, 'v12881-wide-after.png')
    pg.screenshot(path=wide_after, timeout=20000)
    pg.evaluate("() => { const h = document.getElementById('hud'); if (h) h.style.visibility = ''; const sv = document.getElementById('serve-ui'); if (sv) sv.style.visibility = ''; }")
    cf = contrast_stats(wide_after, (235, 330, 30, 360))
    cn = contrast_stats(wide_after, (555, 745, 40, 350))
    check('TEX4 라인 대비(실측, 원목 마루+녹색 매트) — 먼 반코트 %.2f:1 · 가까운 반코트 %.2f:1 (≥ 3.5:1) · 매트 채도 %.2f(과포화 0) · 매트 RGB %s' % (
        cf['contrast'], cn['contrast'], cf['sat'], cf['matRGB']),
          cf['contrast'] >= 3.5 and cn['contrast'] >= 3.5 and 0.12 <= cf['sat'] <= 0.62, {'far': cf, 'near': cn})

    # 로비 접지 그림자·엠블렘 보존 확인
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); for (let k=0;k<10;k++) S.tick(1/60); }")
    lob2 = pg.evaluate("() => { const S = window.__SR; return { contact: S.lobby.state().contact, calls: S.info().calls }; }")
    check('TEX5 접지 그림자(lobby-contact)·sheen 보존 — 로비 contact on=%s (%s×%s) · 콜 %d · sheen 상태 %s' % (
        lob2['contact'].get('on'), lob2['contact'].get('sx'), lob2['contact'].get('sz'), lob2['calls'], pg.evaluate("() => window.__SR.arena.sheen() ? 'ok' : null")),
          lob2['contact'].get('on') is True and lob2['calls'] <= 350, lob2)
    check('L4 로비 컨텍스트 콘솔 오류 0', len(ERG(errs)) == 0, ERG(errs)[:4])

    # ---------- 2) 프리셋 썸네일 + 가방/라켓 랩(390) ----------
    pg.evaluate("() => { const S = window.__SR; S.ui.showPane('play'); S.ui.openShop('preset'); }")
    pg.wait_for_timeout(600)
    pr = pg.evaluate("""() => { const ims = [...document.querySelectorAll('#shop .preset-btn img.preset-thumb')];
      const tabs = [...document.querySelectorAll('#shop .shop-tab')].map(b => b.textContent);
      return { n: ims.length, loaded: ims.filter(i => i.complete && i.naturalWidth > 0).length, canvases: document.querySelectorAll('#shop .shop-presets canvas').length,
        files: ims.map(i => (i.getAttribute('src') || '').split('/').pop().split('?')[0]), tabN: tabs.length,
        names: [...document.querySelectorAll('#shop .preset-btn .preset-name')].map(e => e.textContent),
        doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth], calls: window.__SR.info().calls }; }""")
    shot(pg, final_path('v12881-racketlab-thumbs-390.png'))
    check('T1 라켓 랩 프리셋 3D WebP — img %d개 로드 %d · canvas %d · 파일 %s · 이름 %s · 탭 %d' % (
        pr['n'], pr['loaded'], pr['canvases'], pr['files'], pr['names'], pr['tabN']),
          pr['n'] == 3 and pr['loaded'] == 3 and pr['canvases'] == 0 and pr['files'] == ['presetBasic.webp', 'presetNeon.webp', 'presetChampion.webp']
          and pr['tabN'] == 9 and pr['doc'][0] <= pr['doc'][1], pr)
    pg.evaluate("() => window.__SR.ui.closeShop()")
    pg.wait_for_timeout(120)

    # 가방 4탭 · 31종 썸네일 회귀
    pg.evaluate("() => { const S = window.__SR; S.save.skins = { owned: S.skins.catalog().map(s => s.id) }; S.ui.showPane('bag'); }")
    pg.wait_for_timeout(1100)
    bag = pg.evaluate("""() => { const S = window.__SR; const tabs = [...document.querySelectorAll('#bag-body .bmt, .bag-main-tabs .bmt')].map(b => b.textContent.trim());
      const sw = [...document.querySelectorAll('#bag-skins img.bs-thumb')];
      return { tabs: tabs.length, tabTxt: tabs, n: sw.length, loaded: sw.filter(i => i.complete && i.naturalWidth > 0).length,
        doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth], calls: S.info().calls }; }""")
    check('T2 가방 4탭 · 31종 3D 썸네일 회귀 — 탭 %d(%s) · 썸네일 %d개 로드 %d · 넘침 %s/%s' % (
        bag['tabs'], ', '.join(bag['tabTxt'])[:60], bag['n'], bag['loaded'], bag['doc'][0], bag['doc'][1]),
          bag['tabs'] == 4 and bag['n'] == 31 and bag['loaded'] == 31 and bag['doc'][0] <= bag['doc'][1] and bag['calls'] <= 350, bag)

    # ---- 전 화면 스윕(390): 설정 · 가방 4탭 · 라켓 랩 · 상자 개봉 · 인게임 · 인터벌 · 1:1 ----
    def sweep_390(pg):
        out = {}
        pg.evaluate("() => { const S = window.__SR; S.ui.showPane('play'); S.step(0.1); }")
        # 설정
        pg.click('#m-settings')
        pg.wait_for_timeout(200)
        out['setup'] = pg.evaluate("() => ({ open: !document.getElementById('setup').classList.contains('hidden'), doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] })")
        pg.click('#setup-close')
        pg.wait_for_timeout(120)
        out['setup']['closed'] = pg.evaluate("() => document.getElementById('setup').classList.contains('hidden')")
        # 가방 4탭 클릭 순회
        pg.click('#bag-tab')
        pg.wait_for_timeout(250)
        tb = []
        for tid in ['racket', 'skill', 'court', 'gut']:
            pg.evaluate("""(tid) => { const b = document.querySelector('[data-bagmain="' + tid + '"]'); if (b) b.click(); }""", tid)
            pg.wait_for_timeout(160)
            r = pg.evaluate("""(tid) => ({ tid, on: !!document.querySelector('[data-bagmain="' + tid + '"].active'),
                sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
                bodyH: Math.round(document.getElementById('bag-body').getBoundingClientRect().height) })""", tid)
            tb.append(r)
        out['bagTabs'] = tb
        pg.evaluate("() => { window.__SR.ui.showPane('play'); }")
        pg.wait_for_timeout(120)
        # 라켓 랩
        pg.click('#shop-open')
        pg.wait_for_timeout(250)
        out['shop'] = pg.evaluate("() => ({ open: !document.getElementById('shop').classList.contains('hidden'), doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] })")
        pg.evaluate("() => window.__SR.ui.closeShop()")
        pg.wait_for_timeout(120)
        # 상자 개봉(트로피 로드 tr300 즉시 개봉 → 5단계)
        ch = pg.evaluate("""() => { const S = window.__SR; S.save.trophyRoad = { claimed: [] }; S.setTrophy(320);
          S.save.chests.slots = [null, null, null, null]; S.save.chests.unlocking = -1;
          const r = S.ui.claimTrophyRoadTap('tr300'); const st = S.ui.chestState ? S.ui.chestState() : null;
          const ov = document.getElementById('chestopen');
          return { ok: r.ok, direct: r.direct, chest: r.chest, ovOpen: !ov.classList.contains('hidden'), stage: st ? st.stage : null,
            doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] }; }""")
        pg.wait_for_timeout(150)
        pg.evaluate("() => { const S = window.__SR; for (let i = 0; i < 4; i++) S.ui.chestTap(); }")
        pg.wait_for_timeout(150)
        ch['closed'] = pg.evaluate("() => { try { window.__SR.ui.closeChestReward(true); } catch (e) {} return document.getElementById('chestopen').classList.contains('hidden'); }")
        out['chest'] = ch
        pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); S.save.trophyRoad = { claimed: [] }; S.setTrophy(120); }")
        # 인게임 3p
        pg.evaluate("() => { const S = window.__SR; S.start({view:'3p'}); S.step(0.5); S.ui.hint(''); for (let i=0;i<12;i++) S.tick(1/60); }")
        pg.wait_for_timeout(150)
        out['ingame'] = pg.evaluate("() => ({ phase: window.__SR.G.phase, hud: getComputedStyle(document.getElementById('hud')).display !== 'none', doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth], calls: window.__SR.info().calls })")
        # 인터벌(물 마시기)
        pg.evaluate("() => { const S = window.__SR; S.score(5, 3); S.award('me', 'IN'); for (let i=0;i<140;i++) { S.tick(1/60); if (S.G.phase === 'setbreak') break; } }")
        pg.wait_for_timeout(150)
        out['interval'] = pg.evaluate("() => ({ phase: window.__SR.G.phase, open: !document.getElementById('setbreak').classList.contains('hidden'), doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] })")
        pg.evaluate("() => { const S = window.__SR; try { S.G.rest = null; } catch (e) {} S.toMenu(); S.step(0.15); }")
        pg.wait_for_timeout(150)
        # 1:1 온라인 로비
        out['online'] = pg.evaluate("""() => { try { window.__ONLINE.open(); } catch (e) { return { err: String(e) }; }
          const o = document.getElementById('online'); const r = { open: !o.classList.contains('hidden'), nick: document.getElementById('oc-nick').value,
            doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] };
          try { window.__ONLINE.closeLobby(); } catch (e) {} return r; }""")
        pg.wait_for_timeout(120)
        return out
    swp = sweep_390(pg)
    check('S1 전 화면 스윕(390) — 설정(열림 %s·닫힘 %s) · 가방 4탭(%s) · 라켓 랩(열림 %s) · 상자 개봉(즉시 %s·열림 %s·닫힘 %s) · 인게임(%s) · 인터벌(%s·열림 %s)' % (
        swp['setup']['open'], swp['setup']['closed'], [t['tid'] for t in swp['bagTabs'] if t and t['on']],
        swp['shop']['open'], swp['chest']['direct'], swp['chest']['ovOpen'], swp['chest']['closed'], swp['ingame']['phase'], swp['interval']['phase'], swp['interval']['open']),
          swp['setup']['open'] and swp['setup']['closed'] and sum(1 for t in swp['bagTabs'] if t and t['on']) == 4
          and swp['shop']['open'] and swp['chest']['ok'] and swp['chest']['direct'] and swp['chest']['ovOpen'] and swp['chest']['closed']
          and swp['ingame']['phase'] in ('serve', 'rally', 'countdown') and swp['interval']['open'], swp)
    all_doc = [swp['setup']['doc'], swp['shop']['doc'], swp['chest']['doc'], swp['ingame']['doc'], swp['interval']['doc'],
               swp['online'].get('doc', [999, 0])] + [([t['sw'], t['cw']] if t else [999, 0]) for t in swp['bagTabs']]
    check('S2 전 화면 오버플로 0(390) — 설정/가방 4탭/라켓 랩/상자/인게임/인터벌/1:1 · 1:1 닉네임 "%s" · 인게임 콜 %d(≤350)' % (
        swp['online'].get('nick'), swp['ingame']['calls']),
          all(d[0] <= d[1] for d in all_doc) and swp['online'].get('open') is True and swp['online'].get('nick') == '승우짱'
          and swp['ingame']['calls'] <= 350, {'docs': all_doc, 'online': swp['online']})

    # ---------- 3) 320 스윕 (같은 페이지, 뷰포트만 변경) ----------
    pg.set_viewport_size({'width': 320, 'height': 568})
    pg.wait_for_timeout(400)
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.1); S.ui.showPane('play'); }")
    pg.wait_for_timeout(150)
    # 모달
    pg.evaluate("() => { window.__SR.ui.openNickModal(); }")
    pg.wait_for_timeout(200)
    m320 = pg.evaluate("() => { const c = document.querySelector('#nickmodal .nick-card').getBoundingClientRect(); const inp = document.getElementById('nick-input'); const r = inp.getBoundingClientRect(); return { card: [Math.round(c.x), Math.round(c.width)], inputW: Math.round(r.width), doc: [document.documentElement.scrollWidth, document.documentElement.clientWidth] }; }")
    pg.evaluate("() => { window.__SR.ui.closeNickModal(); }")
    pg.wait_for_timeout(120)
    # 설정·가방·라켓랩·인게임
    o320 = pg.evaluate("""() => { const S = window.__SR; const out = {};
      S.ui.openSetup(); out.setup = [document.documentElement.scrollWidth, document.documentElement.clientWidth]; S.ui.closeSetup();
      S.ui.showPane('bag'); out.bag = [document.documentElement.scrollWidth, document.documentElement.clientWidth];
      S.ui.openShop('preset'); out.shop = [document.documentElement.scrollWidth, document.documentElement.clientWidth]; S.ui.closeShop();
      S.ui.showPane('play'); S.step(0.1); S.start({view:'3p'}); S.step(0.45); S.ui.hint('');
      out.ingame = [document.documentElement.scrollWidth, document.documentElement.clientWidth];
      out.calls = S.info().calls; return out; }""")
    pg.wait_for_timeout(150)
    check('S3 320×568 핵심 화면 넘침 0 — 닉 모달 카드 %spx·입력 %dpx·넘침 %s/%s · 설정 %s · 가방 %s · 라켓 랩 %s · 인게임 %s (콜 %d)' % (
        m320['card'], m320['inputW'], m320['doc'][0], m320['doc'][1], o320['setup'], o320['bag'], o320['shop'], o320['ingame'], o320['calls']),
          m320['doc'][0] <= m320['doc'][1] and m320['card'][1] <= 320 and m320['inputW'] >= 200
          and all(o320[k][0] <= o320[k][1] for k in ['setup', 'bag', 'shop', 'ingame']) and o320['calls'] <= 350, {'m320': m320, 'o320': o320})
    check('S4 콘솔 오류 0 (전 화면 스윕 · 390/320)', len(ERG(errs)) == 0, ERG(errs)[:6])

    # ---------- 4) 저장 유지(새로 부팅) + 리셋 ----------
    pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.step(0.15); S.ui.showPane('play'); }")
    pg.wait_for_timeout(100)
    # 닉네임 다시 저장(스윕 중 상자 테스트에서 trophyRoad 바뀐 것 무관)
    pg.evaluate("""() => { const S = window.__SR; S.ui.openNickModal(); const inp = document.getElementById('nick-input'); inp.value = '승우짱'; inp.dispatchEvent(new Event('input')); document.getElementById('nick-save').click(); }""")
    pg.wait_for_timeout(150)
    state = ctx.storage_state()
    ctx.close()
    ctx2 = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR', storage_state=state)
    pg2 = ctx2.new_page()
    errs2 = []
    pg2.on('console', lambda m: errs2.append('R console: ' + m.text) if m.type == 'error' else None)
    pg2.on('pageerror', lambda e: errs2.append('R pageerror: ' + str(e)))
    pg2.goto(BASE, wait_until='load', timeout=60000)
    pg2.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    try:
        pg2.evaluate("() => { const sp = window.__SPLASH; if (sp && sp.finish) sp.finish(); }")
    except Exception:
        pass
    pg2.wait_for_timeout(700)
    persist = pg2.evaluate("() => ({ lobby: document.getElementById('lobby-name').textContent, nick: window.__SR.save.profile.nick, vs: document.getElementById('vs-my-name').textContent })")
    check('N5 새로고침(새 컨텍스트) 후 닉네임 유지 — 로비 "%s" · 저장값 "%s"(localStorage 영구 저장)' % (persist['lobby'], persist['nick']),
          persist['lobby'] == '승우짱' and persist['nick'] == '승우짱', persist)
    # 이름 클릭 → 모달(값 유지) → 기본 이름 리셋
    pg2.evaluate("() => { document.getElementById('lobby-name').click(); }")
    pg2.wait_for_timeout(200)
    r1 = pg2.evaluate("() => ({ open: !document.getElementById('nickmodal').classList.contains('hidden'), val: document.getElementById('nick-input').value })")
    pg2.click('#nick-reset')
    pg2.wait_for_timeout(200)
    r2 = pg2.evaluate("""() => ({ lobby: document.getElementById('lobby-name').textContent, nick: window.__SR.save.profile.nick,
      ls: (JSON.parse(localStorage.getItem('courtsmash.save.v1') || '{}').profile || {}).nick,
      vs: document.getElementById('vs-my-name').textContent, open: !document.getElementById('nickmodal').classList.contains('hidden') })""")
    check('N6 이름 클릭 → 모달(값 "%s") · "기본 이름" 리셋 → 로비 "%s" · 저장값 "" · localStorage "" · VS "%s"' % (
        r1['val'], r2['lobby'], r2['vs']),
          r1['open'] and r1['val'] == '승우짱' and r2['lobby'] == '시우' and r2['nick'] == '' and r2['ls'] == '' and r2['vs'] == '나', {'r1': r1, 'r2': r2})
    # 10자 제한·실제 키보드 입력(타이핑) 확인
    pg2.evaluate("() => { document.getElementById('lobby-ava').click(); }")
    pg2.wait_for_timeout(200)
    pg2.evaluate("() => { const i = document.getElementById('nick-input'); i.value = ''; i.dispatchEvent(new Event('input')); }")
    pg2.focus('#nick-input')
    pg2.keyboard.type('abcdEFGHIJKLMN', delay=10)
    typed = pg2.evaluate("() => ({ val: document.getElementById('nick-input').value, cnt: document.getElementById('nick-count').textContent })")
    pg2.click('#nick-close')
    pg2.wait_for_timeout(120)
    check('N7 실제 키보드 입력 — 14자 입력해도 maxlength 로 "%s" (%s) · 닫기 버튼 %s' % (typed['val'], typed['cnt'],
        pg2.evaluate("() => document.getElementById('nickmodal').classList.contains('hidden')")),
          typed['val'] == 'abcdEFGHIJ' and typed['cnt'] == '10/10'
          and pg2.evaluate("() => document.getElementById('nickmodal').classList.contains('hidden')"), typed)
    check('R 콘솔 오류 0 (재부팅·닉네임 재시험)', len(ERG(errs2)) == 0, ERG(errs2)[:4])
    ctx2.close()

    br.close()

# ---------- Z. 비교 시트 · 닉네임 시트 · 캡처 확인 ----------
if not args.live:
    # 1) v1.28.80 BEFORE 촬영 (추출해 둔 HEAD 소스, 같은 카메라·같은 상태)
    try:
        if os.path.isdir(BEFORE):
            socketserver.TCPServer.allow_reuse_address = True

            class QB(http.server.SimpleHTTPRequestHandler):
                def log_message(self, *a):
                    pass
            httpd = socketserver.TCPServer(('127.0.0.1', 9522), lambda *a, **k: QB(*a, directory=BEFORE, **k))
            threading.Thread(target=httpd.serve_forever, daemon=True).start()
            with sync_playwright() as p2:
                br2 = P.launch(p2)
                c2, pgB, eB = boot(br2, 390, 844, tag='BEFORE', settle=700, wait_vrm=False,
                                   base='http://127.0.0.1:9522/?test=1&nc=before')
                pgB.evaluate("() => { const S = window.__SR; S.save.trophy = 120; S.setTrophy(120); S.start({view:'3p'}); S.step(0.5); S.ui.hint(''); const h = document.getElementById('hud'); if (h) h.style.visibility = 'hidden'; const sv = document.getElementById('serve-ui'); if (sv) sv.style.visibility = 'hidden'; S.camAt(0.0, 10.5, -12.5, 0.0, 0.0, -0.7, 55); }")
                pgB.wait_for_timeout(250)
                pgB.evaluate("() => { window.__SR.render(); }")
                pgB.wait_for_timeout(60)
                pgB.screenshot(path=os.path.join(SCR, 'v12881-wide-before.png'), timeout=20000)
                c2.close()
                br2.close()
            httpd.shutdown()
    except Exception as ex:
        print('before shot err', ex)

    try:
        bf = os.path.join(SCR, 'v12881-wide-before.png')
        af = os.path.join(SCR, 'v12881-wide-after.png')
        if os.path.exists(bf) and os.path.exists(af):
            bi = Image.open(bf).convert('RGB').resize((390, 844))
            ai = Image.open(af).convert('RGB').resize((390, 844))
            sheet = Image.new('RGB', (390 * 2, 844 + 46), (8, 16, 30))
            d = ImageDraw.Draw(sheet)
            sheet.paste(bi, (0, 46)); sheet.paste(ai, (390, 46))
            d.text((12, 13), 'v1.28.80  BEFORE — 절차형 캔버스 바닥', fill=(235, 245, 255), font=KFONT)
            d.text((402, 13), 'v1.28.81  AFTER — 실사 텍스처 (원목 마루 + 녹색 PVC 매트)', fill=(235, 245, 255), font=KFONT)
            sheet.save(os.path.join(OUT, 'v12881-court-tex-compare.png'))
    except Exception as ex:
        print('compare sheet err', ex)

    # 2) 닉네임 시트: 모달 + 적용 후 로비 + VS 점수판 크롭
    try:
        mf = os.path.join(SCR, 'v12881-nick-modal.png')
        lf = os.path.join(SCR, 'v12881-lobby-nick.png')
        vf = os.path.join(SCR, 'v12881-ingame-vs.png')
        if all(os.path.exists(x) for x in [mf, lf, vf]):
            mi = Image.open(mf).convert('RGB').resize((390, 844))
            li = Image.open(lf).convert('RGB').resize((390, 844))
            vi = Image.open(vf).convert('RGB').crop((0, 0, 390, 260))
            sheet = Image.new('RGB', (390 * 3, 844 + 46), (8, 16, 30))
            d = ImageDraw.Draw(sheet)
            sheet.paste(mi, (0, 46)); sheet.paste(li, (390, 46)); sheet.paste(vi, (780, 46))
            d.text((12, 13), '1. 프로필 클릭 → 닉네임 모달', fill=(235, 245, 255), font=KFONT)
            d.text((402, 13), '2. 저장 후 로비 프로필 "승우짱"', fill=(235, 245, 255), font=KFONT)
            d.text((792, 13), '3. 인게임 VS 점수판 "나" → "승우짱"', fill=(235, 245, 255), font=KFONT)
            d.text((792, 330), 'save.profile.nick = "승우짱"', fill=(180, 220, 240), font=KFONT)
            d.text((792, 352), 'localStorage courtsmash.save.v1', fill=(180, 220, 240), font=KFONT)
            d.text((792, 374), '#oc-nick (1:1 페이로드) = "승우짱"', fill=(180, 220, 240), font=KFONT)
            sheet.save(os.path.join(OUT, 'v12881-nick-modal-390.png'))
    except Exception as ex:
        print('nick sheet err', ex)

    need = ['v12881-court-tex-compare.png', 'v12881-lobby-clean-390.png', 'v12881-lobby-clean-320.png',
            'v12881-nick-modal-390.png', 'v12881-racketlab-thumbs-390.png', 'v12881-ingame-tex-390.png']
    sizes = {}
    for f in need:
        fp = os.path.join(OUT, f)
        sizes[f] = os.path.getsize(fp) if os.path.exists(fp) else 0
    check('Z1 필수 캡처 %d종 /workspace/downloads' % len(need), all(v > 5000 for v in sizes.values()), sizes)

try:
    jp = os.path.join(OUT, 'verify-v12881%s.json' % ('-live' if args.live else ''))
    json.dump({'ver': VER, 'mode': 'live' if args.live else 'local', 'pass': len(res) - len(fails), 'total': len(res),
               'fails': fails, 'results': res}, open(jp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('saved', jp)
except Exception as ex:
    print('json save err', ex)

print('\n===== v1.28.81 %s : %d/%d PASS · FAIL %d =====' % ('LIVE' if args.live else 'LOCAL', len(res) - len(fails), len(res), len(fails)))
if fails:
    print('FAILS:')
    for f in fails:
        print('  -', f)
sys.exit(1 if fails else 0)
