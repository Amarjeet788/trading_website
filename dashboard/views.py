from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import auth
from django.contrib import messages
# Create your views here.
def dashboard(request):
    return render(request, 'dashboard.html')

def register(request):
    if request.method == "POST":
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        password2 = request.POST['password2']
        if password2 != password:
            messages.info(request, 'Password Does not matched')
            return redirect('register')
        if User.objects.filter(email=email).exists():
            messages.info(request, 'Email Already Exists')
            return redirect('register')
        if User.objects.filter(username=username).exists():
            messages.info(request, 'Username Already Exists')
            return redirect('register')
        User.objects.create_user(username=username, email=email, password=password).save()
        return redirect('login')
    return render(request, 'register.html')

def login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = auth.authenticate(username=username, password=password)
        if user is not None:
            auth.login(request, user)
            return redirect('/')
        else:
            messages.info(request, 'Invalid credentials')
            return redirect('login')
    return render(request, 'login.html')

def logout(request):
    auth.logout(request)
    return redirect('login')