import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'stockalert.settings')

app = Celery('stockalert')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

# Configuration des tâches périodiques
app.conf.beat_schedule = {
    'fetch-daily-bars-at-22h': {
        'task': 'apps.market_data.tasks.fetch_daily_bars_task',
        'schedule': crontab(hour=22, minute=0),  # 22h00 UTC
    },
    'compute-metrics-at-22h30': {
        'task': 'apps.indicators.tasks.compute_metrics_task',
        'schedule': crontab(hour=22, minute=30),  # 22h30 UTC
    },
    'check-scheduled-alerts-every-minute': {
        'task': 'apps.alerts.tasks.check_and_send_scheduled_alerts_task',
        'schedule': crontab(minute='*/1'),  # Chaque minute
    },
}

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
