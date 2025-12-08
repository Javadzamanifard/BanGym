from django.urls import path
from . import views

app_name = 'gym' 

urlpatterns = [
    path('coaches/', views.coach_list_view, name='coach_list'),
    path('coaches/<slug:coach_slug>/', views.coach_detail_view, name='coach_detail'),
    path('gallery/', views.gym_gallery_view, name='gallery'),
    # ... آدرس‌های دیگر ...
]