# application/services/risk_service.py
import logging

# นำเข้า Domain Models (Layer 4)
from domain.proposal import TradeProposal
from domain.decision import RiskDecision

# นำเข้า Infrastructure (Layer 8)
from infrastructure.mt5.adapter import MT5Adapter

# นำเข้า Deterministic Engine (Layer 5A) ที่เพิ่งสร้างจากบทที่ 45 และ 46
from application.services.position_sizing import PositionSizingCalculator
from application.services.risk_calculator import RiskCalculator

logger = logging.getLogger(__name__)

class RiskService:
    """
    ผู้จัดการด้านความเสี่ยง (Layer 3)
    ทำหน้าที่ตรวจสอบว่าข้อเสนอการเทรดปลอดภัยและเป็นไปตามกฎการจัดการเงินทุน (Money Management) หรือไม่
    """
    
    def __init__(self, mt5_adapter: MT5Adapter):
        # รับ MT5Adapter เข้ามาผ่าน Dependency Injection
        self.mt5_adapter = mt5_adapter
        
        # 🌟 เพิ่มเครื่องมือคำนวณจาก Layer 5A
        self.position_sizing = PositionSizingCalculator()
        self.risk_calculator = RiskCalculator()
        
        # ตั้งค่ากฎความเสี่ยงพื้นฐาน
        self.max_risk_per_trade_percent = 2.0  

    def evaluate_proposal(self, proposal: TradeProposal) -> RiskDecision:
        """
        ประเมินความเสี่ยงและออกใบผ่านทาง (RiskDecision)
        """
        logger.info(f"🛡️ Evaluating risk for proposal: {proposal.symbol} {proposal.order_type}")
        
        # 1. ดึงข้อมูลพอร์ตล่าสุด (Balance, Equity, Free Margin) จาก MT5
        account = self.mt5_adapter.get_account_snapshot()
        if not account:
            return RiskDecision(
                is_approved=False,
                reason="System Error: ไม่สามารถดึงข้อมูลบัญชีจาก MT5 ได้",
                recommended_lot_size=0.0,
                max_risk_amount=0.0,
                risk_reward_ratio=0.0
            )

        # 2. 🌟 ใช้ RiskCalculator (บทที่ 46) ประเมินความปลอดภัยพอร์ตโดยรวมก่อน
        is_safe, safety_msg = self.risk_calculator.evaluate_account_safety(
            balance=account.balance,
            equity=account.equity,
            margin=account.margin
        )
        
        if not is_safe:
            return RiskDecision(
                is_approved=False,
                reason=safety_msg, # คืนค่าเหตุผลพอร์ตไม่ปลอดภัย
                recommended_lot_size=0.0,
                max_risk_amount=0.0,
                risk_reward_ratio=proposal.reward_to_risk_ratio
            )

        # 3. ตรวจสอบเงื่อนไข R:R (Rule-based Checks ของเดิม)
        rr_ratio = proposal.reward_to_risk_ratio
        if rr_ratio < 1.0:
            return RiskDecision(
                is_approved=False,
                reason=f"อัตราส่วน R:R ต่ำเกินไป ({rr_ratio} < 1.0) ไม่คุ้มค่าที่จะเทรด",
                recommended_lot_size=0.0,
                max_risk_amount=0.0,
                risk_reward_ratio=rr_ratio
            )
            
        if account.free_margin < 100:  
            return RiskDecision(
                is_approved=False,
                reason="Free Margin ในพอร์ตเหลือน้อยเกินไป เสี่ยงต่อการโดน Stop Out",
                recommended_lot_size=0.0,
                max_risk_amount=0.0,
                risk_reward_ratio=rr_ratio
            )

        # 4. 🌟 ใช้ PositionSizingCalculator (บทที่ 45) คำนวณ Lot Size ไดนามิก!
        stop_loss_distance = abs(proposal.entry_price - proposal.stop_loss) if proposal.stop_loss > 0 else 0.0
        
        recommended_lot = self.position_sizing.calculate(
            balance=account.balance,
            stop_loss_points=stop_loss_distance,
            tick_value=1.0 # อนาคตสามารถดึงจาก SymbolSpecification
        )

        # 5. คำนวณงบประมาณความเสี่ยงสูงสุดที่ยอมได้
        max_allowed_risk = account.equity * (self.max_risk_per_trade_percent / 100)

        # 6. สร้างผลการตัดสินใจส่งกลับไปให้ระบบเทรด
        logger.info(f"✅ RiskService อนุมัติออเดอร์ พร้อมปรับ Lot Size จาก {proposal.lot_size} เป็น {recommended_lot}")
        
        return RiskDecision(
            is_approved=True,
            reason="ผ่านเกณฑ์ความเสี่ยงและคำนวณ Lot ไดนามิกสำเร็จ",
            recommended_lot_size=recommended_lot, # <--- คืนค่า Lot ใหม่ที่คำนวณแล้ว
            max_risk_amount=max_allowed_risk,
            risk_reward_ratio=rr_ratio
        )