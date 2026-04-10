from decimal import Decimal
from uuid import UUID

from django.db import transaction
from .models import TradingPair, Order

class OrderService:

    @staticmethod
    @transaction.atomic
    def place_order(user,pair_symbol:str,side:str,price:Decimal,quantity:Decimal):
        pair  = TradingPair.objects.get(symbol=pair_symbol)
        if quantity < pair.min_qty:
            raise ValueError("Minimum quantity is {}".format(pair.min_qty))

        # Determine which asset to check & lock
        if side == "BUY":
            # Buying base: need quote asset (e.g., USDT)
            cost = quantity * (price or Decimal("0"))
            asset = pair.quote_asset
            lock_amount = cost
        else:
            # Selling base: need base asset (e.g., BTC)
            asset = pair.base_asset
            lock_amount = quantity

        # Check & lock balance atomically
        portfolio, _ = Portfolio.objects.select_for_update().get_or_create(
            user=user, asset=asset,
            defaults={"balance": Decimal("0"), "locked": Decimal("0")}
        )

        if portfolio.available < lock_amount:
            raise ValueError(
                f"Insufficient {asset} balance. "
                f"Available: {portfolio.available}, Required: {lock_amount}"
            )

        # Lock funds
        portfolio.locked += lock_amount
        portfolio.save(update_fields=["locked"])

        # Create the order
        order = Order.objects.create(
            user=user,
            pair=pair,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )

        return order

    @staticmethod
    @transaction.atomic
    def cancel_order(user, order_id: UUID):
        """Cancel a pending order, release locked funds."""
        order = Order.objects.select_for_update().get(
            id=order_id, user=user
        )

        if order.status != Order.Status.PENDING:
            raise ValueError("Only PENDING orders can be canceled")

        # Release locked funds
        asset = (
            order.pair.quote_asset
            if order.side == "BUY"
            else order.pair.base_asset
        )
        portfolio = Portfolio.objects.select_for_update().get(
            user=user, asset=asset
        )

        remaining = order.quantity - order.filled_qty
        if order.side == "BUY" and order.price:
            release = remaining * order.price
        else:
            release = remaining

        portfolio.locked -= release
        portfolio.save(update_fields=["locked"])

        order.status = Order.Status.CANCELED
        order.save(update_fields=["status"])

        return order