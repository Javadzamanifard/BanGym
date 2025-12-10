from django.urls import path
from . import views

app_name = 'gym' 

urlpatterns = [   
    path('coach/<slug:coach_slug>/book/', views.request_coach_session, name='request_coach_session'),
    path('coach/requests/', views.coach_requests, name='coach_requests'),
    path('coaches/', views.coach_list_view, name='coach_list'),
    path('coaches/<slug:coach_slug>/', views.coach_detail_view, name='coach_detail'),
    path('gallery/', views.gym_gallery_view, name='gallery'),
    path('plans/', views.plan_list, name='list'),
    path('plans/<str:slug>/', views.plan_detail, name='detail'),
    path('my-subscriptions/', views.my_subscriptions, name='my_subscriptions'),
    # ... آدرس‌های دیگر ...
]