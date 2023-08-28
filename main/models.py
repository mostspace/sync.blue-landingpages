from django.db import models

from django_extensions.db.models import TimeStampedModel
from django_extensions.db.fields import CreationDateTimeField


class App(TimeStampedModel):
    created = CreationDateTimeField()
    slug = models.CharField(max_length=255, null=False, blank=False, default='')
    title = models.CharField(max_length=255, null=False, blank=False, default='')
    logo = models.ImageField(upload_to='static/img/app_logos/', null=False, blank=True)
    short_description = models.TextField(default='')
    long_description = models.TextField(default='')
    is_sync_source = models.BooleanField(null=False, default=False)
    is_sync_target = models.BooleanField(null=False, default=False)
