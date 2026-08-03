from typing import TypedDict, Annotated, Sequence, Any
import operator
from api.schemas.analysis import AgentOpinion

class AgentState(TypedDict):
    """
    กระดานดำส่วนกลาง (State) สำหรับให้ Agent แต่ละตัวอ่านและเขียนข้อมูล
    """
    # ข้อมูลนำเข้า (Input)
    symbol: str
    current_price: float
    indicators: dict[str, Any]
    
    # พื้นที่เก็บความเห็นของ AI (ใช้ operator.add เพื่อให้ความเห็นต่อท้ายกันไปเรื่อยๆ)
    opinions: Annotated[list[AgentOpinion], operator.add]
    
    # ผลลัพธ์สุดท้าย (Output)
    final_signal: str
    final_confidence: int
    final_reason: str