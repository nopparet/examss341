# domain/decision.py
from pydantic import BaseModel, Field
from typing import Optional

class StrategyDecision(BaseModel):
    """
    โมเดลสำหรับเก็บข้อมูลกลยุทธ์การเทรดที่ระบบตัดสินใจเลือกใช้
    """
    strategy_name: str = Field(..., description="ชื่อกลยุทธ์ เช่น Trend_Following, Breakout")
    is_valid: bool = Field(..., description="กลยุทธ์นี้ผ่านการตรวจสอบ (Validation) ว่าใช้ได้กับสภาวะตลาดปัจจุบันหรือไม่")
    
    target_timeframe: str = Field(..., description="กรอบเวลาที่ใช้เป็นหลักในการเข้าเทรด เช่น H1, M15")
    expected_duration: Optional[str] = Field(default=None, description="ระยะเวลาที่คาดว่าจะถือออเดอร์ (เช่น Intraday, Swing)")
    
    # อาจมีการเก็บพารามิเตอร์ทางเทคนิคที่ใช้ในกลยุทธ์นั้นๆ
    technical_indicators_used: list[str] = Field(default_factory=list, description="อินดิเคเตอร์ที่สนับสนุนการตัดสินใจนี้")

class RiskDecision(BaseModel):
    """
    โมเดลสำหรับเก็บผลการประเมินความเสี่ยงและขนาดไม้เทรด (Position Sizing)
    """
    is_approved: bool = Field(..., description="ผ่านเกณฑ์ความเสี่ยงและอนุญาตให้เทรดหรือไม่")
    reason: str = Field(default="OK", description="เหตุผลกรณีที่ไม่ผ่านการอนุมัติ (เช่น Margin ไม่พอ, ข่าวแรงเกินไป)")
    
    recommended_lot_size: float = Field(..., description="ขนาด Lot ที่คำนวณแล้วว่าปลอดภัย")
    max_risk_amount: float = Field(..., description="จำนวนเงินสูงสุดที่ยอมขาดทุนได้ในไม้นี้ (ดอลลาร์)")
    
    # อัตราส่วนความเสี่ยงต่อผลตอบแทน
    risk_reward_ratio: float = Field(..., description="อัตราส่วน R:R (เช่น 1.5, 2.0)")
    
    @property
    def is_highly_favorable(self) -> bool:
        """ตรวจสอบว่าการเทรดนี้คุ้มค่าความเสี่ยงมากหรือไม่ (R:R >= 2.0)"""
        return self.risk_reward_ratio >= 2.0