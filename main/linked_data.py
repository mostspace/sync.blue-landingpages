from abc import ABC, abstractmethod
import re

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db.models import Model, Q
from django.db.models.query import QuerySet
from django.utils import translation
from django.utils.translation import gettext as _
from openai import OpenAI

from main.models import App, FAQ, SyncDescription, SyncGeneralAdvantage, Combination


class LinkedDataGenerator(ABC):
    """
    Abstract base class for generating linked data in JSON-LD format.
    """

    def get_linked_data_description(self, language: str):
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

        return self._generate_linked_data(language, requirements)

    def _get_linked_data_faq_questions(self, language: str, existing_questions: list = [], amount: int = 5):
        requirements = f"""
        Generate {amount} FAQ questions (without answers) in {language} language for the FAQPage type in linked/structured data (application/ld+json).
        Requirements:
        * Content Basis: questions must be based on real, common user questions about the specific sync.blue® app integration.
        * Language Style: Use clear, active, and precise wording. Be specific and user-focused.
        * Content Value: Each question should be targeted to elicit concrete, useful information.
        * SEO Focus: Optimize for Google's AI Overview by being concise, informative, and directly answering common queries.
        """

        if existing_questions:
            existing_questions_str = "\n".join([f'* {question}' for question in existing_questions])
            requirements += f"""
            There are existing questions below - do not repeat them, generate new questions only:
            {existing_questions_str}
            """

        requirements += """
        Put each question into a separate line, do not wrap them into markdown or any other format.
        """

        return self._generate_linked_data(language, requirements)

    def _get_answer_for_faq_question(self, language: str, question: str):
        requirements = f"""
        Generate answer to a FAQ question in {language} language for the FAQPage type in linked/structured data (application/ld+json).
        Requirements:
        * Content Basis: answer must be specific to the sync.blue® app integration.
        * Language Style: Use clear, active, and precise wording. Be specific and user-focused.
        * Content Value: Answer should provide concrete, useful information.
        * Do not make statements, claims or assumptions related to security or encryption.
        * Validate answers, do not hallucinate information.
        * SEO Focus: Optimize for Google's AI Overview by being concise, informative, and directly answering common queries.

        Question: "{question}"

        Provide answer only, do not wrap it into markdown or any other format. Keep it on one line, do not use new lines or bullet points.
        """

        return self._generate_linked_data(language, requirements, use_web_search=True)

    def _translate_existing_faq_questions(self, language: str, existing_questions: list):
        requirements = f"""
        Translate FAQ questions below to {language} language for the FAQPage type in linked/structured data (application/ld+json):
        """

        requirements += "\n".join([f'* {question}' for question in existing_questions])

        requirements += """
        Put each translated question into a separate line, do not wrap them into markdown or any other format.
        """

        return self._generate_linked_data(language, requirements)

    def _translate_existing_faq_answer(self, language: str, existing_answer: str):
        requirements = f"""
        Translate FAQ answer below to {language} language for the FAQPage type in linked/structured data (application/ld+json):
        """

        requirements += existing_answer

        requirements += """
        Just translate it and do not wrap result into markdown or any other format.
        """

        return self._generate_linked_data(language, requirements)

    @abstractmethod
    def _get_product_specific_prompt_part(self, language: str) -> str:
        """
        Abstract method to get product-specific prompt part.
        Should be implemented in subclasses to provide specific requirements.
        """
        pass

    @abstractmethod
    def _get_product_name(self, language: str) -> str:
        """
        Abstract method to get the product name.
        Should be implemented in subclasses to provide specific product title.
        """
        pass

    def _generate_linked_data(self, language: str, requirements: str, use_web_search: bool = False):
        openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)

        prompt_content = f"""
        {requirements}

        Product title: {self._get_product_name(language)}
        """

        prompt_content += self._get_product_specific_prompt_part(language)
        prompt_content += f"Pay attention to the language of result - it must be {language} - this is ISO code.\n"
        prompt_content += "Use information from reliable sources, such as sync.blue® help center (https://help.sync.blue), do not hallucinate information.\n"
        prompt_content += settings.OPENAI_BASE_PROMPT

        openai_params = {
            "model": settings.OPENAI_GPT_MODEL,
        }
        if use_web_search:
            openai_params["tools"] = [{"type": "web_search_preview"}]
            openai_params["tool_choice"] = {"type": "web_search_preview"}
            prompt_content += "\nDo not include links to web sources in the result in markdown, html or any other format, respond with plain text only."

        openai_params["input"] = prompt_content

        print(prompt_content)

        response = openai_client.responses.create(**openai_params)

        result = response.output_text.strip()
        print("Generated linked data content: " + result)
        if use_web_search:
            #  with websearch LLM puts source links at the end of the response in parenthesis, ignoring prompt instructions, so we need to remove them
            result = re.sub(r'\.\s*\(.*\)\s*$', '.', result).strip()

        return result

    @abstractmethod
    def _get_entity_for_update(self) -> Model:
        """
        Abstract method to get the entity for update.
        Should be implemented in subclasses to return the appropriate model instance.
        """
        pass

    def update_linked_data_description(self, language: str):
        """
        Update the linked data description for the app in the specified language.
        """
        generated_description = self.get_linked_data_description(language)
        entity = self._get_entity_for_update()
        setattr(entity, f"linked_data_description_{language}", generated_description)
        entity.save()

    def _check_existing_questions_for_translations(self, language: str, existing_faqs: list[FAQ]):
        questions_to_be_translated = []
        for existing_question in existing_faqs:
            if not getattr(existing_question, f'question_{language}', None):
                for language_code, language_name in settings.LANGUAGES:
                    if language_code != language and getattr(existing_question, f'question_{language_code}', None):
                        questions_to_be_translated.append(getattr(existing_question, f'question_{language_code}'))
                        break

        print(f"Questions to be translated: {questions_to_be_translated}")
        if questions_to_be_translated:
            translated_questions = [s for s in self._translate_existing_faq_questions(language, questions_to_be_translated).splitlines() if s.strip()]  # filter out empty strings
            for i, question in enumerate(translated_questions):
                if i < len(existing_faqs):
                    setattr(existing_faqs[i], f'question_{language}', question.strip())
                    existing_faqs[i].save()

        return existing_faqs

    def _translate_existing_answers(self, language: str, existing_faqs: list[FAQ]):
        for existing_faq in existing_faqs:
            if not getattr(existing_faq, f'answer_{language}', None):
                for language_code, language_name in settings.LANGUAGES:
                    if language_code != language and getattr(existing_faq, f'answer_{language_code}', None):
                        setattr(existing_faq, f'answer_{language}', self._translate_existing_faq_answer(language, getattr(existing_faq, f'answer_{language_code}')))
                        existing_faq.save()
                        break

    def update_linked_data_faq(self, language: str, existing_faqs: list[FAQ] = [], amount: int = 5):
        """
        Update the linked data FAQs for the app in the specified language.
        """

        # Step 1 - check if we have existing questions in other languages and translate them
        if existing_faqs:
            existing_faqs = self._check_existing_questions_for_translations(language, existing_faqs)

        entity = self._get_entity_for_update()
        # Step 2 - generate new questions if needed
        if len(existing_faqs) < amount:
            new_questions = self._get_linked_data_faq_questions(
                language, [getattr(question, f'question_{language}') for question in existing_faqs], amount - len(existing_faqs)
            )
            new_questions = [s for s in new_questions.splitlines() if s.strip()]  # filter out empty strings
            for question in new_questions[:amount - len(existing_faqs)]:  # sometimes LLMs can't do math correctly
                faq_entity = entity.faqs.create()
                setattr(faq_entity, f'question_{language}', question.strip())
                faq_entity.save()

        # Step 3 - translate existing answers if needed
        if existing_faqs:
            self._translate_existing_answers(language, existing_faqs)

        # Step 4 - generate answers for existing questions
        for faq in entity.faqs.filter(
            Q(**{f'answer_{language}': ""}) | Q(**{f'answer_{language}__isnull': True})
        ).exclude(
            Q(**{f'question_{language}': ""}) | Q(**{f'question_{language}__isnull': True})
        ):
            answer = self._get_answer_for_faq_question(language, getattr(faq, f'question_{language}'))
            setattr(faq, f'answer_{language}', answer)
            faq.save()


class AppLinkedDataGenerator(LinkedDataGenerator):
    """
    Class to generate linked data for App model.
    """

    def __init__(self, app: App):
        super().__init__()
        self.app = app

    def _get_product_name(self, language: str) -> str:
        return _("Sync %(app_title)s contacts easily & securely") % {'app_title': self.app.title}

    def _get_product_specific_prompt_part(self, language: str) -> str:
        general_advantages = ""
        for app_general_advantage in self.app.app_general_advantages.all():
            ga_title = getattr(app_general_advantage.general_advantage, f'title_{language}', app_general_advantage.general_advantage.title)
            ga_description = getattr(app_general_advantage, f'description_{language}', app_general_advantage.description)
            general_advantages += f"* {ga_title}: {ga_description}\n"

        return f"""
            Product description: {getattr(self.app, f'long_description_{language}', getattr(self.app, f'short_description_{language}', self.app.short_description))}
            Product's general advantages:
            {general_advantages}
        """

    def _get_entity_for_update(self) -> App:
        return self.app


class SyncLinkedDataGenerator(LinkedDataGenerator):
    """
    Class to generate linked data for syncs
    """

    def __init__(self, sync: SyncDescription):
        super().__init__()
        self.sync = sync

    def _get_product_name(self, language: str) -> str:
        return _("Sync %(app1_title)s contacts with %(app2_title)s seamlessly") % {'app1_title': self.sync.app1.title, 'app2_title': self.sync.app2.title}

    def _get_product_specific_prompt_part(self, language: str) -> str:
        general_advantages = ""
        for sync_general_advantage in SyncGeneralAdvantage.objects.filter(app1=self.sync.app1, app2=self.sync.app2):
            ga_title = getattr(sync_general_advantage.general_advantage, f'title_{language}', sync_general_advantage.general_advantage.title)
            ga_description = getattr(sync_general_advantage, f'description_{language}', sync_general_advantage.description)
            general_advantages += f"* {ga_title}: {ga_description}\n"

        return f"""
            Product description: {getattr(self.sync, f'description_{language}', self.sync.description)}
            Product's general advantages:
            {general_advantages}
        """

    def _get_entity_for_update(self) -> SyncDescription:
        return self.sync


class CombinationLinkedDataGenerator(LinkedDataGenerator):
    """
    Class to generate linked data for combinations
    """

    def __init__(self, combination: Combination):
        super().__init__()
        self.combination = combination

    def _get_product_name(self, language: str) -> str:
        return getattr(self.combination, f'title_{language}', self.combination.title) or super()._get_product_name(language)

    def _get_product_specific_prompt_part(self, language: str) -> str:
        details = ""
        for paragraph in self.combination.paragraphs.all():
            title = getattr(paragraph, f'title_{language}', paragraph.title)
            description = getattr(paragraph, f'paragraph_{language}', paragraph.paragraph)
            details += f"* {title}: {description}\n"

        return f"""
            Product description: {getattr(self.combination, f'description_{language}', self.combination.description)}
            Details about product and it's features:
            {details}
        """

    def _get_entity_for_update(self) -> Combination:
        return self.combination


class UpdateLinkedDataCommand(BaseCommand):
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
        parser.add_argument(
            '--entity-id',
            type=int,
            help='ID of the entity to update',
            required=False
        )

    def _get_generator(self, entity: Model) -> LinkedDataGenerator:
        """
        Get the appropriate linked data generator based on the model class.
        """
        if isinstance(entity, App):
            return AppLinkedDataGenerator(app=entity)
        elif isinstance(entity, SyncDescription):
            return SyncLinkedDataGenerator(sync=entity)
        elif isinstance(entity, Combination):
            return CombinationLinkedDataGenerator(combination=entity)
        else:
            raise ValueError(f"Unsupported model class: {entity.__class__.__name__}")

    def _get_model_class(self) -> type[Model]:
        """
        Get the model class for which linked data should be updated.
        This method should be overridden in subclasses to return the appropriate model class.
        """
        raise NotImplementedError("Subclasses must implement _get_model_class().")

    def _filter_entities(self, entities: QuerySet) -> QuerySet:
        """
        Apply additional filtering to the queryset
        """
        return entities

    def handle(self, *args, **options):
        force_update = options.get('force', False)
        everything = options.get('everything', True)
        update_descriptions = options.get('descriptions', False)
        update_faqs = options.get('faqs', False)
        entity_id = options.get('entity_id', None)
        if update_descriptions or update_faqs:
            everything = False

        for language_code, language_name in settings.LANGUAGES:
            translation.activate(language_code)
            if update_descriptions or everything:
                self.stdout.write(f"Processing LD descriptions for language: {language_name} ({language_code})")

                if force_update:
                    entities = self._get_model_class().objects.all()
                else:
                    # Filter for entries where the linked data description in the current language is empty
                    entities = self._get_model_class().objects.filter(
                        Q(**{f"linked_data_description_{language_code}": ""}) | Q(**{f"linked_data_description_{language_code}__isnull": True})
                    )

                if entity_id is not None:
                    entities = entities.filter(id=entity_id)

                entities = self._filter_entities(entities)

                for entity in entities:
                    generator = self._get_generator(entity)
                    generator.update_linked_data_description(language_code)

                    self.stdout.write(self.style.SUCCESS(
                        f'Updated linked data description for entity "{entity}" in {language_name}.'))

            if update_faqs or everything:
                if force_update:
                    entities = self._get_model_class().objects.all()
                else:
                    entities = self._get_model_class().objects.filter(
                        Q(faqs__isnull=True) | Q(**{f'faqs__answer_{language_code}': ""}) | Q(**{f'faqs__answer_{language_code}__isnull': True})
                    ).distinct()

                if entity_id is not None:
                    entities = entities.filter(id=entity_id)

                entities = self._filter_entities(entities)

                for entity in entities:
                    print(f"Processing entity: {entity}")
                    if force_update:
                        entity.faqs.all().update(**{f'answer_{language_code}': None, f'question_{language_code}': None})  # clear existing FAQs if force update is enabled

                    generator = self._get_generator(entity)
                    generator.update_linked_data_faq(language_code, list(entity.faqs.all()))

                self.stdout.write(self.style.SUCCESS(f'Updated linked data FAQs for {language_name}.'))
