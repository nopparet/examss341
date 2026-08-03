import logging
from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from agents.base_agent import BaseAgent
from api.schemas.analysis import AgentOpinion
from infrastructure.database.vector_adapter import VectorDBAdapter

logger = logging.getLogger(__name__)

# ==========================================
# 1. กำหนดพิมพ์เขียวสำหรับดักจับคำตอบของ Knowledge Agent
# ==========================================
class KnowledgeAnalysisOutput(BaseModel):
    """บังคับให้ Agent ตอบกลับมาในรูปแบบที่กำหนดเท่านั้น"""
    signal: str = Field(description="สัญญาณเทรดที่อิงจากข้อมูลในอดีต: 'BUY', 'SELL', หรือ 'WAIT'")
    confidence: int = Field(description="ระดับความมั่นใจ (0-100)")
    reason: str = Field(description="เหตุผลที่อ้างอิงจากประวัติการเทรด หรือกลยุทธ์ที่ค้นพบ (RAG)")

# ==========================================
# 2. คลาสหลักที่เชื่อมต่อกระบวนการ RAG
# ==========================================
class KnowledgeAgent(BaseAgent):
    def __init__(self, api_key: str, model_name: str = "gpt-4o-mini"):
        super().__init__(api_key, model_name)
        
        # ตั้งค่า Temperature = 0.1 เพราะเราต้องการให้ AI ตอบตามข้อมูลในอดีตเป๊ะๆ ห้ามคิดเอง
        self.llm = ChatOpenAI(
            api_key=self.api_key,
            model=self.model_name,
            temperature=0.1
        ).with_structured_output(KnowledgeAnalysisOutput)

        self.vector_db = VectorDBAdapter()

    def analyze(self, symbol: str, current_price: float, data: Dict[str, Any]) -> AgentOpinion:
        logger.info(f"[Knowledge_RAG] กำลังสืบค้นประวัติและกลยุทธ์ในฐานข้อมูลเวกเตอร์สำหรับ {symbol}...")
        
        try:
            # 👇 [อัปเดต] ใช้ Adapter ค้นหาข้อมูลแทนการเขียนข้อความตายตัว
            # AI จะตั้งคำถามสืบค้น (Query) เพื่อดึงความรู้ที่ตรงกับสถานการณ์
            search_query = f"หาบันทึกการเทรดและกฎความเสี่ยงล่าสุดของ {symbol}"
            retrieved_knowledge = self.vector_db.search_context(symbol, query=search_query)
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", """คุณคือผู้เชี่ยวชาญด้านกลยุทธ์ (Strategy Advisor) ที่ใช้ข้อมูลในอดีตเป็นหลัก
                หน้าที่ของคุณคือวิเคราะห์สภาวะตลาดปัจจุบัน โดย 'ต้องอ้างอิง' จากข้อมูลความรู้ (RAG Context) ที่แนบมาให้เท่านั้น
                หากสถานการณ์ปัจจุบันตรงกับรูปแบบที่เคยขาดทุนในอดีต หรือขัดกับเอกสารนโยบายความเสี่ยง ให้แนะนำ 'WAIT' ทันที"""),
                ("user", """คู่เทรด: {symbol}
                ราคาปัจจุบัน: {price}
                ข้อมูลบริบทตลาด: {indicators}
                
                =========================
                📚 ข้อมูลความรู้ที่สืบค้นได้ (RAG Context):
                {knowledge}
                =========================""")
            ])
            
            chain = prompt | self.llm
            result = chain.invoke({
                "symbol": symbol,
                "price": current_price,
                "indicators": data,
                "knowledge": retrieved_knowledge  # ข้อมูลที่ดึงมาจาก Vector DB จะถูกนำมาใส่ตรงนี้
            })
            
            return AgentOpinion(
                agent_name="Knowledge_RAG",
                signal=result.signal,
                confidence=result.confidence,
                reason=result.reason
            )
            
        except Exception as e:
            return self._format_error_opinion("Knowledge_RAG", str(e))