# builders/proposal_builder.py
from domain.proposal import TradeProposal
import logging

logger = logging.getLogger(__name__)

class TradeProposalBuilder:
    """
    Layer 6: Builders
    ทำหน้าที่รับข้อมูลดิบจาก AI และ Market Data มารวบรวมและตรวจสอบความถูกต้อง
    ก่อนจะสร้างเป็น Final Trade Proposal (Layer 7) เพื่อส่งให้ MT5
    """
    
    def __init__(self, symbol: str, order_type: str):
        self.symbol = symbol
        self.order_type = order_type.upper()
        
        # กำหนดค่าเริ่มต้น
        self.entry_price = 0.0
        self.stop_loss = 0.0
        self.take_profit = 0.0
        self.lot_size = 0.01 # ค่าเริ่มต้นปลอดภัยที่สุด
        
        self.ai_reasoning = ""
        self.confidence_score = 0.0
        self.risk_assessment = ""

    def set_validated_prices(self, current_price: float, ai_suggested_sl: float, ai_suggested_tp: float, min_distance_points: float = 50.0):
        """
        ฟังก์ชันยืนยันจุดเข้า, SL และ TP 
        ป้องกันไม่ให้ AI ตั้ง SL/TP ใกล้ราคาปัจจุบันเกินไปจนโบรกเกอร์ปฏิเสธคำสั่ง (Invalid Stops)
        """
        self.entry_price = current_price
        
        # คำนวณระยะห่างขั้นต่ำ (สมมติ 1 point = 0.01 สำหรับ XAUUSD, หรือปรับตาม Tick Size จริง)
        min_distance = min_distance_points * 0.01 
        
        if self.order_type == "BUY":
            # ตรวจสอบ Stop Loss ขา Buy (ต้องต่ำกว่า Entry)
            if ai_suggested_sl >= self.entry_price - min_distance:
                logger.warning("⚠️ AI ตั้ง SL แคบเกินไป ระบบกำลังปรับให้กว้างขึ้นตามระยะขั้นต่ำ")
                self.stop_loss = self.entry_price - min_distance
            else:
                self.stop_loss = ai_suggested_sl
                
            # ตรวจสอบ Take Profit ขา Buy (ต้องสูงกว่า Entry)
            if ai_suggested_tp <= self.entry_price + min_distance:
                self.take_profit = self.entry_price + (self.entry_price - self.stop_loss) * 1.5 # บังคับ R:R อย่างน้อย 1:1.5
            else:
                self.take_profit = ai_suggested_tp
                
        elif self.order_type == "SELL":
            # ตรวจสอบ Stop Loss ขา Sell (ต้องสูงกว่า Entry)
            if ai_suggested_sl <= self.entry_price + min_distance:
                logger.warning("⚠️ AI ตั้ง SL แคบเกินไป ระบบกำลังปรับให้กว้างขึ้นตามระยะขั้นต่ำ")
                self.stop_loss = self.entry_price + min_distance
            else:
                self.stop_loss = ai_suggested_sl
                
            # ตรวจสอบ Take Profit ขา Sell (ต้องต่ำกว่า Entry)
            if ai_suggested_tp >= self.entry_price - min_distance:
                self.take_profit = self.entry_price - (self.stop_loss - self.entry_price) * 1.5
            else:
                self.take_profit = ai_suggested_tp
                
        return self

    def set_ai_context(self, reasoning: str, confidence: float, risk_assessment: str):
        self.ai_reasoning = reasoning
        self.confidence_score = max(0.0, min(100.0, confidence)) # บังคับให้อยู่ในกรอบ 0-100
        self.risk_assessment = risk_assessment
        return self

    def set_lot_size(self, lot_size: float):
        self.lot_size = lot_size
        return self

    def build(self) -> TradeProposal:
        """ประกอบร่างขั้นสุดท้ายเป็น Domain Model"""
        return TradeProposal(
            symbol=self.symbol,
            order_type=self.order_type,
            entry_price=round(self.entry_price, 2),
            stop_loss=round(self.stop_loss, 2),
            take_profit=round(self.take_profit, 2),
            lot_size=self.lot_size,
            ai_reasoning=self.ai_reasoning,
            confidence_score=self.confidence_score,
            risk_assessment=self.risk_assessment
        )