from django.shortcuts import render, get_object_or_404

from .models import App, UseCase, GeneralAdvantage


apps = App.objects.all().order_by('title')
use_cases = UseCase.objects.all()
general_advantages = GeneralAdvantage.objects.all()


def app_list(request):
    return render(
        request,
        'app_list.html',
        {
            'apps': apps,
            'use_cases': use_cases,
            'general_advantages': general_advantages
        }
    )


def app_detail(request, slug):
    current_app = get_object_or_404(App, slug=slug)

    apps_query = App.objects.exclude(slug=slug)

    if current_app.is_sync_target:
        apps_query = apps_query.filter(is_sync_source=True)
    if current_app.is_sync_source:
        apps_query = apps_query.filter(is_sync_target=True)

    related_apps = apps_query.all()

    return render(
        request,
        'app_detail.html',
        {
            'app': current_app,
            'related_apps': related_apps,
            'apps': apps,
            'use_cases': use_cases,
            'general_advantages': general_advantages
        }
    )


def sync_apps_detail(request, slug1, slug2):
    app1 = get_object_or_404(App, slug=slug1)
    app2 = get_object_or_404(App, slug=slug2)

    return render(
        request,
        'sync_apps_detail.html',
        {
            'app1': app1,
            'app2': app2,
            'apps': apps,
            'use_cases': use_cases,
            'general_advantages': general_advantages
        }
    )
