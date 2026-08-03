# shared/exceptions.py

class TradingSystemException(Exception):
    """คลาสพื้นฐานสำหรับ Error ทั้งหมดในระบบ"""
    pass

class MarketDataError(TradingSystemException):
    """แจ้งเตือนเมื่อไม่สามารถดึงข้อมูลตลาดจาก Layer 8 ได้"""
    pass

class AIAnalysisError(TradingSystemException):
    """แจ้งเตือนเมื่อ Multi-Agent (Layer 5B) ไม่สามารถหาข้อสรุปได้"""
    pass

class ExecutionError(TradingSystemException):
    """แจ้งเตือนเมื่อการส่งคำสั่งไปยัง MT5 ล้มเหลว"""
    pass