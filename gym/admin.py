from django.contrib import admin
from .models import Coach, GymInfo, GymImage, Plan, Subscription, Debtors, SMSLog, CoachSessionRequest
from django.utils.html import format_html # برای نمایش لینک‌ها یا تصاویر
from django.urls import reverse # برای تولید آدرس به صورت خودکار

from jalali_date.admin import ModelAdminJalaliMixin
from django_jalali.admin.filters import JDateFieldListFilter

# --- Inline برای گالری تصاویر ---
class GymImageInline(admin.TabularInline):
    model = GymImage
    extra = 0
    fields = ('image', 'caption', 'is_main')
    verbose_name_plural = 'گالری تصاویر باشگاه'


# --- کلاس ModelAdmin برای GymInfo ---
@admin.register(GymInfo)
class GymInfoAdmin(admin.ModelAdmin):
    inlines = [GymImageInline] 

    list_display = ('name', 'phone', 'address', 'hours_weekdays')
    search_fields = ('name', 'address', 'phone')
    
    # تنظیم فیلدها در فرم ویرایش
    fieldsets = (
        ('اطلاعات پایه', {
            'fields': ('name', 'tagline', 'description'),
        }),
        ('تماس و آدرس', {
            'fields': ('address', 'phone', 'email'),
        }),
        ('ساعات کاری', {
            'fields': ('hours_weekdays', 'hours_weekend'),
        }),
    )
    def has_add_permission(self, request):
        # اگر رکورد GymInfo از قبل در دیتابیس وجود داشته باشد، دکمه "افزودن" را پنهان می‌کند.
        if self.model.objects.count() > 0:
            return False
        return super().has_add_permission(request)



# --- کلاس ModelAdmin برای Coach ---
@admin.register(Coach)
class CoachAdmin(admin.ModelAdmin):
    # فیلدهایی که در لیست مربیان نمایش داده می‌شوند
    list_display = (
        'get_full_name', 
        'specialty', 
        'hourly_rate', 
        'is_available', 
        'get_user_email', 
        'get_detail_link',
    )
    
    # فیلدهایی که امکان جستجو در آن‌ها وجود دارد
    search_fields = ('user__fullname', 'user__phone', 'specialty')
    
    # فیلدهای فیلتر
    list_filter = ('is_available', 'specialty', 'average_rating')
    
    # فیلدهایی که هنگام ایجاد/ویرایش نمایش داده می‌شوند
    fieldsets = (
        (None, {
            'fields': ('user', 'specialty', 'descriptions', 'hourly_rate', 'is_available', 'slug',),
        }),
        ('اطلاعات امتیازدهی', {
            'fields': ('average_rating',),
            'classes': ('collapse',),
        })
    )
    
    # توابع کمکی برای نمایش اطلاعات از مدل CustomUser
    def get_full_name(self, obj):
        user = obj.user
        return user.username or user.fullname or user.phone 
    get_full_name.short_description = 'نام مربی'
    
    def get_user_email(self, obj):
        return obj.user.email
    get_user_email.short_description = 'ایمیل'

    # تابع برای نمایش لینک صفحه مربی
    def get_detail_link(self, obj):
        url = reverse('gym:coach_detail', args=[obj.slug])
        return format_html('<a href="{}" target="_blank">مشاهده صفحه</a>', url)
    get_detail_link.short_description = 'لینک'
    
    # برای جلوگیری از تغییر تصادفی نام کاربر در این مدل
    # در صورت نیاز، می‌توانید 'user' را به fields_readonly اضافه کنید
    # readonly_fields = ('slug',)


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "duration",
        "price",
        "get_final_price",
        "discount_type",
        "discount_value",
        "max_users",
        "is_active",
        'active_subscriber_count',
        'subscriber_count',
    )
    list_filter = (
        "duration",
        "discount_type",
        "is_active"
    )
    search_fields = (
        "title",
        "slug"
    )
    prepopulated_fields = {
        "slug": ("title",)
    }
    ordering = ("price",)
    list_editable = (
        "price",
        "discount_value",
        "is_active"
    )

    def get_final_price(self, obj):
        return f"{obj.get_final_price():,} تومان"
    get_final_price.short_description = "قیمت بعد تخفیف"
    
    def active_subscriber_count(self, obj):
        return obj.get_active_subscriber_count()
    active_subscriber_count.short_description = "تعداد اشتراک‌های فعال"
    active_subscriber_count.admin_order_field = 'subscriptions__count' 
    
    def subscriber_count(self, obj):
        return obj.get_total_subscriber_count()
    subscriber_count.short_description = "تعداد اشتراک‌های خریداری شده"
    subscriber_count.admin_order_field = 'subscriptions__count' 


@admin.register(Subscription)
class SubscriptionAdmin(ModelAdminJalaliMixin, admin.ModelAdmin):
    list_display = ('get_full_name', 'user__phone', 'plan', 'start_date', 'end_date', 'price_paid', 'is_active')
    list_filter = ('plan', 'is_active', 'start_date')
    search_fields = ('user__username', 'plan__title')
    readonly_fields = ('created_at', 'updated_at')
    
    def get_full_name(self, obj):
        user = obj.user
        return user.username or user.fullname or user.phone 
    get_full_name.short_description = 'نام کاربری'
    
    # def user_phone(self, obj):
    #     user = obj.user
    #     return user.phone
    # user_phone.short_description = 'شماره همراه'


@admin.register(Debtors)
class DebtorsAdmin(ModelAdminJalaliMixin, admin.ModelAdmin):
    list_display = (
        'user',
        'last_payment_date',
        'show_debt_days',
        'show_debt_amount',
        'is_vip',
        'is_in_good_standing_display',
    )
    
    list_filter = (
        'is_vip',
        ('last_payment_date', JDateFieldListFilter),
    )
    
    search_fields = (
        'user__username',
        'user__phone',
        'user__first_name',
        'user__last_name',
    )
    
    readonly_fields = (
        'created_at',
        'updated_at',
        'show_debt_days',
        'show_debt_amount',
    )

    fieldsets = (
        ("اطلاعات کاربر", {
            "fields": (
                "user",
                "is_vip",
            )
        }),
        ("تاریخ پرداخت", {
            "fields": (
                "last_payment_date",
            )
        }),
        ("محاسبات بدهی (فقط خواندنی)", {
            "fields": (
                "show_debt_days",
                "show_debt_amount",
            )
        }),
        ("سیستم", {
            "classes": ("collapse",),
            "fields": (
                "created_at",
                "updated_at",
            )
        }),
    )


    ## ========= METHODS FOR ADMIN DISPLAY ========= ##

    def show_debt_days(self, obj):
        return f"{obj.debt_days} روز"
    show_debt_days.short_description = "روزهای بدهی"

    def show_debt_amount(self, obj):
        return f"{obj.debt_amount:,} تومان"
    show_debt_amount.short_description = "مبلغ بدهی"

    def is_in_good_standing_display(self, obj):
        return "✔️ بدون بدهی" if obj.is_in_good_standing() else "❌ بدهکار"
    is_in_good_standing_display.short_description = "وضعیت"


    ## ========= SAVE OVERRIDE ========= ##
    
    def save_model(self, request, obj, form, change):
        """
        هربار ذخیره، وضعیت VIP بر اساس بدهی بروزرسانی می‌شود
        """
        super().save_model(request, obj, form, change)
        obj.update_vip_status()


@admin.register(SMSLog)
class SMSLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'subscription', 'sent_date', 'get_user_full_name')
    list_filter = ('sent_date', 'user', 'subscription')
    search_fields = ('user__first_name', 'user__last_name', 'subscription__user__first_name')
    # فیلدهای خواندنی برای جلوگیری از تغییر تصادفی
    readonly_fields = ('user', 'subscription', 'sent_date')
    def get_user_full_name(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}"
    
    get_user_full_name.short_description = 'نام کاربر' # عنوان ستون
@admin.register(CoachSessionRequest)
class CoachSessionRequestAdmin(admin.ModelAdmin):
    list_display = [
        'user_username',
        'user_full_name',
        'coach_username',
        'coach_full_name',
        'status_display',
        'created_at',
    ]
    list_filter = ['status', 'created_at', 'coach']
    search_fields = [
        'user__username',
        'user__first_name',
        'user__last_name',
        'coach__user__username',          
        'coach__user__first_name',       
        'coach__user__last_name'          
    ]
    readonly_fields = ['user', 'coach', 'created_at', 'status']

    def user_username(self, obj):
        return obj.user.username
    user_username.short_description = "نام کاربری کاربر"

    def user_full_name(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}".strip() or "-"
    user_full_name.short_description = "نام کامل کاربر"

    def coach_username(self, obj):
        return obj.coach.user.username  
    coach_username.short_description = "نام کاربری مربی"

    def coach_full_name(self, obj):
        user = obj.coach.user
        return f"{user.first_name} {user.last_name}".strip() or "-"
    coach_full_name.short_description = "نام کامل مربی"

    def status_display(self, obj):
        return obj.get_status_display()
    status_display.short_description = "وضعیت"

    # --- مجوزها ---
    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False