from django.shortcuts import render
from historical_data.models import HistoricalData

# Create your views here.
def strategies(request):
    data = HistoricalData.objects.all()
    return render(request, 'strategies.html', {'data':data})