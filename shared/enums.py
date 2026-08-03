# shared/enums.py
from enum import Enum

class OrderType(str, Enum):
    BUY = "BUY"
    SELL = "SELL"

class TradeStatus(str, Enum):
    PENDING = "PENDING"          # รอการอนุมัติ
    APPROVED = "APPROVED"        # มนุษย์กด Approve ผ่าน Layer 1
    REJECTED = "REJECTED"        # มนุษย์กด Reject ผ่าน Layer 1
    EXECUTED = "EXECUTED"        # ส่งคำสั่งสำเร็จ

class AgentConsensusState(str, Enum):
    STRONG_BUY = "STRONG_BUY"
    BUY = "BUY"
    NEUTRAL = "NEUTRAL"
    SELL = "SELL"
    STRONG_SELL = "STRONG_SELL"