from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=8000)
    use_case: Literal["general", "reasoning", "code"] = "general"
    temperature: float = Field(default=0.2, ge=0.0, le=2.0)
    max_tokens: int = Field(default=512, ge=32, le=4096)
    stream: bool = False


class AskResponse(BaseModel):
    request_id: int
    answer: str
    model_used: str
    route_reason: str
    latency_ms: int


class RequestDetailResponse(BaseModel):
    request_id: int
    status: str
    raw_prompt: str
    normalized_prompt: str
    use_case: str
    selected_model: str | None
    route_reason: str | None
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
    answer: str | None
    raw_output: str | None
    input_tokens: int | None
    output_tokens: int | None
    latency_ms: int | None
    error_message: str | None
