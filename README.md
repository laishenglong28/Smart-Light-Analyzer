# Smart Light Analyzer

基於 Raspberry Pi 5 的即時環境光線監測與 LINE 互動反饋系統。

## 🌟 專案簡介
本專案結合 AIoT 技術，實作一個具備智慧節能與遠端診斷功能的光線分析儀。系統能即時偵測環境亮度，透過硬體（LED）進行在地預警，並支援透過 LINE Bot 進行遠端查詢。

### 核心功能
* **自動化採光調節**：根據亮度自動切換 LED 狀態（亮/滅/閃爍）。
* **LINE 互動查詢**：傳送「查亮度」即可獲取即時分析報告。
* **MQTT 通訊**：支援數據結構化發送，方便後續擴展。
* **智慧應用**：可用於溫室管理、長者跌倒預防、智慧辦公室等情境。

## 🛠️ 硬體清單
* Raspberry Pi 5
* PCF8591 ADC 模組
* 光敏感測器 (LDR)
* LED 燈 & 220Ω 電阻
* 麵包板與杜邦線

## ⚙️ 軟體環境
* Python 3.11+
* Flask (Webhook Server)
* line-bot-sdk
* paho-mqtt
* smbus2
* gpiozero (需安裝 lgpio 以支援 RPi 5)

## 🚀 快速開始
1. **複製此倉庫**
   ```bash
   git clone [https://github.com/laishenglong28/Smart-Light-Analyzer.git]https://github.com/laishenglong28/Smart-Light-Analyzer.git)
   cd 你的專案名
