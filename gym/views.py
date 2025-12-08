from django.shortcuts import render, get_object_or_404
from .models import Coach,GymInfo


def coach_list_view(request):
    """
    نمایش لیست تمام مربیان فعال
    """
    coaches = Coach.objects.filter(is_available=True).order_by('-average_rating')
    
    context = {
        'coaches': coaches,
    }
    return render(request, 'gym/coach_list.html', context)

def coach_detail_view(request, coach_slug):
    """
    نمایش اطلاعات جزئیات یک مربی بر اساس اسلاگ (slug)
    """
    coach = get_object_or_404(Coach, slug=coach_slug)
    
    context = {
        'coach': coach,
    }
    return render(request, 'gym/coach_detail.html', context)


def gym_gallery_view(request):
    gym_info = get_object_or_404(GymInfo, pk=1)  # چون GymInfo سینگلتون هست
    images = gym_info.gallery.all()
    return render(request, 'gym/gallery.html', {
        'gym_info': gym_info,
        'images': images
    })