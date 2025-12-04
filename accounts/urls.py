from django.urls import path
from .views import custom_signup_view, verify_otp_view, resend_otp_view

app_name='accounts'

urlpatterns = [
    path('custom-signup/', custom_signup_view, name='custom_signup'),
    path('verify-phone/', verify_otp_view, name='verify_otp'),
    path('resend-otp/', resend_otp_view, name='resend_otp'),
]
