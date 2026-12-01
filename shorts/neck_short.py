"""Örnek YouTube Shorts: Masa başı çalışanlar için 3 boyun egzersizi.

Çalıştırma: python3 shorts/neck_short.py  ->  shorts/out/boyun_egzersizleri.mp4
"""
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
SS = 2  # supersampling for smooth lines
OUT = Path(__file__).parent / "out" / "boyun_egzersizleri.mp4"

BG = (15, 23, 42)
CARD = (30, 41, 59)
TEAL = (45, 212, 191)
AMBER = (245, 158, 11)
WHITE = (241, 245, 249)
MUTED = (148, 163, 184)
BODY = (226, 232, 240)

FONT_DIR = "/usr/share/fonts/opentype/inter/"


def font(size, weight="Bold"):
    return ImageFont.truetype(f"{FONT_DIR}Inter-{weight}.otf", size * SS)


F_HUGE = font(96, "ExtraBold")
F_BIG = font(72, "ExtraBold")
F_MED = font(48, "Bold")
F_SM = font(38, "SemiBold")
F_XS = font(36, "Medium")

# (start, end, kind)
SCENES = [
    (0.0, 3.5, "hook"),
    (3.5, 10.5, "chin"),
    (10.5, 17.5, "tilt"),
    (17.5, 24.5, "roll"),
    (24.5, 29.0, "outro"),
]
DURATION = SCENES[-1][1]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def S(v):
    return int(v * SS)


def text_c(d, y, txt, f, fill, alpha=1.0, dy=0):
    """Centered text with fade/slide-in (alpha blends toward BG)."""
    col = tuple(int(BG[i] + (fill[i] - BG[i]) * alpha) for i in range(3))
    w = d.textlength(txt, font=f)
    d.text(((W * SS - w) / 2, S(y + dy)), txt, font=f, fill=col)


def line(d, a, b, w=14, fill=BODY):
    d.line([S(a[0]), S(a[1]), S(b[0]), S(b[1])], fill=fill, width=S(w))
    for p in (a, b):
        r = w / 2
        d.ellipse([S(p[0] - r), S(p[1] - r), S(p[0] + r), S(p[1] + r)], fill=fill)


def circle(d, c, r, fill=None, outline=BODY, w=14):
    d.ellipse([S(c[0] - r), S(c[1] - r), S(c[0] + r), S(c[1] + r)],
              fill=fill, outline=outline, width=S(w))


def arrow(d, a, b, fill=AMBER, w=10):
    line(d, a, b, w, fill)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    L = 30
    for s in (-1, 1):
        p = (b[0] - L * math.cos(ang + s * 0.5), b[1] - L * math.sin(ang + s * 0.5))
        line(d, b, p, w, fill)


def arc_arrow(d, c, r, a0, a1, fill=AMBER, w=10):
    pts = [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / 30)),
            c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / 30))) for i in range(31)]
    for p, q in zip(pts, pts[1:]):
        line(d, p, q, w, fill)
    arrow(d, pts[-4], pts[-1], fill, w)


def progress(d, t):
    d.rectangle([S(60), S(70), S(W - 60), S(80)], fill=CARD)
    d.rectangle([S(60), S(70), S(60 + (W - 120) * t / DURATION), S(80)], fill=TEAL)


def header(d, num, title, sub, lt):
    a = ease(lt / 0.4)
    d.rounded_rectangle([S(W / 2 - 60), S(190), S(W / 2 + 60), S(310)], radius=S(30), fill=TEAL)
    text_c(d, 205, str(num), F_BIG, BG)
    text_c(d, 350, title, F_BIG, WHITE, a, (1 - a) * 30)
    text_c(d, 450, sub, F_SM, AMBER, a, (1 - a) * 30)


def osc(lt, period):
    """0 -> 1 -> 0 smooth hold-friendly oscillation."""
    return ease(0.5 - 0.5 * math.cos(2 * math.pi * lt / period) * 1.3 + 0.0)


def chair_person_side(d, cx, cy, tuck):
    # chair
    line(d, (cx - 40, cy + 230), (cx + 170, cy + 230), 12, MUTED)
    line(d, (cx - 40, cy + 230), (cx - 40, cy - 20), 12, MUTED)
    line(d, (cx - 20, cy + 230), (cx - 20, cy + 420), 12, MUTED)
    line(d, (cx + 150, cy + 230), (cx + 150, cy + 420), 12, MUTED)
    # body
    hip = (cx, cy + 210)
    neck = (cx + 10, cy - 60)
    line(d, hip, neck)
    line(d, hip, (cx + 190, cy + 210))           # thigh
    line(d, (cx + 190, cy + 210), (cx + 190, cy + 420))  # shin
    line(d, (cx + 190, cy + 420), (cx + 240, cy + 420))  # foot
    line(d, (cx + 10, cy - 20), (cx + 90, cy + 110))     # upper arm
    line(d, (cx + 90, cy + 110), (cx + 200, cy + 90))    # forearm
    # head: forward posture -> tucked
    hc = (neck[0] + 70 - 70 * tuck, neck[1] - 85 + 5 * tuck)
    line(d, neck, (hc[0] - 10, hc[1] + 50))
    circle(d, hc, 62, fill=BG)
    # nose / face direction
    line(d, (hc[0] + 58, hc[1] - 5), (hc[0] + 78, hc[1] + 10), 10)
    # eye
    circle(d, (hc[0] + 30, hc[1] - 12), 6, fill=BODY, w=2)
    arrow(d, (hc[0] + 150, hc[1]), (hc[0] + 100 - 30 * tuck, hc[1]))


def person_front(d, cx, cy, tilt=0.0, shoulder_dy=0.0):
    sh_y = cy + shoulder_dy
    ls, rs = (cx - 130, sh_y), (cx + 130, sh_y)
    neck = (cx, sh_y - 15)
    line(d, ls, rs)
    line(d, (cx, sh_y), (cx, cy + 330))
    line(d, ls, (cx - 160, cy + 200 + shoulder_dy * 0.5))
    line(d, (cx - 160, cy + 200 + shoulder_dy * 0.5), (cx - 150, cy + 360))
    line(d, rs, (cx + 160, cy + 200 + shoulder_dy * 0.5))
    line(d, (cx + 160, cy + 200 + shoulder_dy * 0.5), (cx + 150, cy + 360))
    line(d, (cx, cy + 330), (cx - 70, cy + 520))
    line(d, (cx, cy + 330), (cx + 70, cy + 520))
    ang = math.radians(tilt)
    nx, ny = math.sin(ang), -math.cos(ang)
    head_base = (neck[0] + nx * 40, neck[1] + ny * 40)
    hc = (neck[0] + nx * 110, neck[1] + ny * 110)
    line(d, neck, head_base)
    circle(d, hc, 65, fill=BG)
    # eyes rotate with head
    for s in (-1, 1):
        ex = hc[0] + s * 22 * math.cos(ang) - 10 * nx
        ey = hc[1] + s * 22 * math.sin(ang) - 10 * ny
        circle(d, (ex, ey), 6, fill=BODY, w=2)
    return hc


def counter(d, label, lt, total):
    a = ease((lt - 0.6) / 0.4)
    d.rounded_rectangle([S(200), S(1380), S(W - 200), S(1500)], radius=S(60),
                        fill=tuple(int(BG[i] + (CARD[i] - BG[i]) * a) for i in range(3)))
    text_c(d, 1408, label, F_MED, WHITE, a)
    # mini timer bar
    p = min(1, max(0, (lt - 0.6) / (total - 1.0)))
    d.rounded_rectangle([S(260), S(1525), S(W - 260), S(1545)], radius=S(10), fill=CARD)
    d.rounded_rectangle([S(260), S(1525), S(260 + (W - 520) * p), S(1545)], radius=S(10), fill=AMBER)


def frame(t):
    img = Image.new("RGB", (W * SS, H * SS), BG)
    d = ImageDraw.Draw(img)
    progress(d, t)
    for st, en, kind in SCENES:
        if st <= t < en:
            lt, dur = t - st, en - st
            break
    else:
        st, en, kind = SCENES[-1]
        lt, dur = t - st, en - st

    if kind == "hook":
        a1, a2, a3 = ease(lt / 0.4), ease((lt - 0.7) / 0.4), ease((lt - 1.5) / 0.4)
        text_c(d, 560, "Boynun mu", F_HUGE, WHITE, a1, (1 - a1) * 40)
        text_c(d, 680, "ağrıyor?", F_HUGE, TEAL, a1, (1 - a1) * 40)
        text_c(d, 900, "Masa başında çalışanlar için", F_SM, MUTED, a2)
        text_c(d, 960, "30 saniyede 3 egzersiz", F_MED, AMBER, a2)
        # small slouching figure
        if a3 > 0:
            person_front(d, W / 2, 1250 + (1 - a3) * 40, tilt=0, shoulder_dy=0)
    elif kind == "chin":
        header(d, 1, "Çene içe çekme", "Başını geriye kaydır, yere değil", lt)
        tuck = ease(0.5 - 0.5 * math.cos(2 * math.pi * lt / 2.3) * 1.25)
        chair_person_side(d, W / 2 - 120, 860, tuck)
        counter(d, "5 sn tut  •  10 tekrar", lt, dur)
    elif kind == "tilt":
        header(d, 2, "Boyun yan germe", "Kulağını omzuna yaklaştır", lt)
        tilt = 34 * math.sin(2 * math.pi * lt / 4.4)
        hc = person_front(d, W / 2, 840, tilt=tilt)
        side = 1 if tilt >= 0 else -1
        arc_arrow(d, (W / 2, 825), 230, -90 - side * 5, -90 + side * 35)
        counter(d, "20 sn tut  •  her iki taraf", lt, dur)
    elif kind == "roll":
        header(d, 3, "Omuz çevirme", "Yukarı, geriye ve aşağı", lt)
        dy = -35 * (0.5 - 0.5 * math.cos(2 * math.pi * lt / 1.6))
        person_front(d, W / 2, 840, shoulder_dy=dy)
        for s in (-1, 1):
            arc_arrow(d, (W / 2 + s * 210, 810), 55, 90 + s * 90 - 60 * s, 90 + s * 90 + 200 * s)
        counter(d, "10 tekrar  •  geriye doğru", lt, dur)
    else:  # outro
        a1, a2, a3 = ease(lt / 0.4), ease((lt - 0.6) / 0.4), ease((lt - 1.4) / 0.4)
        text_c(d, 560, "Günde 2 kez", F_HUGE, WHITE, a1, (1 - a1) * 40)
        text_c(d, 680, "tekrarla", F_HUGE, TEAL, a1, (1 - a1) * 40)
        text_c(d, 900, "Kaydet, mesaiye ara verince yap", F_SM, AMBER, a2)
        text_c(d, 1150, "Ağrın geçmiyor ya da artıyorsa", F_XS, MUTED, a3)
        text_c(d, 1200, "bir fizyoterapiste danış.", F_XS, MUTED, a3)
    return img.resize((W, H), Image.LANCZOS)


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart",
           str(OUT)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(DURATION * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close()
    p.wait()
    print(OUT)


if __name__ == "__main__":
    main()
