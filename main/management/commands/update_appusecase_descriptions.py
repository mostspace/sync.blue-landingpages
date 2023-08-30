import openai
from django.core.management.base import BaseCommand
from django.conf import settings
from main.models import AppUseCase

class Command(BaseCommand):
    help = "Updates empty description fields for AppUseCase instances using the ChatGPT API in all active languages."

    def add_arguments(self, parser):
        parser.add_argument(
            '-f', '--force',
            action='store_true',
            help='Force text generation/update even if there is already a value',
        )

    def get_description(self, app_title, use_case_title, language):
        openai.api_key = settings.OPENAI_API_KEY

        prompt_content = f"In {language} what sync.blue® (write it exactly that way!) can achieve regarding '{use_case_title}' for {app_title} regarding contact syncing. Just weak general marketing focussed-information, no steps, no tutorial. Maximum 4 sentences. Do not address the reader directly, but rather describe in an informative, passive manner."

        response = openai.ChatCompletion.create(
            model=settings.OPENAI_GPT_MODEL, 
            messages=[{"role": "user", "content": prompt_content}]
        )

        description = response["choices"][0]["message"]["content"].strip()
        return description

    def handle(self, *args, **options):
        force_update = options.get('force', False)

        for language_code, language_name in settings.LANGUAGES:
            self.stdout.write(f"Processing descriptions for language: {language_name} ({language_code})")

            if force_update:
                app_use_cases = AppUseCase.objects.all()
            else:
                app_use_cases = AppUseCase.objects.filter(description="")

            for app_use_case in app_use_cases:
                generated_description = self.get_description(app_use_case.app.title, app_use_case.use_case.title, language_name)
                setattr(app_use_case, f"description_{language_code}", generated_description)
                app_use_case.save()

                self.stdout.write(self.style.SUCCESS(f'Updated description for use case "{app_use_case.use_case.title}" associated with app "{app_use_case.app.title}" in {language_name}.'))