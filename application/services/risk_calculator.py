# application/services/risk_calculator.py
import logging
from typing import Tuple

logger = logging.getLogger(__name__)

class RiskCalculator:
    """
    ระบบประมวลผลเชิงกำหนด (Layer 5A: Deterministic Engine)[cite: 1]
    รับผิดชอบอัลกอริทึม Risk Calculations และ Position Sizing[cite: 1]
    """
    
    def __init__(self, min_margin_level: float = 200.0, max_drawdown_pct: float = 5.0):
        # กำหนดเกณฑ์ความปลอดภัยขั้นต่ำ
        self.min_margin_level = min_margin_level      # Margin Level ห้ามต่ำกว่า 200%
        self.max_drawdown_pct = max_drawdown_pct      # พอร์ตห้ามติดลบรวมกันเกิน 5% 

    def evaluate_account_safety(self, balance: float, equity: float, margin: float) -> Tuple[bool, str]:
        """
        ประเมินสถานะบัญชีด้วยสมการคณิตศาสตร์
        คืนค่ากลับมาเป็น (Boolean ความปลอดภัย, ข้อความเหตุผล)
        """
        try:
            # 1. คำนวณ Margin Level
            if margin > 0:
                margin_level = (equity / margin) * 100.0
            else:
                margin_level = float('inf') # ถ้าไม่มีออเดอร์ค้างอยู่เลย Margin Level จะปลอดภัย 100%

            # 2. คำนวณ Drawdown (เทียบ Equity ปัจจุบันกับ Balance)
            if balance > 0 and equity < balance:
                drawdown = ((balance - equity) / balance) * 100.0
            else:
                drawdown = 0.0 # ถ้า Equity มากกว่า Balance แปลว่ามีกำไร ไม่มี Drawdown

            # 3. ตรวจสอบเงื่อนไขการเบรกฉุกเฉิน (Deterministic Rules)[cite: 1]
            if margin_level < self.min_margin_level:
                reason = f"🚨 ไม่อนุมัติ: Margin Level ({margin_level:.2f}%) ต่ำกว่าเกณฑ์ปลอดภัย ({self.min_margin_level}%)"
                logger.warning(reason)
                return False, reason

            if drawdown > self.max_drawdown_pct:
                reason = f"🚨 ไม่อนุมัติ: พอร์ตมี Drawdown ({drawdown:.2f}%) สูงกว่าเกณฑ์ที่รับได้ ({self.max_drawdown_pct}%)"
                logger.warning(reason)
                return False, reason

            # ผ่านทุกด่าน ถือว่าปลอดภัย!
            success_msg = f"✅ สถานะบัญชีปลอดภัย (Margin Level: {margin_level:.2f}%, Drawdown: {drawdown:.2f}%)"
            logger.info(success_msg)
            return True, success_msg

        except Exception as e:
            error_msg = f"❌ เกิดข้อผิดพลาดในการคำนวณความเสี่ยง: {e}"
            logger.error(error_msg)
            return False, error_msg

    @staticmethod
    def calculate_lot_size(
        account_balance: float, 
        risk_percentage: float, 
        entry_price: float, 
        stop_loss: float, 
        point_value: float = 1.0, 
        contract_size: float = 100.0,
        min_lot: float = 0.01,
        max_lot: float = 100.0
    ) -> float:
        """
        คำนวณ Lot Size ที่ปลอดภัยที่สุดตามระยะ Stop Loss (Position Sizing)[cite: 1]
        """
        # 1. จำนวนเงินสูงสุดที่ยอมเสียได้ในไม้นี้
        max_risk_amount = account_balance * (risk_percentage / 100.0)
        
        # 2. ระยะห่างของ Stop Loss (คิดเป็นตัวเลขสัมบูรณ์)
        sl_distance = abs(entry_price - stop_loss)
        
        if sl_distance <= 0:
            logger.warning("⚠️ ระยะ Stop Loss เป็น 0 หรือผิดพลาด บังคับใช้ Min Lot")
            return min_lot
            
        # 3. คำนวณ Lot Size ตามสมการความเสี่ยง
        risk_per_lot = sl_distance * contract_size * point_value
        
        if risk_per_lot == 0:
            return min_lot
            
        raw_lot_size = max_risk_amount / risk_per_lot
        
        # 4. ปัดเศษทศนิยม 2 ตำแหน่ง และจำกัดด้วย Min/Max
        safe_lot_size = round(raw_lot_size, 2)
        safe_lot_size = max(min_lot, min(safe_lot_size, max_lot))
        
        logger.info(f"🔢 คำนวณ Lot Size: ทุน=${account_balance}, เสี่ยง={risk_percentage}%, ขาดทุนสูงสุด=${max_risk_amount:.2f} -> สรุปได้ {safe_lot_size} Lots")
        
        return safe_lot_size