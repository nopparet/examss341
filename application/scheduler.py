import logging
from apscheduler.schedulers.background import BackgroundScheduler
from application.services.trading_service import TradingService

logger = logging.getLogger(__name__)

class TradingScheduler:
    """
    ระบบตั้งเวลาการทำงาน (Task Scheduler)
    ทำหน้าที่ปลุกให้ TradingService ลุกขึ้นมาทำงานตามรอบเวลาที่กำหนด (บทที่ 55)
    """
    def __init__(self, trading_service: TradingService):
        self.trading_service = trading_service
        # ใช้ BackgroundScheduler เพื่อให้ระบบตั้งเวลาทำงานอยู่เบื้องหลังได้ โดยไม่บล็อกการทำงานอื่น
        self.scheduler = BackgroundScheduler()

    def start_trading_job(self, symbol: str, timeframe: str, interval_minutes: int):
        """
        สร้างตารางงานและเริ่มเดินนาฬิกา
        """
        logger.info(f"⏰ กำลังตั้งค่า Scheduler สำหรับ {symbol} ทุกๆ {interval_minutes} นาที")
        
        # เพิ่ม Job เข้าไปในระบบ
        self.scheduler.add_job(
            func=self._run_task,
            trigger='interval',
            minutes=interval_minutes,
            args=[symbol, timeframe], # ส่งค่าคู่เงินและไทม์เฟรมเข้าไปในฟังก์ชัน
            id=f'trade_job_{symbol}',
            replace_existing=True
        )
        
        # สั่งให้นาฬิกาเริ่มเดิน
        self.scheduler.start()
        logger.info("✅ ระบบ Task Scheduler เริ่มทำงานแล้ว!")

    def _run_task(self, symbol: str, timeframe: str):
        """
        ฟังก์ชันที่จะถูกเรียกทุกครั้งเมื่อถึงเวลา
        """
        logger.info(f"⏳ [SCHEDULER] ถึงเวลารันรอบการเทรดสำหรับ {symbol} แล้ว...")
        try:
            # สั่งให้ผู้จัดการใหญ่ (TradingService) เริ่มรอบการเทรด
            self.trading_service.run_trading_cycle(symbol=symbol, timeframe=timeframe)
        except Exception as e:
            logger.error(f"❌ [SCHEDULER] เกิดข้อผิดพลาดขณะรัน Trading Loop: {e}")

    def stop(self):
        """
        ปิดการทำงานของนาฬิกาปลุก
        """
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("🛑 ปิดระบบ Task Scheduler เรียบร้อยแล้ว")