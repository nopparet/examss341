import logging
from infrastructure.database.vector_adapter import VectorDBAdapter

# ตั้งค่าให้แสดงผล Log สีสันอ่านง่าย
logging.basicConfig(level=logging.INFO, format="%(message)s")

def run_search_test():
    print("🚀 เริ่มทดสอบระบบสืบค้นฐานข้อมูลความรู้ (RAG Search)...\n")
    
    # 1. เชื่อมต่อฐานข้อมูล ChromaDB ที่เราทำไว้
    db_adapter = VectorDBAdapter()
    symbol = "XAUUSD"
    
    # 2. จำลองคำถามที่ AI อาจจะสงสัยเมื่อต้องตัดสินใจเทรด
    test_queries = [
        "มีกฎอะไรเกี่ยวกับการเทรดช่วงข่าว NFP ไหม?",
        "การตั้ง Stop Loss สำหรับทองคำควรทำอย่างไร?",
        "ถ้าตลาดเป็น Sideways หรือออกข้าง ควรระวังอะไรบ้าง?"
    ]
    
    # 3. วนลูปค้นหาคำตอบทีละข้อ
    for i, query in enumerate(test_queries, 1):
        print("="*60)
        print(f"❓ คำถามที่ {i}: '{query}'")
        print("="*60)
        
        # สั่งค้นหาเอกสารที่ตรงกับความหมายของคำถามที่สุดมา 2 รายการ (limit=2)
        retrieved_context = db_adapter.search_context(symbol=symbol, query=query, limit=2)
        
        print("📚 ข้อมูลที่ระบบ RAG ดึงมาได้ (Context):\n")
        print(retrieved_context)
        print("\n")

if __name__ == "__main__":
    run_search_test()