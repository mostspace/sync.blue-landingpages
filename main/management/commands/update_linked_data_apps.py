from django.core.management.base import BaseCommand
from django.conf import settings
from django.db.models import Q
from django.contrib.contenttypes.models import ContentType
from main.linked_data import AppLinkedDataGenerator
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
                    generator = AppLinkedDataGenerator(app)
                    generator.update_linked_data_description(language_code)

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
                    if force_update:
                        app.faqs.all().delete()  # clear existing FAQs if force update is enabled

                    generator = AppLinkedDataGenerator(app)
                    generator.update_linked_data_faq(language_code)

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
                    generator = AppLinkedDataGenerator(app)
                    app_unanswered_faqs = app.faqs.filter(
                        Q(**{f'answer_{language_code}': ""}) | Q(**{f'answer_{language_code}__isnull': True})
                    )  # get all FAQs without answers for current app
                    app_answered_faqs_amount = app.faqs.filter(
                        Q(**{f'answer_{language_code}__isnull': False}) & ~Q(**{f'answer_{language_code}': ""})
                    ).count()
                    generator.update_linked_data_faq(language_code,
                                                     [getattr(app_faq, f'question_{language_code}') for app_faq in app_unanswered_faqs],
                                                     amount=5 - app_answered_faqs_amount)

                    processed_apps.add(app.id)

                self.stdout.write(self.style.SUCCESS(f'Updated linked data FAQs for {language_name}.'))
