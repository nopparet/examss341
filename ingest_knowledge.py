import os
import logging
from dotenv import load_dotenv

from infrastructure.database.vector_adapter import VectorDBAdapter
from domain.knowledge_types import DocumentCategory

# ตั้งค่าให้แสดงผล Log
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

def ingest_trading_journals():
    print("🚀 เริ่มกระบวนการนำเข้า Trading Journal สู่ Vector Database...")
    
    # 1. โหลดตัวแปรสภาพแวดล้อม (OPENAI_API_KEY จำเป็นมากสำหรับการทำ Embedding)
    load_dotenv(override=True)
    
    # 2. เปิดใช้งาน VectorDB Adapter
    db_adapter = VectorDBAdapter()
    
    # 3. กำหนดเป้าหมายไฟล์ที่จะอ่าน
    journal_path = "data/knowledge/trading_journals/trade_001.txt"
    
    # ตรวจสอบว่ามีไฟล์อยู่จริง
    if not os.path.exists(journal_path):
        print(f"❌ ไม่พบไฟล์: {journal_path}")
        return

    # 4. อ่านเนื้อหาจากไฟล์
    with open(journal_path, "r", encoding="utf-8") as file:
        content = file.read()
        
    # 5. สร้าง Metadata (ป้ายกำกับ)
    # ข้อมูลนี้จะช่วยให้ AI กรองและแยกแยะประเภทเอกสารได้แม่นยำขึ้น
    metadata = {
        "category": DocumentCategory.TRADING_JOURNAL.value,
        "symbol": "XAUUSD",
        "date": "2025-08-15"
    }
    
    # 6. บันทึกลงฐานข้อมูล
    db_adapter.add_documents(texts=[content], metadatas=[metadata])
    
    print("✅ กระบวนการนำเข้าข้อมูลเสร็จสมบูรณ์!")

if __name__ == "__main__":
    ingest_trading_journals()

def ingest_strategy_docs():
    print("🚀 เริ่มกระบวนการนำเข้า Strategy Documentation สู่ Vector Database...")
    
    db_adapter = VectorDBAdapter()
    
    # กำหนดเป้าหมายไฟล์ที่จะอ่าน
    strategy_path = "data/knowledge/strategy_docs/strategy_001.txt"
    
    if not os.path.exists(strategy_path):
        print(f"❌ ไม่พบไฟล์: {strategy_path}")
        return

    with open(strategy_path, "r", encoding="utf-8") as file:
        content = file.read()
        
    # สร้าง Metadata ระบุว่าเป็นเอกสารประเภทกลยุทธ์
    metadata = {
        "category": DocumentCategory.STRATEGY_DOC.value,
        "symbol": "XAUUSD",
        "strategy_type": "Trend Following"
    }
    
    # บันทึกลงฐานข้อมูล
    db_adapter.add_documents(texts=[content], metadatas=[metadata])
    
    print("✅ กระบวนการนำเข้าเอกสารกลยุทธ์เสร็จสมบูรณ์!")

if __name__ == "__main__":
    # เราสามารถคอมเมนต์ฟังก์ชันเดิมไว้ก่อน เพื่อไม่ให้นำเข้า Trading Journal ซ้ำ
    # ingest_trading_journals() 
    
    # รันเฉพาะการนำเข้ากลยุทธ์
    ingest_strategy_docs()


def ingest_research_papers():
    print("🚀 เริ่มกระบวนการนำเข้า Research Papers สู่ Vector Database...")
    
    db_adapter = VectorDBAdapter()
    
    # กำหนดเป้าหมายไฟล์ที่จะอ่าน
    research_path = "data/knowledge/research_papers/research_001.txt"
    
    if not os.path.exists(research_path):
        print(f"❌ ไม่พบไฟล์: {research_path}")
        return

    with open(research_path, "r", encoding="utf-8") as file:
        content = file.read()
        
    # สร้าง Metadata ระบุว่าเป็นเอกสารประเภทงานวิจัย
    metadata = {
        "category": DocumentCategory.RESEARCH_PAPER.value,
        "symbol": "XAUUSD",
        "topic": "Multi-Agent Architecture"
    }
    
    # บันทึกลงฐานข้อมูล
    db_adapter.add_documents(texts=[content], metadatas=[metadata])
    
    print("✅ กระบวนการนำเข้าเอกสารวิจัยเสร็จสมบูรณ์!")

if __name__ == "__main__":
    # คอมเมนต์ฟังก์ชันเดิมไว้
    # ingest_trading_journals() 
    # ingest_strategy_docs()
    
    # รันเฉพาะการนำเขร้างานวิจัย
    ingest_research_papers()

def ingest_risk_policies():
    print("🚀 เริ่มกระบวนการนำเข้า Risk Policies สู่ Vector Database...")
    
    db_adapter = VectorDBAdapter()
    
    # กำหนดเป้าหมายไฟล์ที่จะอ่าน
    risk_path = "data/knowledge/risk_policies/risk_001.txt"
    
    if not os.path.exists(risk_path):
        print(f"❌ ไม่พบไฟล์: {risk_path}")
        return

    with open(risk_path, "r", encoding="utf-8") as file:
        content = file.read()
        
    # สร้าง Metadata ระบุว่าเป็นเอกสารประเภทนโยบายความเสี่ยง
    metadata = {
        "category": DocumentCategory.RISK_POLICY.value,
        "policy_level": "Global",
        "priority": "Highest"
    }
    
    # บันทึกลงฐานข้อมูล
    db_adapter.add_documents(texts=[content], metadatas=[metadata])
    
    print("✅ กระบวนการนำเข้านโยบายความเสี่ยงเสร็จสมบูรณ์!")

if __name__ == "__main__":
    # คอมเมนต์ฟังก์ชันเดิมไว้เพื่อไม่ให้นำเข้าซ้ำ
    # ingest_trading_journals() 
    # ingest_strategy_docs()
    # ingest_research_papers()
    
    # รันเฉพาะการนำเข้านโยบายความเสี่ยง
    ingest_risk_policies()

def ingest_backtest_results():
    print("🚀 เริ่มกระบวนการนำเข้า Backtest Results สู่ Vector Database...")
    
    db_adapter = VectorDBAdapter()
    
    # กำหนดเป้าหมายไฟล์ที่จะอ่าน
    backtest_path = "data/knowledge/backtest_results/backtest_001.txt"
    
    if not os.path.exists(backtest_path):
        print(f"❌ ไม่พบไฟล์: {backtest_path}")
        return

    with open(backtest_path, "r", encoding="utf-8") as file:
        content = file.read()
        
    # สร้าง Metadata ระบุว่าเป็นเอกสารประเภทผลทดสอบย้อนหลัง
    metadata = {
        "category": DocumentCategory.BACKTEST_RESULT.value,
        "symbol": "XAUUSD",
        "timeframe": "H1"
    }
    
    # บันทึกลงฐานข้อมูล
    db_adapter.add_documents(texts=[content], metadatas=[metadata])
    
    print("✅ กระบวนการนำเข้าผลทดสอบย้อนหลังเสร็จสมบูรณ์!")

if __name__ == "__main__":
    # คอมเมนต์ฟังก์ชันเดิมทั้งหมดเพื่อไม่ให้รันซ้ำ
    # ingest_trading_journals() 
    # ingest_strategy_docs()
    # ingest_research_papers()
    # ingest_risk_policies()
    
    # รันเฉพาะการนำเข้า Backtest Results
    ingest_backtest_results()