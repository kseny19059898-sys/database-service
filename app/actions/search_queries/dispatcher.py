from __future__ import annotations

from app.actions.search_queries import import_queries
from app.actions.search_queries import lock_next
from app.actions.search_queries import complete
from app.actions.search_queries import release
from app.actions.search_queries import unlock_stale
from app.actions.search_queries import list as list_queries_module
from app.actions.search_queries import get_stats

ACTIONS: dict[str, object] = {
    "import_queries": import_queries.execute,
    "lock_next": lock_next.execute,
    "complete": complete.execute,
    "release": release.execute,
    "unlock_stale": unlock_stale.execute,
    "list_queries": list_queries_module.execute,
    "get_stats": get_stats.execute,
}
