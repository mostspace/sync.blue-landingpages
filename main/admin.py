from django.contrib import admin
from .models import App, UseCase, AppUseCase

@admin.register(App)
class AppAdmin(admin.ModelAdmin):
    list_display = ['title']
    exclude = ['short_description']

@admin.register(UseCase)
class UseCaseAdmin(admin.ModelAdmin):
    exclude = ['title']

@admin.register(AppUseCase)
class AppUseCaseAdmin(admin.ModelAdmin):
    exclude = ['description']
    #list_display = ['app', 'use_case__title', 'description']
