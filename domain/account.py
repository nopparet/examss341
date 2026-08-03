# domain/account.py
from datetime import datetime
from pydantic import BaseModel, Field

class AccountSnapshot(BaseModel):
    """
    โมเดลสำหรับเก็บสถานะปัจจุบันของบัญชีเทรด
    """
    timestamp: datetime = Field(default_factory=datetime.now, description="เวลาที่บันทึกข้อมูลบัญชี")
    
    balance: float = Field(..., description="ยอดเงินคงเหลือในบัญชี (Balance)")
    equity: float = Field(..., description="ยอดเงินสุทธิรวมกำไรขาดทุนปัจจุบัน (Equity)")
    margin: float = Field(..., description="เงินประกันที่ถูกใช้งานอยู่ (Used Margin)")
    free_margin: float = Field(..., description="เงินประกันที่เหลือสำหรับเปิดออเดอร์ (Free Margin)")
    margin_level: float = Field(..., description="ระดับมาร์จิ้นเป็นเปอร์เซ็นต์ (Margin Level %)")
    
    @property
    def margin_utilization_percent(self) -> float:
        """คำนวณเปอร์เซ็นต์ของมาร์จิ้นที่ถูกใช้งานไปแล้วเทียบกับ Equity"""
        if self.equity <= 0:
            return 0.0
        return round((self.margin / self.equity) * 100, 2)