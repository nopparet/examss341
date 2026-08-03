# domain/execution.py
from pydantic import BaseModel, Field
from typing import Optional

class ExecutionRequest(BaseModel):
    """
    โมเดลสำหรับใช้ส่งคำสั่งซื้อขายไปยังระบบโครงสร้างพื้นฐาน (เช่น MT5)
    ถูกสร้างขึ้นหลังจากที่ TradeProposal ได้รับการอนุมัติแล้ว
    """
    symbol: str = Field(..., description="ชื่อคู่เงินหรือสินทรัพย์ เช่น EURUSD")
    order_type: str = Field(..., description="ประเภทคำสั่ง เช่น BUY, SELL, BUY_LIMIT")
    
    volume: float = Field(..., description="ขนาด Lot ที่ต้องการเปิด")
    
    # price จะจำเป็นสำหรับ Pending Order แต่อาจเป็น None ได้สำหรับ Market Order ที่ต้องการยิงราคาปัจจุบัน
    price: Optional[float] = Field(default=None, description="ราคาเป้าหมาย (สำหรับ Pending Order)")
    
    sl: Optional[float] = Field(default=None, description="ระดับราคา Stop Loss")
    tp: Optional[float] = Field(default=None, description="ระดับราคา Take Profit")
    
    magic_number: int = Field(default=1001, description="รหัสประจำตัวของบอท AI เพื่อให้ระบบ MT5 แยกแยะได้ว่าไม้นี้ใครเปิด")
    comment: str = Field(default="AI_Trade", description="ข้อความบันทึกย่อในออเดอร์ (Order Comment)")

class ExecutionResult(BaseModel):
    """
    โมเดลสำหรับเก็บผลลัพธ์การส่งคำสั่งซื้อขายที่ตอบกลับมาจาก MT5
    """
    success: bool = Field(..., description="ส่งคำสั่งสำเร็จหรือไม่ (True/False)")
    
    # หากสำเร็จ จะได้หมายเลข Ticket กลับมา
    ticket: Optional[int] = Field(default=None, description="หมายเลข Ticket ของออเดอร์ (หากสำเร็จ)")
    
    # หากล้มเหลว จะต้องมีรหัสข้อผิดพลาดและข้อความอธิบาย
    error_code: Optional[int] = Field(default=None, description="รหัส Error Code จากโบรกเกอร์ (หากมี)")
    message: str = Field(..., description="ข้อความอธิบายผลลัพธ์ เช่น 'Order placed successfully' หรือ 'Not enough money'")
    
    filled_price: Optional[float] = Field(default=None, description="ราคาที่จับคู่ได้จริงในตลาด (Slippage อาจทำให้ไม่ตรงกับเป้าหมาย)")