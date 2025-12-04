from django.shortcuts import render, redirect
from django.contrib import messages 

from .forms import CustomSignupForm

from accounts.models import CustomUser

from django.utils import timezone

from django.contrib.auth import login

def custom_signup_view(request):
    if request.method == 'POST':
        form = CustomSignupForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            email = form.cleaned_data.get('email')
            phone = form.cleaned_data.get('phone')
            password = form.cleaned_data.get('password1')
            if CustomUser.objects.filter(phone=phone).exists():
                messages.error(request, 'این شماره قبلاً ثبت شده است!')
                return redirect('account_login')
            user = CustomUser.objects.create_user(  
                                                    username=username,
                                                    email = email,
                                                    phone=phone, 
                                                    password=password)
            user.save()
            otp = user.otp_generator()
            request.session['phone'] = phone
            request.session['enter_otp'] = 0
            from .services import send_otp_code
            send_otp_code(phone, otp)
            return redirect('accounts:verify_otp')
        else:
            print('Form is not valid')
    else:
        form = CustomSignupForm()
    context = {
        'form' : form,
    }
    return render(request, 'accounts/signup.html', context=context)


def verify_otp_view(request):
    MAX_ENTER_OTP = 3
    phone = request.session.get('phone')
    if not phone:
        return redirect('accounts:custom_signup')
    
    try:
        user = CustomUser.objects.get(phone=phone)
    except CustomUser.DoesNotExist:
        messages.error(request, 'کاربری با این شماره پیدا نشد!')
        return redirect('accounts:custom_signup')
    # بررسی معتبر بودن OTP و انقضا
    if not user.otp_code or not user.otp_expiry or user.otp_expiry < timezone.now():
        messages.error(request, 'کد منقضی شده است، دوباره تلاش کنید!')
        return redirect('accounts:resend_otp')
    request.session['enter_otp'] = request.session.get('enter_otp', 0)
    if request.method == 'POST':
        otp = request.POST.get('otp')
        request.session['enter_otp'] += 1
        if request.session['enter_otp'] > MAX_ENTER_OTP:
            messages.error(request, 'تعداد تلاش‌ها بیشتر از حد مجاز است!')
            return redirect('accounts:resend_otp')
            # return redirect('accounts:custom_signup')
        if otp == user.otp_code:
            user.is_phone_verified = True
            user.otp_code = None
            user.otp_expiry = None
            user.save()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            # پاک کردن session
            request.session.pop('phone', None)
            request.session.pop('enter_otp', 0)
            # بدون login
            return redirect('pages:home')
        
        messages.error(request, 'کد صحیح را وارد نمایید!')
    
    return render(request, 'accounts/verify_otp.html')


def resend_otp_view(request):
    phone = request.session.get('phone')
    if not phone:
        messages.error(request, 'لطفاً فرآیند ثبت نام را از ابتدا شروع کنید.')
        return redirect('accounts:custom_signup')
    try:
        user = CustomUser.objects.get(phone=phone)
    except CustomUser.DoesNotExist:
        messages.error(request, 'کاربر نامعتبر.')
        return redirect('accounts:custom_signup')
    
    if user.otp_expiry and user.otp_expiry > timezone.now():
        minutes_left = (user.otp_expiry - timezone.now()).seconds // 60
        messages.warning(request, f"لطفاً صبر کنید. کد جدید تنها {minutes_left} دقیقه دیگر قابل ارسال است.")
        return redirect('accounts:verify_otp')
    
    otp = user.otp_generator() 
    from .services import send_otp_code 
    success = send_otp_code(phone, otp)
    if success:
        request.session['enter_otp'] = 0 
        messages.success(request, f'کد تایید جدید به شماره {phone} ارسال شد.')
    else:
        messages.error(request, 'متأسفانه، در ارسال پیامک خطایی رخ داد. لطفا دوباره تلاش کنید.')
        
    return redirect('accounts:verify_otp')