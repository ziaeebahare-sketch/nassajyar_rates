from datetime import datetime
import logging
import os
import pytz
import requests

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)

# متغیرها از Secrets گیت‌هاب خوانده می‌شوند
BALE_TOKEN = os.getenv("BALE_BOT_TOKEN")
BALE_CHAT_ID = os.getenv("BALE_CHAT_ID")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

API_URL = "https://nerkhara.com/api/v1/latest.json"
TEHRAN_TZ = pytz.timezone("Asia/Tehran")


def fetch_rates():
  """دریافت قیمت‌ها از API رسمی نرخ‌آرا"""
  try:
    res = requests.get(API_URL, timeout=15)
    res.raise_for_status()
    return res.json()
  except Exception as e:
    logging.error(f"خطا در ارتباط با وب‌سرویس: {e}")
    return None


def build_message(data):
  """قالب‌بندی متن رسمی و شکیل برای کانال‌ها"""
  if not data or not isinstance(data.get("items"), list):
    return "⚠️ در حال حاضر اطلاعات نرخ‌ها در دسترس نیست."

  items = {item["id"]: item for item in data["items"] if "id" in item}

  def get_p(key):
    val = items.get(key, {}).get("price", "۰")
    return f"{val:,.0f}" if isinstance(val, (int, float)) else str(val)

  now_str = datetime.now(TEHRAN_TZ).strftime("%H:%M - %Y/%m/%d")

  return (
      f"📊 **آخرین نرخ‌های بازار**\n\n"
      f"✅ یورو : {get_p('eur')}\n"
      f"🔸 دلار آمریکا : {get_p('usd')}\n"
      f"🔸 تتر : {get_p('usdt')}\n"
      f"🔸 پوند انگلیس : {get_p('gbp')}\n"
      f"🔸 درهم امارات : {get_p('aed')}\n"
      f"🔸 یوان چین : {get_p('cny')}\n"
      f"🔸 لیر ترکیه : {get_p('try')}\n"
      f"🔸 دینار کویت : {get_p('kwd')}\n\n"
      f"🔹 طلای ۱۸ عیار : {get_p('gold-18k')}\n"
      f"🔹 سکه امامی : {get_p('coin-emami')}\n"
      f"🔹 سکه بهار آزادی : {get_p('coin-bahar-azadi')}\n"
      f"🔹 نیم سکه : {get_p('coin-half')}\n"
      f"🔹 ربع سکه : {get_p('coin-quarter')}\n"
      f"🔹 سکه گرمی : {get_p('coin-gram')}\n\n"
      f"⏱ تاریخ و زمان: {now_str}\n"
      f"🌐 منبع: [نرخ‌آرا](https://nerkhara.com)\n"
      f"🤖 کانال رسمی نساج‌یار"
  )


def send_to_channels():
  """ارسال مستقیم به بله و تلگرام"""
  logging.info("شروع فرآیند دریافت و انتشار نرخ‌ها...")
  data = fetch_rates()
  if not data:
    logging.error("داده‌ای از API دریافت نشد. پایان عملیات.")
    return

  msg_text = build_message(data)

  # ارسال به 
