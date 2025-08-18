from django.db.models import Model, Q
from django.db.models.query import QuerySet

from main.linked_data import UpdateLinkedDataCommand
from main.models import SyncDescription, SyncCombinationAllowed


class Command(UpdateLinkedDataCommand):
    help = "Generates description for linked data (application/ld+json) for syncs"

    def _get_model_class(self) -> type[Model]:
        return SyncDescription

    def _filter_entities(self, entities: QuerySet) -> QuerySet:
        allowed_combinations = SyncCombinationAllowed.objects.values_list('app1', 'app2')
        q_objects = Q()
        for app1_id, app2_id in allowed_combinations:
            q_objects |= Q(app1_id=min(app1_id, app2_id), app2_id=max(app1_id, app2_id))  # SyncDescription forces app1 < app2
        return entities.filter(q_objects)
