import logging
from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from agents.base_agent import BaseAgent
from api.schemas.analysis import AgentOpinion

logger = logging.getLogger(__name__)

# ==========================================
# 1. กำหนดพิมพ์เขียว (Schema) สำหรับดักจับคำตอบจาก AI
# ==========================================
class GPTAnalysisOutput(BaseModel):
    """บังคับให้ OpenAI ต้องตอบกลับมาในรูปแบบฟิลด์ 3 ตัวนี้เท่านั้น"""
    signal: str = Field(description="สัญญาณการเทรด: ให้ตอบแค่ 'BUY', 'SELL', หรือ 'WAIT'")
    confidence: int = Field(description="ระดับความมั่นใจเป็นตัวเลข 0 ถึง 100")
    reason: str = Field(description="เหตุผลเชิงลึกทางเทคนิคอลแบบสั้นกระชับ")

# ==========================================
# 2. คลาสหลักของ Agent ที่สืบทอดมาจาก BaseAgent
# ==========================================
class GPTAgent(BaseAgent):
    def __init__(self, api_key: str, model_name: str = "gpt-4o-mini"):
        # ส่งค่าขึ้นไปให้คลาสแม่ (BaseAgent) จัดการ
        super().__init__(api_key, model_name)
        
        # ตั้งค่าโมเดลของ OpenAI 
        # temperature=0.2 ช่วยให้ AI เน้นการใช้เหตุผลเชิงตรรกะ มากกว่าการจินตนาการ
        self.llm = ChatOpenAI(
            api_key=self.api_key, 
            model=self.model_name,
            temperature=0.2 
        ).with_structured_output(GPTAnalysisOutput)

    def analyze(self, symbol: str, current_price: float, data: Dict[str, Any]) -> AgentOpinion:
        """
        กระบวนการวิเคราะห์: รับข้อมูล -> เข้า Prompt -> รัน AI -> ส่งผลลัพธ์กลับ
        """
        logger.info(f"[GPT_Technical] กำลังวิเคราะห์แนวโน้มสำหรับ {symbol}...")
        
        try:
            # 1. จัดเตรียมชุดคำสั่ง (Prompt Engineering)
            prompt = ChatPromptTemplate.from_messages([
                ("system", """คุณคือนักวิเคราะห์กราฟเทคนิคอล (Technical Analyst) ระดับโลก 
                หน้าที่ของคุณคือประเมินค่าอินดิเคเตอร์และราคาปัจจุบัน เพื่อตัดสินใจว่าควรเข้าเทรดหรือไม่
                ให้วิเคราะห์ตามหลักการคณิตศาสตร์อย่างเคร่งครัด หลีกเลี่ยงการใช้อารมณ์"""),
                ("user", "วิเคราะห์คู่เทรด {symbol} ที่ราคาปัจจุบัน {price}\nข้อมูลอินดิเคเตอร์: {indicators}")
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
                agent_name="GPT_Technical",
                signal=result.signal,
                confidence=result.confidence,
                reason=result.reason
            )
            
        except Exception as e:
            # หากเกิดข้อผิดพลาด (เช่น API ล่ม) ให้เรียกใช้ฟังก์ชันรับแรงกระแทกจาก BaseAgent
            return self._format_error_opinion("GPT_Technical", str(e))