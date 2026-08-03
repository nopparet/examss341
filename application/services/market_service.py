import logging
from typing import List, Optional, Dict, Any

# นำเข้า Domain Models (Layer 4)
from domain.candle import Candle

# นำเข้า Infrastructure (Layer 8)
from infrastructure.mt5.adapter import MT5Adapter

# นำเข้า Deterministic Engine (Layer 5A) - [เพิ่มใหม่]
from application.services.technical_analysis import TechnicalAnalysisService

logger = logging.getLogger(__name__)

class MarketService:
    """
    ผู้จัดการส่วนข้อมูลตลาด (Layer 3)
    ทำหน้าที่ประสานงานดึงข้อมูลราคา แท่งเทียน และคำนวณอินดิเคเตอร์
    """
    
    def __init__(self, mt5_adapter: MT5Adapter, tech_analysis: Optional[TechnicalAnalysisService] = None):
        # รับเครื่องมือผ่าน Dependency Injection
        self.mt5_adapter = mt5_adapter
        # [เพิ่มใหม่] หากไม่มีการส่งเครื่องคิดเลขเข้ามา ให้สร้างขึ้นมาใหม่โดยอัตโนมัติ
        self.tech_analysis = tech_analysis or TechnicalAnalysisService()

    def get_historical_candles(self, symbol: str, timeframe: str, count: int = 100) -> List[Candle]:
        """
        ดึงข้อมูลแท่งเทียนย้อนหลัง
        """
        logger.info(f"📊 Fetching {count} candles for {symbol} on {timeframe}")
        
        if not self.mt5_adapter.is_connected:
            logger.error("❌ MT5 is not connected. Cannot fetch candles.")
            return []
            
        # ดึงข้อมูลจาก MT5 (โครงสร้างเดิมของคุณมาลา)
        raw_data = self.mt5_adapter.fetch_candles(symbol, timeframe, count)
        
        # แปลงข้อมูลดิบเป็น Domain Model (Candle)
        candles = []
        for data in raw_data:
            candles.append(Candle(
                symbol=symbol,
                timeframe=timeframe,
                time=data['time'],
                open=data['open'],
                high=data['high'],
                low=data['low'],
                close=data['close']
            ))
        
        return candles

    def get_current_price(self, symbol: str) -> Optional[float]:
        """
        ดึงราคาล่าสุด (Current Price/Tick) ของคู่เงิน
        """
        if not self.mt5_adapter.is_connected:
            return None
            
        # อนาคตสามารถเปิดใช้บรรทัดนี้ได้เมื่อ MT5Adapter พร้อม
        # return self.mt5_adapter.get_current_price(symbol)
        return 1.1050  # ค่าจำลองชั่วคราว
        
    def check_market_is_open(self, symbol: str) -> bool:
        """
        ตรวจสอบว่าตลาดของคู่เงินนั้นๆ เปิดอยู่หรือไม่
        """
        # is_open = self.mt5_adapter.is_market_open(symbol)
        return True # ค่าจำลองชั่วคราว

    # =========================================================================
    # [เพิ่มใหม่] ฟังก์ชันสำหรับรวบรวมข้อมูลเตรียมส่งให้ AI (ดึงกราฟ + คำนวณอินดิเคเตอร์)
    # =========================================================================
    def get_market_summary(self, symbol: str, timeframe: str) -> Optional[Dict[str, Any]]:
        """
        แพ็กเกจข้อมูลตลาด: ดึงกราฟย้อนหลัง -> หาปัจจุบัน -> คำนวณอินดิเคเตอร์
        """
        # 1. ดึงแท่งเทียนโดยใช้ฟังก์ชันด้านบน (ดึงมา 100 แท่งเพื่อความแม่นยำของ EMA/MACD)
        candles = self.get_historical_candles(symbol, timeframe, count=100)
        
        if not candles:
            return None
            
        # 2. ดึงราคาปัจจุบันจากแท่งล่าสุด
        current_price = candles[-1].close
        
        # 3. คำนวณอินดิเคเตอร์ทางเทคนิค (ใช้งาน Layer 5A)
        try:
            indicators = self.tech_analysis.calculate_all(candles)
        except AttributeError:
            logger.warning("⚠️ พบข้อผิดพลาดในการคำนวณอินดิเคเตอร์ กำลังใช้ค่าเริ่มต้น")
            indicators = {"rsi_14": 50.0, "macd": 0.0, "ema_20": current_price}
            
        # 4. จัดแพ็กเกจส่งกลับ
        return {
            "symbol": symbol,
            "current_price": current_price,
            "indicators": indicators,
            "candles": candles
        }