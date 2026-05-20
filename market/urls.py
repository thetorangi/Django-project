"""Template URL patterns for market app."""
from django.urls import path
from .template_views import coin_list_view, coin_detail_view

urlpatterns = [
    path('coins/', coin_list_view, name='coin-list'),
    path('coins/<str:symbol>/', coin_detail_view, name='coin-detail'),
]
