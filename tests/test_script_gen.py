import pytest

from piyobatch.config import Config
from piyobatch.models import Genre
from piyobatch.script_gen import TemplateScriptGenerator, generate_script


@pytest.mark.parametrize("genre", list(Genre))
@pytest.mark.parametrize("language", ["ja", "en"])
def test_template_script_all_genres(genre, language):
    script = TemplateScriptGenerator().generate("富士山", genre, language)
    assert script.title
    assert "富士山" in script.title or any("富士山" in s.text for s in script.scenes)
    assert len(script.scenes) >= 5
    assert all(s.text.strip() for s in script.scenes)
    assert script.source == "template"


def test_generate_script_falls_back_without_ollama():
    config = Config(use_ollama=False)
    script = generate_script("宇宙", Genre.TRIVIA, "ja", config)
    assert script.source == "template"


def test_generate_script_unreachable_ollama_falls_back():
    config = Config(ollama_url="http://127.0.0.1:9", ollama_timeout=1)
    script = generate_script("宇宙", Genre.TRIVIA, "ja", config)
    assert script.source == "template"


def test_genre_from_str_invalid():
    with pytest.raises(ValueError):
        Genre.from_str("cooking")


def test_script_round_trip():
    from piyobatch.models import Script

    script = TemplateScriptGenerator().generate("猫", Genre.TRIVIA, "ja")
    restored = Script.from_dict(script.to_dict())
    assert restored.title == script.title
    assert restored.genre == script.genre
    assert [s.text for s in restored.scenes] == [s.text for s in script.scenes]
