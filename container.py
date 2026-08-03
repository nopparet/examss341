import os
import logging
from dotenv import load_dotenv
from application.scheduler import TradingScheduler
from infrastructure.database.repositories.trade_repository import TradeRepository
# เพิ่มบรรทัดนี้ไว้ด้านบนสุดของไฟล์ container.py
# แก้ไขบรรทัด Import ด้านบนสุดเป็นแบบนี้:
from infrastructure.database.repositories.trade_repository import TradeRepository

# นำเข้า Infrastructure (Layer 8)
from infrastructure.mt5.adapter import MT5Adapter
from infrastructure.database.database import SessionLocal  # <--- [เพิ่มใหม่] นำเข้า Database Session

# 🛠️ [แก้ไขเส้นทางให้ถูกต้อง] เติม .database เพื่อไม่ให้ติดเส้นใต้สีเหลือง
#from infrastructure.database.repositories.trade_journal import TradeJournalRepository

# นำเข้า Deterministic Engine (Layer 5A) <--- [เพิ่มใหม่] นำเข้าเครื่องมือคณิตศาสตร์
from application.services.position_sizing import PositionSizingCalculator
from application.services.risk_calculator import RiskCalculator
from application.services.technical_analysis import TechnicalAnalysisService
from application.services.volatility_filter import VolatilityFilter
from application.services.signal_validator import SignalValidator

# นำเข้า Services (Layer 3 & 5B)
from application.services.market_service import MarketService
from application.services.risk_service import RiskService
from application.services.execution_service import ExecutionService
from application.services.trading_service import TradingService
from application.services.ai_service import AIService 

# 1. โหลดค่าจากไฟล์ .env (ใช้ override=True)
load_dotenv(override=True)

logger = logging.getLogger(__name__)

class AppContainer:
    """
    โรงประกอบของระบบ: ทำหน้าที่สร้างและเชื่อมต่อ Object (Dependency Injection)
    เพื่อให้โปรแกรมนำไปใช้งานได้ทันที
    """
    def __init__(self):
        logger.info("Initializing App Container...")
        
        # 2. โหลดค่า API Key สำหรับ AI 
        ai_api_key = os.getenv("AI_API_KEY", "")
        ai_provider = os.getenv("AI_PROVIDER", "gemini")
        
        # --- ตัวช่วยเช็ค ---
        print("\n==================================================")
        print(f"DEBUG: กำลังใช้งานระบบ AI -> '{ai_provider}'")
        print(f"DEBUG: รหัส API Key -> '{ai_api_key[:10]}...' (แสดงแค่ 10 ตัวแรก)")
        print("==================================================\n")
        
        # ==========================================
        # 3. สร้าง Infrastructure (Layer 8)
        # ==========================================
        self.mt5_adapter = MT5Adapter()
        
        # [อัปเดตใหม่] เชื่อมต่อฐานข้อมูลจริงแทนการใช้ None
        self.db_session = SessionLocal() 
        self.journal_repo = TradeRepository()

        self.trade_repository = TradeRepository()
        
        # ==========================================
        # 4. สร้าง Deterministic Engine (Layer 5A) - [เพิ่มใหม่ทั้งหมด]
        # ==========================================
        self.position_sizing = PositionSizingCalculator(max_risk_percentage=2.0)
        self.risk_calculator = RiskCalculator(min_margin_level=200.0, max_drawdown_pct=5.0)
        self.tech_analysis = TechnicalAnalysisService()
        self.volatility_filter = VolatilityFilter(atr_length=14)
        self.signal_validator = SignalValidator()

        # ==========================================
        # 5. สร้าง Application Services (Layer 3 & 5B)
        # ==========================================
        self.market_service = MarketService(mt5_adapter=self.mt5_adapter)
        
        # ส่ง MT5Adapter เข้าไปให้ RiskService ใช้
        self.risk_service = RiskService(mt5_adapter=self.mt5_adapter)
        
        # ส่ง MT5 และ Database เข้าไปให้ ExecutionService
        self.execution_service = ExecutionService(
            mt5_adapter=self.mt5_adapter, 
            journal_repo=self.journal_repo,
        )
        
        # ---------------------------------------------------------
        # 🤖 [เตรียมพื้นที่สำหรับ Layer 5B: Multi-Agent AI Decision Engine]
        # ---------------------------------------------------------
        
        # 1. สร้าง Agent ย่อยแต่ละตัว (Workers)
        # self.gpt_agent = GPTAgent(api_key=ai_api_key)         # 📌 บทที่ 63
        # self.claude_agent = ClaudeAgent(api_key=ai_api_key)   # 📌 บทที่ 64
        # self.fingpt_agent = FinGPTAgent(api_key=ai_api_key)   # 📌 บทที่ 65
        
        # 2. สร้าง Supervisor (LangGraph) และมอบหมายลูกน้องให้
        # self.ai_supervisor = LangGraphSupervisor(             # 📌 บทที่ 62
        #     gpt=self.gpt_agent,
        #     claude=self.claude_agent,
        #     fingpt=self.fingpt_agent
        # )

        # * หมายเหตุ: ในขณะที่กำลังพัฒนา Multi-Agent เราจะยังคงใช้ AIService แบบเดี่ยวๆ ไปก่อน
        self.ai_service = AIService(api_key=ai_api_key, provider=ai_provider)
        
        # ---------------------------------------------------------
        
        # สร้าง Service ผู้จัดการใหญ่
        self.trading_service = TradingService(
            market_service=self.market_service,
            ai_service=self.ai_service,  # อนาคตจะเปลี่ยนบรรทัดนี้เป็น ai_supervisor
            risk_service=self.risk_service,
            execution_service=self.execution_service,
            trade_repository=self.trade_repository
        )

        self.scheduler = TradingScheduler(trading_service=self.trading_service)
        
        logger.info("✅ App Container พร้อมใช้งาน ทุกระบบเชื่อมต่อกันสมบูรณ์!")

    def __del__(self):
        """เคลียร์การเชื่อมต่อฐานข้อมูลเมื่อโปรแกรมปิดตัว [เพิ่มใหม่]"""
        if hasattr(self, 'db_session'):
            self.db_session.close()

# สร้างตัวแทน (Instance) ของ Container เพียงตัวเดียว
container = AppContainer()