import logging
import pandas as pd
import pandas_ta as ta
from typing import List, Tuple

# นำเข้า Domain Model (Layer 4)
from domain.candle import Candle 

logger = logging.getLogger(__name__)

class VolatilityFilter:
    """
    ระบบประมวลผลเชิงกำหนด (Layer 5A: Deterministic Engine)
    ทำหน้าที่ประเมินความผันผวนของตลาดว่าเหมาะสมกับการเทรดหรือไม่ (บทที่ 49)
    """
    
    def __init__(self, atr_length: int = 14, min_atr_threshold: float = 0.0005, max_atr_threshold: float = 0.0050):
        self.atr_length = atr_length
        # กำหนดขอบเขตความผันผวนที่รับได้ (ตัวเลขนี้อาจต้องปรับจูนตามคู่เงิน เช่น EURUSD)
        self.min_atr_threshold = min_atr_threshold  # ต่ำกว่านี้คือตลาดนิ่งเกินไป
        self.max_atr_threshold = max_atr_threshold  # สูงกว่านี้คือตลาดผันผวนรุนแรงเกินไป (เช่น ช่วงข่าวแรง)

    def is_market_tradeable(self, candles: List[Candle]) -> Tuple[bool, str, float]:
        """
        คำนวณค่า ATR และตรวจสอบว่าตลาดอยู่ในสภาวะที่ปลอดภัยต่อการเทรดหรือไม่
        คืนค่า (ผ่าน/ไม่ผ่าน, เหตุผล, ค่า ATR ปัจจุบัน)
        """
        try:
            # ต้องมีข้อมูลแท่งเทียนมากกว่าจำนวน period ที่จะคำนวณ
            if len(candles) <= self.atr_length:
                logger.warning("ข้อมูลแท่งเทียนมีน้อยเกินไป ข้ามการกรองความผันผวน")
                return True, "ข้อมูลไม่พอคำนวณ ข้ามการตรวจสอบ", 0.0

            # 1. แปลงข้อมูลเป็น DataFrame
            df = pd.DataFrame([
                {"high": c.high, "low": c.low, "close": c.close}
                for c in candles
            ])

            # 2. คำนวณค่า ATR ด้วย pandas_ta
            df.ta.atr(length=self.atr_length, append=True)
            
            # ดึงค่า ATR ของแท่งเทียนล่าสุด (คอลัมน์จะชื่อประมาณ ATRr_14)
            atr_col_name = f"ATRr_{self.atr_length}"
            latest_atr = float(df.iloc[-1][atr_col_name])

            # 3. ตรวจสอบเงื่อนไข (Deterministic Rules)
            if latest_atr < self.min_atr_threshold:
                reason = f"ตลาดมีความผันผวนต่ำเกินไป (ATR: {latest_atr:.5f}) ไม่คุ้มค่า Spread"
                logger.warning(f"⏸️ ระงับการเทรด: {reason}")
                return False, reason, latest_atr
                
            if latest_atr > self.max_atr_threshold:
                reason = f"ตลาดมีความผันผวนสูงเกินไป (ATR: {latest_atr:.5f}) เสี่ยงต่อการโดนกวาด Stop Loss"
                logger.warning(f"⏸️ ระงับการเทรด: {reason}")
                return False, reason, latest_atr

            # ผ่านเกณฑ์
            success_msg = f"ตลาดมีความผันผวนเหมาะสมสำหรับการเทรด (ATR: {latest_atr:.5f})"
            logger.info(f"✅ {success_msg}")
            return True, success_msg, latest_atr

        except Exception as e:
            logger.error(f"❌ เกิดข้อผิดพลาดใน VolatilityFilter: {e}")
            # หากคำนวณพลาด ให้ปล่อยผ่านไปก่อนเพื่อให้ระบบไม่หยุดทำงาน
            return True, f"Error ในการคำนวณ: {e}", 0.0