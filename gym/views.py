from django.shortcuts import render, get_object_or_404, redirect

from accounts.models import CustomUser
from .models import Coach,GymInfo, Plan, Subscription, SMSLog, CoachSessionRequest
from django.contrib.auth.decorators import login_required
from django.contrib import messages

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


@login_required
def request_coach_session(request, coach_slug):
    coach = get_object_or_404(Coach, slug=coach_slug)
    
    # جلوگیری از درخواست تکراری در حالت pending
    existing = CoachSessionRequest.objects.filter(
        user=request.user,
        coach=coach,
        status='pending'
    ).exists()
    
    if existing:
        messages.warning(request, "شما قبلاً درخواست داده‌اید و هنوز پاسخ داده نشده است.")
    else:
        CoachSessionRequest.objects.create(user=request.user, coach=coach)
        messages.success(request, "درخواست شما ارسال شد. مربی به زودی با شما تماس می‌گیرد.")
    
    return redirect('pages:home')


from django.core.exceptions import ObjectDoesNotExist
@login_required
def coach_requests(request):
    try:
        current_coach = request.user.coach_profile  # استفاده از related_name در OneToOneField
    except ObjectDoesNotExist:
        messages.error(request, "شما به عنوان مربی شناخته نمی‌شوید.")
        return redirect('pages:home')
    requests = current_coach.coach_session_requests.select_related('user').order_by('-created_at')
    
    return render(request, 'gym/coach_requests.html', {'requests': requests})