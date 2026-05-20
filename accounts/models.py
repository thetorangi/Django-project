import os
import uuid

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.validators import RegexValidator
from django.db import models
from django.utils import timezone


def profile_photo_path(instance, filename):
    # Store uploads under media/profiles/ with a UUID name so filenames never clash
    ext = os.path.splitext(filename)[1].lower()
    return f'profiles/{uuid.uuid4().hex}{ext}'


class UserManager(BaseUserManager):
    # We use email as the login identifier, not username

    def _create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email address is required.')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)  # passing None here sets an unusable password (OAuth users)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        return self._create_user(email, password, **extra_fields)


phone_validator = RegexValidator(
    regex=r'^\+?1?\d{9,15}$',
    message='Enter a valid phone number (e.g. +919876543210).',
)


class User(AbstractBaseUser, PermissionsMixin):
    # Core identity
    email = models.EmailField(unique=True, db_index=True)
    name = models.CharField(max_length=150, blank=True)

    # Profile info
    bio = models.TextField(blank=True)
    phone = models.CharField(max_length=20, blank=True, validators=[phone_validator])

    # Photo: we support either an uploaded file OR an external URL, never both at the same time
    photo = models.ImageField(upload_to=profile_photo_path, blank=True, null=True)
    photo_url = models.URLField(max_length=500, blank=True)

    # Account flags
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_email_verified = models.BooleanField(default=False)  # True for OAuth users automatically

    # Timestamps
    date_joined = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-date_joined']

    def __str__(self):
        return self.email

    @property
    def display_photo(self):
        # Return whichever photo source is available, uploaded file takes priority
        if self.photo:
            return self.photo.url
        if self.photo_url:
            return self.photo_url
        return None

    def get_full_name(self):
        return self.name or self.email

    def get_short_name(self):
        return self.name.split()[0] if self.name else self.email
