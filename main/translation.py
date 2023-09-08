from modeltranslation.translator import register, TranslationOptions
from .models import App, UseCase, AppUseCase
from .models import GeneralAdvantage, AppGeneralAdvantage, SyncDescription


@register(App)
class AppTranslationOptions(TranslationOptions):
    fields = ('short_description', 'long_description')


@register(UseCase)
class UseCaseTranslationOptions(TranslationOptions):
    fields = ('title',)


@register(AppUseCase)
class AppUseCaseTranslationOptions(TranslationOptions):
    fields = ('description',)


@register(GeneralAdvantage)
class GeneralAdvantageTranslationOptions(TranslationOptions):
    fields = ('title',)


@register(AppGeneralAdvantage)
class AppGeneralAdvantageTranslationOptions(TranslationOptions):
    fields = ('description',)


@register(SyncDescription)
class SyncDescriptionTranslationOptions(TranslationOptions):
    fields = ('description',)
