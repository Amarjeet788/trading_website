from django.shortcuts import render
from .models import HistoricalData

# Create your views here.
def show_data(request):
    data = HistoricalData.objects.all()
    return render(request, 'show_data.html', {'data':data})
