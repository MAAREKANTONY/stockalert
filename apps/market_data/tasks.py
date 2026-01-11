from celery import shared_task
from apps.core.models import Symbol, JobLog

@shared_task
def fetch_daily_bars_task():
    """
    Tâche de collecte des données Twelve Data
    TODO: Implémenter le service TwelveData complet
    """
    JobLog.log('fetch_daily_bars', 'INFO', 'Démarrage de la collecte Twelve Data')
    
    try:
        symbols = Symbol.objects.filter(is_active=True)
        count = symbols.count()
        
        JobLog.log('fetch_daily_bars', 'INFO', f'{count} tickers à collecter')
        
        # TODO: Boucle sur chaque symbol et appel API Twelve Data
        # Voir les messages précédents pour l'implémentation complète
        
        JobLog.log('fetch_daily_bars', 'INFO', 'Collecte terminée avec succès')
        return {'status': 'ok', 'symbols_count': count}
        
    except Exception as e:
        JobLog.log('fetch_daily_bars', 'ERROR', f'Erreur: {str(e)}')
        raise
