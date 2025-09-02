from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation
from django.db import models
from django.utils.translation import gettext_lazy as _
from django_extensions.db.models import TimeStampedModel
from django_extensions.db.fields import CreationDateTimeField


class SeoMarkupMixin(models.Model):
    """
    Abstract model to add SEO markup functionality to models.
    """
    seo_markup = models.TextField(null=True, blank=True, default='')

    class Meta:
        abstract = True

    def get_seo_markup(self):
        return self.seo_markup if self.seo_markup else getattr(settings, 'GLOBAL_SEO_MARKUP', '')


class CustomHtmlMixin(models.Model):
    """
    Abstract model to add a custom HTML field.
    """
    custom_html_after_trusted_by = models.TextField(
        _("Custom HTML after 'trusted by' section"),
        null=True,
        blank=True,
        default='',
        help_text=_("This HTML will be rendered after the 'trusted by' section. Use with caution.")
    )

    class Meta:
        abstract = True


class LinkedDataDescriptionMixin(models.Model):
    linked_data_description = models.TextField(null=True, blank=True, default='')

    class Meta:
        abstract = True


class App(TimeStampedModel, SeoMarkupMixin, LinkedDataDescriptionMixin, CustomHtmlMixin):
    created = CreationDateTimeField()
    slug = models.CharField(max_length=255, null=False,
                            blank=False, default='')
    title = models.CharField(
        max_length=255, null=False, blank=False, default='')
    logo = models.ImageField(
        upload_to='static/img/app_logos/',
        null=False,
        blank=True
    )
    short_description = models.TextField(null=True, blank=True, default='')
    long_description = models.TextField(null=True, blank=True, default='')
    is_sync_source = models.BooleanField(null=False, default=False)
    is_sync_target = models.BooleanField(null=False, default=False)

    sync_mode_contact = models.BooleanField(default=False)
    sync_mode_company = models.BooleanField(default=False)
    sync_mode_company_individual_fields = models.BooleanField(default=False)
    public_notes = models.TextField(null=True, blank=True, default='')
    requirements_contact = models.TextField(null=True, blank=True, default='')
    delete_strategy_supported = models.BooleanField(default=False)

    faqs = GenericRelation('FAQ')

    PLANNED = 'planned'
    IN_DEVELOPMENT = 'in_development'
    AVAILABLE = 'available'

    STATUS_CHOICES = [
        (PLANNED, _('planned')),
        (IN_DEVELOPMENT, _('in development')),
        (AVAILABLE, _('available')),
    ]

    status = models.CharField(
        max_length=64,
        choices=STATUS_CHOICES,
        default=PLANNED,
    )

    def __str__(self):
        return self.title


class UseCase(TimeStampedModel):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    icon = models.ImageField(
        upload_to='static/img/use_case_icons/',
        null=False,
        blank=True
    )

    def __str__(self):
        return self.title


class AppUseCase(models.Model):
    app = models.ForeignKey(
        'App', on_delete=models.CASCADE, related_name="app_use_cases")
    use_case = models.ForeignKey(UseCase, on_delete=models.CASCADE)
    description = models.TextField(blank=True, default='')

    class Meta:
        unique_together = ('app', 'use_case')

    def __str__(self):
        return f"{self.app.title} - {self.use_case.title}"


class GeneralAdvantage(models.Model):
    title = models.CharField(max_length=255)
    icon = models.ImageField(
        upload_to='static/img/general_advantages_icons/',
        null=False,
        blank=True
    )

    def __str__(self):
        return self.title


class AppGeneralAdvantage(models.Model):
    app = models.ForeignKey('App', on_delete=models.CASCADE,
                            related_name="app_general_advantages")
    general_advantage = models.ForeignKey(
        GeneralAdvantage, on_delete=models.CASCADE)
    description = models.TextField(blank=True, default='')

    class Meta:
        unique_together = ('app', 'general_advantage')

    def __str__(self):
        return f"{self.app.title} - {self.general_advantage.title}"


class SyncDescription(SeoMarkupMixin, LinkedDataDescriptionMixin, CustomHtmlMixin):
    app1 = models.ForeignKey('App', on_delete=models.CASCADE,
                             related_name='sync_descriptions_as_app1')
    app2 = models.ForeignKey('App', on_delete=models.CASCADE,
                             related_name='sync_descriptions_as_app2')
    description = models.TextField(blank=True, default='')

    faqs = GenericRelation('FAQ')

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['app1', 'app2'],
                                    name='unique_syncdescription_combination')
        ]

    def save(self, *args, **kwargs):
        # Ensure app1 always has the lower id
        if self.app1.id > self.app2.id:
            self.app1, self.app2 = self.app2, self.app1

        super(SyncDescription, self).save(*args, **kwargs)


class SyncGeneralAdvantage(models.Model):
    app1 = models.ForeignKey('App', on_delete=models.CASCADE,
                             related_name='sync_advantages_as_app1')
    app2 = models.ForeignKey('App', on_delete=models.CASCADE,
                             related_name='sync_advantages_as_app2')
    general_advantage = models.ForeignKey(GeneralAdvantage,
                                          on_delete=models.CASCADE, blank=True,
                                          null=True)
    description = models.TextField(blank=True, default='')

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['app1', 'app2', 'general_advantage'],
                name='unique_syncgeneraladvantage_combination')
        ]

    def save(self, *args, **kwargs):
        # Ensure app1 always has the lower id
        if self.app1.id > self.app2.id:
            self.app1, self.app2 = self.app2, self.app1

        super(SyncGeneralAdvantage, self).save(*args, **kwargs)


class SyncUseCase(models.Model):
    app1 = models.ForeignKey('App', on_delete=models.CASCADE,
                             related_name='sync_usecases_as_app1')
    app2 = models.ForeignKey('App', on_delete=models.CASCADE,
                             related_name='sync_usecasess_as_app2')
    use_case = models.ForeignKey(UseCase, on_delete=models.CASCADE, blank=True,
                                 null=True)
    description = models.TextField(blank=True, default='')

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['app1', 'app2', 'use_case'],
                                    name='unique_syncusecase_combination')
        ]

    def save(self, *args, **kwargs):
        # Ensure app1 always has the lower id
        if self.app1.id > self.app2.id:
            self.app1, self.app2 = self.app2, self.app1

        super(SyncUseCase, self).save(*args, **kwargs)


class SyncCombinationAllowed(models.Model):
    app1 = models.ForeignKey('App', on_delete=models.CASCADE,
                             related_name='sync_combination_allowed_app1')
    app2 = models.ForeignKey('App', on_delete=models.CASCADE,
                             related_name='sync_combination_allowed_app2')


class Feature(models.Model):
    title = models.CharField(max_length=255)
    slug = models.CharField(max_length=255, null=False, unique=True)
    icon = models.ImageField(
        upload_to='static/img/features_icons/',
        null=False,
        blank=True
    )

    def __str__(self):
        return self.title


class RevisionableModel(models.Model):
    """
    Abstract model to add revisioning capabilities to models.
    """
    version = models.IntegerField(default=1, editable=False)

    class Meta:
        abstract = True
        ordering = ['-version']


class Combination(RevisionableModel, SeoMarkupMixin, LinkedDataDescriptionMixin, CustomHtmlMixin):
    app1 = models.ForeignKey('App', on_delete=models.CASCADE,
                             related_name='combinations_app1')
    app2 = models.ForeignKey('App', on_delete=models.CASCADE,
                             related_name='combinations_app2', null=True, blank=True)
    feature = models.ForeignKey('Feature', on_delete=models.CASCADE,
                                related_name='combinations')
    description = models.TextField(blank=True, default='')
    title = models.CharField(max_length=255, blank=True, default='')

    faqs = GenericRelation('FAQ')

    def __str__(self):
        # ensure that the title exists
        if self.title:
            return self.title
        if self.app1 and self.app2 and self.feature:
            return f"{self.app1.title} - {self.app2.title} - {self.feature.title}"
        else:
            # Fallback to a default string if any of the fields are None
            return f"Combination {self.id} - Missing fields"


class CombinationParagraph(RevisionableModel):
    combination = models.ForeignKey('Combination', on_delete=models.CASCADE,
                                    related_name='paragraphs')
    position = models.IntegerField(default=0)
    title = models.CharField(max_length=255, blank=True, default='')
    paragraph = models.TextField(blank=True, default='')

    def __str__(self):
        return f"Paragraph for {self.combination}"


class Review(TimeStampedModel):
    """
    Model to store customer reviews with name, company, review text, and star rating.
    """
    name = models.CharField(max_length=100, help_text="Customer name")
    company = models.CharField(max_length=200, blank=True, help_text="Customer's company")
    review = models.TextField(help_text="Review text")
    stars = models.PositiveIntegerField(
        choices=[(i, f"{i} star{'s' if i != 1 else ''}") for i in range(1, 6)],
        help_text="Star rating from 1 to 5"
    )
    is_active = models.BooleanField(default=True, help_text="Show this review on the website")

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return f"{self.name} - {self.stars} stars"

    def get_stars_display(self):
        """Return stars as a string of star symbols"""
        return "★" * self.stars + "☆" * (5 - self.stars)


class FAQ(models.Model):
    question = models.TextField()
    answer = models.TextField(null=True, blank=True, default='')

    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    related_object = GenericForeignKey('content_type', 'object_id')
