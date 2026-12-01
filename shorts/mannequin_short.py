"""Örnek Shorts (manken tarzı): Masa başı çalışanlar için 3 boyun egzersizi.

Çalıştırma: python3 shorts/mannequin_short.py  ->  shorts/out/boyun_manken.mp4
"""
import math
import random
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 24
SS = 2
OUT = Path(__file__).parent / "out" / "boyun_manken.mp4"

TEAL = (45, 212, 191)
AMBER = (245, 158, 11)
WHITE = (248, 250, 252)
MUTED = (170, 180, 200)
BODY = np.array([28, 33, 52], dtype=np.float32)
WARM = np.array([255, 150, 60], dtype=np.float32)
COOL = np.array([80, 130, 255], dtype=np.float32)

FD = "/usr/share/fonts/opentype/inter/"
F = lambda s, w="ExtraBold": ImageFont.truetype(f"{FD}Inter-{w}.otf", s)
F_HUGE, F_BIG, F_MED, F_SM, F_XS = F(118), F(78), F(50, "Bold"), F(40, "SemiBold"), F(36, "Medium")

# Scene cuts aligned to pauses in the voiceover (audio/voice_take1.mp3)
AUDIO = Path(__file__).parent / "audio" / "voice_take1.mp3"
HANDLE = "@posturlab"
F_HANDLE = F(34, "SemiBold")

SCENES = [(0.0, 5.0, "hook"), (5.0, 12.3, "chin"), (12.3, 19.4, "tilt"),
          (19.4, 25.75, "roll"), (25.75, 32.5, "outro")]
DURATION = SCENES[-1][1]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


# ---------- background (built once) ----------
def build_bg():
    y = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([14, 20, 40]), np.array([5, 7, 15])
    arr = (top * (1 - y) + bot * y) * np.ones((1, W, 1))
    shelf = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(shelf)
    rnd = random.Random(4)
    for row in (520, 900):
        d.rectangle([0, row + 150, W, row + 165], fill=(30, 45, 80))
        x = 20
        while x < W:
            w = rnd.randint(40, 70)
            h = rnd.randint(150, 260)
            c = rnd.choice([(40, 70, 120), (90, 60, 30), (30, 90, 90), (60, 50, 90)])
            d.rounded_rectangle([x, row + 150 - h, x + w, row + 150], radius=18, fill=c)
            x += w + rnd.randint(25, 60)
    shelf = np.asarray(shelf.filter(ImageFilter.GaussianBlur(16)), dtype=np.float32) * 0.55
    arr = arr + shelf
    yy, xx = np.mgrid[0:H, 0:W]
    lamp = np.exp(-(((xx - 40) ** 2 + (yy - 190) ** 2) / (2 * 240.0 ** 2)))[..., None]
    arr += lamp * WARM * 0.55
    vig = 1 - 0.55 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
    arr *= np.clip(vig, 0.25, 1)[..., None]
    # lamp shade
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.line([40, 0, 40, 80], fill=(60, 45, 30), width=10)
    d.polygon([(-30, 175), (110, 175), (75, 80), (5, 80)], fill=(150, 95, 45))
    d.ellipse([-10, 162, 90, 190], fill=(255, 215, 150))
    return np.asarray(img, dtype=np.float32)


BG = build_bg()


# ---------- character masks ----------
def capsule(d, a, b, w, fill=255):
    s = SS
    d.line([a[0] * s, a[1] * s, b[0] * s, b[1] * s], fill=fill, width=int(w * s))
    for p in (a, b):
        r = w / 2
        d.ellipse([(p[0] - r) * s, (p[1] - r) * s, (p[0] + r) * s, (p[1] + r) * s], fill=fill)


def disc(d, c, r):
    d.ellipse([(c[0] - r) * SS, (c[1] - r) * SS, (c[0] + r) * SS, (c[1] + r) * SS], fill=255)


def poly(d, pts):
    d.polygon([(x * SS, y * SS) for x, y in pts], fill=255)


def eye(d, c, ang=0.0, w=26, h=70):
    # vertical pill rotated by ang
    dx, dy = math.sin(ang) * (h - w) / 2, -math.cos(ang) * (h - w) / 2
    capsule(d, (c[0] - dx, c[1] - dy), (c[0] + dx, c[1] + dy), w)


def front_pose(tilt=0.0, sdy=0.0, cx=W / 2):
    body = Image.new("L", (W * SS, H * SS))
    eyes = Image.new("L", (W * SS, H * SS))
    b, e = ImageDraw.Draw(body), ImageDraw.Draw(eyes)
    y0 = 1000
    sh = y0 + sdy
    ang = math.radians(tilt)
    nd = (math.sin(ang), -math.cos(ang))
    neck = (cx, y0 - 20)
    hc = (neck[0] + nd[0] * 230, neck[1] + nd[1] * 230)
    # torso + trapezius
    poly(b, [(cx - 70, y0 - 60), (cx + 70, y0 - 60), (cx + 235, sh + 20), (cx + 255, sh + 120),
             (cx + 205, H + 50), (cx - 205, H + 50), (cx - 255, sh + 120), (cx - 235, sh + 20)])
    for s in (-1, 1):
        disc(b, (cx + s * 225, sh + 85), 85)
    # arms: carve a thin gap (wider black capsule), then draw the arm
    for col, extra in ((0, 12), (255, 0)):
        for s in (-1, 1):
            capsule(b, (cx + s * 262, sh + 150), (cx + s * 330, sh + 520), 108 + extra, col)
            capsule(b, (cx + s * 330, sh + 520), (cx + s * 310, sh + 850), 98 + extra, col)
    capsule(b, neck, (neck[0] + nd[0] * 110, neck[1] + nd[1] * 110), 125)
    b.ellipse([(hc[0] - 150) * SS, (hc[1] - 160) * SS, (hc[0] + 150) * SS, (hc[1] + 160) * SS], fill=255)
    px, py = math.cos(ang), math.sin(ang)
    for s in (-1, 1):
        c = (hc[0] + s * 52 * px - 15 * nd[0], hc[1] + s * 52 * py - 15 * nd[1])
        eye(e, c, ang)
    return body, eyes, hc


def side_pose(tuck=0.0, cx=W / 2 - 60):
    body = Image.new("L", (W * SS, H * SS))
    eyes = Image.new("L", (W * SS, H * SS))
    b, e = ImageDraw.Draw(body), ImageDraw.Draw(eyes)
    sh = (cx - 20, 1060)
    poly(b, [(cx - 150, 1020), (cx + 90, 1000), (cx + 150, 1250), (cx + 130, H + 50), (cx - 160, H + 50)])
    disc(b, sh, 135)
    hc = (cx + 140 - 125 * tuck, 790 + 10 * tuck)
    capsule(b, (cx + 10, 990), (hc[0] - 20, hc[1] + 110), 120)
    disc(b, hc, 150)
    capsule(b, (sh[0], sh[1] + 40), (cx + 20, 1500), 115)
    capsule(b, (cx + 20, 1500), (cx + 300, 1560), 100)
    eye(e, (hc[0] + 100, hc[1] - 15), 0.0, 24, 66)
    return body, eyes, hc


def to_arr(m):
    return np.asarray(m.resize((W, H), Image.BILINEAR), dtype=np.float32) / 255.0


def composite(body, eyes):
    M = to_arr(body)
    E = to_arr(eyes)
    small = body.resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
    inner = np.asarray(small.resize((W, H), Image.BILINEAR), dtype=np.float32) / 255.0
    yy = np.linspace(1.25, 0.75, H)[:, None]
    shade = (0.55 + 0.75 * inner * inner) * yy
    col = BODY * shade[..., None]
    warm = np.clip(M - np.roll(M, (16, 20), (0, 1)), 0, 1)
    cool = np.clip(M - np.roll(M, (6, -14), (0, 1)), 0, 1)
    rim = Image.fromarray((np.maximum(warm, cool * 0.6) * 255).astype(np.uint8))
    warm = np.asarray(Image.fromarray((warm * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    cool = np.asarray(Image.fromarray((cool * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)), np.float32) / 255
    out = BG * (1 - M[..., None]) + col * M[..., None]
    out += (warm * M)[..., None] * WARM * 0.9 + (cool * M)[..., None] * COOL * 0.55
    glow = np.asarray(eyes.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(7))
                      .resize((W, H), Image.BILINEAR), np.float32) / 255
    out += glow[..., None] * np.array(TEAL, np.float32) * 1.6
    out = out * (1 - E[..., None]) + np.array([225, 255, 250], np.float32) * E[..., None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


# ---------- overlays ----------
def text_c(d, y, txt, f, fill, a=1.0, dy=0.0):
    w = d.textlength(txt, font=f)
    d.text(((W - w) / 2, y + dy), txt, font=f, fill=fill + (int(255 * a),),
           stroke_width=4, stroke_fill=(0, 0, 0, int(160 * a)))


def arrow(d, a, b, w=12, col=AMBER):
    d.line([a, b], fill=col + (255,), width=w)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for s in (-1, 1):
        p = (b[0] - 36 * math.cos(ang + s * 0.5), b[1] - 36 * math.sin(ang + s * 0.5))
        d.line([b, p], fill=col + (255,), width=w)


def arc_arrow(d, c, r, a0, a1, w=12):
    pts = [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / 30)),
            c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / 30))) for i in range(31)]
    d.line(pts, fill=AMBER + (255,), width=w, joint="curve")
    arrow(d, pts[-4], pts[-1], w)


def header(d, num, title, sub, lt):
    a = ease(lt / 0.4)
    d.rounded_rectangle([W / 2 - 55, 150, W / 2 + 55, 260], radius=28, fill=TEAL + (int(255 * a),))
    text_c(d, 160, str(num), F_BIG, (10, 15, 30), a)
    text_c(d, 290, title, F_BIG, WHITE, a, (1 - a) * 30)
    text_c(d, 395, sub, F_SM, AMBER, a, (1 - a) * 30)


def counter(d, label, lt, total):
    a = ease((lt - 0.6) / 0.4)
    d.rounded_rectangle([170, 1400, W - 170, 1515], radius=58, fill=(8, 12, 25, int(215 * a)))
    text_c(d, 1430, label, F_MED, WHITE, a)
    p = min(1, max(0, (lt - 0.6) / (total - 1.0)))
    d.rounded_rectangle([250, 1540, W - 250, 1560], radius=10, fill=(30, 41, 59, int(230 * a)))
    if p > 0:
        d.rounded_rectangle([250, 1540, 250 + (W - 500) * p, 1560], radius=10, fill=AMBER + (int(255 * a),))


def scene_at(t):
    for st, en, k in SCENES:
        if st <= t < en:
            return k, t - st, en - st
    st, en, k = SCENES[-1]
    return k, t - st, en - st


def frame(t):
    kind, lt, dur = scene_at(t)
    if kind == "chin":
        tuck = ease(0.5 - 0.65 * math.cos(2 * math.pi * lt / 2.3))
        body, eyes, hc = side_pose(tuck)
    elif kind == "tilt":
        body, eyes, hc = front_pose(tilt=34 * math.sin(2 * math.pi * lt / 4.4))
    elif kind == "roll":
        body, eyes, hc = front_pose(sdy=-40 * (0.5 - 0.5 * math.cos(2 * math.pi * lt / 1.6)))
    else:
        body, eyes, hc = front_pose()
    img = composite(body, eyes).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rectangle([60, 70, W - 60, 80], fill=(30, 41, 59, 255))
    d.rectangle([60, 70, 60 + (W - 120) * t / DURATION, 80], fill=TEAL + (255,))

    # channel handle, top right (below the platform's top-bar icons)
    hw = d.textlength(HANDLE, font=F_HANDLE)
    d.text((W - 60 - hw, 100), HANDLE, font=F_HANDLE, fill=(255, 255, 255, 200),
           stroke_width=3, stroke_fill=(0, 0, 0, 140))

    if kind == "hook":
        a1, a2 = ease(lt / 0.4), ease((lt - 0.8) / 0.4)
        text_c(d, 190, "BOYNUN MU", F_HUGE, WHITE, a1, (1 - a1) * 40)
        text_c(d, 320, "AĞRIYOR?", F_HUGE, TEAL, a1, (1 - a1) * 40)
        d.rounded_rectangle([130, 1400, W - 130, 1565], radius=40, fill=(8, 12, 25, int(215 * a2)))
        text_c(d, 1422, "Masa başı çalışanlar için", F_SM, WHITE, a2)
        text_c(d, 1490, "30 saniyede 3 egzersiz", F_MED, AMBER, a2)
    elif kind == "chin":
        header(d, 1, "Çene içe çekme", "Başını geriye kaydır, yere değil", lt)
        tuck = ease(0.5 - 0.65 * math.cos(2 * math.pi * lt / 2.3))
        arrow(d, (hc[0] + 330, hc[1]), (hc[0] + 210 - 30 * tuck, hc[1]))
        counter(d, "5 sn tut  •  10 tekrar", lt, dur)
    elif kind == "tilt":
        header(d, 2, "Boyun yan germe", "Kulağını omzuna yaklaştır", lt)
        side = 1 if math.sin(2 * math.pi * lt / 4.4) >= 0 else -1
        arc_arrow(d, (W / 2, 980), 330, -90 - side * 8, -90 + side * 40)
        counter(d, "20 sn tut  •  her iki taraf", lt, dur)
    elif kind == "roll":
        header(d, 3, "Omuz çevirme", "Yukarı, geriye ve aşağı", lt)
        for s in (-1, 1):
            c = (W / 2 + s * 330, 1000)
            arc_arrow(d, c, 60, 90 + s * 30, 90 + s * 290)
        counter(d, "10 tekrar  •  geriye doğru", lt, dur)
    else:
        a1, a2, a3 = ease(lt / 0.4), ease((lt - 0.6) / 0.4), ease((lt - 1.4) / 0.4)
        text_c(d, 190, "GÜNDE 2 KEZ", F_HUGE, WHITE, a1, (1 - a1) * 40)
        text_c(d, 320, "TEKRARLA", F_HUGE, TEAL, a1, (1 - a1) * 40)
        d.rounded_rectangle([110, 1380, W - 110, 1560], radius=40, fill=(8, 12, 25, int(215 * a2)))
        text_c(d, 1405, "Kaydet, mola verince yap", F_MED, AMBER, a2)
        text_c(d, 1470, "Ağrın geçmiyorsa fizyoterapiste danış.", F_XS, MUTED, a3)
    return Image.alpha_composite(img, ov).convert("RGB")


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if AUDIO.exists():
        cmd += ["-i", str(AUDIO), "-af", "apad", "-c:a", "aac", "-b:a", "160k", "-shortest"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", str(OUT)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(DURATION * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close()
    p.wait()
    print(OUT)


if __name__ == "__main__":
    main()
