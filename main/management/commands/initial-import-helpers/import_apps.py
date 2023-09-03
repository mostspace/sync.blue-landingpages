import csv
import os
import requests
from django.core.management.base import BaseCommand
from django.core.files import File
from django.core.files.temp import NamedTemporaryFile
from main.models import App

class Command(BaseCommand):
    help = 'Imports apps from a given CSV file'

    def add_arguments(self, parser):
        parser.add_argument('file_path', type=str, help='Path to the CSV file')

    def handle(self, *args, **kwargs):
        file_path = kwargs['file_path']

        with open(file_path, 'r') as file:
            reader = csv.DictReader(file)

            for row in reader:
                title = row['app label']

                # Print app title during import
                self.stdout.write(f"Importing {title}...")

                # Skip if the app title already exists
                if App.objects.filter(title=title).exists():
                    self.stdout.write(f"{title} already exists. Skipping.")
                    continue

                slug = title.lower().replace(" ", "-")
                app_instance = App(
                    slug=slug,
                    title=title,
                    is_sync_source=row['is source info'] == '1.0',
                    is_sync_target=row['is target info'] == '1.0',
                )

                # Fetch and save the logo image if the URL doesn't return a 404
                logo_url = row['logo url']
                response = requests.get(logo_url)
                
                if response.status_code == 200:
                    img_temp = NamedTemporaryFile(delete=True)
                    img_temp.write(response.content)
                    img_temp.flush()

                    app_instance.logo.save(os.path.basename(logo_url), File(img_temp))
                else:
                    self.stdout.write(f"Failed to fetch logo for {title} from {logo_url}. Status code: {response.status_code}")

                app_instance.save()

        self.stdout.write(self.style.SUCCESS('Successfully imported apps from CSV'))
