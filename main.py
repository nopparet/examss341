from fastapi import FastAPI
from fastapi.responses import JSONResponse
import logging

# นำเข้า Container ที่เราเตรียมความพร้อมไว้
from container import container

# นำเข้า Router ทั้งหมด
from api.routers import account, market, execution, analyze, approval, bot

# ตั้งค่า Logging เบื้องต้น
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# สร้างตัวแปร app ซึ่งเป็นอินสแตนซ์หลักของ FastAPI
app = FastAPI(
    title="Multi-Agent AI Trading System",
    description="REST API สำหรับระบบเทรดอัตโนมัติด้วย AI",
    version="1.0.0"
)

@app.on_event("startup")
async def on_startup():
    """
    ฟังก์ชันนี้จะทำงานอัตโนมัติเมื่อกดรันเซิร์ฟเวอร์
    """
    logger.info("🚀 Starting up API Server...")
    
    # 1. สั่งให้เชื่อมต่อ MT5 ทันทีที่เซิร์ฟเวอร์เปิด
    connected = container.mt5_adapter.connect()
    if connected:
        logger.info("✅ MT5 Connected. Ready for trading operations.")
    else:
        logger.warning("⚠️ Starting in Limited Mode (MT5 not connected).")
        
    # 2. ปลุก Task Scheduler ให้เริ่มทำงานเบื้องหลังทันที
    # (ระบบจะวนลูปเทรดเองอัตโนมัติทุกๆ 60 นาที ตามที่เราเขียนไว้ในบทที่ 54-55)
    if hasattr(container, 'scheduler'):
        container.scheduler.start_trading_job(
            symbol="EURUSD",
            timeframe="M15",
            interval_minutes=60
        )
        logger.info("✅ Task Scheduler started via FastAPI.")

@app.on_event("shutdown")
async def on_shutdown():
    """
    ฟังก์ชันนี้จะทำงานอัตโนมัติเมื่อกดปิดเซิร์ฟเวอร์
    """
    logger.info("🛑 Shutting down API Server...")
    
    # 1. สั่งปิดนาฬิกาปลุกอย่างปลอดภัย
    if hasattr(container, 'scheduler'):
        container.scheduler.stop()
        
    # 2. สั่งให้ตัดการเชื่อมต่อ MT5 อย่างปลอดภัย
    container.mt5_adapter.disconnect()
    logger.info("👋 Systems gracefully shutdown.")

# สร้าง Route พื้นฐาน
@app.get("/", tags=["System"])
async def root():
    return {"message": "Welcome to the Multi-Agent AI Trading System API"}

@app.get("/health", tags=["System"])
async def health_check():
    """
    Health Check ที่เพิ่มการเช็คสถานะ MT5 เข้าไปด้วย
    """
    return JSONResponse(content={
        "status": "ok", 
        "layer": "Layer 2: FastAPI Application",
        "mt5_connected": container.mt5_adapter.is_connected
    })

# เชื่อมต่อ Router เข้ากับแอปหลัก พร้อมตั้งค่า prefix ให้เป็นเวอร์ชันของ API (v1)
app.include_router(account.router, prefix="/api/v1")
app.include_router(market.router, prefix="/api/v1")
app.include_router(execution.router, prefix="/api/v1")
app.include_router(analyze.router, prefix="/api/v1")
app.include_router(approval.router, prefix="/api/v1")
app.include_router(bot.router, prefix="/api/v1")