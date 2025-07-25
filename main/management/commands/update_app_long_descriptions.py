from django.core.management.base import BaseCommand
from django.conf import settings
from django.db.models import Q
from openai import OpenAI

from main.models import App


class Command(BaseCommand):
    help = "Updates the long_description fields for apps using the ChatGPT API in all active languages."

    def add_arguments(self, parser):
        parser.add_argument(
            '-f', '--force',
            action='store_true',
            help='Force updating of long_description even if it was set before.'
        )

    def get_long_description(self, app_title, language):
        openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)

        prompt_content = f"Write a {language} description for the app {app_title}. Also name that the cloud platform sync.blue is able to sync contacts with  {app_title}."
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
                f"Processing language: {language_name} ({language_code})")

            if force_update:
                apps = App.objects.all().order_by('title')
            else:
                # Filter for entries where the long description in the current language is empty
                query_arg = {f"long_description_{language_code}__isnull": True}
                query_arg_empty = {f"long_description_{language_code}": ""}
                apps = App.objects.filter(
                    Q(**query_arg) | Q(**query_arg_empty)).order_by('title')

            for app in apps:
                print("Processing app: " + app.title + "...")
                existing_description = getattr(
                    app, f"long_description_{language_code}", None)
                if existing_description is None or existing_description == "" or force_update:
                    translated_long_description = self.get_long_description(
                        app.title, language_name)
                    setattr(
                        app, f"long_description_{language_code}", translated_long_description)
                    app.save()

                    self.stdout.write(self.style.SUCCESS(
                        f'Updated long_description for app "{app.title}" in {language_name}.'))
                else:
                    self.stdout.write(
                        f'App "{app.title}" already has a long_description in {language_name}. No update was made.')
