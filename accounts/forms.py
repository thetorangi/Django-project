from django import forms
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import User


class RegisterForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Password (min 8 characters)'}),
        min_length=8,
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Confirm password'}),
        label='Confirm password',
    )

    class Meta:
        model = User
        fields = ['email', 'name', 'password']
        widgets = {
            'email': forms.EmailInput(attrs={'placeholder': 'you@example.com'}),
            'name': forms.TextInput(attrs={'placeholder': 'Full name'}),
        }

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def clean_password(self):
        password = self.cleaned_data.get('password')
        if password:
            try:
                validate_password(password)
            except ValidationError as e:
                raise forms.ValidationError(e.messages)
        return password

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password')
        p2 = cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Passwords do not match.')
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class ProfileUpdateForm(forms.ModelForm):
    current_password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={'placeholder': 'Current password'}),
        label='Current password',
    )
    new_password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={'placeholder': 'New password (leave blank to keep current)'}),
        label='New password',
        min_length=8,
    )

    class Meta:
        model = User
        fields = ['name', 'bio', 'phone', 'email', 'photo', 'photo_url']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Full name'}),
            'bio': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Tell us about yourself'}),
            'phone': forms.TextInput(attrs={'placeholder': '+919876543210'}),
            'email': forms.EmailInput(attrs={'placeholder': 'you@example.com'}),
            'photo_url': forms.URLInput(attrs={'placeholder': 'https://example.com/photo.jpg'}),
        }

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        qs = User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('This email is already in use.')
        return email

    def clean(self):
        cleaned = super().clean()
        new_pw = cleaned.get('new_password')
        current_pw = cleaned.get('current_password')

        if new_pw:
            if not self.instance.has_usable_password():
                # OAuth user — never had a password, so just let them set one
                cleaned.pop('current_password', None)
            else:
                # Regular user — must confirm their old password before changing it
                if not current_pw:
                    self.add_error('current_password', 'Enter your current password to set a new one.')
                elif not self.instance.check_password(current_pw):
                    self.add_error('current_password', 'Current password is incorrect.')

        if cleaned.get('photo') and cleaned.get('photo_url'):
            self.add_error('photo_url', 'Provide either a photo file or URL, not both.')

        return cleaned
