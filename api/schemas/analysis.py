from pydantic import BaseModel
from typing import Optional, List

class AgentOpinion(BaseModel):
    """โครงสร้างข้อมูลสำหรับเก็บความเห็นของ AI แต่ละตัว"""
    agent_name: str
    signal: str
    confidence: int
    reason: str

class AIAnalysisResult(BaseModel):
    """โครงสร้างข้อมูลหลักสำหรับส่งผลลัพธ์การวิเคราะห์กลับไปยังผู้ใช้งาน"""
    symbol: str
    timeframe: str
    signal: str
    confidence: int
    reason: str
    recommended_sl: Optional[float] = None
    recommended_tp: Optional[float] = None
    is_consensus: bool = True
    agent_opinions: Optional[List[AgentOpinion]] = []