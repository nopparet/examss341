# api/routers/execution.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import logging

from container import container
from domain.proposal import TradeProposal

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/execution",
    tags=["Trade Execution"]
)

# =====================================================================
# ส่วนที่ 1: ระบบจัดการ Final Trade Proposal และ Human Approval (Layer 7 & 1)
# =====================================================================

# ฐานข้อมูลจำลองชั่วคราว (In-memory storage) สำหรับเก็บ Proposal ที่รอการอนุมัติ
pending_proposals_db = {}

class ApprovalRequest(BaseModel):
    """โมเดลรับข้อมูลตอนมนุษย์กดปุ่ม Approve/Reject จากหน้าจอ MT5"""
    is_approved: bool
    human_comment: Optional[str] = "No comment"

@router.get("/pending-proposals", response_model=List[TradeProposal])
async def get_pending_proposals():
    """
    MT5 จะใช้ WebRequest() ยิงมาที่นี่ทุกๆ 2-3 วินาที (Polling)
    เพื่อดึง Proposal ที่รอการอนุมัติไปแสดงบน AI Control Panel
    """
    proposals = list(pending_proposals_db.values())
    return proposals

@router.post("/proposals/{proposal_id}/decide")
async def decide_proposal(proposal_id: str, decision: ApprovalRequest):
    """
    MT5 จะยิงข้อมูลมาที่นี่ เมื่อมนุษย์กดปุ่ม Approve หรือ Reject บนหน้าจอ
    """
    if proposal_id not in pending_proposals_db:
        raise HTTPException(status_code=404, detail="ไม่พบ Proposal ID นี้ในระบบ")
        
    proposal = pending_proposals_db[proposal_id]
    proposal.is_approved = decision.is_approved
    
    if decision.is_approved:
        proposal.status_message = "APPROVED_BY_HUMAN"
        logger.info(f"✅ Proposal {proposal_id} ได้รับการอนุมัติ! เตรียมส่งคำสั่ง {proposal.order_type} สินทรัพย์ {proposal.symbol} เข้าตลาด")
        
        # เชื่อมเข้ากับ Adapter เดิมที่คุณนพรัตน์ทำไว้เพื่อยิงออเดอร์จริง!
        execution_result = container.mt5_adapter.execute_order(
            symbol=proposal.symbol,
            action=proposal.order_type,
            volume=proposal.lot_size
            # หมายเหตุ: ในอนาคตอาจต้องเพิ่มการส่งพารามิเตอร์ sl, tp เข้าไปที่ adapter ด้วย
        )
        
        if not execution_result.get("success"):
            logger.error(f"เกิดข้อผิดพลาดในการยิงออเดอร์: {execution_result.get('message')}")
            
    else:
        proposal.status_message = "REJECTED_BY_HUMAN"
        logger.warning(f"❌ Proposal {proposal_id} ถูกปฏิเสธโดยผู้ใช้งาน: {decision.human_comment}")
        
    # ลบออกจากคิวรออนุมัติ
    del pending_proposals_db[proposal_id]
    
    return {"status": "success", "message": proposal.status_message, "proposal_id": proposal_id}


# =====================================================================
# ส่วนที่ 2: ระบบส่งคำสั่งเทรดแบบ Manual (โค้ดเดิม)
# =====================================================================

class TradeRequest(BaseModel):
    symbol: str = "EURUSD"
    action: str = "BUY"  # BUY หรือ SELL
    volume: float = 0.01 # ขนาด Lot Size เริ่มต้นที่ 0.01

@router.post("/order")
async def place_order(request: TradeRequest):
    """
    API สำหรับส่งคำสั่งซื้อขาย (Market Order)
    (หมายเหตุ: สำหรับการทดสอบเบื้องต้น เราจะยิงตรงไปที่ Adapter ก่อน 
    ในอนาคตจะเชื่อมผ่าน TradingService เพื่อตรวจสอบความเสี่ยง)
    """
    logger.info(f"Received trade request: {request.action} {request.volume} {request.symbol}")
    
    # สั่งให้ MT5Adapter ยิงออเดอร์
    result = container.mt5_adapter.execute_order(
        symbol=request.symbol,
        action=request.action,
        volume=request.volume
    )
    
    if not result["success"]:
        # ถ้าเปิดออเดอร์ไม่สำเร็จ ให้แจ้ง Error 400
        raise HTTPException(status_code=400, detail=result["message"])
        
    return result

@router.get("/positions")
async def get_positions():
    """
    ดูรายการออเดอร์ทั้งหมดที่กำลังเปิดค้างอยู่ (บอกกำไร/ขาดทุน)
    """
    positions = container.mt5_adapter.get_active_positions()
    return {"total": len(positions), "positions": positions}

@router.post("/close/{ticket}")
async def close_order(ticket: int):
    """
    ปิดออเดอร์ที่กำลังทำงานอยู่ โดยใช้หมายเลข Ticket
    """
    logger.info(f"Received request to close position ticket: {ticket}")
    
    result = container.mt5_adapter.close_position(ticket)
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["message"])
        
    return result