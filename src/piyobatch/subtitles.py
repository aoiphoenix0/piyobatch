"""Subtitle generation: SRT (portable) and ASS (animated, burned-in).

Timings come from the actual TTS audio duration of each scene, so captions
stay in sync with narration. The ASS style uses a pop-in scale animation
(\\t + \\fscx/\\fscy) so captions feel alive instead of static.

Karaoke highlighting (``\\k`` tags) splits each scene into tokens —
characters for Japanese, words for English — and spreads the scene's
audio duration across them. The split is even by default; pass an
``aligner`` callable to :func:`karaoke_tokens` to plug in forced
alignment (e.g. WhisperX timestamps) later without changing callers.
"""
from __future__ import annotations

import re
from collections.abc import Callable

from .models import Script

# aligner(text, duration, language) -> [(token, seconds), ...]
Aligner = Callable[[str, float, str], list[tuple[str, float]]]


def scene_timings(script: Script, transition_duration: float = 0.0) -> list[tuple[float, float]]:
    """(start, end) per scene, accounting for xfade overlap between scenes."""
    timings = []
    cursor = 0.0
    for i, scene in enumerate(script.scenes):
        start = cursor
        end = start + scene.duration
        timings.append((start, end))
        cursor = end - (transition_duration if i < len(script.scenes) - 1 else 0.0)
    return timings


def _srt_time(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _ass_time(seconds: float) -> str:
    cs = int(round(seconds * 100))
    h, cs = divmod(cs, 360_000)
    m, cs = divmod(cs, 6_000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def wrap_text(text: str, max_chars: int) -> str:
    """Simple width-based wrapping that works for CJK and Latin text."""
    if len(text) <= max_chars:
        return text
    lines, current = [], ""
    for ch in text:
        current += ch
        if len(current) >= max_chars and ch in "、。,.!?！？ ":
            lines.append(current.strip())
            current = ""
    if current.strip():
        lines.append(current.strip())
    if len(lines) == 1 and len(text) > max_chars:  # no punctuation to break on
        mid = len(text) // 2
        lines = [text[:mid], text[mid:]]
    return "\n".join(lines)


def _escape_ass(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")


def tokenize(text: str, language: str = "ja") -> list[str]:
    """Karaoke tokens: characters for Japanese, words (with their
    trailing space) for English."""
    if language == "en":
        return re.findall(r"\S+\s*|\s+", text)
    return list(text)


def karaoke_tokens(
    text: str,
    duration: float,
    language: str = "ja",
    aligner: Aligner | None = None,
) -> list[tuple[str, float]]:
    """(token, seconds) pairs covering ``duration``.

    Default: even split weighted by token length (a long English word
    gets proportionally more time). A forced-alignment backend can be
    injected via ``aligner``; its output is used as-is.
    """
    if aligner is not None:
        return aligner(text, duration, language)
    tokens = tokenize(text, language)
    if not tokens:
        return []
    weights = [max(1, len(t.strip())) for t in tokens]
    total_weight = sum(weights)
    return [
        (token, duration * weight / total_weight)
        for token, weight in zip(tokens, weights)
    ]


def karaoke_text(
    text: str,
    duration: float,
    language: str = "ja",
    max_chars: int = 14,
    aligner: Aligner | None = None,
) -> str:
    """ASS dialogue text with ``\\k`` karaoke tags and ``\\N`` line breaks."""
    lines = wrap_text(text, max_chars).split("\n")
    # Split the scene duration across lines by character share, then
    # across tokens within each line. \k units are centiseconds.
    total_chars = sum(len(line) for line in lines) or 1
    rendered = []
    for line in lines:
        line_duration = duration * len(line) / total_chars
        parts = []
        for token, seconds in karaoke_tokens(line, line_duration, language, aligner):
            centiseconds = max(1, int(round(seconds * 100)))
            parts.append(f"{{\\k{centiseconds}}}{_escape_ass(token)}")
        rendered.append("".join(parts))
    return "\\N".join(rendered)


def build_srt(script: Script, transition_duration: float = 0.0, max_chars: int = 18) -> str:
    blocks = []
    for i, (scene, (start, end)) in enumerate(
        zip(script.scenes, scene_timings(script, transition_duration)), start=1
    ):
        blocks.append(
            f"{i}\n{_srt_time(start)} --> {_srt_time(end)}\n{wrap_text(scene.text, max_chars)}\n"
        )
    return "\n".join(blocks)


def build_ass(
    script: Script,
    width: int,
    height: int,
    transition_duration: float = 0.0,
    font_name: str = "Noto Sans CJK JP",
    font_size: int | None = None,
    primary_color: str = "&H00FFFFFF",
    outline_color: str = "&H00000000",
    max_chars: int = 14,
    karaoke: bool = True,
    highlight_color: str = "&H0000FFFF",  # yellow (ASS colors are ABGR)
    aligner: Aligner | None = None,
) -> str:
    if font_size is None:
        font_size = max(28, int(min(width, height) * 0.055))
    margin_v = int(height * 0.10)
    # Karaoke: PrimaryColour is the "already sung" color, SecondaryColour
    # the upcoming text. Without karaoke both stay as before.
    if karaoke:
        style_primary, style_secondary = highlight_color, primary_color
    else:
        style_primary, style_secondary = primary_color, "&H000000FF"
    header = f"""[Script Info]
Title: {script.title}
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font_name},{font_size},{style_primary},{style_secondary},{outline_color},&H64000000,-1,0,0,0,100,100,0,0,1,4,2,2,40,40,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for scene, (start, end) in zip(script.scenes, scene_timings(script, transition_duration)):
        if karaoke:
            text = karaoke_text(scene.text, end - start, script.language,
                                max_chars=max_chars, aligner=aligner)
        else:
            text = _escape_ass(wrap_text(scene.text, max_chars)).replace("\n", "\\N")
        # Pop-in: scale 80% -> 100% in 150ms, plus fade in/out.
        effect = "{\\fad(120,120)\\fscx80\\fscy80\\t(0,150,\\fscx100\\fscy100)}"
        lines.append(
            f"Dialogue: 0,{_ass_time(start)},{_ass_time(end)},Default,,0,0,0,,{effect}{text}"
        )
    return "\n".join(lines) + "\n"
