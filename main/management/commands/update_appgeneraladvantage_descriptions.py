from django.core.management.base import BaseCommand
from django.conf import settings
from django.db.models import Q
from openai import OpenAI

from main.models import App, GeneralAdvantage, AppGeneralAdvantage


class Command(BaseCommand):
    help = "Ensures all App instances are linked with all GeneralAdvantage instances via AppGeneralAdvantages and updates their descriptions using the ChatGPT API."

    def add_arguments(self, parser):
        parser.add_argument(
            '-f', '--force',
            action='store_true',
            help='Force text generation/update even if there is already a value',
        )

    def link_apps_and_advantages(self):
        for app in App.objects.all():
            for advantage in GeneralAdvantage.objects.all():
                # Check if the link already exists
                link_exists = AppGeneralAdvantage.objects.filter(
                    app=app, general_advantage=advantage).exists()

                # If not, create it
                if not link_exists:
                    AppGeneralAdvantage.objects.create(
                        app=app, general_advantage=advantage)
                    self.stdout.write(self.style.SUCCESS(
                        f'Successfully linked App "{app.title}" with GeneralAdvantage "{advantage.title}"'))

    def get_description(self, app_title, general_advantage_title, language):
        openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)

        prompt_content = f"Provide a text what sync.blue® can achieve regarding '{general_advantage_title}' for {app_title} regarding contact syncing. Just weak general marketing focussed-information, no steps, no tutorial. Maximum 2 sentences. All text results in In {language} language. "
        prompt_content += settings.OPENAI_BASE_PROMPT

        response = openai_client.chat.completions.create(
            model=settings.OPENAI_GPT_MODEL,
            messages=[{"role": "user", "content": prompt_content}]
        )

        description = response.choices[0].message.content.strip()
        return description

    def handle(self, *args, **options):
        # First, ensure all Apps and Advantages are linked
        self.link_apps_and_advantages()

        force_update = options.get('force', False)

        for language_code, language_name in settings.LANGUAGES:
            self.stdout.write(
                f"Processing descriptions for language: {language_name} ({language_code})")

            if force_update:
                app_general_advantages = AppGeneralAdvantage.objects.all().order_by(
                    'app__title', 'general_advantage__title')
            else:
                # Filter for entries where the description in the current language is empty
                app_general_advantages = AppGeneralAdvantage.objects.filter(
                    Q(**{f"description_{language_code}": ""})).order_by('app__title', 'general_advantage__title')

            for app_general_advantage in app_general_advantages:
                generated_description = self.get_description(
                    app_general_advantage.app.title, app_general_advantage.general_advantage.title, language_name)
                setattr(app_general_advantage,
                        f"description_{language_code}", generated_description)
                app_general_advantage.save()

                self.stdout.write(self.style.SUCCESS(
                    f'Updated description for general advantage "{app_general_advantage.general_advantage.title}" associated with app "{app_general_advantage.app.title}" in {language_name}.'))
