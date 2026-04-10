from django.test import TestCase
from django.contrib.auth.models import User
from ninja.testing import TestClient

from .api import public_router, private_router
from .models import Order, TradingPair, Portfolio


class TradingPairApiTest(TestCase):
    def setUp(self):
        self.client = TestClient(public_router)
        TradingPair.objects.create(
            symbol="BTCUSDT", base_asset="BTC", quote_asset="USDT", is_active=True
        )
        TradingPair.objects.create(
            symbol="ETHBTC", base_asset="ETH", quote_asset="BTC", is_active=True
        )
        TradingPair.objects.create(
            symbol="SOLBTC", base_asset="SOL", quote_asset="SOL", is_active=False
        )

    def test_list_pairs_returns_only_active(self):
        response = self.client.get("/pairs")
        self.assertEqual(response.status_code, 200)
        symbols = [p["symbol"] for p in response.json()]
        self.assertIn("BTCUSDT", symbols)
        self.assertIn("ETHBTC", symbols)
        self.assertNotIn("SOLBTC", symbols)

    def test_list_pairs_response_shape(self):
        response = self.client.get("/pairs")
        self.assertEqual(response.status_code, 200)
        pair = response.json()[0]
        for field in ("symbol", "base_asset", "quote_asset", "min_qty", "tick_size"):
            self.assertIn(field, pair)


class HomeViewTest(TestCase):
    def setUp(self):
        TradingPair.objects.create(
            symbol="BTCUSDT", base_asset="BTC", quote_asset="USDT", is_active=True
        )
        TradingPair.objects.create(
            symbol="ETHBTC", base_asset="ETH", quote_asset="BTC", is_active=False
        )

    def test_returns_200(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_only_active_pairs_in_context(self):
        response = self.client.get("/")
        symbols = [p.symbol for p in response.context["pairs"]]
        self.assertIn("BTCUSDT", symbols)
        self.assertNotIn("ETHBTC", symbols)

    def test_pair_symbols_rendered_in_html(self):
        response = self.client.get("/")
        self.assertContains(response, "BTCUSDT")
        self.assertNotContains(response, "ETHBTC")


class OrderApiTest(TestCase):
    def setUp(self):
        self.client = TestClient(private_router)
        self.user = User.objects.create_user(username="testuser", password="testpass")
        self.pair = TradingPair.objects.create(
            symbol="BTCUSDT", base_asset="BTC", quote_asset="USDT", is_active=True
        )
        self.portfolio = Portfolio.objects.create(
            user=self.user, asset="USDT", balance=10000
        )

    def test_place_limit_order(self):
        self.client.login(username="testuser", password="testpass")
        response = self.client.post(
            "/api/orders/",
            {
                "pair_symbol": "BTCUSDT",
                "side": "BUY",
                "order_type": "LIMIT",
                "quantity": 1,
                "price": 50000,
            },
        )
        self.assertEqual(response.status_code, 200)
        order = Order.objects.get(id=response.json()["id"])
        self.assertEqual(order.quantity, 1)
        self.assertEqual(order.price, 50000)
