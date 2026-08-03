from abc import ABC, abstractmethod
from typing import Dict, Any
import logging

# นำเข้าโครงสร้างข้อมูลที่เราเพิ่งสร้างไว้ในบทที่ 59
from api.schemas.analysis import AgentOpinion

logger = logging.getLogger(__name__)

class BaseAgent(ABC):
    """
    คลาสแม่ (Base Class) สำหรับ AI Agent ทุกตัวในระบบ
    บังคับให้ Agent ทุกตัว (GPT, Claude, FinGPT) ต้องทำงานภายใต้มาตรฐานเดียวกัน
    """
    def __init__(self, api_key: str, model_name: str = "default-model"):
        self.api_key = api_key
        self.model_name = model_name

    @abstractmethod
    def analyze(self, symbol: str, current_price: float, data: Dict[str, Any]) -> AgentOpinion:
        """
        ฟังก์ชันหลักที่ Agent ลูกทุกตัว 'ต้อง' เขียนทับ (Override)
        รับข้อมูลสภาพตลาด และบังคับให้ต้องส่งคืนค่าเป็นออบเจกต์ AgentOpinion เสมอ
        """
        pass
        
    def _format_error_opinion(self, agent_name: str, error_msg: str) -> AgentOpinion:
        """
        ฟังก์ชันช่วยเหลือ (Helper) สำหรับรับมือข้อผิดพลาด
        หาก API ของ AI ล่ม หรือ AI ตอบกลับมาผิดรูปแบบ ระบบจะไม่พัง
        แต่จะส่งมติเป็น WAIT แทน พร้อมระบุสาเหตุ
        """
        logger.error(f"[{agent_name}] Error during analysis: {error_msg}")
        return AgentOpinion(
            agent_name=agent_name,
            signal="WAIT",
            confidence=0,
            reason=f"System Error: {error_msg}"
        )