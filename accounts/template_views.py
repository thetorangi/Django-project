import logging

from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods

from .models import User
from .forms import RegisterForm, ProfileUpdateForm

logger = logging.getLogger(__name__)


@require_http_methods(['GET', 'POST'])
def register_view(request):
    if request.user.is_authenticated:
        return redirect('profile')

    form = RegisterForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.save()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            logger.info('New user registered via UI: %s', user.email)
            messages.success(request, 'Account created successfully!')
            return redirect('profile')

    return render(request, 'accounts/register.html', {'form': form})


@require_http_methods(['GET', 'POST'])
def login_view(request):
    if request.user.is_authenticated:
        return redirect('profile')

    if request.method == 'POST':
        email = request.POST.get('email', '').lower()
        password = request.POST.get('password', '')
        user = authenticate(request, email=email, password=password)

        if user:
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            logger.info('User logged in via UI: %s', user.email)
            next_url = request.GET.get('next', 'profile')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid email or password.')

    return render(request, 'accounts/login.html')


@require_http_methods(['POST', 'GET'])
def logout_view(request):
    if request.user.is_authenticated:
        logger.info('User logged out via UI: %s', request.user.email)
        logout(request)
    return redirect('login')


@login_required
@require_http_methods(['GET', 'POST'])
def profile_view(request):
    user = request.user
    form = ProfileUpdateForm(instance=user)

    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            updated_user = form.save(commit=False)

            # If a new password was provided, set it now.
            # form.clean() already handled the has_usable_password guard,
            # so we don't need to repeat that check here.
            new_password = form.cleaned_data.get('new_password')
            if new_password:
                updated_user.set_password(new_password)

            # Clear whichever photo source isn't being used
            if form.cleaned_data.get('photo'):
                updated_user.photo_url = ''
            elif form.cleaned_data.get('photo_url'):
                updated_user.photo = None

            updated_user.save()
            logger.info('Profile updated via UI: %s', user.email)
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
        else:
            messages.error(request, 'Please correct the errors below.')

    return render(request, 'accounts/profile.html', {
        'user': user,
        'form': form,
    })
