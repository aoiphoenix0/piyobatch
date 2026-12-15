"""Background image generation and font discovery (Pillow).

When the user provides no stock footage, PiyoBatch renders an animated
gradient background with decorative shapes and a scene keyword. Combined
with FFmpeg zoom/pan motion and animated subtitles this avoids the flat
"static slideshow" look. User assets (image/video per scene) always take
precedence when supplied.
"""
from __future__ import annotations

import hashlib
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .templates import Template

_FONT_CANDIDATES = [
    # Windows
    "C:/Windows/Fonts/YuGothB.ttc", "C:/Windows/Fonts/meiryob.ttc",
    "C:/Windows/Fonts/msgothic.ttc", "C:/Windows/Fonts/arialbd.ttf",
    # macOS
    "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    # Linux
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def find_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in _FONT_CANDIDATES:
        if Path(candidate).exists():
            try:
                return ImageFont.truetype(candidate, size)
            except OSError:
                continue
    # Search any Noto/DejaVu font on the system as a last resort.
    for root in ("/usr/share/fonts",):
        for path in Path(root).rglob("*.ttf"):
            if "Sans" in path.name and "Bold" in path.name:
                try:
                    return ImageFont.truetype(str(path), size)
                except OSError:
                    continue
    return ImageFont.load_default()


def _hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def make_background(
    width: int,
    height: int,
    template: Template,
    seed_text: str = "",
    keyword: str = "",
) -> Image.Image:
    """Vertical gradient + translucent shapes + optional keyword text."""
    top = _hex_to_rgb(template.bg_top)
    bottom = _hex_to_rgb(template.bg_bottom)
    accent = _hex_to_rgb(template.accent)

    img = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(img, "RGBA")
    for y in range(height):
        ratio = y / max(1, height - 1)
        color = tuple(int(top[i] + (bottom[i] - top[i]) * ratio) for i in range(3))
        draw.line([(0, y), (width, y)], fill=color)

    seed = int(hashlib.md5(seed_text.encode("utf-8")).hexdigest()[:8], 16)
    rng = random.Random(seed)
    if template.shapes != "none":
        for _ in range(14):
            x, y = rng.uniform(-0.1, 1.0) * width, rng.uniform(-0.1, 1.0) * height
            r = rng.uniform(0.04, 0.16) * min(width, height)
            alpha = rng.randint(28, 70)
            fill = accent + (alpha,)
            if template.shapes == "triangles":
                draw.polygon([(x, y - r), (x - r, y + r), (x + r, y + r)], fill=fill)
            else:
                draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    if keyword:
        font_size = max(24, int(min(width, height) * 0.07))
        font = find_font(font_size)
        text = keyword[:24]
        bbox = draw.textbbox((0, 0), text, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        x, y = (width - tw) / 2, height * 0.30
        pad = font_size // 2
        draw.rounded_rectangle(
            [x - pad, y - pad, x + tw + pad, y + th + pad],
            radius=pad, fill=(0, 0, 0, 90),
        )
        draw.text((x, y), text, font=font, fill=_hex_to_rgb(template.text_color))
    return img


def save_background(
    out_path: Path, width: int, height: int, template: Template,
    seed_text: str = "", keyword: str = "",
) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    make_background(width, height, template, seed_text, keyword).save(out_path)
    return out_path
