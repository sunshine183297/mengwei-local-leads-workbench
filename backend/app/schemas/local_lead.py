from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import TimestampedSchema


class LocalLeadBase(BaseModel):
    account_id: int | None = None
    source_platform: str = "manual"
    lead_nickname: str
    source_channel: str = "manual"
    source_url: str | None = None
    video_id: str | None = None
    message_content: str = ""
    intent_level: str = "low"
    intent_score: int = 0
    intent_summary: str | None = None
    intent_keywords: list[str] = Field(default_factory=list)
    conversion_status: str = "new"
    is_followed: bool = False
    owner_name: str | None = None
    followed_up_at: datetime | None = None
    next_follow_up_at: datetime | None = None
    contact_details: str | None = None
    notes: str | None = None


class LocalLeadCreate(LocalLeadBase):
    pass


class LocalLeadUpdate(BaseModel):
    account_id: int | None = None
    source_platform: str | None = None
    lead_nickname: str | None = None
    source_channel: str | None = None
    source_url: str | None = None
    video_id: str | None = None
    message_content: str | None = None
    intent_level: str | None = None
    intent_score: int | None = None
    intent_summary: str | None = None
    intent_keywords: list[str] | None = None
    conversion_status: str | None = None
    is_followed: bool | None = None
    owner_name: str | None = None
    followed_up_at: datetime | None = None
    next_follow_up_at: datetime | None = None
    contact_details: str | None = None
    notes: str | None = None


class LocalLeadImportResult(BaseModel):
    imported: int = 0
    skipped: int = 0
    errors: list[str] = Field(default_factory=list)


class LocalLeadStats(BaseModel):
    total: int = 0
    new: int = 0
    following_up: int = 0
    won: int = 0
    overdue: int = 0


class LocalLeadRead(TimestampedSchema, LocalLeadBase):
    pass
