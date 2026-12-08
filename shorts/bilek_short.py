"""Shorts (manken tarzı): Bilek ve el için 3 masa başı egzersizi.

Çalıştırma: python3 shorts/bilek_short.py  ->  shorts/out/bilek_manken.mp4
"""
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

import mannequin_short as ms
from mannequin_short import (W, H, FPS, TEAL, AMBER, WHITE, MUTED, F_HUGE, F_MED, F_SM, F_XS,
                             HANDLE, F_HANDLE, ease, capsule, disc, eye, composite,
                             text_c, header, counter, front_pose)
from bel_short import new_masks, limb
from kambur_short import front_torso, front_head

OUT = Path(__file__).parent / "out" / "bilek_manken.mp4"
AUDIO = Path(__file__).parent / "audio" / "bilek_voice.mp3"

# Scene cuts aligned to pauses in the voiceover (audio/bilek_voice.mp3)
SCENES = [(0.0, 4.7, "hook"), (4.7, 14.0, "stretch"), (14.0, 20.9, "fist"),
          (20.9, 28.2, "circles"), (28.2, 33.5, "outro")]
DURATION = SCENES[-1][1]


def side_body(b, e, cx=W / 2 - 150):
    """Ayakta, yandan duran manken (kambur_short.side_squeeze ile aynı gövde)."""
    hip = (cx, 1230)
    knee = (cx + 20, 1520)
    ankle = (cx, H - 110)
    capsule(b, hip, knee, 155)
    capsule(b, knee, ankle, 125)
    capsule(b, ankle, (ankle[0] + 120, ankle[1] + 10), 70)
    disc(b, (hip[0] - 45, hip[1] - 5), 110)
    L = (cx - 5, hip[1] - 170)
    C = (cx + 5, L[1] - 170)
    sh = (cx - 5, C[1] - 90)
    hc = (sh[0] + 55, sh[1] - 165)
    capsule(b, hip, L, 245)
    capsule(b, L, C, 245)
    capsule(b, C, sh, 235)
    disc(b, (sh[0], sh[1] + 40), 120)
    capsule(b, sh, hc, 115)
    disc(b, hc, 145)
    eye(e, (hc[0] + 95, hc[1] - 15), 0.0, 24, 66)
    return sh


def side_arm(deg, pull=False, hand_len=120):
    """Kol öne uzanık; el bileğinden `deg` derece aşağı (+) ya da yukarı (-) kıvrılır."""
    body, eyes, b, e = new_masks()
    sh = side_body(b, e)
    S = (sh[0] + 10, sh[1] + 80)
    E = (S[0] + 170, S[1] + 80)
    Wr = (E[0] + 230, E[1] - 20)
    th = math.radians(deg)
    Hd = (Wr[0] + hand_len * math.cos(th), Wr[1] + hand_len * math.sin(th))
    if pull:  # diğer el parmakları aşağı çeker
        limb(b, [(sh[0] - 15, sh[1] + 70), (sh[0] + 70, sh[1] + 370), (Hd[0] + 5, Hd[1] + 45)], [96, 86])
    limb(b, [S, E, Wr], [96, 86])
    limb(b, [Wr, Hd], [84 if pull else 72])
    return body, eyes, Wr, Hd


def front_fists(f, cx=W / 2):
    """f = 0 yumruk, f = 1 parmaklar sonuna kadar açık."""
    body, eyes, b, e = new_masks()
    sh = 1000
    front_torso(b, cx, sh)
    front_head(b, e, cx)
    hands = []
    for s in (-1, 1):
        S = (cx + s * 235, sh + 85)
        E = (cx + s * 335, 1300)
        Wr = (cx + s * 350, 1070)
        limb(b, [S, E, Wr], [100, 92])
        c = (Wr[0] + s * 5, Wr[1] - 55)
        disc(b, c, 64 - 14 * f)
        for k in range(5):
            ang = math.radians(-62 + 31 * k)
            ln = 105 * f
            if ln > 6:
                capsule(b, c, (c[0] + ln * math.sin(ang), c[1] - ln * math.cos(ang)), 30)
        hands.append(c)
    return body, eyes, hands


def hold_wave(lt, period):
    """0 -> 1 -> bekle -> 0 (tutma süresiyle)."""
    x = (lt % period) / period
    return ease(min(1.0, x / 0.25)) if x < 0.75 else ease((1 - x) / 0.25)


def scene_at(t):
    for st, en, k in SCENES:
        if st <= t < en:
            return k, t - st, en - st
    st, en, k = SCENES[-1]
    return k, t - st, en - st


def frame(t):
    kind, lt, dur = scene_at(t)
    extra = None
    if kind == "stretch":
        cyc = dur / 2
        u = hold_wave(lt, cyc)
        body, eyes, Wr, Hd = side_arm(66 * u, pull=True, hand_len=150)
        extra = (Wr, int(lt // cyc) % 2)
    elif kind == "fist":
        f = 0.5 - 0.5 * math.cos(2 * math.pi * lt / 1.5)
        body, eyes, hands = front_fists(ease(f))
        extra = hands
    elif kind == "circles":
        deg = 38 * math.sin(2 * math.pi * lt / 2.2)
        body, eyes, Wr, Hd = side_arm(deg)
        extra = (Wr, lt)
    else:
        body, eyes, _ = front_pose()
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
        text_c(d, 190, "BİLEKLERİN", F_HUGE, WHITE, a1, (1 - a1) * 40)
        text_c(d, 320, "Mİ YORULDU?", F_HUGE, TEAL, a1, (1 - a1) * 40)
        d.rounded_rectangle([130, 1400, W - 130, 1565], radius=40, fill=(8, 12, 25, int(215 * a2)))
        text_c(d, 1422, "Klavye ve fare kullananlar için", F_SM, WHITE, a2)
        text_c(d, 1490, "30 saniyede 3 egzersiz", F_MED, AMBER, a2)
    elif kind == "stretch":
        Wr, phase = extra
        sub = "Avuç yukarı, parmakları aşağı çek" if phase == 0 else "Şimdi avuç aşağı, parmakları aşağı çek"
        header(d, 1, "Bilek germe", sub, lt)
        counter(d, "15 sn tut  •  avuç yukarı + aşağı", lt, dur)
    elif kind == "fist":
        header(d, 2, "Yumruk aç-kapa", "Yumruk yap, parmakları sonuna kadar aç", lt)
        counter(d, "10 tekrar  •  yavaşça", lt, dur)
    elif kind == "circles":
        Wr, lt2 = extra
        header(d, 3, "Bilek çevirme", "Yavaş, geniş daireler çiz", lt)
        a0 = 360 * lt2 / 2.2
        c = (Wr[0] + 90, Wr[1] - 10)
        pts = [(c[0] + 110 * math.cos(math.radians(a0 + 280 * i / 30)),
                c[1] + 110 * math.sin(math.radians(a0 + 280 * i / 30))) for i in range(31)]
        d.line(pts, fill=AMBER + (255,), width=12, joint="curve")
        ms.arrow(d, pts[-4], pts[-1])
        counter(d, "Her yöne 10 tekrar", lt, dur)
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
