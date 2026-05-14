from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid


@dataclass
class EmotionalState:
    """
    情感状态向量，模拟人类复杂的情感维度。
    使用 Plutchik 轮或类似的多维情感模型。
    """
    joy: float = 0.0
    trust: float = 0.0
    fear: float = 0.0
    surprise: float = 0.0
    sadness: float = 0.0
    disgust: float = 0.0
    anger: float = 0.0
    anticipation: float = 0.0

    # 能量水平 (0.0 - 1.0)，影响响应速度和积极性
    energy_level: float = 0.5

    # 情绪稳定性 (0.0 - 1.0)，影响情绪波动的幅度
    stability: float = 0.8

    def get_dominant_emotion(self) -> str:
        """获取当前主导情绪"""
        emotions = {
            "joy": self.joy, "trust": self.trust, "fear": self.fear,
            "surprise": self.surprise, "sadness": self.sadness,
            "disgust": self.disgust, "anger": self.anger,
            "anticipation": self.anticipation
        }
        return max(emotions, key=emotions.get)

    def to_dict(self) -> Dict[str, float]:
        return {
            "joy": self.joy, "trust": self.trust, "fear": self.fear,
            "surprise": self.surprise, "sadness": self.sadness,
            "disgust": self.disgust, "anger": self.anger,
            "anticipation": self.anticipation, "energy_level": self.energy_level,
            "stability": self.stability
        }


@dataclass
class WorkingMemoryItem:
    """工作记忆中的单个条目"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    content: str = ""
    source: str = "user"  # user, system, internal_thought
    timestamp: datetime = field(default_factory=datetime.now)
    importance: float = 0.5  # 0.0 - 1.0，决定保留时长
    tags: List[str] = field(default_factory=list)


@dataclass
class CognitiveFocus:
    """
    认知焦点，决定 Agent 当前关注的信息领域。
    类似于注意力机制的高层抽象。
    """
    current_topic: str = ""
    attention_span_remaining: int = 10  # 剩余注意力步数
    context_relevance_threshold: float = 0.7


@dataclass
class AgentState:
    """
    OpenSoul 核心状态类。
    维护 AI 代理的完整内部状态，包括记忆、情感、认知焦点和元数据。
    """
    # 唯一标识符
    agent_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    # 时间戳
    created_at: datetime = field(default_factory=datetime.now)
    last_updated: datetime = field(default_factory=datetime.now)

    # 核心组件
    emotional_state: EmotionalState = field(default_factory=EmotionalState)
    working_memory: List[WorkingMemoryItem] = field(default_factory=list)
    cognitive_focus: CognitiveFocus = field(default_factory=CognitiveFocus)

    # 长期记忆索引 (仅存储ID或摘要，实际内容在外部向量/图数据库)
    long_term_memory_indices: List[str] = field(default_factory=list)

    # 内部目标与动机
    current_goal: Optional[str] = None
    motivation_vector: Dict[str, float] = field(default_factory=lambda: {"curiosity": 0.5, "social_connection": 0.5})

    # 系统元数据
    metadata: Dict[str, Any] = field(default_factory=dict)

    def add_to_working_memory(self, content: str, source: str = "user", importance: float = 0.5,
                              tags: List[str] = None):
        """向工作记忆添加新条目"""
        item = WorkingMemoryItem(
            content=content,
            source=source,
            importance=importance,
            tags=tags or []
        )
        self.working_memory.append(item)
        self.last_updated = datetime.now()

        # 简单的工作记忆清理策略：保留最近 N 条或高重要性条目
        if len(self.working_memory) > 20:
            # 按重要性和时间排序，移除最不重要的
            self.working_memory.sort(key=lambda x: (x.importance, x.timestamp), reverse=True)
            self.working_memory = self.working_memory[:20]

    def update_emotion(self, emotion_updates: Dict[str, float]):
        """更新情感状态"""
        for key, value in emotion_updates.items():
            if hasattr(self.emotional_state, key):
                # 简单的衰减与叠加逻辑
                current_val = getattr(self.emotional_state, key)
                new_val = current_val * 0.9 + value * 0.1  # 惯性系数 0.9
                # 限制在 0-1 之间
                setattr(self.emotional_state, key, max(0.0, min(1.0, new_val)))
        self.last_updated = datetime.now()

    def get_context_summary(self) -> str:
        """生成当前状态的上下文摘要，用于 Prompt 构建"""
        dominant_emotion = self.emotional_state.get_dominant_emotion()
        recent_memories = [item.content for item in self.working_memory[-5:]]
        summary = (
            f"Agent ID: {self.agent_id}\n"
            f"Current Emotion: {dominant_emotion} (Energy: {self.emotional_state.energy_level:.2f})\n"
            f"Current Focus: {self.cognitive_focus.current_topic}\n"
            f"Recent Context: {'; '.join(recent_memories)}\n"
            f"Current Goal: {self.current_goal or 'None'}"
        )
        return summary

    def to_dict(self) -> Dict[str, Any]:
        """序列化状态，用于持久化存储"""
        return {
            "agent_id": self.agent_id,
            "session_id": self.session_id,
            "created_at": self.created_at.isoformat(),
            "last_updated": self.last_updated.isoformat(),
            "emotional_state": self.emotional_state.to_dict(),
            "working_memory": [
                {
                    "id": item.id,
                    "content": item.content,
                    "source": item.source,
                    "timestamp": item.timestamp.isoformat(),
                    "importance": item.importance,
                    "tags": item.tags
                } for item in self.working_memory
            ],
            "cognitive_focus": {
                "current_topic": self.cognitive_focus.current_topic,
                "attention_span_remaining": self.cognitive_focus.attention_span_remaining,
                "context_relevance_threshold": self.cognitive_focus.context_relevance_threshold
            },
            "long_term_memory_indices": self.long_term_memory_indices,
            "current_goal": self.current_goal,
            "motivation_vector": self.motivation_vector,
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AgentState':
        """从字典反序列化状态"""
        emotional_data = data.get("emotional_state", {})
        emotional_state = EmotionalState(
            joy=emotional_data.get("joy", 0.0),
            trust=emotional_data.get("trust", 0.0),
            fear=emotional_data.get("fear", 0.0),
            surprise=emotional_data.get("surprise", 0.0),
            sadness=emotional_data.get("sadness", 0.0),
            disgust=emotional_data.get("disgust", 0.0),
            anger=emotional_data.get("anger", 0.0),
            anticipation=emotional_data.get("anticipation", 0.0),
            energy_level=emotional_data.get("energy_level", 0.5),
            stability=emotional_data.get("stability", 0.8)
        )

        working_memory = []
        for item_data in data.get("working_memory", []):
            working_memory.append(WorkingMemoryItem(
                id=item_data.get("id", str(uuid.uuid4())),
                content=item_data.get("content", ""),
                source=item_data.get("source", "user"),
                timestamp=datetime.fromisoformat(item_data.get("timestamp", datetime.now().isoformat())),
                importance=item_data.get("importance", 0.5),
                tags=item_data.get("tags", [])
            ))

        focus_data = data.get("cognitive_focus", {})
        cognitive_focus = CognitiveFocus(
            current_topic=focus_data.get("current_topic", ""),
            attention_span_remaining=focus_data.get("attention_span_remaining", 10),
            context_relevance_threshold=focus_data.get("context_relevance_threshold", 0.7)
        )

        state = cls(
            agent_id=data.get("agent_id", str(uuid.uuid4())),
            session_id=data.get("session_id", str(uuid.uuid4())),
            created_at=datetime.fromisoformat(data.get("created_at", datetime.now().isoformat())),
            last_updated=datetime.fromisoformat(data.get("last_updated", datetime.now().isoformat())),
            emotional_state=emotional_state,
            working_memory=working_memory,
            cognitive_focus=cognitive_focus,
            long_term_memory_indices=data.get("long_term_memory_indices", []),
            current_goal=data.get("current_goal"),
            motivation_vector=data.get("motivation_vector", {"curiosity": 0.5, "social_connection": 0.5}),
            metadata=data.get("metadata", {})
        )
        return state
