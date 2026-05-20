"""REST API URL patterns for market app. Mounted at /api/market/"""
from django.urls import path
from .views import CoinListView, CoinDetailView

urlpatterns = [
    path('coins/', CoinListView.as_view(), name='api-coin-list'),
    path('coins/<str:symbol>/', CoinDetailView.as_view(), name='api-coin-detail'),
]
