from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from apps.core.models import Symbol, Scenario, Alert, JobLog

@login_required
def dashboard_view(request):
    """Page principale du dashboard"""
    context = {
        'total_symbols': Symbol.objects.filter(is_active=True).count(),
        'total_scenarios': Scenario.objects.count(),
        'alerts_today': Alert.objects.filter(date=timezone.now().date()).count(),
        'recent_logs': JobLog.objects.all()[:20],
    }
    return render(request, 'dashboard/index.html', context)


@login_required
def action_fetch_bars(request):
    """Action: Lancer la collecte des données"""
    if request.method == 'POST':
        from apps.market_data.tasks import fetch_daily_bars_task
        fetch_daily_bars_task.delay()
        messages.success(request, "✅ Collecte des données lancée en arrière-plan")
    return redirect('dashboard')


@login_required
def action_compute_metrics(request):
    """Action: Lancer le calcul des métriques"""
    if request.method == 'POST':
        from apps.indicators.tasks import compute_metrics_task
        full_recompute = request.POST.get('full_recompute') == 'on'
        compute_metrics_task.delay(full_recompute=full_recompute)
        
        msg = "✅ Recalcul complet lancé" if full_recompute else "✅ Calcul incrémental lancé"
        messages.success(request, msg)
    return redirect('dashboard')


@login_required
def action_send_alerts(request):
    """Action: Envoyer les alertes manuellement"""
    if request.method == 'POST':
        from apps.alerts.tasks import send_daily_alerts_task
        send_daily_alerts_task.delay()
        messages.success(request, "✅ Envoi des alertes lancé")
    return redirect('dashboard')
