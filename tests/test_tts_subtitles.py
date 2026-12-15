from piyobatch.config import Config
from piyobatch.models import Genre, Scene, Script
from piyobatch.subtitles import build_ass, build_srt, scene_timings, wrap_text
from piyobatch.tts import FallbackToneTTS, estimate_duration, synthesize_scenes, wav_duration


def _script() -> Script:
    return Script(
        theme="テスト", genre=Genre.TRIVIA, language="ja", title="テスト動画",
        scenes=[Scene(text="これはテストです。", duration=2.0),
                Scene(text="二つ目のシーンです。", duration=3.0)],
    )


def test_estimate_duration():
    assert estimate_duration("あ" * 60, "ja") == 10.0
    assert estimate_duration("one two three four five", "en") > 1.5
    assert estimate_duration("", "ja") >= 1.6


def test_fallback_tts_writes_wav(tmp_path):
    engine = FallbackToneTTS(Config(), "ja")
    out = engine.synthesize("こんにちは、世界。", tmp_path / "a.wav")
    assert out.exists() and out.stat().st_size > 1000
    assert wav_duration(out) > 1.0


def test_synthesize_scenes_fills_duration(tmp_path):
    script = _script()
    for scene in script.scenes:
        scene.duration = 0.0
    config = Config(use_voicevox=False)
    engine = synthesize_scenes(script, tmp_path, config)
    assert engine == "fallback-tone"
    assert all(s.duration > 0 and s.audio_path for s in script.scenes)


def test_scene_timings_with_transition():
    timings = scene_timings(_script(), transition_duration=0.4)
    assert timings[0] == (0.0, 2.0)
    assert timings[1][0] == 1.6
    assert timings[1][1] == 4.6


def test_build_srt():
    srt = build_srt(_script())
    assert "00:00:00,000 --> 00:00:02,000" in srt
    assert "これはテストです。" in srt


def test_build_ass_has_animation():
    ass = build_ass(_script(), 1080, 1920)
    assert "PlayResX: 1080" in ass
    assert "\\t(0,150," in ass  # pop-in animation
    assert "Dialogue:" in ass


def test_wrap_text():
    wrapped = wrap_text("これはとても長いテキストです。改行されるはずです。", 10)
    assert "\n" in wrapped
    assert wrap_text("短い", 10) == "短い"
