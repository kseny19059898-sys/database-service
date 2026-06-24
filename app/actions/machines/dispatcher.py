from __future__ import annotations

from app.actions.machines import create
from app.actions.machines import get
from app.actions.machines import get_by_api_key
from app.actions.machines import list as list_machines
from app.actions.machines import update
from app.actions.machines import heartbeat
from app.actions.machines import increment_stats

ACTIONS: dict[str, object] = {
    "create_machine": create.execute,
    "get_machine": get.execute,
    "get_machine_by_api_key": get_by_api_key.execute,
    "list_machines": list_machines.execute,
    "update_machine": update.execute,
    "heartbeat": heartbeat.execute,
    "increment_stats": increment_stats.execute,
}
