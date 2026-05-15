import os
import sys
import time
from pathlib import Path
from typing import Dict, Optional, Union
from loguru import logger as _logger
from apps.middlewares.trace_middleware import TraceCtx


class LoggerInitializer:
    def __init__(
            self,
            log_dir: Optional[Union[str, Path]] = None,
            max_size: str = "50MB",
            backup_count: int = 30,
            encoding: str = "utf-8",
            debug: bool = False
    ):
        """
        日志初始化器，支持自定义配置

        :param log_dir: 日志目录路径，默认当前工作目录下的"logs"
        :param max_size: 单个日志文件最大大小（如"10MB"、"1GB"）
        :param backup_count: 最大备份文件数（超过后自动删除旧文件）
        :param encoding: 日志文件编码
        :param debug: 是否开启调试模式（调试模式下日志级别为DEBUG，否则INFO）
        """
        # 日志目录（优先使用用户传入，否则默认）
        self.log_dir = Path(log_dir) if log_dir else Path.cwd() / "logs"
        self.max_size = max_size
        self.backup_count = backup_count
        self.encoding = encoding
        self.debug = debug

        # 确保日志目录存在
        self._ensure_log_directory_exists()

        # 动态生成错误日志路径（按日期命名）
        self.error_log_path = self.log_dir / f"{time.strftime('%Y-%m-%d')}_error.log"

    def _ensure_log_directory_exists(self) -> None:
        """确保日志目录存在（使用Path.mkdir更健壮）"""
        self.log_dir.mkdir(parents=True, exist_ok=True)  # 自动创建父目录，已存在则忽略

    @staticmethod
    def _filter(log: Dict) -> Dict:
        """
        自定义日志过滤器，添加trace_id

        :param log: 日志记录字典
        :return: 补充trace_id后的日志字典
        """
        # 确保trace_id不存在时返回默认值（避免KeyError）
        log["trace_id"] = TraceCtx.get_id() or "N/A"  # 若未设置，显示"N/A"
        return log

    def _get_log_level(self) -> str:
        """根据调试模式返回日志级别"""
        return "DEBUG" if self.debug else "INFO"

    def init_log(self):
        """初始化日志配置，返回配置后的logger实例"""
        # 1. 移除默认处理器（避免重复输出）
        _logger.remove()

        # 2. 定义日志格式（增加模块名长度限制，避免过长）
        format_str = (
            "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
            "<cyan>{trace_id}</cyan> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name:.20}</cyan>:<cyan>{function:.15}</cyan>:<cyan>{line}</cyan> - "
            "<level>{message}</level>"
        )

        # 3. 添加控制台输出（按级别过滤，调试模式显示DEBUG及以上，否则INFO及以上）
        _logger.add(
            sys.stderr,
            format=format_str,
            level=self._get_log_level(),
            filter=self._filter,  # 应用trace_id过滤器
            enqueue=True,  # 多线程安全
            colorize=True  # 控制台输出彩色日志
        )

        # 4. 添加错误日志文件输出（仅记录ERROR及以上级别）
        _logger.add(
            str(self.error_log_path),  # Path转字符串
            format=format_str,
            level="ERROR",
            filter=self._filter,
            rotation=self.max_size,  # 达到max_size时轮转
            retention=self.backup_count,  # 保留最多backup_count个文件
            encoding=self.encoding,
            enqueue=True,  # 异步写入，不阻塞主程序
            compression="zip",  # 压缩旧日志
            delay=True  # 延迟创建文件（避免空文件）
        )

        # 5. 可选：添加全量日志文件（记录所有级别，按日期轮转）
        all_log_path = self.log_dir / f"{time.strftime('%Y-%m-%d')}_all.log"
        _logger.add(
            str(all_log_path),
            format=format_str,
            level=self._get_log_level(),
            filter=self._filter,
            rotation="00:00",  # 每天凌晨轮转
            retention=self.backup_count,
            encoding=self.encoding,
            enqueue=True,
            compression="zip",
            delay=True
        )

        return _logger


# 全局配置：从环境变量读取配置（优先），否则使用默认值
LOG_DIR = os.getenv("LOG_DIR")  # 允许通过环境变量指定日志目录
DEBUG_MODE = os.getenv("DEBUG", "False").lower() in ("true", "1", "yes")  # 调试模式开关

# 初始化日志器
log_initializer = LoggerInitializer(
    log_dir=LOG_DIR,
    max_size=os.getenv("LOG_MAX_SIZE", "50MB"),
    backup_count=int(os.getenv("LOG_BACKUP_COUNT", "30")),
    debug=DEBUG_MODE
)
logger = log_initializer.init_log()