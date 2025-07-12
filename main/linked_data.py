from abc import ABC, abstractmethod
import json

from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.db.models import Model, Q
import openai

from main.models import App, FAQ


class LinkedDataGenerator(ABC):
    """
    Abstract base class for generating linked data in JSON-LD format.
    """

    def __init__(self, app: App):
        super().__init__()
        self.app = app  # it's everything about apps, so we'll have some app in any case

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

        return self._generate_linked_data(self.app, language, requirements)

    def get_linked_data_faq(self, language: str, existing_questions: list = [], amount: int = 5):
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

        return self._generate_linked_data(self.app, language, requirements)

    @abstractmethod
    def _get_product_specific_prompt_part(self, language: str) -> str:
        """
        Abstract method to get product-specific prompt part.
        Should be implemented in subclasses to provide specific requirements.
        """
        pass

    def _generate_linked_data(self, app: App, language: str, requirements: str):
        openai.api_key = settings.OPENAI_API_KEY

        if language == "de":
            product_name = f"{app.title} Kontakte einfach & sicher synchronisieren"
        else:
            product_name = f"Sync {app.title} contacts easily & securely"

        prompt_content = f"""
        {requirements}

        Product name: {product_name}
        """

        prompt_content += self._get_product_specific_prompt_part(language)

        prompt_content += settings.OPENAI_BASE_PROMPT

        print(prompt_content)

        response = openai.ChatCompletion.create(
            model=settings.OPENAI_GPT_MODEL,
            messages=[{"role": "user", "content": prompt_content}]
        )

        result = response["choices"][0]["message"]["content"].strip()
        print("Generated linked data content: " + result)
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

    def update_linked_data_faq(self, language: str, existing_questions: list = [], amount: int = 5):
        """
        Update the linked data FAQs for the app in the specified language.
        """

        generated_faqs = json.loads(self.get_linked_data_faq(language, existing_questions, amount))[:amount]  # sometimes LLMs can't do math correctly
        entity = self._get_entity_for_update()
        for faq in generated_faqs:
            faq_queryset = FAQ.objects.filter(
                content_type=ContentType.objects.get_for_model(entity.__class__),
                object_id=entity.id
            )
            if existing_questions:
                faq_queryset = faq_queryset.filter(
                    Q(**{f'question_{language}': faq['question']})
                ).filter(
                    Q(**{f'answer_{language}': ""}) | Q(**{f'answer_{language}__isnull': True})
                )  # looking for existing FAQ entry with the same question and without answer
            else:
                faq_queryset = faq_queryset.filter(
                    Q(**{f'question_{language}': ""}) | Q(**{f'question_{language}__isnull': True})
                )  # get the first FAQ entity without a question in the current language

            faq_entity = faq_queryset.first()
            if not faq_entity:
                # Create a new FAQ entity if above returns nothing
                faq_entity = entity.faqs.create()

            setattr(faq_entity, f'question_{language}', faq['question'])
            setattr(faq_entity, f'answer_{language}', faq['answer'])
            faq_entity.save()


class AppLinkedDataGenerator(LinkedDataGenerator):
    """
    Class to generate linked data for App model.
    """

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
