# domain/proposal.py
from pydantic import BaseModel, Field
from typing import Optional
import uuid

class TradeProposal(BaseModel):
    """
    โมเดลสำหรับเก็บข้อเสนอการเทรดที่สมบูรณ์แบบ (Final Trade Proposal)
    พร้อมสำหรับการแสดงผลให้มนุษย์อนุมัติ หรือส่งคำสั่งไปยัง MT5
    """
    proposal_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="ID เฉพาะของข้อเสนอนี้ สำหรับใช้อ้างอิงตอนกด Approve/Reject")
    symbol: str = Field(..., description="ชื่อคู่เงินหรือสินทรัพย์ เช่น XAUUSD")
    order_type: str = Field(..., description="ประเภทคำสั่ง เช่น BUY, SELL, BUY_LIMIT")
    
    # พิกัดราคา (Entry, Stop Loss, Take Profit)
    entry_price: float = Field(..., description="ราคาเป้าหมายในการเข้าเทรด (Entry)")
    stop_loss: float = Field(..., description="จุดตัดขาดทุน (Stop Loss)")
    take_profit: float = Field(..., description="จุดทำกำไร (Take Profit)")
    
    # ปริมาณและความเสี่ยง (Lot Size & Risk Assessment)
    lot_size: float = Field(..., description="ขนาดไม้เทรด (Lot Size) ที่ผ่านการคำนวณแล้ว")
    risk_assessment: str = Field(..., description="สรุปข้อความการประเมินความเสี่ยงและเหตุผลในการจำกัดขนาดไม้ (Risk Assessment)")
    
    # เหตุผลและความมั่นใจ (AI Reasoning & Confidence Score)
    ai_reasoning: str = Field(..., description="สรุปเหตุผลเชิงเทคนิคและข่าวที่ทำให้กลุ่ม AI ตัดสินใจเทรด (AI Reasoning)")
    confidence_score: float = Field(..., ge=0.0, le=100.0, description="คะแนนความมั่นใจเฉลี่ยจากระบบ AI (0-100%)")
    
    # สถานะของข้อเสนอ (สำหรับการทำ Human-in-the-loop ใน Layer 1)
    is_approved: Optional[bool] = Field(default=None, description="สถานะการอนุมัติ (True=Approve, False=Reject, None=รอการตัดสินใจ)")
    status_message: Optional[str] = Field(default="PENDING_HUMAN_APPROVAL", description="ข้อความบอกสถานะปัจจุบันของ Proposal")
    
    @property
    def reward_to_risk_ratio(self) -> float:
        """คำนวณอัตราส่วน R:R (Risk to Reward Ratio) จากระยะ TP และ SL"""
        risk = abs(self.entry_price - self.stop_loss)
        reward = abs(self.take_profit - self.entry_price)
        if risk == 0:
            return 0.0
        return round(reward / risk, 2)