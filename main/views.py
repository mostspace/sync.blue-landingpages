from django.shortcuts import render, get_object_or_404, redirect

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

    related_apps = apps_query.all().order_by('title')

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
    app_a = get_object_or_404(App, slug=slug1)
    app_b = get_object_or_404(App, slug=slug2)

    # Check if the apps are in the wrong order
    if app_a.id > app_b.id:
        # Redirect to the URL with the apps in the correct order
        return redirect('sync_apps_detail', slug1=app_b.slug, slug2=app_a.slug, permanent=True)

    # Continue with your original logic
    return render(
        request,
        'sync_apps_detail.html',
        {
            'app1': app_a,
            'app2': app_b,
            'apps': apps,
            'use_cases': use_cases,
            'general_advantages': general_advantages
        }
    )