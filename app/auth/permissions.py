# Service -> set of allowed actions
SERVICE_PERMISSIONS: dict[str, set[str]] = {
    "video-ingestion": {
        "insert_videos_batch",
        "get_existing_video_ids",
        "mark_video_visited",
        "get_visited_video_ids",
        "get_videos_count",
        "get_video_by_id",
        "get_batches_by_machine",
    },
    "machine-manager": {
        "create_machine",
        "get_machine",
        "get_machine_by_api_key",
        "list_machines",
        "update_machine",
        "heartbeat",
        "increment_stats",
    },
    "search-query": {
        "import_queries",
        "lock_next",
        "complete",
        "release",
        "unlock_stale",
        "list_queries",
        "get_stats",
    },
    "api-gateway": {
        "get_machine_by_api_key",
        "heartbeat",
    },
}


def is_action_allowed(service_id: str, action: str) -> bool:
    return action in SERVICE_PERMISSIONS.get(service_id, set())
