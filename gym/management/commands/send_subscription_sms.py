from django.core.management.base import BaseCommand

from jdatetime import date as jdate

from gym.models import Subscription, Debtors, SMSLog
from gym.services import send_sms

DAILY_FEE = 70000 


class Command(BaseCommand):
    help = 'ارسال پیامک هوشمند به کاربران بر اساس وضعیت اشتراک و بدهی'
    def handle(self, *args, **options):
        today = jdate.today()
        active_subs = Subscription.objects.select_related('plan', 'user').filter(is_active=True)
        for sub in active_subs:
            user = sub.user
            phone = getattr(user, 'phone', None)
            if not phone:
                self.stdout.write(f"کاربر {user.username} شماره ندارد، ارسال نشد.")
                continue
            # محاسبه تعداد روز تا پایان اشتراک
            days_diff = (sub.end_date - today).days
            message = ""
            # پیام‌های پیش از پایان اشتراک
            if days_diff == 7:
                message = f"🏋️‍♂️ باشگاه Ban: ۷ روز تا پایان اشتراک '{sub.plan.title}' شما باقی مانده است."
            elif days_diff == 3:
                message = f"🏋️‍♂️ باشگاه Ban: ۳ روز تا پایان اشتراک '{sub.plan.title}' شما باقی مانده است."
            elif days_diff == 1:
                message = f"🏋️‍♂️ باشگاه Ban: فردا آخرین روز اشتراک '{sub.plan.title}' شماست."
            elif days_diff == 0:
                message = f"🏋️‍♂️ باشگاه Ban: امروز آخرین روز اشتراک '{sub.plan.title}' شماست."
            # پیام‌های پس از پایان اشتراک
            elif days_diff < 0:
                debtor, created = Debtors.objects.get_or_create(user=user)
                debt_days = -days_diff
                debt_amount = debt_days * DAILY_FEE
                if debt_days <= 7:
                    message = f"⚠️ باشگاه Ban: {debt_days} روز از پایان اشتراک '{sub.plan.title}' شما گذشته. بدهی: {debt_amount:,} تومان"
                    sub.is_active = False
                    sub.save(update_fields=['is_active'])
                    debtor.update_overdue_strikes()
                else:
                    message = f"❌ باشگاه Ban: بدهی شما بیش از ۷ روز است. اشتراک VIP غیرفعال شد. بدهی: {debt_amount:,} تومان"
            
            # جلوگیری از ارسال پیامک تکراری همان روز
            if message:
                already_sent = SMSLog.objects.filter(
                    user=user, subscription=sub, sent_date=today, 
                ).exists()
                if already_sent:
                    self.stdout.write(f"پیامک قبلاً برای {user.username} ارسال شده، رد شد.")
                    continue
                
                # ارسال پیامک
                success = send_sms(phone, message)
                if success:
                    self.stdout.write(f"✅ پیامک ارسال شد به {phone} ({user.username})")
                    # ثبت لاگ پیامک
                    SMSLog.objects.create(user=user, subscription=sub, message=message)
                else:
                    self.stdout.write(f"❌ خطا در ارسال به {phone} ({user.username})")