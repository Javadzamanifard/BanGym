from django.contrib import admin
from django.utils.html import format_html

from .models import Profile


@admin.register(Profile)
class CustomProfileAdmin(admin.ModelAdmin):
    list_display = ['user__username',
                    'user__fullname',
                    'user__phone',
                    'user__is_phone_verified',
                    'colored_verified',
                    'user__birth_date',
                    'created_at',
                    'slug',
                    ]
    search_fields = ['user__username', 'user__phone', 'slug', ]
    readonly_fields = ('slug',)
    
    def user_username(self, obj):
        return obj.user.username
    
    def user_fullname(self, obj):
        return obj.user.fullname
    
    def user_phone(self, obj):
        return obj.user.phone
    
    def user_birth_date(self, obj):
        return obj.user.birth_date
    
    def colored_verified(self, obj):
        color = "green" if obj.user.is_phone_verified else "red"
        text = "تایید شده" if obj.user.is_phone_verified else "تایید نشده"
        return format_html('<b style="color:{}">{}</b>', color, text)
    colored_verified.short_description = "تایید موبایل"