import logging
from typing import List, Dict, Any
from langchain_chroma import Chroma
from langchain_core.documents import Document

# 👇 นำเข้า HuggingFace Embeddings (รันจบในเครื่อง ปลอดภัยจากปัญหา API)
from langchain_huggingface import HuggingFaceEmbeddings

logger = logging.getLogger(__name__)

class VectorDBAdapter:
    """
    ตัวเชื่อมต่อฐานข้อมูลเวกเตอร์ (ChromaDB)
    ทำหน้าที่บันทึกและสืบค้นข้อมูลความรู้โดยใช้โมเดล Open-source
    """
    def __init__(self, persist_directory: str = "data/chroma_db"):
        self.persist_directory = persist_directory
        
        # 1. กำหนดตัวแปลงเวกเตอร์เป็นของ HuggingFace 
        # (ใช้โมเดล all-MiniLM-L6-v2 ซึ่งโหลดเร็ว กินสเปคน้อย และนิยมใช้ทำ RAG มากที่สุด)
        self.embedding_function = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        
        # 2. เชื่อมต่อ/สร้าง ฐานข้อมูล Chroma
        self.db = Chroma(
            collection_name="ai_trading_knowledge",
            persist_directory=self.persist_directory,
            embedding_function=self.embedding_function
        )
        logger.info(f"✅ เชื่อมต่อ Chroma Vector Database สำเร็จ (พิกัด: {self.persist_directory})")

    def add_documents(self, texts: List[str], metadatas: List[Dict[str, Any]]):
        """
        ฟังก์ชันสำหรับนำเข้าข้อมูลใหม่ ลงฐานข้อมูล
        """
        documents = [
            Document(page_content=text, metadata=meta) 
            for text, meta in zip(texts, metadatas)
        ]
        self.db.add_documents(documents)
        logger.info(f"💾 บันทึกเอกสารลง Vector DB สำเร็จจำนวน {len(documents)} รายการ")

    def search_context(self, symbol: str, query: str, limit: int = 3) -> str:
        """
        ฟังก์ชันสืบค้นเอกสารด้วยความหมาย (Semantic Search)
        """
        logger.info(f"🔍 ค้นหาข้อมูลความรู้สำหรับ {symbol} ด้วยคีย์เวิร์ด: '{query}'")
        
        try:
            results = self.db.similarity_search_with_score(query, k=limit)
            
            if not results:
                return "ไม่พบข้อมูลความรู้ที่เกี่ยวข้องในฐานข้อมูล"

            formatted_context = ""
            for i, (doc, score) in enumerate(results):
                doc_type = doc.metadata.get("category", "General Knowledge")
                formatted_context += f"[{doc_type}] เอกสารที่ {i+1}: {doc.page_content}\n"
                
            return formatted_context
            
        except Exception as e:
            logger.error(f"❌ เกิดข้อผิดพลาดในการค้นหา Vector DB: {str(e)}")
            return "ไม่สามารถดึงข้อมูลความรู้ได้เนื่องจากระบบฐานข้อมูลขัดข้อง"