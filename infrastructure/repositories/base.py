# infrastructure/repositories/base.py
from abc import ABC, abstractmethod
from typing import Generic, TypeVar, List, Optional, Any

# กำหนด Type Variable (T) เป็นตัวแทนของ Domain Model ใดๆ (Layer 4)
T = TypeVar('T')

class BaseRepository(ABC, Generic[T]):
    """
    Abstract Base Class สำหรับ Database Repositories ทั้งหมด
    ทำหน้าที่กำหนดมาตรฐานฟังก์ชันที่ทุก Repository ต้องมี
    """

    @abstractmethod
    def add(self, entity: T) -> T:
        """บันทึกข้อมูลใหม่ลงฐานข้อมูล (Create)"""
        pass

    @abstractmethod
    def get_by_id(self, id: Any) -> Optional[T]:
        """ดึงข้อมูล 1 รายการโดยใช้ ID (Read)"""
        pass

    @abstractmethod
    def get_all(self) -> List[T]:
        """ดึงข้อมูลทั้งหมด (Read All)"""
        pass

    @abstractmethod
    def update(self, entity: T) -> T:
        """อัปเดตข้อมูลที่มีอยู่แล้ว (Update)"""
        pass

    @abstractmethod
    def delete(self, id: Any) -> bool:
        """ลบข้อมูลโดยใช้ ID (Delete)"""
        pass