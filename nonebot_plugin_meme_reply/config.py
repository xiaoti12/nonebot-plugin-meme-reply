from typing import List
from pydantic import BaseModel


class Config(BaseModel):
    meme_reply_api_url: str = ""
    meme_reply_whitelist_groups: List[str] = []
    meme_reply_whitelist_users: List[str] = []
    meme_reply_cooldown_minutes: int = 5
    meme_reply_trigger_probability: float = 0.3
    meme_reply_history_count: int = 3
    meme_reply_llm_api_key: str = ""
    meme_reply_llm_base_url: str = "https://api.openai.com/v1"
    meme_reply_llm_model: str = "gpt-4o-mini"
    meme_reply_image_cache_dir: str = "./meme_cache"
