from django.core.management.base import BaseCommand
from PIL import Image
from main.models import App

class Command(BaseCommand):
    help = "Convert app logos from PNG to WebP"

    def handle(self, *args, **options):
        apps_with_png_logos = App.objects.filter(logo__iendswith='.png')
        
        for app in apps_with_png_logos:
            img_path = app.logo.path.replace('/static/','/main/static/')
            img = Image.open(img_path)
            webp_path = img_path.replace('.png', '.webp')
            img.save(webp_path, 'WEBP')
            app.logo.name = app.logo.name.replace('.png', '.webp')
            app.save()
            self.stdout.write(self.style.SUCCESS(f'Successfully converted logo for app: {app.title}'))
