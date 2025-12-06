from django.contrib import admin
from .models import Coach
from django.utils.html import format_html # برای نمایش لینک‌ها یا تصاویر
from django.urls import reverse # برای تولید آدرس به صورت خودکار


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