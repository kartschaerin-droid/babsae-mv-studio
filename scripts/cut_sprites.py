#!/usr/bin/env python3
"""images/ 의 픽셀 에셋 시트를 잘라 images/sprites/ 에 개별 그림으로 저장 (배경 투명화)"""
import sys
from collections import deque
from PIL import Image

SRC = "images/귀여운 픽셀 오피스 게임 에셋 시트.png"
OUT = "images/sprites/"
im = Image.open(SRC).convert("RGBA")

COLORS = ["blue", "pink", "yellow", "purple"]
COLS = [(30, 200), (215, 395), (400, 585), (590, 775)]
ROWS = {"idle": (10, 158), "desk": (158, 322), "happy": (318, 460), "letter": (455, 610)}
EXTRA = {"walk": (600, 455, 760, 610), "back": (765, 455, 915, 610)}
ROOMS = {"room_blue": (37, 618, 331, 943), "room_pink": (348, 618, 628, 943),
         "room_yellow": (645, 618, 925, 943), "room_purple": (942, 618, 1220, 943),
         "director_room": (952, 92, 1490, 582)}


def diff(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a[2] - b[2]))


def cut_out(box, tol=14):
    """가장자리에서부터 비슷한 색을 따라가며 배경을 지움 (어두운 외곽선에서 멈춤)"""
    c = im.crop(box)
    px = c.load()
    w, h = c.size
    seen = [[False] * h for _ in range(w)]
    q = deque()
    for x in range(w):
        q.append((x, 0)); q.append((x, h - 1))
    for y in range(h):
        q.append((0, y)); q.append((w - 1, y))
    for x, y in q:
        seen[x][y] = True
    while q:
        x, y = q.popleft()
        cur = px[x, y]
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not seen[nx][ny]:
                n = px[nx, ny]
                # 배경: 주변과 색이 비슷 + 너무 밝지 않음(흰 몸통 보호)
                if diff(n, cur) <= tol and sum(n[:3]) < 560:
                    seen[nx][ny] = True
                    q.append((nx, ny))
        px[x, y] = (0, 0, 0, 0)
    bb = c.getbbox()
    return c.crop(bb) if bb else c


for (ci, color), (x0, x1) in zip(enumerate(COLORS), COLS):
    for state, (y0, y1) in ROWS.items():
        if state == "letter" and color == "purple":
            continue
        cut_out((x0, y0, x1, y1)).save(f"{OUT}{color}_{state}.png")
for name, box in EXTRA.items():
    cut_out(box).save(f"{OUT}{name}.png")
for name, box in ROOMS.items():
    im.crop(box).save(f"{OUT}{name}.png")
print("done")
