# infrastructure/database/connection.py
import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import logging

logger = logging.getLogger(__name__)

# ดึงค่า URL เชื่อมต่อจาก Environment Variables 
# หากไม่มีการตั้งค่าไว้ จะใช้ SQLite เป็นค่าเริ่มต้น (บันทึกลงไฟล์ trading_system.sqlite)
SQLALCHEMY_DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "sqlite:///./trading_system.sqlite"
)

# สร้าง Engine สำหรับเชื่อมต่อ
# หมายเหตุ: check_same_thread=False จำเป็นสำหรับ SQLite เมื่อใช้ร่วมกับ FastAPI
connect_args = {"check_same_thread": False} if SQLALCHEMY_DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args=connect_args
)

# สร้าง SessionLocal สำหรับเปิด-ปิดการคุยกับฐานข้อมูล
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# สร้าง Base Class เพื่อให้คลาสฐานข้อมูลอื่นๆ (ตาราง) นำไปสืบทอด
Base = declarative_base()

def get_db():
    """
    ฟังก์ชันสำหรับจ่าย Session ของฐานข้อมูล 
    จะถูกนำไปใช้ใน Dependency Injection ของ FastAPI (Layer 2)
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()