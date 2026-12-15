"""Shareable video templates (JSON or YAML).

A template controls look & feel: gradient colors, accent, subtitle style,
motion, transition and BGM level. Drop a ``.json``/``.yaml`` file into the
templates directory (or pass a path) to add your own and share it with the
community — no code changes needed.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path


@dataclass
class Template:
    name: str = "default"
    description: str = ""
    # Background gradient (top -> bottom) and decorative accent color.
    bg_top: str = "#1e3a8a"
    bg_bottom: str = "#0ea5e9"
    accent: str = "#fbbf24"
    text_color: str = "#ffffff"
    # Motion / transition (ffmpeg xfade names: fade, slideleft, wipeleft, ...)
    motion: str = "zoom_in"  # zoom_in | zoom_out | pan_left | pan_right | none
    transition: str = "fade"
    transition_duration: float = 0.4
    # Subtitles
    subtitle_font: str = "Noto Sans CJK JP"
    subtitle_max_chars: int = 14
    # Audio
    bgm_volume: float = 0.12
    # Decorative shapes drawn on generated backgrounds
    shapes: str = "circles"  # circles | triangles | none
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Template":
        known = {f.name for f in fields(cls)}
        kwargs = {k: v for k, v in data.items() if k in known}
        kwargs["extra"] = {k: v for k, v in data.items() if k not in known}
        return cls(**kwargs)

    @classmethod
    def load(cls, path: str | Path) -> "Template":
        path = Path(path)
        text = path.read_text(encoding="utf-8")
        if path.suffix in (".yaml", ".yml"):
            try:
                import yaml
            except ImportError as exc:
                raise RuntimeError("YAML templates require PyYAML: pip install pyyaml") from exc
            data = yaml.safe_load(text) or {}
        else:
            data = json.loads(text)
        template = cls.from_dict(data)
        if template.name == "default":
            template.name = path.stem
        return template


BUILTIN_TEMPLATES: dict[str, Template] = {
    "default": Template(),
    "kids_pop": Template(
        name="kids_pop", description="Bright pop colors for kids education",
        bg_top="#f59e0b", bg_bottom="#ec4899", accent="#fef08a",
        motion="zoom_in", transition="slideleft", shapes="circles",
    ),
    "ranking_gold": Template(
        name="ranking_gold", description="Dark + gold for ranking videos",
        bg_top="#111827", bg_bottom="#374151", accent="#f59e0b",
        motion="zoom_out", transition="wipeleft", shapes="triangles",
    ),
    "calm_culture": Template(
        name="calm_culture", description="Calm indigo for Japan culture / news",
        bg_top="#312e81", bg_bottom="#0f766e", accent="#a7f3d0",
        motion="pan_right", transition="fade", shapes="circles",
    ),
    "game_neon": Template(
        name="game_neon", description="Neon purple for game commentary",
        bg_top="#4c1d95", bg_bottom="#db2777", accent="#22d3ee",
        motion="pan_left", transition="slideleft", shapes="triangles",
    ),
}


def list_templates(template_dir: str | Path | None = None) -> dict[str, Template]:
    templates = dict(BUILTIN_TEMPLATES)
    if template_dir:
        directory = Path(template_dir)
        if directory.is_dir():
            for path in sorted(directory.iterdir()):
                if path.suffix in (".json", ".yaml", ".yml"):
                    try:
                        tpl = Template.load(path)
                        templates[tpl.name] = tpl
                    except (ValueError, RuntimeError):
                        continue
    return templates


def get_template(name_or_path: str, template_dir: str | Path | None = None) -> Template:
    path = Path(name_or_path)
    if path.is_file():
        return Template.load(path)
    templates = list_templates(template_dir)
    if name_or_path in templates:
        return templates[name_or_path]
    raise ValueError(
        f"Unknown template {name_or_path!r}. Available: {', '.join(sorted(templates))}"
    )
