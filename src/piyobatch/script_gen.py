"""Script generation: Ollama (local LLM) with a template-based fallback.

The fallback is not a stub: it ships hand-written scene structures for every
supported genre in Japanese and English, so PiyoBatch produces a usable
script even with no LLM installed. When Ollama is reachable, its output is
parsed as JSON and validated; any failure falls back silently to templates.
"""
from __future__ import annotations

import json
import re
import urllib.error
import urllib.request

from .config import Config
from .models import Genre, Scene, Script

# ---------------------------------------------------------------------------
# Template fallback scripts. ``{theme}`` is interpolated.
# Each entry: (title_template, [(narration, visual_prompt), ...])
# ---------------------------------------------------------------------------
_TEMPLATES: dict[Genre, dict[str, tuple[str, list[tuple[str, str]]]]] = {
    Genre.KIDS_EDUCATION: {
        "ja": ("{theme}ってなあに？", [
            ("みんな、こんにちは！今日は{theme}について一緒に学ぼう！", "colorful kids room, smiling sun"),
            ("{theme}はね、とっても面白いんだよ。よく見てみよう。", "close-up illustration for children"),
            ("ここがポイント！声に出して一緒に言ってみよう。", "big friendly letters, confetti"),
            ("すごい！もう覚えたね。クイズに挑戦してみよう。", "quiz question mark, bright colors"),
            ("正解できたかな？また次も一緒に遊ぼうね！", "happy children waving, rainbow"),
        ]),
        "en": ("What is {theme}?", [
            ("Hi everyone! Today we are going to learn about {theme}!", "colorful kids room, smiling sun"),
            ("{theme} is really interesting. Let's take a closer look.", "close-up illustration for children"),
            ("Here is the key point. Say it out loud with me!", "big friendly letters, confetti"),
            ("Great job! Now let's try a quiz.", "quiz question mark, bright colors"),
            ("Did you get it right? See you next time!", "happy children waving, rainbow"),
        ]),
    },
    Genre.RANKING: {
        "ja": ("{theme}ランキングTOP5", [
            ("今回は{theme}ランキングTOP5を紹介します。最後まで見逃せません。", "podium, trophy, dramatic light"),
            ("第5位から第4位は、意外な結果となりました。", "countdown number 5"),
            ("第3位は多くの人が支持する定番の選択です。", "countdown number 3"),
            ("第2位は僅差で惜しくも次点。理由を解説します。", "countdown number 2"),
            ("そして第1位は…{theme}の頂点にふさわしい結果でした。あなたはどう思いますか？", "gold medal, celebration"),
        ]),
        "en": ("Top 5 {theme} Ranking", [
            ("Today we rank the top 5 of {theme}. The winner will surprise you.", "podium, trophy, dramatic light"),
            ("Numbers five and four delivered unexpected results.", "countdown number 5"),
            ("Number three is the classic favorite everyone loves.", "countdown number 3"),
            ("Number two lost by a tiny margin. Here is why.", "countdown number 2"),
            ("And number one truly deserves the crown of {theme}. Do you agree?", "gold medal, celebration"),
        ]),
    },
    Genre.TRIVIA: {
        "ja": ("知らないと損する{theme}の雑学", [
            ("実は{theme}には、あまり知られていない秘密があります。", "magnifying glass, mystery"),
            ("多くの人が誤解していますが、本当の姿はこうです。", "light bulb idea"),
            ("この事実を知ると、見方がガラッと変わります。", "surprised face, sparkles"),
            ("さらに驚くべきことに、こんな側面もあるんです。", "exploding mind illustration"),
            ("面白いと思ったら、友達にも教えてあげてください。", "sharing, thumbs up"),
        ]),
        "en": ("{theme} Facts You Didn't Know", [
            ("{theme} hides a secret almost nobody knows about.", "magnifying glass, mystery"),
            ("Most people get this wrong, but here is the truth.", "light bulb idea"),
            ("Once you know this, you will never see it the same way.", "surprised face, sparkles"),
            ("And it gets even more surprising than that.", "exploding mind illustration"),
            ("Share this with a friend who loves {theme}.", "sharing, thumbs up"),
        ]),
    },
    Genre.GAME: {
        "ja": ("{theme}攻略のコツ", [
            ("{theme}で勝てない人、必見です。今日は攻略のコツを解説します。", "gaming setup, neon lights"),
            ("まず押さえるべきは基本の立ち回りです。", "game controller close-up"),
            ("次に、多くのプレイヤーが見落とす重要ポイント。", "strategy map, arrows"),
            ("このテクニックを覚えるだけで勝率が大きく変わります。", "victory screen, confetti"),
            ("ぜひ試してみて、結果をコメントで教えてください。", "gamer celebrating"),
        ]),
        "en": ("How to Master {theme}", [
            ("Struggling with {theme}? Here are the tips that actually work.", "gaming setup, neon lights"),
            ("First, master the fundamentals of positioning.", "game controller close-up"),
            ("Next, the key detail most players completely miss.", "strategy map, arrows"),
            ("This one technique can transform your win rate.", "victory screen, confetti"),
            ("Try it out and tell me your results in the comments.", "gamer celebrating"),
        ]),
    },
    Genre.PRODUCT: {
        "ja": ("{theme}の魅力と使い方", [
            ("今日は{theme}をご紹介します。こんな悩み、ありませんか？", "product on clean background"),
            ("{theme}なら、その悩みをスマートに解決できます。", "product in use, lifestyle"),
            ("注目ポイントはこの機能。実際に使ってみました。", "close-up of key feature"),
            ("使ってみた感想は、正直かなり満足でした。", "happy user, thumbs up"),
            ("気になった方は概要欄をチェックしてみてください。", "shopping, call to action"),
        ]),
        "en": ("Why {theme} Is Worth It", [
            ("Today we look at {theme}. Sound familiar?", "product on clean background"),
            ("{theme} solves that problem in a smart way.", "product in use, lifestyle"),
            ("The standout feature is this one. We tested it.", "close-up of key feature"),
            ("Honestly, we came away impressed.", "happy user, thumbs up"),
            ("Check the description if you want to learn more.", "shopping, call to action"),
        ]),
    },
    Genre.JAPAN_CULTURE: {
        "ja": ("世界に伝えたい{theme}", [
            ("日本の{theme}には、世界に誇れる魅力があります。", "japanese scenery, torii gate"),
            ("その歴史は古く、人々の暮らしに根付いてきました。", "traditional japanese street"),
            ("海外の人が驚くのは、この細やかなこだわりです。", "craftsman hands, detail"),
            ("現代でも新しい形で受け継がれています。", "modern tokyo meets tradition"),
            ("あなたが好きな日本の文化も教えてください。", "cherry blossoms, sunset"),
        ]),
        "en": ("{theme}: Japan's Hidden Charm", [
            ("Japan's {theme} is something the whole world should know.", "japanese scenery, torii gate"),
            ("Its history runs deep in everyday Japanese life.", "traditional japanese street"),
            ("Visitors are always amazed by this attention to detail.", "craftsman hands, detail"),
            ("Today it lives on in fresh, modern forms.", "modern tokyo meets tradition"),
            ("What part of Japanese culture do you love most?", "cherry blossoms, sunset"),
        ]),
    },
    Genre.NEWS: {
        "ja": ("{theme}をわかりやすく解説", [
            ("話題の{theme}について、ポイントを整理してお伝えします。", "news studio, world map"),
            ("まず背景として、こうした経緯がありました。", "timeline infographic"),
            ("専門家はこの点を重要だと指摘しています。", "expert interview silhouette"),
            ("私たちの生活には、こんな影響が考えられます。", "city life, people"),
            ("今後の動向にも注目していきましょう。", "future horizon, sunrise"),
        ]),
        "en": ("{theme}, Explained Simply", [
            ("Here is what you need to know about {theme}.", "news studio, world map"),
            ("First, the background that led us here.", "timeline infographic"),
            ("Experts say this is the point that matters most.", "expert interview silhouette"),
            ("Here is how it could affect your daily life.", "city life, people"),
            ("We will keep watching how this develops.", "future horizon, sunrise"),
        ]),
    },
}


class TemplateScriptGenerator:
    """Deterministic, dependency-free script generator."""

    def generate(self, theme: str, genre: Genre, language: str = "ja") -> Script:
        lang = language if language in ("ja", "en") else "ja"
        title_t, scenes_t = _TEMPLATES[genre][lang]
        return Script(
            theme=theme,
            genre=genre,
            language=lang,
            title=title_t.format(theme=theme),
            scenes=[
                Scene(text=text.format(theme=theme), visual_prompt=visual)
                for text, visual in scenes_t
            ],
            source="template",
        )


class OllamaScriptGenerator:
    """Script generation via a local Ollama server (free, no API key)."""

    def __init__(self, config: Config):
        self.config = config

    def is_available(self) -> bool:
        try:
            req = urllib.request.Request(f"{self.config.ollama_url}/api/tags")
            with urllib.request.urlopen(req, timeout=3) as resp:
                return resp.status == 200
        except (urllib.error.URLError, OSError):
            return False

    def generate(self, theme: str, genre: Genre, language: str = "ja") -> Script:
        lang_name = "Japanese" if language == "ja" else "English"
        prompt = (
            f"You are a short-form video script writer. Write a {lang_name} script "
            f"about \"{theme}\" in the genre \"{genre.value}\" for a 45-60 second "
            "vertical video. Respond with ONLY a JSON object, no markdown, in this "
            'shape: {"title": "...", "scenes": [{"text": "narration", '
            '"visual_prompt": "english image description"}]}. '
            "Use 5-7 scenes. Each narration must be one or two short sentences "
            "suitable for text-to-speech. Start with a strong hook and end with "
            "a call to action."
        )
        payload = json.dumps({
            "model": self.config.ollama_model,
            "prompt": prompt,
            "stream": False,
            "format": "json",
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{self.config.ollama_url}/api/generate",
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=self.config.ollama_timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        data = _extract_json(body.get("response", ""))
        scenes = [
            Scene(text=str(s["text"]).strip(), visual_prompt=str(s.get("visual_prompt", "")))
            for s in data["scenes"]
            if str(s.get("text", "")).strip()
        ]
        if len(scenes) < 3:
            raise ValueError("Ollama returned too few scenes")
        return Script(
            theme=theme,
            genre=genre,
            language=language,
            title=str(data.get("title", theme)).strip() or theme,
            scenes=scenes,
            source="ollama",
        )


def _extract_json(text: str) -> dict:
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            raise ValueError("No JSON object found in LLM response") from None
        return json.loads(match.group(0))


def generate_script(
    theme: str,
    genre: Genre,
    language: str = "ja",
    config: Config | None = None,
) -> Script:
    """Try Ollama first (if enabled/reachable), otherwise use templates."""
    config = config or Config()
    if config.use_ollama:
        ollama = OllamaScriptGenerator(config)
        if ollama.is_available():
            try:
                return ollama.generate(theme, genre, language)
            except Exception:
                pass  # fall through to the template generator
    return TemplateScriptGenerator().generate(theme, genre, language)
