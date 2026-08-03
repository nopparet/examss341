import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class PositionSizingCalculator:
    """
    ระบบประมวลผลเชิงกำหนด (Layer 5A: Deterministic Engine)
    รับผิดชอบการคำนวณขนาด Lot Size ที่เหมาะสมตามความเสี่ยง (บทที่ 45)
    """
    
    def __init__(self, max_risk_percentage: float = 1.0, default_lot: float = 0.01, max_lot: float = 1.0):
        # กำหนดความเสี่ยงสูงสุดต่อออเดอร์ (ค่าเริ่มต้นคือ 1% ของเงินทุน)
        self.max_risk_percentage = max_risk_percentage
        self.default_lot = default_lot
        self.max_lot = max_lot

    def calculate(self, balance: float, stop_loss_points: float = 0.0, tick_value: float = 1.0) -> float:
        """
        คำนวณขนาด Lot โดยอิงจากเงินทุน (Balance) และระยะ Stop Loss
        """
        try:
            if balance <= 0:
                logger.warning("เงินทุน (Balance) น้อยกว่าหรือเท่ากับ 0 ระบบจะใช้ Default Lot")
                return self.default_lot

            # 1. คำนวณจำนวนเงินความเสี่ยงสูงสุด (Risk Amount)
            risk_amount = balance * (self.max_risk_percentage / 100.0)

            # 2. กรณีที่มีการตั้งระยะ Stop Loss ที่ชัดเจน
            if stop_loss_points > 0 and tick_value > 0:
                calculated_lot = risk_amount / (stop_loss_points * tick_value)
                
            # 3. กรณีที่ไม่มี Stop Loss (ใช้สัดส่วนเงินทุนคงที่: $1000 ต่อ 0.01 Lot)
            else:
                calculated_lot = (balance / 1000.0) * 0.01

            # 4. ปัดเศษทศนิยมให้เหลือ 2 ตำแหน่ง (ตามมาตรฐาน MT5)
            final_lot = round(calculated_lot, 2)

            # 5. ควบคุมไม่ให้ Lot เล็กหรือใหญ่เกินไป (Min/Max Boundary)
            if final_lot < self.default_lot:
                final_lot = self.default_lot
            elif final_lot > self.max_lot:
                final_lot = self.max_lot
                logger.warning(f"ขนาด Lot ที่คำนวณได้เกินขีดจำกัด! ปรับลดลงเหลือ Max Lot: {self.max_lot}")

            logger.info(f"📐 คำนวณ Position Sizing: Balance=${balance:.2f} -> Lot Size={final_lot}")
            return final_lot

        except Exception as e:
            logger.error(f"❌ เกิดข้อผิดพลาดในการคำนวณ Position Sizing: {e}")
            return self.default_lot