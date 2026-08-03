import logging
import json
import google.generativeai as genai
from typing import Dict, Any, Optional

# นำเข้า Domain Model
from domain.proposal import TradeProposal

logger = logging.getLogger(__name__)

class AIService:
    """
    ระบบประมวลผลแบบฮิวริสติก (Layer 5B: Heuristic Engine)
    ผสานการเชื่อมต่อ Gemini API ของจริง เข้ากับระบบโครงสร้าง TradeProposal
    """
    
    def __init__(self, api_key: str, provider: str = "gemini"):
        self.api_key = api_key
        self.provider = provider
        self.model = None
        logger.info(f"🚀 AI Service initialized with provider: {self.provider}")
        
        if self.provider.lower() == "gemini" and self.api_key:
            genai.configure(api_key=self.api_key)
            try:
                # บังคับใช้เวอร์ชันใหม่ล่าสุด
                self.model = genai.GenerativeModel('gemini-3.6-flash')
                logger.info("✅ Successfully initialized gemini-3.6-flash")
            except Exception as e:
                logger.error(f"❌ Error init model: {e}")

    def analyze_market(self, symbol: str, current_price: float, indicators: Dict[str, Any]) -> Optional[TradeProposal]:
        """
        ส่งข้อมูลอินดิเคเตอร์ให้ Gemini วิเคราะห์ และแปลงผลลัพธ์กลับมาเป็น TradeProposal
        """
        if not self.model:
            logger.error("⚠️ AI Model not initialized. Check API Key.")
            return None

        # 1. สร้าง Prompt โดยนำข้อมูล Fact จาก Layer 5A มาประกอบ
        prompt = f"""
        คุณคือ AI ผู้เชี่ยวชาญการเทรด Forex
        วิเคราะห์ข้อมูลทางเทคนิคสำหรับคู่เงิน {symbol}:
        - ราคาปัจจุบัน: {current_price}
        - RSI (14): {indicators.get('rsi_14', 'N/A')}
        - MACD: {indicators.get('macd', 'N/A')}
        - EMA 20: {indicators.get('ema_20', 'N/A')}
        
        ตอบกลับเป็นรูปแบบ JSON เท่านั้น ห้ามมีคำอธิบายอื่นๆ และห้ามมีสัญลักษณ์ Markdown ครอบ:
        {{
            "order_type": "BUY" หรือ "SELL" หรือ "WAIT",
            "confidence_score": ตัวเลขความมั่นใจ 0-100,
            "entry_price": {current_price},
            "stop_loss": ตัวเลขจุดตัดขาดทุน (ถ้าน้อยกว่า 0 ให้ใส่ 0),
            "take_profit": ตัวเลขจุดทำกำไร (ถ้าน้อยกว่า 0 ให้ใส่ 0),
            "reasoning": "เหตุผลสั้นๆ 1 ประโยค"
        }}
        """
        
        logger.info(f"🧠 Sending market data to Gemini for {symbol}...")
        
        try:
            # 2. ยิง API ขอข้อมูลจาก Gemini
            response = self.model.generate_content(prompt)
            
            # 3. ทำความสะอาดข้อความ JSON (ตามโค้ดดั้งเดิมของคุณมาลา)
            response_text = response.text.strip()
            if response_text.startswith("```json"):
                response_text = response_text[7:-3].strip()
            elif response_text.startswith("```"):
                response_text = response_text[3:-3].strip()
                
            ai_result = json.loads(response_text)
            logger.info(f"✨ Real AI Success: {ai_result.get('order_type')} ({ai_result.get('confidence_score')}%)")
            
            # ถ้าระบบบอกให้รอ (WAIT) จะไม่สร้างใบเสนอเทรด
            if ai_result.get("order_type", "WAIT").upper() == "WAIT":
                return None

            # 4. ประกอบร่างกลับเป็น Domain Model (Layer 4)
            proposal = TradeProposal(
                symbol=symbol,
                order_type=ai_result["order_type"].upper(),
                entry_price=float(ai_result.get("entry_price", current_price)),
                stop_loss=float(ai_result.get("stop_loss", 0.0)),
                take_profit=float(ai_result.get("take_profit", 0.0)),
                lot_size=0.01, # ค่าเริ่มต้นให้ RiskService คำนวณใหม่ทีหลัง
                ai_reasoning=ai_result.get("reasoning", "No reason provided"),
                confidence_score=float(ai_result.get("confidence_score", 0.0)),
                risk_assessment="Pending"
            )
            
            return proposal
            
        except json.JSONDecodeError:
            logger.error(f"❌ AI ไม่ได้ตอบกลับเป็น JSON: {response.text}")
            return None
        except Exception as e:
            logger.error(f"❌ AI Generation Error: {e}")
            return None