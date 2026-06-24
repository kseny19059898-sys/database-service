from __future__ import annotations
import uuid
from typing import Optional

from .schemas import (
    VideoData, BatchMetadata, MachineData, SearchQueryData,
    InsertBatchResponse, CreateMachineResponse, LockNextResponse,
    ImportQueriesResponse, GetStatsResponse,
)


class DatabaseServiceClient:
    def __init__(self, rabbitmq_url: str, service_id: str, service_secret: str):
        self.rabbitmq_url = rabbitmq_url
        self.service_id = service_id
        self.service_secret = service_secret
        self._broker = None

    async def connect(self):
        from faststream.rabbit import RabbitBroker
        self._broker = RabbitBroker(self.rabbitmq_url)
        await self._broker.start()

    async def disconnect(self):
        if self._broker:
            await self._broker.close()

    async def __aenter__(self):
        await self.connect()
        return self

    async def __aexit__(self, *args):
        await self.disconnect()

    async def _call(self, queue: str, action: str, payload: dict, timeout: float = 30.0) -> dict:
        """Send RPC request and return response data."""
        request_id = str(uuid.uuid4())

        message = {
            "request_id": request_id,
            "caller_service": self.service_id,
            "caller_instance": "",
            "action": action,
            "payload": payload,
            "timeout_ms": int(timeout * 1000),
        }
        headers = {
            "x-service-id": self.service_id,
            "x-service-secret": self.service_secret,
            "x-request-id": request_id,
        }

        response = await self._broker.publish(
            message,
            queue=queue,
            headers=headers,
            rpc=True,
            rpc_timeout=timeout,
        )

        if response.get("status") == "error":
            error = response.get("error", {})
            from db_service_client.exceptions import raise_for_error
            raise_for_error(
                error.get("code", "UNKNOWN"),
                error.get("message", "Unknown error"),
                error.get("details"),
            )

        return response.get("data", {})

    # ------------------------------------------------------------------
    # Video methods
    # ------------------------------------------------------------------

    async def insert_videos_batch(
        self, metadata: BatchMetadata, videos: list[VideoData]
    ) -> InsertBatchResponse:
        data = await self._call("db.rpc.videos", "insert_videos_batch", {
            "batch_metadata": metadata.model_dump(mode="json"),
            "videos": [v.model_dump(mode="json") for v in videos],
        })
        return InsertBatchResponse(**data)

    async def get_video_by_id(self, video_id: str) -> dict | None:
        data = await self._call("db.rpc.videos", "get_video_by_id", {"video_id": video_id})
        return data.get("video")

    async def get_existing_video_ids(self, video_ids: list[str]) -> list[str]:
        data = await self._call("db.rpc.videos", "get_existing_video_ids", {"video_ids": video_ids})
        return data.get("existing", [])

    async def mark_video_visited(self, video_id: str, machine_id: int) -> bool:
        data = await self._call("db.rpc.videos", "mark_video_visited", {
            "video_id": video_id,
            "machine_id": machine_id,
        })
        return data.get("success", False)

    async def get_visited_video_ids(self, limit: int = 10000) -> list[str]:
        data = await self._call("db.rpc.videos", "get_visited_video_ids", {"limit": limit})
        return data.get("ids", [])

    async def get_videos_count(self) -> int:
        data = await self._call("db.rpc.videos", "get_videos_count", {})
        return data.get("count", 0)

    async def get_batches_by_machine(self, machine_id: int, limit: int = 100) -> list:
        data = await self._call("db.rpc.videos", "get_batches_by_machine", {
            "machine_id": machine_id,
            "limit": limit,
        })
        return data.get("batches", [])

    # ------------------------------------------------------------------
    # Machine methods
    # ------------------------------------------------------------------

    async def create_machine(self, name: str) -> CreateMachineResponse:
        data = await self._call("db.rpc.machines", "create_machine", {"name": name})
        return CreateMachineResponse(**data)

    async def get_machine(self, machine_id: int) -> dict | None:
        data = await self._call("db.rpc.machines", "get_machine", {"machine_id": machine_id})
        return data.get("machine")

    async def get_machine_by_api_key(self, api_key: str) -> dict | None:
        data = await self._call("db.rpc.machines", "get_machine_by_api_key", {"api_key": api_key})
        return data.get("machine")

    async def list_machines(self, limit: int = 100, offset: int = 0) -> dict:
        return await self._call("db.rpc.machines", "list_machines", {
            "limit": limit,
            "offset": offset,
        })

    async def update_machine(self, machine_id: int, is_active: bool) -> bool:
        data = await self._call("db.rpc.machines", "update_machine", {
            "machine_id": machine_id,
            "is_active": is_active,
        })
        return data.get("success", False)

    async def heartbeat(self, machine_id: int) -> bool:
        data = await self._call("db.rpc.machines", "heartbeat", {"machine_id": machine_id})
        return data.get("success", False)

    async def increment_stats(self, machine_id: int, videos: int = 0, queries: int = 0) -> bool:
        data = await self._call("db.rpc.machines", "increment_stats", {
            "machine_id": machine_id,
            "videos": videos,
            "queries": queries,
        })
        return data.get("success", False)

    # ------------------------------------------------------------------
    # Search query methods
    # ------------------------------------------------------------------

    async def import_queries(self, queries: list[str]) -> ImportQueriesResponse:
        data = await self._call("db.rpc.search_queries", "import_queries", {"queries": queries})
        return ImportQueriesResponse(**data)

    async def lock_next_query(self, machine_id: int) -> dict | None:
        data = await self._call("db.rpc.search_queries", "lock_next", {"machine_id": machine_id})
        return data.get("query")

    async def complete_query(self, query_id: int, machine_id: int) -> bool:
        data = await self._call("db.rpc.search_queries", "complete", {
            "query_id": query_id,
            "machine_id": machine_id,
        })
        return data.get("success", False)

    async def release_query(self, query_id: int, machine_id: int) -> bool:
        data = await self._call("db.rpc.search_queries", "release", {
            "query_id": query_id,
            "machine_id": machine_id,
        })
        return data.get("success", False)

    async def unlock_stale_queries(self, timeout_hours: int = 2) -> int:
        data = await self._call("db.rpc.search_queries", "unlock_stale", {
            "timeout_hours": timeout_hours,
        })
        return data.get("unlocked", 0)

    async def list_queries(
        self,
        status: Optional[str] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> dict:
        return await self._call("db.rpc.search_queries", "list_queries", {
            "status": status,
            "limit": limit,
            "offset": offset,
        })

    async def get_query_stats(self) -> GetStatsResponse:
        data = await self._call("db.rpc.search_queries", "get_stats", {})
        return GetStatsResponse(**data)
