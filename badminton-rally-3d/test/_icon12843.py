# -*- coding: utf-8 -*-
"""SMASH RALLY 3D PWA 아이콘 생성 (v1.28.43).

  python3 test/_icon12843.py
  -> icons/icon-192.png · icons/icon-512.png · icons/icon-maskable-512.png · icons/apple-touch-icon.png

게임 톤: 깊은 코트 그린 배경(#0a1f1a→#123f33) · 라임(#d8ff5e) 궤적 · 흰 셔틀콕.
4배 슈퍼샘플로 그린 뒤 LANCZOS 로 줄여 가장자리를 매끄럽게 만듭니다.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'icons')
os.makedirs(OUT, exist_ok=True)

TOP = np.array([8, 26, 22], dtype=np.float32)       # #081a16
BOT = np.array([19, 66, 52], dtype=np.float32)      # #134234
LIME = (216, 255, 94, 255)                          # #d8ff5e
LIME_D = (167, 214, 48, 255)
WHITE = (248, 252, 247, 255)
FEATHER = (236, 245, 240, 255)
FEATHER_SH = (203, 223, 214, 255)
CORK = (250, 250, 244, 255)
CORK_SH = (214, 222, 210, 255)
INK = (12, 40, 33, 255)


def add_layer(base, layer):
    return Image.alpha_composite(base, layer)


def render(size, maskable=False):
    SS = 4
    S = size * SS
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    x = xx / S
    y = yy / S

    # 대각선 그라디언트 + 코트 조명 글로우
    t = np.clip(0.62 * y + 0.30 * x, 0.0, 1.0)[..., None]
    bg = TOP * (1 - t) + BOT * t
    # 중심(셔틀 뒤) 라임-틸 은은한 조명
    cx, cy = 0.55, 0.44
    g = np.exp(-(((x - cx) ** 2 + (y - cy) ** 2) / (2 * 0.34 ** 2)))
    bg = bg + g[..., None] * np.array([18, 54, 38], dtype=np.float32)
    # 아래쪽 비네트
    v = np.clip((y - 0.62) / 0.5, 0, 1)[..., None]
    bg = bg * (1 - 0.22 * v)
    bg = np.clip(bg, 0, 255).astype(np.uint8)
    img = Image.fromarray(np.dstack([bg, np.full((S, S), 255, dtype=np.uint8)]), 'RGBA')

    lay = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)

    # ---------- 마스킹/스케일 기준 ----------
    # 셔틀+궤적의 무게중심을 캔버스 중앙으로 옮깁니다: any k=0.98 · maskable(중앙 80% 안전원) k=0.86
    anchor = (0.385, 0.612)
    k = 0.86 if maskable else 0.98
    def P(nx, ny):
        return ((0.5 + (nx - anchor[0]) * k) * S, (0.5 + (ny - anchor[1]) * k) * S)
    def Pbg(nx, ny):
        return (nx * S, ny * S)
    def L(px):
        return px * S * k

    # ---------- 배경의 코트 라인 (옅은 흰 선) ----------
    line_lay = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    ld = ImageDraw.Draw(line_lay)
    def court(x1, y1, x2, y2, w=0.012, a=34):
        ld.line([Pbg(x1, y1), Pbg(x2, y2)], fill=(230, 255, 240, a), width=max(1, int(w * S)))
    # 원근 코트 라인: 아래로 갈수록 벌어지는 사다리꼴 + 중앙선
    court(0.34, 0.70, 0.09, 1.02, 0.014)
    court(0.66, 0.70, 0.91, 1.02, 0.014)
    court(0.50, 0.70, 0.50, 1.02, 0.012)
    court(0.30, 0.80, 0.70, 0.80, 0.010)
    court(0.18, 0.94, 0.82, 0.94, 0.012)
    line_lay = line_lay.filter(ImageFilter.GaussianBlur(S * 0.0025))
    img = add_layer(img, line_lay)

    # ---------- 라임 스매시 궤적 아크 ----------
    trail = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    td = ImageDraw.Draw(trail)
    # 2차 베지어: 왼쪽 아래에서 셔틀 꼬리 뒤로 휘어 들어오는 궤적
    p0 = (0.035, 0.905)
    p1 = (0.105, 0.705)
    p2 = (0.245, 0.760)
    N = 120
    prev = None
    for i in range(N + 1):
        u = i / N
        bx = (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u ** 2 * p2[0]
        by = (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u ** 2 * p2[1]
        cur = P(bx, by)
        # 끝으로 갈수록 가늘게
        r = L(0.030 * (1 - 0.62 * u))
        a = int(255 * (1 - 0.18 * u))
        if prev is not None:
            td.line([prev, cur], fill=LIME[:3] + (a,), width=max(1, int(r * 2)))
        td.ellipse([cur[0] - r, cur[1] - r, cur[0] + r, cur[1] + r], fill=LIME[:3] + (a,))
        prev = cur
    # 비행 방향과 나란한 스피드 라인 (궤적 위-왼쪽)
    for (x1, y1, x2, y2, wdt) in ((0.105, 0.520, 0.190, 0.449, 0.016),
                                   (0.170, 0.388, 0.235, 0.333, 0.013),
                                   (0.235, 0.548, 0.290, 0.502, 0.011)):
        td.line([P(x1, y1), P(x2, y2)], fill=LIME[:3] + (215,), width=max(1, int(L(wdt))))
        # 양끝을 둥글게
        rr = L(wdt) / 2
        for (qx, qy) in ((x1, y1), (x2, y2)):
            q = P(qx, qy)
            td.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=LIME[:3] + (215,))
    trail = trail.filter(ImageFilter.GaussianBlur(S * 0.0012))
    img = add_layer(img, trail)

    # ---------- 셔틀콕 ----------
    ang = math.radians(-40)              # 꼬리 → 코르크 방향(오른쪽 위)
    dx, dy = math.cos(ang), math.sin(ang)
    px_, py_ = -dy, dx                   # 진행 방향의 수직(오른쪽 아래)

    cxy = (0.50, 0.50)
    def along(a, s):
        """중심에서 진행방향 a(단위: 캔버스 비율), 수직 s 만큼 떨어진 점"""
        return P(cxy[0] + dx * a + px_ * s, cxy[1] + dy * a + py_ * s)

    sh = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)

    # 그림자(셔틀 아래 은은한)
    sh_off = (0.0, 0.028)
    # 깃털 부채꼴: 코르크 뒤(–a 방향)로 벌어지는 원뿔
    base_a = 0.115                       # 깃털 시작(코르크에 붙는 곳)
    rim_a = -0.365                       # 깃털 끝(원뿔 입구)
    rim_h = 0.215                        # 입구 반폭
    base_h = 0.052
    # 부채꼴 실루엣 (rim 은 살짝 바깥으로 볼록한 호)
    pts = [along(base_a, -base_h)]
    for i in range(25):
        u = i / 24.0
        s = -rim_h + 2 * rim_h * u
        bulge = 0.030 * math.cos((u - 0.5) * math.pi)   # 입구 가운데가 살짝 더 멀리
        pts.append(along(rim_a - bulge, s))
    pts.append(along(base_a, base_h))
    sd.polygon(pts, fill=FEATHER)

    # 깃털 결: 부채꼴을 6조각으로 나눈다 (밝고 어두운 교대 + 틈)
    NF = 6
    for i in range(NF):
        u0 = -1 + 2 * i / NF
        u1 = -1 + 2 * (i + 1) / NF
        gap = 0.045
        a0 = max(-1, u0 + gap)
        a1 = min(1, u1 - gap)
        def edge(u):
            s = rim_h * u
            bulge = 0.030 * math.cos((u * 0.5) * math.pi) * -1  # u in -1..1
            return s, rim_a - 0.030 * math.cos((u / 2) * math.pi) * -1
        # 실제 호: u∈[-1,1] → cos((u/2)*π) ∈ [0,1]
        def rim_pt(u):
            s = rim_h * u
            return along(rim_a - 0.030 * math.cos(u * math.pi / 2), s)
        def base_pt(u):
            return along(base_a, base_h * u)
        quad = [base_pt(a0), rim_pt(a0 if i > 0 else u0), rim_pt(a1 if i < NF - 1 else u1), base_pt(a1)]
        # 틈을 만들기 위해 각 조각을 살짝 안쪽으로
        col = FEATHER if i % 2 == 0 else FEATHER_SH
        sd.polygon(quad, fill=col)
    # 깃털 사이 틈(어두운 틈선) — 밑동에서 입구까지
    for i in range(1, NF):
        u = -1 + 2 * i / NF
        sd.line([along(base_a, base_h * u), along(rim_a - 0.030 * math.cos(u * math.pi / 2), rim_h * u)],
                fill=(92, 128, 112, 190), width=max(1, int(L(0.007))))

    # 깃털 밑동 라임 테이프 밴드 (코르크 가까이)
    band_a0, band_a1 = 0.070, 0.028
    band = [along(band_a0, -0.062), along(band_a0, 0.062), along(band_a1, 0.074), along(band_a1, -0.074)]
    sd.polygon(band, fill=LIME)
    # 밴드 아래 얇은 그림자
    band_sh = [along(band_a1, -0.074), along(band_a1, 0.074), along(band_a1 - 0.016, 0.076), along(band_a1 - 0.016, -0.076)]
    sd.polygon(band_sh, fill=LIME_D)

    # 코르크(둥근 머리): 원 + 살짝 뒤로 이어지는 목
    cork_c = along(0.165, 0.0)
    cr = L(0.098)
    # 목(깃털-코르크 연결)
    neck = [along(0.100, -0.058), along(0.100, 0.058), along(0.160, 0.060), along(0.160, -0.060)]
    sd.polygon(neck, fill=CORK_SH)
    sd.ellipse([cork_c[0] - cr, cork_c[1] - cr, cork_c[0] + cr, cork_c[1] + cr], fill=CORK)
    # 코르크 아래쪽 음영(입체감) — 원 안쪽 아래-오른쪽 초승달
    sh_c = (cork_c[0] + L(0.020), cork_c[1] + L(0.022))
    sd.ellipse([sh_c[0] - cr * 0.99, sh_c[1] - cr * 0.99, sh_c[0] + cr * 0.99, sh_c[1] + cr * 0.99],
               fill=(208, 219, 205, 255))
    # 다시 밝은 부분을 살짝 위로 올려 초승달만 남김
    hl_c = (cork_c[0] - L(0.014), cork_c[1] - L(0.016))
    sd.ellipse([hl_c[0] - cr * 0.86, hl_c[1] - cr * 0.86, hl_c[0] + cr * 0.86, hl_c[1] + cr * 0.86],
               fill=CORK)
    # 코르크 하이라이트 점
    sd.ellipse([cork_c[0] - cr * 0.55, cork_c[1] - cr * 0.62, cork_c[0] - cr * 0.03, cork_c[1] - cr * 0.10],
               fill=(255, 255, 252, 235))
    # 코르크-깃털 접합선
    sd.line([along(0.102, -0.056), along(0.102, 0.056)], fill=(186, 200, 188, 255), width=max(1, int(L(0.010))))

    sh = sh.filter(ImageFilter.GaussianBlur(S * 0.0008))
    img = add_layer(img, sh)

    return img.resize((size, size), Image.LANCZOS).convert('RGB')


def main():
    ic512 = render(512, maskable=False)
    ic192 = render(192, maskable=False)
    icm512 = render(512, maskable=True)
    apple = ic512.resize((180, 180), Image.LANCZOS)
    ic512.save(os.path.join(OUT, 'icon-512.png'), optimize=True)
    ic192.save(os.path.join(OUT, 'icon-192.png'), optimize=True)
    icm512.save(os.path.join(OUT, 'icon-maskable-512.png'), optimize=True)
    apple.save(os.path.join(OUT, 'apple-touch-icon.png'), optimize=True)
    print('icons written:', sorted(os.listdir(OUT)))


if __name__ == '__main__':
    main()
