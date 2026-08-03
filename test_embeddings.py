import logging
from langchain_huggingface import HuggingFaceEmbeddings

logging.basicConfig(level=logging.INFO, format="%(message)s")

def see_embedding_in_action():
    print("🚀 เริ่มทดสอบการแปลงข้อความเป็น Document Embeddings (Vector)...\n")
    
    # 1. โหลดโมเดลตัวเดิมที่เราใช้ทำฐานข้อมูล (โหลดแบบ Local ในเครื่อง)
    model_name = "sentence-transformers/all-MiniLM-L6-v2"
    print(f"📦 กำลังโหลดโมเดล: {model_name}")
    embedding_model = HuggingFaceEmbeddings(model_name=model_name)
    
    # 2. ข้อความที่เราต้องการให้ AI ประมวลผล
    text_to_embed = "ตลาดทองคำผันผวนสูงมากในช่วงข่าวประกาศอัตราเงินเฟ้อ (CPI)"
    print(f"\n📝 ข้อความต้นฉบับ: '{text_to_embed}'")
    
    # 3. ทำการแปลงข้อความเป็น Vector (Embeddings)
    vector_embedding = embedding_model.embed_query(text_to_embed)
    
    # 4. แสดงผลลัพธ์
    print("\n🧠 ผลลัพธ์หลังจากการแปลงเป็น Document Embeddings:")
    print(f"- จำนวนมิติ (Dimensions): {len(vector_embedding)} มิติ")
    print("- ตัวอย่างชุดตัวเลข 5 ลำดับแรก (จากทั้งหมด):")
    for i, val in enumerate(vector_embedding[:5]):
        print(f"   [{i}]: {val}")
    
    print("\n💡 ชุดตัวเลขเหล่านี้คือ 'ภาษาคณิตศาสตร์' ที่ AI ใช้ในการเปรียบเทียบหาความเหมือนในระบบ RAG ครับ!")

if __name__ == "__main__":
    see_embedding_in_action()