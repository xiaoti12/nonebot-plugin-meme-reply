from typing import List, Optional

from openai import AsyncOpenAI

from .config import Config
from .meme_store import MemeItem


async def select_meme(
    messages: List[str], memes: List[MemeItem], config: Config
) -> Optional[str]:
    if not memes:
        return None

    meme_list_text = "\n".join(
        f"ID: {m.id} | OCR: {m.ocrText} | 描述: {m.aiDescription}"
        for m in memes
    )

    conversation_text = "\n".join(f"- {msg}" for msg in messages)

    user_content = f"""最近的对话内容：
{conversation_text}

可用的表情包列表：
{meme_list_text}

请从上述表情包中选择一个最适合当前对话氛围的表情包，只返回其 ID。
如果没有合适的表情包，返回 NONE。"""

    client = AsyncOpenAI(
        api_key=config.meme_reply_llm_api_key,
        base_url=config.meme_reply_llm_base_url,
    )

    response = await client.chat.completions.create(
        model=config.meme_reply_llm_model,
        messages=[
            {
                "role": "system",
                "content": "你是一个表情包选择助手，根据对话内容选择最合适的表情包。只返回表情包的 ID 或 NONE，不要包含任何其他文字。",
            },
            {"role": "user", "content": user_content},
        ],
        max_tokens=50,
        temperature=0.7,
    )

    result = response.choices[0].message.content
    if not result:
        return None

    result = result.strip()
    if result.upper() == "NONE":
        return None

    # 验证返回的 id 是否在 meme 列表中
    valid_ids = {m.id for m in memes}
    if result in valid_ids:
        return result

    # 尝试从返回内容中提取 id（大模型可能多返回了一些文字）
    for meme_id in valid_ids:
        if meme_id in result:
            return meme_id

    return None
