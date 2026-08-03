import logging
from infrastructure.database.repositories.trade_repository import TradeRepository
from typing import Dict, Any, Optional

# นำเข้า Domain Models (Layer 4)
from domain.proposal import TradeProposal

# นำเข้า Services อื่นๆ (Layer 3 และ 5B)
from application.services.market_service import MarketService
from application.services.ai_service import AIService
from application.services.risk_service import RiskService
from application.services.execution_service import ExecutionService

logger = logging.getLogger(__name__)

class TradingService:
    """
    ผู้จัดการใหญ่ของแอปพลิเคชัน (Layer 3)
    ทำหน้าที่รวบรวม Service ย่อยๆ เข้าด้วยกันเพื่อรัน Workflow การเทรดที่สมบูรณ์
    """
    
    def __init__(
        self, 
        market_service: MarketService,
        ai_service: AIService,
        risk_service: RiskService, 
        execution_service: ExecutionService,
        trade_repository: TradeRepository
    ):
        self.market_service = market_service
        self.ai_service = ai_service
        self.risk_service = risk_service
        self.execution_service = execution_service
        self.trade_repository = trade_repository

    # =========================================================================
    # ระบบที่ 1: อัตโนมัติเต็มรูปแบบ (Fully Auto) - [ดึงข้อมูลตลาดจริง 100%]
    # =========================================================================
    def run_trading_cycle(self, symbol: str, timeframe: str):
        """
        กระบวนการทำงาน 1 รอบ: ดึงกราฟของจริง -> AI วิเคราะห์ -> คุมความเสี่ยง -> ยิงออเดอร์
        """
        logger.info(f"🔄 เริ่มต้นรอบการทำงาน (Trading Loop) สำหรับ {symbol} [{timeframe}]")
        
        # 1. Observe (ดึงข้อมูลตลาดของจริงจาก Layer 3)
        market_data = self.market_service.get_market_summary(symbol, timeframe)
        
        if not market_data:
            logger.warning(f"⚠️ ไม่สามารถดึงข้อมูลตลาดของ {symbol} ได้ ข้ามการเทรดในรอบนี้")
            return

        # แกะกล่องข้อมูลที่ MarketService แพ็กมาให้
        current_price = market_data.get("current_price", 0.0)
        indicators = market_data.get("indicators", {})

        logger.info(f"📈 ข้อมูลพร้อม! ราคาปัจจุบัน: {current_price}, RSI: {indicators.get('rsi_14', 'N/A')}")

        # 2. Decide (ส่งข้อมูลจริงให้ AI วิเคราะห์)
        proposal = self.ai_service.analyze_market(symbol, current_price, indicators)

        if not proposal or proposal.order_type == "WAIT":
            logger.info("⏸️ AI แนะนำให้รอดูสถานการณ์ (WAIT) จบรอบการทำงาน")
            return

        # 3. Act & Risk Check (ส่งต่อให้ฝ่ายบริหารความเสี่ยงและลงมือเทรด)
        logger.info(f"✨ AI แนะนำให้ออกออเดอร์ {proposal.order_type} ส่งต่อให้ฝ่ายบริหารความเสี่ยง...")
        self.process_ai_trade_proposal(proposal)

    # =========================================================================
    # ระบบที่ 2: กึ่งอัตโนมัติ / จัดการคำสั่ง (จัดการความเสี่ยงและส่งออเดอร์)
    # =========================================================================
    def process_ai_trade_proposal(self, proposal: TradeProposal) -> Dict[str, Any]:
        """
        กระบวนการหลัก: รับข้อเสนอจาก AI ตรวจสอบความเสี่ยง และส่งคำสั่งเทรด
        """
        logger.info(f"--- 🚀 Starting Trade Workflow for {proposal.symbol} ---")
        
        # 1. ตรวจสอบสถานะตลาด
        is_open = self.market_service.check_market_is_open(proposal.symbol)
        if not is_open:
            logger.warning(f"Trade rejected: Market for {proposal.symbol} is closed.")
            return {"status": "rejected", "reason": "Market is closed"}

        # 2. ตรวจสอบความเสี่ยง (Risk Management)
        risk_decision = self.risk_service.evaluate_proposal(proposal)
        
        if not risk_decision.is_approved:
            logger.warning(f"🚫 Trade rejected by RiskService: {risk_decision.reason}")
            return {
                "status": "rejected", 
                "reason": risk_decision.reason,
            }
            
        logger.info("✅ Risk evaluation passed. Proceeding to execution.")
        
        # ปรับ Lot Size ตามที่ระบบคณิตศาสตร์คำนวณให้ใหม่
        proposal.lot_size = risk_decision.recommended_lot_size

        # 3. ดำเนินการส่งคำสั่ง (Execution)
        execution_result = self.execution_service.process_approved_proposal(proposal)
        
        if execution_result.success:
            logger.info(f"🎉 Trade executed successfully! Ticket: {execution_result.ticket}")
            
            # ==========================================
            # 👇 [เพิ่มใหม่ตรงนี้] บันทึกข้อมูลลงฐานข้อมูลเมื่อเทรดสำเร็จ
            # ==========================================
            entry_price = getattr(execution_result, 'price', 0.0)
            self.trade_repository.save_trade(
                ticket_id=execution_result.ticket,
                proposal=proposal,
                entry_price=entry_price
            )
            # ==========================================
            
            return {
                "status": "success",
                "ticket": execution_result.ticket,
                "message": execution_result.message
            }
        else:
            logger.error(f"❌ Trade execution failed: {execution_result.message}")
            return {
                "status": "failed",
                "reason": execution_result.message
            }