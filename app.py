import os
import time
from flask import Flask, request, abort
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, TextSendMessage
from dotenv import load_dotenv
from smbus2 import SMBus
from gpiozero import LED

# 1. 載入 .env 金鑰 [cite: 202, 204]
load_dotenv()
line_bot_api = LineBotApi(os.getenv("LINE_CHANNEL_ACCESS_TOKEN"))
handler = WebhookHandler(os.getenv("LINE_CHANNEL_SECRET"))

# 2. 硬體初始化
PCF8591_ADDRESS = 0x48
I2C_BUS = 1
led_pin = LED(18)

app = Flask(__name__)

def get_light_data():
    bus = SMBus(I2C_BUS)
    try:
        bus.write_byte(PCF8591_ADDRESS, 0x40)
        bus.read_byte(PCF8591_ADDRESS)
        raw = bus.read_byte(PCF8591_ADDRESS)
        val = round(100 - (raw / 255.0) * 100, 2)
        return val
    finally:
        bus.close()

# 3. Webhook 路徑 [cite: 103, 229]
@app.route("/callback", methods=['POST'])
def callback():
    signature = request.headers['X-Line-Signature']
    body = request.get_data(as_text=True)
    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)
    return 'OK'

# 4. 處理 LINE 訊息 [cite: 110, 213]
@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    user_text = event.message.text.lower()
    
    if "查亮度" in user_text or "light" in user_text:
        # 讀取數據
        val = get_light_data()
        
        # --- LED 動作判定 ---
        if val < 40:
            led_pin.on()
            status_text = "亮起 (亮度不足)"
        elif val > 90:
            led_pin.off()
            status_text = "熄滅 (光線充足)"
        else:
            status_text = "閃爍 (中等亮度)"
            
        # 回覆訊息 [cite: 213, 233]
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text=f"📊 即時報告\n亮度: {val}%\nLED 狀態: {status_text}")
        )
        
        # 如果是閃爍邏輯，在回覆後執行以免超時
        if 40 <= val <= 90:
            for _ in range(10):
                led_pin.on(); time.sleep(0.1); led_pin.off(); time.sleep(0.1)
    else:
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text="請輸入『查亮度』獲取最新資訊。")
        )

if __name__ == "__main__":
    # 使用 Port 5000 以配合 ngrok [cite: 76, 77]
    app.run(host='0.0.0.0', port=5000)