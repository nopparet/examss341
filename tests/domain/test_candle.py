# tests/domain/test_candle.py
from datetime import datetime
from domain.candle import Candle

def test_candle_is_bullish():
    """ทดสอบว่าแท่งเทียนขาขึ้น (ราคาปิด > ราคาเปิด) ทำงานถูกต้อง"""
    candle = Candle(
        symbol="EURUSD",
        timeframe="H1",
        time=datetime.now(),
        open=1.1000,
        high=1.1050,
        low=1.0990,
        close=1.1040  # ปิดสูงกว่าเปิด
    )
    
    assert candle.is_bullish is True
    assert candle.is_bearish is False
    # ตรวจสอบขนาดของเนื้อเทียน (1.1040 - 1.1000 = 0.0040)
    assert round(candle.body_size, 4) == 0.0040

def test_candle_is_bearish():
    """ทดสอบว่าแท่งเทียนขาลง (ราคาปิด < ราคาเปิด) ทำงานถูกต้อง"""
    candle = Candle(
        symbol="EURUSD",
        timeframe="H1",
        time=datetime.now(),
        open=1.1040,
        high=1.1050,
        low=1.0990,
        close=1.1000  # ปิดต่ำกว่าเปิด
    )
    
    assert candle.is_bearish is True
    assert candle.is_bullish is False
    assert round(candle.body_size, 4) == 0.0040