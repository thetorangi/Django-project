"""
Root URL configuration.

API routes: /api/auth/, /api/profile/, /api/market/, /api/weather/
Template routes: /, /login/, /register/, /profile/, /coins/, /weather-map/
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # Social auth (Google / Facebook OAuth redirect handling)
    path('social-auth/', include('social_django.urls', namespace='social')),

    # REST API
    path('api/auth/', include('accounts.api_urls')),
    path('api/profile/', include('accounts.profile_urls')),
    path('api/market/', include('market.api_urls')),
    path('api/weather/', include('weather.api_urls')),

    # Template-based UI
    path('', include('accounts.urls')),
    path('', include('market.urls')),
    path('', include('weather.urls')),
]

# Serve media files in development
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
