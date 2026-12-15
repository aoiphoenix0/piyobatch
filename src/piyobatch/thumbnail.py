"""Thumbnail generation with Pillow (1280x720 default, or match aspect)."""
from __future__ import annotations

import textwrap
from pathlib import Path

from PIL import ImageDraw

from .media import _hex_to_rgb, find_font, make_background
from .templates import Template


def make_thumbnail(
    title: str,
    out_path: Path,
    template: Template,
    width: int = 1280,
    height: int = 720,
) -> Path:
    img = make_background(width, height, template, seed_text=title)
    draw = ImageDraw.Draw(img, "RGBA")
    accent = _hex_to_rgb(template.accent)

    # Accent bar on the left edge.
    draw.rectangle([0, 0, int(width * 0.02), height], fill=accent + (255,))

    # Wrap title: CJK titles break by characters, Latin by words.
    if any("\u3040" <= c <= "\u30ff" or "\u4e00" <= c <= "\u9fff" for c in title):
        lines = [title[i:i + 9] for i in range(0, len(title), 9)][:4]
    else:
        lines = textwrap.wrap(title, width=16)[:4]

    font_size = int(min(width, height) * (0.16 if len(lines) <= 2 else 0.12))
    # Auto-fit: shrink until the longest line fits within 90% of the width.
    while font_size > 20:
        font = find_font(font_size)
        widest = max(draw.textbbox((0, 0), line, font=font)[2] for line in lines)
        if widest <= width * 0.90:
            break
        font_size = int(font_size * 0.9)
    font = find_font(font_size)
    line_h = int(font_size * 1.25)
    total_h = line_h * len(lines)
    y = (height - total_h) / 2
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        x = (width - tw) / 2
        # Outline for readability on any background.
        for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
            draw.text((x + dx, y + dy), line, font=font, fill=(0, 0, 0, 255))
        draw.text((x, y), line, font=font, fill=_hex_to_rgb(template.text_color))
        y += line_h

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return out_path
