"""Profil fotoğrafı: karakterin kafası (1080x1080 PNG).

Çalıştırma: python3 shorts/make_avatar.py
  -> shorts/out/posturlab_profil.png         (koyu arka planlı, profil için)
  -> shorts/out/posturlab_kafa_seffaf.png    (şeffaf arka plan)
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 1080
SS = 2
OUT = Path(__file__).parent / "out"
BODY = np.array([28, 33, 52], np.float32)
WARM = np.array([255, 150, 60], np.float32)
COOL = np.array([80, 130, 255], np.float32)
TEAL = np.array([45, 212, 191], np.float32)
EYE = np.array([225, 255, 250], np.float32)

HC = (540, 545)   # head centre
R = 375           # head radius (stays inside the circular crop)


def mask(draw_fn):
    m = Image.new("L", (S * SS, S * SS))
    draw_fn(ImageDraw.Draw(m))
    return np.asarray(m.resize((S, S), Image.LANCZOS), np.float32) / 255


def blur(a, r, down=1):
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    if down > 1:
        im = im.resize((S // down, S // down), Image.BILINEAR)
    im = im.filter(ImageFilter.GaussianBlur(r))
    if down > 1:
        im = im.resize((S, S), Image.BILINEAR)
    return np.asarray(im, np.float32) / 255


def main():
    k = SS
    head = mask(lambda d: d.ellipse([(HC[0] - R) * k, (HC[1] - R * 1.05) * k,
                                     (HC[0] + R) * k, (HC[1] + R * 1.05) * k], fill=255))

    def eyes_fn(d):
        for dx in (-130, 130):
            x, y0, y1, w = HC[0] + dx, HC[1] - 80, HC[1] + 90, 62
            d.rounded_rectangle([(x - w / 2) * k, y0 * k, (x + w / 2) * k, y1 * k],
                                radius=w / 2 * k, fill=255)
    eyes = mask(eyes_fn)

    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    # background: dark navy with soft warm light top-left and teal glow behind head
    bg = np.array([10, 14, 30], np.float32) * np.ones((S, S, 1))
    warm_l = np.exp(-(((xx - 60) ** 2 + (yy - 40) ** 2) / (2 * 420.0 ** 2)))[..., None]
    halo = np.exp(-(((xx - HC[0]) ** 2 + (yy - HC[1]) ** 2) / (2 * 380.0 ** 2)))[..., None]
    bg = bg + warm_l * WARM * 0.35 + halo * TEAL * 0.12

    # body shading: brighter toward the lit (top-left) side
    inner = blur(head, 40, 4)
    light = 1 + 0.35 * np.clip(((HC[0] - xx) + (HC[1] - yy)) / (2 * R), -1, 1)
    col = BODY[None, None] * (0.55 + 0.75 * inner * inner)[..., None] * light[..., None]

    rim_w = blur(np.clip(head - np.roll(head, (22, 26), (0, 1)), 0, 1), 7)
    rim_c = blur(np.clip(head - np.roll(head, (8, -20), (0, 1)), 0, 1), 6)
    glow = blur(eyes, 22, 2)

    def shade(base, alpha_bg):
        out = base * (1 - head[..., None]) + col * head[..., None]
        out += (rim_w * head)[..., None] * WARM * 0.95 + (rim_c * head)[..., None] * COOL * 0.6
        out += glow[..., None] * TEAL * 1.5
        out = out * (1 - eyes[..., None]) + EYE * eyes[..., None]
        return np.clip(out, 0, 255).astype(np.uint8)

    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(shade(bg, 1)).save(OUT / "posturlab_profil.png")

    # transparent: alpha = head + eye glow spill
    rgb = shade(np.zeros((S, S, 3), np.float32), 0)
    alpha = np.clip(np.maximum(head, glow * 0.8), 0, 1)
    rgba = np.dstack([rgb, (alpha * 255).astype(np.uint8)])
    Image.fromarray(rgba, "RGBA").save(OUT / "posturlab_kafa_seffaf.png")
    print(OUT / "posturlab_profil.png")


if __name__ == "__main__":
    main()
