"""
Template URL patterns for accounts app.
Mounted at root (/).
"""

from django.urls import path
from .template_views import register_view, login_view, logout_view, profile_view

urlpatterns = [
    path('', login_view, name='home'),
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('profile/', profile_view, name='profile'),
]
