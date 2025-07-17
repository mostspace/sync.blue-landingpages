from django.core.management.base import BaseCommand
from django.conf import settings
from main.models import Combination, CombinationParagraph

from main.text_generation import generate_content


class Command(BaseCommand):
    help = "Updates the description fields"

    def handle(self, *args, **options):
        for language_code, language_name in settings.LANGUAGES:
            self.stdout.write(f"Processing language: {language_name} ({language_code})")

            for combination in Combination.objects.all():
                print("Processing app: " + str(combination) + "...")
                # check title
                existing_title = getattr(combination, f"title_{language_code}", None)
                if existing_title is None or existing_title == "":
                    if combination.app2 is not None:
                        prompt_content = f"Write a {language_code} title (h1) for first app {combination.app1.title} with second app {combination.app2.title}, especially highlight {combination.feature.title}."
                    else:
                        prompt_content = f"Write a {language_code} title (h1) for app {combination.app1.title}, especially highlight {combination.feature.title}."
                    generated_text = generate_content(prompt_content, language=language_code)
                    setattr(combination, f"title_{language_code}", generated_text)
                    combination.save()
                    self.stdout.write(self.style.SUCCESS(
                        f'Updated title for "{combination}" in {language_name}.'))

                # check description
                existing_description = getattr(combination, f"description_{language_code}", None)
                if existing_description is None or existing_description == "":
                    if combination.app2 is not None:
                        prompt_content = f"Write a (main paragraph) for first app {combination.app1.title} with second app {combination.app2.title}, especially highlight {combination.feature.title}."
                    else:
                        prompt_content = f"Write a (main paragraph) for app {combination.app1.title}, especially highlight {combination.feature.title}."
                    generated_text = generate_content(prompt_content, language=language_code)
                    setattr(combination, f"description_{language_code}", generated_text)
                    combination.save()
                    self.stdout.write(self.style.SUCCESS(
                        f'Updated description for app "{combination}" in {language_name}.'))

                # check paragraphs
                paragraphs = combination.paragraphs.all()
                # check if there are any paragraphs
                if not paragraphs:
                    # create paragraphs
                    if combination.app2 is not None:
                        prompt_content = f"Write secondary headlines (h2 headlines) for first app {combination.app1.title} with second app {combination.app2.title}, especially highlight {combination.feature.title}. The main headline (h1) is {combination.title}. List up to 5 headlines, separated by commas. Do not include paragraphs or any additional text. Each h2 headline should be maximum 100 characters long. The headlines should follow a logical order."
                    else:
                        prompt_content = f"Write secondary headlines (h2 headlines) for app {combination.app1.title}, especially highlight {combination.feature.title}. The main headline (h1) is {combination.title}. List up to 5 headlines, separated by commas. Do not include paragraphs or any additional text. Each h2 headline should be maximum 100 characters long. The headlines should follow a logical order."
                    generated_text = generate_content(prompt_content, language="en")
                    headlines = generated_text.split(",")
                    for i, headline in enumerate(headlines):
                        paragraph = combination.paragraphs.create(
                            position=i,
                            title=headline.strip(),
                            paragraph="",
                        )
                        paragraph.save()
                        self.stdout.write(self.style.SUCCESS(
                            f'Created paragraph "{headline}" for app "{combination}" in {language_name}.'))

                # fill with content
                for paragraph in combination.paragraphs.all():
                    existing_paragraph = getattr(paragraph, "paragraph_en", None)
                    if existing_paragraph is None or existing_paragraph == "":
                        if combination.app2 is not None:
                            prompt_content = f"Write a paragraph for first app {combination.app1.title} with second app {combination.app2.title}, especially highlight {combination.feature.title}. The secondary headline (h2) is {paragraph.title}. Write a maximum of 500 characters. The paragraph should be concise and informative and not include line breaks. Do not include headline into generated paragraph."
                        else:
                            prompt_content = f"Write a paragraph for app {combination.app1.title}, especially highlight {combination.feature.title}. The secondary headline (h2) is {paragraph.title}. Write a maximum of 500 characters. The paragraph should be concise and informative and not include line breaks. Do not include headline into generated paragraph."
                        generated_text = generate_content(prompt_content, language="en")
                        setattr(paragraph, "paragraph_en", generated_text)
                        paragraph.save()
                        self.stdout.write(self.style.SUCCESS(
                            f'Updated paragraph "{paragraph}" in {language_name}.'))

            # paragraphs
            for paragraph in CombinationParagraph.objects.all():
                # create content for paragraphs
                existing_title_en = getattr(paragraph, "title_en", None)
                existing_title_lang = getattr(paragraph, f"title_{language_code}", None)
                if existing_title_en is not None and (existing_title_lang is None or existing_title_lang == ""):
                    prompt_content = f"Translate the headline '{existing_title_en}' to {language_name}. Do not include any additional text, just the translated headline."
                    generated_text = generate_content(prompt_content, language=language_code)
                    setattr(paragraph, f"title_{language_code}", generated_text)
                    paragraph.save()
                    self.stdout.write(self.style.SUCCESS(
                        f'Updated paragraph title "{paragraph}" in {language_name}.'))

                existing_paragraph_en = getattr(paragraph, "paragraph_en", None)
                existing_paragraph_lang = getattr(paragraph, f"paragraph_{language_code}", None)
                if existing_paragraph_en is not None and (existing_paragraph_lang is None or existing_paragraph_lang == ""):
                    prompt_content = f"Translate the paragraph '{existing_paragraph_en}' to {language_name}. Do not include any additional text, just the translated paragraph."
                    generated_text = generate_content(prompt_content, language=language_code)
                    setattr(paragraph, f"paragraph_{language_code}", generated_text)
                    paragraph.save()
                    self.stdout.write(self.style.SUCCESS(
                        f'Updated paragraph "{paragraph}" in {language_name}.'))
