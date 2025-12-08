from django.core.management import call_command

def send_subscription_sms_job():
    from django.core.management import call_command
    call_command('send_subscription_sms')
