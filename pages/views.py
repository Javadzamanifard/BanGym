
from django.shortcuts import render
from django.views.generic import TemplateView


from django.views.generic import TemplateView

from gym.models import Coach 


class HomePage(TemplateView):
    template_name = 'pages/home.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['coaches'] = Coach.objects.filter(is_available=True).order_by('-average_rating')[:3]
        return context


class AboutView(TemplateView):
    template_name = 'pages/about.html'
