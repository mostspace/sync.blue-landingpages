from django.core.management.base import BaseCommand
from django.conf import settings
from main.models import Combination
from main.text_generation import generate_content


class Command(BaseCommand):
    help = "Updates the description fields"

    def handle(self, *args, **options):
        for language_code, language_name in settings.LANGUAGES:
            self.stdout.write(f"Processing language: {language_name} ({language_code})")

            for combination in Combination.objects.all():
                print("Processing app: " + str(combination) +  "...")
                # check title
                existing_title = getattr(combination, f"title_{language_code}", None)
                if existing_title is None or existing_title == "":
                    prompt_content = f"Write a {language_code} title (h1) for first app {combination.app1.title} with second app {combination.app2.title}, especially highlight {combination.feature.title}."
                    generated_text = generate_content(prompt_content, language=language_code)
                    setattr(combination, f"title_{language_code}", generated_text)
                    combination.save()
                    self.stdout.write(self.style.SUCCESS(
                        f'Updated title for "{combination}" in {language_name}.'))

                # check description
                existing_description = getattr(combination, f"description_{language_code}", None)
                if existing_description is None or existing_description == "":
                    prompt_content = f"Write a (main paragraph) for first app {combination.app1.title} with second app {combination.app2.title}, especially highlight {combination.feature.title}."
                    generated_text = generate_content(prompt_content, language=language_code)
                    setattr(combination, f"description_{language_code}", generated_text)
                    combination.save()
                    self.stdout.write(self.style.SUCCESS(
                        f'Updated description for app "{combination}" in {language_name}.'))