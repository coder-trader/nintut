from ninja import Router
from ninja.security import django_auth
from typing import List
from .models import TradingPair
from .schemas import TradingPairSchema, ErrorSchema, OrderCreateSchema, OrderOutSchema
from .services import OrderService


public_router = Router()
private_router = Router(auth=django_auth)


# ─ Trading Pair Endpoints ───────────────────────────
@public_router.get("/pairs", response=List[TradingPairSchema])
def list_trading_pairs(request):
    return TradingPair.objects.filter(is_active=True)


@private_router.post("/orders", response={201: OrderOutSchema, 400: ErrorSchema})
def create_order(request, payload: OrderCreateSchema):
    try:
        order = OrderService.place_order(
            user=request.auth,
            payload=payload,
        )
        return 201, order
    except Exception as e:
        return 400, {"detail": str(e)}
