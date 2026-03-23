import random
from datetime import datetime, timedelta
from typing import Dict, Union

from nonebot import get_driver, get_plugin_config, on_message, logger
from nonebot.adapters.onebot.v11 import (
    Bot,
    GroupMessageEvent,
    MessageSegment,
    PrivateMessageEvent,
)
from nonebot.rule import to_me

from .config import Config
from .history import add_message, get_messages
from .image_cache import get_image_path
from .llm import select_meme
from .meme_store import get_all_memes, get_meme_by_id, load_memes

plugin_config = get_plugin_config(Config)
driver = get_driver()

_last_sent: Dict[str, datetime] = {}


@driver.on_startup
async def startup():
    if not plugin_config.meme_reply_api_url:
        logger.warning("meme_reply_api_url 未配置，插件不会加载任何表情包")
        return
    try:
        await load_memes(plugin_config.meme_reply_api_url)
        logger.info(f"成功加载 {len(get_all_memes())} 个表情包")
    except Exception as e:
        logger.error(f"加载表情包失败: {e}")


meme_handler = on_message(priority=99, block=False)


@meme_handler.handle()
async def handle_message(
    bot: Bot, event: Union[GroupMessageEvent, PrivateMessageEvent]
):
    # 只处理纯文字消息
    if not event.message.extract_plain_text().strip():
        return
    for seg in event.message:
        if seg.type not in ("text",):
            return

    text = event.message.extract_plain_text().strip()

    # 确定会话类型和 session_id
    if isinstance(event, GroupMessageEvent):
        group_id = str(event.group_id)
        whitelist = plugin_config.meme_reply_whitelist_groups
        if whitelist and group_id not in whitelist:
            return
        session_id = f"group_{group_id}"
    else:
        user_id = str(event.user_id)
        whitelist = plugin_config.meme_reply_whitelist_users
        if whitelist and user_id not in whitelist:
            return
        session_id = f"user_{user_id}"

    # 记录消息到历史
    add_message(session_id, text, plugin_config.meme_reply_history_count)

    # 冷却检查
    now = datetime.now()
    last_sent = _last_sent.get(session_id)
    cooldown = timedelta(minutes=plugin_config.meme_reply_cooldown_minutes)
    if last_sent and (now - last_sent) < cooldown:
        return

    # 概率判断
    if random.random() > plugin_config.meme_reply_trigger_probability:
        return

    memes = get_all_memes()
    if not memes:
        return

    messages = get_messages(session_id)
    if not messages:
        return

    try:
        meme_id = await select_meme(messages, memes, plugin_config)
    except Exception as e:
        logger.error(f"调用大模型失败: {e}")
        return

    if not meme_id:
        return

    meme = get_meme_by_id(meme_id)
    if not meme:
        return

    try:
        path = await get_image_path(meme, plugin_config.meme_reply_image_cache_dir)
    except Exception as e:
        logger.error(f"获取图片失败 (id={meme_id}): {e}")
        return

    await meme_handler.send(MessageSegment.image(file=path))
    _last_sent[session_id] = now
    logger.info(f"发送表情包: {meme_id} -> {session_id}")
