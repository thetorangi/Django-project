"""Template URL patterns for weather app."""
from django.urls import path
from .template_views import weather_view

urlpatterns = [
    path('weather/', weather_view, name='weather'),
]
