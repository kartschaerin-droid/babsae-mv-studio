#!/usr/bin/env python3
"""bible-bot · 「이곳에 남은 뱁새」 캐릭터 시트 v3 생성기.

출력 (01_bible/):
  character_sheet_360.png          8방향 턴어라운드 (0~315°, 45° 간격) + 높이 가이드
  character_sheet_expressions.png  정면 표정 9종 (모두 안경 착용)
  character_sheet_actions.png      기본 동작 8종
모든 도형은 4배(SS) 크기로 그린 뒤 LANCZOS로 줄인다(슈퍼샘플링).
색은 character_bible.md 팔레트 HEX만 사용한다.
실행: .venv/bin/python scripts/make_character_sheet.py
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "01_bible")
SS = 4

# ---------------------------------------------------------------- 팔레트 (바이블 8장)
PAL = {
    "paper": "#F7F2E8",   # 1 종이 크림 (배경)
    "white": "#FBF8F3",   # 2 뱁새 흰색
    "sh1": "#EEE6E8",     # 3 핑크 그늘
    "sh2": "#D9D2DE",     # 4 라벤더 그늘
    "grey": "#8C8590",    # 5 깃 중간 회색
    "dark": "#4F4A50",    # 6 깃 짙은 회색 (날개끝·꼬리·부리·다리·눈썹)
    "ink": "#3B3940",     # 7 안경 차콜 (안경·눈)
    "blue": "#7FA6D6",    # 8 사원증 블루
    "blue2": "#5F86B8",   # 9 블루 그늘
    "cheek": "#F2C9C9",   # 10 볼 핑크
    "sky": "#C9D6EA",     # 11 사무실 하늘빛
    "sun": "#F3DDB0",     # 12 오후 햇살
    # 바이블 2·7장 보조색
    "light": "#BDB5BD",   # 날개 밝은 회색
    "line": "#A79FA8",    # 몸 외곽 색연필 선
    # 이펙트 전용 (바이블 8장 하단)
    "flame": "#F2A65A", "spark": "#F5D77A", "tear": "#A9C7E8",
    "mouth": "#E8817E", "gloom": "#9DB0D8",
}


def C(name, a=255):
    h = PAL[name]
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), a)


FONT_PATH = "/System/Library/Fonts/AppleSDGothicNeo.ttc"


def font(sz, w="regular"):
    idx = {"regular": 0, "medium": 2, "semibold": 4, "bold": 6, "light": 8}[w]
    try:
        return ImageFont.truetype(FONT_PATH, int(sz), index=idx)
    except Exception:
        return ImageFont.load_default()


# ---------------------------------------------------------------- 몸 프로파일 (H 단위)
YC, BT, BB, WH = 0.55, 0.55, 0.35, 0.465   # 최대폭 높이 55%, 반폭 0.45H(=W 0.90H)
SIDE_STRETCH = 0.05                         # 측면에서 앞뒤 길이 +5%
EYE_PHI, EYE_Y = 19.0, 0.315
BEAK_Y = 0.355
LENS_R, LENS_FWD = 0.085, 0.05
LANY_Y, CLIP_Y = 0.42, 0.66
STRAP_PHI = 42          # 앞 목줄 시작 각도 (얼굴 아래 양옆)
BAND_PHI = 128          # 이 각도보다 뒤쪽에서만 목 뒤 가로줄이 보임 (그 사이는 솜털 속)
CARD_W, CARD_H = 0.09, 0.12


def prof(y):
    if y < YC:
        u, p = (y - YC) / BT, 2.0
    else:
        u, p = (y - YC) / BB, 2.0
    if abs(u) >= 1:
        return 0.0
    return WH * (1 - abs(u) ** p) ** (1 / p)


class Rig:
    def __init__(self, S, X0, Y0, th_deg):
        self.S, self.X0, self.Y0 = S, X0, Y0
        self.td = th_deg
        self.th = math.radians(th_deg)
        self.k = 1 + SIDE_STRETCH * abs(math.sin(self.th))

    def R(self, y):
        return prof(y) * self.k

    def P(self, x, y):
        return ((self.X0 + x) * self.S, (self.Y0 + y) * self.S)

    def surf(self, phi, y, k=1.0):
        ps = math.radians(phi) + self.th
        r = self.R(y) * k
        return [r * math.sin(ps), y, r * math.cos(ps)]

    def off(self, p, lat=0.0, fwd=0.0, up=0.0):
        c, s = math.cos(self.th), math.sin(self.th)
        return [p[0] + lat * c + fwd * s, p[1] - up, p[2] - lat * s + fwd * c]

    def pp(self, p):
        return self.P(p[0], p[1])


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def ell(d, cx, cy, rx, ry, **kw):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)


# ---------------------------------------------------------------- 몸통 (텍스처 매핑)
def body_image(rig, hide_wing=(), seed=7):
    S, th, k = rig.S, rig.th, rig.k
    bx0, bx1, by0, by1 = -0.58 * k, 0.58 * k, -0.06, 0.96
    W, Hh = int((bx1 - bx0) * S), int((by1 - by0) * S)
    xs = bx0 + (np.arange(W) + 0.5) / S
    ys = by0 + (np.arange(Hh) + 0.5) / S
    X, Y = np.meshgrid(xs, ys)
    top = Y < YC
    u = np.where(top, (Y - YC) / BT, (Y - YC) / BB)
    p = np.where(top, 2.0, 2.0)
    a = WH * k
    F = ((np.abs(X) / a) ** p + np.abs(u) ** p) ** (1 / p)
    ang = np.arctan2(Y - 0.5, X / k)
    nz = (0.010 * np.sin(ang * 41 + 1.3) + 0.007 * np.sin(ang * 73 + 0.4)
          + 0.005 * np.sin(ang * 127 + 2.1) + 0.007 * np.sin(ang * 211 + 0.7) + 0.005 * np.sin(ang * 317 + 1.9))
    mask = F < 1 + nz

    base = np.clip(1 - np.abs(u) ** p, 0, 1) ** (1 / p)
    Rrow = np.maximum(a * base, 1e-4)
    psi = np.arcsin(np.clip(X / Rrow, -1, 1))
    phi = (np.degrees(psi - th) + 180) % 360 - 180

    # 수채 그늘: 화면 고정 광원(오른쪽 위)
    nx = np.clip(X / a, -1, 1)
    ny = np.clip(u, -1, 1) * 0.95
    nzv = np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0, 1))
    L = np.array([0.42, -0.55, 0.72])
    L /= np.linalg.norm(L)
    sh = nx * L[0] + ny * L[1] + nzv * L[2]
    sh += 0.045 * np.sin(X * 23 + Y * 17) + 0.03 * np.sin(-X * 31 + Y * 41 + 1)

    col = np.empty((Hh, W, 3), np.uint8)
    col[:] = C("white")[:3]
    col[sh < 0.33] = C("sh1")[:3]
    col[sh < 0.04] = C("sh2")[:3]

    # 접힌 날개 (몸 표면 텍스처, 좌우 대칭)
    aa = np.abs(phi)
    side = np.sign(phi)
    ua, wa = (aa - 121) / 34, (Y - 0.64) / 0.18
    cr, sr = math.cos(0.55), math.sin(0.55)
    uw, ww = ua * cr + wa * sr, -ua * sr + wa * cr
    taper = 1 + 0.35 * np.clip(uw, 0, None)          # 뒤·아래로 갈수록 가늘어지는 물방울형
    inw = ((uw / 1.25) ** 2 + (ww * taper) ** 2) < 1
    for s in hide_wing:
        inw &= ~(side == s)
    dzn = 0.9 * uw + 0.3 * ww
    col[inw & (dzn < -0.42)] = C("light")[:3]
    col[inw & (dzn >= -0.42)] = C("grey")[:3]
    col[inw & (dzn > 0.12)] = C("dark")[:3]
    feather = inw & (dzn > 0.12) & (np.abs(((uw * 1.0 - ww * 0.7) * 2.4) % 1 - 0.5) > 0.465)
    col[feather] = C("grey")[:3]
    rim = inw & (((uw / 1.25) ** 2 + (ww * taper) ** 2) > 0.88) & (dzn < 0.12)
    col[rim] = C("grey")[:3]

    alpha = (mask * 255).astype(np.uint8)
    rgba = np.dstack([col, alpha])
    img = Image.fromarray(rgba)

    # 외곽 색연필 선 + 솜털 획
    m = Image.fromarray(alpha)
    t = max(3, int(0.006 * S) | 1)
    er = np.array(m.filter(ImageFilter.MinFilter(t)))
    edge = (alpha > 0) & (er == 0)
    e = np.array(img)
    e[edge] = C("line")
    img = Image.fromarray(e)
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    eys, exs = np.nonzero(edge)
    if len(eys):
        idx = rng.choice(len(eys), size=min(1900, len(eys)), replace=False)
        for i in idx:
            px, py = exs[i], eys[i]
            hx, hy = bx0 + px / S, by0 + py / S
            vx, vy = hx / k, (hy - 0.52)
            n = math.hypot(vx, vy) or 1
            vx, vy = vx / n, vy / n
            ln = (0.010 + 0.022 * rng.random()) * S
            jit = (rng.random() - 0.5) * 0.9
            vx2, vy2 = vx * math.cos(jit) - vy * math.sin(jit), vx * math.sin(jit) + vy * math.cos(jit)
            r = rng.random()
            wd = max(2, int(0.0026 * S))
            if r < 0.5:   # 바깥으로 뻗는 보송 잔털 (살짝 휨)
                mx, my = px + vx2 * ln * 0.5 + vy2 * ln * 0.12, py + vy2 * ln * 0.5 - vx2 * ln * 0.12
                d.line([(px, py), (mx, my), (px + vx2 * ln, py + vy2 * ln)], fill=C("line"), width=wd, joint="curve")
            elif r < 0.75:  # 안쪽 하이라이트 결
                d.line([(px - vx2 * ln * 0.9, py - vy2 * ln * 0.9), (px + vx2 * ln * 0.3, py + vy2 * ln * 0.3)],
                       fill=C("white"), width=max(2, int(0.0042 * S)))
            else:           # 안쪽 연한 그늘 해칭
                d.line([(px - vx2 * ln * 1.4, py - vy2 * ln * 1.4), (px - vx2 * ln * 0.2, py - vy2 * ln * 0.2)],
                       fill=C("sh1"), width=wd)
    # 몸 안쪽 색연필 해칭 (그늘 영역 45도 사선)
    ys2, xs2 = np.nonzero((alpha > 0) & (col.sum(axis=2) < 3 * 238) & (col.sum(axis=2) > 3 * 200))
    if len(ys2):
        for i in rng.choice(len(ys2), size=min(900, len(ys2)), replace=False):
            x0, y0 = xs2[i], ys2[i]
            ln = 0.016 * S
            d.line([(x0, y0), (x0 + ln * 0.7, y0 - ln * 0.7)], fill=C("sh2"), width=max(2, int(0.0022 * S)))
    return img, (bx0, by0), alpha


# ---------------------------------------------------------------- 부품
def draw_tail(d, rig, alpha_deg=24, length=0.56):
    """긴 꼬리깃 2장. 끝은 둥글게 모이고, 끝 안쪽에 흰 초승달(독창 포인트 ③)."""
    S, th = rig.S, rig.th
    y0 = 0.76
    base = rig.off([0, y0, 0], fwd=-0.85 * rig.R(y0))
    al = math.radians(alpha_deg)
    N = 30
    pts = []
    for i in range(N + 1):
        t = i / N
        x = base[0] + t * length * math.cos(al) * (-math.sin(th))
        y = y0 + t * length * math.sin(al)
        pts.append((x, y))
    hw0 = math.hypot(0.058 * math.cos(th), 0.042)

    def outline(scale, t0=0.0, t1=1.0, cap=True):
        L_, R_ = [], []
        for i in range(N + 1):
            t = i / N
            if t < t0 - 1e-9 or t > t1 + 1e-9:
                continue
            j0, j1 = max(i - 1, 0), min(i + 1, N)
            tx, ty = pts[j1][0] - pts[j0][0], pts[j1][1] - pts[j0][1]
            n = math.hypot(tx, ty) or 1
            nx, ny = -ty / n, tx / n
            hw = hw0 * (1 - 0.35 * t) * scale
            L_.append(rig.P(pts[i][0] + nx * hw, pts[i][1] + ny * hw))
            R_.append(rig.P(pts[i][0] - nx * hw, pts[i][1] - ny * hw))
        capp, cap0 = [], []
        if cap:
            tx0, ty0 = pts[2][0] - pts[0][0], pts[2][1] - pts[0][1]
            n0 = math.hypot(tx0, ty0) or 1
            tx0, ty0 = tx0 / n0, ty0 / n0
            hwb = hw0 * scale
            for k in range(1, 12):
                a = math.pi * k / 12
                cap0.append(rig.P(pts[0][0] - (-ty0) * hwb * math.cos(a) - tx0 * hwb * 0.8 * math.sin(a),
                                  pts[0][1] - tx0 * hwb * math.cos(a) - ty0 * hwb * 0.8 * math.sin(a)))
            tx, ty = pts[N][0] - pts[N - 2][0], pts[N][1] - pts[N - 2][1]
            n = math.hypot(tx, ty) or 1
            tx, ty, nx, ny = tx / n, ty / n, -ty / n, tx / n
            hw = hw0 * 0.65 * scale
            for k in range(1, 12):
                a = math.pi * k / 12
                capp.append(rig.P(pts[N][0] + nx * hw * math.cos(a) + tx * hw * 1.3 * math.sin(a),
                                  pts[N][1] + ny * hw * math.cos(a) + ty * hw * 1.3 * math.sin(a)))
        return L_ + capp + R_[::-1] + cap0
    lw = max(2, int(0.004 * S))
    d.polygon(outline(1.0), fill=C("grey"), outline=C("dark"), width=lw)
    d.polygon(outline(0.62, 0.08, 1.0), fill=C("dark"))
    # 깃 2장 사이 갈라짐 선
    mid = [rig.P(*pts[i]) for i in range(int(N * 0.35), N + 1)]
    d.line(mid, fill=C("grey"), width=lw)
    # 초승달
    tx, ty = pts[N][0] - pts[N - 3][0], pts[N][1] - pts[N - 3][1]
    n = math.hypot(tx, ty) or 1
    tx, ty = tx / n, ty / n
    cx, cy = pts[N][0] - tx * hw0 * 0.15, pts[N][1] - ty * hw0 * 0.15
    cr = hw0 * 0.6
    pc = rig.P(cx, cy)
    ell(d, pc[0], pc[1], cr * S, cr * S, fill=C("white"))
    pc2 = rig.P(cx - tx * cr * 0.6, cy - ty * cr * 0.6)
    ell(d, pc2[0], pc2[1], cr * 0.85 * S, cr * 0.85 * S, fill=C("dark"))


def draw_leg(d, rig, lat, fwd_hip, fwd_foot, lift):
    S, th = rig.S, rig.th
    hip = rig.off([0, 0.84, 0], lat=lat, fwd=fwd_hip)
    foot = rig.off([0, 1.0 - lift, 0], lat=lat, fwd=fwd_foot)
    w = max(3, int(0.017 * S))
    d.line([rig.pp(hip), rig.pp(foot)], fill=C("dark"), width=w)
    fx, fy = rig.pp(foot)
    for beta, ln in ((-38, 0.05), (0, 0.06), (38, 0.05), (180, 0.034)):
        b = math.radians(beta) + th
        dx = math.sin(b) * ln
        dz = math.cos(b)
        dy = 0.006 + 0.010 * dz
        d.line([(fx, fy), (fx + dx * S, fy + dy * S)], fill=C("dark"), width=max(2, int(0.012 * S)), joint="curve")
    ell(d, fx, fy, w * 0.6, w * 0.6, fill=C("dark"))


def draw_card(img, rig, swing=0.0):
    S, th = rig.S, rig.th
    cw, ch = int(CARD_W * S), int(CARD_H * S)
    card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    lw = max(2, int(0.004 * S))
    cd.rounded_rectangle([0, 0, cw - 1, ch - 1], radius=int(cw * 0.14), fill=C("blue"), outline=C("blue2"), width=lw)
    cd.rounded_rectangle([cw * 0.36, ch * 0.06, cw * 0.64, ch * 0.12], radius=int(cw * 0.03), fill=C("blue2"))
    ix0, iy0, ix1, iy1 = cw * 0.13, ch * 0.18, cw * 0.87, ch * 0.88
    cd.rectangle([ix0, iy0, ix1, iy1], fill=C("white"))
    # 사진칸: 유리색 바다 배경 + 자기 얼굴
    px0, py0, px1, py1 = cw * 0.22, ch * 0.24, cw * 0.78, ch * 0.64
    cd.rectangle([px0, py0, px1, py1], fill=C("sky"))
    fcx, fcy, fr = (px0 + px1) / 2, py1, (px1 - px0) * 0.42
    cd.pieslice([fcx - fr, fcy - fr * 1.25, fcx + fr, fcy + fr * 1.25], 180, 360, fill=C("white"), outline=C("line"), width=max(1, lw // 2))
    for sx in (-1, 1):
        ell(cd, fcx + sx * fr * 0.36, fcy - fr * 0.62, fr * 0.09, fr * 0.11, fill=C("ink"))
        ell(cd, fcx + sx * fr * 0.36, fcy - fr * 0.62, fr * 0.27, fr * 0.27, outline=C("ink"), width=max(1, lw // 3))
    cd.polygon([(fcx - fr * 0.1, fcy - fr * 0.45), (fcx + fr * 0.1, fcy - fr * 0.45), (fcx, fcy - fr * 0.32)], fill=C("dark"))
    # 이름·번호 자리 (글자 대신 줄 2개)
    cd.line([(cw * 0.26, ch * 0.73), (cw * 0.74, ch * 0.73)], fill=C("grey"), width=max(2, lw))
    cd.line([(cw * 0.36, ch * 0.81), (cw * 0.64, ch * 0.81)], fill=C("light"), width=max(2, lw))

    comp = max(abs(math.cos(th)), 0.16)
    card = card.resize((max(2, int(cw * comp)), ch), Image.LANCZOS)
    if math.cos(th) < 0:
        card = Image.new("RGBA", card.size, C("blue"))
    clip = rig.surf(0, CLIP_Y, 1.07)
    px, py = rig.P(clip[0], CLIP_Y + 0.022)
    big = Image.new("RGBA", (ch * 2 + 4, ch * 2 + 4), (0, 0, 0, 0))
    big.paste(card, (big.width // 2 - card.width // 2, big.height // 2), card)
    big = big.rotate(swing, resample=Image.BICUBIC, center=(big.width / 2, big.height / 2))
    img.alpha_composite(big, (int(px - big.width / 2), int(py - big.height / 2)))
    # 클립
    cx, cy = rig.pp(clip)
    cwid = 0.016 * S * max(abs(math.cos(th)), 0.45)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx - cwid, cy - 0.016 * S, cx + cwid, cy + 0.024 * S], radius=int(0.006 * S),
                        fill=C("light"), outline=C("grey"), width=max(2, int(0.003 * S)))


def draw_knot(d, x, y, S):
    r = 0.025 * S
    lw = max(2, int(0.003 * S))
    for sx in (-1, 1):
        d.polygon([(x, y), (x + sx * r * 1.6, y - r * 0.9), (x + sx * r * 1.7, y + r * 0.7)],
                  fill=C("blue"), outline=C("blue2"), width=lw)
    d.line([(x, y), (x - r * 0.6, y + r * 1.8)], fill=C("blue2"), width=max(2, int(0.007 * S)))
    d.line([(x, y), (x + r * 0.7, y + r * 1.7)], fill=C("blue2"), width=max(2, int(0.007 * S)))
    ell(d, x, y, r * 0.55, r * 0.55, fill=C("blue2"))


def surface_path(rig, phis, ys, ks):
    return [rig.surf(f, y, k) for f, y, k in zip(phis, ys, ks)]


def draw_path_visible(d, rig, pts, color, width, zmin=0.0):
    for a, b in zip(pts[:-1], pts[1:]):
        if (a[2] + b[2]) / 2 > zmin:
            d.line([rig.pp(a), rig.pp(b)], fill=color, width=width, joint="curve")


def draw_lanyard(d, rig, front_ok=True):
    S = rig.S
    w = max(3, int(0.024 * S))
    n = 40
    # 목 뒤 가로 줄: BAND_PHI보다 뒤쪽만 (옆구리 구간은 솜털 속에 파묻힘)
    phis = [BAND_PHI + (360 - 2 * BAND_PHI) * i / n for i in range(n + 1)]
    back = surface_path(rig, phis, [LANY_Y + 0.01 * math.sin(math.pi * i / n) for i in range(n + 1)], [1.02] * (n + 1))
    draw_path_visible(d, rig, back, C("blue"), w)
    draw_path_visible(d, rig, [[p[0], p[1] + 0.009, p[2]] for p in back], C("blue2"), max(2, int(0.004 * S)))
    knot = None
    for s in (1, -1):
        ts = [i / 30 for i in range(31)]
        pts = surface_path(rig, [s * STRAP_PHI * (1 - t) for t in ts], [LANY_Y + (CLIP_Y - LANY_Y) * t for t in ts],
                           [1.02 + 0.05 * t for t in ts])
        draw_path_visible(d, rig, pts, C("blue"), w)
        draw_path_visible(d, rig, [[p[0] + 0.008 * s * abs(math.cos(rig.th)), p[1] + 0.006, p[2]] for p in pts], C("blue2"), max(2, int(0.004 * S)))
        if s == 1:
            knot = pts[11]
    if knot is not None and knot[2] > 0:
        draw_knot(d, *rig.pp(knot), S)


def draw_eye(d, cx, cy, S, comp, kind, side, look=(0.0, 0.0)):
    ew, eh = 0.036 * S * comp, 0.043 * S
    lw = max(2, int(0.008 * S))
    lx, ly = look[0] * S, look[1] * S
    if kind == "dot":
        ell(d, cx + lx, cy + ly, ew, eh, fill=C("ink"))
        ell(d, cx + lx + ew * 0.32, cy + ly - eh * 0.34, ew * 0.36, ew * 0.36, fill=C("white"))
        ell(d, cx + lx - ew * 0.34, cy + ly + eh * 0.38, ew * 0.16, ew * 0.16, fill=C("white"))
    elif kind in ("big", "big_tear", "sparkle"):
        bw, bh = ew * 1.5, eh * 1.4
        ell(d, cx, cy, bw, bh, fill=C("ink"))
        if kind == "big_tear":
            d.chord([cx - bw * 1.08, cy - bh * 0.2, cx + bw * 1.08, cy + bh * 1.1], 0, 180, fill=C("tear"))
        ell(d, cx + bw * 0.3, cy - bh * 0.32, bw * 0.38, bw * 0.38, fill=C("white"))
        ell(d, cx - bw * 0.32, cy + bh * 0.34, bw * 0.18, bw * 0.18, fill=C("white"))
        if kind == "sparkle":
            for k in (0, 1):
                ox = cx + side * bw * (0.75 + 0.25 * k)
                oy = cy - bh * (0.85 - 0.1 * k)
                d.line([(ox, oy), (ox + side * bw * 0.35, oy - bh * 0.35)], fill=C("ink"), width=lw)
    elif kind == "happy":
        d.arc([cx - ew * 1.2, cy - eh * 0.8, cx + ew * 1.2, cy + eh * 1.0], 195, 345, fill=C("ink"), width=lw)
    elif kind == "wink":
        s = -side
        d.line([(cx - s * ew, cy - eh * 0.6), (cx + s * ew, cy), (cx - s * ew, cy + eh * 0.6)], fill=C("ink"), width=lw, joint="curve")
    elif kind in ("half", "half_tear"):
        d.chord([cx - ew * 1.05, cy - eh * 0.9, cx + ew * 1.05, cy + eh * 0.95], 0, 180, fill=C("ink"))
        d.line([(cx - ew * 1.35, cy - side * 0 - eh * 0.02), (cx + ew * 1.35, cy - eh * 0.02)], fill=C("ink"), width=max(2, int(0.006 * S)))
        ell(d, cx + ew * 0.35, cy + eh * 0.3, ew * 0.22, ew * 0.22, fill=C("white"))
        if kind == "half_tear":
            d.chord([cx - ew * 1.15, cy + eh * 0.25, cx + ew * 1.15, cy + eh * 1.15], 0, 180, fill=C("tear"))
    elif kind == "longing":
        # 반쯤 내려앉은 눈꺼풀, 눈동자는 위(먼 곳)를 향함
        ell(d, cx, cy - eh * 0.05, ew * 1.05, eh * 1.0, fill=C("ink"))
        lid = [(cx - ew * 1.6, cy - eh * 1.4), (cx + ew * 1.6, cy - eh * 1.4),
               (cx + ew * 1.6, cy - eh * (0.15 if side > 0 else 0.4)), (cx - ew * 1.6, cy - eh * (0.4 if side > 0 else 0.15))]
        d.polygon(lid, fill=C("white"))
        d.line(lid[3:] + lid[2:3], fill=C("ink"), width=max(2, int(0.006 * S)))
        ell(d, cx + ew * 0.3, cy + eh * 0.12, ew * 0.34, ew * 0.34, fill=C("white"))
        ell(d, cx - ew * 0.35, cy + eh * 0.55, ew * 0.14, ew * 0.14, fill=C("white"))
        # 맺힌 눈물 한 방울 (흐르지 않음)
        ell(d, cx - side * ew * 1.15, cy + eh * 0.85, ew * 0.32, ew * 0.42, fill=C("tear"))


def draw_brow(d, cx, cy, S, comp, ang, side):
    L = 0.062 * S * comp
    a = math.radians(ang)
    dx, dy = L / 2 * math.cos(a), L / 2 * math.sin(a)
    outer = (cx + side * dx, cy - dy)
    inner = (cx - side * dx, cy + dy)
    mid = ((outer[0] + inner[0]) / 2, (outer[1] + inner[1]) / 2 - 0.005 * S)
    d.line([inner, mid, outer], fill=C("dark"), width=max(2, int(0.0055 * S)), joint="curve")


def star(d, x, y, r, color):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.3
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=color)


def drop(d, x, y, r, color):
    d.polygon([(x, y - r * 1.9), (x - r * 0.85, y - r * 0.2), (x + r * 0.85, y - r * 0.2)], fill=color)
    ell(d, x, y, r, r, fill=color)


def flame(d, x, y, r):
    pts = []
    for i in range(40):
        t = i / 39 * 2 * math.pi
        rr = r * (1 + 0.55 * max(0, -math.sin(t)) ** 3)
        pts.append((x + rr * 0.75 * math.cos(t), y + rr * math.sin(t) * (1.5 if math.sin(t) < 0 else 1)))
    d.polygon(pts, fill=C("flame"))
    ell(d, x, y + r * 0.3, r * 0.4, r * 0.55, fill=C("spark"))


def crescent(d, x, y, r, color, cut_color, dx=0.45, dy=-0.15):
    ell(d, x, y, r, r, fill=color)
    ell(d, x + dx * r, y + dy * r, r * 0.88, r * 0.88, fill=cut_color)


# 표정 정의: (눈 종류 L/R, 눈썹 각도, 입, 볼 강도, 이펙트)
EXPR = {
    "neutral":    dict(eyes=("dot", "dot"), brow=-10, mouth=None, cheek=0.0, fx=()),
    "happy":      dict(eyes=("happy", "happy"), brow=6, mouth="smile", cheek=0.75, fx=()),
    "confused":   dict(eyes=("big", "wink"), brow=(-25, 12), mouth="o_small", cheek=0.2, fx=("question", "sweat")),
    "surprised":  dict(eyes=("big_tear", "big_tear"), brow=-28, brow_up=0.02, mouth="o", cheek=0.3, fx=("pop",)),
    "sad":        dict(eyes=("half", "half"), brow=-30, mouth="frown", cheek=0.3, fx=("tears",)),
    "determined": dict(eyes=("half_tear", "half_tear"), brow=24, mouth="pout", cheek=0.5, fx=("flame", "fists")),
    "scared":     dict(eyes=("big", "big"), brow=-32, brow_up=0.015, mouth="wavy", cheek=0.0, fx=("gloom",)),
    "excited":    dict(eyes=("sparkle", "sparkle"), brow=10, mouth=None, cheek=0.85, fx=("sparkles",)),
    "longing":    dict(eyes=("longing", "longing"), brow=-18, mouth=None, cheek=0.35, fx=("moon",)),
}


def draw_mouth(d, x, y, S, kind):
    lw = max(2, int(0.005 * S))
    if kind == "smile":
        d.chord([x - 0.034 * S, y - 0.03 * S, x + 0.034 * S, y + 0.035 * S], 0, 180, fill=C("mouth"), outline=C("ink"), width=lw)
    elif kind == "o":
        ell(d, x, y + 0.022 * S, 0.016 * S, 0.024 * S, fill=C("mouth"), outline=C("ink"), width=lw)
    elif kind == "o_small":
        ell(d, x + 0.004 * S, y + 0.016 * S, 0.011 * S, 0.014 * S, fill=C("mouth"), outline=C("ink"), width=lw)
    elif kind == "frown":
        d.arc([x - 0.02 * S, y + 0.012 * S, x + 0.02 * S, y + 0.04 * S], 200, 340, fill=C("ink"), width=lw)
    elif kind == "wavy":
        pts = [(x - 0.024 * S + i * 0.008 * S, y + 0.018 * S + (0.004 * S if i % 2 else -0.004 * S)) for i in range(7)]
        d.line(pts, fill=C("ink"), width=lw, joint="curve")
    elif kind == "pout":
        d.line([(x - 0.012 * S, y + 0.02 * S), (x + 0.012 * S, y + 0.02 * S)], fill=C("ink"), width=lw)


def draw_wing_ext(d, base, ang, length, width, S):
    """펼친/뻗은 날개 (화면 좌표, ang: 0=오른쪽, 90=위)."""
    a = math.radians(ang)
    ux, uy = math.cos(a), -math.sin(a)
    nx, ny = -uy, ux
    n = 30

    def poly(t0, t1, wscale=1.0, scallop=False):
        Lp, Rp = [], []
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n
            w = width / 2 * math.sin(math.pi * min(t, 0.999) ** 0.65) ** 0.8 * wscale
            wr = w
            if scallop and t > 0.45:
                wr = w * (1 + 0.18 * abs(math.sin(t * math.pi * 6)))
            cx, cy = base[0] + ux * length * t, base[1] + uy * length * t
            Lp.append((cx + nx * w, cy + ny * w))
            Rp.append((cx - nx * wr, cy - ny * wr))
        return Lp + Rp[::-1]
    lw = max(2, int(0.004 * S))
    d.polygon(poly(0, 1, 1.0, True), fill=C("grey"), outline=C("dark"), width=lw)
    d.polygon(poly(0.02, 0.5, 0.55), fill=C("light"))
    d.polygon(poly(0.55, 1.0, 1.0, True), fill=C("dark"))
    for k in range(3):
        t = 0.62 + k * 0.11
        cx, cy = base[0] + ux * length * t, base[1] + uy * length * t
        d.line([(cx, cy), (cx - nx * width * 0.42 + ux * width * 0.25, cy - ny * width * 0.42 + uy * width * 0.25)],
               fill=C("grey"), width=lw)


def render_bird(th_deg, Hpx, expr="neutral", legs=None, show_legs=True, tail_alpha=24, tail_len=0.56,
                card_swing=0.0, hide_wing=(), ext_wings=(), look=(0.0, 0.0), seed=7):
    """캐릭터 1장 (4x). 반환: RGBA, 발 기준점(px)."""
    S = Hpx * SS
    rig = Rig(S, 1.3, 0.42, th_deg)
    TW, TH = int(2.6 * S), int(1.9 * S)
    th = rig.th
    E = EXPR[expr]
    back = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    front = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    db, df = ImageDraw.Draw(back), ImageDraw.Draw(front)

    # 꼬리
    tail_z = -0.85 * rig.R(0.76) * math.cos(th)
    tail_front = tail_z > 0.01
    if not tail_front and abs(math.sin(th)) > 0.3:
        draw_tail(db, rig, tail_alpha, tail_len)
    # 뒤쪽 펼친 날개
    for w in ext_wings:
        if not w.get("front"):
            sp = rig.surf(w["side"] * 90, w.get("y", 0.5), 0.9)
            draw_wing_ext(db, rig.pp(sp), w["ang"], w.get("len", 0.42) * S, w.get("wid", 0.17) * S, S)
    # 다리
    if show_legs:
        lg = legs or [(-0.155, 0.0, 0.0, 0.0), (0.155, 0.0, 0.0, 0.0)]
        order = sorted(lg, key=lambda L: -L[0] * math.sin(th) + L[1] * math.cos(th))
        for lat, fh, ff, lift in order:
            draw_leg(db, rig, lat, fh, ff, lift)

    # 안경 계산
    lenses = []
    for s in (1, -1):
        pe = rig.surf(s * EYE_PHI, EYE_Y)
        ce = math.cos(math.radians(s * EYE_PHI) + th)
        lc = rig.off(pe, fwd=0.012 + 0.038 * max(math.cos(th), 0))
        lenses.append((s, pe, ce, lc))
    for s, pe, ce, lc in lenses:
        if lc[2] < 0 and abs(math.sin(th)) > 0.9:   # 머리 뒤로 넘어간 렌즈 → 몸 뒤에 그림 (튀어나온 테만 보임)
            comp = max(abs(math.cos(th)), 0.3)
            x, y = rig.pp(lc)
            ell(db, x, y, LENS_R * S * comp, LENS_R * S, outline=C("ink"), width=max(2, int(0.0065 * S)))

    # 몸
    body, (bx0, by0), balpha = body_image(rig, hide_wing=hide_wing, seed=seed)
    out = back
    out.alpha_composite(body, (int(rig.P(bx0, by0)[0]), int(rig.P(bx0, by0)[1])))
    if "gloom" in E["fx"]:
        a = np.array(body)
        hh = a.shape[0]
        grad = np.clip((np.linspace(-0.06, 0.96, hh) - 0.52) / -0.5, 0, 1)[:, None] * 0.55
        ov = np.zeros_like(a)
        ov[..., :3] = C("gloom")[:3]
        ov[..., 3] = (a[..., 3] / 255.0 * grad * 255).astype(np.uint8)
        out.alpha_composite(Image.fromarray(ov), (int(rig.P(bx0, by0)[0]), int(rig.P(bx0, by0)[1])))
    d = ImageDraw.Draw(out)
    if tail_front:
        draw_tail(d, rig, tail_alpha, tail_len)

    # 목줄·매듭·사원증 (앞쪽일 때만)
    draw_lanyard(d, rig)
    clip = rig.surf(0, CLIP_Y, 1.07)
    if clip[2] > -0.02:
        draw_card(out, rig, card_swing)
        d = ImageDraw.Draw(out)

    # 볼
    if True:
        ck = Image.new("RGBA", out.size, (0, 0, 0, 0))
        cd = ImageDraw.Draw(ck)
        for s in (1, -1):
            pc = rig.surf(s * 44, 0.41)
            c = math.cos(math.radians(s * 40) + th)
            if c > 0.15:
                x, y = rig.pp(pc)
                ell(cd, x, y, 0.062 * S * max(c, 0.4), 0.037 * S, fill=C("cheek", int(255 * max(E["cheek"], 0.5))))
                for k in range(3):
                    xx = x + (k - 1) * 0.016 * S * max(c, 0.4)
                    cd.line([(xx + 0.006 * S, y - 0.01 * S), (xx - 0.006 * S, y + 0.01 * S)], fill=C("cheek", 255), width=max(2, int(0.004 * S)))
        ck = ck.filter(ImageFilter.GaussianBlur(0.004 * S))
        out.alpha_composite(ck)
        d = ImageDraw.Draw(out)

    # 눈·눈썹
    eye_px = {}
    for (s, pe, ce, lc), kind in zip(lenses, E["eyes"][::-1]):
        if ce > 0.1:
            comp = min(1.0, max(ce, 0.45))
            x, y = rig.pp(pe)
            eye_px[s] = (x, y, comp)
            draw_eye(d, x, y, S, comp, kind, s, look)
            bang = E["brow"][0 if s < 0 else 1] if isinstance(E["brow"], tuple) else E["brow"]
            draw_brow(d, x, y - (0.105 + E.get("brow_up", 0)) * S, S, comp, bang, s)
    # 부리 + 입
    pb = rig.surf(0, BEAK_Y)
    if pb[2] > -0.03:
        tl = rig.off(rig.surf(0, 0.343), lat=-0.021)
        tr = rig.off(rig.surf(0, 0.343), lat=0.021)
        bt = rig.surf(0, 0.380)
        tip = rig.off(rig.surf(0, 0.358), fwd=0.026 + 0.008 * abs(math.sin(th)))
        pts = hull([tuple(map(float, rig.pp(p))) for p in (tl, tr, bt, tip)])
        d.polygon(pts, fill=C("dark"))
        d.line([rig.pp(tl), rig.pp(tr)], fill=C("grey"), width=max(2, int(0.004 * S)))
        if E["mouth"] and math.cos(th) > 0.3:
            bx, by = rig.pp(bt)
            draw_mouth(d, bx, by, S, E["mouth"])

    # 안경 (앞쪽 렌즈·브리지·다리)
    lwg = max(2, int(0.0068 * S))
    for s, pe, ce, lc in lenses:
        if lc[2] >= 0:
            comp = max(abs(math.cos(th)), 0.42)
            x, y = rig.pp(lc)
            ell(d, x, y, LENS_R * S * comp, LENS_R * S, outline=C("ink"), width=lwg)
            d.line([(x + LENS_R * S * comp * 0.28, y - LENS_R * S * 0.62), (x + LENS_R * S * comp * 0.55, y - LENS_R * S * 0.34)],
                   fill=C("sky"), width=lwg)
    mid = rig.off(rig.surf(0, 0.325), fwd=0.06, up=0.0)
    if mid[2] > -0.02:
        a_in = rig.off(lenses[0][3], lat=-LENS_R * 0.98)
        b_in = rig.off(lenses[1][3], lat=LENS_R * 0.98)
        d.line([rig.pp(a_in), rig.pp([mid[0], mid[1] - 0.008, mid[2]]), rig.pp(b_in)], fill=C("ink"), width=lwg, joint="curve")
    for s, pe, ce, lc in lenses:
        start = rig.off(lc, lat=s * LENS_R)
        n = 24
        if math.cos(th) < -0.2:
            continue   # 뒤에서 볼 때 안경다리는 솜털 속에 묻힘
        path = [start] + surface_path(rig, [s * (36 + (100 - 36) * i / n) for i in range(n + 1)],
                                      [0.31] * (n + 1), [1.03] * (n + 1))
        draw_path_visible(d, rig, path, C("ink"), lwg, zmin=0.12)
        end = path[-1]
        if False:
            ex, ey = rig.pp(end)
            d.line([(ex, ey), (ex, ey + 0.02 * S)], fill=C("ink"), width=lwg)

    # 앞쪽 펼친 날개 (얼굴·안경 위에 겹칠 수 있음)
    for w in ext_wings:
        if w.get("front"):
            sp = rig.surf(w["side"] * 90, w.get("y", 0.5), 0.9)
            draw_wing_ext(d, rig.pp(sp), w["ang"], w.get("len", 0.42) * S, w.get("wid", 0.17) * S, S)

    # 독창 포인트 ① 정수리 쉼표 깃: 머리(점)는 앞쪽 위, 꼬리는 뒤로 말려 정수리에 붙음.
    # 쉼표 평면을 캐릭터 왼쪽으로 40° 틀어, 정면에서도 휘어진 모양이 읽히게 한다.
    def tuft_pt(f, yy):
        return rig.off([0, yy, 0], lat=f * 0.64, fwd=f * 0.77)
    # 점(머리)은 정수리 앞쪽에 붙고, 꼬리는 위로 솟아 뒤로 말린 갈고리 → 옆으로 누운 쉼표
    r = 0.034 * S
    tail_pts = []
    cf, cyy, rad = -0.012, -0.045, 0.048
    for i in range(19):
        a = math.radians(-10 + 200 * i / 18)
        tail_pts.append(rig.pp(tuft_pt(cf + rad * math.cos(a), cyy - rad * math.sin(a))))
    for i in range(len(tail_pts) - 1):
        wdt = max(3, int((0.042 - 0.032 * i / 18) * S))
        d.line([tail_pts[i], tail_pts[i + 1]], fill=C("grey"), width=wdt, joint="curve")
    hx, hy = rig.pp(tuft_pt(cf + rad * 0.95, -0.02))
    ell(d, hx, hy, r, r, fill=C("grey"))
    ell(d, hx + r * 0.25, hy - r * 0.3, r * 0.25, r * 0.25, fill=C("light"))

    # 이펙트 (정면 기준 머리 주변)
    fx = E["fx"]
    hx0, hy0 = rig.P(0, 0)
    if "question" in fx:
        f = font(0.17 * S, "bold")
        d.text((hx0 + 0.27 * S, hy0 - 0.12 * S), "?", font=f, fill=C("blue2"))
    if "sweat" in fx:
        drop(d, hx0 - 0.27 * S, hy0 + 0.13 * S, 0.016 * S, C("tear"))
    if "pop" in fx:
        for k, a in enumerate((140, 120, 100)):
            ar = math.radians(a)
            x0, y0 = hx0 - 0.22 * S + math.cos(ar) * 0.06 * S, hy0 + 0.02 * S - math.sin(ar) * 0.06 * S
            d.line([(x0, y0), (x0 + math.cos(ar) * 0.05 * S, y0 - math.sin(ar) * 0.05 * S)], fill=C("ink"), width=max(2, int(0.006 * S)))
    if "tears" in fx:
        for s, (x, y, comp) in eye_px.items():
            drop(d, x - s * 0.01 * S, y + 0.07 * S, 0.014 * S, C("tear"))
            d.line([(x, y + 0.03 * S), (x - s * 0.01 * S, y + 0.06 * S)], fill=C("tear"), width=max(2, int(0.008 * S)))
    if "flame" in fx:
        flame(d, hx0 + 0.34 * S, hy0 + 0.0 * S, 0.05 * S)
        star(d, hx0 - 0.36 * S, hy0 + 0.12 * S, 0.035 * S, C("spark"))
    if "fists" in fx:
        for s in (1, -1):
            x, y = rig.P(s * 0.2, 0.6)
            ell(d, x, y, 0.07 * S, 0.06 * S, fill=C("grey"), outline=C("dark"), width=max(2, int(0.004 * S)))
            d.chord([x - 0.07 * S, y - 0.06 * S, x + 0.07 * S, y + 0.06 * S], 20, 160, fill=C("dark"))
            for k in (-1, 0, 1):
                d.line([(x + k * 0.022 * S, y - 0.03 * S), (x + k * 0.022 * S, y + 0.02 * S)], fill=C("light"), width=max(2, int(0.003 * S)))
    if "gloom" in fx:
        for k in range(7):
            x = hx0 + (-0.42 + k * 0.03) * S if k < 4 else hx0 + (0.33 + (k - 4) * 0.03) * S
            d.line([(x, hy0 - 0.02 * S), (x, hy0 + 0.25 * S)], fill=C("gloom"), width=max(2, int(0.004 * S)))
    if "sparkles" in fx:
        star(d, hx0 - 0.36 * S, hy0 + 0.02 * S, 0.05 * S, C("spark"))
        star(d, hx0 + 0.35 * S, hy0 - 0.06 * S, 0.06 * S, C("spark"))
        star(d, hx0 + 0.44 * S, hy0 + 0.06 * S, 0.03 * S, C("spark"))
    if "moon" in fx:
        crescent(d, hx0 + 0.36 * S, hy0 - 0.06 * S, 0.05 * S, C("sun"), (0, 0, 0, 0))
    anchor = rig.P(0, 1.0)
    return out, anchor, rig


def downsample(img):
    return img.resize((img.width // SS, img.height // SS), Image.LANCZOS)


def place_bird(canvas4, tile, anchor, at, tilt=0.0, pivot="feet"):
    """canvas4/tile 모두 4x. at=(px,py) 4x 좌표에 발 기준점을 맞춘다."""
    if tilt:
        if pivot == "feet":
            c = anchor
        else:
            c = (anchor[0], anchor[1] - 0.5 * (tile.height / 1.9))
        tile = tile.rotate(tilt, resample=Image.BICUBIC, center=c)
    canvas4.alpha_composite(tile, (int(at[0] - anchor[0]), int(at[1] - anchor[1])))


# ================================================================ 시트 1: 360° 턴어라운드
def sheet_360():
    Hpx = 380
    slot = 640
    margin_l = 330
    W = margin_l + slot * 8 + 60
    Ht = 1320
    foot_y = 760
    top_y = foot_y - Hpx
    img = Image.new("RGBA", (W, Ht), C("paper"))
    d = ImageDraw.Draw(img)
    d.text((60, 36), "「이곳에 남은 뱁새」 캐릭터 턴어라운드 360°  ·  8방향  ·  v3", font=font(52, "bold"), fill=C("ink"))
    d.text((60, 104), "모든 그림 동일 축척 · 동일 바닥선 · 캐릭터 키(정수리→발끝) = 100  (쉼표 깃·꼬리깃은 키에서 제외)  ·  각도는 캐릭터가 화면 오른쪽으로 도는 방향(90° = 오른쪽을 봄)",
           font=font(28), fill=C("dark"))
    # 가이드선
    guides = [(-9, "쉼표 깃 끝 -9", "light"), (0, "정수리 0", "grey"), (31.5, "눈·렌즈 중심 31.5", "blue2"),
              (35.5, "부리 35.5", "grey"), (42, "목줄 시작 42", "blue"), (75, "사원증 중심 75", "blue2"),
              (100, "발 / 바닥선 100", "dark")]
    for v, label, col in guides:
        y = top_y + v / 100 * Hpx
        dash = 18 if v not in (0, 100) else 0
        if dash:
            for x in range(margin_l - 10, W - 40, dash * 2):
                d.line([(x, y), (x + dash, y)], fill=C(col), width=2)
        else:
            d.line([(margin_l - 10, y), (W - 40, y)], fill=C(col), width=3 if v == 100 else 2)
        ly = {31.5: y - 26, 35.5: y - 6, 42: y + 8}.get(v, y - 14)
        d.text((24, ly), label, font=font(22, "medium"), fill=C(col))
    # 눈금자 (100 단위)
    rx = margin_l - 30
    d.line([(rx, top_y), (rx, foot_y)], fill=C("dark"), width=2)
    for v in range(0, 101, 5):
        y = top_y + v / 100 * Hpx
        ln = 16 if v % 10 == 0 else 8
        d.line([(rx - ln, y), (rx, y)], fill=C("dark"), width=2)
        if v % 20 == 0:
            d.text((rx - 62, y - 12), f"{v}", font=font(20), fill=C("grey"))
    labels = [("0°", "정면 FRONT"), ("45°", "3/4 앞 오른쪽"), ("90°", "측면 RIGHT"), ("135°", "3/4 뒤 오른쪽"),
              ("180°", "후면 BACK"), ("225°", "3/4 뒤 왼쪽"), ("270°", "측면 LEFT"), ("315°", "3/4 앞 왼쪽")]
    big = Image.new("RGBA", (W * SS, Ht * SS), (0, 0, 0, 0))
    for i, ang in enumerate(range(0, 360, 45)):
        cx = margin_l + slot * i + slot / 2
        # 접지 그림자
        sh = Image.new("RGBA", (int(Hpx * SS), int(0.12 * Hpx * SS)), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([0, 0, sh.width - 1, sh.height - 1], fill=C("sh2", 200))
        big.alpha_composite(sh, (int(cx * SS - sh.width / 2), int(foot_y * SS - sh.height * 0.55)))
        tile, anchor, _ = render_bird(ang, Hpx, "neutral")
        place_bird(big, tile, anchor, (cx * SS, foot_y * SS))
    img.alpha_composite(downsample(big))
    d = ImageDraw.Draw(img)
    for i, (a, t) in enumerate(labels):
        cx = margin_l + slot * i + slot / 2
        d.text((cx, foot_y + 150), a, font=font(54, "bold"), fill=C("ink"), anchor="mm")
        d.text((cx, foot_y + 205), t, font=font(28, "medium"), fill=C("dark"), anchor="mm")
        d.line([(margin_l + slot * (i + 1), top_y - 60), (margin_l + slot * (i + 1), foot_y + 230)], fill=C("sh2"), width=2)
    # 하단 정보
    y0 = foot_y + 270
    d.line([(60, y0), (W - 60, y0)], fill=C("sh2"), width=2)
    d.text((60, y0 + 24), "고유 디자인 포인트", font=font(32, "bold"), fill=C("ink"))
    pts = ["① 정수리 회색 ‘쉼표 깃’ — 끝이 아닌 쉼표, 아직 이곳에 남아 있음",
           "② 목줄 왼쪽 가닥의 작은 ‘매듭’ 하나 — 떠난 동료가 남기고 간, 놓지 못한 하나",
           "③ 꼬리깃 끝 흰 ‘초승달’ 무늬 — 모두 떠난 밤하늘 아래 혼자 남은 빛"]
    for k, t in enumerate(pts):
        d.text((60, y0 + 76 + k * 44), t, font=font(27), fill=C("dark"))
    chips = ["paper", "white", "sh1", "sh2", "light", "grey", "dark", "ink", "blue", "blue2", "cheek", "sky", "sun"]
    x = 1900
    d.text((x, y0 + 24), "고정 팔레트 (이 색만 사용)", font=font(32, "bold"), fill=C("ink"))
    for k, c in enumerate(chips):
        xx = x + (k % 7) * 230
        yy = y0 + 84 + (k // 7) * 100
        d.ellipse([xx, yy, xx + 56, yy + 56], fill=C(c), outline=C("line"), width=2)
        d.text((xx + 68, yy + 14), PAL[c], font=font(24, "medium"), fill=C("dark"))
    d.text((W - 60, Ht - 30), "bible-bot · character_sheet_360.png · 각도별 규칙은 character_bible.md 6장",
           font=font(22), fill=C("grey"), anchor="rs")
    img.convert("RGB").save(os.path.join(OUT, "character_sheet_360.png"))


# ================================================================ 시트 2: 표정 9종
def sheet_expressions():
    Hpx = 440
    cellw, cellh = 720, 720
    cols = 3
    margin, title_h = 60, 170
    W = margin * 2 + cellw * cols
    Ht = title_h + cellh * 3 + 40
    img = Image.new("RGBA", (W, Ht), C("paper"))
    d = ImageDraw.Draw(img)
    d.text((margin, 40), "「이곳에 남은 뱁새」 표정 시트 9종 · v3", font=font(50, "bold"), fill=C("ink"))
    d.text((margin, 108), "정면 0° · 모든 표정 동일 크기(키 100 기준) · 안경·사원증·쉼표 깃 항상 유지 · 표정은 눈·눈썹·부리 아래 입·볼·이펙트로만 바꾼다",
           font=font(24), fill=C("dark"))
    items = [("neutral", "1 기본 Neutral"), ("happy", "2 기쁨 Happy"), ("confused", "3 혼란 Confused"),
             ("surprised", "4 놀람 Surprised"), ("sad", "5 슬픔 Sad"), ("determined", "6 결심 Determined"),
             ("scared", "7 겁먹음 Scared"), ("excited", "8 설렘 Excited"), ("longing", "9 그리움 Longing ★")]
    big = Image.new("RGBA", (W * SS, Ht * SS), (0, 0, 0, 0))
    feet = []
    for i, (ex, lab) in enumerate(items):
        r, c = divmod(i, cols)
        x0, y0 = margin + c * cellw, title_h + r * cellh
        foot = (x0 + cellw / 2, y0 + 120 + Hpx)
        feet.append((x0, y0, foot, lab))
        sh = Image.new("RGBA", (int(Hpx * 0.95 * SS), int(0.1 * Hpx * SS)), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([0, 0, sh.width - 1, sh.height - 1], fill=C("sh2", 200))
        big.alpha_composite(sh, (int(foot[0] * SS - sh.width / 2), int(foot[1] * SS - sh.height * 0.55)))
        tile, anchor, _ = render_bird(0, Hpx, ex)
        place_bird(big, tile, anchor, (foot[0] * SS, foot[1] * SS))
    for x0, y0, foot, lab in feet:
        d.rounded_rectangle([x0 + 12, y0 + 8, x0 + cellw - 12, y0 + cellh - 12], radius=24, outline=C("sh2"), width=3)
        d.line([(x0 + 40, foot[1]), (x0 + cellw - 40, foot[1])], fill=C("sh2"), width=2)
    img.alpha_composite(downsample(big))
    d = ImageDraw.Draw(img)
    for x0, y0, foot, lab in feet:
        d.text((x0 + cellw / 2, y0 + cellh - 52), lab, font=font(36, "semibold"), fill=C("ink"), anchor="mm")
    img.convert("RGB").save(os.path.join(OUT, "character_sheet_expressions.png"))


# ================================================================ 시트 3: 동작 8종
def sheet_actions():
    Hpx = 360
    S = Hpx * SS
    cellw, cellh = 860, 760
    cols, margin, title_h = 4, 50, 170
    W = margin * 2 + cellw * cols
    Ht = title_h + cellh * 2 + 30
    img = Image.new("RGBA", (W, Ht), C("paper"))
    d0 = ImageDraw.Draw(img)
    d0.text((margin, 40), "「이곳에 남은 뱁새」 기본 동작 시트 8종 · v3", font=font(50, "bold"), fill=C("ink"))
    d0.text((margin, 108), "모든 칸 동일 축척(키 100 = 점선 높이) · 바닥선 = 굵은 선 · 동작 중에도 몸 크기·안경·사원증·쉼표 깃·꼬리 초승달 고정",
            font=font(24), fill=C("dark"))

    def cellP(x0, y0, gy):
        return lambda x, y: ((x0 + cellw / 2 + x * Hpx) * SS, (y0 + gy + y * Hpx) * SS)

    poses = []

    # 각 포즈: (라벨, 함수)
    def walk(c, P):
        d = ImageDraw.Draw(c)
        for k in range(3):
            ell(d, *P(-0.5 - k * 0.1, -0.02 - k * 0.015), (0.04 - k * 0.008) * S, (0.025 - k * 0.005) * S, fill=C("sh2"))
        tile, anc, _ = render_bird(70, Hpx, "neutral", legs=[(-0.13, 0.02, 0.12, 0.0), (0.13, -0.02, -0.10, 0.035)], card_swing=-10)
        place_bird(c, tile, anc, P(0, 0), tilt=-4)

    def flap(c, P):
        d = ImageDraw.Draw(c)
        ell(d, *P(0, 0), 0.3 * S, 0.03 * S, fill=C("sh2"))
        for k in range(3):
            x, y = P(-0.7, -0.75 + k * 0.18)
            d.line([(x, y), (x + 0.16 * S, y)], fill=C("light"), width=int(0.008 * S))
        tile, anc, _ = render_bird(60, Hpx, "happy", legs=[(-0.13, 0.03, 0.10, 0.02), (0.13, -0.03, -0.08, 0.05)],
                                   card_swing=-16, hide_wing=(1, -1),
                                   ext_wings=[dict(side=-1, ang=150, len=0.44, wid=0.18, y=0.52, front=True)])
        place_bird(c, tile, anc, P(0, -0.1), tilt=-6)

    def typing(c, P):
        d = ImageDraw.Draw(c)
        d.rectangle([*P(-0.85, -0.04), *P(0.85, 0.15)], fill=C("sun"))
        d.rectangle([*P(-0.85, 0.15), *P(0.85, 0.21)], fill=C("light"))
        # 모니터 뒤쪽
        d.rounded_rectangle([*P(0.38, -0.95), *P(0.82, -0.35)], radius=int(0.02 * S), fill=C("dark"))
        d.rounded_rectangle([*P(0.41, -0.92), *P(0.79, -0.40)], radius=int(0.01 * S), fill=C("sky"))
        d.rectangle([*P(0.57, -0.35), *P(0.63, -0.02)], fill=C("grey"))
        tile, anc, _ = render_bird(15, Hpx, "neutral", show_legs=False, card_swing=0, look=(0.0, 0.006))
        place_bird(c, tile, anc, P(-0.05, 0.06))
        # 키보드 (앞)
        d = ImageDraw.Draw(c)
        d.rounded_rectangle([*P(-0.5, -0.02), *P(0.4, 0.11)], radius=int(0.02 * S), fill=C("light"), outline=C("grey"), width=int(0.005 * S))
        for r in range(2):
            for k in range(9):
                x, y = P(-0.46 + k * 0.095, 0.0 + r * 0.055)
                d.rounded_rectangle([x, y, x + 0.075 * S, y + 0.04 * S], radius=int(0.006 * S), fill=C("white"))
        # 날개 끝이 키보드 위에
        for base, ang in ((P(-0.40, -0.38), -58), (P(0.30, -0.38), -112)):
            draw_wing_ext(d, base, ang, 0.40 * S, 0.13 * S, S)
        for k in range(3):
            x, y = P(-0.62 + k * 0.05, -0.05 - k * 0.06)
            d.line([(x, y), (x - 0.05 * S, y - 0.02 * S)], fill=C("grey"), width=int(0.006 * S))

    def coffee(c, P):
        d = ImageDraw.Draw(c)
        ell(d, *P(0, 0), 0.3 * S, 0.03 * S, fill=C("sh2"))
        tile, anc, rig = render_bird(30, Hpx, "happy", hide_wing=(-1,),
                                     ext_wings=[dict(side=-1, ang=-4, len=0.44, wid=0.15, y=0.56, front=True)])
        place_bird(c, tile, anc, P(-0.08, 0))
        d = ImageDraw.Draw(c)
        mx, my = P(0.38, -0.52)
        mw, mh = 0.075 * S, 0.15 * S
        d.arc([mx + mw * 0.6, my - mh * 0.25, mx + mw * 1.5, my + mh * 0.35], 270, 90, fill=C("grey"), width=int(0.012 * S))
        d.rounded_rectangle([mx - mw, my - mh / 2, mx + mw, my + mh / 2], radius=int(0.02 * S), fill=C("white"), outline=C("grey"), width=int(0.006 * S))
        d.rectangle([mx - mw + 0.006 * S, my - 0.01 * S, mx + mw - 0.006 * S, my + 0.025 * S], fill=C("blue"))
        ell(d, mx, my - mh / 2, mw * 0.92, 0.014 * S, fill=C("grey"))
        for k in (-1, 0, 1):
            pts = [(mx + k * 0.03 * S + math.sin(t * 3) * 0.012 * S, my - mh / 2 - 0.03 * S - t * 0.04 * S) for t in np.linspace(0, 2, 12)]
            d.line(pts, fill=C("light"), width=int(0.006 * S), joint="curve")
        # 날개 끝이 머그를 감쌈
        draw_wing_ext(d, (mx - 0.11 * S, my + 0.02 * S), 5, 0.16 * S, 0.1 * S, S)

    def window(c, P):
        d = ImageDraw.Draw(c)
        d.rectangle([*P(-0.85, -1.4), *P(0.85, -0.02)], fill=C("grey"))
        d.rectangle([*P(-0.80, -1.35), *P(0.80, -0.06)], fill=C("sky"))
        d.line([P(0, -1.35), P(0, -0.06)], fill=C("grey"), width=int(0.025 * S))
        d.line([P(-0.8, -0.72), P(0.8, -0.72)], fill=C("grey"), width=int(0.02 * S))
        crescent(d, *P(0.5, -1.12), 0.08 * S, C("sun"), C("sky"))
        rng = np.random.default_rng(3)
        for _ in range(28):
            x, y = rng.uniform(-0.76, 0.76), rng.uniform(-1.3, -0.12)
            ell(d, *P(x, y), 0.012 * S, 0.012 * S, fill=C("white"))
        d.rectangle([*P(-0.9, -0.03), *P(0.9, 0.06)], fill=C("light"))
        tile, anc, _ = render_bird(160, Hpx, "neutral")
        place_bird(c, tile, anc, P(0, 0))

    def fly(c, P):
        d = ImageDraw.Draw(c)
        ell(d, *P(0, 0), 0.22 * S, 0.02 * S, fill=C("sh2", 120))
        for k in range(4):
            x, y = P(-0.85, -0.95 + k * 0.12)
            d.line([(x, y), (x + (0.2 - k * 0.03) * S, y)], fill=C("light"), width=int(0.007 * S))
        tile, anc, _ = render_bird(90, Hpx, "excited", show_legs=False, tail_alpha=6, tail_len=0.6, card_swing=-22,
                                   hide_wing=(1, -1),
                                   ext_wings=[dict(side=-1, ang=128, len=0.52, wid=0.2, y=0.48, front=True)])
        place_bird(c, tile, anc, P(0.1, -0.42), tilt=-12, pivot="center")

    def longing(c, P):
        d = ImageDraw.Draw(c)
        ell(d, *P(0, 0), 0.3 * S, 0.03 * S, fill=C("sh2"))
        rng = np.random.default_rng(5)
        for _ in range(14):
            x, y = rng.uniform(-0.8, 0.8), rng.uniform(-1.2, -0.2)
            ell(d, *P(x, y), 0.01 * S, 0.01 * S, fill=C("white"), outline=C("sh2"), width=2)
        tile, anc, _ = render_bird(330, Hpx, "longing")
        place_bird(c, tile, anc, P(0.05, 0), tilt=-5)

    def bow(c, P):
        d = ImageDraw.Draw(c)
        ell(d, *P(0, 0), 0.3 * S, 0.03 * S, fill=C("sh2"))
        tile, anc, _ = render_bird(90, Hpx, "happy", card_swing=24)
        place_bird(c, tile, anc, P(-0.05, 0), tilt=-24)

    poses = [("1 걷기 Walk (70°)", walk), ("2 파닥이며 뛰기 Flap-hop (60°)", flap), ("3 앉아서 타이핑 Typing (15°)", typing),
             ("4 커피 들기 Coffee (30°)", coffee), ("5 뒤돌아 창밖 보기 Window (160°)", window),
             ("6 날기 Fly (90°)", fly), ("7 올려다보기·그리움 Longing (330°)", longing), ("8 꾸벅 인사 Bow (90°)", bow)]
    gy = 560
    for i, (lab, fn) in enumerate(poses):
        r, cc = divmod(i, cols)
        x0, y0 = margin + cc * cellw, title_h + r * cellh
        cell = Image.new("RGBA", (cellw * SS, cellh * SS), C("paper"))
        P = cellP(0, 0, gy)
        dc = ImageDraw.Draw(cell)
        # 키 100 점선
        for x in range(30, cellw - 30, 24):
            dc.line([((x) * SS, (gy - Hpx) * SS), ((x + 12) * SS, (gy - Hpx) * SS)], fill=C("sh2"), width=2 * SS)
        fn(cell, P)
        dc = ImageDraw.Draw(cell)
        dc.line([(30 * SS, gy * SS), ((cellw - 30) * SS, gy * SS)], fill=C("dark"), width=3 * SS)
        small = downsample(cell)
        img.alpha_composite(small, (x0, y0))
        d0 = ImageDraw.Draw(img)
        d0.rectangle([x0, y0, x0 + cellw - 1, y0 + cellh - 1], outline=C("sh2"), width=3)
        d0.text((x0 + 36, y0 + gy - Hpx - 8), "100", font=font(20), fill=C("grey"), anchor="lb")
        d0.text((x0 + cellw / 2, y0 + cellh - 70), lab, font=font(34, "semibold"), fill=C("ink"), anchor="mm")
    img.convert("RGB").save(os.path.join(OUT, "character_sheet_actions.png"))


if __name__ == "__main__":
    which = sys.argv[1:] or ["360", "expr", "act"]
    if "360" in which:
        sheet_360()
    if "expr" in which:
        sheet_expressions()
    if "act" in which:
        sheet_actions()
    print("done", which)
