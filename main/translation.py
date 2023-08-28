from modeltranslation.translator import register, TranslationOptions
from .models import App, UseCase, AppUseCase


@register(App)
class AppTranslationOptions(TranslationOptions):
    fields = ('short_description', 'long_description')

@register(UseCase)
class UseCaseTranslationOptions(TranslationOptions):
    fields = ('title',)

@register(AppUseCase)
class AppUseCaseTranslationOptions(TranslationOptions):
    fields = ('description',)
