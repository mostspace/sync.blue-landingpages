from django.shortcuts import render
from django.utils import translation

from .models import App


def app_list(request):
    current_language = translation.get_language()
    
    apps = App.objects.all()
    return render(request, 'app_list.html', {'apps': apps})
