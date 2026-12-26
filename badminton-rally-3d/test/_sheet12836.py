"""v1.28.36 — 캡처 컨택트 시트(검토용).

  python3 test/_sheet12836.py <tag> [prefix] [views] [outname]
"""
import os
import sys
from PIL import Image, ImageDraw

OUT = '/workspace/work/badminton-rally-3d/badminton-rally-3d/downloads'
TAG = sys.argv[1] if len(sys.argv) > 1 else 'cur'
PREFIX = sys.argv[2] if len(sys.argv) > 2 else 'jsm12836'
VIEWS = (sys.argv[3] if len(sys.argv) > 3 else 'game,side,diag,backclose').split(',')
OUTN = sys.argv[4] if len(sys.argv) > 4 else ('sheet12836-%s-%s.png' % (PREFIX, TAG))
STAGES = ['load', 'drop', 'prehit', 'hit', 'follow', 'recover']
# 390x844 셀을 세로로 긴 비율 유지 축소
CW, CH = 250, 540
sheet = Image.new('RGB', (CW * len(VIEWS), (CH + 20) * len(STAGES)), (18, 20, 24))
d = ImageDraw.Draw(sheet)
for c, v in enumerate(VIEWS):
    for r, s in enumerate(STAGES):
        fp = os.path.join(OUT, '%s-%s-%s-%s.png' % (PREFIX, TAG, v, s))
        if not os.path.exists(fp):
            continue
        im = Image.open(fp).convert('RGB').resize((CW, CH))
        x, y = c * CW, r * (CH + 20)
        sheet.paste(im, (x, y + 20))
        d.text((x + 6, y + 4), '%s · %s · %s' % (TAG, v, s), fill=(255, 220, 90))
sheet.save(os.path.join(OUT, OUTN))
print(os.path.join(OUT, OUTN))
