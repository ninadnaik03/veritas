from typing import Literal
from pydantic import BaseModel, Field, model_validator


class Source(BaseModel):
    id: str = Field(min_length=1, max_length=100)
    text: str = Field(min_length=1, max_length=100_000)
    title: str | None = Field(default=None, max_length=200)
    date: str | None = Field(default=None, max_length=40)


class Config(BaseModel):
    top_k: int = Field(default=5, ge=1, le=20)
    support_threshold: float = Field(default=0.72, ge=0, le=1)
    contradict_threshold: float = Field(default=0.72, ge=0, le=1)
    retrieval: Literal["hybrid", "lexical", "semantic"] = "hybrid"
    use_rules: bool = True
    detect_conflicts: bool = True


class VerifyRequest(BaseModel):
    response_id: str = Field(min_length=1, max_length=100)
    response: str = Field(min_length=1, max_length=20_000)
    sources: list[Source] = Field(min_length=1, max_length=30)
    config: Config = Field(default_factory=Config)

    @model_validator(mode="after")
    def unique_sources(self):
        ids = [s.id for s in self.sources]
        if len(ids) != len(set(ids)):
            raise ValueError("source IDs must be unique")
        return self


class BatchRequest(BaseModel):
    items: list[VerifyRequest] = Field(min_length=1, max_length=20)

    @model_validator(mode="after")
    def unique_responses(self):
        ids = [i.response_id for i in self.items]
        if len(ids) != len(set(ids)):
            raise ValueError("response IDs must be unique")
        return self
