from concurrent.futures import ThreadPoolExecutor
from django.core.management.base import BaseCommand
from django.db.models import Q
from django.conf import settings
from django.db.utils import IntegrityError
from langdetect import detect
from openai import OpenAI

from main.models import App, GeneralAdvantage, SyncGeneralAdvantage


class Command(BaseCommand):
    help = "Updates empty descriptions for SyncGeneralAdvantage instances and ensures all App instances are linked with possible sync advantages."

    def add_arguments(self, parser):
        parser.add_argument(
            '-f', '--force',
            action='store_true',
            help='Force text generation/update even if there is already a value',
        )
        parser.add_argument(
            '-t', '--threads',
            type=int,
            default=4,
            help='Number of threads for parallel execution',
        )
        parser.add_argument(
            '-c', '--check-links',
            action='store_true',
            default=True,
            help='Check and create links between apps and sync use cases',
        )

    def is_correct_language(self, text, expected_language_code):
        try:
            detected_language = detect(text)
            return detected_language == expected_language_code
        except Exception:
            return False

    def link_apps_and_sync_advantages(self):
        apps = App.objects.all().order_by('title')
        advantages = GeneralAdvantage.objects.all().order_by('title')

        print("Checking links...")

        for app1 in apps:
            for app2 in apps:
                if app1.id < app2.id:  # This ensures app1 always has a lower ID than app2
                    for advantage in advantages:
                        # Check if the link with the specific advantage already exists
                        link_exists = SyncGeneralAdvantage.objects.filter(
                            Q(app1=app1, app2=app2, general_advantage=advantage)
                        ).exists()

                        # If not, try to create it
                        if not link_exists:
                            try:
                                SyncGeneralAdvantage.objects.create(app1=app1, app2=app2, general_advantage=advantage)
                                self.stdout.write(self.style.SUCCESS(
                                    f'Successfully linked App "{app1.title}" with App "{app2.title}" for sync advantage "{advantage.title}".'
                                ))
                            except IntegrityError as e:
                                self.stdout.write(self.style.WARNING(
                                    f'Duplicate entry detected for App "{app1.title}" with App "{app2.title}" and advantage "{advantage.title}". Skipping. Stack trace: ' + str(e)
                                ))

    def get_sync_advantage_description(self, app1_title, app2_title, advantage_title, language):

        print(f"Generating sync advantage description for {app1_title} and {app2_title} in {language}...")

        openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)

        prompt_content = f"Describe the advantages (in {language} language) of syncing contacts between {app1_title} and {app2_title} considering the advantage: {advantage_title}. Focus on user benefits and functionality. Maximum 3 short sentences."
        prompt_content += settings.OPENAI_BASE_PROMPT

        print("Firing prompt: " + prompt_content)

        response = openai_client.chat.completions.create(
            model=settings.OPENAI_GPT_MODEL,
            messages=[{"role": "user", "content": prompt_content}]
        )

        description = response.choices[0].message.content.strip()
        return description

    def generate_description(self, data):
        app1, app2, advantage, force_update, languages = data

        sync_advantage_instance, created = SyncGeneralAdvantage.objects.get_or_create(app1=app1, app2=app2, general_advantage=advantage)

        print("Checking sync use case ID : " + str(sync_advantage_instance.id))

        for language_code, language_name in languages:
            current_description = getattr(sync_advantage_instance, f"description_{language_code}", "")

            if not force_update and current_description and self.is_correct_language(current_description, language_code):
                continue
            else:
                print("Generating new description because of wrong language detected or forced parameter...")

            generated_description = self.get_sync_advantage_description(
                app1.title, app2.title, advantage.title, language_name
            )

            setattr(sync_advantage_instance, f"description_{language_code}", generated_description)
            sync_advantage_instance.save()

            self.stdout.write(self.style.SUCCESS(
                f'Updated sync advantage description between "{app1.title}" and "{app2.title}" for the advantage "{advantage.title}" in {language_name}.'))

    def handle(self, *args, **options):
        if options.get('check_links', False):
            self.link_apps_and_sync_advantages()

        force_update = options.get('force', False)
        threads = options.get('threads', 4)

        sync_combinations = SyncGeneralAdvantage.objects.all().values_list('app1', 'app2', 'general_advantage').order_by('app1__title', 'app2__title', 'general_advantage__title').distinct()

        print("Gathering data to process...")
        data_to_process = [
            (App.objects.get(id=app1_id), App.objects.get(id=app2_id), GeneralAdvantage.objects.get(id=general_advantage_id), force_update, settings.LANGUAGES)
            for app1_id, app2_id, general_advantage_id in sync_combinations
        ]
        print("Done")

        with ThreadPoolExecutor(max_workers=threads) as executor:
            executor.map(self.generate_description, data_to_process)
