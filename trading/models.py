import uuid
from decimal import Decimal

from django.contrib.auth.models import User
from django.db import models


class TradingPair(models.Model):
    symbol = models.CharField(max_length=20, unique=True)
    base_asset = models.CharField(max_length=10, unique=True)
    quote_asset = models.CharField(max_length=10, unique=True)
    min_qty = models.DecimalField(
        max_digits=18, decimal_places=8, default=Decimal("0.0001")
    )
    tick_size = models.DecimalField(
        max_digits=18, decimal_places=8, default=Decimal("0.01")
    )
    is_active = models.BooleanField()

    def __str__(self):
        return self.symbol

    class Meta:
        ordering = ["symbol"]


class Order(models.Model):
    class Side(models.TextChoices):
        BUY = "BUY", "Buy"
        SELL = "SELL", "Sell"

    class OrderType(models.TextChoices):
        MARKET = "MARKET", "market"
        LIMIT = "LIMIT", "Limit"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        FILLED = "FILLED", "Filled"
        PARTIAL = "PARTIAL", "Partial"
        CANCELED = "CANCELED", "Canceled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    pair = models.ForeignKey(TradingPair, on_delete=models.CASCADE)
    side = models.CharField(max_length=4, choices=Side.choices)
    order_type = models.CharField(max_length=10, choices=OrderType.choices)
    price = models.DecimalField(max_digits=18, decimal_places=8, null=True, blank=True)
    quantity = models.DecimalField(max_digits=18, decimal_places=8)
    filled_qty = models.DecimalField(
        max_digits=18, decimal_places=8, default=Decimal("0")
    )
    status = models.CharField(
        max_length=8, choices=Status.choices, default=Status.PENDING
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "status"]),
            models.Index(fields=["pair", "side", "status"]),
        ]


class Portfolio(models.Model):
    """Tracks user balances per asset."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="portfolio")
    asset = models.CharField(max_length=10)  # "BTC", "USDT"
    balance = models.DecimalField(max_digits=24, decimal_places=8, default=Decimal("0"))
    locked = models.DecimalField(max_digits=24, decimal_places=8, default=Decimal("0"))

    class Meta:
        unique_together = ["user", "asset"]

    @property
    def available(self) -> Decimal:
        return self.balance - self.locked
