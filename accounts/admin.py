"""
Admin configuration for the accounts app.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    """
    Custom admin that works with our email-based User model.
    Mirrors Django's UserAdmin structure but replaces username with email.
    """
    ordering = ['-date_joined']
    list_display = ['email', 'name', 'is_staff', 'is_active', 'is_email_verified', 'date_joined']
    list_filter = ['is_staff', 'is_active', 'is_email_verified']
    search_fields = ['email', 'name', 'phone']
    readonly_fields = ['date_joined', 'updated_at', 'last_login']

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (_('Personal info'), {'fields': ('name', 'bio', 'phone', 'photo', 'photo_url')}),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'is_email_verified',
                       'groups', 'user_permissions'),
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined', 'updated_at')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'name', 'password1', 'password2'),
        }),
    )
