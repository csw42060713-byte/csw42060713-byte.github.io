# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.21 — 출시 전 최종 미세 마감 점검.

  · EN 복수형/문구 마감 (# hits/# wins/# days/# coins/# shards/# boxes … 단수형) + 전술 미션 · 3D 뷰어 스킨 설명/힌트 EN
  · 사운드 실측(OfflineAudioContext) — 피크 > 1.0 클리핑 0 · 최악 겹침 피크 · AudioContext 미언락 안전
  · 인게임 HUD · 결과 화면 390/320 EN/KO — 잔존 한국어 0 · 넘침/겹침/잘림 0 · 320 결과 스크롤 상세 도달
  · 첫 로딩 리소스 — sw 프리캐시 누락 0 · index/css 경로 0 · 번들 크기 · privacy.html(양쪽 배포·불꽃민턴·메일·한/영·버전)
  · 버전 1.29.21 통일 · static_scan_12913(흡수 0·구문 0·미선언 0) · 밸런스 파일 무변경(버전 문자열 제외)

  실행: python3 test/verify-v12921.py
"""
import http.server
import json
import os
import re
import socketserver
import subprocess
import sys
import threading
import time
import traceback

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import static_scan_12913 as SC

DIR = '/workspace/work/court-smash-dist'
SRC = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
REPO = '/workspace/work/badminton-rally-3d'
COURT = os.path.join(REPO, 'court-smash')
PORT = 9831
OUT = '/workspace/downloads'
SCR = '/workspace/work/scratch12921'
os.makedirs(SCR, exist_ok=True)
EXE = '/workspace/tmp/chrome159/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = ('/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu:'
       '/workspace/tmp/syslibs/usr/lib/x86_64-linux-gnu:'
       '/workspace/tmp/deblibs2/usr/lib/x86_64-linux-gnu')
EXT = ('google-analytics', 'googletag', 'fonts.g', 'jsdelivr')
socketserver.ThreadingTCPServer.allow_reuse_address = True


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


threading.Thread(target=Srv(('127.0.0.1', PORT), lambda *a, **k: Q(*a, directory=DIR, **k)).serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/?v12921=%d&onboard=0&test=1' % (PORT, int(time.time()))
VER = '1.29.21'
PREV = '1.29.20'
BASE_COMMIT = 'b06fb67'
res, fails = [], []
T0 = time.time()


def check(name, ok, detail=None):
    res.append({'name': name, 'ok': bool(ok), 'detail': detail})
    if not ok:
        fails.append(name[:100])
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + json.dumps(detail, ensure_ascii=False, default=str)[:1800]), flush=True)


def ERG(errs):
    return [e for e in errs if 'VALIDATE_STATUS' not in e and 'favicon' not in e and 'ReadPixels' not in e
            and 'GL Driver' not in e and 'KHR_parallel' not in e]


def read(p):
    return open(p, encoding='utf-8', errors='ignore').read()


def gitshow(path):
    return subprocess.check_output(['git', '-C', REPO, 'show', BASE_COMMIT + ':' + path]).decode('utf-8', 'replace')


# ================= Z static =================
src = {n: read(os.path.join(SRC, n)) for n in ['js/ui.js', 'js/i18n.js', 'js/main.js', 'js/card.js', 'js/config.js', 'js/viewer.js', 'js/audio.js',
                                                 'css/style.css', 'index.html', 'sw.js', 'privacy.html', 'package.json']}
appmin = read(os.path.join(DIR, 'js/app.min.js'))
i18nmin = read(os.path.join(DIR, 'js/i18n.min.js'))
cssmin = read(os.path.join(DIR, 'css/style.min.css'))
swmin = read(os.path.join(DIR, 'sw.js'))
court_priv = read(os.path.join(COURT, 'privacy.html'))

z1_files = [os.path.join(SRC, 'package.json'), os.path.join(SRC, 'index.html'), os.path.join(SRC, 'sw.js'), os.path.join(SRC, 'privacy.html'),
            os.path.join(COURT, 'index.html'), os.path.join(COURT, 'sw.js'), os.path.join(COURT, 'privacy.html'),
            os.path.join(DIR, 'index.html'), os.path.join(DIR, 'sw.js'), os.path.join(DIR, 'privacy.html')]
z1 = (all(VER in read(p) for p in z1_files)
      and ("const APP_VER = '%s'" % VER) in src['js/main.js'] and ('?v=' + VER) in src['js/main.js']
      and ('?v=' + PREV) not in src['js/main.js'] and PREV not in read(os.path.join(DIR, 'index.html'))
      and PREV not in appmin and PREV not in i18nmin and PREV not in src['privacy.html']
      and ("const VERSION = '%s'" % VER) in swmin and ("const VERSION = '%s'" % VER) in src['sw.js']
      and "const CACHE_PREFIX = 'court-smash-standalone-';" in swmin
      and src['privacy.html'] == court_priv == read(os.path.join(DIR, 'privacy.html'))
      and "const APP_VER = '%s'" % PREV not in src['js/main.js'])
check('Z1 버전 1.29.21 통일 — APP_VER/package/?v=/sw VERSION/privacy(원본·court-smash·dist 3곳 동일) · dist index/app.min/i18n.min에 1.29.20 잔존 0 · standalone SW 캐시 접두사 유지', z1)

jsfiles = sorted(os.path.join(SRC, 'js', f) for f in os.listdir(os.path.join(SRC, 'js')) if f.endswith('.js'))
sc_c = SC.scan_comments(jsfiles)
sc_s = SC.scan_syntax(jsfiles)
sc_e = SC.scan_esbuild(jsfiles)
sc_u = SC.scan_undeclared(jsfiles)
ok_scan = (len(jsfiles) == 29 and sc_c['comments'] > 5300 and sc_c['hits'] == [] and sc_s == [] and sc_e == [] and sc_u == {})
check('Z2 static_scan_12913 전수 스캔 — js/*.js %d개 · 주석 %d개 흡수 0 · esprima+esbuild 구문 오류 0 · 미선언 식별자(ReferenceError 후보) 0' % (len(jsfiles), sc_c['comments']),
      ok_scan, {'hits': sc_c['hits'][:4], 'syntax': sc_s[:3], 'esbuild': sc_e[:2], 'undecl': sc_u})

# Z3 밸런스·핵심 파일 무변경: i18n.js · card.js 외에는 버전 문자열만 다름(v1.29.20 b06fb67 대비)
changed_other = []
for f in ['js/ai.js', 'js/athlete.js', 'js/config.js', 'js/court.js', 'js/effects.js', 'js/input.js', 'js/main.js', 'js/online.js',
          'js/physics.js', 'js/progress.js', 'js/racket.js', 'js/rules.js', 'js/shuttle.js', 'js/store.js', 'js/ui.js', 'js/viewer.js',
          'css/style.css', 'index.html', 'sw.js', 'privacy.html', 'package.json']:
    base = gitshow('badminton-rally-3d/' + f).replace(PREV, VER)
    if base != read(os.path.join(SRC, f)):
        changed_other.append(f)
i18n_changed = gitshow('badminton-rally-3d/js/i18n.js') != src['js/i18n.js']
card_changed = gitshow('badminton-rally-3d/js/card.js') != src['js/card.js']
audio_old = gitshow('badminton-rally-3d/js/audio.js').replace(PREV, VER)
audio_expected = audio_old.replace('const ceiling = c.createGain();\n    ceiling.gain.value = 0.85;', 'const ceiling = c.createGain();\n    ceiling.gain.value = 0.80;')
# audio.js 는 주석 문구(v1.29.21 실측)가 함께 바뀌므로 ceiling 값과 주석 외 코드 동일 여부는 핵심 값으로 확인
audio_ok = ('ceiling.gain.value = 0.80;' in src['js/audio.js']) and ("'use strict'" not in src['js/audio.js'])
audio_code_same = (re.sub(r'/\*.*?\*/', '', audio_old, flags=re.S).replace('ceiling.gain.value = 0.85;', 'ceiling.gain.value = 0.80;') == re.sub(r'/\*.*?\*/', '', src['js/audio.js'], flags=re.S))
check('Z3 밸런스·규칙·연출 파일 무변경 가드 — js 16 + css·index·sw·privacy·package 는 v1.29.20(b06fb67)과 버전 문자열만 다름(그 외 diff 0) · 실제 변경은 i18n.js(EN 문구) · card.js(EN 복수형) · audio.js(출력 상한 ceiling 0.85→0.80 한 줄, 그 외 코드 동일=%s)' % audio_code_same,
      not changed_other and i18n_changed and card_changed and audio_ok and audio_code_same, {'changedOther': changed_other, 'i18n': i18n_changed, 'card': card_changed, 'audio_ok': audio_ok, 'audio_code_same': audio_code_same})

# Z4 리소스 · 첫 로딩 · privacy
sw_refs = re.findall(r"'\./([^'?]+?)(?:\?[^']*)?'", swmin)
sw_missing = sorted(set(p for p in sw_refs if p and not p.endswith('/') and not os.path.exists(os.path.join(DIR, p))))
h = read(os.path.join(DIR, 'index.html'))
idx_refs = re.findall(r'(?:src|href)="\./([^"?#]+)', h)
idx_missing = sorted(set(r for r in idx_refs if not r.endswith('/') and not os.path.exists(os.path.join(DIR, r))))
css_urls = re.findall(r'url\(["\']?\.?/?([^)"\']+)', cssmin)
css_missing = []
for u in sorted(set(css_urls)):
    u = u.split('#')[0].split('?')[0]
    if u.startswith('data:') or u.startswith('http'):
        continue
    if not os.path.exists(os.path.join(DIR, u)):
        css_missing.append(u)
sz = {rel: os.path.getsize(os.path.join(DIR, rel)) for rel in ['js/app.min.js', 'js/i18n.min.js', 'css/style.min.css', 'vendor/three.module.min.js',
                                                              'assets/lobby-keyart-duo.webp', 'assets/keyart-splash.jpg', 'index.html', 'sw.js', 'privacy.html']}
priv_ok = all(x in src['privacy.html'] for x in ['불꽃민턴', 'csw42060713@gmail.com', '한국어', 'English', 'id="ko"', 'id="en"', '문서 버전 v' + VER,
                                                 'Document version:</b> v' + VER, '시행일 2027-01-01', 'Effective date:</b> January 1, 2027',
                                                 'https://csw42060713-byte.github.io/badminton-rally-3d/privacy.html',
                                                 'https://csw42060713-byte.github.io/court-smash/'])
check('Z4 첫 로딩·리소스 — sw.js 프리캐시 참조 %d개 누락 0 · index.html 참조 %d개 깨짐 0 · css url %d개 누락 0 · 키아트 lobby 130656B 유지 · 번들 app.min %.0fKB/i18n.min %.0fKB/css.min %.0fKB/three.min %.0fKB · privacy.html 양쪽 URL·불꽃민턴·메일·한/영·v%s 일치' % (
    len(set(sw_refs)), len(set(idx_refs)), len(set(css_urls)), sz['js/app.min.js'] / 1024, sz['js/i18n.min.js'] / 1024, sz['css/style.min.css'] / 1024,
    sz['vendor/three.module.min.js'] / 1024, VER),
    not sw_missing and not idx_missing and not css_missing and sz['assets/lobby-keyart-duo.webp'] == 130656 and sz['js/app.min.js'] <= 1400000
    and sz['js/i18n.min.js'] <= 185000 and sz['css/style.min.css'] <= 640000 and priv_ok,
    {'sw_missing': sw_missing[:6], 'idx_missing': idx_missing[:6], 'css_missing': css_missing[:6], 'sizes': sz, 'priv_ok': priv_ok})

z4b = ('"1.29.21"' in appmin or '1.29.21' in appmin) and ('Out · ' in i18nmin) and ('more to go' in i18nmin) and ('Element evolution' in i18nmin) \
      and ('get it from a chest to equip' in i18nmin) and ('5 clean points in a row' in i18nmin) and ('Casting…' in i18nmin) \
      and ('?v=1.29.21' in read(os.path.join(DIR, 'index.html'))) and ('1.29.20' not in i18nmin)
check('Z4b dist 번들 반영 — app.min/i18n.min에 v1.29.21 · 새 EN 문구(more to go · Out · · Element evolution · Casting… · 5 clean points in a row) 포함 · 1.29.20 잔존 0',
      z4b, {'app': ('1.29.21' in appmin), 'i18n': {k: (k in i18nmin) for k in ('more to go', 'Out · ', 'Element evolution', 'Casting…', '5 clean points in a row')}})

# 스킨 43종 desc/hint 원문 추출 (i18n 커버리지 T1용)
cfg_txt = read(os.path.join(SRC, 'js/config.js'))
_i = cfg_txt.index('export const RACKET_SKINS = [')
_j = cfg_txt.index('\n];', _i)
_skblock = cfg_txt[_i:_j]
skin_descs = re.findall(r"\bdesc:\s*'((?:[^'\\]|\\.)*)'", _skblock)
skin_hints = re.findall(r"\bhint:\s*'((?:[^'\\]|\\.)*)'", _skblock)

AUD = r"""
(rootId) => {
  const HANGUL = /[\uAC00-\uD7A3\u3130-\u318F]/;
  const hidden = (e) => { const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) < 0.05) return true; const r = e.getBoundingClientRect(); return r.width < 1 || r.height < 1; };
  const inHScroll = (e) => { let p = e.parentElement; while (p && p !== document.body) { const cs = getComputedStyle(p); if ((cs.overflowX === 'auto' || cs.overflowX === 'scroll') && p.scrollWidth > p.clientWidth + 4) return true; p = p.parentElement; } return false; };
  const srOnly = (e) => { const cs = getComputedStyle(e); return cs.position === 'absolute' && (cs.width === '1px' || cs.clip === 'rect(0px, 0px, 0px, 0px)' || cs.clipPath === 'inset(50%)') && cs.overflow === 'hidden'; };
  const DECOR = new Set(['co-rays', 'co-aura', 'co-glow', 'co-beams', 'co-teaser', 'co-aurora', 'co-dust', 'co-stage']);
  const root = rootId ? document.getElementById(rootId) : document.body;
  const out = { root: rootId || 'body', hangul: [], clip: [], overlap: [], over: [], sw: document.documentElement.scrollWidth, vw: document.documentElement.clientWidth, visible: !!(root && !hidden(root)) };
  if (!root || hidden(root)) return out;
  const all = [...root.querySelectorAll('*')].filter(e => !hidden(e));
  const seen = new Set();
  for (const e of all) {
    if (srOnly(e)) continue;
    for (const n of e.childNodes) { if (n.nodeType === 3) { const t = (n.textContent || '').trim(); if (t && HANGUL.test(t) && !seen.has(t)) { seen.add(t); out.hangul.push(t.slice(0, 70)); } } }
    if (e.children.length === 0 && (e.textContent || '').trim()) {
      const cs = getComputedStyle(e);
      if (cs.textOverflow !== 'ellipsis' && (cs.overflow !== 'visible' || cs.overflowX !== 'visible') && e.scrollWidth > e.clientWidth + 1)
        out.clip.push(((e.id || (typeof e.className === 'string' ? e.className : '') || e.tagName) + '').slice(0, 34) + ' ' + e.scrollWidth + '>' + e.clientWidth);
    }
    if (!inHScroll(e) && !DECOR.has(e.id)) {
      const r = e.getBoundingClientRect();
      if (r.right > innerWidth + 1 || r.left < -1) out.over.push(((e.id || (typeof e.className === 'string' ? e.className : '') || e.tagName) + '').slice(0, 34) + ' L' + r.left.toFixed(0) + ' R' + r.right.toFixed(0));
    }
  }
  const topAt = (e) => { const r = e.getBoundingClientRect(); const h = document.elementFromPoint(Math.round(r.left + r.width / 2), Math.round(r.top + r.height / 2)); return h && (h === e || e.contains(h)); };
  const inter = all.filter(e => e.matches && e.matches('button,a[href],input,[role=button]') && topAt(e));
  for (let i = 0; i < inter.length; i++) for (let j = i + 1; j < inter.length; j++) {
    const a = inter[i], b = inter[j]; if (a.contains(b) || b.contains(a)) continue;
    const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
    const ix = Math.min(ra.right, rb.right) - Math.max(ra.left, rb.left), iy = Math.min(ra.bottom, rb.bottom) - Math.max(ra.top, rb.top);
    if (ix > 4 && iy > 4 && ix * iy > 0.12 * Math.min(ra.width * ra.height, rb.width * rb.height))
      out.overlap.push(((a.id || a.className || a.tagName) + '').slice(0, 26) + ' X ' + ((b.id || b.className || b.tagName) + '').slice(0, 26));
  }
  out.over = out.over.slice(0, 8); out.clip = out.clip.slice(0, 8); out.overlap = out.overlap.slice(0, 8);
  return out;
}
"""

SETUP = r"""
(lang) => { const S = window.__SR; try { S.adaptive.pause(); } catch (e) {}
  S.G.pause = false; S.toMenu();
  const save = S.save; save.coins = 9000; save.keys = 5; save.trophy = 350; save.unlockedLeague = 1;
  save.flags = save.flags || {}; save.flags.tutorialDone = true; save.flags.onboardDone = true;
  save.profile.level = 46; save.skills = save.skills || { lv: {}, equipped: null };
  save.skills.lv = { gale_step: 1, flame_smash: 0, iron_defense: 0, time_freeze: 0 }; save.skills.equipped = 'gale_step';
  save.gradeShards = { n: 12, a: 6, r: 5, e: 5, l: 6, h: 2 };
  save.record = save.record || {}; save.record.wins = 12; save.record.losses = 8; save.record.bestRally = 14;
  save.chests = save.chests || {}; save.chests.slots = [null, null, null, null];
  const ps = (S.pieces && S.pieces.all ? S.pieces.all() : []).filter(p => p.skinId === 'thunderGold').slice(0, 2);
  save.skins = save.skins || { owned: [], pieces: [], equippedParts: {} }; save.skins.owned = ['thunderGold'];
  save.skins.pieces = ps.map(p => p.id); save.skins.equippedParts = {}; save.equippedSkin = '';
  save.settings.lang = lang; window.I18N.setLang(lang); S.ui.refreshMenu(); return true; }
"""

TR_CASES = [
    ("(15연승까지 1승 · 🔑+1)", "(15-win streak · 1 more to go · 🔑+1)"),
    ("연승 3 · 15연승까지 1승 · 눌러서 열쇠 보기", "Streak 3 · 15-win streak · 1 more to go · tap for keys"),
    ("🔥 현재 3연승 · 15연승까지 1승 남음 → 🔑 열쇠 +1", "🔥 Current streak 3 · 15-win streak · 1 more to go → 🔑 Key +1"),
    ("(15연승까지 14승 · 🔑+1)", "(15-win streak · 14 more to go · 🔑+1)"),
    ("전적 1승 0패 · 최장 랠리 1타", "Record 1W 0L · best rally 1"),
    ("전적 12승 8패 · 최장 랠리 14타", "Record 12W 8L · best rally 14"),
    ("최장 랠리 1타 · 다음 판엔 스매시 한 방 더!", "Longest rally: 1 · one more smash next game!"),
    ("최장 랠리 14타 · 다음 판엔 스매시 한 방 더!", "Longest rally: 14 · one more smash next game!"),
    ("최장 랠리 1타 — 드롭으로 상대 체력을 빼는 것도 좋아요", "Longest rally: 1 — drops also drain their stamina"),
    ("코스를 고루 쓰는 균형형 · 최고 시속 0km/h · 타구 1개", "Balanced all-court player · top speed 0 km/h · hits 1"),
    ("코스를 고루 쓰는 균형형 · 최고 시속 0km/h · 타구 0개", "Balanced all-court player · top speed 0 km/h · hits 0"),
    ("🔑 열쇠 1개 획득! (보유 4)", "🔑 Key +1! (owned 4)"),
    ("🔑 열쇠 3개 획득! (보유 4)", "🔑 Key +3! (owned 4)"),
    ("격파 0/5 · 칭호 1개", "Cleared 0/5 · titles 1"),
    ("격파 0/5 · 칭호 0개", "Cleared 0/5 · titles 0"),
    ("🔒 출석 1일 더 받으면 2일차 보상", "🔒 1 more attendance day to unlock Day 2"),
    ("🔒 출석 2일 더 받으면 3일차 보상", "🔒 2 more attendance days to unlock Day 3"),
    ("📅 출석 1일 더 모으면 받을 수 있어요 (현재 1일째)", "📅 Attendance days left: 1 (now on day 1)"),
    ("📅 출석 3일 더 모으면 받을 수 있어요 (현재 4일째)", "📅 Attendance days left: 3 (now on day 4)"),
    ("상자 칸 가득 → 즉시 개봉! 소진 전환 · 1 조각 + 6G", "Slots full → opened now! Duplicate converted · 1 shard + 6G"),
    ("상자 칸 가득 → 즉시 개봉! 소진 전환 · 4 조각 + 6G", "Slots full → opened now! Duplicate converted · 4 shards + 6G"),
    ("1 조각 + 6G", "1 shard + 6G"),
    ("4 조각 + 6G", "4 shards + 6G"),
    ("+1 코인", "+1 coin"),
    ("+13 코인", "+13 coins"),
    ("보상 1장", "1 reward"),
    ("보상 3장", "3 rewards"),
    ("보상 일반 상자", "Reward Common Chest"),
    ("남은 1장", "1 left"),
    ("질풍스텝 시전 중...", "Gale Step casting…"),
    ("상대 질풍스텝 시전 중...", "Opponent Gale Step casting…"),
    ("시전 중...", "Casting…"),
    ("질풍스텝 시전 중", "Gale Step casting"),
    ("아웃 예상 4.2m", "Out · 4.2m"),
    ("착지 4.2m", "Landing 4.2m"),
    ("무범실 5연속", "5 clean points in a row"),
    ("범실 없이 연속 5득점 달성", "Score 5 points in a row without an error"),
    ("3구 압박 15회", "3-shot pressure ×15"),
    ("수비→역습 10회", "Defense → counter ×10"),
    ("✦ 속성 진화 바람 → 돌풍 → 천둥폭풍 · 3/3 천둥폭풍 — 금빛 프레임에 골드 거트·그립, 번개 스텐실과 골드 번개 오라가 어울리는 우승자 스킨",
     "✦ Element evolution Wind → Gust → Thunderstorm · 3/3 Thunderstorm — A winner's skin pairing a golden frame with gold string and grip, a lightning stencil and a Gold Bolt aura"),
    ("🔒 챔피언 골드 프레임 · 골드 거트·그립 · 번개·골드 번개 — 상자에서 획득하면 장착할 수 있어요",
     "🔒 Champion Gold frame · Gold string & grip · Lightning · Gold Bolt — get it from a chest to equip"),
    ("드래그로 360° 회전 · 톡 치면 스매시 (셔틀릭스 3D와 같은 조작)", "Drag to spin 360° · tap to smash (same controls as Shuttlix 3D)"),
    ("🔒 아직 없는 스킨 — 상자에서 획득하면 장착할 수 있어요 · 드래그로 360° 회전", "🔒 Skin not owned yet — get it from a chest to equip · drag to spin 360°"),
]
BAD_PLURAL = re.compile(r'\b1 (hits|wins|days|coins|shards|boxes|keys|titles|rewards|more wins)\b')

AUDIO_JS = r"""
async (audioSrc, smashSrc) => {
  const SR = 48000;
  const out = { sfx: {}, smash: {}, errors: [] };
  function stats(buf) { const d = buf.getChannelData(0); let peak = 0, over1 = 0; for (let i = 0; i < d.length; i++) { const a = Math.abs(d[i]); if (a > peak) peak = a; if (a > 1) over1++; } return { peak: +peak.toFixed(4), over1 }; }
  let idx = 1;
  async function measureSfx(name, calls, dur) {
    try {
      const mod = await import('/__aud/audio.js?i=' + (idx++));
      const oc = new OfflineAudioContext(1, Math.round(SR * (dur || 1.0)), SR);
      try { Object.defineProperty(oc, 'resume', { value: () => Promise.resolve(), configurable: true }); } catch (e) {}
      const orig = window.AudioContext, origW = window.webkitAudioContext;
      window.AudioContext = function () { return oc; }; window.webkitAudioContext = undefined;
      const s = new mod.Sfx(); s.unlock();
      window.AudioContext = orig; window.webkitAudioContext = origW;
      calls(s);
      out.sfx[name] = stats(await oc.startRendering());
    } catch (e) { out.errors.push('sfx ' + name + ': ' + (e && e.message || e)); }
  }
  /* 미언락 안전: ctx 없이 모든 메서드를 호출해도 예외 0 */
  try {
    const mod0 = await import('/__aud/audio.js?i=0');
    const s0 = new mod0.Sfx();
    s0.hit('smash', 1.2, 3); s0.ui(); s0.point(true, 1); s0.setMuted(true); s0.setMuted(false); s0.chestTap(2, 3, 4, true); s0.bossIntro(true); s0.skill('flame_smash', 'burst');
    out.unlockSafe = (s0.ctx === null);
  } catch (e) { out.errors.push('unlockSafe: ' + (e && e.message || e)); out.unlockSafe = false; }
  for (const [k, p, ev] of [['smash', 1.0, 0], ['smash', 1.4, 3], ['jumpSmash', 1.4, 3], ['kill', 1.4, 3], ['clear', 1, 0], ['drop', 1, 0], ['hairpin', 1, 0], ['drive', 1, 0], ['serve', 1, 0], ['cut', 1, 0]])
    await measureSfx('hit_' + k + '_' + p + '_' + ev, (s) => s.hit(k, p, ev), 1.0);
  await measureSfx('ui', (s) => s.ui(), 0.5);
  await measureSfx('point_win_max', (s) => s.point(true, 5), 1.8);
  await measureSfx('chestTap_4', (s) => s.chestTap(4, 3, 5, true), 0.8);
  await measureSfx('chestUpgrade_5', (s) => s.chestUpgrade(5), 0.8);
  await measureSfx('chestBurst_2', (s) => s.chestBurst(2), 1.2);
  await measureSfx('chestImpact_2', (s) => s.chestImpact(2), 0.8);
  await measureSfx('bossIntro_final', (s) => s.bossIntro(true), 2.4);
  await measureSfx('premiumFanfare_3', (s) => s.premiumFanfare(3), 2.0);
  await measureSfx('skill_burst', (s) => s.skill('flame_smash', 'burst'), 0.8);
  for (const tag of ['a', 'b', 'c', 'd']) await measureSfx('stack_worst_' + tag, (s) => { s.hit('smash', 1.4, 3); s.hit('kill', 1.4, 3); s.point(true, 1); s.cheer(1); s.chestBurst(2); s.chestFanfare(true); s.bossIntro(true); }, 2.6);
  async function measureSmash(fx, kind, dur) {
    try {
      window.BM = {}; try { localStorage.removeItem('courtsmash.smashsound.v1'); } catch (e) {}
      const oc = new OfflineAudioContext(1, Math.round(SR * (dur || 1.5)), SR);
      try { Object.defineProperty(oc, 'resume', { value: () => Promise.resolve(), configurable: true }); } catch (e) {}
      const orig = window.AudioContext, origW = window.webkitAudioContext;
      window.AudioContext = function () { return oc; }; window.webkitAudioContext = undefined;
      await import('/__aud/smashsound.js?i=' + (idx++));
      window.BM.smashsound.play(fx, kind);
      window.AudioContext = orig; window.webkitAudioContext = origW;
      out.smash[(kind === 'slam' ? 'slam' : fx)] = stats(await oc.startRendering());
    } catch (e) { out.errors.push('smash ' + fx + ': ' + (e && e.message || e)); }
  }
  for (const fx of ['none', 'fire', 'ice', 'thunder', 'riptide', 'ember', 'celestial']) await measureSmash(fx, 'air', 1.4);
  await measureSmash('none', 'slam', 1.6);
  return out;
}
"""

all_audits = {}
SHOTS = []


def shot(pg, name):
    p = os.path.join(OUT, 'v12921-' + name + '.png')
    pg.screenshot(path=p)
    SHOTS.append(name)
    return p


try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=EXE, env=dict(os.environ, LD_LIBRARY_PATH=LIB),
                               args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--use-gl=swiftshader', '--enable-unsafe-swiftshader',
                                     '--autoplay-policy=no-user-gesture-required'])
        errs = []

        def mk(w=390, h=844, tag='p'):
            ctx = br.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True, locale='ko-KR', device_scale_factor=1)
            ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in EXT) else rt.continue_())
            pg = ctx.new_page()
            pg.on('console', lambda m: errs.append(tag + ' console: ' + m.text) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: errs.append(tag + ' pageerror: ' + str(e)))
            pg.goto(BASE, wait_until='commit', timeout=60000)
            pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)", timeout=90000)
            return ctx, pg

        # ================= T1 번역 단위 =================
        ctx, pg = mk(390, 844, 'T1')
        pg.evaluate(SETUP, 'en')
        pg.wait_for_timeout(200)
        got = pg.evaluate("""(cases) => cases.map(c => window.I18N.translateText(c[0]))""", TR_CASES)
        bad_tr = {}
        for (ko, exp), gotv in zip(TR_CASES, got):
            if gotv != exp:
                bad_tr[ko] = {'want': exp, 'got': gotv}
        bad_plural = [g for g in got if BAD_PLURAL.search(g or '')]
        # 스킨 43종 desc·hint EN 커버리지 + 1 hits/1 wins 같은 고정 복수형 0
        skres = pg.evaluate("""(arr) => arr.map(s => window.I18N.translateText(s))""", skin_descs + skin_hints)
        sk_hang = [s for s in skres if re.search(r'[\uAC00-\uD7A3]', s or '')] if False else [s for s in skres if any('\uac00' <= ch <= '\ud7a3' for ch in (s or ''))]
        sk_bad = [s for s in skres if BAD_PLURAL.search(s or '')]
        check('T1 EN 복수형/문구 단위 검증 %d건 — 1 more to go · best rally 1 · Longest rally: 1 · hits 1 · Key +1 · titles 1 · 1 more attendance day · 1 shard · +1 coin · 1 reward · casting/Out/Element evolution · 전술 미션 2항목 모두 기대값 일치 · "1 hits/1 wins/…" 0' % len(TR_CASES),
              not bad_tr and not bad_plural, {'bad': bad_tr, 'plural': bad_plural[:5]})
        check('T1b 스킨 43종 설명·힌트 %d건 EN 잔존 한국어 0 · 복수형 오류 0 (3D 뷰어 desc·hint 커버리지)' % len(skres),
              len(skin_descs) == 43 and len(skin_hints) == 43 and not sk_hang and not sk_bad,
              {'descs': len(skin_descs), 'hints': len(skin_hints), 'hang': sk_hang[:4], 'plural': sk_bad[:4]})
        # ko 왕복 복원 (DOM 은 applyDom 이 원문을 되돌립니다)
        pg.evaluate("() => window.I18N.setLang('ko')")
        pg.wait_for_timeout(180)
        ko_btn = pg.evaluate("() => (document.getElementById('benefit-btn') || {}).textContent || ''")
        pg.evaluate("() => window.I18N.setLang('en')")
        pg.wait_for_timeout(180)
        en_btn = pg.evaluate("() => (document.getElementById('benefit-btn') || {}).textContent || ''")
        check('T1c 한/영 왕복 — EN "%s" → ko "%s" 복원(혜택 포함) → EN 재전환' % (en_btn.replace('\n', ' ').strip()[:24], ko_btn.replace('\n', ' ').strip()[:24]),
              ('혜택' in ko_btn) and ('혜택' not in en_btn) and ko_btn != en_btn, {'ko': ko_btn, 'en': en_btn})
        ctx.close()

        # ================= T2 EN 화면 스윕 (390/320) =================
        def sweep_en(w, h):
            ctx, pg = mk(w, h, 'T2-%d' % w)
            pg.evaluate(SETUP, 'en')
            pg.wait_for_timeout(250)
            bad, auds = {}, {}

            def audit(key, root=None, allow=()):
                pg.wait_for_timeout(220)
                a = pg.evaluate(AUD, root)
                auds[key] = a
                hg = [t for t in a['hangul'] if not any(x in t for x in allow)]
                ok = (not hg) and (not a['clip']) and (not a['over']) and (not a['overlap']) and a['sw'] <= a['vw'] + 0
                if not ok:
                    bad[key] = {'h': hg[:5], 'c': a['clip'][:3], 'o': a['over'][:3], 'x': a['overlap'][:3], 'sw': a['sw'], 'vw': a['vw']}
                return a

            def close_all():
                pg.evaluate("""() => { const S = window.__SR; for (const id of ['benefit','trophyroad','train','collide','coll-modal','skills','setup','craft-result','chestopen','result','pause','levelup','trainend','online','room','matchq','keychest','key-info','shop-guide','nickmodal','sharecard','exit-confirm','shop']) { const e = document.getElementById(id); if (e) e.classList.add('hidden'); } try { S.ui.closeEvolveSheet(); } catch (e) {} try { S.ui.closeCraftResult(); } catch (e) {} try { S.ui.closeCollectionSheet(); } catch (e) {} try { S.ui.closeChallengeSheet(); } catch (e) {} try { S.ui.closeTrophyRoad(); } catch (e) {} try { S.ui.closeBenefit(); } catch (e) {} try { S.ui.closeShop(); } catch (e) {} try { S.ui.closeKeyChest(); } catch (e) {} S.toMenu(); }""")
                pg.wait_for_timeout(100)

            audit('lobby')
            if w == 390:
                shot(pg, 'en-lobby-390')
            pg.evaluate("() => window.__SR.ui.openBenefit('attend')"); audit('benefit-attend', 'benefit')
            pg.evaluate("() => window.__SR.ui.setBenefitTab('tactic')"); audit('benefit-tactic', 'benefit', allow=())
            if w == 320:
                shot(pg, 'en-tactic-320')
            close_all()
            pg.evaluate("() => window.__SR.ui.openChallengeSheet()"); audit('challenge', 'challenge'); close_all()
            pg.evaluate("() => window.__SR.ui.openTrophyRoad({focus:'here'})"); audit('trophyroad', 'trophyroad'); close_all()
            pg.evaluate("() => window.__SR.ui.openTrain()"); audit('train', 'train'); close_all()
            pg.evaluate("() => window.__SR.ui.openEvolveSheet()"); audit('evolve', 'evolve-modal'); close_all()
            pg.evaluate("() => window.__SR.ui.openCollectionSheet()"); audit('collection', 'coll-modal'); close_all()
            pg.evaluate("() => window.__SR.ui.openSkills()"); audit('skills', 'skills'); close_all()
            pg.evaluate("() => window.__SR.ui.openSetup()"); audit('setup', 'setup', allow=('한국어',)); close_all()
            # 상자 개봉(1장) — 보상 1장 문구
            pg.evaluate("""() => { const S = window.__SR; const r = { type: 'wood', def: null, coins: 14, exp: 20, skin: null, part: null, keyUsed: true, direct: true, chainIndex: 1 }; S.ui.showChestReward(r); }""")
            pg.wait_for_timeout(250); audit('chestopen', 'chestopen')
            if w == 390:
                shot(pg, 'en-chestopen-390')
            close_all()
            pg.click('#bag-tab'); pg.wait_for_timeout(620)
            audit('bag', 'bag')
            if pg.locator('.bag-skin[data-skin="thunderGold"]').count():
                pg.evaluate("() => { const c = document.querySelector('.bag-skin[data-skin=\"thunderGold\"]'); if (c) c.scrollIntoView({ block: 'center' }); }")
                pg.wait_for_timeout(120)
                pg.locator('.bag-skin[data-skin="thunderGold"]').first.click(); pg.wait_for_timeout(360)
                audit('bag-detail', 'bag')
            pg.click('[data-bagtab="codex"]'); pg.wait_for_timeout(300); audit('bag-codex', 'bag')
            pg.click('#bag-back'); pg.wait_for_timeout(220)
            pg.click('#growth-btn'); pg.wait_for_timeout(330); audit('grow', 'grow'); pg.click('#grow-back'); pg.wait_for_timeout(200)
            pg.click('#shop-open'); pg.wait_for_timeout(480)
            tabs = pg.evaluate("() => [...document.querySelectorAll('#shop .shop-tab')].map(b => b.dataset.tab)")
            for t in tabs:
                pg.evaluate("(t) => { const b = document.querySelector('#shop .shop-tab[data-tab=\"' + t + '\"]'); if (b) b.click(); }", t)
                pg.wait_for_timeout(320); audit('racketlab-' + t, 'shop')
            pg.evaluate("() => { const b = document.querySelector('#shop .shop-close'); if (b) b.click(); }"); pg.wait_for_timeout(200)
            pg.click('#chest-tab'); pg.wait_for_timeout(450); audit('shop', 'keychest')
            pg.evaluate("() => { const c = document.querySelector('#keychest .kc-card'); if (c) c.scrollTop = c.scrollHeight; }"); pg.wait_for_timeout(220); audit('shop-bottom', 'keychest')
            pg.evaluate("() => window.__SR.ui.closeKeyChest()"); pg.wait_for_timeout(220)
            # 3D 뷰어 — 보유/미보유
            pg.evaluate("() => window.__SR.ui.openSkinViewer('thunderGold')"); pg.wait_for_timeout(700); audit('viewer-owned', None)
            if w == 390:
                shot(pg, 'en-viewer-390')
            pg.evaluate("() => { const v = window.__SR.viewer || (window.__SR.ui && window.__SR.ui.viewer); if (v && v.close) v.close(); }"); pg.wait_for_timeout(250)
            pg.evaluate("() => window.__SR.ui.openSkinViewer('celestialCrown')"); pg.wait_for_timeout(650); audit('viewer-locked', None)
            pg.evaluate("() => { const v = window.__SR.viewer || (window.__SR.ui && window.__SR.ui.viewer); if (v && v.close) v.close(); }"); pg.wait_for_timeout(200)
            # 훈련 종료/발사기 결과 · 합성 결과 · 레벨업
            pg.evaluate("() => window.__SR.ui.showTrainEnd(true, { reason: 'clear', name: '초보 코스', hits: 30, target: 30, coin: 30, bonusCoin: 10, fee: 50, net: -10, exp: 20, bonusExp: 10, ratio: 1.5, course: { clearCoin: 10 }, bestRally: 1, winners: 5 })")
            pg.wait_for_timeout(240); audit('trainend', 'trainend'); pg.evaluate("() => window.__SR.ui.showTrainEnd(false)")
            pg.evaluate("() => window.__SR.ui.showFeederEnd(true, { reason: 'lives', shot: { icon: '🎯', name: '드롭' }, success: 1, bestCombo: 1, maxSpeed: 128, coin: 1 })")
            pg.wait_for_timeout(240); audit('feederend', 'trainend'); pg.evaluate("() => window.__SR.ui.showFeederEnd(false)")
            pg.evaluate("""() => { const S = window.__SR; const p = S.pieces.all().find(x => x.skinId === 'thunderGold') || S.pieces.all()[0];
              S.ui.openCraftResult({ piece: { id: p.id, skinId: p.skinId, name: p.name, part: p.part, label: 'Frame', rarity: p.rarity, owned: 2, total: 4, fullSet: false } }); }""")
            pg.wait_for_timeout(240); audit('craft-result', 'craft-result'); pg.evaluate("() => window.__SR.ui.closeCraftResult()")
            pg.evaluate("""() => { const S = window.__SR; S.ui.showLevelUp([{ level: 47, coin: 500, keys: 0, chest: null }]); const e = document.getElementById('levelup'); if (e) { e.classList.remove('hidden'); try { window.I18N.applyDom(e); } catch (er) {} } }""")
            pg.wait_for_timeout(300); audit('levelup', 'levelup')
            pg.evaluate("() => { const e = document.getElementById('levelup'); if (e) e.classList.add('hidden'); }")
            ctx.close()
            return bad, auds

        b390, a390 = sweep_en(390, 844)
        b320, a320 = sweep_en(320, 568)
        all_audits.update({'390': a390, '320': a320})
        check('T2 EN 전 화면 스윕 390×844 — 로비·혜택(출석/전술)·도전·트로피 로드·훈련장·파편 합성·도감·스킬·설정·상자 개봉·가방(상세/코덱스)·강화·라켓 랩 9탭·상점(위/아래)·3D 뷰어(보유/미보유)·훈련 종료·합성 결과·레벨업 — 잔존 한국어 0 · 잘림 0 · 넘침 0 · 겹침 0',
              not b390, b390)
        check('T2b EN 전 화면 스윕 320×568 — 동일 26상태 — 잔존 한국어 0 · 잘림 0 · 넘침 0 · 겹침 0', not b320, b320)

        # ================= T3 인게임 HUD · 결과 (EN/KO × 390/320) =================
        def ingame(lang, w, h, errs_tag):
            ctx, pg = mk(w, h, errs_tag)
            pg.evaluate(SETUP, lang)
            pg.wait_for_timeout(200)
            bad = {}

            def aud(key, root='hud'):
                pg.wait_for_timeout(180)
                a = pg.evaluate(AUD, root)
                hg = a['hangul'] if lang == 'en' else []
                ok = (not hg) and (not a['clip']) and (not a['over']) and (not a['overlap']) and a['sw'] <= a['vw'] + 0
                if not ok:
                    bad[key] = {'h': hg[:5], 'c': a['clip'][:3], 'o': a['over'][:3], 'x': a['overlap'][:3], 'sw': a['sw'], 'vw': a['vw']}
                return a

            pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); for (let i = 0; i < 45; i++) S.tick(1 / 60); S.render && S.render(); }")
            aud('serve')
            if lang == 'ko' and w == 390:
                shot(pg, 'ko-ingame-390')
            if lang == 'ko' and w == 320:
                shot(pg, 'ko-ingame-320')
            pg.evaluate("""() => { const S = window.__SR, G = S.G;
              S.setupRally({ shots: 2, px: 0.5, pz: -3.0, x: -1.9, y: 2.4, z: -0.5, vx: -1.6, vy: 1.2, vz: -2.2, from: 'ai' });
              G.phase = 'rally'; G.sh.serveHold = false;
              G.guide.on = true; G.guide.in = false; G.guide.x = -3.6; G.guide.z = -2.0; G.guide.t = 0.8;
              for (let i = 0; i < 3; i++) { S.tick(1 / 60); G.guide.on = true; G.guide.in = false; G.guide.x = -3.6; G.guide.z = -2.0; }
              S.render && S.render(); }""")
            aud('rally-out')
            if lang == 'en' and w == 390:
                shot(pg, 'en-rally-out-390')
            pg.evaluate("""() => { const S = window.__SR, G = S.G; G.phase = 'rally'; G.guide.on = true; G.guide.in = false; G.guide.x = -3.6; G.guide.z = -2.0;
              const b = document.getElementById('skill-btn'); if (b) b.click(); for (let i = 0; i < 12; i++) S.tick(1 / 60); S.render && S.render(); }""")
            aud('skill')
            if lang == 'en' and w == 390:
                shot(pg, 'en-skill-390')
            pg.evaluate("""() => { const S = window.__SR, G = S.G; for (let i = 0; i < 30; i++) S.tick(1 / 60);
              const b = document.getElementById('jump-btn'); if (b) b.click(); for (let i = 0; i < 8; i++) S.tick(1 / 60); S.render && S.render(); }""")
            aud('jump')
            pg.evaluate("() => document.getElementById('btn-pause').click()"); pg.wait_for_timeout(150); aud('pause', 'pause')
            pg.evaluate("() => document.getElementById('resume-btn').click()"); pg.wait_for_timeout(120)
            # 결과: 최장 랠리 1타 · 연승 14(남은 1승) → singular 문구 실제 DOM 확인
            pg.evaluate("""() => { const S = window.__SR, G = S.G; G.pause = false; G.phase = 'rally';
              S.save.profile.streak = 13; S.save.profile.bestStreak = 13; S.save.record.streak = 13; S.save.record.bestRally = 0;
              const ms = G.matchStats; Object.keys(ms).forEach((k) => { if (typeof ms[k] === 'number') ms[k] = 0; });
              ms.bestRally = 1; ms.winners = 3; ms.hits = 2; ms.perfect = 1; ms.good = 1; ms.miss = 0;
              G.rallyShots = 1; G.match.points.me = 10; G.match.points.ai = 4; G.match.server = 'me'; S.award('me', 'IN');
              for (let k = 0; k < 120; k++) S.tick(1 / 60); S.render && S.render(); }""")
            pg.wait_for_timeout(450)
            resA = aud('result', 'result')
            txt = pg.evaluate("""() => { const q = (id) => ((document.getElementById(id) || {}).textContent || '').replace(/\\s+/g, ' ').trim();
              return { streak: q('res-streak'), tipMain: q('res-tip-main'), tipSub: q('res-tip-sub'), shown: !document.getElementById('result').classList.contains('hidden') }; }""")
            if lang == 'en' and w == 390:
                shot(pg, 'en-result-390')
            if lang == 'en' and w == 320:
                shot(pg, 'en-result-320')
            if lang == 'ko' and w == 390:
                shot(pg, 'ko-result-390')
            pg.evaluate("() => { const b = document.getElementById('res-detail-toggle'); if (b) b.click(); }")
            pg.wait_for_timeout(350); aud('result-detail', 'result')
            # 320 결과 카드 스크롤 — 상세 보기 토글 도달 가능
            scroll = pg.evaluate("""() => { const card = document.querySelector('#result .res-card'); const btn = document.getElementById('res-detail-toggle');
              const vh = innerHeight; const before = { sh: card.scrollHeight, ch: card.clientHeight, st: card.scrollTop, oy: getComputedStyle(card).overflowY };
              card.scrollTop = card.scrollHeight; const rb = btn.getBoundingClientRect();
              return { before, max: card.scrollHeight - card.clientHeight, st: card.scrollTop, toggleBottom: +rb.bottom.toFixed(1), toggleTop: +rb.top.toFixed(1), vh }; }""")
            ctx.close()
            return bad, txt, resA, scroll

        bad_en390, txt_en390, _, sc_en390 = ingame('en', 390, 844, 'T3-en390')
        bad_en320, txt_en320, _, sc_en320 = ingame('en', 320, 568, 'T3-en320')
        bad_ko390, txt_ko390, _, sc_ko390 = ingame('ko', 390, 844, 'T3-ko390')
        bad_ko320, txt_ko320, _, sc_ko320 = ingame('ko', 320, 568, 'T3-ko320')
        check('T3 인게임 HUD·결과 EN 390×844 — 서브·랠리(아웃 칩 Out · 4.2m)·스킬 시전 표시·점프·일시정지·결과·상세 잔존 한국어 0 · 넘침/겹침/잘림 0',
              not bad_en390, bad_en390)
        check('T3b 인게임 HUD·결과 EN 320×568 — 동일 7상태 잔존 한국어 0 · 넘침/겹침/잘림 0', not bad_en320, bad_en320)
        check('T3c 인게임 HUD·결과 KO 390/320 — 넘침/겹침/잘림 0 (KO 원문 유지) · 결과 카드 320 스크롤로 상세 보기 도달(최대 %dpx · 토글 bottom %.0f ≤ %d)' % (sc_ko320['max'], sc_ko320['toggleBottom'], sc_ko320['vh']),
              not bad_ko390 and not bad_ko320 and sc_ko320['before']['oy'] in ('auto', 'scroll') and sc_ko320['toggleBottom'] <= sc_ko320['vh'] + 1,
              {'b390': bad_ko390, 'b320': bad_ko320, 'scroll': sc_ko320})
        ok_sing = ('15-win streak · 1 more to go' in txt_en390['streak'] and '1 more wins' not in txt_en390['streak']
                   and 'Longest rally: 1' in txt_en390['tipSub'] and '1 hits' not in (txt_en390['tipMain'] + txt_en390['tipSub'])
                   and '15-win streak · 1 more to go' in txt_en320['streak'])
        check('T3d EN 결과 실제 DOM 단수형 — 13연승+1승에서 "%s" · 팁 "%s" (1 hits 0)' % (txt_en390['streak'][:64], txt_en390['tipSub'][:60]), ok_sing, txt_en390)

        # ================= T4 오디오 실측 =================
        ctx, pg = mk(390, 844, 'T4')
        audio_js = read(os.path.join(SRC, 'js/audio.js'))
        smash_js = read(os.path.join(SRC, 'js/smashsound.js'))
        ctx.route('**/__aud/audio.js*', lambda rt: rt.fulfill(status=200, content_type='application/javascript', body=audio_js))
        ctx.route('**/__aud/smashsound.js*', lambda rt: rt.fulfill(status=200, content_type='application/javascript', body=smash_js))
        au = pg.evaluate(AUDIO_JS, [audio_js, smash_js])
        peaks = {k: v['peak'] for k, v in list(au['sfx'].items()) + list(au['smash'].items())}
        over = [k for k, v in list(au['sfx'].items()) + list(au['smash'].items()) if v['over1'] > 0 or v['peak'] > 1.0]
        worst_k = max(peaks, key=lambda k: peaks[k]) if peaks else None
        worst = peaks.get(worst_k)
        check('T4 오디오 실측(OfflineAudioContext 48kHz) — Sfx %d종 + 스매시 %d종 전수 피크 ≤ 1.0 · 클리핑(>1.0) 0 · 최악 겹침 %s %.3f · 미언락 상태 메서드 호출 안전(%s) · 예외 %d' % (
            len(au['sfx']), len(au['smash']), worst_k, worst or 0, au.get('unlockSafe'), len(au['errors'])),
              not over and not au['errors'] and au.get('unlockSafe') and worst is not None and worst <= 1.0,
              {'over': over, 'worst': (worst_k, worst), 'errors': au['errors'][:3], 'peaks': peaks})
        # 실제 페이지: 제스처 전 ctx 없음 → 포인터다운 후 AudioContext 생성
        pre = pg.evaluate("() => window.__SR.audio()")
        pg.click('#app' if pg.locator('#app').count() else 'body', position={'x': 20, 'y': 300})
        pg.wait_for_timeout(300)
        post = pg.evaluate("() => { try { const st = window.__SR.sfxUnlock(); return { state: st, audio: window.__SR.audio() }; } catch (e) { return { err: String(e) }; } }")
        check('T4b AudioContext 잠금 해제 — 손짓 전 ctx %s(무음 안전) → 화면 터치 후 ctx %s · 예외 0' % (pre.get('ctx'), post.get('audio', {}).get('ctx')),
              pre.get('ctx') is None and post.get('audio', {}).get('ctx') is not None and not post.get('err'), {'pre': pre, 'post': post})
        ctx.close()

        # ================= T5 캡처 확인 =================
        need = ['en-lobby-390', 'en-tactic-320', 'en-chestopen-390', 'en-viewer-390', 'en-rally-out-390', 'en-skill-390',
                'en-result-390', 'en-result-320', 'ko-ingame-390', 'ko-ingame-320', 'ko-result-390']
        miss = [n for n in need if not (os.path.exists(os.path.join(OUT, 'v12921-' + n + '.png')) and os.path.getsize(os.path.join(OUT, 'v12921-' + n + '.png')) > 4000)]
        check('T5 핵심 캡처 저장 — downloads/v12921-*.png %d장 (%s)' % (len(need), ', '.join(need[:4]) + ' …'), not miss, {'miss': miss})

        e = ERG(errs)
        check('T6 전 테스트 콘솔·pageerror 0', len(e) == 0, e[:6])
        try:
            br.close()
        except Exception:
            pass

except Exception as ex:
    traceback.print_exc()
    check('X 예외 없이 완료', False, str(ex))

out = {'version': VER, 'when': time.strftime('%Y-%m-%d %H:%M:%S'), 'pass': sum(1 for r in res if r['ok']), 'total': len(res), 'fails': fails,
       'res': res, 'audio': None}
open(os.path.join(OUT, 'verify-v12921.json'), 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1))
print('\n=== verify-v12921: %d/%d PASS (%.0fs) ===' % (out['pass'], out['total'], time.time() - T0))
if fails:
    print('FAILS:', fails)
