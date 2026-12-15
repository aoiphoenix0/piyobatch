import shutil
import subprocess

import pytest

from piyobatch.config import Config
from piyobatch.models import Genre, VideoSpec
from piyobatch.pipeline import JobRequest, Pipeline
from piyobatch.thumbnail import make_thumbnail
from piyobatch.templates import get_template
from piyobatch.video import _encoder_args, detect_encoder, ffmpeg_available

requires_ffmpeg = pytest.mark.skipif(not ffmpeg_available(), reason="FFmpeg not installed")


def test_thumbnail(tmp_path):
    out = make_thumbnail("知らないと損する富士山の雑学", tmp_path / "thumb.png",
                         get_template("default"), 720, 1280)
    assert out.exists() and out.stat().st_size > 5000


def test_video_spec_sizes():
    assert VideoSpec(aspect="9:16").size == (1080, 1920)
    assert VideoSpec(aspect="16:9").size == (1920, 1080)
    assert VideoSpec(aspect="1:1").size == (1080, 1080)
    with pytest.raises(ValueError):
        _ = VideoSpec(aspect="4:3").size


def test_detect_encoder_returns_known():
    assert detect_encoder() in ("h264_nvenc", "h264_videotoolbox", "libx264")
    assert detect_encoder("libx264") == "libx264"
    assert detect_encoder("h264_videotoolbox") == "h264_videotoolbox"


def test_encoder_args():
    assert _encoder_args("h264_nvenc")[:2] == ["-c:v", "h264_nvenc"]
    vt = _encoder_args("h264_videotoolbox")
    assert vt[:2] == ["-c:v", "h264_videotoolbox"] and "-q:v" in vt
    assert _encoder_args("libx264")[:2] == ["-c:v", "libx264"]
    assert _encoder_args("unknown")[:2] == ["-c:v", "libx264"]


@requires_ffmpeg
def test_pipeline_end_to_end_and_cache(tmp_path):
    config = Config(
        use_ollama=False, use_voicevox=False,
        output_dir=str(tmp_path / "output"), cache_dir=str(tmp_path / "cache"),
    )
    pipeline = Pipeline(config, template_dir=None)
    request = JobRequest(theme="富士山", genre=Genre.TRIVIA, language="ja", aspect="9:16")
    # Small resolution keeps the test fast; production default is 1080x1920.
    spec = VideoSpec(aspect="9:16", width=360, height=640, encoder="libx264")

    result = pipeline.run(request, spec_override=spec, log=lambda *_: None)
    assert result.video_path.exists() and result.video_path.stat().st_size > 10_000
    assert result.thumbnail_path.exists()
    assert result.subtitle_path.exists()
    assert result.tts_engine == "fallback-tone"
    assert not result.from_cache

    # Probe the rendered file: must contain video + audio streams.
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height",
         "-of", "csv", str(result.video_path)],
        capture_output=True, text=True,
    )
    assert "video,360,640" in probe.stdout
    assert "audio" in probe.stdout

    # Second run resumes from cache instead of re-rendering.
    again = pipeline.run(request, spec_override=spec, log=lambda *_: None)
    assert again.from_cache


@requires_ffmpeg
def test_batch_continues_on_error(tmp_path):
    config = Config(use_ollama=False, use_voicevox=False,
                    output_dir=str(tmp_path / "output"), cache_dir=str(tmp_path / "cache"))
    pipeline = Pipeline(config, template_dir=None)
    good = JobRequest(theme="猫", genre=Genre.KIDS_EDUCATION, language="ja")
    bad = JobRequest(theme="犬", genre=Genre.KIDS_EDUCATION, language="ja",
                     template="no-such-template")
    # Patch spec via run_batch default size would be slow; instead verify the
    # error-isolation logic with a monkeypatched run.
    original_run = pipeline.run

    def fake_run(request, **kwargs):
        if request.template == "no-such-template":
            raise ValueError("unknown template")
        return original_run(request, spec_override=VideoSpec(
            width=270, height=480, encoder="libx264"), log=lambda *_: None)

    pipeline.run = fake_run  # type: ignore[method-assign]
    results = pipeline.run_batch([bad, good], log=lambda *_: None)
    assert len(results) == 1
    assert results[0].theme == "猫"
    assert shutil.which("ffmpeg")
