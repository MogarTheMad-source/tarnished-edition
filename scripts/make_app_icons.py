"""Draw the Tarnished Edition home-screen icon at the sizes the app needs.

Run: python3 scripts/make_app_icons.py [output-directory]

The icon is a gold rune ring on near-black, matching the page's palette. It is
drawn instead of stored as a binary so the repository stays text-only; the
publish workflow runs this into public/icons before deploying.
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

SIZE = 1024
BG = (10, 9, 8)
GOLD_DARK = (138, 106, 47)
GOLD = (201, 169, 95)
GOLD_LIGHT = (246, 227, 171)


def ring(draw, radius, width, color, alpha=255):
    box = (SIZE / 2 - radius, SIZE / 2 - radius, SIZE / 2 + radius, SIZE / 2 + radius)
    draw.ellipse(box, outline=color + (alpha,), width=width)


def diamond(draw, cx, cy, r, color):
    draw.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=color)


def draw_icon():
    img = Image.new("RGBA", (SIZE, SIZE), BG + (255,))
    glow = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)

    # Warm halo behind the ring, built from soft expanding rings.
    for r in range(300, 520, 6):
        t = (r - 300) / 220
        a = int(34 * (1 - t) ** 2)
        if a:
            gd.ellipse(
                (SIZE / 2 - r, SIZE / 2 - r, SIZE / 2 + r, SIZE / 2 + r),
                outline=(214, 168, 82, a),
                width=10,
            )
    glow = glow.filter(ImageFilter.GaussianBlur(26))
    img.alpha_composite(glow)

    layer = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # Ring body: dark outer edge, warm gold middle, bright inner bevel.
    ring(d, 300, 68, GOLD_DARK)
    ring(d, 300, 54, (218, 181, 104))
    ring(d, 283, 12, GOLD_LIGHT, 225)
    ring(d, 310, 4, GOLD_LIGHT, 120)
    # Inner guide circle with four teeth pointing at the middle.
    ring(d, 240, 7, GOLD, 215)
    for k in range(4):
        ang = math.radians(45 + k * 90)
        cx = SIZE / 2 + math.cos(ang) * 240
        cy = SIZE / 2 + math.sin(ang) * 240
        diamond(d, cx, cy, 18, GOLD_LIGHT)

    # Four studs on the ring, at the compass points.
    for ang_deg in (0, 90, 180, 270):
        ang = math.radians(ang_deg)
        cx = SIZE / 2 + math.cos(ang) * 300
        cy = SIZE / 2 + math.sin(ang) * 300
        diamond(d, cx, cy, 34, GOLD_LIGHT)
        diamond(d, cx, cy, 15, (126, 92, 38))

    img.alpha_composite(layer)

    # A faint inner shadow keeps the middle from looking flat.
    shade = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.ellipse((SIZE / 2 - 215, SIZE / 2 - 215, SIZE / 2 + 215, SIZE / 2 + 215), fill=(0, 0, 0, 34))
    shade = shade.filter(ImageFilter.GaussianBlur(34))
    img.alpha_composite(shade)

    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "public/icons"
    os.makedirs(out, exist_ok=True)
    icon = draw_icon()

    def save(px, name):
        icon.resize((px, px), Image.LANCZOS).convert("RGB").save(
            os.path.join(out, name), optimize=True
        )

    save(512, "icon-512.png")
    save(192, "icon-192.png")
    save(180, "apple-touch-icon.png")
    save(512, "maskable-512.png")
    print("wrote app icons to", out)


if __name__ == "__main__":
    main()
