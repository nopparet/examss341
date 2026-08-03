import sqlite3
import logging
from typing import Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class TradeRepository:
    """
    ระบบจัดการฐานข้อมูล (Layer 8: Infrastructure)
    ทำหน้าที่บันทึกประวัติการเทรด (Trading Journal) ลงในฐานข้อมูล SQLite
    """
    def __init__(self, db_path: str = "trading_journal.db"):
        self.db_path = db_path
        self._create_table_if_not_exists()

    def _create_table_if_not_exists(self):
        """สร้างตารางสำหรับเก็บข้อมูล หากยังไม่มีตารางนี้ในระบบ"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS trade_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        ticket_id INTEGER,
                        symbol TEXT NOT NULL,
                        order_type TEXT NOT NULL,
                        lot_size REAL NOT NULL,
                        entry_price REAL,
                        confidence_score INTEGER,
                        ai_reason TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                conn.commit()
                logger.info("✅ Database table 'trade_history' is ready.")
        except Exception as e:
            logger.error(f"❌ Failed to initialize database: {e}")

    def save_trade(self, ticket_id: int, proposal: Any, entry_price: float) -> bool:
        """
        บันทึกข้อมูลการเทรดที่สำเร็จแล้วลงฐานข้อมูล
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO trade_history 
                    (ticket_id, symbol, order_type, lot_size, entry_price, confidence_score, ai_reason) 
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    ticket_id,
                    proposal.symbol,
                    proposal.order_type,
                    proposal.lot_size,
                    entry_price,
                    getattr(proposal, 'confidence_score', 0),
                    getattr(proposal, 'ai_reasoning', '')
                ))
                conn.commit()
                logger.info(f"💾 บันทึกประวัติการเทรด Ticket {ticket_id} ลงฐานข้อมูลเรียบร้อยแล้ว!")
                return True
        except Exception as e:
            logger.error(f"❌ ไม่สามารถบันทึกประวัติการเทรดได้: {e}")
            return False

    def get_recent_trades(self, limit: int = 10) -> list:
        """
        ดึงประวัติการเทรดล่าสุด เพื่อนำไปแสดงผลบน Dashboard
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row  # ให้คืนค่าเป็นแบบ Dictionary-like
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM trade_history ORDER BY created_at DESC LIMIT ?", (limit,))
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"❌ ไม่สามารถดึงข้อมูลประวัติการเทรดได้: {e}")
            return []