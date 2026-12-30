# -*- coding: utf-8 -*-
"""코트 스매시 v1.28.81 — 실사급 생성 텍스처(원목 마루 · 녹색 PVC 매트) 512×512 WebP 변환기.

  입력: /workspace/downloads/tex-gym-wood.png (1024² 체육관 원목 마루)
        /workspace/downloads/tex-bwf-mat.png  (1024² 녹색 PVC 경기 매트)
  출력: assets/textures/gym-wood.webp · assets/textures/bwf-mat.webp (512×512 · 30~80KB)

  · LANCZOS 다운스케일 · WebP 인코딩(quality 84 · method 6)
  · tileable 확인: 좌우/상하 이음새 경계 차이가 내부 인접 픽셀 차이와 같은 수준인지 실측
  python3 test/gen-textures-v12881.py
"""
import os
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'textures')
os.makedirs(OUT, exist_ok=True)

JOBS = [
    ('/workspace/downloads/tex-gym-wood.png', 'gym-wood.webp', 95),
    ('/workspace/downloads/tex-bwf-mat.png', 'bwf-mat.webp', 95),
]


def seam(a):
    """좌/우 · 상/하 이음새 경계 차이 vs 내부 인접 행/열 평균 차이 (RGB 평균 절대차, 0~255)"""
    f = a.astype(np.float32)
    lr = float(np.abs(f[:, 0] - f[:, -1]).mean())
    lri = float(np.abs(f[:, 1] - f[:, 0]).mean())
    tb = float(np.abs(f[0, :] - f[-1, :]).mean())
    tbi = float(np.abs(f[1, :] - f[0, :]).mean())
    return {'lr': round(lr, 2), 'lr_in': round(lri, 2), 'tb': round(tb, 2), 'tb_in': round(tbi, 2)}


def main():
    for src, name, q in JOBS:
        im = Image.open(src).convert('RGB')
        assert im.size == (1024, 1024), (src, im.size)
        im512 = im.resize((512, 512), Image.LANCZOS)
        dst = os.path.join(OUT, name)
        im512.save(dst, 'WEBP', quality=q, method=6)
        sz = os.path.getsize(dst)
        back = Image.open(dst).convert('RGB')
        arr = np.asarray(back)
        s = seam(arr)
        mean = arr.mean(axis=(0, 1)).round(1).tolist()
        print('%-16s %s %dx%d %6dB  mean=%s  seam=%s' % (name, back.format, back.width, back.height, sz, mean, s))
        assert 30 * 1024 <= sz <= 80 * 1024, 'size out of 30~80KB: %d' % sz
        assert back.size == (512, 512)


if __name__ == '__main__':
    main()
