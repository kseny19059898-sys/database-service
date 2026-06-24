import hashlib

MACHINE_BY_ID_KEY = "machine:{machine_id}"  # TTL 5 min
MACHINE_BY_API_KEY_KEY = "machine:api_key:{api_key}"  # TTL 10 min
THUMBNAIL_URL_KEY = "thumbnail:url:{url_hash}"  # TTL 1 hour

TTL_MACHINE = 300  # 5 min
TTL_MACHINE_API_KEY = 600  # 10 min
TTL_THUMBNAIL = 3600  # 1 hour


def machine_key(machine_id: int) -> str:
    return f"machine:{machine_id}"


def machine_api_key_key(api_key: str) -> str:
    return f"machine:api_key:{api_key}"


def thumbnail_key(url: str) -> str:
    return f"thumbnail:url:{hashlib.sha256(url.encode()).hexdigest()[:16]}"
