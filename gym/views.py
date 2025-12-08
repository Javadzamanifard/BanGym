from django.shortcuts import render, get_object_or_404
from .models import Coach,GymInfo, Plan, Subscription, SMSLog
from django.utils import timezone
from django.core.management.base import BaseCommand
from django.contrib.auth.decorators import login_required

from .services import send_sms
from jdatetime import date as jdate

DAILY_FEE = 70000

def coach_list_view(request):
    """
    نمایش لیست تمام مربیان فعال
    """
    coaches = Coach.objects.filter(is_available=True).order_by('-average_rating')
    
    context = {
        'coaches': coaches,
    }
    return render(request, 'gym/coach_list.html', context)

def coach_detail_view(request, coach_slug):
    """
    نمایش اطلاعات جزئیات یک مربی بر اساس اسلاگ (slug)
    """
    coach = get_object_or_404(Coach, slug=coach_slug)
    
    context = {
        'coach': coach,
    }
    return render(request, 'gym/coach_detail.html', context)


def gym_gallery_view(request):
    gym_info = get_object_or_404(GymInfo, pk=1)  # چون GymInfo سینگلتون هست
    images = gym_info.gallery.all()
    return render(request, 'gym/gallery.html', {
        'gym_info': gym_info,
        'images': images
    })

def plan_list(request):
    plans = Plan.objects.filter(is_active=True).order_by('price')
    return render(request, 'gym/plans.html', {'plans': plans})


def plan_detail(request, slug):
    plan = get_object_or_404(Plan, slug=slug, is_active=True)
    return render(request, 'gym/plan_detail.html', {'plan': plan})


@login_required
def my_subscriptions(request):
    user = request.user
    subscription = (
        Subscription.objects
        .filter(user=user, is_active=True)
        .select_related('plan')
        .order_by('-start_date')
        .first()
    )
    context = {
        'subscription': subscription
    }
    return render(request, 'gym/my_subscription.html', context)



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
                debt_days = -days_diff
                debt_amount = debt_days * DAILY_FEE
                if debt_days <= 7:
                    message = f"⚠️ باشگاه Ban: {debt_days} روز از پایان اشتراک '{sub.plan.title}' شما گذشته. بدهی: {debt_amount:,} تومان"
                else:
                    message = f"❌ باشگاه Ban: بدهی شما بیش از ۷ روز است. اشتراک VIP غیرفعال شد. بدهی: {debt_amount:,} تومان"
            
            # جلوگیری از ارسال پیامک تکراری همان روز
            if message:
                already_sent = SMSLog.objects.filter(
                    user=user, subscription=sub, sent_date=today, message=message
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