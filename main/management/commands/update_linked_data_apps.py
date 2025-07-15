from django.db.models import Model
from main.linked_data import UpdateLinkedDataCommand
from main.models import App


class Command(UpdateLinkedDataCommand):
    help = "Generates description for linked data (application/ld+json) for apps"

    def _get_model_class(self) -> type[Model]:
        return App
