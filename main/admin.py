from django.contrib import admin
from modeltranslation.admin import TranslationTabularInline

from .models import App, SyncCombinationAllowed, UseCase, AppUseCase, GeneralAdvantage, AppGeneralAdvantage, \
    SyncDescription, SyncGeneralAdvantage, SyncUseCase, Feature, Combination, CombinationParagraph


@admin.register(App)
class AppAdmin(admin.ModelAdmin):
    list_display = ['title', 'is_sync_source', 'is_sync_target', 'status', 'logo']
    exclude = ['short_description', 'long_description']
    ordering = ['title']


@admin.register(UseCase)
class UseCaseAdmin(admin.ModelAdmin):
    exclude = ['title']


@admin.register(AppUseCase)
class AppUseCaseAdmin(admin.ModelAdmin):
    exclude = ['description']  # list_display = ['app', 'use_case__title', 'description']


@admin.register(GeneralAdvantage)
class GneralAdvantageAdmin(admin.ModelAdmin):
    exclude = ['title']


@admin.register(AppGeneralAdvantage)
class AppGeneralAdvantageAdmin(admin.ModelAdmin):
    exclude = ['description']


@admin.register(SyncGeneralAdvantage)
class SyncGeneralAdvantageAdmin(admin.ModelAdmin):
    list_display = ['general_advantage', 'app1', 'app2']
    exclude = ['description']


@admin.register(SyncDescription)
class SyncDescriptionAdmin(admin.ModelAdmin):
    list_display = ['app1', 'app2']
    exclude = ['description']


@admin.register(SyncUseCase)
class SyncUseCaseAdmin(admin.ModelAdmin):
    list_display = ['app1', 'app2', 'use_case']
    exclude = ['description']


@admin.register(SyncCombinationAllowed)
class SyncCombinationAllowedAdmin(admin.ModelAdmin):
    list_display = ['app1', 'app2']


@admin.register(Feature)
class FeatureAdmin(admin.ModelAdmin):
    list_display = ['title']


class CombinationParagraphInline(TranslationTabularInline):
    model = CombinationParagraph
    extra = 1
    fields = ('position', 'title', 'paragraph', 'version')
    ordering = ('position',)
    readonly_fields = ('version',)

@admin.register(Combination)
class CombinationAdmin(admin.ModelAdmin):
    inlines = [CombinationParagraphInline]
    list_display = ['app1', 'app2', 'feature']
    exclude = ['description']
    readonly_fields = ['version']
