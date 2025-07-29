from django.core.management.base import BaseCommand
from django.conf import settings
from django.db.models import Q
from openai import OpenAI

from main.models import App


class Command(BaseCommand):
    help = "Updates empty short description fields for App instances using the ChatGPT API in all active languages."

    def add_arguments(self, parser):
        parser.add_argument(
            '-f', '--force',
            action='store_true',
            help='Force text generation/update even if there is already a value',
        )

    def get_short_description(self, app_title, language):
        openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)

        prompt_content = f"In {language} a short description what {app_title}' is (max. 2 sentences). SEO focus on syncing {app_title} contacts."
        prompt_content += settings.OPENAI_BASE_PROMPT

        response = openai_client.chat.completions.create(
            model=settings.OPENAI_GPT_MODEL,
            messages=[{"role": "user", "content": prompt_content}]
        )

        description = response.choices[0].message.content.strip()
        return description

    def handle(self, *args, **options):
        force_update = options.get('force', False)

        for language_code, language_name in settings.LANGUAGES:
            self.stdout.write(
                f"Processing descriptions for language: {language_name} ({language_code})")

            if force_update:
                apps = App.objects.all()
            else:
                # Filter for entries where the short description in the current language is empty
                apps = App.objects.filter(
                    Q(**{f"short_description_{language_code}": ""}) | Q(**{f"short_description_{language_code}__isnull": True})
                )

            for app in apps:
                generated_short_description = self.get_short_description(
                    app.title, language_name)
                setattr(
                    app, f"short_description_{language_code}", generated_short_description)
                app.save()

                self.stdout.write(self.style.SUCCESS(
                    f'Updated short description for app "{app.title}" in {language_name}.'))
