from pathlib import Path
from urllib.parse import urlparse

import httpx

from .meme_store import MemeItem


async def get_image_path(meme: MemeItem, cache_dir: str) -> Path:
    cache_path = Path(cache_dir)
    cache_path.mkdir(parents=True, exist_ok=True)

    parsed = urlparse(meme.imageUrl)
    url_path = parsed.path
    ext = Path(url_path).suffix or ".jpg"

    local_path = cache_path / f"{meme.id}{ext}"

    if local_path.exists():
        return local_path

    async with httpx.AsyncClient() as client:
        response = await client.get(meme.imageUrl)
        response.raise_for_status()
        local_path.write_bytes(response.content)

    return local_path
