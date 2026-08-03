# domain/trade.py
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
# สันนิษฐานว่ามีการ import OrderType จาก shared/enums.py
# from shared.enums import OrderType 

class Position(BaseModel):
    """
    โมเดลสำหรับเก็บข้อมูลออเดอร์ที่กำลังเปิดสถานะอยู่ (Active Position)
    """
    ticket: int = Field(..., description="หมายเลข Ticket หรือ ID ของ Position อ้างอิงจาก MT5")
    symbol: str = Field(..., description="ชื่อคู่เงิน เช่น EURUSD")
    order_type: str = Field(..., description="ประเภทออเดอร์ เช่น BUY หรือ SELL")
    
    volume: float = Field(..., description="ขนาด Lot ที่เปิด")
    open_price: float = Field(..., description="ราคาที่เปิดออเดอร์ (Entry Price)")
    current_price: float = Field(..., description="ราคาตลาดปัจจุบัน")
    
    sl: Optional[float] = Field(default=None, description="ระดับราคา Stop Loss")
    tp: Optional[float] = Field(default=None, description="ระดับราคา Take Profit")
    
    profit: float = Field(default=0.0, description="กำไร/ขาดทุนที่ยังไม่เกิดขึ้นจริง (Unrealized PnL)")
    open_time: datetime = Field(..., description="เวลาที่เปิด Position นี้")

    @property
    def is_in_profit(self) -> bool:
        """ตรวจสอบว่าออเดอร์นี้กำลังมีกำไรอยู่หรือไม่"""
        return self.profit > 0

class PendingOrder(BaseModel):
    """
    โมเดลสำหรับเก็บข้อมูลคำสั่งซื้อขายที่รอการทำงาน (Pending Order)
    """
    ticket: int = Field(..., description="หมายเลข Ticket หรือ ID ของ Pending Order")
    symbol: str = Field(..., description="ชื่อคู่เงิน เช่น EURUSD")
    order_type: str = Field(..., description="ประเภทออเดอร์ เช่น BUY_LIMIT, SELL_STOP")
    
    volume: float = Field(..., description="ขนาด Lot ที่ต้องการเปิด")
    order_price: float = Field(..., description="ราคาเป้าหมายที่ต้องการให้คำสั่งทำงาน")
    
    sl: Optional[float] = Field(default=None, description="ระดับราคา Stop Loss")
    tp: Optional[float] = Field(default=None, description="ระดับราคา Take Profit")
    
    setup_time: datetime = Field(..., description="เวลาที่ตั้งคำสั่งนี้")
    expiration: Optional[datetime] = Field(default=None, description="เวลาหมดอายุของคำสั่ง (ถ้ามี)")

    @property
    def distance_to_market(self, current_market_price: float) -> float:
        """คำนวณระยะห่างระหว่างราคาปัจจุบันกับราคาที่ตั้ง Pending Order ไว้"""
        return abs(current_market_price - self.order_price)