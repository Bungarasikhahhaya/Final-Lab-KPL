from django.shortcuts import render, redirect

from django.contrib.auth.models import User

from django.contrib.auth import (
    authenticate,
    login,
    logout
)

from django.contrib import messages


# ==========================================
# REGISTER
# ==========================================

def register_user(request):

    if request.method == 'POST':

        username = request.POST['username']

        email = request.POST['email']

        password = request.POST['password']

        confirm_password = request.POST['confirm_password']

        # VALIDASI
        if password != confirm_password:

            messages.error(
                request,
                'Konfirmasi password tidak cocok.'
            )

            return redirect('/register/')

        # USERNAME SUDAH ADA
        if User.objects.filter(
            username=username
        ).exists():

            messages.error(
                request,
                'Username sudah digunakan.'
            )

            return redirect('/register/')

        # CREATE USER
        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(
            request,
            'Register berhasil. Silakan login.'
        )

        return redirect('/login/')

    return render(request, 'register.html')


# ==========================================
# LOGIN
# ==========================================

def login_user(request):

    if request.method == 'POST':

        username = request.POST['username']

        password = request.POST['password']

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            messages.success(
                request,
                'Login berhasil.'
            )

            return redirect('/')

        else:

            messages.error(
                request,
                'Username atau password salah.'
            )

            return redirect('/login/')

    return render(request, 'login.html')


# ==========================================
# LOGOUT
# ==========================================

def logout_user(request):

    logout(request)

    messages.success(
        request,
        'Logout berhasil.'
    )

    return redirect('/')