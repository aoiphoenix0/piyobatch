"""Transition sound effects (whoosh / pop) with zero external assets.

Default sounds are synthesized locally with FFmpeg lavfi sources
(filtered pink noise for a whoosh, a short sine blip for a pop), so the
feature works offline with no downloads and no licensing worries.

If the user drops their own audio files into the SFX directory
(``assets/se/`` by default), those are used instead and cycled across
scene transitions. Only use assets you have the rights to; third-party
material stays under its own terms (see LICENSE).
"""
from __future__ import annotations

import subprocess
from pathlib import Path

SFX_EXTENSIONS = (".wav", ".mp3", ".ogg", ".m4a", ".flac")
DEFAULT_SFX_DIR = "assets/se"

# (name, lavfi source, audio filter chain) for the synthesized defaults.
_SYNTH_SOUNDS: list[tuple[str, str, str]] = [
    (
        "whoosh",
        "anoisesrc=color=pink:duration=0.45:amplitude=0.9",
        # Band-passed noise with a swell in/out reads as a soft whoosh.
        "bandpass=f=900:width_type=o:width=1.2,"
        "afade=t=in:d=0.18,afade=t=out:st=0.20:d=0.25,volume=0.9",
    ),
    (
        "pop",
        "sine=frequency=740:duration=0.16",
        # Fast attack, exponential-ish decay: a friendly UI pop.
        "afade=t=in:d=0.005,afade=t=out:st=0.02:d=0.14,volume=0.7",
    ),
]


class SFXError(RuntimeError):
    pass


def find_user_sfx(sfx_dir: str | Path | None) -> list[Path]:
    """User-provided sound files in ``sfx_dir``, sorted for determinism."""
    if not sfx_dir:
        return []
    directory = Path(sfx_dir)
    if not directory.is_dir():
        return []
    return sorted(
        p for p in directory.iterdir()
        if p.is_file() and p.suffix.lower() in SFX_EXTENSIONS
    )


def synthesize_default_sfx(work_dir: Path) -> list[Path]:
    """Generate the built-in whoosh/pop wavs into ``work_dir`` (cached)."""
    work_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for name, source, chain in _SYNTH_SOUNDS:
        out = work_dir / f"sfx_{name}.wav"
        if not (out.exists() and out.stat().st_size > 0):
            proc = subprocess.run(
                ["ffmpeg", "-y", "-f", "lavfi", "-i", source,
                 "-af", f"{chain},aresample=48000",
                 "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(out)],
                capture_output=True, text=True,
            )
            if proc.returncode != 0:
                tail = "\n".join(proc.stderr.strip().splitlines()[-10:])
                raise SFXError(f"FFmpeg SFX synthesis failed:\n{tail}")
        paths.append(out)
    return paths


def transition_sfx_plan(
    boundaries: list[float],
    work_dir: Path,
    sfx_dir: str | Path | None = DEFAULT_SFX_DIR,
) -> list[tuple[Path, float]]:
    """Map each scene-boundary time to a sound file to play there.

    User files in ``sfx_dir`` win; otherwise the synthesized whoosh/pop
    pair alternates. The sound starts slightly before the boundary so
    its swell peaks as the new scene lands.
    """
    if not boundaries:
        return []
    sounds = find_user_sfx(sfx_dir) or synthesize_default_sfx(work_dir)
    return [
        (sounds[i % len(sounds)], max(0.0, at - 0.15))
        for i, at in enumerate(boundaries)
    ]
