# domain/market.py
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class MarketTick(BaseModel):
    """
    โมเดลสำหรับเก็บข้อมูลราคาขยับ (Tick) แบบ Real-time
    """
    symbol: str = Field(..., description="ชื่อคู่เงินหรือสินทรัพย์ เช่น EURUSD")
    time: datetime = Field(..., description="เวลาที่เกิด Tick นี้")
    bid: float = Field(..., description="ราคาเสนอซื้อ (ฝั่งที่เรากด Sell)")
    ask: float = Field(..., description="ราคาเสนอขาย (ฝั่งที่เรากด Buy)")
    volume: float = Field(default=0.0, description="ปริมาณการซื้อขายใน Tick นี้")

    @property
    def spread(self) -> float:
        """คำนวณค่า Spread (ส่วนต่างระหว่าง Ask และ Bid)"""
        return round(self.ask - self.bid, 5)

class SymbolSpecification(BaseModel):
    """
    โมเดลสำหรับเก็บคุณสมบัติของคู่เงินหรือสินทรัพย์ (Symbol Specification)
    ข้อมูลเหล่านี้จะถูกดึงมาจาก MT5 (Layer 8) ในตอนเริ่มต้น
    """
    name: str = Field(..., description="ชื่อสินทรัพย์ เช่น EURUSD, XAUUSD")
    description: str = Field(default="", description="คำอธิบาย เช่น Euro vs US Dollar")
    
    digits: int = Field(..., description="จำนวนจุดทศนิยม เช่น 5 สำหรับ EURUSD")
    point: float = Field(..., description="มูลค่าของการขยับ 1 Point เช่น 0.00001")
    contract_size: float = Field(..., description="ขนาดของ 1 Standard Lot เช่น 100,000")
    
    min_lot: float = Field(..., description="ขนาด Lot ขั้นต่ำที่อนุญาตให้เปิดได้ เช่น 0.01")
    max_lot: float = Field(..., description="ขนาด Lot สูงสุดที่อนุญาตให้เปิดได้")
    lot_step: float = Field(..., description="สเต็ปการเพิ่มลด Lot เช่น 0.01")
    
    margin_currency: str = Field(..., description="สกุลเงินที่ใช้คำนวณ Margin (Base Currency)")
    profit_currency: str = Field(..., description="สกุลเงินที่ใช้คำนวณกำไร (Quote Currency)")

    @property
    def pip_value_per_lot(self) -> float:
        """
        คำนวณมูลค่าของ 1 Pip ต่อ 1 Standard Lot (แบบประมาณการพื้นฐาน)
        หมายเหตุ: การคำนวณจริงอาจซับซ้อนกว่านี้ขึ้นอยู่กับคู่เงินไขว้ (Cross Pairs)
        """
        # สมมติฐานว่า 1 Pip = 10 Points
        return (self.point * 10) * self.contract_size

class MarketSnapshot(BaseModel):
    """
    โมเดลสำหรับเก็บภาพรวมของตลาด ณ วินาทีปัจจุบัน
    ประกอบไปด้วยราคาล่าสุด และประวัติแท่งเทียนย้อนหลัง
    """
    symbol: str = Field(..., description="ชื่อคู่เงิน เช่น EURUSD")
    timestamp: datetime = Field(default_factory=datetime.now, description="เวลาที่สร้าง Snapshot")
    
    # ข้อมูลราคาปัจจุบัน (สามารถดึงจากโครงสร้าง MarketTick)
    current_bid: float = Field(..., description="ราคา Bid ปัจจุบัน")
    current_ask: float = Field(..., description="ราคา Ask ปัจจุบัน")
    
    # ประวัติแท่งเทียนย้อนหลัง (List ของโมเดล Candle ที่สร้างในบทที่ 12)
    # เราใช้ typing.Any ไว้ก่อนในตัวอย่างนี้เพื่อป้องกันวงจร Import ซ้ำซ้อนหากรวมในไฟล์เดียว
    recent_candles: List[dict] = Field(default_factory=list, description="ข้อมูลแท่งเทียนย้อนหลังสำหรับการวิเคราะห์")
    
    # ข้อมูลเสริม (ถ้ามี)
    trend_context: Optional[str] = Field(default=None, description="บริบทของเทรนด์เบื้องต้น เช่น ขาขึ้น/ขาลง")

    @property
    def current_spread(self) -> float:
        """ส่วนต่างราคาก่อนส่งให้ AI ประเมินต้นทุนการเทรด"""
        return round(self.current_ask - self.current_bid, 5)