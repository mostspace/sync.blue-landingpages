from django.shortcuts import render
from .models import App


def app_list(request):
    apps = App.objects.all()
    return render(request, 'app_list.html', {'apps': apps})
