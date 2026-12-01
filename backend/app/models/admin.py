from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class StrictInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


class BookInput(StrictInput):
    id: str = Field(min_length=2, max_length=80)
    version: int = Field(ge=0)
    title: str = Field(min_length=1, max_length=150)
    ta: str = Field(default="", max_length=150)
    description: str = Field(max_length=2000)
    collection: str
    age: str = Field(max_length=30)
    color: Literal["peach", "mint", "yellow", "lavender", "pink", "blue"] = "peach"
    symbol: str = Field(default="Aa", max_length=4)
    languages: list[Literal["en", "ta"]] = Field(min_length=1, max_length=2)
    styles: list[Literal["semi-realistic", "photorealistic"]] = Field(min_length=1, max_length=2)
    available: bool = False
    active: bool = True
    prices: dict[str, int] = Field(default_factory=dict)
    shipping_minor: int = Field(default=0, ge=0, le=1000000)
    cover_asset_id: str | None = None


class TemplatePage(StrictInput):
    number: int = Field(ge=1, le=80)
    asset_id: str
    masks: dict[str, str] = Field(default_factory=dict)


class TemplateInput(StrictInput):
    book_id: str
    label: str = Field(min_length=1, max_length=150)
    trim_width_mm: float = Field(ge=50, le=500)
    trim_height_mm: float = Field(ge=50, le=500)
    bleed_mm: float = Field(default=3, ge=0, le=10)
    pages: list[TemplatePage] = Field(min_length=1, max_length=80)


class ReasonInput(StrictInput):
    reason: str = Field(min_length=1, max_length=800)


class RevisionInput(StrictInput):
    revision: int = Field(ge=1)


class StateInput(StrictInput):
    state: Literal["print_ready", "printing", "printed", "fulfilled", "cancelled"]


class BuyerInput(StrictInput):
    name: str = Field(min_length=1, max_length=150)
    email: str = Field(min_length=3, max_length=200)
    phone: str = Field(default="", max_length=20)
    address: str = Field(default="", max_length=400)
    city: str = Field(default="", max_length=100)
    state: str = Field(default="", max_length=100)
    pincode: str = Field(default="", max_length=6)


class OrderInput(StrictInput):
    draft_id: str
    format: Literal["pdf", "softcover", "hardcover"]
    buyer: BuyerInput


class ParcelInput(StrictInput):
    length: float = Field(gt=0, le=200)
    breadth: float = Field(gt=0, le=200)
    height: float = Field(gt=0, le=200)
    weight: float = Field(gt=0, le=30)
