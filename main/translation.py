from modeltranslation.translator import register, TranslationOptions
from .models import FAQ, App, UseCase, AppUseCase, Combination, CombinationParagraph
from .models import GeneralAdvantage, AppGeneralAdvantage, SyncDescription, SyncGeneralAdvantage, SyncUseCase, Review


class LinkedDataDescriptionMixinTranslationOptions(TranslationOptions):
    fields = ('linked_data_description',)


@register(App)
class AppTranslationOptions(LinkedDataDescriptionMixinTranslationOptions):
    fields = ('short_description', 'long_description', 'custom_html_after_trusted_by', 'public_notes', 'requirements_contact')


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


@register(SyncGeneralAdvantage)
class SyncGeneralAdvantageTranslationOptions(TranslationOptions):
    fields = ('description',)


@register(SyncDescription)
class SyncDescriptionTranslationOptions(LinkedDataDescriptionMixinTranslationOptions):
    fields = ('description', 'custom_html_after_trusted_by')


@register(SyncUseCase)
class SyncUseCaseTranslationOptions(TranslationOptions):
    fields = ('description',)


@register(Review)
class ReviewTranslationOptions(TranslationOptions):
    fields = ('review',)


@register(Combination)
class CombinationTranslationOptions(LinkedDataDescriptionMixinTranslationOptions):
    fields = ('description', 'title', 'custom_html_after_trusted_by')


@register(CombinationParagraph)
class CombinationParagraphTranslationOptions(TranslationOptions):
    fields = ('title', 'paragraph')


@register(FAQ)
class FAQTranslationOptions(TranslationOptions):
    fields = ('question', 'answer')
