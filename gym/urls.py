from django.urls import path
from . import views

app_name = 'gym' 

urlpatterns = [
    path('coaches/', views.coach_list_view, name='coach_list'),
    path('coaches/<slug:coach_slug>/', views.coach_detail_view, name='coach_detail'),
    path('gallery/', views.gym_gallery_view, name='gallery'),
    path('plans/', views.plan_list, name='list'),
    path('plans/<str:slug>/', views.plan_detail, name='detail'),
    path('my-subscriptions/', views.my_subscriptions, name='my_subscriptions'),
    # ... آدرس‌های دیگر ...
]