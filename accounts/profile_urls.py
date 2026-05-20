"""
REST API URL patterns for profile endpoints.
Mounted at: /api/profile/
"""

from django.urls import path
from .views import ProfileView, ProfileUpdateView

urlpatterns = [
    path('', ProfileView.as_view(), name='api-profile'),
    path('update/', ProfileUpdateView.as_view(), name='api-profile-update'),
]
