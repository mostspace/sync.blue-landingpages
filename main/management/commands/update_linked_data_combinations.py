from django.db.models import Model

from main.linked_data import UpdateLinkedDataCommand
from main.models import Combination


class Command(UpdateLinkedDataCommand):
    help = "Generates description for linked data (application/ld+json) for combinations"

    def _get_model_class(self) -> type[Model]:
        return Combination
