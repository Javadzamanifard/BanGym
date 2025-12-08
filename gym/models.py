from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils.text import slugify
from django.core.exceptions import ValidationError

from accounts.models import CustomUser 

from ckeditor.fields import RichTextField

from django.db import models
from django.utils.translation import gettext_lazy as _
from ckeditor.fields import RichTextField
from django_jalali.db import models as jmodels
from decimal import Decimal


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