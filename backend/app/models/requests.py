from pydantic import BaseModel, ConfigDict, Field


class DraftInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    book_id: str = Field(max_length=80)
    name: str = Field(max_length=50)
    language: str
    style: str
    pronouns: str
    dedication: str = Field(default="", max_length=400)
    photo_id: str
    consent: bool


class PreviewInput(BaseModel):
    draft_id: str


class ApprovalInput(BaseModel):
    asset_id: str
