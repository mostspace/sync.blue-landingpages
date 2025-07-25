from django.core.management.base import BaseCommand
from django.conf import settings
from itertools import combinations
from openai import OpenAI

from main.models import App, SyncDescription, GeneralAdvantage


class Command(BaseCommand):
    help = "Generates unique sync description for App1/App2 combinations using the ChatGPT API."

    def get_advantages_string(self, lang_code):
        # Fetch the appropriate field based on the language code.
        field_name = f"title_{lang_code}" if lang_code != "en" else "title"
        advantages_list = GeneralAdvantage.objects.all().values_list(field_name, flat=True)
        return ", ".join(advantages_list)

    def add_arguments(self, parser):
        parser.add_argument(
            '-f', '--force',
            action='store_true',
            help='Force text generation/update even if there is already a value',
        )

    def get_description(self, app1_title, app2_title, advantages_string, language_name):
        openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
        prompt_content = f"Provide a description what a contact sync between {app1_title} and {app2_title} has for advantages like: {advantages_string}. Max. 4 sentences. All text results in {language_name} language. "
        prompt_content += settings.OPENAI_BASE_PROMPT

        response = openai_client.chat.completions.create(
            model=settings.OPENAI_GPT_MODEL,
            messages=[{"role": "user", "content": prompt_content}],
        )

        description = response.choices[0].message.content.strip()
        return description

    def handle(self, *args, **options):
        force_update = options.get('force', False)
        apps = list(App.objects.all().order_by('title'))

        for app1, app2 in combinations(apps, 2):
            if app1.id > app2.id:
                app1, app2 = app2, app1
            sync_description_instance, created = SyncDescription.objects.get_or_create(app1=app1, app2=app2)

            for language_code, language_name in settings.LANGUAGES:
                advantages_string = self.get_advantages_string(language_code)

                # Modify the field name based on the language to save the description.
                field_name = f"description_{language_code}" if language_code != "en" else "description"

                if created or (force_update and not getattr(sync_description_instance, field_name)):
                    generated_description = self.get_description(app1.title, app2.title, advantages_string, language_name)
                    setattr(sync_description_instance, field_name, generated_description)
                    sync_description_instance.save()

                    self.stdout.write(self.style.SUCCESS(
                        f'Generated/Updated sync description between "{app1.title}" and "{app2.title}" in {language_code}.',
                    ))

        self.stdout.write(self.style.SUCCESS('Successfully generated/updated all sync descriptions.'))
