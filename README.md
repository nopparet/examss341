# Multi-Agent AI Trading System

โปรเจกต์ระบบเทรดอัตโนมัติที่ผสานการทำงานระหว่างระบบประมวลผลเชิงกำหนด (Deterministic Engine) และปัญญาประดิษฐ์ (AI Decision Engine) ผ่านสถาปัตยกรรมแบบ Multi-Agent

## Architecture Overview
ระบบถูกออกแบบโดยแบ่งออกเป็น 8 เลเยอร์หลัก:
* **Layer 1: MetaTrader 5** - ส่วนติดต่อผู้ใช้บน MT5 Terminal พร้อม AI Control Panel และปุ่ม Human Approve / Reject
* **Layer 2: FastAPI Application** - ระบบ API (REST API) และการจัดการ Dependency Injection ผ่าน container.py
* **Layer 3: Application Services** - บริการจัดการตรรกะหลัก (TradingService, MarketService, RiskService, ExecutionService)
* **Layer 4: Domain Models** - โครงสร้างข้อมูลเช่น Candle, TradeProposal, AgentConsensus
* **Layer 5A: Deterministic Engine** - ตรรกะตายตัว เช่น Trading Rules, Technical Analysis, Position Sizing, และ Risk Calculations
* **Layer 5B: AI Decision Engine** - ระบบ Multi-Agent นำโดย LangGraph Supervisor ที่ควบคุม GPT Agent, Claude Review Agent, FinGPT Sentiment Agent และ Knowledge Agent (RAG)
* **Layer 6: Builders** - ส่วนประกอบข้อมูล (TradeProposalBuilder, MarketSnapshotBuilder)
* **Layer 7: Final Trade Proposal** - ผลลัพธ์ข้อเสนอการเทรดที่รวม AI Reasoning และ Confidence Score
* **Layer 8: Infrastructure** - การเชื่อมต่อ MT5 Adapter, ฐานข้อมูล (PostgreSQL/SQLite), Vector Database และ News/Economic Calendar APIs

## Prerequisites
* Python 3.12+ (จัดการผ่าน .python-version)
* `uv` เครื่องมือจัดการแพ็กเกจ (uv.lock)
* MetaTrader 5 (สำหรับ Windows)

## Installation
1. ติดตั้ง dependencies และสร้าง Virtual Environment (.venv):
   ```bash
   uv sync