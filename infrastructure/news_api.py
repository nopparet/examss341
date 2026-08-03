# infrastructure/news_api.py
import os
import httpx
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

class NewsAPIAdapter:
    """
    หัวแปลงสำหรับเชื่อมต่อกับ News APIs (Layer 8)
    ทำหน้าที่ดึงข่าวสารเพื่อส่งต่อให้ FinGPT Sentiment Agent
    """
    
    def __init__(self):
        # ดึง API Key จาก Environment Variables (ไฟล์ .env)
        # ตัวอย่างนี้สมมติว่าใช้บริการของ NewsAPI.org หรือ AlphaVantage
        self.api_key = os.getenv("NEWS_API_KEY")
        self.base_url = "https://newsapi.org/v2/everything"
        
    async def fetch_recent_news(self, keyword: str, limit: int = 5) -> List[Dict[str, str]]:
        """
        ดึงข่าวล่าสุดตาม Keyword ที่ระบุ (เช่น 'EURUSD' หรือ 'Federal Reserve')
        """
        if not self.api_key:
            logger.warning("News API Key is missing. Returning empty news list.")
            return []
            
        params = {
            "q": keyword,
            "sortBy": "publishedAt",
            "pageSize": limit,
            "apiKey": self.api_key,
            "language": "en"
        }
        
        try:
            # ใช้ httpx.AsyncClient เพื่อไม่ให้บล็อกการทำงานของระบบหลัก
            async with httpx.AsyncClient() as client:
                response = await client.get(self.base_url, params=params, timeout=10.0)
                response.raise_for_status()
                
                data = response.json()
                articles = data.get("articles", [])
                
                # สกัดเอาเฉพาะข้อมูลที่ AI จำเป็นต้องใช้ เพื่อลดขนาดข้อมูล (Token)
                cleaned_news = []
                for item in articles:
                    cleaned_news.append({
                        "title": item.get("title", ""),
                        "description": item.get("description", ""),
                        "source": item.get("source", {}).get("name", "Unknown"),
                        "published_at": item.get("publishedAt", "")
                    })
                    
                logger.info(f"Successfully fetched {len(cleaned_news)} news articles for '{keyword}'")
                return cleaned_news
                
        except Exception as e:
            logger.error(f"Failed to fetch news from API: {str(e)}")
            return []