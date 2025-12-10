from django.db import models
from django.conf import settings
from django_jalali.db import models as jmodels
from decimal import Decimal
import uuid


class Payment(models.Model):
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'در انتظار پرداخت'),
        ('processing', 'در حال پردازش'),
        ('completed', 'موفق'),
        ('failed', 'ناموفق'),
        ('canceled', 'لغو شده'),
        ('refunded', 'برگشت وجه'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name='کاربر'
    )
    subscription = models.ForeignKey(
        'gym.Subscription',  
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payments',
        verbose_name='اشتراک مرتبط'
    )
    plan = models.ForeignKey(
        'gym.Plan',
        on_delete=models.PROTECT,
        related_name='payments',
        verbose_name='پلن خریداری شده'
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        verbose_name='مبلغ پرداختی (تومان)'
    )
    tracking_code = models.CharField(
        max_length=100,
        unique=True,
        verbose_name='کد پیگیری'
    )
    gateway = models.CharField(
        max_length=50,
        default='zarinpal',  # یا idpay یا هر درگاه دیگر
        verbose_name='درگاه پرداخت'
    )
    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default='pending',
        verbose_name='وضعیت پرداخت'
    )
    reference_id = models.CharField(
        max_length=255,
        blank=True,
        verbose_name='شناسه مرجع (از درگاه)'
    )
    created_at = jmodels.jDateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = jmodels.jDateTimeField(auto_now=True, verbose_name='تاریخ به‌روزرسانی')
    paid_at = jmodels.jDateTimeField(null=True, blank=True, verbose_name='تاریخ پرداخت')
    
    class Meta:
        verbose_name = 'پرداخت'
        verbose_name_plural = 'پرداخت‌ها'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"پرداخت {self.tracking_code} - {self.user.username} - {self.amount} تومان"
    
    def mark_as_completed(self, reference_id=None):
        """علامت‌گذاری پرداخت به عنوان موفق"""
        self.status = 'completed'
        self.paid_at = jmodels.jdatetime.now()
        if reference_id:
            self.reference_id = reference_id
        self.save()
        
        # فعال کردن اشتراک
        if self.subscription:
            self.subscription.is_active = True
            self.subscription.save()
    
    def mark_as_failed(self):
        """علامت‌گذاری پرداخت به عنوان ناموفق"""
        self.status = 'failed'
        self.save()


class Transaction(models.Model):
    """
    مدلی برای ثبت تمام تراکنش‌های مالی (پرداخت، برگشت وجه و غیره)
    """
    transaction_type = models.CharField(
        max_length=20,
        choices=[
            ('payment', 'پرداخت'),
            ('refund', 'برگشت وجه'),
            ('discount', 'تخفیف'),
            ('fee', 'کارمزد'),
        ],
        verbose_name='نوع تراکنش'
    )
    payment = models.ForeignKey(
        Payment,
        on_delete=models.CASCADE,
        related_name='transactions',
        verbose_name='پرداخت مرتبط'
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        verbose_name='مبلغ (تومان)'
    )
    description = models.TextField(blank=True, verbose_name='توضیحات')
    created_at = jmodels.jDateTimeField(auto_now_add=True, verbose_name='تاریخ')
    
    class Meta:
        verbose_name = 'تراکنش'
        verbose_name_plural = 'تراکنش‌ها'
        ordering = ['-created_at']
