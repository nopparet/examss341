import pytest
from application.services.position_sizing import PositionSizingCalculator
from application.services.risk_calculator import RiskCalculator
from application.services.signal_validator import SignalValidator
from domain.proposal import TradeProposal

# ---------------------------------------------------------
# 1. ทดสอบ Position Sizing Calculator (บทที่ 45)
# ---------------------------------------------------------
def test_position_sizing_calculation():
    calculator = PositionSizingCalculator(max_risk_percentage=1.0)
    
    # จำลอง: ทุน $10,000, เสี่ยง 1% (=$100), ระยะ Stop Loss 500 จุด
    # Lot = 100 / (500 * 1.0) = 0.20
    lot_size = calculator.calculate(balance=10000.0, stop_loss_points=500.0, tick_value=1.0)
    
    assert lot_size == 0.20, f"Expected 0.20 but got {lot_size}"

def test_position_sizing_fallback():
    calculator = PositionSizingCalculator(default_lot=0.01)
    
    # จำลอง: ไม่มีระยะ Stop Loss (เป็น 0) ระบบต้องใช้สัดส่วนเงินทุน ($1000 ต่อ 0.01 Lot)
    lot_size = calculator.calculate(balance=5000.0, stop_loss_points=0.0)
    
    # ทุน $5000 ควรได้ 0.05 Lot
    assert lot_size == 0.05, f"Expected 0.05 but got {lot_size}"

# ---------------------------------------------------------
# 2. ทดสอบ Risk Calculator (บทที่ 46)
# ---------------------------------------------------------
def test_risk_calculator_safety():
    risk_calc = RiskCalculator(min_margin_level=200.0)
    
    # จำลอง: พอร์ตปลอดภัย (Margin Level สูงปรี๊ด)
    is_safe, msg = risk_calc.evaluate_account_safety(balance=1000.0, equity=1000.0, margin=100.0)
    assert is_safe is True
    assert "ปลอดภัย" in msg

def test_risk_calculator_danger():
    risk_calc = RiskCalculator(min_margin_level=200.0)
    
    # จำลอง: พอร์ตอันตราย (Margin Level = 100% ซึ่งต่ำกว่าเกณฑ์ 200%)
    is_safe, msg = risk_calc.evaluate_account_safety(balance=1000.0, equity=500.0, margin=500.0)
    assert is_safe is False
    assert "ต่ำกว่าเกณฑ์" in msg

# ---------------------------------------------------------
# 3. ทดสอบ Signal Validator (บทที่ 48)
# ---------------------------------------------------------
def test_signal_validator_buy_logic_fail():
    # จำลอง AI หลอน: สั่ง BUY แต่ตั้ง Take Profit ต่ำกว่าราคาเข้า
    bad_proposal = TradeProposal(
        symbol="EURUSD",
        order_type="BUY",
        entry_price=1.1000,
        stop_loss=1.0900,
        take_profit=1.0800, # <--- จุดนี้ผิดตรรกะ BUY
        lot_size=0.01,
        ai_reasoning="AI หลอน",       # แก้ชื่อฟิลด์ให้ตรงกับโมเดล
        confidence_score=0.0,         # เติมฟิลด์ความมั่นใจ
        risk_assessment="Pending"
    )
    
    is_valid, reason = SignalValidator.validate_prices(bad_proposal)
    assert is_valid is False
    assert "Take Profit" in reason
    assert "สูงกว่า" in reason