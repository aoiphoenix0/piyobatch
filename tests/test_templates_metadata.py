import json

import pytest

from piyobatch.config import Config
from piyobatch.metadata import generate_metadata
from piyobatch.models import Genre
from piyobatch.script_gen import TemplateScriptGenerator
from piyobatch.templates import Template, get_template, list_templates


def test_builtin_templates():
    templates = list_templates()
    assert {"default", "kids_pop", "ranking_gold", "calm_culture", "game_neon"} <= set(templates)


def test_template_from_json_file(tmp_path):
    path = tmp_path / "my_template.json"
    path.write_text(json.dumps({"name": "mine", "bg_top": "#000000", "custom": 1}),
                    encoding="utf-8")
    tpl = get_template(str(path))
    assert tpl.name == "mine"
    assert tpl.bg_top == "#000000"
    assert tpl.extra == {"custom": 1}


def test_template_dir_loading(tmp_path):
    (tmp_path / "extra.json").write_text(json.dumps({"name": "extra"}), encoding="utf-8")
    assert "extra" in list_templates(tmp_path)


def test_unknown_template():
    with pytest.raises(ValueError):
        get_template("does-not-exist")


def test_metadata_ja_and_en():
    ja = generate_metadata(TemplateScriptGenerator().generate("富士山", Genre.TRIVIA, "ja"))
    assert "#shorts" in ja["title"]
    assert "#雑学" in ja["hashtags"]
    assert "チャンネル登録" in ja["description"]

    en = generate_metadata(TemplateScriptGenerator().generate("Mt Fuji", Genre.TRIVIA, "en"))
    assert "#facts" in en["hashtags"]
    assert "Subscribe" in en["description"]


def test_config_env_override(monkeypatch):
    monkeypatch.setenv("PIYOBATCH_OLLAMA_MODEL", "qwen2.5")
    monkeypatch.setenv("PIYOBATCH_USE_OLLAMA", "false")
    config = Config.load()
    assert config.ollama_model == "qwen2.5"
    assert config.use_ollama is False


def test_config_json_file(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"voicevox_speaker": 8, "unknown_key": 1}), encoding="utf-8")
    assert Config.load(path).voicevox_speaker == 8
