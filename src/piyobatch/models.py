"""Core data models shared by every PiyoBatch module.

Keeping these in one place makes it easy to merge modules developed
independently (e.g. in parallel ChatGPT / Codex sessions): as long as a
module speaks ``Script`` / ``Scene`` / ``VideoSpec``, it plugs into the
pipeline.
"""
from __future__ import annotations

import enum
from dataclasses import asdict, dataclass, field


class Genre(str, enum.Enum):
    KIDS_EDUCATION = "kids_education"
    RANKING = "ranking"
    TRIVIA = "trivia"
    GAME = "game"
    PRODUCT = "product"
    JAPAN_CULTURE = "japan_culture"
    NEWS = "news"

    @classmethod
    def from_str(cls, value: str) -> "Genre":
        try:
            return cls(value.strip().lower())
        except ValueError:
            names = ", ".join(g.value for g in cls)
            raise ValueError(f"Unknown genre {value!r}. Choose from: {names}") from None


ASPECTS: dict[str, tuple[int, int]] = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
}


@dataclass
class Scene:
    """One narrated segment of a video."""

    text: str
    visual_prompt: str = ""
    asset: str | None = None  # path to user image/video for this scene
    duration: float = 0.0  # seconds, filled in after TTS
    audio_path: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Scene":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class Script:
    theme: str
    genre: Genre
    language: str = "ja"  # "ja" | "en"
    title: str = ""
    scenes: list[Scene] = field(default_factory=list)
    source: str = "template"  # "ollama" | "template"

    @property
    def total_duration(self) -> float:
        return sum(s.duration for s in self.scenes)

    def to_dict(self) -> dict:
        data = asdict(self)
        data["genre"] = self.genre.value
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Script":
        return cls(
            theme=data["theme"],
            genre=Genre.from_str(data["genre"]),
            language=data.get("language", "ja"),
            title=data.get("title", ""),
            scenes=[Scene.from_dict(s) for s in data.get("scenes", [])],
            source=data.get("source", "template"),
        )


@dataclass
class VideoSpec:
    aspect: str = "9:16"
    width: int | None = None  # override (mainly for tests / previews)
    height: int | None = None
    fps: int = 30
    transition: str = "fade"  # ffmpeg xfade transition name
    transition_duration: float = 0.4
    motion: str = "zoom_in"  # zoom_in | zoom_out | pan_left | pan_right | none
    burn_subtitles: bool = True
    karaoke_subtitles: bool = True  # word/char-level \k highlight in ASS
    bgm_path: str | None = None
    bgm_volume: float = 0.12
    bgm_ducking: bool = True  # lower BGM under narration (sidechain)
    sfx_enabled: bool = True  # whoosh/pop on scene transitions
    sfx_volume: float = 0.5
    sfx_dir: str | None = "assets/se"  # user sounds here override defaults
    loudnorm: bool = True  # final loudness normalization (-14 LUFS)
    encoder: str = "auto"  # auto | h264_nvenc | h264_videotoolbox | libx264

    @property
    def size(self) -> tuple[int, int]:
        if self.width and self.height:
            return self.width, self.height
        if self.aspect not in ASPECTS:
            raise ValueError(f"Unknown aspect {self.aspect!r}. Choose from: {', '.join(ASPECTS)}")
        return ASPECTS[self.aspect]
