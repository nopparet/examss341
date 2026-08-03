import os
from dotenv import load_dotenv
import logging

# ตั้งค่า Logging ให้แสดงผลออกทางหน้าจอ
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

# 1. โหลดตัวแปรสภาพแวดล้อม
load_dotenv(override=True)


# 1. ดึง API Key (ถ้าใน .env เป็นค่าว่าง จะใช้ 'sk-mock-key' แทน เพื่อหลอกให้ไลบรารียอมรับรูปแบบ)
openai_key = os.getenv("OPENAI_API_KEY") or "sk-mock-key"
anthropic_key = os.getenv("ANTHROPIC_API_KEY") or "sk-mock-key"
fingpt_key = os.getenv("FINGPT_API_KEY") or "sk-mock-key"

# 2. นำเข้า Agents และ Supervisor
from agents.gpt_agent import GPTAgent
from agents.claude_agent import ClaudeAgent
from agents.fingpt_agent import FinGPTAgent
from agents.knowledge_agent import KnowledgeAgent
from agents.supervisor import LangGraphSupervisor

def run_test():
    print("==================================================")
    print("🚀 เริ่มการทดสอบระบบ AI Decision Engine (Layer 5B)")
    print("==================================================\n")

    # 3. สร้างตัวแทน (Agents)
    gpt = GPTAgent(api_key=openai_key)
    claude = ClaudeAgent(api_key=anthropic_key)
    fingpt = FinGPTAgent(api_key=fingpt_key)
    knowledge = KnowledgeAgent(api_key=openai_key)

    # 4. สร้างประธานที่ประชุม (Supervisor)
    supervisor = LangGraphSupervisor(gpt, claude, fingpt, knowledge)

    # 5. ข้อมูลจำลอง (Mock Data) สำหรับทดสอบ
    test_symbol = "XAUUSD"
    test_price = 2350.50
    test_indicators = {
        "RSI": 68.5,             # ค่อนข้างสูง (ใกล้ Overbought)
        "MACD": "Bullish",       # เทรนด์ขาขึ้น
        "Volatility": "High",    # ความผันผวนสูง
        "News_Impact": "Mixed"   # ข่าวเศรษฐกิจยังไม่ชัดเจน
    }

    print(f"📊 ส่งข้อมูล {test_symbol} ราคา {test_price} เข้าสู่ที่ประชุม...")
    
    # 6. สั่งรัน LangGraph
    result_state = supervisor.analyze_market_with_agents(
        symbol=test_symbol,
        current_price=test_price,
        indicators=test_indicators
    )

    # 7. แสดงผลลัพธ์มติที่ประชุม
    print("\n==================================================")
    print("⚖️ สรุปมติที่ประชุม (Consensus Results)")
    print("==================================================")
    
    # แสดงความเห็นรายบุคคล
    for op in result_state.get("opinions", []):
        print(f"[{op.agent_name}] โหวต: {op.signal} | ความมั่นใจ: {op.confidence}%")
        print(f"   เหตุผล: {op.reason}\n")
        
    print("--------------------------------------------------")
    print(f"🎯 มติเอกฉันท์ (Final Signal) : {result_state['final_signal']}")
    print(f"⭐ ความมั่นใจรวม (Confidence): {result_state['final_confidence']}%")
    print(f"📝 เหตุผลสรุป (Reason)      : {result_state['final_reason']}")
    print("==================================================")

if __name__ == "__main__":
    run_test()