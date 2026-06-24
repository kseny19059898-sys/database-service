from __future__ import annotations

from collections import defaultdict

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.batches_repo import BatchesRepo
from app.repositories.thumbnails_repo import ThumbnailsRepo
from app.repositories.videos_repo import VideosRepo
from app.repositories.channel_index_repo import ChannelIndexRepo
from app.schemas.requests.video_requests import InsertBatchRequest


async def execute(payload: dict, session: AsyncSession, cache=None) -> dict:
    req = InsertBatchRequest(**payload)
    meta = req.batch_metadata

    # Step 1: Create batch
    batch_id = await BatchesRepo(session).create(
        machine_id=meta.machine_id,
        source_type=meta.source_type,
        source_video_id=meta.source_video_id,
        search_query=meta.search_query,
    )

    # Step 2: Deduplicate videos by video_id within this batch
    seen_ids: set[str] = set()
    unique_videos: list = []
    duplicates = 0
    for v in req.videos:
        if v.video_id in seen_ids:
            duplicates += 1
        else:
            seen_ids.add(v.video_id)
            unique_videos.append(v)

    # Step 3: Collect unique thumbnail URLs
    thumbnail_urls = [v.thumbnail_url for v in unique_videos if v.thumbnail_url]

    # Step 4: Upsert thumbnails and get {url: id} mapping
    url_to_id: dict[str, int] = {}
    if thumbnail_urls:
        url_to_id = await ThumbnailsRepo(session).upsert_many(thumbnail_urls)

    # Step 5: Build video dicts for bulk insert
    parsed_at = meta.parsed_at
    video_dicts = [
        {
            "batch_id": batch_id,
            "video_id": v.video_id,
            "title": v.title,
            "views_count": v.views_count,
            "views_raw": v.views_raw,
            "channel_name": v.channel_name,
            "is_russian": v.is_russian,
            "thumbnail_id": url_to_id.get(v.thumbnail_url) if v.thumbnail_url else None,
            "machine_id": meta.machine_id,
            "parsed_at": parsed_at,
        }
        for v in unique_videos
    ]

    # Step 6: Bulk insert videos
    accepted = await VideosRepo(session).bulk_insert(video_dicts)

    # Step 7: Update videos_count on the batch
    await BatchesRepo(session).update_videos_count(batch_id, accepted)

    # Step 8: Build channel_updates list grouped by channel_name
    channel_counts: dict[str, dict] = defaultdict(lambda: {"count": 0, "is_russian": False})
    for v in unique_videos:
        if v.channel_name:
            channel_counts[v.channel_name]["count"] += 1
            channel_counts[v.channel_name]["is_russian"] = v.is_russian

    channel_updates = [
        {"channel_name": name, "is_russian": data["is_russian"], "count": data["count"]}
        for name, data in channel_counts.items()
    ]

    # Step 9: Upsert channel index
    await ChannelIndexRepo(session).upsert_batch(channel_updates)

    # Step 10: Invalidate cache keys for changed thumbnails
    if cache and url_to_id:
        for url in url_to_id:
            cache_key = f"thumbnail:{url}"
            await cache.delete(cache_key)

    # Step 11: Return result
    return {"batch_id": str(batch_id), "accepted": accepted, "duplicates": duplicates}
