from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class Currency(str, Enum):
    USD = "USD"
    UAH = "UAH"


class ListingType(str, Enum):
    SALE = "SALE"
    RENT_LONG = "RENT_LONG"
    RENT_DAILY = "RENT_DAILY"


class ListingMessage(BaseModel):
    source_url: str = Field(min_length=1)
    title: str
    price_usd: Optional[int] = None
    price_uah: Optional[int] = None
    currency: Currency
    rooms: Optional[int] = None
    area_total: Optional[float] = None
    area_living: Optional[float] = None
    area_kitchen: Optional[float] = None
    floor: Optional[int] = None
    floors_total: Optional[int] = None
    city: str
    district: Optional[str] = None
    address: Optional[str] = None
    description: Optional[str] = None
    photo_urls: list[str] = Field(default_factory=list)
    listing_type: ListingType
    posted_at: Optional[datetime] = None
    scraped_at: datetime


class ScrapeFilters(BaseModel):
    city: Optional[str] = None
    district: Optional[str] = None
    listing_type: ListingType = ListingType.SALE
    rooms: Optional[list[int]] = None
    min_price: Optional[int] = None
    max_price: Optional[int] = None


class ScrapeRequest(BaseModel):
    saved_search_id: Optional[int] = None
    user_id: Optional[int] = None
    filters: ScrapeFilters
