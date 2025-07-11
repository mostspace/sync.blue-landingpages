import openai
from django.core.management.base import BaseCommand
from django.conf import settings
from django.db.models import Q
from main.models import App


class Command(BaseCommand):
    help = "Generates description for linked data (application/ld+json)"

    def add_arguments(self, parser):
        parser.add_argument(
            '-f', '--force',
            action='store_true',
            help='Force text generation/update even if there is already a value',
        )
        parser.add_argument(
            '--everything',
            action='store_true',
            default=True,
            help='Generate all linked data (descriptions and questions)',
        )
        parser.add_argument(
            '--descriptions',
            action='store_true',
            default=False,
            help='Generate descriptions for linked data',
        )

    def get_linked_data_description(self, app: App, language: str):
        openai.api_key = settings.OPENAI_API_KEY

        if language == "de":
            product_name = f"{app.title} Kontakte einfach & sicher synchronisieren"
        else:
            product_name = f"Sync {app.title} contacts easily & securely"

        general_advantages = ""
        for app_general_advantage in app.app_general_advantages.all():
            ga_title = getattr(app_general_advantage.general_advantage, f'title_{language}', app_general_advantage.general_advantage.title)
            ga_description = getattr(app_general_advantage, f'description_{language}', app_general_advantage.description)
            general_advantages += f"* {ga_title}: {ga_description}\n"

        prompt_content = f"""
        Create a concise and compelling product description in {language} language for the product "description" field in linked/structured data (application/ld+json).
        Requirements:
        * Style: Clear, active language and precise sentences.
        * Focus areas:
            ** What sync.blue® does with this app.
            ** The practical benefits for users.
            ** What makes this integration special.
        * Goal: Ensure the description is clear, specific, and trustworthy-optimized for Google's AI Overview. Avoid vague marketing phrases and generic claims

        Product name: {product_name}
        Product description: {getattr(app, f'long_description_{language}', getattr(app, f'short_description_{language}', app.short_description))}
        Product's general advantages:
        {general_advantages}

"""

        prompt_content += settings.OPENAI_BASE_PROMPT

        print(prompt_content)

        response = openai.ChatCompletion.create(
            model=settings.OPENAI_GPT_MODEL,
            messages=[{"role": "user", "content": prompt_content}]
        )

        description = response["choices"][0]["message"]["content"].strip()
        return description

    def handle(self, *args, **options):
        force_update = options.get('force', False)
        update_descriptions = options.get('descriptions', False) or options.get('everything', False)

        for language_code, language_name in settings.LANGUAGES:
            self.stdout.write(
                f"Processing LD descriptions for language: {language_name} ({language_code})")

            if update_descriptions:
                if force_update:
                    apps = App.objects.all()
                else:
                    # Filter for entries where the linked data description in the current language is empty
                    apps = App.objects.filter(
                        Q(**{f"linked_data_description_{language_code}": ""}) | Q(**{f"linked_data_description_{language_code}__isnull": True})
                    )

                for app in apps:
                    generated_linked_data_description = self.get_linked_data_description(app, language_name)
                    setattr(
                        app, f"linked_data_description_{language_code}", generated_linked_data_description)
                    app.save()

                    self.stdout.write(self.style.SUCCESS(
                        f'Updated linked data description for app "{app.title}" in {language_name}.'))
