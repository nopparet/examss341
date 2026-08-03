# infrastructure/alpaca/adapter.py
import os
import logging
from typing import Optional
# หากใช้งานจริงในอนาคต จะต้องติดตั้งไลบรารี alpaca-trade-api
# import alpaca_trade_api as tradeapi 

# นำเข้า Domain Model จากเลเยอร์ 4 เช่นเดียวกับ MT5 Adapter
from domain.account import AccountSnapshot

logger = logging.getLogger(__name__)

class AlpacaAdapter:
    """
    หัวแปลงสำหรับเชื่อมต่อกับ Alpaca API ในอนาคต (Layer 8)
    รองรับการเทรดหุ้นและคริปโต
    """
    
    def __init__(self):
        # ดึง API Key จาก Environment Variables
        self.api_key = os.getenv("ALPACA_API_KEY")
        self.secret_key = os.getenv("ALPACA_SECRET_KEY")
        self.base_url = os.getenv("ALPACA_BASE_URL", "https://paper-api.alpaca.markets")
        self.is_connected = False
        self.api = None

    def connect(self) -> bool:
        """
        เชื่อมต่อกับ Alpaca API
        """
        if not self.api_key or not self.secret_key:
            logger.warning("Alpaca API credentials missing. Running in mock mode.")
            return False
            
        try:
            # จำลองการเชื่อมต่อ (ในอนาคตจะใช้ tradeapi.REST(...))
            # self.api = tradeapi.REST(self.api_key, self.secret_key, self.base_url)
            self.is_connected = True
            logger.info("Successfully connected to Alpaca API!")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Alpaca: {str(e)}")
            return False

    def get_account_snapshot(self) -> Optional[AccountSnapshot]:
        """
        ดึงข้อมูลบัญชีจาก Alpaca และแปลงเป็นโดเมนโมเดล AccountSnapshot
        """
        if not self.is_connected:
            return None
            
        # โค้ดส่วนนี้คือจุดสำคัญ: ไม่ว่าข้อมูลจากโบรกเกอร์จะหน้าตาเป็นอย่างไร
        # เราต้องจับมันใส่กล่อง AccountSnapshot ของเราให้ได้
        try:
            # account = self.api.get_account()
            # จำลองข้อมูลเพื่อการทดสอบ
            snapshot = AccountSnapshot(
                balance=10000.0,
                equity=10500.0,
                margin=2000.0,
                free_margin=8500.0,
                margin_level=525.0
            )
            return snapshot
        except Exception as e:
            logger.error(f"Error mapping Alpaca account to AccountSnapshot: {e}")
            return None