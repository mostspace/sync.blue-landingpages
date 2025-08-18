from django.core.management.base import BaseCommand
from django.core.management import call_command


class Command(BaseCommand):
    help = 'Run all update description scripts.'

    def handle(self, *args, **options):
        commands = [
            'update_app_long_descriptions',
            'update_app_short_descriptions',
            'update_appgeneraladvantage_descriptions',
            'update_appusecase_descriptions',
            'update_combinations',
            'update_sync_descriptions',
            'update_sync_generaladvantage_descriptions',
            'update_sync_usecase_descriptions',
            # 'update_linked_data_apps',
            # 'update_linked_data_combinations',
            # 'update_linked_data_syncs',
        ]

        for cmd in commands:
            self.stdout.write(f'Running {cmd}...')
            call_command(cmd)
