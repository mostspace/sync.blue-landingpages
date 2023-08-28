from django.http import HttpResponseRedirect
from django.utils import translation


class LanguageRedirectMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Check if the URL already has a language prefix
        url_has_lang_prefix = request.path_info.startswith(('/en/', '/de/'))

        # If not, determine the language from the browser and redirect
        if not url_has_lang_prefix:
            lang = translation.get_language_from_request(request, check_path=True)
            if lang not in ['en', 'de']:
                lang = 'en'  # default to English if the browser language is neither English nor German
            return HttpResponseRedirect(f'/{lang}{request.path_info}')

        # Otherwise, continue processing the request
        response = self.get_response(request)
        return response
