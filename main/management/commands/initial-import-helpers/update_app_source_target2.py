from bs4 import BeautifulSoup
from django.core.management.base import BaseCommand
from main.models import App

class Command(BaseCommand):
    help = 'Update app data from the provided HTML file.'

    def handle(self, *args, **options):
        # Parse the HTML file
        with open('/vagrant/sb-landingpages-2023/main/management/commands/import.html', 'r', encoding='utf-8') as file:
            soup = BeautifulSoup(file, 'html.parser')
        
        # Locate the table that contains the app data
        table = soup.find('table')
        if not table:
            self.stderr.write('No table found in the provided HTML file.')
            return

        # Extract data from the table
        rows = table.find_all('tr')
        for row in rows[1:]:  # Skip header
            columns = row.find_all('td')
            if len(columns) < 3:
                continue

            title = columns[0].get_text(strip=True)
            is_sync_source = columns[1].get_text(strip=True).lower() == 'ja'
            is_sync_target = columns[2].get_text(strip=True).lower() == 'ja'

            # Update the app in the local DB
            try:
                app = App.objects.get(title=title)
                app.is_sync_source = is_sync_source
                app.is_sync_target = is_sync_target
                app.save()
                self.stdout.write(f'Successfully updated {title}.')
            except App.DoesNotExist:
                self.stderr.write(f'App with title {title} does not exist in the local DB.')

        self.stdout.write('Update process completed.')
