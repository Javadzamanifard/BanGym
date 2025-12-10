from django.urls import path
from . import views

app_name = 'payment'

urlpatterns = [
    path('pay/<slug:plan_slug>/', views.start_payment, name='start_payment'),
    path('verify/', views.verify, name='verify_payment'),
]
