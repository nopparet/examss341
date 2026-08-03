import logging
from infrastructure.database.vector_adapter import VectorDBAdapter

logging.basicConfig(level=logging.INFO, format="%(message)s")

def test_retrieval_quality():
    print("🚀 เริ่มทดสอบคุณภาพผลลัพธ์ (Relevance Score) จาก Vector Database...\n")
    
    # 1. เชื่อมต่อฐานข้อมูล
    db_adapter = VectorDBAdapter()
    
    # 2. คำถามที่ต้องการทดสอบ (ลองใช้คำถามที่คลุมเครือหรือผสมผสานหลายบริบท)
    query = "มีกฎการตั้ง Stop Loss สำหรับทองคำอย่างไร และหากเจอสภาวะตลาดไซด์เวย์ควรทำอย่างไร?"
    print(f"🔍 คำถามทดสอบ: '{query}'\n")
    
    # 3. เข้าถึงฟังก์ชันการค้นหาแบบดิบๆ (Raw Search) เพื่อดึงค่า Score ออกมา
    # กำหนด k=4 เพื่อดึงเอกสารที่คล้ายที่สุด 4 อันดับแรก
    results = db_adapter.db.similarity_search_with_score(query, k=4)
    
    # 4. แสดงผลลัพธ์และคะแนน
    print("📊 ผลการประเมินคุณภาพ (ยิ่งคะแนนน้อย = ยิ่งตรงกับคำถามมาก):")
    print("=" * 70)
    
    for i, (doc, score) in enumerate(results, 1):
        category = doc.metadata.get("category", "ไม่ระบุหมวดหมู่")
        
        # ตัดข้อความมาโชว์แค่ 100 ตัวอักษรแรกเพื่อความกระชับ
        preview_text = doc.page_content[:100].replace("\n", " ") 
        
        print(f"อันดับที่ {i} | หมวดหมู่: [{category}]")
        print(f"-> ระยะห่าง (L2 Distance): {score:.4f}")
        print(f"-> เนื้อหาบางส่วน: {preview_text}...")
        print("-" * 70)

if __name__ == "__main__":
    test_retrieval_quality()