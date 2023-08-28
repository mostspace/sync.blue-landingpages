from django.shortcuts import render, get_object_or_404
from django.utils import translation

from .models import App


def app_list(request):
    current_language = translation.get_language()
    
    apps = App.objects.all()
    return render(request, 'app_list.html', {'apps': apps})

def app_detail(request, slug):
    app_instance = get_object_or_404(App, slug=slug)
    return render(request, 'app_detail.html', {'app': app_instance})
