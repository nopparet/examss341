# api/routers/account.py
from fastapi import APIRouter, HTTPException
import logging

# นำเข้า Container เพื่อดึงเครื่องมือมาใช้
from container import container

logger = logging.getLogger(__name__)

# สร้าง Router และตั้งชื่อหมวดหมู่ให้สวยงาม
router = APIRouter(
    prefix="/account",
    tags=["Account & Portfolio"]
)

@router.get("/snapshot")
async def get_account_snapshot():
    """
    ดึงข้อมูลสถานะบัญชีเทรดปัจจุบัน (ยอดเงิน, มาร์จิ้น, ฯลฯ)
    """
    logger.info("API Client requested account snapshot.")
    
    # ดึงข้อมูลจาก Layer 8 (MT5 Adapter) ผ่าน Container
    snapshot = container.mt5_adapter.get_account_snapshot()
    
    # ถ้าดึงไม่ได้ (เช่น MT5 ปิดอยู่ หรือพอร์ตยังไม่ล็อกอิน) ให้แจ้ง Error 404
    if not snapshot:
        raise HTTPException(
            status_code=404, 
            detail="ไม่สามารถดึงข้อมูลบัญชีได้ โปรดตรวจสอบการเชื่อมต่อ MT5"
        )
        
    # คืนค่ากลับไปเป็น JSON (FastAPI จะแปลง Domain Model ให้เป็น JSON อัตโนมัติ)
    return snapshot