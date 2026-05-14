from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from apps.skills.base import BaseSkill
from apps.skills.registry import SkillRegistry
import logging
import json
import os
from datetime import datetime

logger = logging.getLogger(__name__)


class DocumentGenerateArgs(BaseModel):
    """文档生成参数"""
    doc_type: str = Field(..., description="文档类型: 'work_summary', 'meeting_notes', 'project_report', 'contract', 'other'")
    title: str = Field(..., description="文档标题")
    content: str = Field(..., description="文档核心内容或要点")
    format: str = Field("markdown", description="输出格式: 'markdown', 'word', 'pdf'")


class DocumentEditArgs(BaseModel):
    """文档编辑参数"""
    doc_id: str = Field(..., description="文档ID")
    edits: List[Dict[str, str]] = Field(..., description="编辑操作列表，格式: [{'type': 'replace/add/delete', 'location': '段落位置或关键词', 'content': '新内容'}]")


class DocumentSearchArgs(BaseModel):
    """文档搜索参数"""
    query: str = Field(..., description="搜索关键词")
    doc_type: Optional[str] = Field(None, description="文档类型过滤")
    date_from: Optional[str] = Field(None, description="开始日期")
    date_to: Optional[str] = Field(None, description="结束日期")
    max_results: int = Field(10, description="最大返回数量")


class DocumentStore:
    """文档存储后端（模拟）"""
    def __init__(self, storage_path: str = "documents"):
        self.storage_path = storage_path
        self.metadata_path = os.path.join(storage_path, "metadata.json")
        self._ensure_storage()
        self._load_metadata()

    def _ensure_storage(self):
        if not os.path.exists(self.storage_path):
            os.makedirs(self.storage_path)

    def _load_metadata(self):
        if os.path.exists(self.metadata_path):
            try:
                with open(self.metadata_path, 'r', encoding='utf-8') as f:
                    self.metadata = json.load(f)
            except Exception:
                self.metadata = {}
        else:
            self.metadata = {}

    def _save_metadata(self):
        try:
            with open(self.metadata_path, 'w', encoding='utf-8') as f:
                json.dump(self.metadata, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to save metadata: {e}")

    def save_document(self, doc_id: str, content: str, metadata: Dict[str, Any]) -> str:
        doc_path = os.path.join(self.storage_path, f"{doc_id}.md")
        with open(doc_path, 'w', encoding='utf-8') as f:
            f.write(content)
        self.metadata[doc_id] = metadata
        self._save_metadata()
        return doc_path

    def get_document(self, doc_id: str) -> Optional[Dict[str, Any]]:
        doc_path = os.path.join(self.storage_path, f"{doc_id}.md")
        if not os.path.exists(doc_path):
            return None
        with open(doc_path, 'r', encoding='utf-8') as f:
            content = f.read()
        metadata = self.metadata.get(doc_id, {})
        return {"id": doc_id, "content": content, "metadata": metadata}

    def search_documents(self, query: str, doc_type: Optional[str] = None,
                        date_from: Optional[str] = None, date_to: Optional[str] = None,
                        max_results: int = 10) -> List[Dict[str, Any]]:
        results = []
        query_lower = query.lower()
        for doc_id, meta in self.metadata.items():
            if doc_type and meta.get("doc_type") != doc_type:
                continue
            doc_date = meta.get("created_at", "")
            if date_from and doc_date < date_from:
                continue
            if date_to and doc_date > date_to:
                continue
            content = ""
            doc_path = os.path.join(self.storage_path, f"{doc_id}.md")
            if os.path.exists(doc_path):
                with open(doc_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            if query_lower in content.lower() or query_lower in meta.get("title", "").lower():
                results.append({
                    "id": doc_id,
                    "title": meta.get("title", ""),
                    "doc_type": meta.get("doc_type", ""),
                    "created_at": doc_date,
                    "snippet": content[:200] + "..." if len(content) > 200 else content
                })
        return results[:max_results]


_doc_store = DocumentStore()


@SkillRegistry.register
class DocumentGenerateSkill(BaseSkill):
    """文档生成技能"""
    name: str = "document_generate"
    description: str = "根据用户提供的核心信息和要点，生成各类办公文档，如工作总结、会议纪要、项目报告、合同模板等。"
    args_schema: type[BaseModel] = DocumentGenerateArgs

    async def execute_skill(self, doc_type: str, title: str, content: str, format: str = "markdown") -> Dict[str, Any]:
        try:
            logger.info(f"Generating document: {title} of type {doc_type}")

            generated_content = self._generate_content(doc_type, title, content)

            doc_id = f"doc_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            metadata = {
                "title": title,
                "doc_type": doc_type,
                "created_at": datetime.now().isoformat(),
                "format": format
            }

            _doc_store.save_document(doc_id, generated_content, metadata)

            return {
                "status": "success",
                "doc_id": doc_id,
                "content": generated_content,
                "metadata": metadata,
                "message": f"Document '{title}' generated successfully."
            }
        except Exception as e:
            logger.error(f"Failed to generate document: {e}")
            return {"status": "error", "message": str(e)}

    def _generate_content(self, doc_type: str, title: str, content: str) -> str:
        templates = {
            "work_summary": f"# {title}\n\n**生成时间**: {datetime.now().strftime('%Y-%m-%d')}\n\n## 工作总结\n\n{content}\n\n## 下一步计划\n\n（待补充）",
            "meeting_notes": f"# {title}\n\n**日期**: {datetime.now().strftime('%Y-%m-%d')}\n\n## 会议纪要\n\n{content}\n\n## 行动项\n\n| 任务 | 负责人 | 截止日期 | 状态 |\n|------|--------|----------|------|\n| - | - | - | 待处理 |",
            "project_report": f"# {title}\n\n**报告日期**: {datetime.now().strftime('%Y-%m-%d')}\n\n## 项目概况\n\n{content}\n\n## 进度评估\n\n（待评估）\n\n## 风险与问题\n\n（待补充）",
            "contract": f"# {title}\n\n**合同编号**: CT-{datetime.now().strftime('%Y%m%d%H%M')}\n\n## 合同条款\n\n{content}\n\n## 签署信息\n\n甲方: _____________________\n\n乙方: _____________________\n\n日期: {datetime.now().strftime('%Y-%m-%d')}",
            "other": f"# {title}\n\n**创建时间**: {datetime.now().strftime('%Y-%m-%d')}\n\n## 内容\n\n{content}"
        }
        return templates.get(doc_type, templates["other"])


@SkillRegistry.register
class DocumentEditSkill(BaseSkill):
    """文档编辑技能"""
    name: str = "document_edit"
    description: str = "对已有文档进行编辑，包括内容修改、格式调整等操作。"
    args_schema: type[BaseModel] = DocumentEditArgs

    async def execute_skill(self, doc_id: str, edits: List[Dict[str, str]]) -> Dict[str, Any]:
        try:
            doc = _doc_store.get_document(doc_id)
            if not doc:
                return {"status": "error", "message": f"Document {doc_id} not found"}

            content = doc["content"]
            for edit in edits:
                edit_type = edit.get("type", "replace")
                location = edit.get("location", "")
                new_content = edit.get("content", "")

                if edit_type == "replace" and location:
                    content = content.replace(location, new_content)
                elif edit_type == "add" and location:
                    content = content.replace(location, location + "\n" + new_content)
                elif edit_type == "delete" and location:
                    content = content.replace(location, "")

            doc["metadata"]["updated_at"] = datetime.now().isoformat()
            _doc_store.save_document(doc_id, content, doc["metadata"])

            return {
                "status": "success",
                "doc_id": doc_id,
                "message": "Document updated successfully.",
                "content": content
            }
        except Exception as e:
            logger.error(f"Failed to edit document: {e}")
            return {"status": "error", "message": str(e)}


@SkillRegistry.register
class DocumentSearchSkill(BaseSkill):
    """文档检索技能"""
    name: str = "document_search"
    description: str = "通过关键词搜索文档库中的文档，支持按类型和日期范围过滤。"
    args_schema: type[BaseModel] = DocumentSearchArgs

    async def execute_skill(self, query: str, doc_type: Optional[str] = None,
                           date_from: Optional[str] = None, date_to: Optional[str] = None,
                           max_results: int = 10) -> Dict[str, Any]:
        try:
            logger.info(f"Searching documents with query: {query}")

            results = _doc_store.search_documents(query, doc_type, date_from, date_to, max_results)

            return {
                "status": "success",
                "query": query,
                "results": results,
                "count": len(results),
                "message": f"Found {len(results)} documents."
            }
        except Exception as e:
            logger.error(f"Failed to search documents: {e}")
            return {"status": "error", "message": str(e)}
