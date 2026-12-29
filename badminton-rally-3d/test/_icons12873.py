# -*- coding: utf-8 -*-
"""v1.28.73 — 새 앱 아이콘(시우 & 하린 투샷 downloads/icon-duo-opt3.png) 정사각 크롭·선명 리사이즈
 + 스플래시 키아트(assets/keyart-splash.jpg) 재구성.

  · icons/icon-512.png · icon-192.png · apple-touch-icon.png(180) · icon-maskable-512.png(가장자리 블러 확장 + 아트 82% 중앙)
  · assets/keyart-splash.jpg (1080×1920): 딥 에메랄드 배경 + 두 사람 투샷 키아트(위/아래 페더) + 라임 글로우
  · 인게임 로고는 index.html 의 DOM(.splash-logo) 으로 얹어 가독성을 보장합니다.
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

ROOT = '/workspace/work/badminton-rally-3d/badminton-rally-3d'
SRC = '/workspace/downloads/icon-duo-opt3.png'


def square_crop(im):
    w, h = im.size
    s = min(w, h)
    return im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))


def make_icons():
    src = Image.open(SRC).convert('RGB')
    sq = square_crop(src)
    out = {}
    # 일반 아이콘 (선명: LANCZOS + 약한 언샤프)
    for name, size in (('icon-512.png', 512), ('icon-192.png', 192), ('apple-touch-icon.png', 180)):
        im = sq.resize((size, size), Image.LANCZOS)
        im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=55, threshold=2))
        p = os.path.join(ROOT, 'icons', name)
        im.save(p, optimize=True)
        out[name] = os.path.getsize(p)
    # 마스커블 — 가장자리 블러 확장 배경 + 아트 82% 중앙 (원형 크롭 안전영역)
    M = 512
    bg = ImageEnhance.Brightness(sq.resize((M, M), Image.LANCZOS).filter(ImageFilter.GaussianBlur(26))).enhance(0.72)
    art = sq.resize((int(M * 0.82), int(M * 0.82)), Image.LANCZOS)
    art = art.filter(ImageFilter.UnsharpMask(radius=1.2, percent=55, threshold=2))
    ox = (M - art.size[0]) // 2
    mask = Image.new('L', art.size, 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle((0, 0, art.size[0] - 1, art.size[1] - 1), radius=30, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(6))
    bg.paste(art, (ox, ox), mask)
    p = os.path.join(ROOT, 'icons', 'icon-maskable-512.png')
    bg.save(p, optimize=True)
    out['icon-maskable-512.png'] = os.path.getsize(p)
    return out


def make_splash():
    W, H = 1080, 1920
    src = Image.open(SRC).convert('RGB')
    sq = square_crop(src)
    # 1) 배경: 아트 cover 확대 + 강한 블러 + 어둡게
    k = max(W / sq.size[0], H / sq.size[1])
    bg = sq.resize((int(sq.size[0] * k) + 1, int(sq.size[1] * k) + 1), Image.LANCZOS)
    bx = (bg.size[0] - W) // 2
    bg = bg.crop((bx, 0, bx + W, H)).filter(ImageFilter.GaussianBlur(46))
    bg = ImageEnhance.Brightness(bg).enhance(0.42)
    bg = ImageEnhance.Color(bg).enhance(0.85)
    base = Image.new('RGB', (W, H), (6, 30, 24))
    base.paste(bg, (0, 0))
    # 딥 에메랄드 세로 그라데이션 (위·아래 어둡게)
    grad = Image.new('L', (1, H))
    for y in range(H):
        t = y / H
        if t < 0.20:
            a = 150 + (1 - t / 0.20) * 90
        elif t > 0.72:
            a = 120 + (t - 0.72) / 0.28 * 120
        else:
            a = 130
        grad.putpixel((0, y), int(min(245, a)))
    grad = grad.resize((W, H))
    dark = Image.new('RGB', (W, H), (5, 26, 20))
    base = Image.composite(dark, base, grad)

    # 2) 라임/스카이 글로우 (두 사람 뒤)
    glow = Image.new('RGB', (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((W // 2 - 470, 430, W // 2 + 470, 1370), fill=(38, 92, 48))
    gd.ellipse((W // 2 - 200, 760, W // 2 + 260, 1180), fill=(112, 150, 62))
    glow = glow.filter(ImageFilter.GaussianBlur(110))
    base = Image.blend(base, Image.eval(base, lambda v: min(255, v + 40)), 0.0)  # keep
    base = ImageChopsAdd(base, glow, 0.55)

    # 3) 키아트 — 폭 1120 으로 확대해 중앙 배치, 위/아래 페더 마스크로 배경과 융합
    AW = 1120
    art = sq.resize((AW, AW), Image.LANCZOS)
    art = art.filter(ImageFilter.UnsharpMask(radius=1.6, percent=65, threshold=2))
    ay = 320
    mask = Image.new('L', (AW, AW), 255)
    md = ImageDraw.Draw(mask)
    for y in range(AW):
        if y < 170:
            v = int(255 * (y / 170) ** 1.7)
            md.line((0, y, AW, y), fill=v)
        elif y > AW - 190:
            v = int(255 * max(0.0, (AW - y) / 190) ** 1.5)
            md.line((0, y, AW, y), fill=v)
    ax = (W - AW) // 2
    base.paste(art, (ax, ay), mask)

    # 4) 상단 딥 에메랄드 스크림(로고 자리) · 하단 스크림(로딩 바 자리)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for y in range(0, 330):
        a = int(214 * (1 - y / 330) ** 1.5)
        od.line((0, y, W, y), fill=(4, 22, 16, a))
    for y in range(H - 470, H):
        t = (y - (H - 470)) / 470
        a = int(236 * t ** 1.35)
        od.line((0, y, W, y), fill=(3, 18, 13, a))
    base = Image.alpha_composite(base.convert('RGBA'), ov).convert('RGB')

    # 5) 미세 비네트
    vig = Image.new('L', (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse((-W * 0.25, -H * 0.12, W * 1.25, H * 1.12), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160))
    dark2 = ImageEnhance.Brightness(base).enhance(0.62)
    base = Image.composite(base, dark2, vig)

    p = os.path.join(ROOT, 'assets', 'keyart-splash.jpg')
    base.save(p, 'JPEG', quality=86, optimize=True, progressive=True)
    return os.path.getsize(p)


def ImageChopsAdd(im1, im2, k):
    from PIL import ImageChops
    add = ImageChops.add(im1, im2)
    return Image.blend(im1, add, k)


if __name__ == '__main__':
    ic = make_icons()
    print('icons', ic)
    print('splash', make_splash())
