"""Telifsiz, sakin arka plan müziği üretir ve videonun sesine karıştırır.

Çalıştırma: python3 shorts/make_music.py [video.mp4 [cikti.mp4]]
  -> shorts/audio/bg_music.wav
  -> shorts/out/boyun_manken_muzikli.mp4  (görüntü yeniden render edilmez)
Örnek: python3 shorts/make_music.py shorts/out/bel_manken.mp4 shorts/out/bel_manken_muzikli.mp4
"""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
DUR = 33.0
ROOT = Path(__file__).parent
MUSIC = ROOT / "audio" / "bg_music.wav"
VIDEO = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "out" / "boyun_manken.mp4"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "out" / "boyun_manken_muzikli.mp4"

# Am7 - Fmaj7 - Cmaj7 - G6, each chord 4 s
CHORDS = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 55, 59, 64], [55, 59, 62, 64]]
BAR = 4.0


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def pad(freq, n):
    t = np.arange(n) / SR
    w = sum(np.sin(2 * np.pi * freq * k * (1 + d) * t) / k ** 1.6
            for k in (1, 2, 3) for d in (-0.002, 0.002))
    env = np.minimum(1, t / 0.8) * np.minimum(1, (n / SR - t) / 0.8)
    return w * env


def pluck(freq, n):
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(4 * np.pi * freq * t)) * np.exp(-t * 3.5)


def main():
    total = int(DUR * SR)
    out = np.zeros(total)
    bar_n = int(BAR * SR)
    i = 0
    while i * bar_n < total:
        ch = CHORDS[i % 4]
        s = i * bar_n
        n = min(bar_n + int(0.8 * SR), total - s)
        for m in ch:
            out[s:s + n] += 0.18 * pad(hz(m), n)
        out[s:s + n] += 0.25 * pad(hz(ch[0] - 12), n)
        # gentle arpeggio, eighth notes at 60 bpm
        for j in range(8):
            ps = s + int(j * 0.5 * SR)
            if ps >= total:
                break
            pn = min(int(1.5 * SR), total - ps)
            out[ps:ps + pn] += 0.10 * pluck(hz(ch[[0, 2, 1, 3, 2, 1, 3, 2][j]] + 12), pn)
        i += 1
    # simple echo for space
    for delay, g in ((0.33, 0.35), (0.66, 0.18)):
        d = int(delay * SR)
        out[d:] += g * out[:-d]
    t = np.arange(total) / SR
    out *= np.minimum(1, t / 1.5) * np.minimum(1, (DUR - t) / 2.5)
    out /= np.abs(out).max()
    out *= 0.8
    MUSIC.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(MUSIC), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())

    # music quiet under the voice, ducked further while the voice speaks
    fc = ("[1:a]volume=0.16[m];"
          "[0:a]asplit=2[v][sc];"
          "[m][sc]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=400[md];"
          "[v][md]amix=inputs=2:duration=first:normalize=0[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(VIDEO), "-i", str(MUSIC),
                    "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
                    str(OUT)], check=True)
    print(OUT)


if __name__ == "__main__":
    main()
