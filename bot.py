import json
import os
import requests

CONFIG_PATH = "config.json"
if os.path.exists(CONFIG_PATH):
  with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    config = json.load(f)
else:
  config = {}

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN") or config.get(
    "telegram_bot_token"
)
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID") or config.get(
    "telegram_chat_id"
)

NERKHARA_URL = "https://nerkhara.com/api/v1/latest.json"


def fetch_rates():
  try:
    response = requests.get(NERKHARA_URL, timeout=15)
    if response.status_code == 200:
      return response.json()
  except Exception as e:
    print(f"خطا: {e}")
  return None


def format_message(data):
  msg = ""
  if "rates" in data:
    for item in data["rates"]:
      title = item.get("title", "")
      price = item.get("price", "")
      if "سکه" in title or "طلا" in title or "گرم" in title:
        msg += f"🔹 {title} : {price}\n"
      elif "یورو" in title:
        msg += f"✅ {title} : {price}\n"
      else:
        msg += f"🔸 {title} : {price}\n"

  date_str = data.get("date", "امروز")
  msg += f"\n📅 تاریخ : {date_str}\n"
  # اضافه‌شدن نام و لینک منبع نرخ‌ها درخواست‌شده توسط مدیر نساج‌یار
  msg += (
      "🌐 منبع نرخ‌ها: [نرخ‌ارا](https://nerkhara.com)\n"
      "🤖 کانال رسمی نساج‌یار"
  )
  return msg


def send_to_telegram():
  if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
    print("خطا: توکن یا chat_id تنظیم نشده!")
    return

  rates_data = fetch_rates()
  if not rates_data:
    print("خطا در دریافت نرخ‌ها")
    return

  text_message = format_message(rates_data)

  url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
  payload = {
      "chat_id": TELEGRAM_CHAT_ID,
      "text": text_message,
      "parse_mode": "Markdown",
      "disable_web_page_preview": True,
  }

  try:
    response = requests.post(url, json=payload, timeout=15)
    result = response.json()
    if result.get("ok"):
      print("✅ پیام به تلگرام ارسال شد!")
    else:
      print(f"❌ خطا: {result}")
  except Exception as e:
    print(f"❌ خطا: {e}")


if __name__ == "__main__":
  send_to_telegram()
