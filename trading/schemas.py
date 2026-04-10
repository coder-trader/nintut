from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Optional
from uuid import UUID

from ninja import Schema
from pydantic import field_validator


# -- Enum ---
class SideEnum(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderTypeEnum(str, Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"


# ── Request Schemas ────────────────────────────


class OrderCreateSchema(Schema):
    pair_symbol: str  # "BTCUSDT"
    side: SideEnum
    order_type: OrderTypeEnum
    quantity: Decimal
    price: Optional[Decimal] = None  # Required for LIMIT

    @field_validator("quantity")
    @classmethod
    def qty_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError("Quantity must be posivtiove")
        return v

    @field_validator("quantity")
    @classmethod
    def price_for_limit(cls, v, info):
        if info.data.get("order_type") == OrderTypeEnum.LIMIT and v is None:
            raise ValueError("Price require for LIMIT orders")
        return v


# ── Response Schemas ───────────────────────────


class OrderOutSchema(Schema):
    id: UUID
    pair_symbol: str
    side: SideEnum
    order_type: OrderTypeEnum
    price: Optional[Decimal]
    quantity: Decimal
    filled_qty: Decimal
    status: str
    created_at: datetime

    @staticmethod
    def resolve_pair_symbol(obj):
        return obj.pair.symbol


class PortfolioOutSchema(Schema):
    asset: str
    balance: Decimal
    locked: Decimal
    available: Decimal


class TradingPairSchema(Schema):
    symbol: str
    base_asset: str
    quote_asset: str
    min_qty: Decimal
    tick_size: Decimal


class ErrorSchema(Schema):
    detail: str
