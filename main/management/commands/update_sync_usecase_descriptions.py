import openai
from django.core.management.base import BaseCommand
from django.conf import settings
from main.models import App, UseCase, SyncUseCase
from django.db.utils import IntegrityError


class Command(BaseCommand):
    help = "Updates empty descriptions for SyncUseCase instances and ensures all App instances are linked with possible sync use cases."

    def add_arguments(self, parser):
        parser.add_argument(
            '-f', '--force',
            action='store_true',
            help='Force text generation/update even if there is already a value',
        )

    def link_apps_and_sync_use_cases(self):
        apps = App.objects.all().order_by('title')
        use_cases = UseCase.objects.all().order_by('title')

        print("Checking links...")

        for app1 in apps:
            for app2 in apps:
                if app1.id < app2.id:
                    for use_case in use_cases:
                        # Check if the link with the specific use_case already exists
                        link_exists = SyncUseCase.objects.filter(
                            app1=app1, app2=app2, use_case=use_case
                        ).exists()

                        # If not, try to create it
                        if not link_exists:
                            try:
                                SyncUseCase.objects.create(app1=app1, app2=app2, use_case=use_case)
                                self.stdout.write(self.style.SUCCESS(
                                    f'Successfully linked App "{app1.title}" with App "{app2.title}" for sync use case "{use_case.title}".'
                                ))
                            except IntegrityError as e:
                                self.stdout.write(self.style.WARNING(
                                    f'Duplicate entry detected for App "{app1.title}" with App "{app2.title}" and use case "{use_case.title}". Skipping. Stack trace: ' + str(e)
                                ))

    def get_sync_use_case_description(self, app1_title, app2_title, use_case_title, language):
        
        print(f"Generating description for {app1_title} and {app2_title} in {language}...")
        
        openai.api_key = settings.OPENAI_API_KEY

        prompt_content = f"In {language}, describe the benefits of syncing data between {app1_title} and {app2_title} considering the use case: {use_case_title}. Focus on user benefits and functionality. Maximum 3 short sentences."
        prompt_content += settings.OPENAI_BASE_PROMPT

        response = openai.ChatCompletion.create(
            model=settings.OPENAI_GPT_MODEL,
            messages=[{"role": "user", "content": prompt_content}]
        )

        description = response["choices"][0]["message"]["content"].strip()
        return description

    def handle(self, *args, **options):
        force_update = options.get('force', False)
        
        #self.link_apps_and_sync_use_cases()

        # Get all unique combinations of apps for syncing
        sync_combinations = SyncUseCase.objects.all().values_list('app1', 'app2', 'use_case').order_by('app1__title', 'app2__title', 'use_case__title').distinct()

        for app1_id, app2_id, use_case_id in sync_combinations:
            app1 = App.objects.get(id=app1_id)
            app2 = App.objects.get(id=app2_id)
            use_case = UseCase.objects.get(id=use_case_id)

            sync_use_case_instance, created = SyncUseCase.objects.get_or_create(app1=app1, app2=app2, use_case=use_case)

            # For each language, check and possibly generate a description
            for language_code, language_name in settings.LANGUAGES:
                current_description = getattr(sync_use_case_instance, f"description_{language_code}", "")
                if not force_update and current_description:
                    continue

                generated_description = self.get_sync_use_case_description(
                    app1.title, app2.title, use_case.title, language_name)

                setattr(sync_use_case_instance, f"description_{language_code}", generated_description)
                sync_use_case_instance.save()

                self.stdout.write(self.style.SUCCESS(
                    f'Updated sync use case description between "{app1.title}" and "{app2.title}" for the use case "{use_case.title}" in {language_name}.'))
