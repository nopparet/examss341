from fastapi import APIRouter, HTTPException
import logging
from typing import Optional, List
from pydantic import BaseModel

from container import container
from api.schemas.analysis import AIAnalysisResult, AgentOpinion

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/analyze",
    tags=["AI Analysis"]
)

# 🤖 [เพิ่มใหม่] โครงสร้างข้อมูลย่อยสำหรับเก็บความเห็นของ AI แต่ละตัว
class AgentOpinion(BaseModel):
    agent_name: str
    signal: str
    confidence: int
    reason: str

# [อัปเดต] ขยายโครงสร้างเดิมให้รองรับ Multi-Agent
class AIAnalysisResult(BaseModel):
    symbol: str
    timeframe: str
    signal: str
    confidence: int
    reason: str
    recommended_sl: Optional[float] = None
    recommended_tp: Optional[float] = None
    # 🤖 [เพิ่มใหม่] ฟิลด์สำหรับรองรับมติจากที่ประชุม AI
    is_consensus: bool = True
    agent_opinions: Optional[List[AgentOpinion]] = []

@router.get("/signal", response_model=AIAnalysisResult)
async def analyze_market(symbol: str = "EURUSD", timeframe: str = "H1"):
    """
    ให้ AI วิเคราะห์สถานะตลาดปัจจุบันและส่งสัญญาณเทรด
    """
    logger.info(f"Requesting AI analysis for {symbol} on {timeframe}")
    
    market_data = container.market_service.get_market_summary(symbol, timeframe)
    
    if not market_data:
        raise HTTPException(status_code=400, detail="ไม่สามารถดึงข้อมูลตลาดได้")
        
    current_price = market_data.get("current_price", 0.0)
    indicators = market_data.get("indicators", {})
    
    try:
        # ---------------------------------------------------------
        # 🤖 [เตรียมพื้นที่สำหรับ Layer 5B: Multi-Agent]
        # อนาคตเมื่อสร้าง LangGraph เสร็จ เราจะเปิดใช้บรรทัดนี้แทน
        # proposal = container.ai_supervisor.analyze_market_with_agents(symbol, current_price, indicators)
        # ---------------------------------------------------------
        
        # ตอนนี้ใช้ AI ตัวเดียวไปก่อน (Fallback)
        proposal = container.ai_service.analyze_market(symbol, current_price, indicators)
        
        # 🤖 [เพิ่มใหม่] จำลองความเห็นของ Agent ตัวเดียวไปก่อน เพื่อให้ตรงกับโครงสร้างใหม่
        mock_opinions = [
            AgentOpinion(
                agent_name="Main_AI", 
                signal=proposal.order_type, 
                confidence=getattr(proposal, 'confidence_score', 0), 
                reason=getattr(proposal, 'ai_reasoning', 'No reason provided')
            )
        ]
        
        return AIAnalysisResult(
            symbol=symbol,
            timeframe=timeframe,
            signal=proposal.order_type,
            confidence=getattr(proposal, 'confidence_score', 0),
            reason=getattr(proposal, 'ai_reasoning', ''),
            recommended_sl=proposal.stop_loss,
            recommended_tp=proposal.take_profit,
            # ส่งค่าสถานะการประชุม AI กลับไป
            is_consensus=True,
            agent_opinions=mock_opinions
        )
    except Exception as e:
        logger.error(f"AI Analysis Failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))