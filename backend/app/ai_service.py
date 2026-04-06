import json
from typing import Any

from openai import OpenAI

from app.config import settings
from app.models import PostAnalysis, RawPost


SYSTEM_PROMPT = """You are an editorial assistant for a content creator who may run several Telegram channels.

For EACH post provided, you must:
1. Translate the full post to clear, natural English (if already English, polish lightly).
2. Decide if the post is primarily ABOUT the author/person described in AUTHOR_CONTEXT (their life, work, opinions, announcements personal to them). If author context is empty, set related_to_author to false unless the post clearly references a single identifiable persona as the subject.
3. Decide if the post could be CROSS-POSTED or adapted for another channel (general value, not channel-exclusive inside jokes, not purely local to one audience). Explain briefly.
4. Suggest what kind of audience/channel would fit (e.g. "tech newsletter", "personal blog channel").

Respond with ONLY valid JSON matching this shape:
{
  "items": [
    {
      "message_id": <number>,
      "channel": "<string>",
      "english_text": "<string>",
      "related_to_author": <boolean>,
      "author_relevance_explanation": "<string>",
      "cross_post_candidate": <boolean>,
      "cross_post_explanation": "<string>",
      "suggested_target_audience": "<string>"
    }
  ]
}

Use the exact message_id and channel from each input post."""


def analyze_posts(
    posts: list[RawPost],
    author_context: str,
) -> tuple[list[PostAnalysis], str | None]:
    if not settings.openai_api_key:
        return [], "Set OPENAI_API_KEY in .env"

    client = OpenAI(api_key=settings.openai_api_key)

    payload = [
        {
            "channel": p.channel,
            "message_id": p.message_id,
            "date_iso": p.date_iso,
            "text": p.text,
        }
        for p in posts
    ]

    user_content = json.dumps(
        {"author_context": author_context or "(none provided)", "posts": payload},
        ensure_ascii=False,
    )

    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_content},
            ],
            response_format={"type": "json_object"},
            temperature=0.3,
        )
    except Exception as e:
        return [], f"OpenAI request failed: {e}"

    raw = completion.choices[0].message.content or "{}"
    try:
        data: dict[str, Any] = json.loads(raw)
    except json.JSONDecodeError:
        return [], "Model returned invalid JSON"

    items = data.get("items")
    if not isinstance(items, list):
        return [], "Model JSON missing 'items' array"

    by_key: dict[tuple[str, int], RawPost] = {(p.channel, p.message_id): p for p in posts}
    results: list[PostAnalysis] = []

    for row in items:
        if not isinstance(row, dict):
            continue
        try:
            mid = int(row["message_id"])
            ch = str(row["channel"])
        except (KeyError, TypeError, ValueError):
            continue
        src = by_key.get((ch, mid))
        if not src:
            continue
        results.append(
            PostAnalysis(
                channel=ch,
                message_id=mid,
                date_iso=src.date_iso,
                original_text=src.text,
                english_text=str(row.get("english_text", "")).strip() or src.text,
                related_to_author=bool(row.get("related_to_author", False)),
                author_relevance_explanation=str(row.get("author_relevance_explanation", "")),
                cross_post_candidate=bool(row.get("cross_post_candidate", False)),
                cross_post_explanation=str(row.get("cross_post_explanation", "")),
                suggested_target_audience=str(row.get("suggested_target_audience", "")),
            )
        )

    # Preserve order of input posts for any missing model rows
    existing = {(r.channel, r.message_id) for r in results}
    for p in posts:
        if (p.channel, p.message_id) not in existing:
            results.append(
                PostAnalysis(
                    channel=p.channel,
                    message_id=p.message_id,
                    date_iso=p.date_iso,
                    original_text=p.text,
                    english_text=p.text,
                    related_to_author=False,
                    author_relevance_explanation="Not analyzed (model omitted this post).",
                    cross_post_candidate=False,
                    cross_post_explanation="—",
                    suggested_target_audience="—",
                )
            )

    results.sort(key=lambda r: (r.channel, -r.message_id))
    return results, None
