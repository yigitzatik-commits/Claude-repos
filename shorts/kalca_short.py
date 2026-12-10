"""Shorts (manken tarzı): Kalça önü için 3 masa başı egzersizi.

Çalıştırma: python3 shorts/kalca_short.py  ->  shorts/out/kalca_manken.mp4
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

OUT = Path(__file__).parent / "out" / "kalca_manken.mp4"
AUDIO = Path(__file__).parent / "audio" / "kalca_voice.mp3"

# Sahne geçişleri kelime zamanlarına göre (audio/kalca_voice.mp3)
SCENES = [(0.0, 4.5, "hook"), (4.5, 13.4, "seated"), (13.4, 21.2, "lunge"),
          (21.2, 28.0, "bridge"), (28.0, 33.0, "outro")]
DURATION = SCENES[-1][1]
FLOOR = H - 110


def upper(b, e, hip, lean=0.0):
    """Yandan üst gövde + baş + sarkık kol. Omuz noktasını döndürür."""
    L = (hip[0] - 5 + lean * 0.3, hip[1] - 170)
    C = (hip[0] + 5 + lean * 0.7, L[1] - 170)
    sh = (hip[0] - 5 + lean, C[1] - 90)
    hc = (sh[0] + 55, sh[1] - 165)
    disc(b, (hip[0] - 45, hip[1] - 5), 110)
    capsule(b, hip, L, 245)
    capsule(b, L, C, 245)
    capsule(b, C, sh, 235)
    disc(b, (sh[0], sh[1] + 40), 120)
    capsule(b, sh, hc, 115)
    disc(b, hc, 145)
    eye(e, (hc[0] + 95, hc[1] - 15), 0.0, 24, 66)
    S = (sh[0] + 10, sh[1] + 80)
    limb(b, [S, (S[0] + 30, S[1] + 190), (S[0] + 40, S[1] + 380)], [96, 86])
    return sh


def seated(u):
    """Sandalyenin kenarında oturur, bir bacak geride; kalça öne kayar."""
    body, eyes, b, e = new_masks()
    cx = W / 2 - 130
    hip = (cx + 40 * u, 1200)
    capsule(b, hip, (cx + 330, 1240), 150)          # ön uyluk
    capsule(b, (cx + 330, 1240), (cx + 330, FLOOR - 40), 120)  # ön kaval
    capsule(b, (cx + 330, FLOOR - 40), (cx + 450, FLOOR - 30), 65)
    kb = (cx - 270 - 20 * u, 1480)                   # arka diz yere yakın
    capsule(b, hip, kb, 145)
    capsule(b, kb, (cx - 120, FLOOR - 50), 115)
    capsule(b, (cx - 120, FLOOR - 50), (cx - 10, FLOOR - 40), 65)
    upper(b, e, hip, lean=10 * u)
    return body, eyes, hip


def lunge(u):
    """Ayakta öne adım: ön diz bükülür, kalça öne ve aşağı iner."""
    body, eyes, b, e = new_masks()
    cx = W / 2 - 200
    hip = (cx + 70 * u, 1260 + 110 * u)
    fk = (cx + 300, 1480 + 20 * u)
    fa = (cx + 320, FLOOR - 40)
    capsule(b, hip, fk, 150)
    capsule(b, fk, fa, 120)
    capsule(b, fa, (fa[0] + 120, fa[1] + 10), 65)
    ba = (cx - 360 - 30 * u, FLOOR - 40)             # arka bacak düz
    capsule(b, hip, ba, 140)
    capsule(b, ba, (ba[0] + 110, ba[1] + 8), 65)
    upper(b, e, hip)
    return body, eyes, hip


def bridge(u):
    """Sırt üstü yatar; kalça yukarı kalkar."""
    body, eyes, b, e = new_masks()
    cx = W / 2 + 10
    fl = 1330
    sh = (cx - 240, fl - 20)
    hip = (cx - 30, fl - 40 - 230 * u)
    capsule(b, sh, hip, 235)
    disc(b, (hip[0] - 10, hip[1] + 10), 115)
    hc = (sh[0] - 170, fl - 25)
    capsule(b, sh, hc, 115)
    disc(b, hc, 140)
    eye(e, (hc[0] - 10, hc[1] - 85), 0.0, 24, 66)
    kn = (cx + 230, fl - 300)
    capsule(b, hip, kn, 150)
    capsule(b, kn, (cx + 280, fl + 20), 120)
    capsule(b, (cx + 280, fl + 20), (cx + 390, fl + 20), 65)
    limb(b, [(sh[0] + 30, fl), (sh[0] + 280, fl + 25), (sh[0] + 500, fl + 25)], [90, 82])
    return body, eyes, hip


def hold_wave(lt, period):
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
    pt = None
    if kind == "seated":
        u = hold_wave(lt, dur / 2)
        body, eyes, pt = seated(u)
    elif kind == "lunge":
        u = hold_wave(lt, dur / 2)
        body, eyes, pt = lunge(u)
    elif kind == "bridge":
        u = hold_wave(lt, 2.2)
        body, eyes, pt = bridge(u)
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
        text_c(d, 190, "KALÇANIN ÖNÜ", F_HUGE, WHITE, a1, (1 - a1) * 40)
        text_c(d, 320, "Mİ GERİLDİ?", F_HUGE, TEAL, a1, (1 - a1) * 40)
        d.rounded_rectangle([130, 1400, W - 130, 1565], radius=40, fill=(8, 12, 25, int(215 * a2)))
        text_c(d, 1422, "Uzun süre oturanlar için", F_SM, WHITE, a2)
        text_c(d, 1490, "30 saniyede 3 egzersiz", F_MED, AMBER, a2)
    elif kind == "seated":
        phase = int(lt // (dur / 2)) % 2
        header(d, 1, "Oturarak kalça germe", "Dik dur, kalçayı hafifçe öne kaydır" if phase == 0 else "Şimdi diğer taraf", lt)
        counter(d, "15 sn tut  •  her iki taraf", lt, dur)
        d.rounded_rectangle([pt[0] - 140, 1328, pt[0] + 420, 1362], radius=14, fill=(71, 85, 105, 255))
        ms.arrow(d, (pt[0] - 330, pt[1] - 20), (pt[0] - 220, pt[1] - 20))
    elif kind == "lunge":
        phase = int(lt // (dur / 2)) % 2
        header(d, 2, "Öne adım germe", "Kalçanı yavaşça öne doğru it" if phase == 0 else "Şimdi diğer taraf", lt)
        counter(d, "15 sn tut  •  her iki taraf", lt, dur)
        ms.arrow(d, (pt[0] - 330, pt[1] - 20), (pt[0] - 220, pt[1] - 20))
    elif kind == "bridge":
        header(d, 3, "Köprü", "Kalçanı yavaşça kaldır, indir", lt)
        counter(d, "5 sn tut  •  10 tekrar", lt, dur)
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
