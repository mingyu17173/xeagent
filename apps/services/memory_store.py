import json
import os
import time
import threading
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field, asdict
from collections import deque


@dataclass
class MemoryItem:
    """单个记忆项"""
    content: str
    timestamp: float = field(default_factory=time.time)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict):
        return cls(**data)


class ShortTermMemory:
    """
    短期记忆：基于滑动窗口的最近对话历史
    用于维持当前会话的上下文连贯性
    """

    def __init__(self, max_size: int = 10):
        self.max_size = max_size
        self.messages: deque = deque(maxlen=max_size)
        self._lock = threading.Lock()

    def add(self, role: str, content: str):
        with self._lock:
            self.messages.append({
                "role": role,
                "content": content,
                "timestamp": time.time()
            })

    def get_history(self) -> List[Dict]:
        with self._lock:
            return list(self.messages)

    def clear(self):
        with self._lock:
            self.messages.clear()


class LongTermMemory:
    """
    长期记忆：基于键值对的持久化存储
    用于存储用户偏好、重要事实等跨会话信息
    """

    def __init__(self, storage_path: str = "long_term_memory.json"):
        self.storage_path = storage_path
        self.store: Dict[str, MemoryItem] = {}
        self._lock = threading.Lock()
        self._load_from_disk()

    def _load_from_disk(self):
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.store = {k: MemoryItem.from_dict(v) for k, v in data.items()}
            except Exception as e:
                print(f"Warning: Failed to load long-term memory: {e}")
                self.store = {}

    def save_to_disk(self):
        with self._lock:
            try:
                data = {k: v.to_dict() for k, v in self.store.items()}
                with open(self.storage_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
            except Exception as e:
                print(f"Error: Failed to save long-term memory: {e}")

    def add(self, key: str, content: str, metadata: Optional[Dict] = None):
        with self._lock:
            self.store[key] = MemoryItem(
                content=content,
                metadata=metadata or {}
            )
            # 异步保存或定期保存可在此扩展，这里简单起见每次写入都保存
            self.save_to_disk()

    def get(self, key: str) -> Optional[MemoryItem]:
        with self._lock:
            return self.store.get(key)

    def delete(self, key: str):
        with self._lock:
            if key in self.store:
                del self.store[key]
                self.save_to_disk()

    def search(self, query: str) -> List[Dict]:
        """简单的关键词搜索"""
        results = []
        with self._lock:
            for key, item in self.store.items():
                if query.lower() in item.content.lower() or query.lower() in key.lower():
                    results.append({
                        "key": key,
                        "content": item.content,
                        "metadata": item.metadata
                    })
        return results


class MemoryStore:
    """
    统一记忆存储接口
    管理短期和长期记忆
    """

    def __init__(self, user_id: str = "default", short_term_size: int = 10):
        self.user_id = user_id
        self.short_term = ShortTermMemory(max_size=short_term_size)
        self.long_term = LongTermMemory(storage_path=f"memory_{user_id}.json")

    def add_short_term(self, role: str, content: str):
        """添加短期记忆（对话轮次）"""
        self.short_term.add(role, content)

    def add_long_term(self, key: str, content: str, metadata: Optional[Dict] = None):
        """添加长期记忆（偏好/事实）"""
        # 自动添加用户ID到元数据
        meta = metadata or {}
        meta['user_id'] = self.user_id
        self.long_term.add(key, content, meta)

    def get_context(self) -> Dict:
        """获取当前完整的上下文信息"""
        return {
            "user_id": self.user_id,
            "short_term_history": self.short_term.get_history(),
            "relevant_long_term": []  # 可根据需要扩展检索逻辑
        }

    def recall_long_term(self, key: str) -> Optional[str]:
        """回忆特定的长期记忆"""
        item = self.long_term.get(key)
        return item.content if item else None

    def search_memories(self, query: str) -> List[Dict]:
        """搜索长期记忆"""
        return self.long_term.search(query)

    def clear_short_term(self):
        """清除短期记忆（例如开始新会话）"""
        self.short_term.clear()


# 演示用法
if __name__ == "__main__":
    # 初始化记忆存储
    store = MemoryStore(user_id="user_001")

    # 1. 模拟短期记忆交互
    print("--- 短期记忆演示 ---")
    store.add_short_term("user", "你好，我喜欢吃披萨。")
    store.add_short_term("assistant", "太好了！你喜欢什么口味的披萨？")
    store.add_short_term("user", "我喜欢意大利辣香肠口味。")

    history = store.short_term.get_history()
    for msg in history:
        print(f"{msg['role']}: {msg['content']}")

    # 2. 提取重要信息存入长期记忆
    print("\n--- 长期记忆存储 ---")
    store.add_long_term(
        key="food_preference",
        content="用户喜欢意大利辣香肠口味的披萨",
        metadata={"category": "food", "confidence": 0.9}
    )
    store.add_long_term(
        key="user_name",
        content="Alice",
        metadata={"category": "profile"}
    )

    # 3. 检索长期记忆
    print("\n--- 长期记忆检索 ---")
    pref = store.recall_long_term("food_preference")
    print(f"检索到的偏好: {pref}")

    # 4. 搜索记忆
    print("\n--- 记忆搜索 ---")
    results = store.search_memories("披萨")
    for res in results:
        print(f"Key: {res['key']}, Content: {res['content']}")

    print("\n记忆已保存到本地 JSON 文件。")