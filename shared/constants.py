# shared/constants.py

# ตั้งค่าเริ่มต้นสำหรับระบบเทรด
DEFAULT_SYMBOL = "EURUSD"
DEFAULT_TIMEFRAME = "H1"

# ตั้งค่าความเสี่ยงพื้นฐาน (สามารถถูก AI Overwrite ได้ในภายหลัง)
DEFAULT_RISK_PER_TRADE_PERCENT = 1.0
MAX_DRAWDOWN_PERCENT = 5.0

# ตั้งค่าสำหรับระบบ AI
AI_MAX_RETRY_ATTEMPTS = 3
LLM_TEMPERATURE = 0.2