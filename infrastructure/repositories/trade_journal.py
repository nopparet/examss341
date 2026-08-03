# infrastructure/repositories/trade_journal.py
from sqlalchemy.orm import Session
from typing import List, Optional
from infrastructure.repositories.base import BaseRepository
from infrastructure.database.models import TradeRecordModel

class TradeJournalRepository(BaseRepository[TradeRecordModel]):
    """
    คลาสจัดการฐานข้อมูลสำหรับประวัติการเทรด (Layer 8)
    """
    
    def __init__(self, db_session: Session):
        self.db = db_session

    def add(self, entity: TradeRecordModel) -> TradeRecordModel:
        """บันทึกออเดอร์ใหม่ลงฐานข้อมูล"""
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity

    def get_active_trades(self) -> List[TradeRecordModel]:
        """ค้นหาออเดอร์ที่กำลังวิ่งอยู่ (ยังไม่ถูกปิด)"""
        return self.db.query(TradeRecordModel).filter(TradeRecordModel.is_closed == False).all()
        
    def get_trades_by_symbol(self, symbol: str) -> List[TradeRecordModel]:
        """ดึงประวัติการเทรดแยกตามคู่เงิน"""
        return self.db.query(TradeRecordModel).filter(TradeRecordModel.symbol == symbol).all()

    def get_by_id(self, id: int) -> Optional[TradeRecordModel]:
        """ค้นหาประวัติการเทรดด้วย ID"""
        return self.db.query(TradeRecordModel).filter(TradeRecordModel.id == id).first()
        
    def get_by_ticket(self, ticket: int) -> Optional[TradeRecordModel]:
        """ค้นหาประวัติการเทรดด้วยหมายเลข Ticket จาก MT5"""
        return self.db.query(TradeRecordModel).filter(TradeRecordModel.ticket == ticket).first()

    def get_all(self) -> List[TradeRecordModel]:
        """ดึงประวัติการเทรดทั้งหมด"""
        return self.db.query(TradeRecordModel).all()

    def update(self, entity: TradeRecordModel) -> TradeRecordModel:
        """อัปเดตข้อมูล (เช่น เมื่อออเดอร์ถูกปิดและต้องการอัปเดตกำไร)"""
        self.db.commit()
        self.db.refresh(entity)
        return entity

    def delete(self, id: int) -> bool:
        """ลบข้อมูล (มักไม่ค่อยใช้ในระบบเทรด เพราะเราต้องการเก็บประวัติไว้เสมอ)"""
        record = self.get_by_id(id)
        if record:
            self.db.delete(record)
            self.db.commit()
            return True
        return False