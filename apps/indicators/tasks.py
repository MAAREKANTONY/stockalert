from celery import shared_task
from apps.core.models import Scenario, Symbol, JobLog

@shared_task
def compute_metrics_task(scenario_id=None, full_recompute=False):
    """
    Tâche de calcul des métriques
    TODO: Implémenter le MetricsCalculator complet
    """
    JobLog.log('compute_metrics', 'INFO', 'Démarrage du calcul des métriques')
    
    try:
        if scenario_id:
            scenarios = [Scenario.objects.get(id=scenario_id)]
        else:
            scenarios = Scenario.objects.filter(is_default=True)
        
        if not scenarios:
            scenarios = Scenario.objects.all()
        
        total_computed = 0
        
        for scenario in scenarios:
            JobLog.log('compute_metrics', 'INFO', f'Calcul pour scénario: {scenario.name}')
            
            symbols = scenario.symbols.filter(is_active=True)
            
            for symbol in symbols:
                # TODO: Appeler MetricsCalculator
                total_computed += 1
        
        JobLog.log('compute_metrics', 'INFO', f'Calcul terminé: {total_computed} métriques')
        return {'status': 'ok', 'total_computed': total_computed}
        
    except Exception as e:
        JobLog.log('compute_metrics', 'ERROR', f'Erreur: {str(e)}')
        raise
