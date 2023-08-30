from django.core.management.base import BaseCommand
from django.conf import settings
from main.models import App
import openai

class Command(BaseCommand):
    help = "Updates the long_description fields for apps using the ChatGPT API in all active languages."

    def add_arguments(self, parser):
        parser.add_argument(
            '-f', '--force', 
            action='store_true', 
            help='Force updating of long_description even if it was set before.'
        )

    def get_long_description(self, app_title, language):
        openai.api_key = settings.OPENAI_API_KEY

        prompt_content = f"Write a {language} SEO-focused description for an app that syncs {app_title} contacts using sync.blue®. Do not address the reader directly, but rather describe in an informative, passive manner."

        response = openai.ChatCompletion.create(
            model=settings.OPENAI_GPT_MODEL,
            messages=[{"role": "user", "content": prompt_content}]
        )

        description = response["choices"][0]["message"]["content"].strip()
        return description

    def handle(self, *args, **options):
        force_update = options.get('force', False)

        for language_code, language_name in settings.LANGUAGES:
            self.stdout.write(f"Processing language: {language_name} ({language_code})")

            apps = App.objects.all()
            for app in apps:
                existing_description = getattr(app, f"long_description_{language_code}", "")

                if not existing_description or force_update:
                    translated_long_description = self.get_long_description(app.title, language_name)
                    setattr(app, f"long_description_{language_code}", translated_long_description)
                    app.save()

                    self.stdout.write(self.style.SUCCESS(f'Updated long_description for app "{app.title}" in {language_name}.'))
                else:
                    self.stdout.write(f'App "{app.title}" already has a long_description in {language_name}. No update was made.')
