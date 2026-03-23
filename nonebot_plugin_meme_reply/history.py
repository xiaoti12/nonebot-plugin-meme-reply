from collections import deque
from typing import Dict, List

_history: Dict[str, deque] = {}


def add_message(session_id: str, text: str, max_count: int) -> None:
    if session_id not in _history:
        _history[session_id] = deque(maxlen=max_count)
    else:
        _history[session_id] = deque(_history[session_id], maxlen=max_count)
    _history[session_id].append(text)


def get_messages(session_id: str) -> List[str]:
    if session_id not in _history:
        return []
    return list(_history[session_id])
