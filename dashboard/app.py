import streamlit as st
import requests
import pandas as pd

# ตั้งค่าหน้าเว็บ Streamlit
st.set_page_config(
    page_title="AI Trading Bot Dashboard",
    page_icon="📈",
    layout="wide"
)

# 🌐 กำหนด URL ของ FastAPI Backend ที่เราเปิดรันไว้
API_BASE_URL = "http://127.0.0.1:8000/api/v1"

st.title("🤖 Multi-Agent AI Trading System Dashboard")
st.markdown("ระบบเทรดอัตโนมัติด้วย AI ที่ขับเคลื่อนด้วยสถาปัตยกรรม Clean Architecture และ FastAPI")

# --- ส่วนที่ 1: แถบควบคุมด้านข้าง (Sidebar) สำหรับสั่งงานบอท ---
st.sidebar.header("🎛️ ควบคุมการทำงานบอท")
symbol_input = st.sidebar.selectbox("เลือกคู่เงิน", ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"])
timeframe_input = st.sidebar.selectbox("เลือก Timeframe", ["M15", "H1", "H4", "D1"])

if st.sidebar.button("🚀 สั่งรันลูปการเทรดทันที (Manual Trigger)"):
    with st.spinner("กำลังส่งคำสั่งให้ AI วิเคราะห์และประมวลผล..."):
        try:
            # ยิง HTTP Request ไปที่ FastAPI Backend ของเรา
            response = requests.post(
                f"{API_BASE_URL}/bot/run_cycle",
                params={"symbol": symbol_input, "timeframe": timeframe_input}
            )
            if response.status_code == 200:
                st.sidebar.success("✅ ส่งคำสั่งสำเร็จ! AI กำลังประมวลผลเบื้องหลัง")
                st.json(response.json())
            else:
                st.sidebar.error(f"❌ เกิดข้อผิดพลาด: {response.text}")
        except Exception as e:
            st.sidebar.error(f"⚠️ ไม่สามารถเชื่อมต่อกับ Backend ได้: {e}")

# --- ส่วนที่ 2: แสดงสถานะระบบและ Health Check ---
col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("🔌 สถานะเซิร์ฟเวอร์")
    try:
        health_res = requests.get("http://127.0.0.1:8000/health")
        if health_res.status_code == 200:
            data = health_res.json()
            st.metric(label="System Status", value=data.get("status", "Unknown"))
            st.metric(label="MT5 Connection", value="Connected" if data.get("mt5_connected") else "Disconnected")
        else:
            st.error("ไม่สามารถตรวจสอบสถานะได้")
    except:
        st.warning("⚠️ Backend ปิดอยู่ (กรุณารัน uvicorn main:app)")

with col2:
    st.subheader("🧠 ทดสอบการวิเคราะห์ของ AI")
    if st.button("🔍 ให้ AI วิเคราะห์ตลาดตอนนี้"):
        with st.spinner("กำลังให้ Gemini วิเคราะห์กราฟ..."):
            ai_res = requests.get(f"{API_BASE_URL}/analyze/signal", params={"symbol": symbol_input, "timeframe": timeframe_input})
            if ai_res.status_code == 200:
                ai_data = ai_res.json()
                st.json(ai_data)
            else:
                st.error("ไม่สามารถดึงผลวิเคราะห์จาก AI ได้")

with col3:
    st.subheader("📊 ข้อมูลพอร์ตและบัญชี")
    if st.button("💰 เช็คยอดเงินในพอร์ต"):
        acc_res = requests.get(f"{API_BASE_URL}/account/snapshot")
        if acc_res.status_code == 200:
            st.json(acc_res.json())
        else:
            st.error("ไม่สามารถดึงข้อมูลบัญชีได้")

# --- ส่วนที่ 3: พื้นที่แสดงกราฟหรือประวัติการทำงาน ---
st.markdown("---")
st.subheader(f"📈 ข้อมูลภาพรวมตลาด: {symbol_input} [{timeframe_input}]")
st.info("💡 คำแนะนำ: คุณมาสามารถดู Log การทำงานอย่างละเอียดได้ที่หน้าต่าง Terminal ของ VS Code ที่รัน FastAPI Backend เอาไว้")