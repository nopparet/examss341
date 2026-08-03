from langgraph.graph import StateGraph, END
import logging
from typing import Dict, Any

from agents.state import AgentState

logger = logging.getLogger(__name__)

class LangGraphSupervisor:
    """
    ประธานที่ประชุม (Supervisor) ทำหน้าที่เรียก Agent ทุกตัวมาวิเคราะห์
    และรวบรวมคะแนนโหวตเพื่อหาข้อสรุป (Consensus)
    """
    # 1. รับ Agent ทั้ง 4 ตัวเข้ามาในระบบ
    def __init__(self, gpt, claude, fingpt, knowledge):
        self.gpt = gpt
        self.claude = claude
        self.fingpt = fingpt
        self.knowledge = knowledge
        
        self.workflow = self._build_workflow()

    def _build_workflow(self):
        builder = StateGraph(AgentState)

        # เพิ่ม Nodes ของ Agent ทั้ง 4 ตัว และ Node สรุปมติ
        builder.add_node("technical_analyst", self._node_technical)
        builder.add_node("risk_reviewer", self._node_risk)
        builder.add_node("sentiment_analyst", self._node_sentiment)
        builder.add_node("knowledge_rag", self._node_knowledge)
        builder.add_node("consensus_builder", self._node_consensus)

        # กำหนดเส้นทางการประชุม (ทำงานตามลำดับ)
        builder.set_entry_point("technical_analyst")
        builder.add_edge("technical_analyst", "risk_reviewer")
        builder.add_edge("risk_reviewer", "sentiment_analyst")
        builder.add_edge("sentiment_analyst", "knowledge_rag")
        builder.add_edge("knowledge_rag", "consensus_builder")
        builder.add_edge("consensus_builder", END)

        return builder.compile()

    # ==========================================
    # ฟังก์ชันสั่งการ Agent แต่ละตัว (Nodes)
    # ==========================================
    def _node_technical(self, state: AgentState):
        opinion = self.gpt.analyze(state["symbol"], state["current_price"], state["indicators"])
        return {"opinions": [opinion]} 
        
    def _node_risk(self, state: AgentState):
        opinion = self.claude.analyze(state["symbol"], state["current_price"], state["indicators"])
        return {"opinions": [opinion]}
        
    def _node_sentiment(self, state: AgentState):
        opinion = self.fingpt.analyze(state["symbol"], state["current_price"], state["indicators"])
        return {"opinions": [opinion]}
        
    def _node_knowledge(self, state: AgentState):
        opinion = self.knowledge.analyze(state["symbol"], state["current_price"], state["indicators"])
        return {"opinions": [opinion]}

    # ==========================================
    # ⚖️ หัวใจสำคัญ: กระบวนการลงมติ (Consensus)
    # ==========================================
    def _node_consensus(self, state: AgentState):
        opinions = state.get("opinions", [])
        logger.info(f"⚖️ กำลังรวบรวมมติจาก AI ทั้ง {len(opinions)} ตัว...")
        
        buy_votes = 0
        sell_votes = 0
        wait_votes = 0
        total_confidence = 0
        risk_veto = False
        
        # 1. นับคะแนนโหวตและตรวจสอบสิทธิ์ Veto
        for op in opinions:
            total_confidence += op.confidence
            
            if op.signal == "BUY":
                buy_votes += 1
            elif op.signal == "SELL":
                sell_votes += 1
            else:
                wait_votes += 1
                
            # สิทธิ์ยับยั้ง: ถ้า Risk Manager สั่ง WAIT ให้ถือเป็นคำขาด
            if op.agent_name == "Claude_Risk" and op.signal == "WAIT":
                risk_veto = True
                
        # 2. หาค่าเฉลี่ยความมั่นใจของที่ประชุม
        avg_confidence = total_confidence / len(opinions) if opinions else 0
        
        # 3. ตัดสินผลลัพธ์สุดท้าย
        if risk_veto:
            final_signal = "WAIT"
            final_reason = "ถูกปัดตก (Veto) โดย Claude (Risk Manager) เพื่อป้องกันความเสี่ยงของพอร์ต"
        elif buy_votes > sell_votes and buy_votes > wait_votes:
            final_signal = "BUY"
            final_reason = f"มติเอกฉันท์ให้ BUY ({buy_votes} เสียง) สนับสนุนโดยข้อมูลจากระบบ"
        elif sell_votes > buy_votes and sell_votes > wait_votes:
            final_signal = "SELL"
            final_reason = f"มติเอกฉันท์ให้ SELL ({sell_votes} เสียง) สนับสนุนโดยข้อมูลจากระบบ"
        else:
            final_signal = "WAIT"
            final_reason = "เสียงในที่ประชุมแตก หรือส่วนใหญ่โหวต WAIT จึงให้รอดูสถานการณ์ไปก่อน"
            
        return {
            "final_signal": final_signal,
            "final_confidence": int(avg_confidence),
            "final_reason": final_reason
        }

    # ==========================================
    # ฟังก์ชันหลักให้ API เรียกใช้
    # ==========================================
    def analyze_market_with_agents(self, symbol: str, current_price: float, indicators: dict) -> Dict[str, Any]:
        initial_state = {
            "symbol": symbol,
            "current_price": current_price,
            "indicators": indicators,
            "opinions": [],
            "final_signal": "",
            "final_confidence": 0,
            "final_reason": ""
        }
        
        final_state = self.workflow.invoke(initial_state)
        return final_state