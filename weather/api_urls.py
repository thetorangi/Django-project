"""REST API URL patterns for weather app. Mounted at /api/weather/"""
from django.urls import path
from .views import AirTemperatureView

urlpatterns = [
    path('', AirTemperatureView.as_view(), name='api-weather'),
]
