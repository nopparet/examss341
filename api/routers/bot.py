from fastapi import APIRouter, HTTPException, BackgroundTasks
import logging

# นำเข้า Container เพื่อเรียกใช้ผู้จัดการใหญ่ (TradingService)
from container import container

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/bot",
    tags=["Auto Trading System"]
)

@router.post("/run_cycle")
async def run_trading_cycle(
    background_tasks: BackgroundTasks, 
    symbol: str = "EURUSD", 
    timeframe: str = "H1"
):
    """
    ปุ่มกดปุ่มเดียวเพื่อรันลูปการเทรด: ดึงกราฟ -> AI วิเคราะห์ -> Risk Manager อนุมัติ -> ยิงออเดอร์
    (อัปเกรดให้ทำงานแบบ Background Task เพื่อไม่ให้ API ค้าง)
    """
    logger.info(f"🚀 --- รับคำสั่ง Starting Trading Cycle สำหรับ {symbol} ---")
    
    try:
        # โยนงานทั้ง 4 ขั้นตอนไปให้ TradingService (Layer 3) เป็นคนจัดการแบบลับๆ หลังบ้าน
        background_tasks.add_task(
            container.trading_service.run_trading_cycle,
            symbol=symbol,
            timeframe=timeframe
        )
        
        # API ตอบกลับผู้ใช้ทันที (0.1 วินาที) โดยไม่ต้องรอ AI คิดเสร็จ
        return {
            "status": "Success",
            "message": f"รับคำสั่งเรียบร้อย! ระบบกำลังให้ AI รันลูปการเทรด 1 รอบสำหรับ {symbol} อยู่เบื้องหลัง",
            "layer_info": "Delegated to Layer 3 (Application Service)"
        }
        
    except Exception as e:
        logger.error(f"❌ เกิดข้อผิดพลาดในการส่งคำสั่ง: {e}")
        raise HTTPException(status_code=500, detail=str(e))