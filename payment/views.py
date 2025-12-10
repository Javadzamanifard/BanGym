import requests
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages
from django_jalali.db import models as jmodels
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.db import transaction

from gym.models import Plan, Subscription, SMSLog
from gym.services import send_sms
from jdatetime import date as jdate
from environs import Env
from .models import Payment

env = Env()
env.read_env()  
MERCHANT = env("ZARINPAL_MERCHANT")
REQUEST_URL = env("ZARINPAL_REQUEST_URL")
VERIFY_URL = env("ZARINPAL_VERIFY_URL")
STARTPAY = env("ZARINPAL_STARTPAY")


def start_payment(request, slug):
    if not request.user.is_authenticated:
        messages.error(request, "برای خرید اشتراک باید وارد شوید.")
        return redirect('accounts_login')  
    user = request.user
    plan = get_object_or_404(Plan, slug=slug)
    
    # بررسی اشتراک فعال
    active_subscription = Subscription.objects.filter(
        user=user, 
        is_active=True
    ).exists()
    
    if active_subscription:
        messages.error(request, "شما قبلاً اشتراک فعال دارید.")
        return redirect('gym:my_subscriptions')  
    
    amount = int(plan.get_final_price()) * 10  
    
    req_data = {
        "merchant_id": MERCHANT,
        "amount": amount,
        "callback_url": request.build_absolute_uri(reverse("payment:verify_payment")),
        "description": f"خرید اشتراک {plan.title}",
        "metadata": {
            "email": user.email or "",
            "phone": getattr(user, "phone", "") or ""
        },
    }
    
    try:
        response = requests.post(REQUEST_URL, json=req_data, timeout=10)
        data = response.json()
        
        if data["data"]["code"] == 100:
            authority = data["data"]["authority"]
            payment = Payment.objects.create(
                user=user,
                plan=plan,
                amount=plan.get_final_price(),  # تومان
                tracking_code=f"PAY_{timezone.now().strftime('%Y%m%d_%H%M%S')}_{user.id}",
                gateway='zarinpal',
                status='pending',
                reference_id=authority  
            )
            
            request.session["payment_id"] = str(payment.id)
            request.session["payment_authority"] = authority
            return redirect(f"{STARTPAY}{authority}")
        else:
            messages.error(request, f"خطا در درگاه: {data.get('errors', {}).get('message', 'خطای ناشناخته')}")
            return redirect('gym:list')
            
    except requests.exceptions.RequestException as e:
        messages.error(request, "خطا در اتصال به درگاه پرداخت")
        return redirect('gym:list')
    except Exception as e:
        messages.error(request, "خطا در پردازش درخواست")
        return redirect('gym:list')


@csrf_exempt
def verify(request):
    if request.method != 'GET':
        return HttpResponse('Method not allowed', status=405)
    
    user = request.user
    authority = request.GET.get("Authority")
    status = request.GET.get("Status")
    
    if status != "OK":
        payment_id = request.session.get("payment_id")
        if payment_id:
            try:
                payment = Payment.objects.get(id=payment_id)
                payment.status = 'canceled'
                payment.save()
            except Payment.DoesNotExist:
                pass
        
        messages.error(request, "پرداخت توسط کاربر لغو شد")
        return render(request, "payment/error.html", {"message": "پرداخت توسط کاربر لغو شد"})
    
    # بررسی پرداخت در دیتابیس
    payment_id = request.session.get("payment_id")
    if not payment_id:
        messages.error(request, "اطلاعات پرداخت یافت نشد")
        return render(request, "payment/error.html", {"message": "اطلاعات پرداخت نامعتبر است"})
    
    try:
        payment = Payment.objects.get(id=payment_id)
        plan = payment.plan
    except Payment.DoesNotExist:
        messages.error(request, "پرداخت یافت نشد")
        return render(request, "payment/error.html", {"message": "پرداخت یافت نشد"})
    
    # تأیید پرداخت در زرین‌پال
    amount = int(payment.plan.get_final_price()) * 10  # ریال
    
    verify_data = {
        "merchant_id": MERCHANT,
        "amount": amount,
        "authority": authority,
    }
    
    try:
        response = requests.post(VERIFY_URL, json=verify_data, timeout=10)
        data = response.json()
        
        if data["data"]["code"] == 100:
            # تأیید موفق - ایجاد اشتراک
            with transaction.atomic():  # اطمینان از اتمام عملیات
                # به‌روزرسانی پرداخت
                payment.status = 'completed'
                payment.reference_id = data['data']['ref_id']
                payment.save()
                
                # ایجاد اشتراک
                today = jdate.today()
                subscription = Subscription.objects.create(
                    user=payment.user,
                    plan=payment.plan,
                    start_date=today,
                    price_paid=payment.plan.get_final_price(),
                    is_active=True,
                    payment=payment  # اتصال به پرداخت
                )
                
                # ارسال پیامک
                phone = getattr(payment.user, "phone", None)
                if phone:
                    message = f"🏋️‍♂️ اشتراک '{plan.title}' شما با موفقیت فعال شد. پایان اشتراک: {subscription.end_date}"
                    send_sms(phone, message)
                    
                    # لاگ پیامک
                    SMSLog.objects.create(
                        user=payment.user, 
                        subscription=subscription, 
                        sent_date=today
                    )
                
                # پاک کردن سشن
                if "payment_id" in request.session:
                    del request.session["payment_id"]
                if "payment_authority" in request.session:
                    del request.session["payment_authority"]
                
                return render(request, "payment/success.html", {
                    "plan": plan, 
                    "ref_id": data["data"]["ref_id"],
                    "subscription": subscription
                })
        
        else:
            # تأیید ناموفق
            payment.status = 'failed'
            payment.save()
            messages.error(request, "پرداخت ناموفق بود")
            return render(request, "payment/error.html", {
                "message": f"خطا در تأیید: {data.get('errors', {}).get('message', 'خطای ناشناخته')}"
            })
    
    except requests.exceptions.RequestException as e:
        payment.status = 'failed'
        payment.save()
        messages.error(request, "خطا در تأیید پرداخت از سمت درگاه")
        return render(request, "payment/error.html", {"message": "خطا در تأیید پرداخت"})
    
    except Exception as e:
        payment.status = 'failed'
        payment.save()
        messages.error(request, "خطای سیستمی رخ داد")
        return render(request, "payment/error.html", {"message": "خطای سیستمی رخ داد"})