import openai
from django.core.management.base import BaseCommand
from django.db.models import Q
from django.conf import settings
from main.models import App, GeneralAdvantage, SyncGeneralAdvantage
from django.db.utils import IntegrityError


class Command(BaseCommand):
    help = "Updates empty descriptions for SyncGeneralAdvantage instances and ensures all App instances are linked with possible sync advantages."

    def add_arguments(self, parser):
        parser.add_argument(
            '-f', '--force',
            action='store_true',
            help='Force text generation/update even if there is already a value',
        )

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
        
        print(f"Generating description for {app1_title} and {app2_title} in {language}...")
        
        openai.api_key = settings.OPENAI_API_KEY

        prompt_content = f"In {language}, describe the advantages of syncing contacts between {app1_title} and {app2_title} considering the advantage: {advantage_title}. Focus on user benefits and functionality. Maximum 3 short sentences."
        prompt_content += settings.OPENAI_BASE_PROMPT

        response = openai.ChatCompletion.create(
            model=settings.OPENAI_GPT_MODEL,
            messages=[{"role": "user", "content": prompt_content}]
        )

        description = response["choices"][0]["message"]["content"].strip()
        return description

    def handle(self, *args, **options):
        # First, ensure all Apps are linked with possible sync advantages
        # self.link_apps_and_sync_advantages()

        force_update = options.get('force', False)

        # Get all unique combinations of apps for syncing
        sync_combinations = SyncGeneralAdvantage.objects.all().values_list('app1', 'app2', 'general_advantage').order_by('app1__title', 'app2__title', 'general_advantage__title').distinct()

        for app1_id, app2_id, advantage_id in sync_combinations:
            app1 = App.objects.get(id=app1_id)
            app2 = App.objects.get(id=app2_id)
            advantage = GeneralAdvantage.objects.get(id=advantage_id)

            sync_advantage_instance, created = SyncGeneralAdvantage.objects.get_or_create(app1=app1, app2=app2, general_advantage=advantage)

            # For each language, check and possibly generate a description
            for language_code, language_name in settings.LANGUAGES:
                # If there's already a description and we're not forcing an update, skip
                current_description = getattr(sync_advantage_instance, f"description_{language_code}", "")
                if not force_update and current_description:
                    continue

                generated_description = self.get_sync_advantage_description(
                    app1.title, app2.title, advantage.title, language_name)

                setattr(sync_advantage_instance, f"description_{language_code}", generated_description)
                sync_advantage_instance.save()

                self.stdout.write(self.style.SUCCESS(
                    f'Updated sync advantage description between "{app1.title}" and "{app2.title}" for the advantage "{advantage.title}" in {language_name}.'))

