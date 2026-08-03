# infrastructure/database/models.py
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean
from datetime import datetime
from infrastructure.database.connection import Base

class TradeRecordModel(Base):
    """
    โครงสร้างตาราง SQL สำหรับเก็บประวัติการเทรด (Trading Journal)
    """
    __tablename__ = "trade_journal"

    id = Column(Integer, primary_key=True, index=True)
    ticket = Column(Integer, unique=True, index=True, nullable=False)
    symbol = Column(String, index=True, nullable=False)
    order_type = Column(String, nullable=False)
    
    volume = Column(Float, nullable=False)
    open_price = Column(Float, nullable=False)
    close_price = Column(Float, nullable=True)
    
    profit = Column(Float, default=0.0)
    is_closed = Column(Boolean, default=False)
    
    open_time = Column(DateTime, default=datetime.utcnow)
    close_time = Column(DateTime, nullable=True)
    
    # ข้อมูลจาก AI
    ai_reasoning = Column(String, nullable=True)
    confidence_score = Column(Float, nullable=True)     # เพิ่มใหม่: เก็บความมั่นใจ 0-100%
    strategy_name = Column(String, default="Default")   # เพิ่มใหม่: ชื่อกลยุทธ์ที่ใช้