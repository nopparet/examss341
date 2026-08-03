import logging
from typing import Dict, Any
# หมายเหตุ: ในทางปฏิบัติสามารถเปลี่ยนไปใช้ langchain_huggingface หากต้องการรันโมเดล FinGPT แบบ Open-source
# แต่เพื่อความเสถียรของระบบ เราจะใช้ ChatOpenAI (หรือค่ายอื่นที่รองรับ) มาสวมบทบาทเป็น Sentiment Analyst แทน
from langchain_openai import ChatOpenAI 
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from agents.base_agent import BaseAgent
from api.schemas.analysis import AgentOpinion

logger = logging.getLogger(__name__)

# ==========================================
# 1. กำหนดพิมพ์เขียว (Schema) สำหรับดักจับคำตอบด้านอารมณ์ตลาด
# ==========================================
class SentimentAnalysisOutput(BaseModel):
    """บังคับให้ Agent ตอบกลับมาในรูปแบบที่กำหนดเท่านั้น"""
    signal: str = Field(description="สัญญาณเทรดจากอารมณ์ตลาด: ให้ตอบแค่ 'BUY', 'SELL', หรือ 'WAIT'")
    confidence: int = Field(description="ระดับความมั่นใจต่อแนวโน้มมวลชน (0-100)")
    reason: str = Field(description="เหตุผลจากการประเมินความโลภ (Greed) และความกลัว (Fear) แบบกระชับ")

# ==========================================
# 2. คลาสหลักของ Agent ที่สืบทอดมาจาก BaseAgent
# ==========================================
class FinGPTAgent(BaseAgent):
    def __init__(self, api_key: str, model_name: str = "gpt-4o-mini"):
        super().__init__(api_key, model_name)
        
        # ตั้งค่า Temperature = 0.3 ให้มีจินตนาการมากกว่า Claude เล็กน้อย 
        # เพื่อให้สามารถตีความบริบททางอารมณ์ (Contextual Emotion) จากข้อมูลหรือข่าวสารได้ดีขึ้น
        self.llm = ChatOpenAI(
            api_key=self.api_key,
            model=self.model_name,
            temperature=0.3
        ).with_structured_output(SentimentAnalysisOutput)

    def analyze(self, symbol: str, current_price: float, data: Dict[str, Any]) -> AgentOpinion:
        """
        กระบวนการประเมินอารมณ์ตลาด: รับข้อมูล -> เข้า Prompt ฝ่ายจิตวิทยา -> รัน AI -> ส่งผลลัพธ์กลับ
        """
        logger.info(f"[FinGPT_Sentiment] กำลังประเมินอารมณ์ตลาดและพฤติกรรมมวลชนสำหรับ {symbol}...")
        
        try:
            # 1. จัดเตรียมชุดคำสั่ง (Prompt Engineering) ที่เน้นเฉพาะเศรษฐศาสตร์พฤติกรรม
            prompt = ChatPromptTemplate.from_messages([
                ("system", """คุณคือผู้เชี่ยวชาญด้านเศรษฐศาสตร์พฤติกรรมและอารมณ์ตลาด (Market Sentiment Analyst)
                หน้าที่ของคุณคือประเมิน 'ความกลัว (Fear)' และ 'ความโลภ (Greed)' ของนักลงทุนจากข้อมูลที่ได้รับ
                พิจารณาแรงซื้อขายและความผันผวน เพื่อดูว่าทิศทางของมวลชนกำลังไปทางไหน
                หากอารมณ์ตลาดมีความตื่นตระหนกสูง ขัดแย้งกันรุนแรง หรือคาดเดาไม่ได้ ให้แนะนำ 'WAIT' ทันที"""),
                ("user", "ประเมินอารมณ์ตลาดของคู่เทรด {symbol} ที่ราคาปัจจุบัน {price}\nข้อมูลบริบทตลาดและทิศทางราคา: {indicators}")
            ])
            
            # 2. ประกอบร่างโซ่คำสั่ง (Chain)
            chain = prompt | self.llm
            result = chain.invoke({
                "symbol": symbol,
                "price": current_price,
                "indicators": data
            })
            
            # 3. แปลงผลลัพธ์ที่ได้ให้อยู่ในมาตรฐาน
            return AgentOpinion(
                agent_name="FinGPT_Sentiment",
                signal=result.signal,
                confidence=result.confidence,
                reason=result.reason
            )
            
        except Exception as e:
            # รับแรงกระแทกหากระบบมีปัญหา
            return self._format_error_opinion("FinGPT_Sentiment", str(e))