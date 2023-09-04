import requests
from bs4 import BeautifulSoup
from PIL import Image
from io import BytesIO
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from main.models import App

class Command(BaseCommand):
    help = 'Update App logos by scraping from the provided URL'

    def handle(self, *args, **kwargs):
        response = requests.get("https://info.sync.blue/apps/de/")
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Assuming logos are in img tags with a specific class or attribute, adjust as needed
        logo_elements = soup.find_all('img', class_='__logo') 

        for logo_element in logo_elements:
            logo_url = logo_element['src']
            app_title = logo_element['alt'].replace(" Kontakte mit vielen anderen Apps synchronisieren", "")

            app_instance = App.objects.filter(title=app_title).first()
            if not app_instance:
                self.stdout.write(self.style.ERROR(f'App with title {app_title} not found.'))
                continue

            logo_response = requests.get(logo_url)
            logo_image = Image.open(BytesIO(logo_response.content))
            
            # Removing white pixels around the logo
            logo_image = logo_image.convert("RGBA")
            datas = logo_image.getdata()
            new_data = []
            for item in datas:
                if item[0] == 255 and item[1] == 255 and item[2] == 255:
                    new_data.append((255, 255, 255, 0))
                else:
                    new_data.append(item)
            logo_image.putdata(new_data)

            # Saving the processed logo to the App instance
            buffer = BytesIO()
            logo_image.save(buffer, format='PNG')
            app_instance.logo.save(f"{app_title}.png", ContentFile(buffer.getvalue()))
            app_instance.save()

            self.stdout.write(self.style.SUCCESS(f'Logo for {app_title} updated successfully.'))

