"""Shorts (manken tarzı): Kambur duruş için 3 üst sırt egzersizi.

Çalıştırma: python3 shorts/kambur_short.py  ->  shorts/out/kambur_manken.mp4
"""
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

import mannequin_short as ms
from mannequin_short import (W, H, FPS, TEAL, AMBER, WHITE, MUTED, F_HUGE, F_MED, F_SM, F_XS,
                             HANDLE, F_HANDLE, ease, capsule, disc, poly, eye, composite,
                             text_c, arrow, header, counter, front_pose)
from bel_short import new_masks, limb

OUT = Path(__file__).parent / "out" / "kambur_manken.mp4"
AUDIO = Path(__file__).parent / "audio" / "kambur_voice.mp3"

# Scene cuts aligned to pauses in the voiceover (audio/kambur_voice.mp3)
SCENES = [(0.0, 4.2, "hook"), (4.2, 12.7, "squeeze"), (12.7, 20.85, "open"),
          (20.85, 27.85, "angel"), (27.85, 33.5, "outro")]
DURATION = SCENES[-1][1]


def front_torso(b, cx, sh):
    y0 = 1000
    poly(b, [(cx - 70, y0 - 60), (cx + 70, y0 - 60), (cx + 235, sh + 20), (cx + 255, sh + 120),
             (cx + 205, H + 50), (cx - 205, H + 50), (cx - 255, sh + 120), (cx - 235, sh + 20)])
    for s in (-1, 1):
        disc(b, (cx + s * 225, sh + 85), 85)


def front_head(b, e, cx):
    neck = (cx, 980)
    hc = (cx, 750)
    capsule(b, neck, (cx, 870), 125)
    b.ellipse([(hc[0] - 150) * ms.SS, (hc[1] - 160) * ms.SS, (hc[0] + 150) * ms.SS, (hc[1] + 160) * ms.SS],
              fill=255)
    for s in (-1, 1):
        eye(e, (cx + s * 52, hc[1] - 15))
    return hc


# ---------- poses ----------
def side_squeeze(p, cx=W / 2 - 40):
    """p = 0 dirsekler önde, p = 1 dirsekler geride (kürek kemikleri sıkışık)."""
    body, eyes, b, e = new_masks()
    hip = (cx, 1230)
    knee = (cx + 20, 1520)
    ankle = (cx, H - 110)
    capsule(b, hip, knee, 155)
    capsule(b, knee, ankle, 125)
    capsule(b, ankle, (ankle[0] + 120, ankle[1] + 10), 70)
    disc(b, (hip[0] - 45, hip[1] - 5), 110)
    L = (cx - 5, hip[1] - 170)
    C = (cx + 5 + 12 * p, L[1] - 170)
    sh = (cx - 5 - 25 * p, C[1] - 90)
    hc = (sh[0] + 55 - 10 * p, sh[1] - 165)
    capsule(b, hip, L, 245)
    capsule(b, L, C, 245)
    capsule(b, C, sh, 235)
    disc(b, (sh[0], sh[1] + 40), 120)
    capsule(b, sh, hc, 115)
    disc(b, hc, 145)
    elbow = (sh[0] + 110 - 200 * p, sh[1] + 250)
    hand = (elbow[0] + 270, elbow[1] - 40)
    limb(b, [(sh[0], sh[1] + 60), elbow, hand], [96, 86])
    eye(e, (hc[0] + 95, hc[1] - 15), 0.0, 24, 66)
    return body, eyes, elbow


def front_open(u, cx=W / 2):
    """Eller ensede; u = 0 dirsekler içe, u = 1 dirsekler tam açık."""
    body, eyes, b, e = new_masks()
    sh = 1000
    front_torso(b, cx, sh)
    hc = (cx, 750)
    elbows = []
    for s in (-1, 1):
        S = (cx + s * 240, sh + 80)
        E = (cx + s * (175 + 175 * u), 700 + 40 * (1 - u))
        capsule(b, S, E, 100)
        capsule(b, E, (cx + s * 90, hc[1] - 40), 88)
        elbows.append(E)
    front_head(b, e, cx)
    return body, eyes, elbows


def front_angel(u, cx=W / 2):
    """Duvar meleği: u = 0 kollar 'W', u = 1 kollar 'Y' (yukarıda)."""
    body, eyes, b, e = new_masks()
    sh = 1000
    front_torso(b, cx, sh)
    hands = []
    for s in (-1, 1):
        S = (cx + s * 235, sh + 70)
        th = math.radians(-5 + 60 * u)
        E = (S[0] + s * 210 * math.cos(th), S[1] - 210 * math.sin(th))
        ph = math.radians(90 - 30 * u)
        Hd = (E[0] + s * 200 * math.cos(ph), E[1] - 200 * math.sin(ph))
        capsule(b, S, E, 100)
        capsule(b, E, Hd, 88)
        hands.append(Hd)
    front_head(b, e, cx)
    return body, eyes, hands


# ---------- frames ----------
def scene_at(t):
    for st, en, k in SCENES:
        if st <= t < en:
            return k, t - st, en - st
    st, en, k = SCENES[-1]
    return k, t - st, en - st


def hold_wave(lt, period):
    """0 -> 1 -> 0 with a pause at the top (hold)."""
    x = (lt % period) / period
    return ease(min(1.0, x / 0.25)) if x < 0.75 else ease((1 - x) / 0.25)


def frame(t):
    kind, lt, dur = scene_at(t)
    if kind == "squeeze":
        p = hold_wave(lt, 3.6)
        body, eyes, anchor = side_squeeze(p)
    elif kind == "open":
        u = hold_wave(lt, 3.6)
        body, eyes, anchor = front_open(u)
    elif kind == "angel":
        u = 0.5 - 0.5 * math.cos(2 * math.pi * lt / 3.0)
        body, eyes, anchor = front_angel(ease(u))
    else:
        body, eyes, anchor = front_pose()
    img = composite(body, eyes).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rectangle([60, 70, W - 60, 80], fill=(30, 41, 59, 255))
    d.rectangle([60, 70, 60 + (W - 120) * t / DURATION, 80], fill=TEAL + (255,))
    hw = d.textlength(HANDLE, font=F_HANDLE)
    d.text((W - 60 - hw, 140), HANDLE, font=F_HANDLE, fill=(255, 255, 255, 200),
           stroke_width=3, stroke_fill=(0, 0, 0, 140))

    if kind == "hook":
        a1, a2 = ease(lt / 0.4), ease((lt - 0.8) / 0.4)
        text_c(d, 190, "KAMBUR MU", F_HUGE, WHITE, a1, (1 - a1) * 40)
        text_c(d, 320, "DURUYORSUN?", F_HUGE, TEAL, a1, (1 - a1) * 40)
        d.rounded_rectangle([130, 1400, W - 130, 1565], radius=40, fill=(8, 12, 25, int(215 * a2)))
        text_c(d, 1422, "Masa başı çalışanlar için", F_SM, WHITE, a2)
        text_c(d, 1490, "30 saniyede 3 egzersiz", F_MED, AMBER, a2)
    elif kind == "squeeze":
        header(d, 1, "Kürek kemiği sıkıştırma", "Dirseklerini geriye çek", lt)
        x, y = anchor
        arrow(d, (x + 20, y + 110), (x - 120, y + 110))
        counter(d, "5 sn tut  •  10 tekrar", lt, dur)
    elif kind == "open":
        header(d, 2, "Göğüs açma", "Eller ensede, dirsekler yana", lt)
        for s, (x, y) in zip((-1, 1), anchor):
            arrow(d, (x + s * 20, y + 60), (x + s * 130, y + 60))
        counter(d, "5 sn tut  •  10 tekrar", lt, dur)
    elif kind == "angel":
        header(d, 3, "Duvar meleği", "Sırtın ve kolların duvarda", lt)
        up = math.sin(2 * math.pi * lt / 3.0) >= 0
        for s in (-1, 1):
            x = W / 2 + s * 430
            a, b2 = (x, 1000), (x, 760)
            arrow(d, a, b2) if up else arrow(d, b2, a)
        counter(d, "10 tekrar  •  yavaşça", lt, dur)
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
