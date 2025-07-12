from django.db.models import Model

from main.linked_data import UpdateLinkedDataCommand
from main.models import SyncDescription


class Command(UpdateLinkedDataCommand):
    help = "Generates description for linked data (application/ld+json) for syncs"

    def _get_model_class(self) -> type[Model]:
        return SyncDescription
