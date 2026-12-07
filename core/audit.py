
from .models import AuditLog


def log_action(
    actor,
    action,
    entity,
    result='SUCCESS',
    old_state=None,
    new_state=None
):
    AuditLog.objects.create(
        actor=actor,
        action=action,
        entity_type=entity.__class__.__name__,
        entity_id=entity.id,
        old_state=old_state,
        new_state=new_state,
        result=result
    )
