# -*- coding: utf-8 -*-
"""v1.28.36 비교 시트 3종 생성 (실제 프로 참고 vs v1.28.35(전) vs v1.28.36(후))."""
import json
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d/downloads'
TAG_NEW = 'v12836e'
TAG_OLD = 'v12835'


def font(sz):
    for p in ['/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', '/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc',
              '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


F = font(15)
FS = font(12)
FB = font(19)


def load(name):
    return Image.open(os.path.join(ROOT, name)).convert('RGB')


def cell(img, w, h):
    # 585x1266 → 비율 유지 crop-fit (가운데 기준)
    iw, ih = img.size
    k = max(w / iw, h / ih)
    r = img.resize((int(iw * k + 0.5), int(ih * k + 0.5)))
    x = (r.width - w) // 2
    y = (r.height - h) // 2
    return r.crop((x, y, x + w, y + h))


def paste_text(d, xy, txt, f=F, fill=(240, 240, 240)):
    d.text(xy, txt, font=f, fill=fill)


M_NEW = json.load(open(os.path.join(ROOT, 'measure12836-%s.json' % TAG_NEW)))
M_OLD = json.load(open(os.path.join(ROOT, 'measure12836-%s.json' % TAG_OLD)))
V = json.load(open(os.path.join(ROOT, 'verify-v12836.json')))
GR = V['summary']['graphics']

# ============================================================
# 1) v12836-jumpsmash-ref-compare.png
# ============================================================
STAGES = ['load', 'prehit', 'hit', 'follow']
CN = {'load': '① 준비·코일', 'drop': '② 도약·라켓 드롭', 'prehit': '③ 백스크래치→가속', 'hit': '④ 정점 임팩트', 'follow': '⑤ 팔로우스루', 'recover': '⑥ 착지·복귀'}
CW, CH = 236, 512
GAP = 8
HEAD = 150
REFH = 300
W = GAP + 4 * (CW + GAP) + 20
H = HEAD + 40 + REFH + 40 + (CH + 30) * len(STAGES) + 60
sh = Image.new('RGB', (W, H), (16, 18, 22))
d = ImageDraw.Draw(sh)
paste_text(d, (16, 10), 'SMASH RALLY 3D v1.28.36 — 실제 프로 점프 스매시 기준 vs 수정 전(v1.28.35) vs 수정 후(v1.28.36)', FB, (255, 220, 90))
paste_text(d, (16, 40), '실제 프로 경기 슬로모션·연속 스틸(참고) 기준: ① 왼팔 위로 조준·라켓 뒤로 코일  ② 오른 무릎 접고 뒤꿈치 턱  ③ 발 교차(가위차기)·라켓 수직 상승  ④ 정점 임팩트 후 착지', FS)
h = M_OLD['jumpSmash']['game']['hit']
n = M_NEW['jumpSmash']['game']['hit']
hl = M_OLD['jumpSmash']['game']['load']
nl = M_NEW['jumpSmash']['game']['load']
paste_text(d, (16, 62), '임팩트 팔 외측각(수직 대비): 상완 %.1f°→%.1f° · 전완 %.1f°→%.1f° · 손 높이(어깨 위) +%.2f→+%.2f m · 몸통 전방 기울기 %.1f→%.1f°' % (
    h['uaLat'], n['uaLat'], h['faLat'], n['faLat'], h['handDy'], n['handDy'], h['spineFwd'] if 'spineFwd' in h else h.get('spineF', 0), n.get('spineF', 0)), FS, (190, 235, 160))
paste_text(d, (16, 82), '가위차기 발 앞뒤 차(rZ = 오른발.z−왼발.z): load %.2f→%.2f m · hit %+.2f→%+.2f m · follow %+.2f→%+.2f m  (부호 반전 = 공중 발바꿈)' % (
    hl['rZ'], nl['rZ'], h['rZ'], n['rZ'], M_OLD['jumpSmash']['game']['follow']['rZ'], M_NEW['jumpSmash']['game']['follow']['rZ']), FS, (190, 235, 160))
paste_text(d, (16, 102), '무릎 굴곡: load R %.0f°/L %.0f° → %.0f°/%.0f° · hit R %.0f°/L %.0f° → %.0f°/%.0f°  (도약 턱·착지 흡수 유지, 밑창 지면 관통 0.00m)' % (
    hl['kneeR'], hl['kneeL'], nl['kneeR'], nl['kneeL'], h['kneeR'], h['kneeL'], n['kneeR'], n['kneeL']), FS, (190, 235, 160))

# 참고 스틸 3장
refs = [('ref-jumpsmash/ref-jumpsmash-sequence.jpg', '실제 경기 연속 스틸 — 코일→왼팔 조준→라켓 장전→회전'),
        ('ref-jumpsmash/ref-scissor-kick-tutorial.png', '실제 슬로모션 — 공중 가위차기(다리 교차)'),
        ('ref-jumpsmash/ref-smash-seq-stock2.jpg', '실제 다중 노출 — 도약·무릎 턱·정점 임팩트')]
ry = HEAD
ims = [load(fn) for fn, _ in refs]
nat = [(int(im.width * REFH / im.height + 0.5), REFH) for im in ims]
tot = sum(w for w, _ in nat) + 14 * (len(ims) - 1)
kfit = min(1.0, (W - 32) / float(tot))
rx = 16
for im, (fn, cap) in zip(ims, refs):
    w2 = int(im.width * (REFH * kfit) / im.height + 0.5)
    h2 = int(REFH * kfit)
    im2 = im.resize((w2, h2))
    sh.paste(im2, (rx, ry))
    d.rectangle((rx, ry, rx + w2, ry + h2), outline=(255, 220, 90))
    paste_text(d, (rx + 4, ry + REFH + 4), cap, FS, (255, 220, 90))
    rx += w2 + 14

y0 = ry + REFH + 34
cols = [('v1.28.35 (수정 전) · 3인칭 뒷모습', TAG_OLD), ('v1.28.36 (수정 후) · 3인칭 뒷모습', TAG_NEW),
        ('v1.28.35 (수정 전) · 측면', TAG_OLD), ('v1.28.36 (수정 후) · 측면', TAG_NEW)]
views = ['game', 'game', 'side', 'side']
for c, (lab, tag) in enumerate(cols):
    x = GAP + c * (CW + GAP)
    paste_text(d, (x + 4, y0 - 24), lab, F, (255, 220, 90) if c % 2 else (200, 200, 210))
for r, st in enumerate(STAGES):
    y = y0 + r * (CH + 30)
    for c, (lab, tag) in enumerate(cols):
        x = GAP + c * (CW + GAP)
        im = load('jsm12836-%s-%s-%s.png' % (tag, views[c], st))
        sh.paste(cell(im, CW, CH), (x, y + 20))
        m = (M_OLD if tag == TAG_OLD else M_NEW)['jumpSmash'][views[c]][st]
        if st == 'hit':
            note = '%s · rZ %+.2f · 팔 외측 %.0f°' % (CN[st], m['rZ'], m['uaLat'])
        elif st == 'load':
            note = '%s · rZ %.2f · 무릎 %.0f/%.0f' % (CN[st], m['rZ'], m['kneeR'], m['kneeL'])
        else:
            note = '%s · rZ %+.2f' % (CN[st], m['rZ'])
        paste_text(d, (x + 4, y + 2), note, FS, (235, 235, 235))
sh.save(os.path.join(ROOT, 'v12836-jumpsmash-ref-compare.png'))
print('saved v12836-jumpsmash-ref-compare.png', sh.size)

# ============================================================
# 2) v12836-smash-footwork-compare.png
# ============================================================
ALL6 = ['load', 'drop', 'prehit', 'hit', 'follow', 'recover']
H2 = 120 + (CH + 30) * len(ALL6) + 30
sh = Image.new('RGB', (W, H2), (16, 18, 22))
d = ImageDraw.Draw(sh)
paste_text(d, (16, 10), 'SMASH RALLY 3D v1.28.36 — 서서 치는 뒤 스매시: 발바뀌는 가위차기 스텝(6프레임) 전/후', FB, (255, 220, 90))
paste_text(d, (16, 42), 'v1.28.35: load 뒤→hit 앞 반전 후 swing 이 끝나자마자 스탠스가 사라지고(rZ +0.84→+0.02) 어깨 회전·활시위 아치 약함 · v1.28.36: 후위 가위차기 유지 + 착지·복귀(rZ +0.51)까지 한 흐름', FS)
oh = M_OLD['smash']['game']
nh = M_NEW['smash']['game']
paste_text(d, (16, 64), 'rZ(오른발−왼발, m):  v35  load %.2f → hit %+.2f → follow %+.2f → recover %+.2f   |   v36  load %.2f → hit %+.2f → follow %+.2f → recover %+.2f' % (
    oh['load']['rZ'], oh['hit']['rZ'], oh['follow']['rZ'], oh['recover']['rZ'], nh['load']['rZ'], nh['hit']['rZ'], nh['follow']['rZ'], nh['recover']['rZ']), FS, (190, 235, 160))
paste_text(d, (16, 86), '임팩트 팔 외측각: 상완 %.1f°→%.1f° · 전완 %.1f°→%.1f° · 어깨 닫힘(준비 shYaw) %.0f→%.0f° · 허리 활시위(spine) %.1f→%.1f° · 무릎 스냅 최대 ≤ 18°/f' % (
    oh['hit']['uaLat'], nh['hit']['uaLat'], oh['hit']['faLat'], nh['hit']['faLat'], oh['load']['shYaw'], nh['load']['shYaw'], oh['load']['spineFwd'], nh['load']['spineFwd']), FS, (190, 235, 160))
y0 = 120
for c, (lab, tag) in enumerate(cols):
    x = GAP + c * (CW + GAP)
    paste_text(d, (x + 4, y0 - 24), lab, F, (255, 220, 90) if c % 2 else (200, 200, 210))
for r, st in enumerate(ALL6):
    y = y0 + r * (CH + 30)
    for c, (lab, tag) in enumerate(cols):
        x = GAP + c * (CW + GAP)
        im = load('sm12836-%s-%s-%s.png' % (tag, views[c], st))
        sh.paste(cell(im, CW, CH), (x, y + 20))
        m = (M_OLD if tag == TAG_OLD else M_NEW)['smash'][views[c]][st]
        paste_text(d, (x + 4, y + 2), '%s · rZ %+.2f · 무릎 %.0f/%.0f' % (CN[st], m['rZ'], m['kneeR'], m['kneeL']), FS, (235, 235, 235))
sh.save(os.path.join(ROOT, 'v12836-smash-footwork-compare.png'))
print('saved v12836-smash-footwork-compare.png', sh.size)

# ============================================================
# 3) v12836-graphics-compare.png
# ============================================================
GW, GH = 300, 380
rows = [('전체 코트(3인칭 경기 중 · 임팩트 프레임)', 'jsm12836-%s-game-hit.png', False),
        ('백클로즈(하체·반바지·그림자)', 'jsm12836-%s-backclose-hit.png', False),
        ('반바지 가랑이 확대 — v35 빨간 허리밴드 비침 제거 (뒤 격자무늬는 원경 펜스)', 'jsm12836-%s-backclose-hit.png', True),
        ('측면 임팩트(팔·라켓 정점 · 림/그림자)', 'jsm12836-%s-side-hit.png', False)]
W3 = GAP + 2 * (GW + GAP) + 480
H3 = 130 + (GH + 34) * len(rows) + 20
sh = Image.new('RGB', (W3, H3), (16, 18, 22))
d = ImageDraw.Draw(sh)
paste_text(d, (16, 10), 'SMASH RALLY 3D v1.28.36 — 그래픽 전/후 (v1.28.35 → v1.28.36)', FB, (255, 220, 90))
paste_text(d, (16, 42), '초기 해상도 상한 1.5→2.0(저코어 1.25→1.5) · 적응형 DPR 하한 0.85→1.1(화질 급락 제거) · 그림자 1024→1536(+normalBias 0.025) · anisotropy 4→8(네트 16) · polygonOffset(라인·테이프)', FS)
paste_text(d, (16, 62), '노출 1.16→1.20 · 유니폼/피부/신발 roughness-metalness 현실화 · 반바지 허리밴드 비침 제거 · 드로우콜 %s · 트라이앵글 %s · 콘솔 예외 0' % (
    GR['perf']['calls'], GR['perf']['tris']), FS, (190, 235, 160))
paste_text(d, (16, 82), '전 캡처: v1.28.35 (해상도 상한 1.5·노출 1.16·그림자 1024·아크네 있음) / 후 캡처: v1.28.36b (DPR 1.5 테스트 기기 · 상한 2.0 · 노출 1.20 · 그림자 1536)', FS, (200, 200, 210))
y0 = 130
for c, (lab, tag) in enumerate([('v1.28.35 (수정 전)', TAG_OLD), ('v1.28.36 (수정 후)', TAG_NEW)]):
    paste_text(d, (GAP + c * (GW + GAP) + 4, y0 - 22), lab, F, (255, 220, 90) if c else (200, 200, 210))
for r, (cap, pat, zoom) in enumerate(rows):
    y = y0 + r * (GH + 34)
    paste_text(d, (GAP + 4, y), cap, FS, (235, 235, 235))
    for c, tag in enumerate([TAG_OLD, TAG_NEW]):
        im = load(pat % tag)
        if zoom:
            # 하체/가랑이 영역 확대 (585x1266 기준)
            im = im.crop((200, 520, 400, 760)).resize((int(GW * 1.0), int(GW * 1.2)))
            im = im.resize((GW, GH))
        else:
            im = cell(im, GW, GH)
        sh.paste(im, (GAP + c * (GW + GAP), y + 16))
# 우측 지표 패널
px = GAP + 2 * (GW + GAP) + 14
py = 130
lines = [
    '■ 정량 지표 (v1.28.35 → v1.28.36)',
    '',
    '· 초기 DPR 상한: 1.5 → 2.0  (저코어 1.25 → 1.5)',
    '· 적응형 DPR 최저: 0.85 → 1.1  (0.85 단계 제거)',
    '· 그림자 맵: 1024² → 1536²',
    '· shadow bias −0.0008 → −0.0006 · normalBias 0.02 → 0.025',
    '· 텍스처 anisotropy 4 → 8 · 네트 8 → 16',
    '· polygonOffset: 라인·네트 테이프(−1, −1)',
    '· toneMappingExposure 1.16 → 1.20',
    '· hemisphere 1.30 → 1.36 · key 2.15 → 2.22',
    '· 바닥 roughness 0.5→0.42 metal 0.06→0.12',
    '· 코트 매트 roughness 0.62→0.56 metal 0.02→0.04',
    '· 유니폼 r 0.78→0.64 m 0.02→0.04 · 피부 0.58→0.50',
    '· 반바지 r 0.8→0.68 · 신발 r 0.46→0.36 · 양말 0.82→0.74',
    '· 반바지 가랑이·통 receiveShadow off (그림자 아크네 예방)',
    '',
    '■ 렌더 (메뉴, 390×844 DPR 1.5)',
    '· draw calls %s' % GR['perf']['calls'],
    '· triangles %s' % GR['perf']['tris'],
    '· geometries %s · textures %s' % (GR['perf']['geoms'], GR['perf']['tex']),
    '· 현재 pixelRatio %.1f' % GR['dpr'],
    '· 콘솔/페이지 에러 0',
    '',
    '■ 검증 (verify-v12836)',
    '· 통과 %d / %d' % (V['summary']['pass'], V['summary']['total']),
    '· 비교 시트: v12836-jumpsmash-ref-compare.png',
    '              v12836-smash-footwork-compare.png',
]
for i, ln in enumerate(lines):
    paste_text(d, (px, py + i * 21), ln, FS, (255, 220, 90) if ln.startswith('■') else (225, 228, 232))
sh.save(os.path.join(ROOT, 'v12836-graphics-compare.png'))
print('saved v12836-graphics-compare.png', sh.size)
