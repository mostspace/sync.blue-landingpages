from django.core.management.base import BaseCommand
from django.conf import settings
import os
from shutil import copyfile

from main.models import App  # Adjust the import to your actual app name

class Command(BaseCommand):
    help = 'Rename all existing app logos to "<slug>-logo.png" in both file system and DB.'

    def handle(self, *args, **options):
        apps = App.objects.filter(logo__isnull=False)

        for app in apps:
            original_path = app.logo.path
            new_filename = f"{app.slug}-logo.png"
            new_path = os.path.join(settings.MEDIA_ROOT, 'static/img/app_logos/', new_filename)
            new_path = os.path.abspath(new_path)  # Make sure it's an absolute path

            if original_path != new_path:
                # Rename the actual file
                if os.path.exists(original_path):
                    copyfile(original_path, new_path)
                    os.remove(original_path)

            # Update the DB reference
            app.logo.name = os.path.join('static/img/app_logos/', new_filename)
            app.save()

        self.stdout.write(self.style.SUCCESS('Successfully renamed app logos.'))
