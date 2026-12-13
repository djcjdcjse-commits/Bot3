import asyncio
import threading
import os
from datetime import datetime, timedelta, timezone
from flask import Flask
import urllib.request
import urllib.parse
import json

# --- بيانات البوت والقناة ---
BOT_TOKEN = os.environ.get("BOT_TOKEN", "9253898713:AAG7DORGHvrXBbGWGRRyPCaQW3dJm2SmmXI")
CHANNEL_ID = os.environ.get("CHANNEL_ID", "") # ضع يوزر قناتك في Render مثل @MyChannel
# --------------------------

# توقيت دمشق (UTC+3)
DAMASCUS_TZ = timezone(timedelta(hours=3))

# وقت انتهاء العداد: 14 ديسمبر 2026 الساعة 03:00:00 فجراً
TARGET_TIME = datetime(2026, 12, 14, 3, 0, 0, tzinfo=DAMASCUS_TZ)

app = Flask(__name__)

@app.route('/')
def home():
    return "Countdown Bot is running 24/7!"

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def tg_request(method, params):
    url = f"https://telegram.org{BOT_TOKEN}/{method}"
    data = urllib.parse.urlencode(params).encode('utf-8')
    try:
        req = urllib.request.Request(url, data=data)
        with urllib.request.urlopen(req, timeout=10) as response:
            return json.loads(response.read().decode('utf-8'))
    except Exception as e:
        print(f"⚠️ تنبيه من تلجرام: {e}", flush=True)
        return None

def format_message(remaining_seconds):
    if remaining_seconds <= 0:
        return (
            "🏁 **انتهى هذا الدوري!**\n\n"
            "🎉 **تم الإعلان عن النتائج الآن!**"
        )
    
    hours = int(remaining_seconds // 3600)
    minutes = int((remaining_seconds % 3600) // 60)
    seconds = int(remaining_seconds % 60)

    return (
        "🏁 **انتهى هذا الدوري.**\n"
        "سيتم الإعلان عن النتائج بعد:\n\n"
        f"⏳  **{hours:02d}  :  {minutes:02d}  :  {seconds:02d}**\n"
        "      ساعة   :   دقيقة   :   ثانية"
    )

async def main():
    print("✅ بدأ بوت العداد التنازلي...", flush=True)
    now = datetime.now(DAMASCUS_TZ)
    rem = (TARGET_TIME - now).total_seconds()

    # 1. نشر الرسالة الأولى في القناة
    res = tg_request("sendMessage", {
        "chat_id": CHANNEL_ID,
        "text": format_message(rem),
        "parse_mode": "Markdown"
    })

    if not res or not res.get("ok"):
        print(f"❌ فشل النشر في القناة، تأكد من رفع البوت كمشرف وكتابة يوزر القناة صح: {res}", flush=True)
        return

    message_id = res["result"]["message_id"]
    print(f"🚀 تم نشر العداد في القناة (رقم الرسالة: {message_id})", flush=True)

    # 2. تحديث الرسالة كل 3 ثوانٍ
    while True:
        await asyncio.sleep(3)
        now = datetime.now(DAMASCUS_TZ)
        rem = (TARGET_TIME - now).total_seconds()

        tg_request("editMessageText", {
            "chat_id": CHANNEL_ID,
            "message_id": message_id,
            "text": format_message(rem),
            "parse_mode": "Markdown"
        })

        if rem <= 0:
            print("🎉 انتهى العد التنازلي!", flush=True)
            break

if __name__ == '__main__':
    threading.Thread(target=run_web, daemon=True).start()
    asyncio.run(main())
