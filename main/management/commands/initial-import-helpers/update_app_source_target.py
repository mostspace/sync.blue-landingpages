import csv
import requests
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from main.models import App

class Command(BaseCommand):
    help = 'Update App instances based on provided CSV file'

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help='Path to the CSV file containing app data.')

    def handle(self, *args, **kwargs):
        csv_file_path = kwargs['csv_file']

        with open(csv_file_path, 'r') as csv_file:
            reader = csv.DictReader(csv_file)

            for row in reader:
                app_label = row['app label']
                is_source_info = row['is source info'] == '1'
                is_target_info = row['is target info'] == '1'
                logo_url = row['logo url']

                try:
                    app_instance = App.objects.get(title=app_label)
                    app_instance.is_sync_source = is_source_info
                    app_instance.is_sync_target = is_target_info

                    # Update logo if it's different
                    if app_instance.logo.url != logo_url:
                        logo_response = requests.get(logo_url)
                        logo_name = logo_url.split('/')[-1]
                        app_instance.logo.save(logo_name, ContentFile(logo_response.content))

                    app_instance.save()
                    self.stdout.write(self.style.SUCCESS(f'Updated {app_label} successfully.'))

                except App.DoesNotExist:
                    self.stdout.write(self.style.ERROR(f'App with label {app_label} not found.'))

