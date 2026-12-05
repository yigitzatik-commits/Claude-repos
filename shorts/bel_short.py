"""Shorts (manken tarzı): Masa başı çalışanlar için 3 bel egzersizi.

Boyun videosundaki karakteri, arka planı ve yazı stilini kullanır.
Çalıştırma: python3 shorts/bel_short.py  ->  shorts/out/bel_manken.mp4
"""
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import mannequin_short as ms
from mannequin_short import (W, H, FPS, TEAL, AMBER, WHITE, MUTED, F_HUGE, F_MED, F_SM, F_XS,
                             HANDLE, F_HANDLE, ease, capsule, disc, poly, eye, composite,
                             text_c, arrow, arc_arrow, header, counter, front_pose)

OUT = Path(__file__).parent / "out" / "bel_manken.mp4"
AUDIO = Path(__file__).parent / "audio" / "bel_voice.mp3"

# Scene cuts aligned to pauses in the voiceover (audio/bel_voice.mp3)
SCENES = [(0.0, 4.3, "hook"), (4.3, 10.45, "pelvis"), (10.45, 17.86, "twist"),
          (17.86, 24.15, "ext"), (24.15, 29.5, "outro")]
DURATION = SCENES[-1][1]

BG_PLAIN = ms.BG


def with_chair(cx, seat_y):
    img = Image.fromarray(BG_PLAIN.astype(np.uint8))
    d = ImageDraw.Draw(img)
    wood, dark = (70, 52, 40), (45, 34, 28)
    d.rounded_rectangle([cx - 220, seat_y, cx + 260, seat_y + 40], radius=14, fill=wood)
    for x in (cx - 200, cx + 225):
        d.rectangle([x, seat_y + 40, x + 26, H], fill=dark)
    d.rounded_rectangle([cx - 250, seat_y - 520, cx - 215, seat_y + 10], radius=12, fill=dark)
    return np.asarray(img, dtype=np.float32)


SEAT_CX, SEAT_Y = W / 2 - 80, 1450
BG_CHAIR = with_chair(SEAT_CX, SEAT_Y)


def new_masks():
    body = Image.new("L", (W * ms.SS, H * ms.SS))
    eyes = Image.new("L", (W * ms.SS, H * ms.SS))
    return body, eyes, ImageDraw.Draw(body), ImageDraw.Draw(eyes)


def limb(b, pts, widths, gap=12):
    """Arm drawn over the body: carve a thin dark outline first, then the arm."""
    for col, extra in ((0, gap), (255, 0)):
        for (p, q), w in zip(zip(pts, pts[1:]), widths):
            capsule(b, p, q, w + extra, col)


# ---------- poses ----------
def side_seated(t, cx=SEAT_CX):
    """t = +1 belin çukur (öne eğik pelvis), t = -1 belin yuvarlak (arkaya eğik pelvis)."""
    body, eyes, b, e = new_masks()
    r = max(0.0, -t)
    hip = (cx, SEAT_Y - 110)
    L = (cx + 40 * t, hip[1] - 175)
    C = (cx - 15 + 15 * t - 20 * r, L[1] - 170)
    sh = (cx + 10 + 10 * t + 15 * r, C[1] - 90 + 20 * r)
    hc = (sh[0] + 55 + 45 * r, sh[1] - 150 + 25 * r)
    disc(b, (hip[0] - 25 - 15 * t, hip[1] + 15), 140)
    capsule(b, hip, L, 250)
    capsule(b, L, C, 245)
    capsule(b, C, sh, 235)
    disc(b, (sh[0], sh[1] + 40), 120)
    knee = (cx + 330, SEAT_Y - 70)
    capsule(b, (hip[0], hip[1] + 30), knee, 150)
    ankle = (cx + 345, H - 150)
    capsule(b, knee, ankle, 120)
    capsule(b, ankle, (ankle[0] + 110, ankle[1] + 10), 70)
    capsule(b, sh, hc, 115)
    disc(b, hc, 145)
    limb(b, [(sh[0] + 5, sh[1] + 60), (sh[0] + 60, sh[1] + 330), (cx + 240, SEAT_Y - 115)], [100, 90])
    eye(e, (hc[0] + 95, hc[1] - 15), 0.0, 24, 66)
    return body, eyes, L


def front_twist(r, cx=W / 2):
    """r in [-1, 1]: gövde sağa / sola dönük; kalça sabit."""
    body, eyes, b, e = new_masks()
    y0 = sh = 1000
    k = 1 - 0.38 * abs(r)
    o = 70 * r
    poly(b, [(cx - 70 + o, y0 - 60), (cx + 70 + o, y0 - 60), (cx + o + 235 * k, sh + 20),
             (cx + o + 255 * k, sh + 120), (cx + 205, H + 50), (cx - 205, H + 50),
             (cx + o - 255 * k, sh + 120), (cx + o - 235 * k, sh + 20)])
    for s in (-1, 1):
        disc(b, (cx + o + s * 225 * k, sh + 85), 85)
    # arms crossed on the chest, hands on the opposite shoulders
    for s in (-1, 1):
        limb(b, [(cx + o + s * 250 * k, sh + 140), (cx + o + s * 215 * k, sh + 430)], [104])
    for s in (-1, 1):
        limb(b, [(cx + o + s * 215 * k, sh + 430), (cx + o - s * 150 * k, sh + 170)], [92])
    neck = (cx + 1.2 * o, y0 - 20)
    hc = (neck[0] + 35 * r, neck[1] - 230)
    capsule(b, neck, (neck[0] + 10 * r, neck[1] - 110), 125)
    b.ellipse([(hc[0] - 150) * ms.SS, (hc[1] - 160) * ms.SS, (hc[0] + 150) * ms.SS, (hc[1] + 160) * ms.SS],
              fill=255)
    for s in (-1, 1):
        near = 1 if s * r >= 0 else 0
        w = 26 * (1 - 0.35 * abs(r) * (1 - near))
        eye(e, (hc[0] + 85 * r + s * 52 * (1 - 0.25 * abs(r)), hc[1] - 15), 0.0, max(w, 14), 70)
    return body, eyes, hc


def side_stand(a, cx=W / 2 - 40):
    """a: geriye esneme açısı (radyan)."""
    body, eyes, b, e = new_masks()
    up = lambda p, ang, n: (p[0] - math.sin(ang) * n, p[1] - math.cos(ang) * n)
    hip = (cx + 90 * a, 1230)
    knee = (cx + 20 + 30 * a, 1520)
    ankle = (cx, H - 110)
    capsule(b, hip, knee, 155)
    capsule(b, knee, ankle, 125)
    capsule(b, ankle, (ankle[0] + 120, ankle[1] + 10), 70)
    disc(b, (hip[0] - 35, hip[1] - 5), 125)
    L = up(hip, 0.55 * a, 170)
    C = up(L, 0.9 * a, 170)
    sh = up(C, a, 90)
    hc = up(sh, 0.7 * a, 160)
    hc = (hc[0] + 50, hc[1] - 20)
    capsule(b, hip, L, 245)
    capsule(b, L, C, 245)
    capsule(b, C, sh, 235)
    disc(b, (sh[0], sh[1] + 40), 120)
    capsule(b, sh, hc, 115)
    disc(b, hc, 145)
    limb(b, [(sh[0] - 15, sh[1] + 60), (sh[0] - 120, sh[1] + 300), (hip[0] - 120, hip[1] - 150)], [96, 86])
    eye(e, (hc[0] + 95, hc[1] - 15), -0.4 * a, 24, 66)
    return body, eyes, hip


# ---------- frames ----------
def scene_at(t):
    for st, en, k in SCENES:
        if st <= t < en:
            return k, t - st, en - st
    st, en, k = SCENES[-1]
    return k, t - st, en - st


def render(body, eyes, bg):
    ms.BG = bg
    try:
        return composite(body, eyes).convert("RGBA")
    finally:
        ms.BG = BG_PLAIN


def frame(t):
    kind, lt, dur = scene_at(t)
    bg = BG_PLAIN
    if kind == "pelvis":
        ph = 2 * math.pi * lt / 2.6
        tilt = max(-1.0, min(1.0, 1.4 * math.sin(ph)))
        body, eyes, anchor = side_seated(tilt)
        bg = BG_CHAIR
    elif kind == "twist":
        rot = max(-1.0, min(1.0, 1.5 * math.sin(2 * math.pi * lt / 6.0)))
        body, eyes, anchor = front_twist(rot)
    elif kind == "ext":
        a = math.radians(30) * ease(0.5 - 0.6 * math.cos(2 * math.pi * lt / 2.6))
        body, eyes, anchor = side_stand(a)
    else:
        body, eyes, anchor = front_pose()
    img = render(body, eyes, bg)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rectangle([60, 70, W - 60, 80], fill=(30, 41, 59, 255))
    d.rectangle([60, 70, 60 + (W - 120) * t / DURATION, 80], fill=TEAL + (255,))
    hw = d.textlength(HANDLE, font=F_HANDLE)
    d.text((W - 60 - hw, 140), HANDLE, font=F_HANDLE, fill=(255, 255, 255, 200),
           stroke_width=3, stroke_fill=(0, 0, 0, 140))

    if kind == "hook":
        a1, a2 = ease(lt / 0.4), ease((lt - 0.8) / 0.4)
        text_c(d, 190, "BELİN Mİ", F_HUGE, WHITE, a1, (1 - a1) * 40)
        text_c(d, 320, "AĞRIYOR?", F_HUGE, TEAL, a1, (1 - a1) * 40)
        d.rounded_rectangle([130, 1400, W - 130, 1565], radius=40, fill=(8, 12, 25, int(215 * a2)))
        text_c(d, 1422, "Masa başı çalışanlar için", F_SM, WHITE, a2)
        text_c(d, 1490, "30 saniyede 3 egzersiz", F_MED, AMBER, a2)
    elif kind == "pelvis":
        header(d, 1, "Oturarak pelvis eğme", "Belini çukurlaştır, sonra yuvarla", lt)
        forward = math.cos(2 * math.pi * lt / 2.6) > 0
        x, y = anchor
        if forward:
            arrow(d, (x - 260, y), (x - 150, y))
        else:
            arrow(d, (x - 150, y), (x - 260, y))
        counter(d, "10 tekrar  •  yavaşça", lt, dur)
    elif kind == "twist":
        header(d, 2, "Gövde çevirme", "Sırtın dik, kalçan sabit", lt)
        s = 1 if math.cos(2 * math.pi * lt / 6.0) >= 0 else -1
        pts = [(W / 2 + 330 * math.cos(math.radians(th)), 1700 + 70 * math.sin(math.radians(th)))
               for th in np.linspace(90 + s * 70, 90 - s * 70, 30)]
        pts = [(x, y - 1170) for x, y in pts]
        d.line(pts, fill=AMBER + (255,), width=12, joint="curve")
        arrow(d, pts[-4], pts[-1])
        counter(d, "5 sn tut  •  her iki yön", lt, dur)
    elif kind == "ext":
        header(d, 3, "Ayakta geriye esneme", "Eller belde, yavaşça geriye", lt)
        arc_arrow(d, anchor, 700, -105, -130)
        counter(d, "5 tekrar  •  zorlamadan", lt, dur)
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
