# infrastructure/mt5/adapter.py
import os
import MetaTrader5 as mt5
import logging
from typing import Optional
from dotenv import load_dotenv

# โหลดตัวแปรจากไฟล์ .env
load_dotenv()

# ตั้งค่า Logging เบื้องต้นสำหรับแจ้งเตือนสถานะ
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from domain.account import AccountSnapshot

class MT5Adapter:
    """
    หัวแปลง (Adapter) สำหรับเชื่อมต่อกับ MetaTrader 5 Terminal ใน Layer 8
    ทำหน้าที่เป็นตัวกลางเพียงตัวเดียวที่เรียกใช้ไลบรารี MetaTrader5 โดยตรง
    """
    
    def __init__(self, magic_number: int = 1001):
        # Magic Number คือรหัสประจำตัวบอท เพื่อแยกว่าออเดอร์นี้เปิดโดย AI หรือคน
        self.magic_number = magic_number
        self.is_connected = False

    def connect(self) -> bool:
        """
        เริ่มต้นการเชื่อมต่อกับ MT5 Terminal พร้อมระบุรหัสผ่านเข้าสู่ระบบ
        """
        logger.info("Attempting to connect to MetaTrader 5...")
        
        # 1. ดึงข้อมูลล็อกอินจากไฟล์ .env
        mt5_login = os.getenv("MT5_LOGIN")
        mt5_password = os.getenv("MT5_PASSWORD")
        mt5_server = os.getenv("MT5_SERVER")

        # 2. ตรวจสอบว่ามีข้อมูลครบไหม ถ้ามีให้ล็อกอินด้วยรหัสผ่าน
        if mt5_login and mt5_password and mt5_server:
            logger.info(f"Connecting to account: {mt5_login} on server: {mt5_server}")
            authorized = mt5.initialize(
                login=int(mt5_login),      # Login ต้องแปลงเป็นตัวเลข (Integer)
                password=mt5_password,     # Password เป็นข้อความ (String)
                server=mt5_server          # Server เป็นข้อความ (String)
            )
        else:
            # ถ้าหาไฟล์ .env ไม่เจอ หรือตั้งค่าไม่ครบ ให้ลองเชื่อมต่อแบบไม่ระบุรหัสผ่าน
            logger.warning("Credentials missing in .env! Trying default connection...")
            authorized = mt5.initialize()

        # 3. เช็คผลลัพธ์การเชื่อมต่อ
        if not authorized:
            logger.error(f"MT5 initialization failed. Error code: {mt5.last_error()}")
            self.is_connected = False
            return False
            
        self.is_connected = True
        logger.info("Successfully connected to MetaTrader 5 Terminal!")
        return True

    def disconnect(self):
        """
        ปิดการเชื่อมต่ออย่างปลอดภัยเมื่อเลิกใช้งาน
        """
        if self.is_connected:
            mt5.shutdown()
            self.is_connected = False
            logger.info("Disconnected from MetaTrader 5.")

    def get_account_snapshot(self) -> Optional[AccountSnapshot]:
        """
        ดึงข้อมูลสถานะบัญชีปัจจุบันจาก MT5 
        และแปลงให้อยู่ในรูปแบบ Domain Model (AccountSnapshot)
        """
        if not self.is_connected:
            logger.error("Cannot fetch account info: MT5 is not connected.")
            return None

        # คำสั่งดึงข้อมูลบัญชีจากไลบรารี MetaTrader5
        account_info = mt5.account_info()
        
        if account_info is None:
            logger.error(f"Failed to get account info. Error: {mt5.last_error()}")
            return None

        # แปลงข้อมูลดิบ (Raw Data) ให้กลายเป็น Domain Model ตาม Clean Architecture
        try:
            snapshot = AccountSnapshot(
                balance=account_info.balance,
                equity=account_info.equity,
                margin=account_info.margin,
                free_margin=account_info.margin_free,
                margin_level=account_info.margin_level
            )
            return snapshot
        except Exception as e:
            logger.error(f"Error mapping account info to AccountSnapshot: {e}")
            return None

    def fetch_candles(self, symbol: str, timeframe: str, count: int = 100) -> list:
        """
        ดึงข้อมูลแท่งเทียนย้อนหลัง (OHLC) จาก MT5
        """
        if not self.is_connected:
            logger.error("Cannot fetch candles: MT5 is not connected.")
            return []
            
        # แปลงชื่อ Timeframe เป็นค่าคงที่ของ MT5
        tf_map = {
            "M1": mt5.TIMEFRAME_M1,
            "M5": mt5.TIMEFRAME_M5,
            "M15": mt5.TIMEFRAME_M15,
            "H1": mt5.TIMEFRAME_H1,
            "H4": mt5.TIMEFRAME_H4,
            "D1": mt5.TIMEFRAME_D1,
        }
        mt5_tf = tf_map.get(timeframe.upper(), mt5.TIMEFRAME_H1)
        
        # ดึงข้อมูลจาก MT5 (ได้กลับมาเป็น numpy array)
        rates = mt5.copy_rates_from_pos(symbol, mt5_tf, 0, count)
        
        if rates is None or len(rates) == 0:
            logger.error(f"Failed to fetch rates for {symbol}. Error: {mt5.last_error()}")
            return []
            
        # แปลงข้อมูลดิบให้อยู่ในรูป List of Dictionaries เพื่อให้ Service นำไปใช้ง่ายๆ
        formatted_rates = []
        for rate in rates:
            formatted_rates.append({
                "time": int(rate[0]),
                "open": float(rate[1]),
                "high": float(rate[2]),
                "low": float(rate[3]),
                "close": float(rate[4]),
                "tick_volume": int(rate[5])
            })
            
        return formatted_rates

    def execute_order(self, symbol: str, action: str, volume: float, price: float = None, sl: float = None, tp: float = None) -> dict:
        """
        ส่งคำสั่งซื้อขายไปยัง MT5
        """
        logger.info(f"Executing {action} order for {symbol} (Volume: {volume}, Price: {price}, SL: {sl}, TP: {tp})")
        
        if not self.is_connected:
            return {"success": False, "message": "MT5 is not connected"}
            
        # 1. แปลงคำสั่งให้อยู่ในรูปแบบที่ MT5 เข้าใจ
        action = action.upper()
        order_type = mt5.ORDER_TYPE_BUY if action == "BUY" else mt5.ORDER_TYPE_SELL
        
        # 2. ดึงราคาปัจจุบัน (Ask สำหรับ Buy, Bid สำหรับ Sell)
        tick = mt5.symbol_info_tick(symbol)
        if tick is None:
            return {"success": False, "message": f"Symbol {symbol} not found or market closed"}
            
        price = tick.ask if order_type == mt5.ORDER_TYPE_BUY else tick.bid
        
        # 3. สร้างใบสั่งซื้อ (Request Dictionary) ตามมาตรฐาน MQL5
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": float(volume),
            "type": order_type,
            "price": price,
            "deviation": 20,              # ยอมรับราคาคลาดเคลื่อนได้ 20 points
            "magic": self.magic_number,   # รหัสประจำตัวบอทของเรา
            "comment": "AI API Order",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_FOK, # รูปแบบการจับคู่ออเดอร์
        }
        
        # 4. ยิงคำสั่งเข้าตลาด!
        result = mt5.order_send(request)
        
        # 5. ตรวจสอบผลลัพธ์
        if result is None or result.retcode != mt5.TRADE_RETCODE_DONE:
            error_msg = result.comment if result else mt5.last_error()
            logger.error(f"Order failed: {error_msg}")
            return {"success": False, "message": f"Order Failed: {error_msg}"}
            
        logger.info(f"Order success! Ticket: {result.order}")
        return {
            "success": True, 
            "ticket": result.order, 
            "price": result.price,
            "message": f"{action} {volume} lot on {symbol} successful!"
        }

    def get_active_positions(self) -> list:
        """
        ดึงข้อมูลออเดอร์ทั้งหมดที่กำลังเปิดอยู่ (Active Positions)
        """
        if not self.is_connected:
            return []
            
        positions = mt5.positions_get()
        if positions is None or len(positions) == 0:
            return []
            
        formatted_positions = []
        for pos in positions:
            formatted_positions.append({
                "ticket": pos.ticket,           # รหัสอ้างอิงออเดอร์
                "symbol": pos.symbol,           # คู่เงิน
                "type": "BUY" if pos.type == mt5.ORDER_TYPE_BUY else "SELL",
                "volume": pos.volume,           # ขนาด Lot
                "open_price": pos.price_open,   # ราคาที่เปิด
                "current_price": pos.price_current, # ราคาปัจจุบัน
                "profit": pos.profit            # กำไร/ขาดทุน ปัจจุบัน
            })
            
        return formatted_positions

    def close_position(self, ticket: int) -> dict:
        """
        ปิดออเดอร์ที่กำลังเปิดอยู่ โดยอ้างอิงจากหมายเลข Ticket
        """
        if not self.is_connected:
            return {"success": False, "message": "MT5 is not connected"}
            
        # 1. ค้นหาออเดอร์จากหมายเลข Ticket
        position = mt5.positions_get(ticket=ticket)
        if position is None or len(position) == 0:
            return {"success": False, "message": f"Position ticket {ticket} not found"}
            
        pos = position[0]
        
        # 2. ดึงราคาปัจจุบัน
        tick = mt5.symbol_info_tick(pos.symbol)
        if tick is None:
            return {"success": False, "message": "Market is closed or symbol not found"}
            
        # 3. สร้างคำสั่ง "ตรงข้าม" เพื่อปิดออเดอร์ (เช่น ถ้าเปิด BUY ต้องสั่ง SELL เพื่อปิด)
        if pos.type == mt5.ORDER_TYPE_BUY:
            order_type = mt5.ORDER_TYPE_SELL
            price = tick.bid
        else:
            order_type = mt5.ORDER_TYPE_BUY
            price = tick.ask
            
        # 4. สร้างใบสั่งปิดออเดอร์ (ระบุ ticket ลงในช่อง position)
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": pos.symbol,
            "volume": pos.volume,
            "type": order_type,
            "position": pos.ticket, 
            "price": price,
            "deviation": 20,
            "magic": self.magic_number,
            "comment": "AI Close Order"
            # ลบ type_filling ออกเหมือนตอนเปิดออเดอร์ เพื่อให้รองรับทุกโบรกเกอร์
        }
        
        # 5. ยิงคำสั่งเข้าตลาด
        result = mt5.order_send(request)
        
        if result is None or result.retcode != mt5.TRADE_RETCODE_DONE:
            error_msg = result.comment if result else mt5.last_error()
            logger.error(f"Failed to close position {ticket}: {error_msg}")
            return {"success": False, "message": f"Close Failed: {error_msg}"}
            
        logger.info(f"Position {ticket} closed successfully!")
        return {
            "success": True, 
            "ticket": ticket,
            "message": f"Position {ticket} closed successfully! Profit: {pos.profit}"
        }