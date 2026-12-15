"""v0.2 audio finishing: SFX, BGM ducking, loudnorm, karaoke subtitles."""
import re
import subprocess

import pytest

from piyobatch.config import Config
from piyobatch.models import Genre, Scene, Script, VideoSpec
from piyobatch.pipeline import JobRequest, Pipeline
from piyobatch.sfx import find_user_sfx, synthesize_default_sfx, transition_sfx_plan
from piyobatch.subtitles import build_ass, karaoke_text, karaoke_tokens, tokenize
from piyobatch.templates import get_template
from piyobatch.video import ffmpeg_available, render_video

requires_ffmpeg = pytest.mark.skipif(not ffmpeg_available(), reason="FFmpeg not installed")


def _script(language="ja") -> Script:
    if language == "en":
        scenes = [Scene(text="Mount Fuji is the tallest mountain in Japan.", duration=3.0),
                  Scene(text="It last erupted in seventeen oh seven.", duration=3.0)]
    else:
        scenes = [Scene(text="富士山は日本で一番高い山です。", duration=3.0),
                  Scene(text="最後の噴火は三百年前でした。", duration=3.0)]
    return Script(theme="富士山", genre=Genre.TRIVIA, language=language,
                  title="富士山の雑学", scenes=scenes)


# --- karaoke subtitles ---------------------------------------------------

def test_tokenize_japanese_characters_english_words():
    assert tokenize("あいう", "ja") == ["あ", "い", "う"]
    assert tokenize("hello brave world", "en") == ["hello ", "brave ", "world"]


def test_karaoke_tokens_cover_duration():
    for text, lang in [("富士山は高いです。", "ja"), ("Mount Fuji is tall.", "en")]:
        pairs = karaoke_tokens(text, 3.0, lang)
        assert "".join(t for t, _ in pairs) == text
        assert sum(s for _, s in pairs) == pytest.approx(3.0)


def test_karaoke_tokens_accept_custom_aligner():
    def fake_aligner(text, duration, language):
        return [(text, duration)]

    assert karaoke_tokens("abc", 2.0, "en", aligner=fake_aligner) == [("abc", 2.0)]


def test_karaoke_text_has_k_tags_summing_to_duration():
    rendered = karaoke_text("富士山は日本で一番高い山です。", 3.0, "ja", max_chars=14)
    tags = [int(v) for v in re.findall(r"\{\\k(\d+)\}", rendered)]
    assert len(tags) >= 10  # roughly one per character
    assert sum(tags) == pytest.approx(300, abs=len(tags))  # centiseconds


def test_build_ass_karaoke_default_and_opt_out():
    ass = build_ass(_script(), 1080, 1920)
    assert "\\k" in ass
    # Highlight (yellow) is Primary, upcoming text (white) is Secondary.
    assert "&H0000FFFF,&H00FFFFFF" in ass
    plain = build_ass(_script(), 1080, 1920, karaoke=False)
    assert "\\k" not in plain
    assert "富士山は日本で" in plain  # wrapped, but no \k tags


def test_build_ass_karaoke_english_words():
    ass = build_ass(_script("en"), 1080, 1920)
    assert "\\k" in ass and "Mount" in ass


# --- SFX -----------------------------------------------------------------

@requires_ffmpeg
def test_synthesize_default_sfx(tmp_path):
    paths = synthesize_default_sfx(tmp_path)
    assert [p.name for p in paths] == ["sfx_whoosh.wav", "sfx_pop.wav"]
    assert all(p.exists() and p.stat().st_size > 1000 for p in paths)
    # Second call reuses the cached files.
    assert synthesize_default_sfx(tmp_path) == paths


@requires_ffmpeg
def test_transition_sfx_plan_defaults_and_user_files(tmp_path):
    plan = transition_sfx_plan([3.0, 6.0, 9.0], tmp_path / "work",
                               sfx_dir=str(tmp_path / "missing"))
    assert len(plan) == 3
    assert plan[0][1] == pytest.approx(2.85)  # starts just before boundary
    assert plan[0][0].name == "sfx_whoosh.wav"
    assert plan[1][0].name == "sfx_pop.wav"  # alternates

    user_dir = tmp_path / "se"
    user_dir.mkdir()
    (user_dir / "my_se.wav").write_bytes(b"fake")
    (user_dir / "notes.txt").write_text("ignore me")
    assert [p.name for p in find_user_sfx(user_dir)] == ["my_se.wav"]
    plan = transition_sfx_plan([3.0], tmp_path / "work2", sfx_dir=str(user_dir))
    assert plan[0][0].name == "my_se.wav"
    assert transition_sfx_plan([], tmp_path, sfx_dir=None) == []


# --- end-to-end audio finishing ------------------------------------------

def _probe_duration(path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)],
        capture_output=True, text=True,
    ).stdout.strip()
    return float(out)


def _integrated_lufs(path) -> float:
    proc = subprocess.run(
        ["ffmpeg", "-i", str(path), "-vn",
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
         "-f", "null", "-"],
        capture_output=True, text=True,
    )
    match = re.search(r'"input_i"\s*:\s*"(-?[\d.]+)"', proc.stderr)
    assert match, proc.stderr[-500:]
    return float(match.group(1))


@requires_ffmpeg
def test_render_with_sfx_ducking_loudnorm_karaoke(tmp_path):
    # Quiet narration + loud constant BGM: ducking + loudnorm must still
    # land near -14 LUFS and keep the narration length.
    script = _script()
    for i, scene in enumerate(script.scenes):
        audio = tmp_path / f"scene{i}.wav"
        subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi",
             "-i", f"sine=frequency={440 + i * 110}:duration={scene.duration}",
             "-af", "volume=0.05", "-ar", "48000", str(audio)],
            capture_output=True, check=True,
        )
        scene.audio_path = str(audio)
    bgm = tmp_path / "bgm.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "sine=frequency=220:duration=10",
         "-af", "volume=0.8", "-ar", "48000", str(bgm)],
        capture_output=True, check=True,
    )
    spec = VideoSpec(width=360, height=640, encoder="libx264",
                     bgm_path=str(bgm), bgm_volume=0.3,
                     sfx_dir=str(tmp_path / "no-user-se"))
    out = tmp_path / "out.mp4"
    render_video(script, spec, get_template("default"), tmp_path / "work", out)

    assert out.exists() and out.stat().st_size > 10_000
    # 3s + 3s - 0.4s transition overlap.
    assert _probe_duration(out) == pytest.approx(5.6, abs=0.35)
    assert _integrated_lufs(out) == pytest.approx(-14.0, abs=2.5)
    # SFX were synthesized and karaoke tags burned from the ASS file.
    assert (tmp_path / "work" / "sfx" / "sfx_whoosh.wav").exists()
    assert "\\k" in (tmp_path / "work" / "subtitles.ass").read_text(encoding="utf-8")


@requires_ffmpeg
def test_pipeline_rerenders_when_audio_options_change(tmp_path):
    config = Config(use_ollama=False, use_voicevox=False,
                    output_dir=str(tmp_path / "output"),
                    cache_dir=str(tmp_path / "cache"),
                    sfx_dir=str(tmp_path / "no-user-se"))
    pipeline = Pipeline(config, template_dir=None)
    request = JobRequest(theme="富士山", genre=Genre.TRIVIA, language="ja")
    spec = VideoSpec(width=270, height=480, encoder="libx264",
                     sfx_dir=config.sfx_dir)
    first = pipeline.run(request, spec_override=spec, log=lambda *_: None)
    assert not first.from_cache
    again = pipeline.run(request, spec_override=spec, log=lambda *_: None)
    assert again.from_cache
    # Toggling an audio option must not serve the stale cached render.
    spec_off = VideoSpec(width=270, height=480, encoder="libx264",
                         sfx_enabled=False, loudnorm=False,
                         sfx_dir=config.sfx_dir)
    rerun = pipeline.run(request, spec_override=spec_off, log=lambda *_: None)
    assert not rerun.from_cache
