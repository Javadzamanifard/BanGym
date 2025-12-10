from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from django.urls import reverse
from django.utils.safestring import mark_safe

from .models import Payment, Transaction


class TransactionInline(admin.TabularInline):
    model = Transaction
    extra = 0
    readonly_fields = ('created_at', 'transaction_type_display')
    fields = ('transaction_type_display', 'amount', 'description', 'created_at')
    
    def transaction_type_display(self, obj):
        if obj.transaction_type == 'payment':
            return format_html('<span style="color: #28a745;">✅ {}</span>', obj.get_transaction_type_display())
        elif obj.transaction_type == 'refund':
            return format_html('<span style="color: #dc3545;">↩️ {}</span>', obj.get_transaction_type_display())
        elif obj.transaction_type == 'discount':
            return format_html('<span style="color: #ffc107;">🏷️ {}</span>', obj.get_transaction_type_display())
        elif obj.transaction_type == 'fee':
            return format_html('<span style="color: #6f42c1;">💰 {}</span>', obj.get_transaction_type_display())
        return obj.get_transaction_type_display()
    transaction_type_display.short_description = 'نوع تراکنش'


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        'get_tracking_code',
        'user_display',
        'plan_display',
        'amount_display',
        'status_display',
        'gateway',
        'created_at',
        'paid_at',
        'get_subscription_link'
    )
    
    list_filter = (
        'status',
        'gateway',
        'created_at',
        'paid_at'
    )
    
    search_fields = (
        'tracking_code',
        'reference_id',
        'user__username',
        'user__email',
        'user__fullname'
    )
    
    readonly_fields = (
        'id',
        'tracking_code',
        'created_at',
        'updated_at',
        'paid_at'
    )
    
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('id', 'tracking_code', 'status', 'gateway')
        }),
        ('اطلاعات کاربر و پلن', {
            'fields': ('user', 'plan')
        }),
        ('مبلغ و زمان', {
            'fields': ('amount', 'created_at', 'updated_at', 'paid_at')
        }),
        ('اطلاعات درگاه', {
            'fields': ('reference_id',),
            'classes': ('collapse',)
        }),
        ('اشتراک مرتبط', {
            'fields': ('subscription',)
        })
    )
    
    inlines = [TransactionInline]
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'plan', 'subscription')
    
    def get_tracking_code(self, obj):
        return format_html(
            '<code style="background-color: #f8f9fa; padding: 2px 6px; border-radius: 3px; font-family: monospace;">{}</code>',
            obj.tracking_code
        )
    get_tracking_code.short_description = 'کد پیگیری'
    get_tracking_code.admin_order_field = 'tracking_code'
    
    def user_display(self, obj):
        if obj.user:
            user_url = reverse('admin:accounts_customuser_change', args=[obj.user.id])
            return format_html(
                '<a href="{}">{}</a><br><small>{}</small>',
                user_url,
                obj.user.get_full_name() or obj.user.username,
                obj.user.email or ''
            )
        return '-'
    user_display.short_description = 'کاربر'
    
    def plan_display(self, obj):
        if obj.plan:
            plan_url = reverse('admin:gym_plan_change', args=[obj.plan.id])
            return format_html(
                '<a href="{}">{}</a><br><small style="color: #6c757d;">{} تومان</small>',
                plan_url,
                obj.plan.title,
                obj.plan.get_final_price()
            )
        return '-'
    plan_display.short_description = 'پلن'
    
    def amount_display(self, obj):
        return format_html(
            '<span style="color: #28a745; font-weight: bold;">{:,} تومان</span>',
            obj.amount
        )
    amount_display.short_description = 'مبلغ'
    amount_display.admin_order_field = 'amount'
    
    def status_display(self, obj):
        if obj.status == 'completed':
            return format_html(
                '<span class="status status-completed" style="background-color: #d4edda; color: #155724; padding: 3px 8px; border-radius: 12px; font-size: 12px;">✅ {}</span>',
                obj.get_status_display()
            )
        elif obj.status == 'failed':
            return format_html(
                '<span class="status status-failed" style="background-color: #f8d7da; color: #721c24; padding: 3px 8px; border-radius: 12px; font-size: 12px;">❌ {}</span>',
                obj.get_status_display()
            )
        elif obj.status == 'pending':
            return format_html(
                '<span class="status status-pending" style="background-color: #fff3cd; color: #856404; padding: 3px 8px; border-radius: 12px; font-size: 12px;">⏳ {}</span>',
                obj.get_status_display()
            )
        elif obj.status == 'canceled':
            return format_html(
                '<span class="status status-canceled" style="background-color: #e2e3e5; color: #6c757d; padding: 3px 8px; border-radius: 12px; font-size: 12px;">🚫 {}</span>',
                obj.get_status_display()
            )
        else:
            return obj.get_status_display()
    status_display.short_description = 'وضعیت'
    status_display.admin_order_field = 'status'
    
    def get_subscription_link(self, obj):
        if obj.related_subscriptions.exists():
            sub = obj.related_subscriptions.first()
            sub_url = reverse('admin:gym_subscription_change', args=[sub.id])
            return format_html(
                '<a href="{}" target="_blank">مشاهده اشتراک</a>',
                sub_url
            )
        elif obj.subscription:
            sub_url = reverse('admin:gym_subscription_change', args=[obj.subscription.id])
            return format_html(
                '<a href="{}" target="_blank">مشاهده اشتراک</a>',
                sub_url
            )
        return '-'
    get_subscription_link.short_description = 'اشتراک'
    
    # اکشن‌های سفارشی
    actions = ['mark_as_completed', 'mark_as_failed', 'mark_as_canceled']
    
    def mark_as_completed(self, request, queryset):
        updated = 0
        for payment in queryset:
            if payment.status in ['pending', 'processing']:
                payment.status = 'completed'
                payment.paid_at = timezone.now()
                payment.save()
                updated += 1
                
                # فعال کردن اشتراک مرتبط
                if payment.subscription:
                    payment.subscription.is_active = True
                    payment.subscription.save()
        
        self.message_user(request, f"{updated} پرداخت با موفقیت به عنوان تکمیل شده علامت‌گذاری شدند.")
    mark_as_completed.short_description = "علامت‌گذاری به عنوان تکمیل شده"
    
    def mark_as_failed(self, request, queryset):
        updated = 0
        for payment in queryset:
            if payment.status in ['pending', 'processing']:
                payment.status = 'failed'
                payment.save()
                updated += 1
        self.message_user(request, f"{updated} پرداخت با موفقیت به عنوان ناموفق علامت‌گذاری شدند.")
    mark_as_failed.short_description = "علامت‌گذاری به عنوان ناموفق"
    
    def mark_as_canceled(self, request, queryset):
        updated = 0
        for payment in queryset:
            if payment.status in ['pending', 'processing']:
                payment.status = 'canceled'
                payment.save()
                updated += 1
        self.message_user(request, f"{updated} پرداخت با موفقیت به عنوان لغو شده علامت‌گذاری شدند.")
    mark_as_canceled.short_description = "علامت‌گذاری به عنوان لغو شده"


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'get_transaction_type_display',
        'payment_display',
        'amount_display',
        'created_at',
        'description'
    )
    
    list_filter = (
        'transaction_type',
        'created_at'
    )
    
    search_fields = (
        'payment__tracking_code',
        'payment__user__username',
        'payment__user__email',
        'description'
    )
    
    readonly_fields = ('created_at',)
    
    fieldsets = (
        ('اطلاعات تراکنش', {
            'fields': ('transaction_type', 'payment', 'amount', 'description')
        }),
        ('زمان', {
            'fields': ('created_at',)
        })
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('payment', 'payment__user')
    
    def get_transaction_type_display(self, obj):
        colors = {
            'payment': '#28a745',
            'refund': '#dc3545',
            'discount': '#ffc107',
            'fee': '#6f42c1'
        }
        icons = {
            'payment': '✅',
            'refund': '↩️',
            'discount': '🏷️',
            'fee': '💰'
        }
        color = colors.get(obj.transaction_type, '#333')
        icon = icons.get(obj.transaction_type, '📦')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{} {}</span>',
            color, icon, obj.get_transaction_type_display()
        )
    get_transaction_type_display.short_description = 'نوع تراکنش'
    
    def payment_display(self, obj):
        if obj.payment:
            payment_url = reverse('admin:payment_payment_change', args=[obj.payment.id])
            return format_html(
                '<a href="{}">{}</a><br><small>{}</small>',
                payment_url,
                obj.payment.tracking_code,
                obj.payment.user.username if obj.payment.user else '-'
            )
        return '-'
    payment_display.short_description = 'پرداخت'
    
    def amount_display(self, obj):
        return format_html(
            '<span style="color: #28a745; font-weight: bold;">{:,} تومان</span>',
            obj.amount
        )
    amount_display.short_description = 'مبلغ'
    amount_display.admin_order_field = 'amount'