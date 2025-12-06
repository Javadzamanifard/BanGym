from django.urls import path
from .views import HomePage, AboutView

app_name='pages'


urlpatterns = [
    path('', HomePage.as_view(), name='home'),
    path('about-us/', AboutView.as_view(), name='about')
]
