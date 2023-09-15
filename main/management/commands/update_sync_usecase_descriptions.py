import openai
from concurrent.futures import ThreadPoolExecutor
from django.core.management.base import BaseCommand
from django.conf import settings
from main.models import App, UseCase, SyncUseCase
from django.db.utils import IntegrityError
from langdetect import detect


class Command(BaseCommand):
    help = "Updates empty/wrong language content descriptions for SyncUseCase instances and ensures all App instances are linked with possible sync use cases."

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
            help='Check and create links between apps and sync use cases',
        )
        
    def is_correct_language(self, text, expected_language_code):
        try:
            detected_language = detect(text)
            return detected_language == expected_language_code
        except:
            return False

    def link_apps_and_sync_use_cases(self):
        apps = App.objects.all().order_by('title')
        use_cases = UseCase.objects.all().order_by('title')

        print("Checking links...")

        for app1 in apps:
            for app2 in apps:
                if app1.id < app2.id:
                    for use_case in use_cases:
                        link_exists = SyncUseCase.objects.filter(
                            app1=app1, app2=app2, use_case=use_case
                        ).exists()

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

        print(f"Generating sync use description for {app1_title} and {app2_title} in {language}...")

        openai.api_key = settings.OPENAI_API_KEY

        prompt_content = f"In {language} language, describe the benefits of syncing data between {app1_title} and {app2_title} considering the use case: {use_case_title}. Focus on user benefits and functionality. Maximum 3 short sentences."
        prompt_content += settings.OPENAI_BASE_PROMPT

        response = openai.ChatCompletion.create(
            model=settings.OPENAI_GPT_MODEL,
            messages=[{"role": "user", "content": prompt_content}]
        )

        description = response["choices"][0]["message"]["content"].strip()
        return description

    def generate_description(self, data):
        app1, app2, use_case, force_update, languages = data

        sync_use_case_instance, created = SyncUseCase.objects.get_or_create(app1=app1, app2=app2, use_case=use_case)
        print("Checking sync use case ID : " + str(sync_use_case_instance.id))

        for language_code, language_name in languages:
            current_description = getattr(sync_use_case_instance, f"description_{language_code}", "")
            if current_description and not force_update:
                continue
            else:
                print("Generating new description because of force parameter...")

            if current_description and self.is_correct_language(current_description, language_code):
                continue
            else:
                print("Generating new description because of wrong language detected...")

            generated_description = self.get_sync_use_case_description(
                app1.title, app2.title, use_case.title, language_name
            )

            setattr(sync_use_case_instance, f"description_{language_code}", generated_description)
            sync_use_case_instance.save()

            self.stdout.write(self.style.SUCCESS(
                f'Updated sync use case description between "{app1.title}" and "{app2.title}" for the use case "{use_case.title}" in {language_name}.'))

    def handle(self, *args, **options):
        if options.get('check_links', False):
            self.link_apps_and_sync_use_cases()

        force_update = options.get('force', False)
        threads = options.get('threads', 4)

        sync_combinations = SyncUseCase.objects.all().values_list('app1', 'app2', 'use_case').order_by('app1__title', 'app2__title', 'use_case__title').distinct()

        print("Gathering data to process...")
        data_to_process = [
            (App.objects.get(id=app1_id), App.objects.get(id=app2_id), UseCase.objects.get(id=use_case_id), force_update, settings.LANGUAGES)
            for app1_id, app2_id, use_case_id in sync_combinations
        ]
        print("Gathering done. Starting processing...")

        with ThreadPoolExecutor(max_workers=threads) as executor:
            executor.map(self.generate_description, data_to_process)
