from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
import logging

# 配置日志
logger = logging.getLogger(__name__)


class BaseNode(ABC):
    """
    所有节点的抽象基类。
    定义了节点的标准接口，确保所有子类具备一致的行为。
    """

    # 节点唯一标识符，用于序列化或注册
    node_type: str = "base_node"

    def __init__(self, node_id: str, config: Optional[Dict[str, Any]] = None):
        self.node_id = node_id
        self.config = config or {}
        self.inputs: Dict[str, Any] = {}
        self.outputs: Dict[str, Any] = {}
        self.is_initialized = False

        logger.debug(f"Node {self.node_type} ({self.node_id}) initialized.")

    @abstractmethod
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行节点的核心逻辑。
        子类必须实现此方法。

        Args:
            input_data: 来自上游节点的数据字典

        Returns:
            输出数据字典
        """
        pass

    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """
        验证输入数据是否符合预期格式。
        """
        # 默认实现，子类可重写
        return True

    def get_status(self) -> Dict[str, Any]:
        """
        返回节点当前状态信息。
        """
        return {
            "node_id": self.node_id,
            "type": self.node_type,
            "initialized": self.is_initialized,
            "config": self.config
        }


class ProcessNode(BaseNode):
    """
    示例：一个具体的数据处理节点。
    """
    node_type = "process_data"

    def __init__(self, node_id: str, config: Optional[Dict[str, Any]] = None):
        super().__init__(node_id, config)
        self.threshold = self.config.get("threshold", 0.5)

    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        处理输入数据，例如过滤或转换。
        """
        if not self.validate_input(input_data):
            raise ValueError(f"Invalid input for node {self.node_id}")

        data = input_data.get("value", 0)

        # 模拟业务逻辑
        result = data * 2 if data > self.threshold else 0

        self.outputs["result"] = result
        self.is_initialized = True

        logger.info(f"Node {self.node_id} processed value: {data} -> {result}")
        return {"result": result}


class NetworkNode(BaseNode):
    """
    示例：一个网络模拟节点（参考 CORE 模拟器概念）。
    """
    node_type = "network_router"

    def __init__(self, node_id: str, config: Optional[Dict[str, Any]] = None):
        super().__init__(node_id, config)
        self.ip_address = self.config.get("ip_address", "127.0.0.1")
        self.connected_interfaces: List[str] = []

    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        模拟数据包转发。
        """
        packet = input_data.get("packet")
        if packet:
            logger.debug(f"Routing packet through {self.ip_address}")
            return {"forwarded_packet": packet, "source_ip": self.ip_address}
        return {}

    def add_interface(self, iface_name: str):
        """添加网络接口"""
        self.connected_interfaces.append(iface_name)
