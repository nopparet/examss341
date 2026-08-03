import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# 1. กำหนดโฟลเดอร์สำหรับเก็บไฟล์ฐานข้อมูล
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True) # สร้างโฟลเดอร์ data/ ถ้ายังไม่มี

# 2. ตั้งค่าการเชื่อมต่อ SQLite (สร้างไฟล์ชื่อ trading_journal.db)
SQLALCHEMY_DATABASE_URL = f"sqlite:///{os.path.join(DATA_DIR, 'trading_journal.db')}"

# 3. สร้าง Engine สำหรับพูดคุยกับฐานข้อมูล
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# 4. สร้าง Session (เปรียบเสมือนตั๋วสำหรับเข้าไปเขียน/อ่านข้อมูล)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 5. สร้าง Base Class เพื่อให้ Model ของเรานำไปสืบทอด
Base = declarative_base()