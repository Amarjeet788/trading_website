from django.shortcuts import render, redirect
from .models import Strategies
from .execution_engine import engine, analyse_trades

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
            perfomance_report = analyse_trades.analyze_trades(report)
            for i, row in report.iterrows():
                record = [i]
                record += [value for value in row.values]
                records.append(record)
            return render(request, 'report.html', {'report':records, 'performance_report':perfomance_report})
    return redirect('strategies')