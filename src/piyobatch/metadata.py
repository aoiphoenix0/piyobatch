"""Title / description / hashtag generation for upload."""
from __future__ import annotations

from .models import Genre, Script

_HASHTAGS: dict[Genre, dict[str, list[str]]] = {
    Genre.KIDS_EDUCATION: {"ja": ["知育", "子供向け", "お勉強", "キッズ"], "en": ["kidslearning", "education", "forkids"]},
    Genre.RANKING: {"ja": ["ランキング", "TOP5", "比較"], "en": ["ranking", "top5", "countdown"]},
    Genre.TRIVIA: {"ja": ["雑学", "豆知識", "知らなかった"], "en": ["facts", "didyouknow", "trivia"]},
    Genre.GAME: {"ja": ["ゲーム攻略", "ゲーム実況", "攻略"], "en": ["gaming", "gametips", "walkthrough"]},
    Genre.PRODUCT: {"ja": ["商品紹介", "レビュー", "おすすめ"], "en": ["review", "productreview", "musthave"]},
    Genre.JAPAN_CULTURE: {"ja": ["日本文化", "日本紹介", "和"], "en": ["japan", "japaneseculture", "visitjapan"]},
    Genre.NEWS: {"ja": ["ニュース解説", "わかりやすく解説", "時事"], "en": ["news", "explained", "currentevents"]},
}

_CTA = {
    "ja": "チャンネル登録と高評価よろしくお願いします！",
    "en": "Subscribe and like for more videos like this!",
}


def generate_metadata(script: Script) -> dict:
    lang = script.language if script.language in ("ja", "en") else "ja"
    tags = list(_HASHTAGS[script.genre][lang])
    theme_tag = "".join(script.theme.split())
    if theme_tag and theme_tag not in tags:
        tags.insert(0, theme_tag)
    tags += ["Shorts", "PiyoBatch"] if lang == "en" else ["shorts", "PiyoBatch"]
    hashtags = " ".join(f"#{t}" for t in tags)

    title = script.title or script.theme
    if "#shorts" not in title.lower():
        title = f"{title} #shorts"

    scene_summary = "\n".join(f"・{s.text}" for s in script.scenes[:3])
    description = f"{script.title}\n\n{scene_summary}\n\n{_CTA[lang]}\n\n{hashtags}\n"
    return {"title": title, "description": description, "hashtags": hashtags, "tags": tags}
