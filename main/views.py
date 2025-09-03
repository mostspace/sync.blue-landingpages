from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from django.http import Http404
from django.utils.translation import gettext as _

from .models import App, SyncCombinationAllowed, UseCase, GeneralAdvantage, \
    SyncDescription, SyncGeneralAdvantage, SyncUseCase, Feature, Combination, Review

apps = App.objects.all().order_by('title')
use_cases = UseCase.objects.all()
general_advantages = GeneralAdvantage.objects.all()
combinations = Combination.objects.all()


def app_list(request):
    return render(
        request,
        'app_list.html',
        {
            'apps': apps,
            'use_cases': use_cases,
            'general_advantages': general_advantages,
            'combinations': combinations,
            'seo_markup': settings.GLOBAL_SEO_MARKUP
        }
    )


def app_detail(request, slug):
    current_app = get_object_or_404(App, slug=slug)

    apps_query = App.objects.exclude(slug=slug)

    queries = Q()
    if current_app.is_sync_target:
        queries |= Q(is_sync_source=True)
    if current_app.is_sync_source:
        queries |= Q(is_sync_target=True)

    related_apps = apps_query.filter(queries).all().order_by('title')

    related_app_links = []
    for related_app in related_apps:
        if current_app.id < related_app.id:
            app1 = current_app
            app2 = related_app
        else:
            app1 = related_app
            app2 = current_app
            # Check if site allowed
        syncCombinationAllowed = SyncCombinationAllowed.objects.all().filter(
            app1=app1, app2=app2)
        if syncCombinationAllowed:
            link = f"/{request.LANGUAGE_CODE}/sync/{app1.slug}/{app2.slug}/"
        else:
            link = f"/{request.LANGUAGE_CODE}/app/{related_app.slug}/"
        related_app_links.append({'app': related_app, 'link': link})

    sync_descriptions = SyncDescription.objects.all().filter(app1=current_app)
    sync_descriptions_texts = {}
    for sync_description in sync_descriptions:
        sync_descriptions_texts[
            sync_description.app2.slug] = sync_description.description

    # Get active reviews for linked data
    active_reviews = Review.objects.filter(is_active=True).order_by('-created')

    # Calculate average rating for linked data
    average_rating = 0
    if active_reviews:
        total_stars = sum(review.stars for review in active_reviews)
        average_rating = round(total_stars / len(active_reviews), 1)

    return render(
        request,
        'app_detail.html',
        {
            'app': current_app,
            'related_apps': related_apps,
            'related_app_links': related_app_links,
            'apps': apps,
            'use_cases': use_cases,
            'general_advantages': general_advantages,
            'sync_descriptions': sync_descriptions_texts,
            'combinations': combinations,
            'seo_markup': current_app.get_seo_markup(),
            'linked_data_product_title': _("Sync %(app_title)s contacts easily & securely") % {'app_title': current_app.title},
            'linked_data_description': current_app.linked_data_description,
            'linked_data_faqs': current_app.faqs.all(),
            'linked_data_reviews': active_reviews,
            'linked_data_average_rating': average_rating,
            'custom_html_after_trusted_by': current_app.custom_html_after_trusted_by,
        }
    )


def sync_apps_detail(request, slug1, slug2):
    app_a = get_object_or_404(App, slug=slug1)
    app_b = get_object_or_404(App, slug=slug2)

    # Check if the apps are in the wrong order
    if app_a.id > app_b.id:
        # Redirect to the URL with the apps in the correct order
        return redirect('sync_apps_detail', slug1=app_b.slug, slug2=app_a.slug, permanent=True)

    syncCombinationAllowed = SyncCombinationAllowed.objects.all().filter(
        app1=app_a, app2=app_b)
    if not syncCombinationAllowed:
        return redirect('app_detail', slug=app_a.slug, permanent=True)

    sync_description = SyncDescription.objects.filter(app1=app_a, app2=app_b).first()
    description_text = sync_description.description if sync_description else ""

    # Get SyncGeneralAdvantage descriptions specific for app_a and app_b
    sync_general_advantages = SyncGeneralAdvantage.objects.filter(app1=app_a, app2=app_b)

    sync_use_cases = SyncUseCase.objects.filter(app1=app_a, app2=app_b)

    apps = App.objects.all().order_by('title')

    # Get active reviews for linked data
    active_reviews = Review.objects.filter(is_active=True).order_by('-created')

    # Calculate average rating for linked data
    average_rating = 0
    if active_reviews:
        total_stars = sum(review.stars for review in active_reviews)
        average_rating = round(total_stars / len(active_reviews), 1)

    # Continue with your original logic
    return render(
        request,
        'sync_apps_detail.html',
        {
            'app1': app_a,
            'app2': app_b,
            'sync_description': description_text,
            'apps': apps,
            'use_cases': use_cases,
            'general_advantages': general_advantages,
            'sync_general_advantages': sync_general_advantages,
            'sync_use_cases': sync_use_cases,
            'combinations': combinations,
            'seo_markup': sync_description.get_seo_markup() if sync_description else settings.GLOBAL_SEO_MARKUP,
            'linked_data_product_title': _("Sync %(app1_title)s contacts with %(app2_title)s seamlessly") % {'app1_title': app_a.title, 'app2_title': app_b.title},
            'linked_data_description': sync_description.linked_data_description,
            'linked_data_faqs': sync_description.faqs.all(),
            'linked_data_reviews': active_reviews,
            'linked_data_average_rating': average_rating,
            'custom_html_after_trusted_by': sync_description.custom_html_after_trusted_by if sync_description else "",
        }
    )


def combination_detail(request, slug1, slug2, slug3=None):
    app_a = get_object_or_404(App, slug=slug1)
    app_b = get_object_or_404(App, slug=slug2) if slug3 else None
    feature = get_object_or_404(Feature, slug=slug3) if slug3 else get_object_or_404(Feature, slug=slug2)

    combination = Combination.objects.filter(app1=app_a, app2=app_b, feature=feature).order_by('-version').first()
    if not combination:
        raise Http404("Combination not found")

    # Get active reviews for linked data
    active_reviews = Review.objects.filter(is_active=True).order_by('-created')

    # Calculate average rating for linked data
    average_rating = 0
    if active_reviews:
        total_stars = sum(review.stars for review in active_reviews)
        average_rating = round(total_stars / len(active_reviews), 1)

    return render(
        request,
        'combination_detail.html',
        {
            'app1': app_a,
            'app2': app_b,
            'feature': feature,
            'title': combination.title,
            'description': combination.description,
            'paragraphs': combination.paragraphs.all(),
            'apps': App.objects.all().order_by('title'),
            'use_cases': use_cases,
            'general_advantages': general_advantages,
            'combinations': combinations,
            'seo_markup': combination.get_seo_markup(),
            'linked_data_product_title': combination.title,
            'linked_data_description': combination.linked_data_description,
            'linked_data_faqs': combination.faqs.all(),
            'linked_data_reviews': active_reviews,
            'linked_data_average_rating': average_rating,
            'custom_html_after_trusted_by': combination.custom_html_after_trusted_by,
            # 'sync_use_cases': sync_use_cases,
        }
    )


def reviews(request):
    """
    View for the reviews page displaying all active customer reviews.
    """
    try:
        active_reviews = Review.objects.filter(is_active=True).order_by('-created')
    except Exception:
        # If Review model doesn't exist yet (migration not run), use empty list
        active_reviews = []

    return render(
        request,
        'reviews_page_simple.html',
        {
            'reviews': active_reviews,
            'seo_markup': settings.GLOBAL_SEO_MARKUP
        }
    )


def compatible_apps(request):
    """
    Displays a table overview of all apps with status AVAILABLE.
    """
    available_apps = App.objects.filter(status=App.AVAILABLE).order_by('title')
    return render(
        request,
        'apps_compatible.html',
        {
            'apps': available_apps,
            'seo_markup': settings.GLOBAL_SEO_MARKUP
        }
    )
