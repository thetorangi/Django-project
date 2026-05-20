import re
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed

from .models import User


def _validate_phone(value):
    if value and not re.match(r'^\+?1?\d{9,15}$', value):
        raise serializers.ValidationError(
            'Enter a valid phone number in E.164 format (e.g. +919876543210).'
        )
    return value


# --- Registration ---

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        style={'input_type': 'password'},
    )
    password2 = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
        label='Confirm password',
    )

    class Meta:
        model = User
        fields = ['email', 'name', 'password', 'password2']

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('An account with this email already exists.')
        return value.lower()

    def validate_password(self, value):
        validate_password(value)
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs.pop('password2'):
            raise serializers.ValidationError({'password2': 'Passwords do not match.'})
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


# --- Login ---

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})

    def validate(self, attrs):
        email = attrs.get('email', '').lower()
        password = attrs.get('password')

        user = authenticate(request=self.context.get('request'), email=email, password=password)
        if not user:
            raise AuthenticationFailed('Invalid email or password.')
        if not user.is_active:
            raise AuthenticationFailed('This account has been deactivated.')

        attrs['user'] = user
        return attrs


# --- Profile read ---

class UserProfileSerializer(serializers.ModelSerializer):
    display_photo = serializers.ReadOnlyField()

    class Meta:
        model = User
        fields = [
            'id', 'email', 'name', 'bio', 'phone',
            'photo', 'photo_url', 'display_photo',
            'is_email_verified', 'date_joined', 'updated_at',
        ]
        read_only_fields = ['id', 'is_email_verified', 'date_joined', 'updated_at', 'display_photo']
        extra_kwargs = {
            'photo': {'use_url': True},
        }


# --- Profile update (PATCH) ---

class ProfileUpdateSerializer(serializers.ModelSerializer):
    """
    Handles partial profile updates.
    Password change is a separate sub-action that requires the old password —
    except for OAuth users who never had one, they can set one freely.
    """
    current_password = serializers.CharField(
        write_only=True, required=False, style={'input_type': 'password'}
    )
    new_password = serializers.CharField(
        write_only=True, required=False, min_length=8, style={'input_type': 'password'}
    )

    class Meta:
        model = User
        fields = ['name', 'bio', 'phone', 'email', 'photo', 'photo_url',
                  'current_password', 'new_password']

    def validate_email(self, value):
        value = value.lower()
        qs = User.objects.filter(email__iexact=value).exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError('This email is already in use.')
        return value

    def validate_phone(self, value):
        return _validate_phone(value)

    def validate(self, attrs):
        new_pw = attrs.get('new_password')
        current_pw = attrs.get('current_password')

        if new_pw:
            if not self.instance.has_usable_password():
                # OAuth user — no password was ever set, let them create one freely
                attrs.pop('current_password', None)
            else:
                # Regular user — must verify their old password first
                if not current_pw:
                    raise serializers.ValidationError(
                        {'current_password': 'Current password is required to set a new password.'}
                    )
                if not self.instance.check_password(current_pw):
                    raise serializers.ValidationError(
                        {'current_password': 'Current password is incorrect.'}
                    )
            validate_password(new_pw, self.instance)

        # Don't allow both photo file and photo URL at the same time
        if attrs.get('photo') and attrs.get('photo_url'):
            raise serializers.ValidationError(
                {'photo_url': 'Provide either a photo file or a photo URL, not both.'}
            )

        return attrs

    def update(self, instance, validated_data):
        # Pop password fields — they're not model fields
        validated_data.pop('current_password', None)
        new_pw = validated_data.pop('new_password', None)

        # Clear the opposite photo source when one is being set
        if 'photo' in validated_data and validated_data['photo']:
            instance.photo_url = ''
        if 'photo_url' in validated_data and validated_data['photo_url']:
            instance.photo = None

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if new_pw:
            instance.set_password(new_pw)

        instance.save()
        return instance


# --- Token response shape (used only for Swagger docs) ---

class TokenResponseSerializer(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField()
    user = UserProfileSerializer()
