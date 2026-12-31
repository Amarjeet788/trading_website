from django.shortcuts import render, redirect
from .models import Strategies
from .execution_engine import engine

# Create your views here.
def strategies(request):
    data = Strategies.objects.all()
    return render(request, 'strategies.html', {'data':data})

def report(request):
    strategy_name = request.GET.get('strategy_name') 
    match strategy_name:
        case 'supertrend':
            records = []
            report = engine.supertrend()
            for i, row in report.iterrows():
                record = [i]
                record += [value for value in row.values]
                records.append(record)
            return render(request, 'report.html', {'report':records})
    return redirect('strategies')