# infrastructure/calendar_api.py
import os
import httpx
import logging
from typing import List, Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class EconomicCalendarAdapter:
    """
    หัวแปลงสำหรับเชื่อมต่อกับ Economic Calendar APIs (Layer 8)
    ทำหน้าที่ดึงตารางข่าวเศรษฐกิจที่กำลังจะเกิดขึ้น เพื่อใช้ประเมินความเสี่ยง
    """
    
    def __init__(self):
        # ดึง API Key จาก Environment Variables
        # ตัวอย่างนี้อาจใช้บริการของ FMP (Financial Modeling Prep), Tradermade หรือ API ปฏิทินเศรษฐกิจอื่นๆ
        self.api_key = os.getenv("CALENDAR_API_KEY")
        self.base_url = "https://api.example-calendar.com/v1/events"
        
    async def fetch_upcoming_events(self, currency: str, limit: int = 5) -> List[Dict[str, str]]:
        """
        ดึงเหตุการณ์เศรษฐกิจที่กำลังจะเกิดขึ้นสำหรับสกุลเงินที่ระบุ (เช่น 'USD', 'EUR')
        """
        if not self.api_key:
            logger.warning("Calendar API Key is missing. Returning empty calendar list.")
            return []
            
        params = {
            "currency": currency,
            "apikey": self.api_key,
            # สมมติว่าดึงเฉพาะข่าวตั้งแต่เวลาปัจจุบันเป็นต้นไป
            "from": datetime.utcnow().strftime("%Y-%m-%d"), 
        }
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(self.base_url, params=params, timeout=10.0)
                response.raise_for_status()
                
                data = response.json()
                
                # กรองเฉพาะข้อมูลที่จำเป็นเพื่อส่งให้ระบบประเมินความเสี่ยง
                upcoming_events = []
                for event in data[:limit]:
                    upcoming_events.append({
                        "event_name": event.get("event", "Unknown Event"),
                        "date_time": event.get("date", ""),
                        "impact": event.get("impact", "Low"), # มักแบ่งเป็น Low, Medium, High
                        "forecast": event.get("estimate", ""),
                        "previous": event.get("previous", "")
                    })
                    
                logger.info(f"Successfully fetched {len(upcoming_events)} upcoming events for {currency}")
                return upcoming_events
                
        except Exception as e:
            logger.error(f"Failed to fetch economic calendar from API: {str(e)}")
            return []