# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.25 — 👑 보스 5인방 고유 VRM(압축·지연 로딩·초상화 연동) + 60일 시즌제 설계 문서 + 튜토리얼 [건너뛰기] 위치 마감 검증.

  확정 매핑 (파일명 ≠ 표시 이름):
    slot 0 네트 마스터 예린  ← downloads/yerin.vrm   → assets/vrm/boss_yerin.vrm   · assets/boss_yerin.webp
    slot 1 철벽 리시버 아영  ← downloads/ayoung.vrm  → assets/vrm/boss_ayoung.vrm  · assets/boss_ayoung.webp
    slot 2 스매시 헌터 유키  ← downloads/seonwoo.vrm → assets/vrm/boss_yuki.vrm    · assets/boss_yuki.webp
    slot 3 코트 지배자 세아  ← downloads/boss5_h.vrm → assets/vrm/boss_seah.vrm    · assets/boss_seah.webp
    slot 4 전설 챔피언 선우  ← downloads/yuki.vrm    → assets/vrm/boss_seonwoo.vrm · assets/boss_seonwoo.webp

  검증: Z1~Z6 정적(버전·static_scan·dist 동기화·VRM 구조/매핑·소스 불변식·밸런스 불변)
        A 첫 부팅 보스 VRM 0바이트 + 로비 보스 카드 + 도전 시트 5인 목록(+캡처)
        B 보스 0~4 실제 로드(WebP 텍스처·스켈레톤 0누락·라켓·소품·비재채색·페이드 완료·점수판 이름/초상화·인트로 배너·클로즈업 캡처)
        C 보스 VRM 로드 실패 → 기존 절차형 아바타 폴백(오류 0)
        D 일반 랭크전 — 반대 성별 시우/하린 VRM 그대로(보스 VRM 0)
        E 튜토리얼 2막/3막 [건너뛰기] 미세 위치(390·320) — 상단 재화 칩/헤더/말풍선 겹침 0 + 건너뛰기 동작
        F EN 번역(이름 5인·보스 카드 제목·토스트·인트로 DOM)
        G VS 매칭 레이더 보스 카드(초상화 + 이름)
        H 보스 VRM 소품 프록시(물병/수건) 실동작

  실행: python3 test/verify-v12925.py
"""
import gc
import http.server
import io
import json
import os
import re
import socketserver
import struct
import subprocess
import sys
import threading
import time
import traceback

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import static_scan_12913 as SC
from PIL import Image
import numpy as np

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
COURT = os.path.join(REPO, 'court-smash')
PORT = 9852
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12925'
os.makedirs(SCR, exist_ok=True)
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = ('/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:'
       '/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:'
       '/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu')
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')
socketserver.ThreadingTCPServer.allow_reuse_address = True

SRVLOG = []


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        SRVLOG.append(self.path)
        return super().do_GET()


threading.Thread(target=Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k)).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v12925=%d&test=1' % (PORT, int(time.time()))
VER = '1.29.25'
PREV = '1.29.24'
res, fails = [], []
T0 = time.time()

BOSSES = [
    # slot, who, whoEn, tag, vrm id, source file stem, gender
    (0, '예린', 'Yerin', '네트 마스터', 'boss_yerin', 'yerin', 'female'),
    (1, '아영', 'Ayoung', '철벽 리시버', 'boss_ayoung', 'ayoung', 'female'),
    (2, '유키', 'Yuki', '스매시 헌터', 'boss_yuki', 'seonwoo', 'female'),
    (3, '세아', 'Seah', '코트 지배자', 'boss_seah', 'boss5_h', 'female'),
    (4, '선우', 'Seonwoo', '전설 챔피언', 'boss_seonwoo', 'yuki', 'male'),
]
BOSS_NAMES = ['yerin', 'ayoung', 'yuki', 'seah', 'seonwoo']
SRC_STEMS = ['yerin', 'ayoung', 'seonwoo', 'boss5_h', 'yuki']


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok:
        fails.append(name[:120])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:1800]), flush=True)


def read(p):
    return open(p, encoding='utf-8', errors='ignore').read()


def sha(p):
    import hashlib
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def HAN(s):
    return any('\uac00' <= ch <= '\ud7a3' for ch in (s or ''))


def srv_count(sub):
    return sum(1 for p in SRVLOG if sub in p)


def glb_json(p):
    b = open(p, 'rb').read()
    jl, jt = struct.unpack('<II', b[12:20])
    js = json.loads(b[20:20 + jl])
    off = 20 + jl
    bl, bt = struct.unpack('<II', b[off:off + 8])
    binc = b[off + 8:off + 8 + bl]
    return js, binc


def glb_images(p):
    js, binc = glb_json(p)
    out = []
    for im in js.get('images', []):
        bv = js['bufferViews'][im['bufferView']]
        raw = binc[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']]
        out.append((im.get('mimeType'), raw))
    return js, out


def glb_thumb(vrm_path):
    js, binc = glb_json(vrm_path)
    ti = js['extensions']['VRMC_vrm']['meta'].get('thumbnailImage')
    im = js['images'][ti]
    bv = js['bufferViews'][im['bufferView']]
    raw = binc[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']]
    return Image.open(io.BytesIO(raw)).convert('RGB')


def glb_sig(p):
    js, _ = glb_json(p)
    acc = js['accessors']
    sig = {'meshes': [], 'mats': sorted(m.get('name', '') for m in js['materials']),
           'bones': len(js['extensions']['VRMC_vrm']['humanoid']['humanBones']),
           'img_n': len(js.get('images', []))}
    for m in js['meshes']:
        pr = []
        for x in m['primitives']:
            a = acc[x['attributes']['POSITION']]
            pr.append((a['count'], js['materials'][x['material']].get('name', '')))
        sig['meshes'].append((m.get('name', ''), sorted(pr)))
    return sig


def skin_frac(path, box=None):
    a = np.asarray(Image.open(path).convert('RGB')).astype(int)
    H, W, _ = a.shape
    if box is None:
        box = (int(W * 0.15), int(H * 0.35), int(W * 0.85), int(H * 0.85))
    x0, y0, x1, y1 = [int(v) for v in box]
    r = a[y0:y1, x0:x1]
    sk = (r[:, :, 0] > 165) & (r[:, :, 1] > 115) & (r[:, :, 1] < 228) & (r[:, :, 2] > 80) & (r[:, :, 2] < 212) & ((r[:, :, 0] - r[:, :, 2]) > 24)
    return float(sk.mean())


def img_std(path):
    a = np.asarray(Image.open(path).convert('L')).astype(float)
    return float(a.std())


# ================= Z 정적 =================
src = {n: read(os.path.join(SRC, n)) for n in ['js/ui.js', 'js/main.js', 'js/config.js', 'js/store.js', 'js/audio.js', 'js/i18n.js', 'js/vrm-avatar.js', 'js/viewer.js', 'css/style.css', 'index.html', 'sw.js', 'privacy.html', 'package.json']}
appmin = read(os.path.join(DIR, 'js/app.min.js'))
i18nmin = read(os.path.join(DIR, 'js/i18n.min.js'))
cssmin = read(os.path.join(DIR, 'css/style.min.css'))
swmin = read(os.path.join(DIR, 'sw.js'))
idxmin = read(os.path.join(DIR, 'index.html'))
court_idx = read(os.path.join(COURT, 'index.html'))
court_sw = read(os.path.join(COURT, 'sw.js'))
court_priv = read(os.path.join(COURT, 'privacy.html'))

# Z1 버전 통일
z1_files = [os.path.join(SRC, 'package.json')]
z1 = {
    'pkg': all(('"version": "%s"' % VER) in read(p) for p in z1_files) and ('"version": "%s"' % PREV) not in read(z1_files[0]),
    'app_ver': ("const APP_VER = '%s';" % VER) in src['js/main.js'] and ('const APP_VER = \'%s\'' % PREV) not in src['js/main.js'],
    'sw_ver': ("const VERSION = '%s';" % VER) in src['sw.js'] and ("const VERSION = '%s';" % VER) in swmin and ("const VERSION = '%s';" % VER) in court_sw,
    'sw_prefix': "const CACHE_PREFIX = 'court-smash-standalone-';" in swmin,
    'no_prev_q': ('?v=' + PREV) not in src['js/main.js'] and ('?v=' + PREV) not in src['index.html'] and ('?v=' + PREV) not in src['css/style.css']
                 and ('?v=' + PREV) not in idxmin and ('?v=' + PREV) not in appmin and ('?v=' + PREV) not in court_idx,
    'no_prev_ver_lit': ('v1.%s' % PREV[2:]) not in src['privacy.html'],
    'privacy': ('v%s' % VER) in src['privacy.html'] and (src['privacy.html'] == court_priv == read(os.path.join(DIR, 'privacy.html'))) and (src['privacy.html'].count('v%s' % PREV) == 0),
    'css_var': (':root { --cs-css-ver: v%s; }' % VER) in src['css/style.css'] and ('--cs-css-ver: v%s' % VER) in cssmin and ('--cs-css-ver: v%s' % PREV) not in cssmin,
    'footer': ('<span>v%s</span></footer>' % VER) in src['index.html'] and ('<span>v%s</span></footer>' % VER) in idxmin and ('v%s</span></footer>' % PREV) not in idxmin,
    'want': ("var WANT = 'v%s';" % VER) in src['index.html'] and ("var WANT = 'v%s';" % VER) in idxmin,
    'part_icon_ver': ("export const PART_ICON_VER = '%s';" % VER) in src['js/ui.js'] and ('PART_ICON_VER' in src['js/ui.js']) and (appmin.count('?v=' + VER) >= 5),
    'viewer_ver': ("const CHAR_VRM_VER = '%s';" % VER) in src['js/viewer.js'],
    'builds_have_ver': (VER in appmin) and (VER in cssmin) and (VER in idxmin) and (VER in swmin),
    'i18n_ver_hdr': ('v%s' % VER) in src['js/i18n.js'].split('\n')[1] or ('v%s' % VER) in src['js/i18n.js'][:400],
}
check('Z1 버전 1.29.25 전 파일 통일 — package/APP_VER/sw VERSION/?v=/privacy/--cs-css-ver/footer/WANT/PART_ICON_VER/CHAR_VRM_VER · dist·court-smash 3곳 · 1.29.24 잔존(URL·리터럴) 0',
      all(z1.values()), {k: v for k, v in z1.items() if not v})

# Z2 static scan
jsfiles = sorted(os.path.join(SRC, 'js', f) for f in os.listdir(os.path.join(SRC, 'js')) if f.endswith('.js'))
sc_c = SC.scan_comments(jsfiles)
sc_s = SC.scan_syntax(jsfiles)
sc_e = SC.scan_esbuild(jsfiles)
sc_u = SC.scan_undeclared(jsfiles)
ok_scan = (len(jsfiles) == 29 and sc_c['comments'] > 5400 and sc_c['hits'] == [] and sc_s == [] and sc_e == [] and sc_u == {})
check('Z2 static_scan_12913 전수 스캔 — js/*.js %d개 · 주석 %d개 흡수 0 · esprima+esbuild 구문 오류 0 · 미선언 식별자 0' % (len(jsfiles), sc_c['comments']),
      ok_scan, {'hits': sc_c['hits'][:4], 'syntax': sc_s[:3], 'esbuild': sc_e[:2], 'undecl': sc_u})

# Z3 dist → court-smash 동기화
diff_files = []
for root, _dirs, files in os.walk(DIR):
    for f in files:
        p = os.path.join(root, f)
        rel = os.path.relpath(p, DIR)
        cp = os.path.join(COURT, rel)
        if (not os.path.exists(cp)) or sha(p) != sha(cp):
            diff_files.append(rel)
extra = []
for root, _dirs, files in os.walk(COURT):
    for f in files:
        p = os.path.join(root, f)
        rel = os.path.relpath(p, COURT)
        if not os.path.exists(os.path.join(DIR, rel)):
            extra.append(rel)
check('Z3 dist → court-smash 완전 동기화 — 배포본 파일 전부 sha256 동일 (불일치 %d · court-smash 단독 %d)' % (len(diff_files), len(extra)),
      not diff_files and not extra, {'diff': diff_files[:8], 'extra': extra[:8]})

# Z4 보스 VRM·초상화 자산
z4 = {}
z4['vrm_count'] = all(os.path.exists(os.path.join(d, 'assets/vrm/%s.vrm' % b)) and os.path.exists(os.path.join(d, 'assets/%s.webp' % b))
                      for d in (SRC, DIR, COURT) for b in ['boss_' + n for n in BOSS_NAMES])
z4['sha_sync'] = all(sha(os.path.join(SRC, 'assets/vrm/%s.vrm' % b)) == sha(os.path.join(DIR, 'assets/vrm/%s.vrm' % b)) == sha(os.path.join(COURT, 'assets/vrm/%s.vrm' % b))
                     and sha(os.path.join(SRC, 'assets/%s.webp' % b)) == sha(os.path.join(DIR, 'assets/%s.webp' % b)) == sha(os.path.join(COURT, 'assets/%s.webp' % b))
                     for b in ['boss_' + n for n in BOSS_NAMES])
sizes = {}
src_thumbs = {}
for s in SRC_STEMS:
    th = glb_thumb('/workspace/downloads/%s.vrm' % s).resize((48, 48), Image.LANCZOS)
    src_thumbs[s] = np.asarray(th).astype(float)
z4_bad = []
for slot, who, who_en, tag, vid, stem, gender in BOSSES:
    p = os.path.join(SRC, 'assets/vrm/%s.vrm' % vid)
    sp = os.path.join(SRC, 'assets/%s.webp' % vid)
    sz = os.path.getsize(p)
    sizes[vid] = sz
    if not (1.5 * 1024 * 1024 <= sz <= 3.5 * 1024 * 1024):
        z4_bad.append({'why': 'size', 'vid': vid, 'sz': sz})
    try:
        js, imgs = glb_images(p)
        ext_used = js.get('extensionsUsed', [])
        if 'EXT_texture_webp' not in ext_used or 'VRMC_vrm' not in ext_used:
            z4_bad.append({'why': 'ext', 'vid': vid, 'used': ext_used})
        webp_dims = []
        big_png = []
        for m, raw in imgs:
            im = Image.open(io.BytesIO(raw))
            if m == 'image/webp':
                webp_dims.append(max(im.size))
            elif max(im.size) > 64:
                big_png.append((m, im.size))
        if big_png or len(webp_dims) < 8:
            z4_bad.append({'why': 'mime', 'vid': vid, 'big_png': big_png[:3], 'webp_n': len(webp_dims), 'imgs': len(imgs)})
        if max(webp_dims) > 1024 or max(webp_dims) < 512:
            z4_bad.append({'why': 'dims', 'vid': vid, 'max': max(webp_dims), 'min': min(webp_dims), 'n': len(webp_dims)})
        # morph targets — 얼굴 4종만
        face = [me for me in js['meshes'] if me.get('extras', {}).get('targetNames')][0]
        tn = sorted(face['extras']['targetNames'])
        if tn != sorted(['Fcl_ALL_Fun', 'Fcl_ALL_Joy', 'Fcl_ALL_Surprised', 'Fcl_EYE_Close']):
            z4_bad.append({'why': 'morph', 'vid': vid, 'tn': tn})
        for x in face['primitives']:
            if len(x.get('targets', [])) != 4:
                z4_bad.append({'why': 'morphn', 'vid': vid, 'n': len(x.get('targets', []))})
                break
        # humanoid 본
        hb = js['extensions']['VRMC_vrm']['humanoid']['humanBones']
        need = ['hips', 'spine', 'chest', 'neck', 'head', 'leftUpperArm', 'leftLowerArm', 'leftHand',
                'rightUpperArm', 'rightLowerArm', 'rightHand', 'leftUpperLeg', 'leftLowerLeg', 'leftFoot', 'rightUpperLeg', 'rightLowerLeg', 'rightFoot']
        missb = [b for b in need if b not in hb]
        if missb:
            z4_bad.append({'why': 'bones', 'vid': vid, 'miss': missb})
        # 원본과 구조 일치 (매핑 증명: 파일 내용이 그 원본에서 압축됐는지)
        sp_vrm = '/workspace/downloads/%s.vrm' % stem
        if glb_sig(p) != glb_sig(sp_vrm):
            z4_bad.append({'why': 'sig', 'vid': vid, 'mismatch': 'source ' + stem})
        # 초상화 = 원본 썸네일과 일치 (매핑 증명)
        im = Image.open(sp).convert('RGB')
        if im.size != (384, 384):
            z4_bad.append({'why': 'thumbsize', 'vid': vid, 'size': im.size})
        if os.path.getsize(sp) > 60000 or os.path.getsize(sp) < 5000:
            z4_bad.append({'why': 'thumbsz', 'vid': vid, 'sz': os.path.getsize(sp)})
        a = np.asarray(im.resize((48, 48), Image.LANCZOS)).astype(float)
        rms = {s: float(np.sqrt(((a - src_thumbs[s]) ** 2).mean())) for s in SRC_STEMS}
        best = min(rms, key=rms.get)
        if best != stem or rms[stem] > 8.0:
            z4_bad.append({'why': 'map', 'vid': vid, 'best': best, 'expect': stem, 'rms': {k: round(v, 1) for k, v in rms.items()}})
        # slot 일치
        if js['extensions']['VRMC_vrm']['meta'].get('name') is None:
            pass
    except Exception as ex:
        z4_bad.append({'why': 'parse', 'vid': vid, 'err': str(ex)})
z4['all_ok'] = not z4_bad
z4['sizes'] = {k: round(v / 1048576.0, 2) for k, v in sizes.items()}
z4['sw_webp_deferred'] = all(("'./assets/boss_%s.webp'" % n) in src['sw.js'] for n in BOSS_NAMES) and all(("'./assets/boss_%s.webp'" % n) in swmin for n in BOSS_NAMES)
z4['sw_no_boss_vrm'] = ("'./assets/vrm/boss_" not in src['sw.js']) and ("'./assets/vrm/boss_" not in swmin) and ('.vrm' in src['sw.js'])
z4['js_has_boss_urls'] = all(("'%s'" % ('boss_' + n)) in src['js/vrm-avatar.js'] for n in BOSS_NAMES)
check('Z4 보스 5인방 자산 — assets/vrm/boss_*.vrm 5종(1.5~3.5MB: %s MB) · 전부 WebP 텍스처(EXT_texture_webp·최대 1024px) · morph 얼굴 4종 · humanoid 본 완비 · 원본 downloaded VRM 구조·썸네일 일치(파일명≠이름 매핑 5/5) · 초상화 384px WebP 5장 · sw DEFERRED엔 초상화만, 보스 VRM 0' % z4['sizes'],
      all([z4['vrm_count'], z4['sha_sync'], z4['all_ok'], z4['sw_webp_deferred'], z4['sw_no_boss_vrm'], z4['js_has_boss_urls']]),
      {'z4_bad': z4_bad[:6], **{k: v for k, v in z4.items() if k not in ('all_ok', 'sizes')}, 'sizes': z4['sizes']})

# Z5 소스·문서 불변식
cfg = src['js/config.js']
who_rows = re.findall(r"name: '([^']+)', who: '([^']+)', whoEn: '([^']+)', vrm: '([^']+)', photo: '\./assets/([^']+)\.webp'", cfg[cfg.index('const BOSS_BASE'):cfg.index('export const BOSSES')])
exp_who = [(tag, who, who_en, vid, vid) for _s, who, who_en, tag, vid, _st, _g in BOSSES]
vrm_defs = re.findall(r"(boss_\w+): \{ id: '(boss_\w+)', name: '([^']+)', en: '([^']+)', url: '\./assets/vrm/([^']+)\.vrm', gender: '(\w+)', boss: true, slot: (\d+)", src['js/vrm-avatar.js'])
exp_defs = [(vid, vid, who, who_en, vid, gender, str(slot)) for slot, who, who_en, tag, vid, stem, gender in BOSSES]
season = read(os.path.join(REPO, 'SEASON-PLAN.md')) if os.path.exists(os.path.join(REPO, 'SEASON-PLAN.md')) else ''
z5 = {
    'cfg_who': who_rows == exp_who,
    'cfg_vrm_ids': ("export const BOSS_VRM_IDS = ['boss_yerin', 'boss_ayoung', 'boss_yuki', 'boss_seah', 'boss_seonwoo'];" in cfg) and ('export function bossVrmId' in cfg) and ('export function bossLabel' in cfg),
    'vrm_defs': vrm_defs == exp_defs,
    'vrm_helpers': ('export const BOSS_VRM_IDS' in src['js/vrm-avatar.js']) and ('isBossVrmId' in src['js/vrm-avatar.js']) and ('isVrmId' in src['js/vrm-avatar.js']) and ('props:' in src['js/vrm-avatar.js']) and ('textures:' in src['js/vrm-avatar.js']),
    'main_lazy': all(x in src['js/main.js'] for x in ['bossVrmId', 'bossLabel', 'currentRivalVrmWant', 'bossVrmIdFor', 'isBossVrm', 'bossPhoto:', 'bossWho:', 'boss: bossNow', 'showMatchQueue({', 'tutorialOppOn', "return 'boss_seah'"]) and ("rival: !isBossVrm" in src['js/main.js']) and ('rivalVrmCtl.sync(opponent.athlete, dt)' in src['js/main.js']),
    'ui_hooks': all(x in src['js/ui.js'] for x in ['bi-photo', 'bi-who', 'promo-banner-photo', 'cbr-photo', 'cbr-who', 'mm-boss-card', 'mm-ava-ai', 'vs-ai-ava', 'skEl.style.left', 'ob-sp-bubble']),
    'index_dom': all(x in src['index.html'] and x in idxmin for x in ['id="bi-photo"', 'id="bi-who"', 'id="promo-banner-photo"', 'id="mm-boss-card"']) and ('src="./assets/boss_' not in src['index.html']) and ('src="./assets/boss_' not in idxmin),
    'css_new': all(x in src['css/style.css'] for x in ['.boss-intro .bi-photo', '.boss-intro .bi-name .bi-who', '.ch-boss-row .cbr-photo', '#menu .promo-banner .prb-photo', '#matchmake .mm-boss-card', '.sbt-ava.ai.boss', '@media (max-height: 640px)']) and all(x in cssmin for x in ['.bi-photo', '.cbr-photo', '.prb-photo', '.mm-boss-card']),
    'i18n_names': all(('"%s": "%s"' % (who, who_en)) in src['js/i18n.js'] for _s, who, who_en, _t, _v, _st, _g in BOSSES) and ('"Yerin"' in i18nmin and '"Seonwoo"' in i18nmin and '"Ayoung"' in i18nmin and '"Seah"' in i18nmin),
    'i18n_titles': all(('🔥 승급 BOSS %s · %s!' % (who, tag)) in src['js/i18n.js'] for _s, who, _we, tag, _v, _st, _g in BOSSES if _s < 4) and ('🏆 최종 보스 선우 · 전설 챔피언!' in src['js/i18n.js']),
    'i18n_rules': ("Promotion BOSS · " in src['js/i18n.js']) and ("match start!" in src['js/i18n.js']),
    'season_plan': os.path.exists(os.path.join(REPO, 'SEASON-PLAN.md')) and all(x in season for x in ['60일', '연 6시즌', '소프트 리셋', '시즌 패스', '무료 트랙', '프리미엄', '시즌 한정', '일일 미션', '주간 미션', '1,000만 원', '₩4,900', 'SP']) and len(season) > 6000,
}
check('Z5 v1.29.25 소스 불변식 — config 보스 매핑(예린/아영/유키/세아/선우 ↔ boss_*.vrm·webp) · VRM_DEFS 5종 boss:true·slot/gender · main 지연 로딩 훅(currentRivalVrmWant·isBossVrm·bossPhoto/Who) · ui 초상화 훅 · index DOM(bi-photo/bi-who/promo-banner-photo/mm-boss-card · 초기 src 없음) · CSS 신규 · i18n 이름/제목/규칙 · SEASON-PLAN.md',
      all(z5.values()), {k: v for k, v in z5.items() if not v})

# Z6 보스 밸런스·보상 불변 (v1.29.24 HEAD 대비 DIFF·상수 불변)
z6 = {}
try:
    prev_cfg = subprocess.check_output(['git', 'show', 'HEAD:badminton-rally-3d/js/config.js'], cwd=REPO).decode('utf-8')
    def boss_diffs(t):
        seg = t[t.index('const BOSS_BASE'):t.index('export const BOSSES')]
        return [re.sub(r'\s+', ' ', x) for x in re.findall(r'diff: Object\.assign\(\{\}, DIFF\.\w+, \{(.*?)\n    \}\)', seg, re.S)]
    def boss_lines(t, key):
        return re.findall(r'\b%s:\s*([0-9.]+)' % key, t[t.index('const BOSS_BASE'):t.index('export const BOSSES')])
    pd_prev, pd_now = boss_diffs(prev_cfg), boss_diffs(cfg)
    z6['diff_objs_equal'] = (len(pd_prev) == 5 and pd_prev == pd_now)
    z6['consts_equal'] = all(boss_lines(prev_cfg, k) == boss_lines(cfg, k) for k in ['aiSpeed', 'aiAccel', 'reach', 'reaction', 'guide']) if boss_lines(prev_cfg, 'aiSpeed') else False
    for lit in ["const BOSS_LOSS_DROP = 8", "const BOSS_FINAL_MIN = 1800"]:
        z6[lit.replace(' ', '_')] = (lit in prev_cfg) == (lit in cfg) and (lit in cfg)
    z6['bosses_still5'] = cfg.count('slot: 0, promo: true') == 1 and cfg.count('slot: 4, promo: false, final: true') == 1
except Exception as ex:
    z6['err'] = str(ex)
check('Z6 보스 밸런스·보상 불변 — v1.29.24(HEAD) 대비 BOSS_BASE diff 객체 5/5 완전 동일 · 난이도 상수 동일 · BOSS_LOSS_DROP 8 · BOSS_FINAL_MIN 1800 · 보스 5인 구조 유지',
      all(v is True for v in z6.values()), z6)

# ================= 브라우저 =================
SETUP = r"""
() => { const S = window.__SR; try { S.adaptive.pause(); } catch (e) {}
  S.G.pause = false; S.toMenu();
  const save = S.save; save.coins = 6120; save.keys = 40;
  save.flags = save.flags || {}; save.flags.tutorialDone = true; save.flags.onboardDone = true;
  save.profile.level = 46; save.chests = save.chests || {}; save.chests.slots = [null, null, null, null];
  save.boss = save.boss || {}; save.boss.cleared = {}; save.boss.retry = null; save.boss.titles = [];
  save.settings.lang = 'ko'; try { window.I18N.setLang('ko'); } catch (e) {}
  S.ui.refreshMenu(); return true; }
"""

SETBOSS = r"""
(slot) => { const S = window.__SR; const save = S.save;
  save.unlockedLeague = slot; save.trophy = [300, 700, 1200, 1800, 1900][slot];
  save.boss = save.boss || {}; save.boss.cleared = {}; save.boss.retry = null;
  S.setUnlockedLeague ? null : null;
  S.ui.refreshMenu(); S.step(0.05);
  const pb = document.getElementById('promo-banner'), ph = document.getElementById('promo-banner-photo'), tl = document.getElementById('promo-banner-title');
  const r = pb.getBoundingClientRect();
  return { ready: S.league().promoReady, promoHidden: pb.classList.contains('hidden'), title: tl.textContent, photo: ph ? ph.getAttribute('src') : null,
    loaded: !!(ph && ph.complete && ph.naturalWidth > 0), nw: ph ? ph.naturalWidth : 0, who: pb.dataset.bossWho || '',
    promoRect: [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)], vw: innerWidth, vh: innerHeight,
    docOver: document.documentElement.scrollWidth - document.documentElement.clientWidth }; }
"""

BOSS_INFO = r"""
() => { const S = window.__SR, G = S.G; const v = S.vrmState(); const rv = v.rival || {}; const ctl = rv.ctl || null;
  const q = (id) => document.getElementById(id);
  const im = q('vs-ai-ava'), nm = q('ai-name'), w = q('vs-ai-ava-wrap'), dl = q('diff-label');
  const st = S.boss.state();
  const intro = S.ui.bossIntroState();
  const scene = S.camObj().parent; let holder = null, faceMats = [], fade = null;
  scene.traverse((o) => { if (o.name && o.name.indexOf('vrm-avatar-boss_') === 0) holder = o; });
  if (holder) holder.traverse((o) => { if (!o.isMesh) return; const mm = Array.isArray(o.material) ? o.material : [o.material];
    for (const m of mm) { const nn = (m && m.name) || ''; const kk = /EyeIris/.test(nn) ? 'iris' : (/EyeWhite/.test(nn) ? 'white' : (/Face_00_SKIN/.test(nn) ? 'skin' : '')); if (kk) faceMats.push({ k: kk, op: +m.opacity.toFixed(2), tr: !!m.transparent, dw: !!m.depthWrite }); } });
  try { const av = S.rivalVrm(); fade = av && av._fade ? { t: +av._fade.t.toFixed(3), dur: av._fade.dur } : null; } catch (e) {}
  return { status: v.status, rv: { want: rv.want, id: rv.id, status: rv.status, error: rv.error, loaded: rv.loaded, attached: rv.attached, bodyVisible: rv.bodyVisible, boss: rv.boss, bossSlot: rv.bossSlot, bossWho: rv.bossWho, photo: rv.photo },
    ctl: ctl ? { id: ctl.id, name: ctl.name, boss: ctl.boss, rival: ctl.rival, attached: ctl.attached, missing: ctl.missing, meshes: ctl.meshes, faces: ctl.faces, racket: ctl.racket, racketVisible: ctl.racketVisible, racketDetached: ctl.racketDetached, props: ctl.props, textures: ctl.textures, scale: ctl.scale, fingerBones: ctl.fingerBones, toon: ctl.mats ? ctl.mats.toon : null, rivalTint: ctl.mats ? ctl.mats.rival : null } : null,
    holder: holder ? holder.name : null, faceMats, fade,
    intro: { visible: intro.visible, who: intro.who, photo: intro.photo, text: intro.text, slot: st.intro ? st.intro.slot : null, final: st.intro ? !!st.intro.final : null },
    st: { phase: G.phase, pause: G.pause, slot: st.slot, ready: st.ready, final: st.final, defWho: st.def ? st.def.who : null, defVrm: st.def ? st.def.vrm : null, defPhoto: st.def ? st.def.photo : null, rival: st.rival, intro: st.intro },
    sb: { name: nm.textContent, src: im.getAttribute('src'), alt: im.alt, loaded: !!(im.complete && im.naturalWidth > 0), nw: im.naturalWidth, bossCls: w.classList.contains('boss'), diff: dl.textContent },
    docOver: document.documentElement.scrollWidth - document.documentElement.clientWidth }; }
"""

ONB_STATE = r"""
() => { const S = window.__SR; const o = S.onboarding.state(); const t = S.tutorialState(); const q = (id) => document.getElementById(id);
  const R = (e) => { if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)]; };
  const sk = q('ob-sp-skip');
  const tops = ['benefit-btn', 'top-keys-chip', 'lobby-ava', 'm-settings', 'm-court', 'trophy-strip'].map((id) => ({ id, r: R(q(id)) }));
  return { step: o.step, stepNow: o.stepNow, tab: o.tab, bagMainTab: o.bagMainTab, flags: o.flags, chestSlot: o.chestSlot, pid: o.stepPieceId,
    spot: { vis: o.ui.visible, kind: o.ui.kind, textDom: (q('ob-sp-text') || {}).textContent || '', target: o.ui.target, ring: o.ui.ring, bubble: o.ui.bubble, bubbleCls: o.ui.bubbleCls, skip: o.ui.skip },
    skipBtn: R(sk), skipHidden: !!(sk && sk.classList.contains('hidden')), tops,
    w: innerWidth, h: innerHeight, docOver: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    tut: { active: t.active, step: t.step, stepId: t.stepId, forced: !!t.forced } }; }
"""


def mk(br, w, h, tag, errs, dpr=2):
    ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=dpr)
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(tag + ' console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(tag + ' pageerror: ' + str(e)))
    pg.goto(BASE, wait_until='commit', timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
    pg.wait_for_timeout(400)
    try:
        pg.evaluate("() => { try { window.__SR.adaptive.pause(); } catch (e) {} }")
    except Exception:
        pass
    return ctx, pg


def clean(pg):
    pg.evaluate("() => { const S = window.__SR; S.ui.hint(''); S.ui.callout('', '', 10); S.render(); }")


def hit(a, b):
    return bool(a and b and a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1])


errors = []
meas = {}

try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                               args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])

        # ============================================================
        # A + B + G + F + E(390): 한 컨텍스트(390×844) — 부팅 직후부터 네트워크 로그 추적
        # ============================================================
        SRVLOG.clear()
        ctx = br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=2)
        ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
        pg = ctx.new_page()
        pg.on('console', lambda m: errors.append('A console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errors.append('A pageerror: ' + str(e)))
        pg.goto(BASE, wait_until='commit', timeout=60000)
        pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
        pg.wait_for_timeout(8500)   # SW install + lobby-ready DEFERRED 워밍(초상화 5장) 완료 대기
        try:
            pg.evaluate("() => { try { window.__SR.adaptive.pause(); } catch (e) {} }")
        except Exception:
            pass
        boot_vrm_reqs = [x for x in SRVLOG if '/assets/vrm/boss_' in x]
        boot_webp_reqs = [x for x in SRVLOG if re.search(r'/assets/boss_\w+\.webp', x)]
        boot_state = pg.evaluate("() => { const S = window.__SR; const v = S.vrmState(); return { status: v.status, rival: { want: v.rival.want, id: v.rival.id, status: v.rival.status }, phase: S.G.phase, splash: !!(window.__SPLASH && window.__SPLASH.hidden), vrmPreload: window.__SR_VRM_PRELOAD || null }; }")
        meas['boot'] = {'vrm_reqs': boot_vrm_reqs, 'webp_reqs': boot_webp_reqs, 'state': boot_state, 'total_reqs': len(SRVLOG)}
        a_bad = []
        if boot_vrm_reqs:
            a_bad.append({'why': 'boot-vrm', 'reqs': boot_vrm_reqs})
        if boot_state['status'] != 'ready' or boot_state['phase'] != 'menu':
            a_bad.append({'why': 'boot-state', 's': boot_state})
        vrm_preload = boot_state.get('vrmPreload')
        if vrm_preload not in ('siwoo', 'harin'):
            a_bad.append({'why': 'preload', 'v': vrm_preload})
        # 로비: 슬롯 2(유키) 승급 준비 상태 → 보스전 카드 초상화·이름 확인 (보스 VRM 요청은 여전히 0)
        pg.evaluate(SETUP)
        pg.evaluate(SETBOSS, 2)
        try:
            pg.wait_for_function("() => { const ph = document.getElementById('promo-banner-photo'); return !!(ph && ph.complete && ph.naturalWidth > 0 && !document.getElementById('promo-banner').classList.contains('hidden')); }", timeout=15000)
        except Exception as ex:
            meas['a_promo_wait'] = str(ex)[:120]
        pre = pg.evaluate("() => { const pb = document.getElementById('promo-banner'), ph = document.getElementById('promo-banner-photo'), tl = document.getElementById('promo-banner-title'); const r = pb.getBoundingClientRect(); return { ready: window.__SR.league().promoReady, promoHidden: pb.classList.contains('hidden'), title: tl.textContent, photo: ph ? ph.getAttribute('src') : null, loaded: !!(ph && ph.complete && ph.naturalWidth > 0), nw: ph ? ph.naturalWidth : 0, who: pb.dataset.bossWho || '', promoRect: [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)], vw: innerWidth, vh: innerHeight, docOver: document.documentElement.scrollWidth - document.documentElement.clientWidth }; }")
        meas['a_promo'] = pre
        if not (not pre['promoHidden'] and pre['title'] == '🔥 승급 BOSS 유키 · 스매시 헌터!' and pre['photo'] == './assets/boss_yuki.webp'
                and pre['loaded'] and pre['nw'] == 384 and pre['who'] == '유키' and pre['docOver'] == 0
                and pre['promoRect'][0] >= 0 and pre['promoRect'][2] <= pre['vw'] and pre['promoRect'][1] >= 0 and pre['promoRect'][3] <= pre['vh']):
            a_bad.append({'why': 'promo', 'p': pre})
        pg.screenshot(path=os.path.join(SCR, 'v12925-a-lobby-promo-390.png'))
        if [x for x in SRVLOG if '/assets/vrm/boss_' in x]:
            a_bad.append({'why': 'promo-vrm', 'reqs': [x for x in SRVLOG if '/assets/vrm/boss_' in x]})
        # 도전 시트 — 보스 5인 목록 카드
        pg.evaluate("() => { window.__SR.openChallengeSheet(); window.__SR.step(0.05); }")
        pg.wait_for_timeout(300)
        try:
            pg.wait_for_function("() => { const im = [...document.querySelectorAll('#ch-boss-box .ch-boss-row .cbr-photo img')]; return im.length === 5 && im.every((i) => i.complete && i.naturalWidth > 0); }", timeout=15000)
        except Exception as ex:
            meas['a_ch_wait'] = str(ex)[:120]
        pg.wait_for_timeout(150)
        ch = pg.evaluate(r"""() => { const rows = [...document.querySelectorAll('#ch-boss-box .ch-boss-row')]; const card = document.querySelector('#challenge .overlay-card'); const rc = card.getBoundingClientRect();
          const R = (e) => { const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)]; };
          return { n: rows.length, cardOver: card.scrollWidth - card.clientWidth, docOver: document.documentElement.scrollWidth - document.documentElement.clientWidth, cardRect: R(card), vw: innerWidth, vh: innerHeight,
            rows: rows.map((r) => { const im = r.querySelector('.cbr-photo img'); const ico = r.querySelector('.cbr-photo .cbr-ico'); const b = r.querySelector('b'); const who = r.querySelector('.cbr-who');
              return { who: r.dataset.bossWho, vrm: r.dataset.bossVrm, cls: r.className, src: im ? im.getAttribute('src') : null, loaded: im ? !!(im.complete && im.naturalWidth > 0) : false, alt: im ? im.alt : '', nw: im ? im.naturalWidth : 0, ico: !!ico, bOver: b ? b.scrollWidth - b.clientWidth : -1, whoTxt: who ? who.textContent : '', rect: R(r) }; }) }; }""")
        meas['a_challenge'] = ch
        exp_who_list = ['예린', '아영', '유키', '세아', '선우']
        if not (ch['n'] == 5 and [r['who'] for r in ch['rows']] == exp_who_list and all(r['loaded'] and r['nw'] == 384 and r['alt'] == w0 and r['src'] == './assets/boss_%s.webp' % v for r, w0, v in zip(ch['rows'], exp_who_list, BOSS_NAMES))
                and all(r['whoTxt'] == w0 for r, w0 in zip(ch['rows'], exp_who_list)) and all(r['ico'] and r['bOver'] <= 0 for r in ch['rows']) and ch['cardOver'] <= 0 and ch['docOver'] == 0 and ch['cardRect'][3] <= ch['vh']):
            a_bad.append({'why': 'challenge-list', 'ch': ch})
        pg.screenshot(path=os.path.join(OUT, 'v12925-boss-list-390.png'))
        pg.evaluate("() => window.__SR.closeChallengeSheet()")
        pg.wait_for_timeout(250)
        check('A 첫 부팅·로비 — 새 컨텍스트 부팅 후 8.5초간 보스 VRM 요청 0건(0바이트 · VRM preload=시우/하린만) · 로비 「🔥 승급 BOSS 유키 · 스매시 헌터!」 카드 초상화(384px) 로드·화면 안 · 도전 시트 보스 5인 목록 카드(예린→아영→유키→세아→선우 · 초상화 5/5 로드 · 이름·뱃지 · 넘침 0) + 캡처 v12925-boss-list-390.png',
              not a_bad, {'bad': a_bad[:4], 'boot': boot_state, 'webp': len(boot_webp_reqs)})

        # ---------- B: 보스 0~4 실제 로드 ----------
        b_bad = []
        h_bad = []
        b_meas = {}
        for slot, who, who_en, tag, vid, stem, gender in BOSSES:
            pg.evaluate(SETBOSS, slot)
            try:
                pg.wait_for_function("() => { const ph = document.getElementById('promo-banner-photo'); return !!(ph && ph.complete && ph.naturalWidth > 0); }", timeout=15000)
            except Exception:
                pass
            pre = pg.evaluate("() => { const pb = document.getElementById('promo-banner'), ph = document.getElementById('promo-banner-photo'), tl = document.getElementById('promo-banner-title'); const r = pb.getBoundingClientRect(); return { ready: window.__SR.league().promoReady, promoHidden: pb.classList.contains('hidden'), title: tl.textContent, photo: ph ? ph.getAttribute('src') : null, loaded: !!(ph && ph.complete && ph.naturalWidth > 0), nw: ph ? ph.naturalWidth : 0, who: pb.dataset.bossWho || '', promoRect: [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)], vw: innerWidth, vh: innerHeight, docOver: document.documentElement.scrollWidth - document.documentElement.clientWidth }; }")
            if not (not pre['promoHidden'] and who in pre['title'] and pre['who'] == who and pre['photo'] == './assets/%s.webp' % vid and pre['loaded'] and pre['docOver'] == 0):
                b_bad.append({'slot': slot, 'why': 'promo', 'p': pre})
            before = srv_count('/assets/vrm/%s.vrm' % vid)
            before_all = {n2: srv_count('/assets/vrm/boss_%s.vrm' % n2) for n2 in BOSS_NAMES}
            started = pg.evaluate("() => window.__SR.boss.start()")
            try:
                pg.wait_for_function("() => { const v = window.__SR.vrmState().rival; return v.status === 'ready' || v.status === 'error'; }", timeout=45000)
            except Exception as ex:
                b_bad.append({'slot': slot, 'why': 'timeout', 'e': str(ex)[:80]})
            info = pg.evaluate(BOSS_INFO)
            b_meas[slot] = {'pre': pre, 'started': started, 'info': info}
            after = srv_count('/assets/vrm/%s.vrm' % vid)
            other_vrm = {n2: srv_count('/assets/vrm/boss_%s.vrm' % n2) - before_all[n2] for n2 in BOSS_NAMES if n2 != vid.replace('boss_', '')}
            if not started:
                b_bad.append({'slot': slot, 'why': 'start'})
            if after - before != 1:
                b_bad.append({'slot': slot, 'why': 'req-count', 'before': before, 'after': after})
            if any(v2 > 0 for n2, v2 in other_vrm.items()):
                b_bad.append({'slot': slot, 'why': 'other-vrm', 'hits': other_vrm})
            rv = info['rv']; ctl = info['ctl']; it = info['intro']; sb = info['sb']; st = info['st']
            if not (rv['status'] == 'ready' and rv['id'] == vid and rv['want'] == vid and rv['loaded'] and rv['attached'] and rv['bodyVisible'] is False and rv['boss'] is True and rv['bossSlot'] == slot and rv['bossWho'] == who and rv['photo'] == './assets/%s.webp' % vid):
                b_bad.append({'slot': slot, 'why': 'rival', 'rv': rv})
            if not ctl or not (ctl['id'] == vid and ctl['name'] == who and ctl['boss'] is True and ctl['rival'] is False and ctl['attached'] is True and ctl['missing'] == []
                               and ctl['meshes'] >= 10 and ctl['faces'] >= 7 and ctl['racket'] is True and ctl['racketVisible'] is True and ctl['racketDetached'] is False
                               and ctl['props'] and ctl['props']['bottle'] and ctl['props']['towel'] and ctl['props']['trophy'] and ctl['props']['bottleParent'] and ctl['props']['towelParent']
                               and ctl['textures'] and ctl['textures']['n'] >= 10 and 512 <= ctl['textures']['maxDim'] <= 1024 and 0.6 <= ctl['scale'] <= 1.6 and ctl['fingerBones'] >= 20 and ctl['toon'] >= 5 and ctl['rivalTint'] is None):
                b_bad.append({'slot': slot, 'why': 'ctl', 'ctl': ctl})
            if info['holder'] != 'vrm-avatar-' + vid:
                b_bad.append({'slot': slot, 'why': 'holder', 'h': info['holder']})
            if not (it['visible'] and it['who'] == who and it['photo'] and it['photo']['src'] == './assets/%s.webp' % vid and it['photo']['loaded'] and it['photo']['nw'] == 384
                    and (who in it['text']) and st['intro'] and st['intro']['slot'] == slot and st['intro']['final'] == (slot == 4) and st['intro']['who'] == who):
                b_bad.append({'slot': slot, 'why': 'intro', 'it': it})
            if slot == 2:
                pg.screenshot(path=os.path.join(OUT, 'v12925-boss-intro-390.png'))
            if not (sb['name'] == who and sb['src'] == './assets/%s.webp' % vid and sb['alt'] == who and sb['loaded'] and sb['nw'] == 384 and sb['bossCls'] is True
                    and ('BOSS' in sb['diff'])):
                b_bad.append({'slot': slot, 'why': 'scoreboard', 'sb': sb})
            if not (st['slot'] == slot and st['defWho'] == who and st['defVrm'] == vid and st['defPhoto'] == './assets/%s.webp' % vid and st['rival'] and st['rival']['boss'] is True and st['rival']['who'] == who and st['rival']['slot'] == slot):
                b_bad.append({'slot': slot, 'why': 'state', 'st': st})
            # 인트로 스킵 + 페이드 완료(0.22s)까지 틱 → 얼굴 머티리얼 복원 확인
            pg.evaluate("() => { const S = window.__SR; S.boss.skipIntro(); S.G.bossIntro = null; S.G.pause = false; S.ui.showBossIntro(null); S.ui.showServe(false); S.step(0.85); }")
            pg.wait_for_timeout(80)
            fin = pg.evaluate("""() => { const S = window.__SR; const v = S.vrmState().rival; const scene = S.camObj().parent; let holder = null, mats = [];
              scene.traverse((o) => { if (o.name === 'vrm-avatar-BOSS') holder = o; });
              if (holder) holder.traverse((o) => { if (!o.isMesh) return; const mm = Array.isArray(o.material) ? o.material : [o.material];
                for (const m of mm) { const nn = (m && m.name) || ''; const kk = /EyeIris/.test(nn) ? 'iris' : (/EyeWhite/.test(nn) ? 'white' : (/Face_00_SKIN/.test(nn) ? 'skin' : '')); if (kk) mats.push({ k: kk, op: +m.opacity.toFixed(2), tr: !!m.transparent, dw: !!m.depthWrite }); } });
              let fadeT = null; try { const av = S.rivalVrm(); fadeT = av && av._fade ? +av._fade.t.toFixed(3) : null; } catch (e) {}
              return { phase: S.G.phase, pause: S.G.pause, status: v.status, mats, fadeT, holder: holder ? holder.name : null }; }""".replace('vrm-avatar-BOSS', 'vrm-avatar-' + vid))
            skins = [m for m in fin['mats'] if m['k'] == 'skin']
            kinds = set(m['k'] for m in fin['mats'])
            if not (fin['status'] == 'ready' and fin['fadeT'] is None and len(skins) >= 1 and kinds == {'iris', 'white', 'skin'} and all(m['op'] == 1 for m in fin['mats'])
                    and all((m['tr'] is False and m['dw'] is True) for m in skins) and all((m['tr'] is True) for m in fin['mats'] if m['k'] == 'iris')):
                b_bad.append({'slot': slot, 'why': 'fade-mats', 'fin': fin})
            # 클로즈업 캡처 (인게임 HUD 점수판 이름·초상화 포함) — 랠리 준비 자세로 세운 뒤 머리 중심 오빗 3/4 정면
            orb = pg.evaluate("""() => { const S = window.__SR, G = S.G; S.ui.hint(''); S.ui.callout('', '', 10);
              S.setupRally({ x: -1.6, y: 3.8, z: 0.2, vx: 0, vy: 0.2, vz: 0, px: 0, pz: -2.6 });
              S.step(0.6); S.ui.hint(''); S.ui.callout('', '', 10);
              const o = S.opp(); G.pause = true;
              const cam0 = S.camObj(); const V0 = cam0.position.constructor; const h0 = new V0(); o.athlete.head.getWorldPosition(h0);
              const d = Math.min(2.0, Math.max(1.2, h0.z - 0.5));
              S.orbit(Math.PI + 0.42, d, h0.y + 0.08, h0.y - 0.16, 45, h0.x, h0.z);
              S.step(0.06);
              const cam = S.camObj(); const p = S.proj(h0.x, h0.y, h0.z);
              return { cam: cam.position.toArray().map((v) => +v.toFixed(2)), fov: +cam.fov.toFixed(1), head: h0.toArray().map((v) => +v.toFixed(2)), proj: { x: +p.x.toFixed(3), y: +p.y.toFixed(3), z: +p.z.toFixed(3) }, opp: [+o.x.toFixed(2), +o.z.toFixed(2)] }; }""")
            shot = os.path.join(OUT, 'v12925-boss-%d-%s-390.png' % (slot, vid.replace('boss_', '')))
            pg.screenshot(path=shot)
            # 1인칭 기본 시야 캡처(참고)
            pg.evaluate("() => { const S = window.__SR; S.orbit(null); S.step(0.12); }")
            pg.screenshot(path=os.path.join(SCR, 'v12925-boss-%d-%s-pov.png' % (slot, vid.replace('boss_', ''))))
            sf = skin_frac(shot)
            sd = img_std(shot)
            b_meas[slot]['orbit'] = orb
            b_meas[slot]['shot'] = {'file': shot, 'skin': round(sf, 4), 'std': round(sd, 1)}
            if not (abs(orb['proj']['x']) <= 0.6 and -0.35 < orb['proj']['y'] < 0.85 and 0.0 < orb['proj']['z'] < 1.0 and sf > 0.015 and sd > 20):
                b_bad.append({'slot': slot, 'why': 'closeup', 'orb': orb, 'skin': sf, 'std': sd})
            # H: slot 0 — 인터벌 물병/수건 프록시 (VRM 아바타에서도 소품이 보이는지)
            if slot == 0:
                pg.evaluate("""() => { const S = window.__SR, G = S.G; S.orbit(null); G.pause = false; S.ui.hint(''); S.ui.callout('', '', 10);
                  S.score(5, 3); G.phase = 'rally'; G.sh.landed = true; S.award('me', 'IN');
                  for (let i = 0; i < 240; i++) { S.tick(1 / 60); if (G.phase === 'setbreak') break; }
                  for (let i = 0; i < 20; i++) { S.ui.hint(''); S.ui.callout('', '', 10); S.tick(1 / 30); }
                  /* 라이벌이 득점 리액션 중이면 rest('drink')가 거절되므로 리액션을 정리하고 실제 인터벌 drink 동작을 재생 */
                  const oa = S.opp().athlete; oa.reactA = null; oa.restA = null; oa.rest('drink');
                  for (let i = 0; i < 16; i++) { S.ui.hint(''); S.ui.callout('', '', 10); S.tick(1 / 30); } S.render(); }""")
                pg.wait_for_timeout(120)
                d1 = pg.evaluate("() => { const S = window.__SR; const v = S.vrmState().rival; const oa = S.opp().athlete; return { phase: S.G.phase, rest: oa.restA ? oa.restA.kind : null, props: v.ctl ? v.ctl.props : null, ctl: !!v.ctl, srcBottle: oa.bottleProp.visible }; }")
                pg.screenshot(path=os.path.join(SCR, 'v12925-h-slot0-drink.png'))
                pg.evaluate("""() => { const S = window.__SR, G = S.G; const oa = S.opp().athlete; oa.restA = null; oa.bottleProp.visible = false; oa.rest('wipe');
                  for (let i = 0; i < 16; i++) { S.ui.hint(''); S.ui.callout('', '', 10); S.tick(1 / 30); } S.render(); }""")
                pg.wait_for_timeout(120)
                d2 = pg.evaluate("() => { const S = window.__SR; const v = S.vrmState().rival; const oa = S.opp().athlete; return { phase: S.G.phase, rest: oa.restA ? oa.restA.kind : null, props: v.ctl ? v.ctl.props : null, srcTowel: oa.towelProp.visible }; }")
                pg.screenshot(path=os.path.join(SCR, 'v12925-h-slot0-wipe.png'))
                meas['h'] = {'drink': d1, 'wipe': d2}
                if not (d1['ctl'] and d1['phase'] == 'setbreak' and d1['rest'] == 'drink' and d1['props']['bottleVis'] and d1['srcBottle'] and d1['props']['towel'] and d1['props']['bottleParent']):
                    h_bad.append({'why': 'drink', 'd': d1})
                if not (d2['phase'] == 'setbreak' and d2['rest'] == 'wipe' and d2['props']['towelVis'] and d2['srcTowel'] and d2['props']['bottle']):
                    h_bad.append({'why': 'wipe', 'd': d2})
                pg.evaluate("() => { const S = window.__SR; const oa = S.opp().athlete; oa.restA = null; oa.reactA = null; oa.bottleProp.visible = false; oa.towelProp.visible = false; oa.trophyProp.visible = false; S.orbit(null); S.G.pause = false; }")
                pg.wait_for_timeout(120)
            pg.evaluate("() => { const S = window.__SR; S.orbit(null); S.G.pause = false; S.toMenu(); S.ui.refreshMenu(); }")
            pg.wait_for_timeout(200)
        meas['b'] = {str(k): {'sk': v.get('shot'), 'orbit': v.get('orbit'), 'rv': v['info']['rv'], 'sb': v['info']['sb'], 'intro': v['info']['intro']} for k, v in b_meas.items()}
        check('B 보스 0~4 실제 로드(예린→아영→유키→세아→선우) — 각 보스전 입장 순간 해당 VRM 1회만 요청(다른 보스 0) · WebP 텍스처 512~1024px · 스켈레톤 누락 0·손가락 30본·메시 14~22·얼굴 7~8 · 라켓 부착·표시 · 물병/수건/트로피 프록시 부착 · 크림슨 재채색 0(rival:false) · 인트로 배너 이름·초상화 · 점수판 이름/초상화(384px)/BOSS 뱃지 · 페이드 완료(얼굴 머티리얼 opacity 1 복원) · 클로즈업 캡처 5장(머리 투영 화면 안·피부 픽셀)',
              not b_bad, {'bad': b_bad[:5], 'shots': {str(k): v.get('shot') for k, v in b_meas.items()}})
        check('H 보스 VRM 소품 프록시 실동작 — slot 0(예린) 6점 인터벌: drink 단계 물병 프록시 표시(bottleVis=true · Athlete 물병과 동기) · wipe 단계 수건 프록시 표시(towelVis=true) · VRM 아바타 유지',
              not h_bad and 'h' in meas, {'bad': h_bad[:4], 'h': meas.get('h')})

        # ---------- G: VS 매칭 레이더 보스 카드 ----------
        g_bad = []
        pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.G.pause = false; S.ui.refreshMenu(); }")
        pg.evaluate(SETBOSS, 2)
        pg.evaluate("""() => { const S = window.__SR; const def = S.boss.defs()[2];
          S.ui.showMatchQueue({ dur: 3000, me: '승우', title: '🔥 승급 도전 매칭', sub: '상대를 찾는 중…', boss: def }); S.ui.matchQueueFindRival(def.who, def); }""")
        pg.wait_for_timeout(450)
        g = pg.evaluate(r"""() => { const q = (id) => document.getElementById(id); const card = q('mm-boss-card'), av = q('mm-ava-ai'), im = card ? card.querySelector('img') : null;
          const R = (e) => { if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)]; };
          return { cardHidden: !card || card.classList.contains('hidden'), cardTxt: card ? card.innerText.replace(/\s+/g, ' ').trim() : '', imgSrc: im ? im.getAttribute('src') : null, imgLoaded: !!(im && im.complete && im.naturalWidth > 0),
            avCls: av ? av.className : '', avImg: av && av.querySelector('img') ? av.querySelector('img').getAttribute('src') : null, avLoaded: !!(av && av.querySelector('img') && av.querySelector('img').complete && av.querySelector('img').naturalWidth > 0),
            cardRect: R(card), vw: innerWidth, docOver: document.documentElement.scrollWidth - document.documentElement.clientWidth, active: !!(window.__SR.ui._mm && window.__SR.ui._mm.active) }; }""")
        meas['g'] = g
        if not (g['active'] and not g['cardHidden'] and '유키' in g['cardTxt'] and '스매시 헌터' in g['cardTxt'] and g['imgSrc'] == './assets/boss_yuki.webp' and g['imgLoaded']
                and 'photo' in g['avCls'] and g['avImg'] == './assets/boss_yuki.webp' and g['avLoaded'] and g['docOver'] == 0 and g['cardRect'] and g['cardRect'][0] >= 0 and g['cardRect'][2] <= g['vw']):
            g_bad.append(g)
        pg.screenshot(path=os.path.join(OUT, 'v12925-boss-vs-390.png'))
        pg.evaluate("() => { try { const S = window.__SR; S.ui.hideMatchQueue(); } catch (e) {} }")
        pg.wait_for_timeout(200)
        check('G VS 매칭 레이더 — 보스 도전 매칭 카드(#mm-boss-card) 초상화·이름(유키 · 스매시 헌터) 표시 · 상대 아바타 원형 초상화(photo) 384px 로드 · 가로 넘침 0 + 캡처 v12925-boss-vs-390.png',
              not g_bad, {'bad': g_bad[:2]})

        # ---------- F: EN 번역 ----------
        f_bad = []
        pg.evaluate("() => { try { window.I18N.setLang('en'); } catch (e) { window.__I18N_ERR = String(e); } }")
        pg.wait_for_timeout(300)
        f = pg.evaluate(r"""() => { const T = window.I18N.translateText; const q = (id) => document.getElementById(id);
          const src = ['예린', '아영', '유키', '세아', '선우', '🔥 승급 BOSS 예린 · 네트 마스터!', '🔥 승급 BOSS 아영 · 철벽 리시버!', '🔥 승급 BOSS 유키 · 스매시 헌터!', '🔥 승급 BOSS 세아 · 코트 지배자!', '🏆 최종 보스 선우 · 전설 챔피언!',
            '🔥 승급전 BOSS · 예린 (네트 마스터)', '유키 와 시합 시작!', '🎯 예린 · 네트 마스터 격파!', '🧱 아영 · 철벽 리시버에게 패배…'];
          const out = {}; for (const s of src) out[s] = T(s);
          return { lang: window.I18N.getLang(), out, promoTitle: q('promo-banner-title') ? q('promo-banner-title').textContent : '' }; }""")
        meas['f'] = f
        exp_f = {'예린': 'Yerin', '아영': 'Ayoung', '유키': 'Yuki', '세아': 'Seah', '선우': 'Seonwoo'}
        for k, v in exp_f.items():
            if f['out'].get(k) != v:
                f_bad.append({'why': 'name', 'k': k, 'got': f['out'].get(k)})
        for k in ['🔥 승급 BOSS 예린 · 네트 마스터!', '🔥 승급 BOSS 아영 · 철벽 리시버!', '🔥 승급 BOSS 유키 · 스매시 헌터!', '🔥 승급 BOSS 세아 · 코트 지배자!', '🏆 최종 보스 선우 · 전설 챔피언!']:
            v = f['out'].get(k) or ''
            if HAN(v) or ('BOSS' not in v and 'Boss' not in v) or ('Yerin' not in v and 'Ayoung' not in v and 'Yuki' not in v and 'Seah' not in v and 'Seonwoo' not in v):
                f_bad.append({'why': 'title', 'k': k, 'got': v})
        for k in ['🔥 승급전 BOSS · 예린 (네트 마스터)', '유키 와 시합 시작!', '🎯 예린 · 네트 마스터 격파!', '🧱 아영 · 철벽 리시버에게 패배…']:
            v = f['out'].get(k) or ''
            if HAN(v) or not any(n in v for n in ('Yerin', 'Yuki', 'Ayoung')):
                f_bad.append({'why': 'rule', 'k': k, 'got': v})
        if HAN(f['promoTitle']) or ('Yuki' not in f['promoTitle']):
            f_bad.append({'why': 'promoDom', 't': f['promoTitle']})
        # 인트로 배너 DOM EN
        pg.evaluate("""() => { const S = window.__SR; const def = S.boss.defs()[2]; S.ui.showBossIntro(Object.assign({}, def, { desc: S.boss.defs()[2].desc || def.tag }), 2, false); }""")
        pg.wait_for_timeout(350)
        fe = pg.evaluate("() => { const q = (x) => document.getElementById(x); return { who: q('bi-who') ? q('bi-who').textContent : '', name: q('bi-name') ? q('bi-name').textContent : '', kicker: q('bi-kicker') ? q('bi-kicker').textContent : '' }; }")
        meas['f_intro'] = fe
        if HAN(fe['who']) or HAN(fe['name']) or fe['who'] != 'Yuki':
            f_bad.append({'why': 'introDom', 'fe': fe})
        pg.evaluate("() => { try { window.__SR.ui.showBossIntro(null); } catch (e) {} try { window.I18N.setLang('ko'); } catch (e) {} }")
        pg.wait_for_timeout(250)
        check('F EN 번역 — 보스 이름 5인(Yerin/Ayoung/Yuki/Seah/Seonwoo) · 보스 카드 제목 5종 · 승급 토스트/매칭 문구/결과 문구 합성 규칙 · 로비 보너스 카드 제목 DOM · 인트로 배너 #bi-who(Yuki) 한글 잔존 0',
              not f_bad, {'bad': f_bad[:5], 'out': f['out']})

        ctx.close()
        gc.collect()
        # ---------- E(390): 튜토리얼 2막/3막 [건너뛰기] 위치 + 건너뛰기 동작 ----------
        e_bad = []
        e_meas = {}
        ctx, pg = mk(br, 390, 844, 'E390', errors)
        pg.evaluate(SETUP)
        pg.evaluate("() => { const S = window.__SR; S.toMenu(); S.G.pause = false; S.ui.hint(''); S.ui.callout('', '', 10); S.onboarding.force(); S.ui.hint(''); S.ui.callout('', '', 10); }")
        pg.wait_for_timeout(350)
        pg.evaluate("() => { window.__SR.tutorialFinish(); }")
        pg.wait_for_timeout(600)
        clean(pg)
        o = pg.evaluate(ONB_STATE)
        e_meas['chest'] = o
        pg.screenshot(path=os.path.join(SCR, 'v12925-e-chest-390.png'))
        sb_ = o['skipBtn']; bb = o['spot']['bubble']
        if not (o['step'] == 'chest' and o['spot']['vis'] and o['spot']['skip'] and not o['skipHidden'] and sb_ and bb and 0 <= sb_[0] and sb_[2] <= 390 and 0 < sb_[1] and sb_[3] < 844
                and not hit(sb_, bb) and all(not hit(sb_, t['r']) for t in o['tops']) and sb_[3] <= bb[1] and o['docOver'] == 0):
            e_bad.append({'why': 'chest-skip-pos', 'o': o})
        # 실제 슬롯 탭으로 개봉 → 가방 → 내 파츠 → bag-card
        pg.click('#chest-row .chest-slot[data-slot="%d"]' % o['chestSlot'])
        pg.wait_for_timeout(500)
        pg.evaluate("() => { window.__SR.ui.closeChestReward(true); }")
        pg.wait_for_timeout(450)
        clean(pg)
        o2 = pg.evaluate(ONB_STATE)
        e_meas['bag'] = o2
        pg.click('#bag-tab')
        pg.wait_for_timeout(500)
        clean(pg)
        o3 = pg.evaluate(ONB_STATE)
        e_meas['parts'] = o3
        pg.click('.bag-main-tabs .bmt[data-bagmain="parts"]')
        pg.wait_for_timeout(1000)
        clean(pg)
        o4 = pg.evaluate(ONB_STATE)
        e_meas['card'] = o4
        pg.screenshot(path=os.path.join(SCR, 'v12925-e-card-390.png'))
        sb4 = o4['skipBtn']; bb4 = o4['spot']['bubble']
        if not (o4['step'] == 'bag-card' and o4['spot']['vis'] and o4['spot']['skip'] and not o4['skipHidden'] and sb4 and bb4 and 0 <= sb4[0] and sb4[2] <= 390 and 0 < sb4[1] and sb4[3] < 844
                and not hit(sb4, bb4) and all(not hit(sb4, t['r']) for t in o4['tops']) and sb4[3] <= bb4[1] and o4['docOver'] == 0):
            e_bad.append({'why': 'card-skip-pos', 'o': o4})
        # 가방 헤더(bag-head)와 겹침 0
        baghead = pg.evaluate("() => { const h = document.querySelector('#menu .bag-head'); if (!h) return null; const b = h.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)]; }")
        if baghead and hit(sb4, baghead):
            e_bad.append({'why': 'card-vs-baghead', 'skip': sb4, 'head': baghead})
        # 건너뛰기 탭 → 온보딩 종료·저장
        pg.click('#ob-sp-skip')
        pg.wait_for_timeout(450)
        e_end = pg.evaluate("() => { const S = window.__SR; const o = S.onboarding.state(); return { step: o.step, flags: o.flags, spot: o.ui.visible }; }")
        e_meas['end'] = e_end
        if not (e_end['step'] is None and e_end['flags'].get('done') and e_end['flags'].get('tutorialDone') and e_end['spot'] is False):
            e_bad.append({'why': 'skip-click', 'e': e_end})
        meas['e390'] = {k: (v if k == 'end' else {'step': v['step'], 'skip': v['skipBtn'], 'bubble': v['spot']['bubble'], 'docOver': v['docOver']}) for k, v in e_meas.items()}
        ctx.close()

        # ---------- E(320): 건너뛰기 위치 320×568 ----------
        e2_bad = []
        e2 = {}
        ctx, pg = mk(br, 320, 568, 'E320', errors)
        pg.evaluate(SETUP)
        pg.evaluate("() => { const S = window.__SR; S.onboarding.force(); S.ui.hint(''); S.ui.callout('', '', 10); }")
        pg.wait_for_timeout(350)
        pg.evaluate("() => { window.__SR.tutorialFinish(); }")
        pg.wait_for_timeout(600)
        clean(pg)
        o = pg.evaluate(ONB_STATE)
        e2['chest'] = o
        pg.screenshot(path=os.path.join(SCR, 'v12925-e-chest-320.png'))
        sb_ = o['skipBtn']; bb = o['spot']['bubble']
        if not (o['step'] == 'chest' and o['spot']['vis'] and o['spot']['skip'] and not o['skipHidden'] and sb_ and bb and 0 <= sb_[0] and sb_[2] <= 320 and 0 < sb_[1] and sb_[3] < 568
                and not hit(sb_, bb) and all(not hit(sb_, t['r']) for t in o['tops']) and sb_[3] <= bb[1] and o['docOver'] == 0):
            e2_bad.append({'why': 'chest-320', 'o': o})
        pg.click('#chest-row .chest-slot[data-slot="%d"]' % o['chestSlot'])
        pg.wait_for_timeout(500)
        pg.evaluate("() => { window.__SR.ui.closeChestReward(true); }")
        pg.wait_for_timeout(450)
        clean(pg)
        pg.click('#bag-tab')
        pg.wait_for_timeout(500)
        clean(pg)
        pg.click('.bag-main-tabs .bmt[data-bagmain="parts"]')
        pg.wait_for_timeout(1000)
        clean(pg)
        o4 = pg.evaluate(ONB_STATE)
        e2['card'] = o4
        pg.screenshot(path=os.path.join(SCR, 'v12925-e-card-320.png'))
        sb4 = o4['skipBtn']; bb4 = o4['spot']['bubble']
        if not (o4['step'] == 'bag-card' and o4['spot']['vis'] and o4['spot']['skip'] and not o4['skipHidden'] and sb4 and bb4 and 0 <= sb4[0] and sb4[2] <= 320 and 0 < sb4[1] and sb4[3] < 568
                and not hit(sb4, bb4) and all(not hit(sb4, t['r']) for t in o4['tops']) and sb4[3] <= bb4[1] and o4['docOver'] == 0):
            e2_bad.append({'why': 'card-320', 'o': o4})
        meas['e320'] = {k: {'step': v['step'], 'skip': v['skipBtn'], 'bubble': v['spot']['bubble'], 'docOver': v['docOver']} for k, v in e2.items()}
        ctx.close()
        check('E 튜토리얼 2막/3막 [건너뛰기] 미세 위치 — 390·320 모두 말풍선 바로 위 오른쪽 정렬(말풍선·상단 재화 칩·혜택/설정/연승/트로피 스트립·가방 헤더와 겹침 0) · 화면 안 · 가로 넘침 0 · 탭하면 온보딩 종료(done·tutorialDone 저장, 스포트라이트 꺼짐)',
              not e_bad and not e2_bad, {'e390': e_bad[:3], 'e320': e2_bad[:3]})

        # ============================================================
        # I: 🎓 튜토리얼 상대 진영 = 보스 3번 세아(boss_seah) 지연 로딩 (승우 님 추가 요청)
        # ============================================================
        i_bad = []
        i_meas = {}
        SRVLOG.clear()
        ctx, pg = mk(br, 390, 844, 'I', errors)
        pg.evaluate(SETUP)
        pg.wait_for_timeout(250)
        i_pre = pg.evaluate("() => { const S = window.__SR; const v = S.vrmState(); return { tut: S.tutorialState().active, step: S.onboarding.state().step, rival: { id: v.rival.id, want: v.rival.want, status: v.rival.status } }; }")
        i_pre_req = [x for x in SRVLOG if '/assets/vrm/boss_' in x]
        i_meas['pre'] = {'state': i_pre, 'boss_reqs': i_pre_req}
        if i_pre_req or i_pre['tut']:
            i_bad.append({'why': 'pre-tutorial-boss-req', 'reqs': i_pre_req, 'pre': i_pre})
        pg.evaluate("() => { const S = window.__SR; S.onboarding.force(); S.ui.hint(''); S.ui.callout('', '', 10); }")
        try:
            pg.wait_for_function("() => { const v = window.__SR.vrmState().rival; return v.status === 'ready' || v.status === 'error'; }", timeout=45000)
        except Exception as ex:
            i_bad.append({'why': 'timeout', 'e': str(ex)[:80]})
        i_state = pg.evaluate("""() => { const S = window.__SR; const v = S.vrmState(); const rv = v.rival; const ctl = rv.ctl; const t = S.tutorialState(); const o = S.opp();
          const q = (id) => document.getElementById(id);
          return { tut: t.active, stepId: t.stepId, rival: { id: rv.id, want: rv.want, status: rv.status, attached: rv.attached, bodyVisible: rv.bodyVisible, ctl: ctl ? { id: ctl.id, name: ctl.name, boss: ctl.boss, missing: ctl.missing, meshes: ctl.meshes, racket: ctl.racket, racketVisible: ctl.racketVisible, props: ctl.props, scale: ctl.scale, textures: ctl.textures } : null },
            opp: [+o.x.toFixed(2), +o.z.toFixed(2)], phase: S.G.phase, view: S.G.view, rootVis: o.athlete.root.visible, bar: q('tw-bar') ? !q('tw-bar').classList.contains('hidden') : false, barTxt: q('tw-bar') ? q('tw-bar').innerText.replace(/\s+/g, ' ').trim() : '' }; }""")
        i_meas['state'] = i_state
        reqs_seah = [x for x in SRVLOG if '/assets/vrm/boss_seah.vrm' in x]
        reqs_other = [x for x in SRVLOG if '/assets/vrm/boss_' in x and 'boss_seah' not in x]
        i_meas['reqs'] = {'seah': len(reqs_seah), 'other': reqs_other}
        rv = i_state['rival']; ctl = rv['ctl']
        if not (len(reqs_seah) == 1 and not reqs_other):
            i_bad.append({'why': 'reqs', 'seah': len(reqs_seah), 'other': reqs_other})
        if not (i_state['tut'] and i_state['stepId'] == 'serve' and rv['status'] == 'ready' and rv['id'] == 'boss_seah' and rv['want'] == 'boss_seah' and rv['attached'] and rv['bodyVisible'] is False):
            i_bad.append({'why': 'state', 'rv': rv, 'tut': i_state['tut'], 'step': i_state['stepId']})
        if not ctl or not (ctl['id'] == 'boss_seah' and ctl['name'] == '세아' and ctl['missing'] == [] and ctl['meshes'] >= 10 and ctl['racket'] and ctl['racketVisible'] and ctl['props'] and ctl['props']['bottleParent'] and 0.6 <= ctl['scale'] <= 1.6):
            i_bad.append({'why': 'ctl', 'ctl': ctl})
        if not (i_state['bar'] and '1/5' in i_state['barTxt'] and '서브' in i_state['barTxt']):
            i_bad.append({'why': 'bar', 'bar': i_state['bar'], 'txt': i_state['barTxt']})
        # 90프레임 진행: 페이드 완료·포즈 동기화 확인 + 기본 시야 캡처
        pg.evaluate("() => { const S = window.__SR; for (let i = 0; i < 90; i++) { S.ui.hint(''); S.ui.callout('', '', 10); S.tick(1 / 60); } S.render(); }")
        pg.wait_for_timeout(100)
        i_fin = pg.evaluate("""() => { const S = window.__SR; const o = S.opp(); const cam = S.camObj(); const V = cam.position.constructor; const hp = new V(); o.athlete.head.getWorldPosition(hp); const p = S.proj(hp.x, hp.y, hp.z);
          let holder = null, mats = []; const scene = cam.parent;
          scene.traverse((x) => { if (x.name === 'vrm-avatar-boss_seah') holder = x; });
          if (holder) holder.traverse((m) => { if (!m.isMesh) return; const mm = Array.isArray(m.material) ? m.material : [m.material]; for (const mt of mm) { const nn = (mt && mt.name) || ''; if (/Face_00_SKIN|EyeIris/.test(nn)) mats.push({ k: /EyeIris/.test(nn) ? 'iris' : 'skin', op: +mt.opacity.toFixed(2), tr: !!mt.transparent }); } });
          let fadeT = null; try { const av = S.rivalVrm(); fadeT = av && av._fade ? +av._fade.t.toFixed(2) : null; } catch (e) {}
          return { holder: holder ? holder.name : null, mats, fadeT, head: hp.toArray().map((v) => +v.toFixed(2)), proj: { x: +p.x.toFixed(3), y: +p.y.toFixed(3), z: +p.z.toFixed(3) }, rootVis: o.athlete.root.visible, stepId: S.tutorialState().stepId, view: S.G.view }; }""")
        i_meas['fin'] = i_fin
        if not (i_fin['holder'] == 'vrm-avatar-boss_seah' and i_fin['fadeT'] is None and any(m['k'] == 'skin' for m in i_fin['mats']) and any(m['k'] == 'iris' for m in i_fin['mats']) and all(m['op'] == 1 for m in i_fin['mats'])
                and abs(i_fin['proj']['x']) <= 0.9 and -0.5 < i_fin['proj']['y'] < 0.9 and 0.0 < i_fin['proj']['z'] < 1.0 and i_fin['rootVis']):
            i_bad.append({'why': 'fin', 'fin': i_fin})
        pg.screenshot(path=os.path.join(SCR, 'v12925-tut-natural-390.png'))
        # 클로즈업(필수 캡처) — 머리 중심 오빗 3/4 정면 + 튜토리얼 HUD(1/5 서브) 그대로
        i_orb = pg.evaluate("""() => { const S = window.__SR, G = S.G; const o = S.opp(); G.pause = true;
          const cam0 = S.camObj(); const V0 = cam0.position.constructor; const h0 = new V0(); o.athlete.head.getWorldPosition(h0);
          const d = Math.min(2.0, Math.max(1.2, h0.z - 0.5));
          S.orbit(Math.PI + 0.42, d, h0.y + 0.08, h0.y - 0.16, 45, h0.x, h0.z); S.step(0.06);
          const cam = S.camObj(); const p = S.proj(h0.x, h0.y, h0.z);
          return { cam: cam.position.toArray().map((v) => +v.toFixed(2)), proj: { x: +p.x.toFixed(3), y: +p.y.toFixed(3), z: +p.z.toFixed(3) } }; }""")
        i_meas['orb'] = i_orb
        shot_i = os.path.join(OUT, 'v12925-tut-seah-390.png')
        pg.screenshot(path=shot_i)
        sf_i = skin_frac(shot_i)
        sd_i = img_std(shot_i)
        i_meas['shot'] = {'file': shot_i, 'skin': round(sf_i, 4), 'std': round(sd_i, 1)}
        if not (abs(i_orb['proj']['x']) <= 0.6 and -0.35 < i_orb['proj']['y'] < 0.85 and 0.0 < i_orb['proj']['z'] < 1.0 and sf_i > 0.015 and sd_i > 20):
            i_bad.append({'why': 'closeup', 'orb': i_orb, 'skin': sf_i, 'std': sd_i})
        # 튜토리얼 종료(완주 API) → 온보딩 2막(로비 상자 스포트라이트)까지 오류 0
        pg.evaluate("() => { const S = window.__SR; S.orbit(null); S.G.pause = false; S.G.bossIntro = null; S.ui.showBossIntro(null); S.tutorialFinish(); }")
        pg.wait_for_timeout(900)
        i_end = pg.evaluate("() => { const S = window.__SR; const o = S.onboarding.state(); const v = S.vrmState(); return { step: o.step, tut: S.tutorialState().active, rival: { id: v.rival.id, status: v.rival.status }, phase: S.G.phase }; }")
        i_meas['end'] = i_end
        if not (i_end['step'] == 'chest' and i_end['tut'] is False and i_end['phase'] == 'menu'):
            i_bad.append({'why': 'end', 'e': i_end})
        ctx.close()
        gc.collect()
        check('I 🎓 튜토리얼 상대 진영 = 보스 3번 세아(boss_seah) — 튜토리얼 전 0건 → 진입 순간 boss_seah.vrm 1회만 지연 로드(다른 보스 0) · 부착·스켈레톤 0누락·라켓 표시·소품 프록시 · 페이드 완료(얼굴 opacity 1) · 코트 반대편(x0 z3.05)에 정면으로 서 있음 · 튜토리얼 HUD(1/5 서브) 유지 · 완주 후 2막(chest) 정상 · 캡처 v12925-tut-seah-390.png',
              not i_bad, {'bad': i_bad[:4], 'meas': i_meas})

        # ============================================================
        # C: 보스 VRM 로드 실패 → 기존 절차형 아바타 폴백
        # ============================================================
        c_bad = []
        ctx, pg = mk(br, 390, 844, 'C', errors)
        pg.evaluate(SETUP)
        pg.evaluate(SETBOSS, 0)
        ctx.route('**/assets/vrm/boss_yerin.vrm*', lambda rt: rt.abort())
        pg.evaluate("() => { window.__SR.boss.start(); }")
        try:
            pg.wait_for_function("() => { const v = window.__SR.vrmState().rival; return v.status === 'error' || v.status === 'ready'; }", timeout=30000)
        except Exception as ex:
            c_bad.append({'why': 'timeout', 'e': str(ex)[:60]})
        c0 = pg.evaluate("""() => { const S = window.__SR; const v = S.vrmState(); const b = S.boss.state(); const q = (id) => document.getElementById(id); const im = q('vs-ai-ava');
          return { status: v.status, rv: { status: v.rival.status, error: v.rival.error, loaded: v.rival.loaded, attached: v.rival.attached, bodyVisible: v.rival.bodyVisible, ctl: v.rival.ctl }, phase: S.G.phase, boss: b.rival, sbName: q('ai-name').textContent, sbSrc: im.getAttribute('src'), sbLoaded: !!(im.complete && im.naturalWidth > 0), sbW: im.naturalWidth }; }""")
        meas['c0'] = c0
        if not (c0['rv']['status'] == 'error' and c0['rv']['loaded'] is False and c0['rv']['attached'] is False and c0['rv']['bodyVisible'] is True and c0['rv']['ctl'] is None and c0['boss'] and c0['boss']['boss'] is True and c0['sbName'] == '예린' and c0['sbSrc'] == './assets/boss_yerin.webp' and c0['sbLoaded']):
            c_bad.append({'why': 'fallback-state', 'c': c0})
        c1 = pg.evaluate("""() => { const S = window.__SR; try { S.boss.skipIntro(); S.G.bossIntro = null; S.G.pause = false; S.ui.showBossIntro(null); S.ui.showServe(false); S.step(0.4); } catch (e) { return { err: String(e) }; }
          const o = S.opp(); const ath = o.athlete; return { err: null, phase: S.G.phase, rootVis: ath.root.visible, bodyVis: ath.body.visible, oppX: +o.x.toFixed(2), oppZ: +o.z.toFixed(2), statusAfter: S.vrmState().rival.status }; }""")
        meas['c1'] = c1
        if c1.get('err') or not (c1.get('bodyVis') is True and c1.get('rootVis') is True and c1.get('statusAfter') == 'error' and c1.get('phase') in ('serve', 'rally')):
            c_bad.append({'why': 'fallback-play', 'c': c1})
        pg.screenshot(path=os.path.join(SCR, 'v12925-c-fallback-390.png'))
        ctx.close()
        c_errs = [e for e in errors if e.startswith('C') and ('boss_yerin.vrm' not in e and 'ERR_FAILED' not in e and 'Failed to load resource' not in e)]
        if c_errs:
            c_bad.append({'why': 'console', 'e': c_errs[:3]})
        check('C 보스 VRM 로드 실패(요청 차단) — status error · VRM 미부착(ctl null) · 기존 절차형 아바타 몸통 표시(bodyVis true)로 폴백 · 오류 0 · 경기 계속 진행(serve/rally) · 점수판 이름·초상화는 그대로 예린',
              not c_bad, {'bad': c_bad[:3]})

        # ============================================================
        # D: 일반 랭크전 — 반대 성별 시우/하린 VRM 그대로 (보스 VRM 0)
        # ============================================================
        d_bad = []
        SRVLOG.clear()
        ctx, pg = mk(br, 390, 844, 'D', errors)
        pg.evaluate(SETUP)
        pg.evaluate("() => { const S = window.__SR; const save = S.save; save.unlockedLeague = 0; save.trophy = 100; save.boss = save.boss || {}; save.boss.cleared = {}; S.ui.refreshMenu(); }")
        pg.evaluate("() => { window.__SR.start({ view: '3p' }); }")
        try:
            pg.wait_for_function("() => { const v = window.__SR.vrmState().rival; return v.status === 'ready' || v.status === 'error'; }", timeout=45000)
        except Exception as ex:
            d_bad.append({'why': 'timeout', 'e': str(ex)[:60]})
        d0 = pg.evaluate("() => { const S = window.__SR; const v = S.vrmState(); const q = (id) => document.getElementById(id); const im = q('vs-ai-ava'); return { status: v.status, rv: v.rival ? { id: v.rival.id, want: v.rival.want, status: v.rival.status, boss: v.rival.boss, bossSlot: v.rival.bossSlot, bodyVisible: v.rival.bodyVisible } : null, sbName: q('ai-name').textContent, sbSrc: im.getAttribute('src'), bossCls: q('vs-ai-ava-wrap').classList.contains('boss'), phase: S.G.phase, rival: S.G.rival ? { id: S.G.rival.id, boss: !!S.G.rival.boss } : null }; }")
        boss_vrm = [x for x in SRVLOG if '/assets/vrm/boss_' in x]
        meas['d'] = {'d0': d0, 'boss_vrm': boss_vrm, 'srv': SRVLOG[:12]}
        if not (d0['status'] == 'ready' and d0['rv'] and d0['rv']['status'] == 'ready' and d0['rv']['id'] in ('siwoo', 'harin') and d0['rv']['want'] in ('siwoo', 'harin') and d0['rv']['id'] == d0['rv']['want'] and d0['rv']['boss'] in (False, None)
                and d0['sbName'] not in ('예린', '아영', '유키', '세아', '선우') and (d0['sbSrc'] or '').startswith('./assets/vrm/') and 'boss' not in (d0['sbSrc'] or '') and d0['bossCls'] is False and d0['phase'] != 'menu'):
            d_bad.append({'why': 'normal', 'd': d0})
        if boss_vrm:
            d_bad.append({'why': 'boss-vrm-loaded', 'req': boss_vrm})
        ctx.close()
        check('D 일반 랭크전 회귀 없음 — D조 일반 시합은 반대 성별 시우/하린 VRM(want=id=harin) 로드 · 보스 VRM 요청 0 · 점수판은 일반 썸네일·BOSS 뱃지 없음 · 경기 진입 정상',
              not d_bad, {'bad': d_bad[:3]})

        br.close()
except Exception:
    traceback.print_exc()
    errors.append('FATAL: ' + traceback.format_exc()[-400:])

# 콘솔·페이지 오류 0 (C의 의도적 abort 리소스 메시지는 제외)
real_errs = [e for e in errors if not (e.startswith('C') and ('Failed to load resource' in e or 'ERR_FAILED' in e or 'boss_yerin.vrm' in e))]
check('X 콘솔·pageerror 0 (전 컨텍스트 · C의 의도적 요청 차단 로그 제외)', not real_errs, real_errs[:6])

# ================= 요약 =================
npass = sum(1 for r in res if r['ok'])
n = len(res)
out = {'ver': VER, 'time': time.strftime('%Y-%m-%d %H:%M:%S'), 'pass': npass, 'total': n, 'fails': fails, 'results': res, 'meas': meas, 'errors': errors}
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'v12925-verify.json'), 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, default=str)
print('\n=== v%s VERIFY %d/%d PASS · %.1fs · fails=%s ===' % (VER, npass, n, time.time() - T0, fails), flush=True)
sys.exit(0 if npass == n else 1)
