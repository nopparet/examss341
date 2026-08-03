import logging
from typing import Optional

# นำเข้า Domain Models (Layer 4)
from domain.proposal import TradeProposal
from domain.execution import ExecutionRequest, ExecutionResult
from infrastructure.database.models import TradeRecordModel

# นำเข้า Infrastructure (Layer 8)
from infrastructure.mt5.adapter import MT5Adapter
from infrastructure.repositories.trade_journal import TradeJournalRepository

logger = logging.getLogger(__name__)

class ExecutionService:
    """
    ผู้จัดการส่วนการส่งคำสั่งซื้อขาย (Layer 3)
    ทำหน้าที่ประสานงานระหว่าง MT5 และ ฐานข้อมูล
    """
    
    # ใช้หลักการ Dependency Injection
    def __init__(self, mt5_adapter: MT5Adapter, journal_repo: Optional[TradeJournalRepository] = None):
        self.mt5_adapter = mt5_adapter
        self.journal_repo = journal_repo

    def process_approved_proposal(self, proposal: TradeProposal) -> ExecutionResult:
        """
        รับข้อเสนอที่ผ่านการกรองความเสี่ยงแล้ว ไปจัดการส่งเข้าตลาดจริง
        """
        logger.info(f"🚀 Processing approved proposal for {proposal.symbol} - {proposal.order_type}")
        
        # 1. แปลง TradeProposal เป็น ExecutionRequest (เตรียมยิง)
        request = ExecutionRequest(
            symbol=proposal.symbol,
            order_type=proposal.order_type,
            volume=proposal.lot_size,
            price=proposal.entry_price,
            sl=proposal.stop_loss,
            tp=proposal.take_profit
        )
        
        # 2. ส่งคำสั่งไปยัง MT5 ของจริง (เชื่อมต่อกับ Layer 8)
        # อัปเดต: เพิ่มการส่งราคา, SL, และ TP ตามค่าที่คำนวณมา
        adapter_result = self.mt5_adapter.execute_order(
            symbol=request.symbol,
            action=request.order_type, 
            volume=request.volume,
            price=request.price,
            sl=request.sl,
            tp=request.tp
        )
        
        # 3. ตรวจสอบผลลัพธ์ที่ตอบกลับมาจาก MT5
        if not adapter_result.get("success"):
            logger.error(f"❌ Execution failed: {adapter_result.get('message')}")
            return ExecutionResult(
                success=False, 
                ticket=None, 
                message=adapter_result.get('message'),
                filled_price=None
            )
            
        result = ExecutionResult(
            success=True,
            ticket=adapter_result.get("ticket"),
            message=adapter_result.get("message"),
            filled_price=adapter_result.get("price")
        )
        
        # 4. ถ้ายิงสำเร็จ ให้นำข้อมูลไปบันทึกลงฐานข้อมูลประวัติการเทรด
        if result.success and result.ticket:
            try:
                trade_record = TradeRecordModel(
                    ticket=result.ticket,
                    symbol=proposal.symbol,
                    order_type=proposal.order_type,
                    volume=proposal.lot_size,
                    open_price=result.filled_price or proposal.entry_price,
                    # อัปเดต: เก็บข้อมูล SL/TP ลงฐานข้อมูลด้วย
                    sl=proposal.stop_loss,
                    tp=proposal.take_profit,
                    ai_reasoning=proposal.ai_reasoning
                )
                
                if self.journal_repo:
                    self.journal_repo.add(trade_record)
                    logger.info(f"💾 Trade {result.ticket} saved to database.")
                    
            except Exception as e:
                logger.error(f"❌ Failed to save trade {result.ticket} to DB: {e}")
                
        return result