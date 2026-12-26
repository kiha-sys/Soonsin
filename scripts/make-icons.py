#!/usr/bin/env python3
"""한산도 슬롯 수군 앱 아이콘 빌더.

원본 그림(icon-src.png, 1024x1024)에서 PWA 아이콘과 Android 리소스를 만든다.
  python3 scripts/make-icons.py <원본.png> <출력 루트>
출력: icons/*.png, android-icons/mipmap-*/*.png, android-icons/drawable*/splash.png
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFilter

BG = (16, 23, 42)          # 원본 가장자리 색(짙은 쪽빛 바다)과 맞춘 배경색 #10172a
BG_HEX = "#10172A"


def circle_mask(size, scale=0.985):
    m = Image.new("L", (size * 4, size * 4), 0)
    d = ImageDraw.Draw(m)
    pad = int(size * 4 * (1 - scale) / 2)
    d.ellipse((pad, pad, size * 4 - pad, size * 4 - pad), fill=255)
    return m.resize((size, size), Image.LANCZOS)


def rounded_mask(size, radius_ratio=0.22):
    m = Image.new("L", (size * 4, size * 4), 0)
    d = ImageDraw.Draw(m)
    r = int(size * 4 * radius_ratio)
    d.rounded_rectangle((0, 0, size * 4 - 1, size * 4 - 1), radius=r, fill=255)
    return m.resize((size, size), Image.LANCZOS)


def square(src, size):
    return src.resize((size, size), Image.LANCZOS).convert("RGB")


def _feathered(src, art, blur_ratio=0.03):
    """축소한 그림의 네 모서리를 부드럽게 불러(blur) 배경과 이어 붙일 수 있게 한다."""
    small = src.resize((art, art), Image.LANCZOS).convert("RGBA")
    r = max(2.0, art * blur_ratio)
    band = max(2, int(art * 0.02))
    mask = Image.new("L", (art, art), 255)
    d = ImageDraw.Draw(mask)
    d.rectangle((0, 0, art - 1, art - 1), outline=0, width=band)
    mask = mask.filter(ImageFilter.GaussianBlur(r))
    small.putalpha(mask)
    return small


def maskable(src, size=512, art_ratio=0.80):
    """마스커블: 가운데 80% 원 안에 내용이 들어오도록 축소해 배경색 위에 얹는다."""
    canvas = Image.new("RGB", (size, size), BG)
    art = int(size * art_ratio)
    small = _feathered(src, art)
    canvas.paste(small, ((size - art) // 2, (size - art) // 2), small)
    return canvas


def adaptive_foreground(src, size):
    """어댑티브 아이콘 전경: 108dp 레이어 전체를 배경색으로 채우고 가운데 72%에 그림.
    런처가 가운데 72dp(66.7%)를 잘라 보여주므로 그림이 마스크 안에 들어온다."""
    canvas = Image.new("RGBA", (size, size), BG + (255,))
    art = int(size * 0.72)
    small = _feathered(src, art, blur_ratio=0.025)
    off = (size - art) // 2
    canvas.alpha_composite(small, (off, off))
    return canvas


def round_icon(src, size):
    art = src.resize((size, size), Image.LANCZOS).convert("RGBA")
    art.putalpha(circle_mask(size))
    return art


def splash(src, w, h, icon_ratio=0.22):
    canvas = Image.new("RGB", (w, h), BG)
    d = int(min(w, h) * icon_ratio)
    art = src.resize((d, d), Image.LANCZOS).convert("RGBA")
    art.putalpha(circle_mask(d))
    canvas.paste(art, ((w - d) // 2, (h - d) // 2), art)
    return canvas


def main():
    src_path = sys.argv[1]
    out = sys.argv[2]
    src = Image.open(src_path).convert("RGB")
    if src.size != (1024, 1024):
        side = min(src.size)
        l = (src.width - side) // 2
        t = (src.height - side) // 2
        src = src.crop((l, t, l + side, t + side)).resize((1024, 1024), Image.LANCZOS)

    icons = os.path.join(out, "icons")
    os.makedirs(icons, exist_ok=True)
    square(src, 512).save(os.path.join(icons, "icon-512.png"), optimize=True)
    square(src, 192).save(os.path.join(icons, "icon-192.png"), optimize=True)
    square(src, 180).save(os.path.join(icons, "apple-touch-icon-180.png"), optimize=True)
    square(src, 32).save(os.path.join(icons, "favicon-32.png"), optimize=True)
    maskable(src, 512).save(os.path.join(icons, "maskable-512.png"), optimize=True)
    rounded = src.resize((512, 512), Image.LANCZOS).convert("RGBA")
    rounded.putalpha(rounded_mask(512))
    rounded.save(os.path.join(icons, "maskable-rounded-512.png"), optimize=True)

    aroot = os.path.join(out, "android-icons")
    dens = {"mdpi": 1.0, "hdpi": 1.5, "xhdpi": 2.0, "xxhdpi": 3.0, "xxxhdpi": 4.0}
    for name, k in dens.items():
        dd = os.path.join(aroot, "mipmap-" + name)
        os.makedirs(dd, exist_ok=True)
        s = int(48 * k)
        square(src, s).convert("RGBA").save(os.path.join(dd, "ic_launcher.png"))
        round_icon(src, s).save(os.path.join(dd, "ic_launcher_round.png"))
        adaptive_foreground(src, int(108 * k)).save(os.path.join(dd, "ic_launcher_foreground.png"))

    splashes = {
        "drawable/splash.png": (480, 320),
        "drawable-port-mdpi/splash.png": (320, 480),
        "drawable-port-hdpi/splash.png": (480, 800),
        "drawable-port-xhdpi/splash.png": (720, 1280),
        "drawable-port-xxhdpi/splash.png": (960, 1600),
        "drawable-port-xxxhdpi/splash.png": (1280, 1920),
        "drawable-land-mdpi/splash.png": (480, 320),
        "drawable-land-hdpi/splash.png": (800, 480),
        "drawable-land-xhdpi/splash.png": (1280, 720),
        "drawable-land-xxhdpi/splash.png": (1600, 960),
        "drawable-land-xxxhdpi/splash.png": (1920, 1280),
    }
    for rel, (w, h) in splashes.items():
        p = os.path.join(aroot, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        splash(src, w, h, icon_ratio=0.30 if h >= w else 0.24).save(p)

    print("icons written to", out, "bg", BG_HEX)


if __name__ == "__main__":
    main()
