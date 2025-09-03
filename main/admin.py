from django.contrib import admin, messages
from django.db.models import Q
from django.shortcuts import redirect
from django.urls import path, reverse
from modeltranslation.admin import TranslationTabularInline, TranslationGenericStackedInline
from modeltranslation.translator import translator

from .models import FAQ, App, SyncCombinationAllowed, UseCase, AppUseCase, GeneralAdvantage, AppGeneralAdvantage, \
    SyncDescription, SyncGeneralAdvantage, SyncUseCase, Feature, Combination, CombinationParagraph, Review


class SeoMarkupAdmin(admin.ModelAdmin):
    def _get_translated_field_names(self, field_names: tuple):
        options = translator.get_options_for_model(self.model)
        translated_fields = []
        for field in field_names:
            translated_fields.append(field)  # Add the original field name
            if field in options.all_fields:
                for field_loc in options.all_fields[field]:
                    translated_fields.append(field_loc.name)  # Add the translated field name

        return translated_fields

    def get_fields(self, request, obj=None):
        fields = list(super().get_fields(request, obj))
        read_only_fields = self.get_readonly_fields(request, obj)

        all_fields = self._get_translated_field_names(('seo_markup', 'linked_data_description', 'custom_html_after_trusted_by'))
        for field in all_fields:
            if field in fields:
                fields.remove(field)
                insert_index = fields.index(read_only_fields[0]) if read_only_fields else len(fields)
                fields.insert(insert_index, field)  # Insert before the first read-only field

        return fields


class FAQInline(TranslationGenericStackedInline):
    model = FAQ
    extra = 1
    fields = ('question', 'answer')


@admin.register(App)
class AppAdmin(SeoMarkupAdmin):
    list_display = [
        'title',
        'status',
        'sync_mode_contact',
        'sync_mode_company',
        'delete_strategy_supported',
        'is_sync_source',
        'is_sync_target',
        'logo',
    ]
    list_filter = [
        'status',
        'sync_mode_contact',
        'sync_mode_company',
        'delete_strategy_supported',
        'is_sync_source',
        'is_sync_target'
    ]
    exclude = ['short_description', 'long_description']
    ordering = ['title']
    inlines = [FAQInline]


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


class AllowedCombinationFilter(admin.SimpleListFilter):
    title = 'Allowed Combinations'
    parameter_name = 'allowed_combinations'

    def lookups(self, request, model_admin):
        return [
            ('yes', 'Yes'),
        ]

    def queryset(self, request, queryset):
        if self.value() == 'yes':
            allowed_combinations = SyncCombinationAllowed.objects.values_list('app1_id', 'app2_id')

            q_objects = Q()
            for app1_id, app2_id in allowed_combinations:
                q_objects |= Q(app1_id=app1_id, app2_id=app2_id)
                q_objects |= Q(app1_id=app2_id, app2_id=app1_id)  # check both ways as in SyncDescription app1 always has lower id, while in SyncCombinationAllowed it can be either way

            return queryset.filter(q_objects) if allowed_combinations else queryset.none()
        return queryset


@admin.register(SyncDescription)
class SyncDescriptionAdmin(SeoMarkupAdmin):
    list_display = ['app1', 'app2']
    exclude = ['description']
    search_fields = ['app1__title', 'app2__title']
    list_filter = ['app1', 'app2', AllowedCombinationFilter]
    inlines = [FAQInline]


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


class LatestVersionFilter(admin.SimpleListFilter):
    title = 'version filter'
    parameter_name = 'version_filter'

    def lookups(self, request, model_admin):
        return [
            ('latest', 'Latest versions only'),
        ]

    def queryset(self, request, queryset):
        if self.value() == 'latest':
            latest_combinations = []

            unique_combinations = queryset.values('app1', 'app2', 'feature').distinct()

            for combo in unique_combinations:
                # Get the latest version for this specific combination
                latest = queryset.filter(
                    app1=combo['app1'],
                    app2=combo['app2'],
                    feature=combo['feature']
                ).order_by('-version').first()

                if latest:
                    latest_combinations.append(latest.pk)

            return queryset.filter(pk__in=latest_combinations)

        return queryset


@admin.register(Combination)
class CombinationAdmin(SeoMarkupAdmin):
    inlines = [CombinationParagraphInline, FAQInline]
    list_display = ['app1', 'app2', 'feature', 'version']
    list_filter = ['app1', 'app2', LatestVersionFilter]
    search_fields = ['app1__title', 'app2__title']
    exclude = ['description']
    readonly_fields = ['version']
    change_form_template = 'admin/combination_change_form.html'

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                '<int:combination_id>/duplicate/',
                self.admin_site.admin_view(self.duplicate_combination),
                name='duplicate_combination',
            ),
        ]
        return custom_urls + urls

    def duplicate_combination(self, request, combination_id):
        """Duplicate a combination and its paragraphs with incremented version"""
        try:
            original_combination = Combination.objects.get(pk=combination_id)

            # Get the highest version for this combination type
            highest_version_obj = Combination.objects.filter(
                app1=original_combination.app1,
                app2=original_combination.app2,
                feature=original_combination.feature
            ).order_by('-version').first()

            highest_version = highest_version_obj.version if highest_version_obj else 0

            # Create new combination with incremented version
            new_combination = Combination.objects.create(
                app1=original_combination.app1,
                app2=original_combination.app2,
                feature=original_combination.feature,
                description=original_combination.description,
                description_de=getattr(original_combination, 'description_de', ''),
                description_en=getattr(original_combination, 'description_en', ''),
                title=original_combination.title,
                title_de=getattr(original_combination, 'title_de', ''),
                title_en=getattr(original_combination, 'title_en', ''),
                version=highest_version + 1
            )

            # Duplicate all related paragraphs
            for paragraph in original_combination.paragraphs.all():
                CombinationParagraph.objects.create(
                    combination=new_combination,
                    position=paragraph.position,
                    title=paragraph.title,
                    title_de=getattr(paragraph, 'title_de', ''),
                    title_en=getattr(paragraph, 'title_en', ''),
                    paragraph=paragraph.paragraph,
                    paragraph_de=getattr(paragraph, 'paragraph_de', ''),
                    paragraph_en=getattr(paragraph, 'paragraph_en', ''),
                    version=highest_version + 1
                )

            self.message_user(
                request,
                f'Combination successfully duplicated with version {highest_version + 1}. '
                f'New combination ID: {new_combination.pk}'
            )

            # Redirect to the edit page of the new combination
            return redirect(reverse('admin:main_combination_change', args=[new_combination.pk]))

        except Combination.DoesNotExist:
            self.message_user(request, 'Combination not found.', level=messages.ERROR)
            return redirect(reverse('admin:main_combination_changelist'))
        except Exception as e:
            self.message_user(request, f'Error duplicating combination: {str(e)}', level=messages.ERROR)
            return redirect(reverse('admin:main_combination_changelist'))


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['name', 'company', 'stars', 'is_active', 'created']
    list_filter = ['stars', 'is_active', 'created']
    search_fields = ['name', 'company', 'review']
    list_editable = ['is_active']
    ordering = ['-created']

    fieldsets = (
        (None, {
            'fields': ('name', 'company', 'review', 'stars', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created', 'modified'),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ['created', 'modified']
