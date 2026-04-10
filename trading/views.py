from django.shortcuts import render
from .models import TradingPair


def pairs(request):
    pairs = TradingPair.objects.filter(is_active=True)
    return render(request, "trading/pairs.html", {"pairs": pairs})


def home(request):
    pairs = TradingPair.objects.filter(is_active=True)
    return render(request, "trading/home.html", {"pairs": pairs})
