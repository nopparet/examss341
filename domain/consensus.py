# domain/consensus.py
from pydantic import BaseModel, Field
from typing import List

class AgentOpinion(BaseModel):
    """
    แบบจำลองความคิดเห็นของ AI แต่ละตัว (Layer 4: Domain Models)
    """
    agent_name: str = Field(..., description="ชื่อของ Agent เช่น GPT, Claude, FinGPT")
    action_signal: str = Field(..., description="สัญญาณเทรดที่แนะนำ เช่น BUY, SELL, HOLD")
    confidence: float = Field(..., ge=0.0, le=100.0, description="ระดับความมั่นใจของ Agent ตัวนี้ (0-100)")
    risk_note: str = Field(..., description="ข้อสังเกตด้านความเสี่ยงจากมุมมองของ Agent ตัวนี้")

class AgentConsensus(BaseModel):
    """
    แบบจำลองรวบรวมมติเอกฉันท์จากกลุ่ม AI (Layer 4: Domain Models)
    ทำหน้าที่คำนวณ Confidence Score และรวบรวม Risk Assessment
    """
    opinions: List[AgentOpinion] = Field(default_factory=list, description="รายการความคิดเห็นจาก Agent ทั้งหมด")
    
    @property
    def final_confidence_score(self) -> float:
        """
        คำนวณคะแนนความมั่นใจเฉลี่ย (Average Confidence Score)
        หากต้องการความซับซ้อน สามารถปรับให้มีการถ่วงน้ำหนัก (Weight) ให้ Agent แต่ละตัวได้ในอนาคต
        """
        if not self.opinions:
            return 0.0
            
        # กรองเฉพาะ Agent ที่ให้สัญญาณตรงกับมติส่วนใหญ่ (สมมติว่าเป็นทิศทางเดียวกันแล้ว)
        total_score = sum(opinion.confidence for opinion in self.opinions)
        average_score = total_score / len(self.opinions)
        
        return round(average_score, 2)
        
    @property
    def aggregated_risk_assessment(self) -> str:
        """
        รวบรวมคำเตือนความเสี่ยงของ AI ทุกตัวมาต่อกันเป็นข้อความเดียว
        เพื่อนำไปใส่ใน TradeProposal ให้มนุษย์อ่าน
        """
        if not self.opinions:
            return "ไม่มีการประเมินความเสี่ยง"
            
        notes = []
        for op in self.opinions:
            # ตัดข้อความที่ว่างเปล่าทิ้งไป
            if op.risk_note.strip():
                notes.append(f"[{op.agent_name}]: {op.risk_note}")
                
        return "\n".join(notes)