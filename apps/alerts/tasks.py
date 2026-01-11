from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone
from apps.core.models import EmailSettings, Alert, DailyMetric, JobLog

@shared_task
def send_daily_alerts_task():
    """Envoi du résumé quotidien des alertes"""
    try:
        email_config = EmailSettings.get_solo()
        
        if not email_config.from_email or not email_config.recipients:
            JobLog.log('send_alerts', 'WARNING', 'Configuration email incomplète')
            return
        
        today = timezone.now().date()
        alerts = Alert.objects.filter(date=today).select_related('symbol', 'scenario')
        
        if not alerts.exists():
            JobLog.log('send_alerts', 'INFO', 'Aucune alerte aujourd\'hui')
            return
        
        # Construire l'email
        subject = f"Alertes Finance Momet - {today.strftime('%d/%m/%Y')}"
        
        body_lines = [
            f"Alertes du {today.strftime('%d/%m/%Y')}",
            "=" * 50,
            ""
        ]
        
        for alert in alerts:
            # Récupérer ratio_P et amp_h
            metric = DailyMetric.objects.filter(
                symbol=alert.symbol,
                scenario=alert.scenario,
                date=today
            ).first()
            
            ratio_P = f"{metric.ratio_P:.2f}%" if metric and metric.ratio_P else "N/A"
            amp_h = f"{metric.amp_h:.2f}%" if metric and metric.amp_h else "N/A"
            
            body_lines.append(
                f"{alert.symbol.code} ({alert.scenario.name}): "
                f"{alert.alert_codes} | "
                f"ratio_P={ratio_P}, amp_h={amp_h}"
            )
        
        body = "\n".join(body_lines)
        
        # Envoyer l'email
        send_mail(
            subject,
            body,
            email_config.from_email,
            email_config.get_recipients_list(),
            fail_silently=False,
        )
        
        JobLog.log('send_alerts', 'INFO', 
                  f'{alerts.count()} alertes envoyées à {len(email_config.get_recipients_list())} destinataires')
        
        return {'status': 'ok', 'alerts_sent': alerts.count()}
        
    except Exception as e:
        JobLog.log('send_alerts', 'ERROR', f'Échec de l\'envoi: {str(e)}')
        raise


@shared_task
def check_and_send_scheduled_alerts_task():
    """Vérification minute par minute pour l'envoi planifié"""
    try:
        email_config = EmailSettings.get_solo()
        now = timezone.now()
        
        # Vérifier si on est à l'heure configurée
        if now.hour == email_config.send_hour and now.minute == email_config.send_minute:
            JobLog.log('send_alerts', 'INFO', 'Déclenchement de l\'envoi planifié')
            send_daily_alerts_task.delay()
    
    except Exception as e:
        JobLog.log('send_alerts', 'ERROR', f'Erreur de vérification: {str(e)}')
