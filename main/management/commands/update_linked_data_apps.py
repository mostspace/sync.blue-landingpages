import json
import openai
from django.core.management.base import BaseCommand
from django.conf import settings
from django.db.models import Q
from django.contrib.contenttypes.models import ContentType
from main.models import FAQ, App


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
        parser.add_argument(
            '--faqs',
            action='store_true',
            default=False,
            help='Generate FAQs for linked data',
        )

    def get_linked_data_description(self, app: App, language: str):
        requirements = f"""
        Create a concise and compelling product description in {language} language for the product "description" field in linked/structured data (application/ld+json).
        Requirements:
        * Style: Clear, active language and precise sentences.
        * Focus areas:
            ** What sync.blue® does with this app.
            ** The practical benefits for users.
            ** What makes this integration special.
        * Goal: Ensure the description is clear, specific, and trustworthy-optimized for Google's AI Overview. Avoid vague marketing phrases and generic claims
        """

        return self._generate_linked_data(app, language, requirements)

    def get_linked_data_faq(self, app: App, language: str, existing_questions: list = [], amount: int = 5):
        requirements = f"""
        Generate {amount} FAQ questions and answers in {language} language for the FAQPage type in linked/structured data (application/ld+json).
        Requirements:
        * Content Basis: FAQs must be based on real, common user questions about the specific sync.blue® app integration.
        * Language Style: Use clear, active, and precise wording. Be specific and user-focused.
        * Content Value: Each FAQ should provide concrete, useful information.
        * SEO Focus: Optimize for Google's AI Overview by being concise, informative, and directly answering common queries.
        """

        if existing_questions:
            requirements += f"""
        Use existing questions below - for them generate answers only; and generate rest of the questions and answers to have 5 in total:
        {"\n".join([f'* {question}' for question in existing_questions])}
        """

        requirements += """
        Provide the questions and answers in a JSON format: [{"question": "Question text", "answer": "Answer text"},{"question": "Question 2 text", "answer": "Answer 2 text"}, ...]
        Only return the JSON, not wrapped into markdown or any other format.
        """

        return self._generate_linked_data(app, language, requirements)

    def _generate_linked_data(self, app: App, language: str, requirements: str):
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
        {requirements}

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

        result = response["choices"][0]["message"]["content"].strip()
        print("Generated linked data content: " + result)
        return result

    def handle(self, *args, **options):
        force_update = options.get('force', False)
        everything = options.get('everything', True)
        update_descriptions = options.get('descriptions', False)
        update_faqs = options.get('faqs', False)
        if update_descriptions or update_faqs:
            everything = False

        for language_code, language_name in settings.LANGUAGES:
            if update_descriptions or everything:
                self.stdout.write(f"Processing LD descriptions for language: {language_name} ({language_code})")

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

            if update_faqs or everything:
                if force_update:
                    apps = App.objects.all()
                else:
                    apps = App.objects.filter(
                        Q(faqs__isnull=True) | Q(**{f'faqs__question_{language_code}': ""}) | Q(**{f'faqs__question_{language_code}__isnull': True})
                    ).distinct()

                self.stdout.write(f"Processing apps without FAQs for language: {language_name} ({language_code})")
                for app in apps:
                    print(f"Processing app: {app.title}")
                    generated_faqs = json.loads(self.get_linked_data_faq(app, language_name))
                    if force_update:
                        app.faqs.all().delete()  # clear existing FAQs if force update is enabled

                    for faq in generated_faqs:
                        faq_entity = FAQ.objects.filter(
                            content_type=ContentType.objects.get_for_model(App),
                            object_id=app.id
                        ).filter(
                            Q(**{f'question_{language_code}': ""}) | Q(**{f'question_{language_code}__isnull': True})
                        ).first()  # get the first FAQ entity without a question in the current language

                        if not faq_entity:
                            # Create a new FAQ entity if above returns nothing
                            faq_entity = app.faqs.create()

                        setattr(faq_entity, f'question_{language_code}', faq['question'])
                        setattr(faq_entity, f'answer_{language_code}', faq['answer'])
                        faq_entity.save()

                self.stdout.write("Processing FAQs without answers")
                faq_without_answers = FAQ.objects.filter(
                    content_type=ContentType.objects.get_for_model(App)
                ).filter(
                    Q(**{f'answer_{language_code}': ""}) | Q(**{f'answer_{language_code}__isnull': True})
                ).exclude(
                    Q(**{f'question_{language_code}': ""}) | Q(**{f'question_{language_code}__isnull': True})
                )

                processed_apps = set()
                for unanswered_faq in faq_without_answers:
                    app: App = unanswered_faq.related_object
                    if app.id in processed_apps:
                        continue

                    print(f"Processing app: {app.title}")
                    app_unanswered_faqs = app.faqs.filter(
                        Q(**{f'answer_{language_code}': ""}) | Q(**{f'answer_{language_code}__isnull': True})
                    )  # get all FAQs without answers for current app
                    app_answered_faqs_amount = app.faqs.filter(
                        Q(**{f'answer_{language_code}__isnull': False}) & ~Q(**{f'answer_{language_code}': ""})
                    ).count()
                    generated_faqs = json.loads(
                        self.get_linked_data_faq(app, language_name,
                                                 [getattr(app_faq, f'question_{language_code}') for app_faq in app_unanswered_faqs],
                                                 amount=5 - app_answered_faqs_amount)
                    )[:5 - app_answered_faqs_amount]  # sometimes LLMs can't do math correctly
                    for faq in generated_faqs:
                        faq_entity = FAQ.objects.filter(
                            content_type=ContentType.objects.get_for_model(App),
                            object_id=app.id
                        ).filter(
                            Q(**{f'question_{language_code}': faq['question']})
                        ).filter(
                            Q(**{f'answer_{language_code}': ""}) | Q(**{f'answer_{language_code}__isnull': True})
                        ).first()  # update the existing FAQ entity with the same question

                        if not faq_entity:
                            print(f"FAQ entity not found for question: {faq['question']}")
                            # Create a new FAQ entity if it doesn't exist
                            faq_entity = app.faqs.create()
                            setattr(faq_entity, f'question_{language_code}', faq['question'])

                        setattr(faq_entity, f'answer_{language_code}', faq['answer'])
                        faq_entity.save()

                    processed_apps.add(app.id)

                self.stdout.write(self.style.SUCCESS(f'Updated linked data FAQs for {language_name}.'))
