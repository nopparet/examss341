import logging
from typing import Tuple
from domain.proposal import TradeProposal

logger = logging.getLogger(__name__)

class SignalValidator:
    """
    ระบบประมวลผลเชิงกำหนด (Layer 5A: Deterministic Engine)
    ทำหน้าที่ตรวจสอบความถูกต้องทางตรรกะของสัญญาณเทรด (บทที่ 48)
    """

    @staticmethod
    def validate_prices(proposal: TradeProposal) -> Tuple[bool, str]:
        """
        ตรวจสอบความสมเหตุสมผลของ Entry, Stop Loss และ Take Profit
        คืนค่า (ผ่าน/ไม่ผ่าน, เหตุผล)
        """
        try:
            order_type = proposal.order_type.upper()
            entry = proposal.entry_price
            sl = proposal.stop_loss
            tp = proposal.take_profit

            # 1. ตรวจสอบว่าราคามีค่าติดลบหรือเป็นศูนย์หรือไม่ (ยกเว้น SL/TP เป็น 0 คือไม่ได้ตั้งค่า)
            if entry <= 0:
                return False, f"ราคา Entry Price ไม่ถูกต้อง ({entry})"

            # 2. ตรวจสอบตรรกะของออเดอร์ BUY
            if order_type == "BUY":
                if tp > 0 and tp <= entry:
                    return False, f"ตรรกะ BUY ผิดพลาด: Take Profit ({tp}) ต้องสูงกว่าราคาเข้า ({entry})"
                if sl > 0 and sl >= entry:
                    return False, f"ตรรกะ BUY ผิดพลาด: Stop Loss ({sl}) ต้องต่ำกว่าราคาเข้า ({entry})"

            # 3. ตรวจสอบตรรกะของออเดอร์ SELL
            elif order_type == "SELL":
                if tp > 0 and tp >= entry:
                    return False, f"ตรรกะ SELL ผิดพลาด: Take Profit ({tp}) ต้องต่ำกว่าราคาเข้า ({entry})"
                if sl > 0 and sl <= entry:
                    return False, f"ตรรกะ SELL ผิดพลาด: Stop Loss ({sl}) ต้องสูงกว่าราคาเข้า ({entry})"
                    
            else:
                return False, f"ไม่รู้จักประเภทคำสั่งเทรด: {order_type}"

            # หากผ่านทุกด่าน ถือว่าตรรกะถูกต้อง
            logger.info(f"🔍 สัญญาณเทรด {order_type} สำหรับ {proposal.symbol} ผ่านการตรวจสอบตรรกะแล้ว")
            return True, "สัญญาณมีความถูกต้องตามหลักคณิตศาสตร์"

        except Exception as e:
            logger.error(f"❌ ระบบ Validator เกิดข้อผิดพลาด: {e}")
            return False, f"Validation Error: {e}"