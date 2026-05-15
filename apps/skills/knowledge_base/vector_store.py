import os
from pathlib import Path

from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import CharacterTextSplitter

# ================= 全局固定配置 =================
# 项目根目录下的 data/kb_vector_db，跨平台兼容（修复原 /data 在 Windows 落入磁盘根的问题）
PROJECT_ROOT = Path(__file__).resolve().parents[3]
PERSIST_ROOT = str(PROJECT_ROOT / "data" / "kb_vector_db")
EMBED_MODEL = "BAAI/bge-small-zh-v1.5"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

os.makedirs(PERSIST_ROOT, exist_ok=True)


class KBVectorStore:
    """
    本地离线 BGE 中文向量库
    多知识库隔离、持久化存储、中文检索极强
    """

    def __init__(self, kb_id: int):
        self.kb_id = kb_id
        self.persist_path = os.path.join(PERSIST_ROOT, f"kb_{kb_id}")

        # 本地中文嵌入模型（首次自动下载，后续离线运行）
        self.embedding = SentenceTransformerEmbeddings(model_name=EMBED_MODEL)

        self.vector_db = Chroma(
            persist_directory=self.persist_path,
            embedding_function=self.embedding,
            collection_name=f"kb_{kb_id}"
        )

    def add_text(self, text: str):
        """导入文本知识库，自动切块、向量化、持久化"""
        splitter = CharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            separator="\n"
        )
        chunks = splitter.split_text(text)
        if not chunks:
            return
        self.vector_db.add_texts(chunks)
        # Chroma 新版本自动持久化，旧版本需要手动 persist
        if hasattr(self.vector_db, "persist"):
            try:
                self.vector_db.persist()
            except Exception:
                pass

    def search(self, query: str, top_k: int = 3) -> str:
        """语义检索，返回最相关知识库上下文"""
        docs = self.vector_db.similarity_search(query, k=top_k)
        context = "\n\n".join([d.page_content.strip() for d in docs])
        return context

    def clear(self):
        """清空当前知识库"""
        self.vector_db.delete_collection()
