import os
import sys
import importlib
import logging
from pathlib import Path
from typing import List

logger = logging.getLogger(__name__)


def auto_load_skills(skills_dir: str = None) -> List[str]:
    """
    自动加载 skills 目录下的所有技能模块
    
    Args:
        skills_dir: 技能目录路径，默认从当前文件位置推断
        
    Returns:
        成功加载的技能名称列表
    """
    loaded_skills = []
    
    # 获取 skills 目录的实际路径
    if skills_dir is None:
        current_file = Path(__file__).resolve()
        skills_dir = current_file.parent
    
    skills_path = Path(skills_dir)
    
    if not skills_path.exists():
        logger.warning(f"Skills directory not found: {skills_dir}")
        return loaded_skills
    
    # 确保 skills 目录在 Python 路径中
    project_root = skills_path.parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))
    
    # 遍历技能目录
    for file_path in skills_path.glob("*.py"):
        # 跳过 __init__.py 和 base.py 等基础文件
        if file_path.name.startswith("_") or file_path.name == "base.py" or file_path.name == "loader.py":
            continue
        
        # 获取模块名
        module_name = file_path.stem
        
        # 构建完整的模块导入路径
        module_path = f"apps.skills.{module_name}"
        
        try:
            # 动态导入模块
            importlib.import_module(module_path)
            logger.info(f"Successfully loaded skill module: {module_name}")
            loaded_skills.append(module_name)
        except Exception as e:
            logger.error(f"Failed to load skill module {module_name}: {e}")
            continue
    
    return loaded_skills


def get_available_skill_files(skills_dir: str = "apps/skills") -> List[str]:
    """
    获取 skills 目录下所有可用的技能文件名
    
    Args:
        skills_dir: 技能目录路径
        
    Returns:
        技能文件名列表（不含 .py 后缀）
    """
    skill_files = []
    skills_path = Path(skills_dir)
    
    if not skills_path.exists():
        return skill_files
    
    for file_path in skills_path.glob("*.py"):
        # 跳过基础文件
        if file_path.name.startswith("_") or file_path.name == "base.py":
            continue
        skill_files.append(file_path.stem)
    
    return skill_files


if __name__ == "__main__":
    # 测试自动加载
    logging.basicConfig(level=logging.INFO)
    
    print("Available skill files:", get_available_skill_files())
    print("\nLoading skills...")
    loaded = auto_load_skills()
    print(f"\nLoaded {len(loaded)} skill modules: {loaded}")
