from enum import Enum
from pydantic import BaseModel
from typing import Optional, Dict, Any

class DocumentCategory(str, Enum):
    """หมวดหมู่ของเอกสารความรู้ตามสถาปัตยกรรมระบบ"""
    TRADING_JOURNAL = "Trading Journal"           # สมุดบันทึกการเทรด
    STRATEGY_DOC = "Strategy Documentation"       # เอกสารกลยุทธ์
    RESEARCH_PAPER = "Research Papers"            # งานวิจัยวิชาการ
    RISK_POLICY = "Risk Policies"                 # นโยบายความเสี่ยง
    BACKTEST_RESULT = "Backtest Results"          # ผลทดสอบย้อนหลัง

class KnowledgeDocument(BaseModel):
    """
    โครงสร้างข้อมูลมาตรฐานสำหรับเอกสารที่จะนำไปทำ Vector Embedding
    """
    doc_id: str
    category: DocumentCategory
    title: str
    content: str
    metadata: Optional[Dict[str, Any]] = {}
    
    class Config:
        use_enum_values = True