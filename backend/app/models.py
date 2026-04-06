from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    channels: list[str] = Field(
        ...,
        description="Channel usernames (@name), t.me links, or numeric IDs",
        min_length=1,
    )
    posts_per_channel: int = Field(default=10, ge=1, le=50)
    author_context: str = Field(
        default="",
        description="Who you are / your brand — used to judge if posts are 'about you'",
    )


class RawPost(BaseModel):
    channel: str
    message_id: int
    date_iso: str
    text: str
    views: int | None = None


class PostAnalysis(BaseModel):
    channel: str
    message_id: int
    date_iso: str
    original_text: str
    english_text: str
    related_to_author: bool
    author_relevance_explanation: str
    cross_post_candidate: bool
    cross_post_explanation: str
    suggested_target_audience: str


class AnalyzeResponse(BaseModel):
    posts: list[PostAnalysis]
    error: str | None = None


class StatusResponse(BaseModel):
    telegram_configured: bool
    openai_configured: bool
    has_default_channels: bool = False
    hint: str | None = None
