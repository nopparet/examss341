# api/routers/market.py
from fastapi import APIRouter, HTTPException, Query
import logging
from typing import List

from container import container
from domain.candle import Candle

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/market",
    tags=["Market Data"]
)

@router.get("/candles", response_model=List[Candle])
async def get_candles(
    symbol: str = Query("EURUSD", description="ชื่อคู่เงิน เช่น EURUSD, XAUUSD"),
    timeframe: str = Query("H1", description="ไทม์เฟรม (M1, M5, H1, D1)"),
    count: int = Query(10, description="จำนวนแท่งเทียนย้อนหลังที่ต้องการ")
):
    """
    ดึงข้อมูลกราฟแท่งเทียน (OHLC) ย้อนหลังสำหรับ AI
    """
    logger.info(f"API Client requested {count} {timeframe} candles for {symbol}.")
    
    # ดึงข้อมูลผ่าน Service Manager
    candles = container.market_service.get_historical_candles(symbol, timeframe, count)
    
    if not candles:
        raise HTTPException(
            status_code=404, 
            detail=f"ไม่สามารถดึงข้อมูลแท่งเทียนของ {symbol} ได้ โปรดตรวจสอบชื่อคู่เงินหรือการเชื่อมต่อ"
        )
        
    return candles