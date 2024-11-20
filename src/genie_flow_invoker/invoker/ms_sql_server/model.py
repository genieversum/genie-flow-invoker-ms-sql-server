from typing import Optional

from pydantic import BaseModel, Field


class RetrievedResults(BaseModel):
    results: list[dict] = Field(default_factory=list)
    error: Optional[str] = Field(None)
