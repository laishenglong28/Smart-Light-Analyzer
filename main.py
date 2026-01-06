import time
import json
from smbus2 import SMBus
import paho.mqtt.client as mqtt
from gpiozero import LED

# --- 設定 ---
PCF8591_ADDRESS = 0x48
I2C_BUS = 1
MQTT_BROKER = "localhost"
MQTT_TOPIC = "home/light/batch"
led_pin = LED(18) # LED 接在 GPIO 18

def read_light():
    bus = SMBus(I2C_BUS)
    try:
        bus.write_byte(PCF8591_ADDRESS, 0x40)
        bus.read_byte(PCF8591_ADDRESS)
        raw_value = bus.read_byte(PCF8591_ADDRESS)
        brightness = 100 - (raw_value / 255.0) * 100
        return round(brightness, 2)
    finally:
        bus.close()

def main():
    client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
    
    try:
        client.connect(MQTT_BROKER, 1883, 60)
        val = read_light()
        
        # --- LED 控制邏輯 ---
        if val < 40:
            print(f"亮度 {val}% < 40: LED 持續開啟")
            led_pin.on()
        elif val > 90:
            print(f"亮度 {val}% > 90: LED 關閉")
            led_pin.off()
        else:
            print(f"亮度 {val}%: 介於中間，LED 閃爍 10 次")
            for _ in range(10):
                led_pin.on()
                time.sleep(0.2)
                led_pin.off()
                time.sleep(0.2)

        # --- MQTT 發送 (僅發送一次) ---
        record = {
            "brightness": val,
            "time": time.strftime("%H:%M:%S"),
            "status": "Processed"
        }
        client.publish(MQTT_TOPIC, json.dumps(record, ensure_ascii=False))
        print("✅ 資料已發送至 MQTT")

    except Exception as e:
        print(f"❌ 錯誤: {e}")
    finally:
        client.disconnect()
        print("🚀 任務結束。")

if __name__ == "__main__":
    main()