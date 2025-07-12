from modeltranslation.translator import register, TranslationOptions
from .models import FAQ, App, UseCase, AppUseCase, Combination, CombinationParagraph
from .models import GeneralAdvantage, AppGeneralAdvantage, SyncDescription, SyncGeneralAdvantage, SyncUseCase, Review


class LinkedDataDescriptionMixinTranslationOptions(TranslationOptions):
    fields = ('linked_data_description',)


@register(App)
class AppTranslationOptions(LinkedDataDescriptionMixinTranslationOptions):
    fields = ('short_description', 'long_description',)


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
    fields = ('description',)


@register(SyncUseCase)
class SyncUseCaseTranslationOptions(TranslationOptions):
    fields = ('description',)


@register(Review)
class ReviewTranslationOptions(TranslationOptions):
    fields = ('review',)


@register(Combination)
class CombinationTranslationOptions(LinkedDataDescriptionMixinTranslationOptions):
    fields = ('description', 'title')


@register(CombinationParagraph)
class CombinationParagraphTranslationOptions(TranslationOptions):
    fields = ('title', 'paragraph')


@register(FAQ)
class FAQTranslationOptions(TranslationOptions):
    fields = ('question', 'answer')
