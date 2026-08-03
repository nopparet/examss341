import logging
import pandas as pd
import pandas_ta as ta
from typing import List, Dict, Any

# นำเข้า Domain Model (Layer 4)
from domain.candle import Candle 

logger = logging.getLogger(__name__)

class TechnicalAnalysisService:
    """
    ระบบประมวลผลเชิงกำหนด (Layer 5A: Deterministic Engine)
    รับผิดชอบการประมวลผลอินดิเคเตอร์ทางเทคนิคด้วย pandas_ta
    """
    
    # 👇 เปลี่ยนชื่อฟังก์ชันจาก calculate_indicators เป็น calculate_all 👇
    def calculate_all(self, candles: List[Candle]) -> Dict[str, Any]:
        """
        แปลงข้อมูล Candle เป็น DataFrame และคำนวณ Technical Indicators
        """
        if len(candles) < 50:
            logger.warning("⚠️ ข้อมูลแท่งเทียนมีน้อยกว่า 50 แท่ง อินดิเคเตอร์บางตัวอาจคำนวณไม่ได้")

        # 1. แปลงข้อมูล Domain Model ให้เป็น Pandas DataFrame เพื่อให้คำนวณง่าย
        df = pd.DataFrame([
            {
                "time": c.time,
                "open": c.open,
                "high": c.high,
                "low": c.low,
                "close": c.close,
                # ใช้ getattr เพื่อป้องกัน Error กรณีที่โมเดล Candle ล่าสุดไม่ได้ส่งค่า volume มา
                "volume": getattr(c, 'volume', 0) 
            }
            for c in candles
        ])

        # 2. ประมวลผลอินดิเคเตอร์ทางเทคนิคด้วย pandas-ta
        # คำนวณ RSI (Relative Strength Index)
        df.ta.rsi(length=14, append=True)
        
        # คำนวณ EMA (Exponential Moving Average)
        df.ta.ema(length=20, append=True)
        df.ta.ema(length=50, append=True)
        
        # คำนวณ MACD
        df.ta.macd(fast=12, slow=26, signal=9, append=True)

        # 3. ดึงข้อมูลของแท่งเทียน "ล่าสุด" ที่คำนวณเสร็จแล้ว
        latest = df.iloc[-1]

        # 4. จัดรูปแบบข้อมูลเตรียมส่งต่อให้ AI (Layer 5B)
        indicators = {
            "current_close": float(latest["close"]),
            "rsi_14": round(float(latest.get("RSI_14", 50.0)), 2),
            "ema_20": round(float(latest.get("EMA_20", 0.0)), 5),
            "ema_50": round(float(latest.get("EMA_50", 0.0)), 5),
            "macd": round(float(latest.get("MACD_12_26_9", 0.0)), 5),
            "macd_histogram": round(float(latest.get("MACDh_12_26_9", 0.0)), 5),
        }
        
        logger.info(f"📊 คำนวณอินดิเคเตอร์สำเร็จ: RSI={indicators['rsi_14']}, MACD={indicators['macd_histogram']}")
        return indicators