#!/usr/bin/env python3
"""Generate 9 period placeholders for each season."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "cinnamon-seasonal-wallpaper@polaris" / "5.4" / "res" / "images" / "seasons"

PALETTES = {
    "spring": [
        ("#14261c", "#3d5a40"),
        ("#2e4632", "#8bc34a"),
        ("#4caf50", "#fff59d"),
        ("#81c784", "#fffde7"),
        ("#aed581", "#fff8e1"),
        ("#c5e1a5", "#ffe082"),
        ("#9ccc65", "#ffcc80"),
        ("#558b2f", "#ef9a9a"),
        ("#1b5e20", "#263238"),
    ],
    "summer": [
        ("#0d1b2a", "#1b4f72"),
        ("#154360", "#f4d03f"),
        ("#1a5276", "#f7dc6f"),
        ("#2874a6", "#f9e79f"),
        ("#3498db", "#fdebd0"),
        ("#5dade2", "#f5b041"),
        ("#2e86c1", "#e67e22"),
        ("#1a5276", "#c0392b"),
        ("#0b2545", "#1c2833"),
    ],
    "autumn": [
        ("#2c1608", "#6e2c00"),
        ("#6e2c00", "#d35400"),
        ("#a04000", "#f5b041"),
        ("#d35400", "#f9e79f"),
        ("#e67e22", "#fdebd0"),
        ("#ca6f1e", "#edbb99"),
        ("#a04000", "#922b21"),
        ("#6e2c00", "#512e5f"),
        ("#1c0b02", "#1c2833"),
    ],
    "winter": [
        ("#0b1c2c", "#1a237e"),
        ("#1a237e", "#90caf9"),
        ("#283593", "#e3f2fd"),
        ("#3949ab", "#ffffff"),
        ("#5c6bc0", "#eceff1"),
        ("#3f51b5", "#b0bec5"),
        ("#303f9f", "#90a4ae"),
        ("#1a237e", "#455a64"),
        ("#0d1117", "#263238"),
    ],
}

LABELS = {
    "spring": "Spring",
    "summer": "Summer",
    "autumn": "Autumn",
    "winter": "Winter",
}

PERIODS = [
    "Night", "Dawn", "Sunrise", "Morning", "Noon",
    "Afternoon", "Evening", "Sunset", "Dusk",
]


def hex_to_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def make_image(top, bottom, title, subtitle, width=1280, height=720):
    top_rgb = hex_to_rgb(top)
    bottom_rgb = hex_to_rgb(bottom)
    gradient = Image.linear_gradient("L").resize((1, height)).convert("RGB")
    pixels = []
    for y in range(height):
        ratio = y / (height - 1)
        pixels.append(tuple(int(top_rgb[i] + (bottom_rgb[i] - top_rgb[i]) * ratio) for i in range(3)))
    gradient.putdata(pixels)
    image = gradient.resize((width, height))
    draw = ImageDraw.Draw(image)
    sun_y = int(height * 0.28)
    sun_r = 70
    draw.ellipse((width // 2 - sun_r, sun_y - sun_r, width // 2 + sun_r, sun_y + sun_r), fill=(255, 236, 179))
    draw.rectangle((0, int(height * 0.72), width, height), fill=tuple(max(0, c - 40) for c in bottom_rgb))
    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64)
        font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 36)
    except Exception:
        font_title = ImageFont.load_default()
        font_sub = font_title
    draw.text((48, 48), title, fill="white", font=font_title)
    draw.text((48, 130), subtitle, fill="white", font=font_sub)
    return image


def main():
    for season, colors in PALETTES.items():
        folder = OUT / season
        folder.mkdir(parents=True, exist_ok=True)
        for index, (top, bottom) in enumerate(colors, start=1):
            subtitle = "Period %d · %s" % (index, PERIODS[index - 1])
            image = make_image(top, bottom, LABELS[season], subtitle)
            image.save(folder / ("%d.jpg" % index), "JPEG", quality=82, optimize=True)
        print("wrote", folder)


if __name__ == "__main__":
    main()
