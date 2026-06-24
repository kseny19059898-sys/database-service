from app.schemas.base import ErrorDetail, RPCRequest, RPCResponse

from app.schemas.requests.video_requests import (
    VideoData,
    BatchMetadata,
    InsertBatchRequest,
    GetVideoByIdRequest,
    GetExistingVideoIdsRequest,
    GetVisitedVideoIdsRequest,
    MarkVideoVisitedRequest,
    GetVideosCountRequest,
    GetBatchesByMachineRequest,
)
from app.schemas.requests.machine_requests import (
    CreateMachineRequest,
    GetMachineRequest,
    GetMachineByApiKeyRequest,
    ListMachinesRequest,
    UpdateMachineRequest,
    HeartbeatRequest,
    IncrementStatsRequest,
)
from app.schemas.requests.search_query_requests import (
    ImportQueriesRequest,
    LockNextRequest,
    CompleteQueryRequest,
    ReleaseQueryRequest,
    UnlockStaleRequest,
    ListQueriesRequest,
    GetQueryStatsRequest,
)

from app.schemas.responses.video_responses import (
    VideoResponse,
    BatchResponse,
    InsertBatchResponse,
    GetVideoResponse,
    GetExistingVideoIdsResponse,
    GetVisitedVideoIdsResponse,
    MarkVideoVisitedResponse,
    GetVideosCountResponse,
    GetBatchesByMachineResponse,
)
from app.schemas.responses.machine_responses import (
    MachineResponse,
    CreateMachineResponse,
    GetMachineResponse,
    ListMachinesResponse,
    UpdateMachineResponse,
    HeartbeatResponse,
    IncrementStatsResponse,
)
from app.schemas.responses.search_query_responses import (
    SearchQueryResponse,
    ImportQueriesResponse,
    LockNextResponse,
    CompleteQueryResponse,
    ReleaseQueryResponse,
    UnlockStaleResponse,
    ListQueriesResponse,
    GetQueryStatsResponse,
)

__all__ = [
    # base
    "ErrorDetail",
    "RPCRequest",
    "RPCResponse",
    # video requests
    "VideoData",
    "BatchMetadata",
    "InsertBatchRequest",
    "GetVideoByIdRequest",
    "GetExistingVideoIdsRequest",
    "GetVisitedVideoIdsRequest",
    "MarkVideoVisitedRequest",
    "GetVideosCountRequest",
    "GetBatchesByMachineRequest",
    # machine requests
    "CreateMachineRequest",
    "GetMachineRequest",
    "GetMachineByApiKeyRequest",
    "ListMachinesRequest",
    "UpdateMachineRequest",
    "HeartbeatRequest",
    "IncrementStatsRequest",
    # search query requests
    "ImportQueriesRequest",
    "LockNextRequest",
    "CompleteQueryRequest",
    "ReleaseQueryRequest",
    "UnlockStaleRequest",
    "ListQueriesRequest",
    "GetQueryStatsRequest",
    # video responses
    "VideoResponse",
    "BatchResponse",
    "InsertBatchResponse",
    "GetVideoResponse",
    "GetExistingVideoIdsResponse",
    "GetVisitedVideoIdsResponse",
    "MarkVideoVisitedResponse",
    "GetVideosCountResponse",
    "GetBatchesByMachineResponse",
    # machine responses
    "MachineResponse",
    "CreateMachineResponse",
    "GetMachineResponse",
    "ListMachinesResponse",
    "UpdateMachineResponse",
    "HeartbeatResponse",
    "IncrementStatsResponse",
    # search query responses
    "SearchQueryResponse",
    "ImportQueriesResponse",
    "LockNextResponse",
    "CompleteQueryResponse",
    "ReleaseQueryResponse",
    "UnlockStaleResponse",
    "ListQueriesResponse",
    "GetQueryStatsResponse",
]
