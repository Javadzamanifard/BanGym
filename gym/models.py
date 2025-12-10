from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils.text import slugify
from django.core.exceptions import ValidationError
from django.conf import settings
from django.utils import timezone

from accounts.models import CustomUser 

from ckeditor.fields import RichTextField

from ckeditor.fields import RichTextField
from django_jalali.db import models as jmodels
from decimal import Decimal
from datetime import timedelta
from jdatetime import date as jdate

from payment.models import Payment


# --- مدل اصلی اطلاعات باشگاه (Singleton) ---
class GymInfo(models.Model):
    name = models.CharField(
        max_length=100,
        default='باشگاه بان',
        verbose_name='نام باشگاه'
    )
    tagline = models.CharField(
        max_length=255,
        blank=True,
        verbose_name='شعار یا تگ‌لاین'
    )
    description = RichTextField(
        verbose_name='توضیحات کامل باشگاه',
        help_text='درباره تاریخچه، امکانات و اهداف باشگاه بنویسید.'
    )
    address = models.CharField(
        max_length=255,
        verbose_name='آدرس کامل'
    )
    phone = models.CharField(
        max_length=15,
        verbose_name='شماره تماس اصلی'
    )
    email = models.EmailField(
        blank=True,
        verbose_name='ایمیل پشتیبانی'
    )
    
    # ساعات کاری
    hours_weekdays = models.CharField(
        max_length=100,
        default='شنبه تا پنجشنبه: ۷ صبح تا ۱۱ شب',
        verbose_name='ساعات کاری روزهای هفته'
    )
    hours_weekend = models.CharField(
        max_length=100,
        default='جمعه: ۱۰ صبح تا ۶ عصر',
        verbose_name='ساعات کاری آخر هفته'
    )
    
    
    class Meta:
        verbose_name = 'اطلاعات عمومی باشگاه'
        verbose_name_plural = 'اطلاعات عمومی باشگاه'
        
    def __str__(self):
        return self.name
    
    def get_main_image(self):
        return self.gallery.filter(is_main=True).first()



class GymImage(models.Model):
    gym_info = models.ForeignKey(
        GymInfo,
        on_delete=models.CASCADE,
        related_name='gallery', # برای دسترسی آسان: gym_info.gallery.all()
        verbose_name='باشگاه مرتبط'
    )
    image = models.ImageField(
        upload_to='gym_gallery/',
        verbose_name='تصویر'
    )
    caption = models.CharField(
        max_length=255,
        blank=True,
        verbose_name='توضیحات تصویر (اختیاری)'
    )
    is_main = models.BooleanField(
        default=False,
        verbose_name='تصویر اصلی برای نمایش'
    )
    
    class Meta:
        verbose_name = 'تصویر گالری'
        verbose_name_plural = 'گالری تصاویر'
        ordering = ['-is_main', 'id']
        
    def __str__(self):
        return f"تصویر گالری {self.id}"



# --- CHOICES ---
class Specialty(models.TextChoices):
    BODYBUILDING = 'BD', _('بدنسازی')
    YOGA = 'YG', _('یوگا')
    CARDIO = 'CR', _('کاردیو')
    NUTRITION = 'NT', _('تغذیه')
    FITNESS = 'FT', _('فیتنس')
    # ... می توانید موارد بیشتری اضافه کنید


class Coach(models.Model):
    user = models.OneToOneField(
        CustomUser, 
        on_delete=models.CASCADE, 
        related_name='coach_profile',
        verbose_name='حساب کاربری'
    )
    specialty = models.CharField(
        max_length=2,
        choices=Specialty.choices,
        default=Specialty.FITNESS,
        verbose_name='تخصص اصلی'
    )
    descriptions = RichTextField()
    hourly_rate = models.DecimalField(
        max_digits=8, 
        decimal_places=0, 
        default=0,
        verbose_name='هزینه ساعتی (تومان)'
    )
    is_available = models.BooleanField(
        default=True, 
        verbose_name='وضعیت فعال بودن'
    )
    average_rating = models.DecimalField(
        max_digits=2, 
        decimal_places=1, 
        default=0.0,
        verbose_name='میانگین امتیاز'
    )
    slug = models.SlugField(
        unique=True, 
        max_length=255, 
        allow_unicode=True,
        verbose_name='اسلاگ آدرس'
    )
    
    def save(self, *args, **kwargs):
        if not self.slug:
            full_name = self.user.fullname or self.user.username
            self.slug = slugify(full_name, allow_unicode=True)
            original_slug = self.slug
            counter = 1
            while Coach.objects.filter(slug=self.slug).exists():
                self.slug = f"{original_slug}-{counter}"
                counter += 1
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.user.get_full_name() or f"Coach {self.user.username}"
    
    
    class Meta:
        verbose_name = 'مربی'
        verbose_name_plural = 'مربیان'


class Plan(models.Model):
    DURATION_CHOICES = [
        (1, '۱ ماهه'),
        (3, '۳ ماهه'),
        (6, '۶ ماهه'),
        (12, '۱ ساله'),
    ]
    DISCOUNT_TYPE_CHOICES = [
        ('percent', 'درصدی'),
        ('fixed', 'مبلغ ثابت'),
    ]
    title = models.CharField(
        max_length=100,
        verbose_name="نام پلن"
    )
    duration = models.PositiveSmallIntegerField(
        choices=DURATION_CHOICES,
        verbose_name="مدت اشتراک (ماه)"
    )
    price = models.DecimalField(
        max_digits=8,
        decimal_places=0,
        verbose_name="قیمت (تومان)"
    )
    discount_type = models.CharField(
        max_length=10,
        choices=DISCOUNT_TYPE_CHOICES,
        blank=True,
        null=True,
        verbose_name="نوع تخفیف"
    )
    discount_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name="مقدار تخفیف (درصد یا تومان)"
    )
    max_users = models.PositiveIntegerField(
        default=1,
        verbose_name="تعداد ورزشکار مجاز"
    )
    
    # description = models.TextField(
    #     blank=True,
    #     null=True,
    #     verbose_name="توضیحات"
    # )
    description = RichTextField(
        blank=True,
        null=True,
        verbose_name="توضیحات"
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="فعال"
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    slug = models.SlugField(
        unique=True,
        blank=True,
        allow_unicode=True
        )
    
    
    class Meta:
        verbose_name = "پلن اشتراک"
        verbose_name_plural = "پلن‌های اشتراک"
        ordering = ['price']
    
    def __str__(self):
        return f"{self.title} - {self.get_duration_display()}"
    
    # ---------------------- VALIDATION ----------------------
    def clean(self):
        """
        اعتبارسنجی برای جلوگیری از تخفیف اشتباه
        """
        if self.discount_type == 'percent':
            if self.discount_value and (self.discount_value < 0 or self.discount_value > 100):
                raise ValidationError("تخفیف درصد باید بین ۰ تا ۱۰۰ باشد.")
        if self.discount_type == 'fixed':
            if self.discount_value and self.discount_value > self.price:
                raise ValidationError("تخفیف مبلغ ثابت نباید بیشتر از قیمت باشد.")
    
    # ---------------------- SAVE ----------------------
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title, allow_unicode=True)
        super().save(*args, **kwargs)
    
    # ---------------------- FINAL PRICE ----------------------
    def get_final_price(self):
        """
        محاسبه قیمت بعد از تخفیف
        """
        original_price = Decimal(self.price)
        if not self.discount_type or not self.discount_value:
            return original_price
        
        if self.discount_type == 'percent':
            discount_amount = original_price * (self.discount_value / Decimal('100'))
            final_price = original_price - discount_amount
        
        elif self.discount_type == 'fixed':
            final_price = original_price - Decimal(self.discount_value)
        
        return max(final_price, Decimal('0'))
    
    def get_active_subscriber_count(self):
        return self.subscriptions.filter(is_active=True).count()
    
    def get_total_subscriber_count(self):
        return self.subscriptions.count()



class Subscription(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='subscriptions',
        verbose_name='کاربر'
    )
    plan = models.ForeignKey(
        Plan,
        on_delete=models.CASCADE,
        related_name='subscriptions',
        verbose_name='پلن اشتراک'
    )
    start_date = jmodels.jDateField(
        verbose_name='تاریخ شروع'
    )
    end_date = jmodels.jDateField(
        verbose_name='تاریخ پایان'
    )
    price_paid = models.DecimalField(
        max_digits=10,
        decimal_places=0,
        verbose_name='مبلغ پرداختی'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='فعال'
    )
    payment = models.ForeignKey(
        Payment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='related_subscriptions',
        verbose_name='پرداخت مرتبط'
    )
    
    created_at = jmodels.jDateTimeField(auto_now_add=True)
    updated_at = jmodels.jDateTimeField(auto_now=True)
    
    
    class Meta:
        verbose_name = 'اشتراک'
        verbose_name_plural = 'اشتراک‌ها'
        ordering = ['-start_date']
    
    def __str__(self):
        return f"{self.user.username} - {self.plan.title}"
    
    def save(self, *args, **kwargs):
        if not self.end_date and self.start_date and self.plan:
            start_jd = self.start_date  
            year = start_jd.year
            month = start_jd.month
            day = start_jd.day
            # محاسبه ماه جدید
            total_months = month + self.plan.duration
            new_year = year + (total_months - 1) // 12
            new_month = ((total_months - 1) % 12) + 1
            # بررسی اینکه آیا روز معتبره (مثلاً 31 اسفند نباشه)
            try:
                self.end_date = jdate(new_year, new_month, day)
            except ValueError:
                # اگر روز وجود نداشت (مثلاً 31 اسفند)، آخر ماه رو در نظر بگیر
                if new_month == 12 and (jdate.isleap(new_year)):
                    max_day = 30  # اسفند کبیسه
                elif new_month == 12:
                    max_day = 29  # اسفند ساده
                elif new_month <= 6:
                    max_day = 31
                else:
                    max_day = 30
                self.end_date = jdate(new_year, new_month, max_day)
        super().save(*args, **kwargs)
    
    def is_currently_active(self):
        from jdatetime import date as jdate
        return self.is_active and self.start_date <= jdate.today() <= self.end_date


class Debtors(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='debtor',
        verbose_name='کاربر'
    )
    last_payment_date = jmodels.jDateField(
        blank=True,
        null=True,
        verbose_name='آخرین تاریخ پرداخت'
    )
    is_vip = models.BooleanField(
        default=False,
        verbose_name='وضعیت VIP'
    )
    overdue_strikes = models.PositiveIntegerField(
        default=0,
        verbose_name='تعداد دفعات دیرکرد بیش از ۷ روز'
    )
    created_at = jmodels.jDateTimeField(auto_now_add=True)
    updated_at = jmodels.jDateTimeField(auto_now=True)
    
    DAILY_FEE = 70000  # تومان
    VIP_THRESHOLD_DAYS = 7  # اگر بدهی بیشتر از 7 روز باشه، VIP 
    VIP_THRESHOLD_COUNTER = 3 #  اگر بدهی بیشتر از 3 بار تکرار شود 
    
    
    class Meta:
        verbose_name = 'بدهکار'
        verbose_name_plural = 'بدهکاران'
    
    def __str__(self):
        return f"{self.user.username} - عضو باشگاه"
    

    def get_debt_days(self):
        """
        تعداد روزهای بدهی
        """
        today = jdate.today()
        if self.last_payment_date:
            base_date = self.last_payment_date
        else:
            base_date = jdate(self.created_at.year, self.created_at.month, self.created_at.day)
        if today < base_date:
            return 0
        return (today - base_date).days
    
    def get_debt_amount(self):
        """مبلغ بدهی را برمی‌گرداند."""
        return self.get_debt_days() * self.DAILY_FEE
    
    def update_overdue_strikes(self, save=True):
        """اگر بدهی از ۷ روز گذشت، یک بار ثبت شود."""
        debt_days = self.get_debt_days()
        if debt_days > self.VIP_THRESHOLD_DAYS:
            self.overdue_strikes += 1
            if save:
                self.save(update_fields=['overdue_strikes'])
            return True
        return False
    
    def is_in_good_standing(self):
        """آیا عضو بدون بدهی است؟"""
        return self.get_debt_days() == 0


class SMSLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    subscription = models.ForeignKey('gym.Subscription', on_delete=models.CASCADE)
    sent_date = jmodels.jDateField(default=jdate.today)
    
    class Meta:
        verbose_name = 'لاگ پیامک'
        verbose_name_plural = 'لاگ پیامک‌ها'
        unique_together = ('user', 'subscription', 'sent_date')


class CoachSessionRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'در انتظار'),
        ('confirmed', 'تأیید شده'),
        ('cancelled', 'لغو شده'),
        ('completed', 'تکمیل شده'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_coach_requests',
        verbose_name='کاربر درخواست‌دهنده'
    )
    coach = models.ForeignKey(
        Coach,
        on_delete=models.CASCADE,
        related_name='coach_session_requests',
        verbose_name='مربی'
    )
    created_at = jmodels.jDateField(auto_now_add=True, verbose_name='تاریخ درخواست')
    status = models.CharField(
        max_length=12,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='وضعیت'
    )
    
    
    class Meta:
        verbose_name = "درخواست جلسه با مربی"
        verbose_name_plural = "درخواست‌های جلسه با مربی"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} → {self.coach.username} ({self.get_status_display()})"