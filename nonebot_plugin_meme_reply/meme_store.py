from dataclasses import dataclass
from typing import List, Optional

import httpx


@dataclass
class MemeItem:
    id: str
    filename: str
    imageUrl: str
    ocrText: str
    aiDescription: str


_memes: List[MemeItem] = []


async def load_memes(api_url: str) -> None:
    async with httpx.AsyncClient() as client:
        response = await client.get(api_url)
        response.raise_for_status()
        data = response.json()

    _memes.clear()
    for item in data:
        _memes.append(
            MemeItem(
                id=item.get("id", ""),
                filename=item.get("filename", ""),
                imageUrl=item.get("imageUrl", ""),
                ocrText=item.get("ocrText", ""),
                aiDescription=item.get("aiDescription", ""),
            )
        )


def get_all_memes() -> List[MemeItem]:
    return list(_memes)


def get_meme_by_id(meme_id: str) -> Optional[MemeItem]:
    for meme in _memes:
        if meme.id == meme_id:
            return meme
    return None
