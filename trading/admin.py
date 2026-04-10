# Register your models here.
from django.contrib import admin
from .models import TradingPair, Order


@admin.register(TradingPair)
class TradingPairAdmin(admin.ModelAdmin):
    list_display = (
        "symbol",
        "base_asset",
        "quote_asset",
        "min_qty",
        "tick_size",
        "is_active",
    )
    search_fields = ("symbol", "base_asset", "quote_asset")
    list_filter = ("is_active",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "pair",
        "side",
        "order_type",
        "price",
        "quantity",
        "filled_qty",
        "status",
        "created_at",
    )
    search_fields = ("user__username", "pair__symbol")
    list_filter = ("side", "order_type", "status")
