from django.conf import settings


def base_url_context(request):
    return {'BASE_URL': settings.BASE_URL}
