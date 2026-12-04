#!/usr/bin/env python3
"""
뱁새 스테이션 자체 애니메이션 엔진 (Gemini 없이 우리가 직접 영상 만들기)

컷 설계도(shot.json) 한 장 → 24fps 1920×1080 mp4.
  - 배경: 코드로 그리는 수채화(물감 번짐·가장자리 짙어짐·종이 결) + 색연필 선
  - 캐릭터: 감독 확정 시트에서 오려낸 포즈(01_bible/cutouts/*.png) — 디자인은 절대 다시 그리지 않음
  - 움직임: 위치·크기·회전 키프레임(부드러운 가감속), 숨쉬기, 콩콩 뛰기, 손그림 떨림(2프레임마다)
  - 카메라: 줌·이동 키프레임
  - 효과: 창문 불빛 깜박임, 떨어지는 종이/꽃가루, 비네트

좌표는 모두 0~1 비율(world 기준). world 는 화면보다 10% 넓어 카메라가 움직일 여유가 있어요.
실행:  .venv/bin/python scripts/anim/render.py 04_shots/Shot_01/shot.json
"""
import json
import math
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CUT_DIR = os.path.join(ROOT, "01_bible", "cutouts")
PAPER = (247, 242, 232)  # #F7F2E8


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


def ease(t, kind="inout"):
    t = min(max(t, 0.0), 1.0)
    if kind == "linear":
        return t
    if kind == "out":
        return 1 - (1 - t) ** 3
    if kind == "in":
        return t ** 3
    return t * t * (3 - 2 * t)


def interp(keys, t, field, default=0.0):
    """키프레임 [{t:.., field:.., ease:..}] 사이를 부드럽게 보간."""
    ks = [k for k in keys if field in k]
    if not ks:
        return default
    if t <= ks[0]["t"]:
        return ks[0][field]
    for a, b in zip(ks, ks[1:]):
        if a["t"] <= t <= b["t"]:
            u = ease((t - a["t"]) / max(b["t"] - a["t"], 1e-6), b.get("ease", "inout"))
            va, vb = a[field], b[field]
            if isinstance(va, bool) or isinstance(va, str):
                return va if u < 0.5 else vb
            return va + (vb - va) * u
    return ks[-1][field]


# ───────────────────────── 수채화 화가 ─────────────────────────
class Painter:
    def __init__(self, w, h, seed=7):
        self.w, self.h = w, h
        self.rng = np.random.default_rng(seed)
        self.img = np.ones((h, w, 3), np.float32) * np.array(PAPER, np.float32)
        self.noise_lo = self._noise(6)
        self.noise_mid = self._noise(28)
        self.noise_hi = self._fine()

    def _noise(self, cells):
        """부드러운 노이즈: cells 가 클수록 촘촘함. 작은 판에서 만들어 키운 뒤 가우시안으로 뭉개 블록 무늬 제거."""
        sw = max(int(cells * 4), 8)
        sh = max(int(sw * self.h / self.w), 8)
        g = ndi.gaussian_filter(self.rng.random((sh, sw)).astype(np.float32), 1.5)
        g = (g - g.min()) / (g.max() - g.min() + 1e-6)
        return np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((self.w, self.h), Image.BICUBIC),
                          np.float32) / 255.0

    def _fine(self):
        g = ndi.gaussian_filter(self.rng.random((self.h, self.w)).astype(np.float32), 0.8)
        return (g - g.min()) / (g.max() - g.min() + 1e-6)

    def px(self, x, y):
        return x * self.w, y * self.h

    def _shape_mask(self, draw_fn):
        m = Image.new("L", (self.w, self.h), 0)
        draw_fn(ImageDraw.Draw(m))
        return np.asarray(m, np.float32) / 255.0

    def wash(self, mask, color, opacity=0.8, wobble=6.0, edge=0.35, bloom=0.0, gran=0.25, blend="multiply"):
        """물감 한 겹: 가장자리 흔들림 + 가장자리 짙어짐 + 물자국 + 안료 입자."""
        if wobble > 0:
            dy = (self.noise_mid - 0.5) * wobble * 2
            dx = (np.roll(self.noise_mid, 37, axis=1) - 0.5) * wobble * 2
            yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
            mask = ndi.map_coordinates(mask, [yy + dy, xx + dx], order=1, mode="nearest")
        soft = ndi.gaussian_filter(mask, 1.2 + bloom)
        rim = np.clip(soft - ndi.gaussian_filter(soft, 6), 0, 1) * 2.5
        a = soft * opacity * (0.82 + 0.3 * (self.noise_lo - 0.5)) + rim * edge * opacity
        a *= 1 - gran * (self.noise_hi - 0.5) - 0.12 * (self.noise_mid - 0.5)
        a = np.clip(a, 0, 1)[..., None]
        if blend == "normal":   # 불 켜진 창처럼 밝은 색을 어두운 면 위에 칠할 때
            self.img = self.img * (1 - a) + hexrgb(color) * a
        else:
            c = hexrgb(color) / 255.0
            self.img = self.img * (1 - a + a * c)  # 곱하기(투명 수채) 블렌딩

    def rect(self, x0, y0, x1, y1, color, **kw):
        X0, Y0 = self.px(x0, y0); X1, Y1 = self.px(x1, y1)
        self.wash(self._shape_mask(lambda d: d.rectangle([X0, Y0, X1, Y1], fill=255)), color, **kw)

    def ellipse(self, x0, y0, x1, y1, color, **kw):
        X0, Y0 = self.px(x0, y0); X1, Y1 = self.px(x1, y1)
        self.wash(self._shape_mask(lambda d: d.ellipse([X0, Y0, X1, Y1], fill=255)), color, **kw)

    def poly(self, pts, color, **kw):
        P = [self.px(x, y) for x, y in pts]
        self.wash(self._shape_mask(lambda d: d.polygon(P, fill=255)), color, **kw)

    def gradient(self, y0, y1, top, bottom, opacity=0.9):
        Y0, Y1 = int(y0 * self.h), int(y1 * self.h)
        t = np.linspace(0, 1, max(Y1 - Y0, 1))[:, None, None]
        c = (hexrgb(top) * (1 - t) + hexrgb(bottom) * t) / 255.0
        a = opacity * (0.9 + 0.2 * (self.noise_lo[Y0:Y1, :, None] - 0.5))
        self.img[Y0:Y1] = self.img[Y0:Y1] * (1 - a + a * c)

    def pencil(self, pts, color="#3D3D3F", width=2, opacity=0.55, passes=2):
        """색연필 선: 살짝 흔들리는 선을 여러 번 겹쳐 그림."""
        c = tuple(int(v) for v in hexrgb(color))
        layer = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for _ in range(passes):
            P = [(x * self.w + self.rng.normal(0, 1.2), y * self.h + self.rng.normal(0, 1.2)) for x, y in pts]
            d.line(P, fill=c + (int(255 * opacity / passes * 1.4),), width=width, joint="curve")
        arr = np.asarray(layer, np.float32) / 255.0
        a = arr[..., 3:4] * (0.6 + 0.8 * self.noise_hi[..., None])  # 종이 결에 걸리는 색연필
        a = np.clip(a, 0, 1)
        self.img = self.img * (1 - a) + arr[..., :3] * 255 * a

    def grid(self, x0, y0, cols, rows, cw, ch, gx, gy, color, special=None, **kw):
        special = {(s[0], s[1]): s[2] for s in (special or [])}
        X = lambda c: x0 + c * (cw + gx)
        Y = lambda r: y0 + r * (ch + gy)
        normal = [(r, c) for r in range(rows) for c in range(cols) if (r, c) not in special]
        def all_cells(d, cells):
            for r, c in cells:
                d.rectangle([X(c) * self.w, Y(r) * self.h, (X(c) + cw) * self.w, (Y(r) + ch) * self.h], fill=255)
        self.wash(self._shape_mask(lambda d: all_cells(d, normal)), color, **kw)
        for (r, c), col in special.items():
            kw2 = dict(kw); kw2.update(blend="normal", opacity=0.95)
            self.wash(self._shape_mask(lambda d: all_cells(d, [(r, c)])), col, **kw2)

    # ───── 몽글 화풍 (감독 지시 2026-12-04: 종이 질감보다 몽글몽글한 분위기) ─────
    # 납작한 파스텔 면 + 둥근 모서리 + 따뜻한 갈색의 살짝 떨리는 손그림 외곽선 + 부드러운 빛 번짐
    LINE = "#6B5651"

    def _wobble_pts(self, pts, amp=1.6, step=6):
        """선을 잘게 나눈 뒤, 천천히 출렁이는(부드러운) 흔들림을 줘서 손으로 그은 듯하게."""
        out = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(int(math.hypot(x1 - x0, y1 - y0) / step), 1)
            out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
        out.append(pts[-1])
        P = np.array(out, np.float32)
        noise = self.rng.normal(0, 1, P.shape).astype(np.float32)
        noise = ndi.gaussian_filter1d(noise, 6, axis=0, mode="wrap")
        noise = noise / (np.abs(noise).max() + 1e-6) * amp
        return [tuple(p) for p in (P + noise)]

    def _flat(self, mask_fn, fill, opacity, soft):
        m = self._shape_mask(mask_fn)
        if soft:
            m = ndi.gaussian_filter(m, soft)
        a = (m * opacity)[..., None]
        self.img = self.img * (1 - a) + hexrgb(fill) * a

    def _outline(self, pts, color, width, closed=True):
        P = [self.px(x, y) for x, y in pts]
        if closed:
            P = P + [P[0]]
        P = self._wobble_pts(P)
        layer = Image.new("L", (self.w, self.h), 0)
        d = ImageDraw.Draw(layer)
        d.line(P, fill=255, width=width, joint="curve")
        r = width / 2
        for x, y in (P[0], P[-1]):
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)
        a = ndi.gaussian_filter(np.asarray(layer, np.float32) / 255.0, 0.7)[..., None] * 0.92
        self.img = self.img * (1 - a) + hexrgb(color or self.LINE) * a

    def box(self, x0, y0, x1, y1, fill, line=None, width=5, radius=0.012, opacity=1.0, soft=0.8, outline=True):
        """둥근 사각형 면 + 손그림 외곽선."""
        X0, Y0 = self.px(x0, y0); X1, Y1 = self.px(x1, y1)
        R = radius * self.h
        self._flat(lambda d: d.rounded_rectangle([X0, Y0, X1, Y1], radius=R, fill=255), fill, opacity, soft)
        if outline:
            k = radius * 0.6
            pts = []
            for cx, cy, a0 in ((x1 - k, y0 + k * self.w / self.h, -90), (x1 - k, y1 - k * self.w / self.h, 0),
                               (x0 + k, y1 - k * self.w / self.h, 90), (x0 + k, y0 + k * self.w / self.h, 180)):
                for da in range(0, 91, 15):
                    t = math.radians(a0 + da)
                    pts.append((cx + k * math.cos(t), cy + k * self.w / self.h * math.sin(t)))
            self._outline(pts, line, width)

    def blob(self, x0, y0, x1, y1, fill, line=None, width=5, opacity=1.0, soft=0.8, outline=True):
        """동글동글한 타원 면(나무·구름·쿠션 등)."""
        X0, Y0 = self.px(x0, y0); X1, Y1 = self.px(x1, y1)
        self._flat(lambda d: d.ellipse([X0, Y0, X1, Y1], fill=255), fill, opacity, soft)
        if outline:
            cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
            pts = [(cx + rx * math.cos(t), cy + ry * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
            self._outline(pts, line, width)

    def shape(self, pts, fill, line=None, width=4, opacity=1.0, soft=0.8, outline=True):
        P = [self.px(x, y) for x, y in pts]
        self._flat(lambda d: d.polygon(P, fill=255), fill, opacity, soft)
        if outline:
            self._outline(pts, line, width)

    def line(self, pts, color=None, width=4):
        self._outline(pts, color, width, closed=False)

    def boxes(self, x0, y0, cols, rows, cw, ch, gx, gy, fill, special=None, **kw):
        special = {(s[0], s[1]): s[2] for s in (special or [])}
        for r in range(rows):
            for c in range(cols):
                xa, ya = x0 + c * (cw + gx), y0 + r * (ch + gy)
                self.box(xa, ya, xa + cw, ya + ch, special.get((r, c), fill), **kw)

    def fill_all(self, color, opacity=1.0):
        self.img = self.img * (1 - opacity) + hexrgb(color) * opacity

    def soft_gradient(self, y0, y1, top, bottom, opacity=1.0):
        Y0, Y1 = int(y0 * self.h), int(y1 * self.h)
        t = np.linspace(0, 1, max(Y1 - Y0, 1))[:, None, None]
        c = hexrgb(top) * (1 - t) + hexrgb(bottom) * t
        self.img[Y0:Y1] = self.img[Y0:Y1] * (1 - opacity) + c * opacity

    def mongle_finish(self, glow=0.22, lift=0.05):
        """몽글 마무리: 부드러운 빛 번짐 + 파스텔로 살짝 밝게."""
        blur = ndi.gaussian_filter(self.img, (14, 14, 0))
        self.img = self.img * (1 - glow) + np.maximum(self.img, blur) * glow
        self.img = self.img * (1 - lift) + 255 * lift

    def texture(self, mottle=0.06, grain=0.03, wet_edge=0.45, hatch=0.05, fiber=0.008, warm=0.04):
        """수채+색연필 질감 마무리(옵션): 안료 얼룩·입자, 색 경계에 물감이 고이는 가장자리,
        어두운 곳에 겹치는 색연필 해칭, 종이 섬유. 납작한 면을 '그림책 종이 위에 칠한' 느낌으로."""
        h, w = self.h, self.w
        img = self.img
        # 1) 안료 얼룩(저주파) + 입자(고주파) — 곱하기로 자연스럽게
        blot = (self.noise_lo - 0.5) * 0.9 + (self.noise_mid - 0.5) * 0.6
        img = img * (1 + blot[..., None] * mottle * 2.0)
        img = img * (1 + (self.noise_hi[..., None] - 0.5) * grain * 1.6)
        # 2) 물감이 가장자리에 고이는 효과: 밝기 경계를 따라 살짝 짙게
        lum = img.mean(axis=2)
        gy, gx = np.gradient(ndi.gaussian_filter(lum, 1.6))
        edge = np.clip(np.hypot(gx, gy) * 2.2, 0, 1)
        edge = ndi.gaussian_filter(edge, 1.2)
        img = img * (1 - edge[..., None] * wet_edge * 0.22)
        # 3) 색연필 해칭: 대각선 줄무늬를 종이 결로 끊어서, 어두운 면에 더 많이
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        stripes = 0.5 + 0.5 * np.sin((xx * 0.8 + yy * 0.6) / 2.6 + (self.noise_lo - 0.5) * 14)
        stripes = np.clip((stripes - 0.55) * 4, 0, 1) * np.clip(self.noise_hi * 1.5 - 0.25, 0, 1)
        dark = np.clip((235 - ndi.gaussian_filter(lum, 3)) / 120, 0.15, 1)
        hatch_a = (stripes * dark * hatch)[..., None]
        img = img * (1 - hatch_a) + hexrgb("#6B5651") * hatch_a * 0.9
        # 4) 종이 섬유(가로세로로 길게 늘인 잡음)
        fib = ndi.gaussian_filter(self.rng.random((h, w)).astype(np.float32), (0.4, 5)) - \
            ndi.gaussian_filter(self.rng.random((h, w)).astype(np.float32), (5, 0.4))
        img = img * (1 + fib[..., None] * fiber * 9)
        # 5) 따뜻한 종이색이 살짝 비침
        img = img * (1 - warm) + img * hexrgb("#FFF4E0") / 255.0 * warm
        self.img = img

    def paper_grain(self, strength=0.06):
        g = (self.noise_hi - 0.5) * strength * 0.6 + (self.noise_mid - 0.5) * strength * 0.5
        self.img = self.img * (1 + g[..., None])

    def run(self, ops):
        for op in ops:
            op = dict(op)
            kind = op.pop("type")
            getattr(self, kind)(**op)
        return np.clip(self.img, 0, 255)


# ───────────────────────── 캐릭터 ─────────────────────────
_cut_cache = {}


def cutout(pose):
    if pose not in _cut_cache:
        _cut_cache[pose] = Image.open(os.path.join(CUT_DIR, pose + ".png")).convert("RGBA")
    return _cut_cache[pose]


def draw_actor(frame, actor, t, fidx, cam_fn, rng):
    keys = actor["keys"]
    pose = interp(keys, t, "pose", actor.get("pose", "front"))
    x, y = interp(keys, t, "x", 0.5), interp(keys, t, "y", 0.8)        # 발밑 중심 (world 0~1)
    h = interp(keys, t, "h", 0.3)                                         # 키 (world 높이 비율)
    rot = interp(keys, t, "rot", 0.0)
    flip = interp(keys, t, "flip", False)
    alpha = interp(keys, t, "opacity", 1.0)
    # 숨쉬기
    sy = 1.0
    if actor.get("breath", True):
        sy = 1 + 0.018 * math.sin(2 * math.pi * t / 2.4)
    # 콩콩 뛰기 (hop: 초당 횟수, 높이=키 비율)
    hop = actor.get("hop")
    lift = 0.0
    if hop and interp(keys, t, "hopping", 1.0) > 0.5:
        ph = (t * hop["rate"]) % 1.0
        lift = abs(math.sin(math.pi * ph)) * hop.get("height", 0.12) * h
        sy *= 1 - 0.06 * (1 - abs(math.sin(math.pi * ph)))  # 착지할 때 살짝 눌림
    # 손그림 떨림: 2프레임마다 아주 조금 달라짐
    boil = actor.get("boil", 1.0)
    brng = np.random.default_rng(1000 + fidx // 2)
    rot += brng.normal(0, 0.35) * boil
    jit = brng.normal(0, 0.0012, 2) * boil

    img = cutout(pose)
    if flip:
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    # 화면 좌표로
    X, Y, S = cam_fn(x + jit[0], y - lift + jit[1])
    Hpx = h * S
    Wpx = Hpx * img.width / img.height / sy ** 0.5
    Hpx *= sy
    im2 = img.resize((max(int(Wpx), 2), max(int(Hpx), 2)), Image.LANCZOS)
    if abs(rot) > 0.01:
        im2 = im2.rotate(rot, resample=Image.BICUBIC, expand=True, center=(im2.width / 2, im2.height))
    if alpha < 1:
        a = np.asarray(im2).copy(); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8); im2 = Image.fromarray(a)
    # 바닥 그림자
    if actor.get("shadow", True):
        gx, gy, _ = cam_fn(x, y)
        sw, sh = Wpx * 0.75 * (1 - lift / (h + 1e-6) * 0.8), Hpx * 0.06
        sh_l = Image.new("L", frame.size, 0)
        ImageDraw.Draw(sh_l).ellipse([gx - sw / 2, gy - sh / 2, gx + sw / 2, gy + sh / 2], fill=70)
        sh_l = sh_l.filter(ImageFilter.GaussianBlur(max(sh, 2)))
        frame.paste((120, 110, 120), (0, 0), sh_l)
    frame.alpha_composite(im2, (int(X - im2.width / 2), int(Y - im2.height)))


# ───────────────────────── 효과 ─────────────────────────
def fx_glow(frame_arr, fx, t, cam_fn):
    x0, y0 = cam_fn(fx["rect"][0], fx["rect"][1])[:2]
    x1, y1 = cam_fn(fx["rect"][2], fx["rect"][3])[:2]
    amp = fx.get("flicker", 0.03)
    k = 1 + amp * math.sin(2 * math.pi * t * fx.get("rate", 0.7)) + amp * 0.5 * math.sin(2 * math.pi * t * 2.3)
    m = Image.new("L", (frame_arr.shape[1], frame_arr.shape[0]), 0)
    pad = (x1 - x0) * fx.get("spread", 0.8)
    ImageDraw.Draw(m).rectangle([x0, y0, x1, y1], fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(pad)), np.float32)[..., None] / 255.0
    c = hexrgb(fx.get("color", "#F3DDB0"))
    a = m * fx.get("strength", 0.35) * k
    return frame_arr * (1 - a) + c * a


def fx_particles(frame, fx, t, cam_fn, W, H):
    rng = np.random.default_rng(fx.get("seed", 3))
    n = fx.get("count", 40)
    col = tuple(int(v) for v in hexrgb(fx.get("color", "#FFFFFF")))
    size = fx.get("size", 0.008) * H
    d = ImageDraw.Draw(frame)
    for i in range(n):
        x0, y0 = rng.random(), rng.random() * 1.2 - 0.2
        sp, sway, ph = rng.uniform(0.04, 0.1), rng.uniform(0.01, 0.03), rng.random() * 6.28
        y = (y0 + sp * t * fx.get("speed", 1.0)) % 1.2 - 0.1
        x = x0 + sway * math.sin(t * 1.5 + ph)
        r = size * rng.uniform(0.6, 1.3)
        d.ellipse([x * W - r, y * H - r * 0.6, x * W + r, y * H + r * 0.6], fill=col + (int(200 * fx.get("opacity", 0.7)),))


def vignette(W, H, strength):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    return (1 - strength * np.clip(r - 0.55, 0, 1) ** 1.6)[..., None]


# ───────────────────────── 렌더 ─────────────────────────
def render(spec, out_path, stills_dir=None):
    W, H = spec.get("size", [1920, 1080])
    fps = spec.get("fps", 24)
    dur = float(spec["duration"])
    n = max(1, round(dur * fps))
    margin = spec.get("world_margin", 0.12)
    WW, WH = int(W * (1 + margin)), int(H * (1 + margin))

    bg = spec.get("background", {})
    if "image" in bg:
        world = np.asarray(Image.open(os.path.join(ROOT, bg["image"])).convert("RGB").resize((WW, WH)), np.float32)
    else:
        world = Painter(WW, WH, bg.get("seed", 7)).run(bg.get("ops", []))
    world_img = Image.fromarray(world.astype(np.uint8))
    grain = Painter(W, H, 99)
    mongle = spec.get("style", "mongle") == "mongle"
    grain_map = 1 + ((grain.noise_hi - 0.5) * (0.008 if mongle else 0.035) + (grain.noise_mid - 0.5) * (0.0 if mongle else 0.03))[..., None]
    vig = vignette(W, H, spec.get("vignette", 0.06 if spec.get("style", "mongle") == "mongle" else 0.18))

    cam = spec.get("camera", [{"t": 0, "zoom": 1.0, "cx": 0.5, "cy": 0.5}])
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
                             "-preset", "medium", "-movflags", "+faststart", out_path], stdin=subprocess.PIPE)
    rng = np.random.default_rng(5)
    stills = {0, n // 2, n - 1}
    for f in range(n):
        t = f / fps
        zoom = interp(cam, t, "zoom", 1.0)
        cx, cy = interp(cam, t, "cx", 0.5), interp(cam, t, "cy", 0.5)
        # 카메라 창 (world 픽셀)
        vw, vh = W / zoom, H / zoom
        left = min(max(cx * WW - vw / 2, 0), WW - vw)
        top = min(max(cy * WH - vh / 2, 0), WH - vh)
        sc = zoom

        def cam_fn(x, y, left=left, top=top, sc=sc):
            return (x * WW - left) * sc, (y * WH - top) * sc, WH * sc

        frame = world_img.resize((W, H), Image.BICUBIC, box=(left, top, left + vw, top + vh)).convert("RGBA")
        arr = np.asarray(frame.convert("RGB"), np.float32)
        for fx in spec.get("fx", []):
            if fx["type"] == "glow":
                arr = fx_glow(arr, fx, t, cam_fn)
        frame = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
        for actor in spec.get("actors", []):
            draw_actor(frame, actor, t, f, cam_fn, rng)
        for fx in spec.get("fx", []):
            if fx["type"] == "particles":
                layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                fx_particles(layer, fx, t, cam_fn, W, H)
                frame.alpha_composite(layer)
        arr = np.asarray(frame.convert("RGB"), np.float32) * grain_map * vig
        fade = spec.get("fade", {})
        if fade.get("in") and t < fade["in"]:
            arr = arr * (t / fade["in"]) + np.array(PAPER) * (1 - t / fade["in"])
        if fade.get("out") and t > dur - fade["out"]:
            k = (dur - t) / fade["out"]
            arr = arr * k + np.array(PAPER) * (1 - k)
        out = np.clip(arr, 0, 255).astype(np.uint8)
        proc.stdin.write(out.tobytes())
        if stills_dir and f in stills:
            Image.fromarray(out).save(os.path.join(stills_dir, f"still_{f:03d}.jpg"), quality=88)
    proc.stdin.close()
    proc.wait()
    return n
