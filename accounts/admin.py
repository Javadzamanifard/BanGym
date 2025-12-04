from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = (
        'username', 
        'email', 
        'phone', 
        'fullname', 
        'is_phone_verified', 
        'is_staff',
        'gender',
    )
    list_filter = (
        'is_staff', 
        'is_phone_verified', 
        'is_superuser', 
        'gender'
    )
    fieldsets = UserAdmin.fieldsets + (
        ('اطلاعات کاربر', {
            'fields': (
                'fullname', 
                'phone', 
                'gender', 
                'birth_date',
                'useable_password', 
            )
        }),
        ('وضعیت و احراز هویت پیامکی', {
            'fields': (
                'is_phone_verified', 
                'otp_code', 
                'otp_expiry'
            ),
            'description': 'کد OTP و زمان انقضای آن برای تایید شماره همراه.'
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {
            'classes': ('wide',),
            'fields': ('fullname', 'phone', 'gender', 'email', 'is_phone_verified'),
        }),
    )
    search_fields = ('username', 'fullname', 'email', 'phone')
    readonly_fields = ('otp_code', 'otp_expiry') 
    
# admin.site.register(CustomUser, CustomUserAdmin)