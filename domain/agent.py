# domain/agent.py
from pydantic import BaseModel, Field
from typing import List

class AgentOpinion(BaseModel):
    """
    โมเดลสำหรับเก็บข้อสรุปหรือความคิดเห็นของ AI Agent แต่ละตัว
    """
    agent_name: str = Field(..., description="ชื่อของ Agent เช่น GPT_Agent, Claude_Reviewer, FinGPT")
    action: str = Field(..., description="ทิศทางที่แนะนำ เช่น STRONG_BUY, BUY, NEUTRAL, SELL, STRONG_SELL")
    confidence: float = Field(..., ge=0.0, le=100.0, description="ระดับความมั่นใจ (0-100%)")
    reasoning: str = Field(..., description="เหตุผลและคำอธิบายเบื้องหลังการตัดสินใจ")


class AgentConsensus(BaseModel):
    """
    โมเดลสำหรับเก็บข้อสรุปรวม (มติเอกฉันท์) ของระบบ Multi-Agent
    """
    overall_action: str = Field(..., description="ทิศทางสรุปสุทธิ (เช่น BUY หรือ SELL)")
    average_confidence: float = Field(..., description="ค่าเฉลี่ยความมั่นใจของทั้งระบบ")
    
    # เก็บความคิดเห็นของเอเจนต์แต่ละตัวไว้เพื่อการตรวจสอบย้อนหลัง
    opinions: List[AgentOpinion] = Field(default_factory=list, description="รายการความคิดเห็นของ Agent ทั้งหมด")
    
    consensus_reasoning: str = Field(..., description="ข้อความสรุปเหตุผลรวมโดย Supervisor")
    is_conflict: bool = Field(default=False, description="เกิดความขัดแย้งรุนแรงในกลุ่ม AI หรือไม่")

    @property
    def is_actionable(self) -> bool:
        """
        ตรวจสอบว่าผลสรุปนี้น่าเชื่อถือพอที่จะนำไปสร้างคำสั่งเทรดหรือไม่
        (เช่น ไม่มีความขัดแย้งรุนแรง และ ความมั่นใจเกิน 70%)
        """
        return not self.is_conflict and self.average_confidence >= 70.0

