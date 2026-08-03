# domain/candle.py
from datetime import datetime
from pydantic import BaseModel, Field

class Candle(BaseModel):
    """
    โมเดลสำหรับเก็บข้อมูลแท่งเทียน (OHLCV)
    """
    symbol: str = Field(..., description="ชื่อคู่เงิน เช่น EURUSD")
    timeframe: str = Field(..., description="กรอบเวลา เช่น M1, M15, H1")
    time: datetime = Field(..., description="เวลาเปิดของแท่งเทียน")
    
    open: float = Field(..., description="ราคาเปิด")
    high: float = Field(..., description="ราคาสูงสุด")
    low: float = Field(..., description="ราคาต่ำสุด")
    close: float = Field(..., description="ราคาปิด")
    
    tick_volume: int = Field(default=0, description="จำนวนครั้งที่ราคาขยับในแท่งเทียนนี้")
    spread: int = Field(default=0, description="ค่า Spread เฉลี่ยของแท่งเทียน")

    @property
    def is_bullish(self) -> bool:
        """เช็คว่าเป็นแท่งเทียนขาขึ้นหรือไม่"""
        return self.close > self.open

    @property
    def is_bearish(self) -> bool:
        """เช็คว่าเป็นแท่งเทียนขาลงหรือไม่"""
        return self.close < self.open
    
    @property
    def body_size(self) -> float:
        """คำนวณขนาดของเนื้อเทียน"""
        return abs(self.close - self.open)