from django.shortcuts import render
from .models import Strategies

# Create your views here.
def strategies(request):
    data = Strategies.objects.all()
    return render(request, 'strategies.html', {'data':data})