from .models import Subscription
from .management.commands.send_subscription_sms import Command

def send_subscription_sms_job():
    command = Command()
    command.handle()
