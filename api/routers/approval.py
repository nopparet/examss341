# api/routers/approval.py
from fastapi import APIRouter
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/approval",
    tags=["Risk Management"]
)

# ข้อมูลที่รับมาจาก AI (Analyze Router)
class TradeSignal(BaseModel):
    symbol: str = "EURUSD"
    signal: str = "BUY"
    confidence: int = 85

# ข้อมูลที่ตอบกลับไปยังระบบสั่งเทรด
class ApprovalResponse(BaseModel):
    approved: bool          # อนุมัติให้เทรดหรือไม่?
    suggested_volume: float # แนะนำให้เปิด Lot เท่าไหร่?
    reason: str             # เหตุผลที่อนุมัติ/ไม่อนุมัติ

@router.post("/evaluate", response_model=ApprovalResponse)
async def evaluate_signal(request: TradeSignal):
    """
    ตรวจสอบสัญญาณเทรดจาก AI ว่าผ่านเกณฑ์ความเสี่ยง (Risk Management) หรือไม่
    """
    logger.info(f"Evaluating signal: {request.signal} on {request.symbol} with {request.confidence}% confidence")
    
    # 🛑 กฎข้อที่ 1: ถ้า AI บอกให้ WAIT (รอ)
    if request.signal.upper() not in ["BUY", "SELL"]:
        return ApprovalResponse(
            approved=False, 
            suggested_volume=0.0, 
            reason="ไม่อนุมัติ: สัญญาณคือให้อยู่นิ่งๆ (WAIT) ไม่มีจุดเข้าที่ชัดเจน"
        )
        
    # 🛑 กฎข้อที่ 2: ความมั่นใจต้องมากกว่า 75%
    if request.confidence < 75:
        return ApprovalResponse(
            approved=False, 
            suggested_volume=0.0, 
            reason=f"ไม่อนุมัติ: ความมั่นใจของ AI ต่ำเกินไป ({request.confidence}% < เกณฑ์ 75%)"
        )
        
    # ✅ ถ้าผ่านทุกกฎ: กำหนด Lot Size ตามความเสี่ยงที่ปลอดภัย (Fixed Lot ไปก่อน)
    # (ในอนาคต เราสามารถเขียนโค้ดดึง Balance จาก Account API มาคำนวณ 1% Risk ที่ตรงนี้ได้เลย)
    safe_volume = 0.01 
    
    return ApprovalResponse(
        approved=True, 
        suggested_volume=safe_volume, 
        reason=f"อนุมัติ: สัญญาณ {request.signal} มีความมั่นใจสูง ({request.confidence}%) อนุมัติให้เปิดออเดอร์ที่ขนาด {safe_volume} Lot"
    )