from django.core.management.base import BaseCommand
from django.conf import settings
from django.db.models import Q
from openai import OpenAI

from main.models import AppUseCase, App, UseCase


class Command(BaseCommand):
    help = "Updates empty description fields for AppUseCase instances using the ChatGPT API in all active languages."

    def add_arguments(self, parser):
        parser.add_argument(
            '-f', '--force',
            action='store_true',
            help='Force text generation/update even if there is already a value',
        )

    def link_apps_and_usecases(self):
        for app in App.objects.all():
            for use_case in UseCase.objects.all():
                link_exists = AppUseCase.objects.filter(
                    app=app, use_case=use_case).exists()
                if not link_exists:
                    AppUseCase.objects.create(app=app, use_case=use_case)
                    self.stdout.write(self.style.SUCCESS(
                        f'Successfully linked App "{app.title}" with UseCase "{use_case.title}"'))

    def get_description(self, app_title, use_case_title, use_case_description, language):
        openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)

        prompt_content = f"Provide a text what sync.blue® can achieve regarding '{use_case_title}' for {app_title} regarding contact syncing. Just weak general marketing focussed-information, no steps, no tutorial. Maximum 4 sentences. Here some background information in this use case: {use_case_description}. All text results in {language} language."
        prompt_content += settings.OPENAI_BASE_PROMPT

        response = openai_client.chat.completions.create(
            model=settings.OPENAI_GPT_MODEL,
            messages=[{"role": "user", "content": prompt_content}],
        )

        description = response.choices[0].message.content.strip()
        return description

    def handle(self, *args, **options):
        self.link_apps_and_usecases()

        force_update = options.get('force', False)

        for language_code, language_name in settings.LANGUAGES:
            self.stdout.write(
                f'Processing descriptions for language: {language_name} ({language_code})',
            )

            if force_update:
                app_use_cases = AppUseCase.objects.all().order_by(
                    'app__title', 'use_case__title')
            else:
                app_use_cases = AppUseCase.objects.filter(
                    Q(**{f"description_{language_code}": ""}),
                ).order_by('app__title', 'use_case__title')

            for app_use_case in app_use_cases:
                generated_description = self.get_description(
                    app_use_case.app.title, app_use_case.use_case.title,
                    app_use_case.use_case.description, language_name)
                setattr(app_use_case,
                        f"description_{language_code}", generated_description)
                app_use_case.save()

                self.stdout.write(self.style.SUCCESS(
                    f'Updated description for use case "{app_use_case.use_case.title}" associated with app "{app_use_case.app.title}" in {language_name}.',
                ))
