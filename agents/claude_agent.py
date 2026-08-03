import logging
from typing import Dict, Any
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from agents.base_agent import BaseAgent
from api.schemas.analysis import AgentOpinion

logger = logging.getLogger(__name__)

# ==========================================
# 1. กำหนดพิมพ์เขียว (Schema) สำหรับดักจับคำตอบจาก Claude
# ==========================================
class ClaudeReviewOutput(BaseModel):
    """บังคับให้ Claude ตอบกลับมาในรูปแบบที่กำหนดเท่านั้น"""
    signal: str = Field(description="สัญญาณที่ผ่านการกรอง: ให้ตอบแค่ 'BUY', 'SELL', หรือ 'WAIT'")
    confidence: int = Field(description="ระดับความมั่นใจหลังประเมินความเสี่ยง (0-100)")
    reason: str = Field(description="เหตุผลด้านการจัดการความเสี่ยง (Risk Management)")

# ==========================================
# 2. คลาสหลักของ Agent ที่สืบทอดมาจาก BaseAgent
# ==========================================
class ClaudeAgent(BaseAgent):
    def __init__(self, api_key: str, model_name: str = "claude-3-haiku-20240307"):
        # ส่งค่าขึ้นไปให้คลาสแม่ (BaseAgent) จัดการ
        super().__init__(api_key, model_name)
        
        # ตั้งค่าโมเดลของ Anthropic (Claude)
        # temperature=0.1 กดให้ต่ำลงกว่า GPT เพื่อเน้นความรัดกุมและความปลอดภัยสูงสุด
        self.llm = ChatAnthropic(
            api_key=self.api_key,
            model_name=self.model_name,
            temperature=0.1 
        ).with_structured_output(ClaudeReviewOutput)

    def analyze(self, symbol: str, current_price: float, data: Dict[str, Any]) -> AgentOpinion:
        """
        กระบวนการประเมินความเสี่ยง: รับข้อมูล -> เข้า Prompt ฝ่ายตรวจสอบ -> รัน AI -> ส่งผลลัพธ์กลับ
        """
        logger.info(f"[Claude_Risk] กำลังตรวจสอบความเสี่ยงสำหรับ {symbol}...")
        
        try:
            # 1. จัดเตรียมชุดคำสั่ง (Prompt Engineering) ที่เน้นเฉพาะการจัดการความเสี่ยง
            prompt = ChatPromptTemplate.from_messages([
                ("system", """คุณคือผู้จัดการความเสี่ยง (Risk Manager) ประจำกองทุนที่เข้มงวดมาก 
                หน้าที่ของคุณคือตรวจสอบสภาพตลาด และมองหา 'ความเสี่ยงที่ซ่อนอยู่' (เช่น ความผันผวนผิดปกติ)
                หากคุณประเมินว่าตลาดมีความผันผวนสูงเกินไป ข้อมูลขัดแย้งกัน หรือมีสัญญาณอันตราย ให้ตอบ 'WAIT' ทันที
                คุณต้องปกป้องเงินทุนเป็นอันดับแรก ไม่ใช่การไล่ตามผลกำไร"""),
                ("user", "ประเมินความเสี่ยงคู่เทรด {symbol} ที่ราคาปัจจุบัน {price}\nข้อมูลอินดิเคเตอร์: {indicators}")
            ])
            
            # 2. ประกอบร่างโซ่คำสั่ง (Chain) และสั่งให้ AI ทำงาน
            chain = prompt | self.llm
            result = chain.invoke({
                "symbol": symbol,
                "price": current_price,
                "indicators": data
            })
            
            # 3. แปลงผลลัพธ์ที่ได้ ให้อยู่ในมาตรฐาน AgentOpinion ของส่วนกลาง
            return AgentOpinion(
                agent_name="Claude_Risk",
                signal=result.signal,
                confidence=result.confidence,
                reason=result.reason
            )
            
        except Exception as e:
            # หาก API ล่ม หรือเกิดปัญหา ให้ตีสถานะเป็น WAIT ทันทีเพื่อความปลอดภัย
            return self._format_error_opinion("Claude_Risk", str(e))