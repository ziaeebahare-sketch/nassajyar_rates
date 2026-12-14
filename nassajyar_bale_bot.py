import json
import os
from datetime import datetime
import requests

# تنظیمات ربات بله
BALE_TOKEN = os.getenv("BALE_BOT_TOKEN")
CHAT_ID = os.getenv("BALE_CHAT_ID")

# آدرس API رسمی سایت نرخ‌آرا
API_URL = "https://nerkhara.com/api/v1/latest.json"


def fetch_live_rates():
  """دریافت نرخ‌های زنده از API نرخ‌آرا"""
  try:
    print("در حال دریافت اطلاعات از API نرخ‌آرا...")
    response = requests.get(API_URL, timeout=15)
    if response.status_code != 200:
      print(f"❌ خطا در دریافت اطلاعات. کد وضعیت: {response.status_code}")
      return None
    return response.json()
  except Exception as e:
    print(f"❌ خطا در اتصال به API: {e}")
    return None


def format_custom_message(data):
  if not data or "items" not in data:
    return "⚠️ در حال حاضر اطلاعاتی از سرور دریافت نشد."

  items_dict = {item["id"]: item for item in data["items"]}

  def get_price(item_id):
    if item_id in items_dict:
      price = items_dict[item_id].get("price")
      if isinstance(price, (int, float)):
        return f"{price:,.0f}"
    return "۰"

  date_str = data.get("date", datetime.now().strftime("%Y/%m/%d"))

  msg = (
      f"✅ یورو : {get_price('eur')}\n"
      f"🔸 دلار آمریکا : {get_price('usd')}\n"
      f"🔸 تتر : {get_price('usdt')}\n"
      f"🔸 پوند انگلیس : {get_price('gbp')}\n"
      f"🔸 درهم امارات : {get_price('aed')}\n"
      f"🔸 یوان چین : {get_price('cny')}\n"
      f"🔸 لیر ترکیه : {get_price('try')}\n"
      f"🔸 دینار کویت : {get_price('kwd')}\n\n"
      f"🔹 طلای ۱۸ عیار هر گرم : {get_price('gold-18k')}\n"
      f"🔹 سکه امامی : {get_price('coin-emami')}\n"
      f"🔹 سکه بهار آزادی : {get_price('coin-bahar-azadi')}\n"
      f"🔹 نیم سکه : {get_price('coin-half')}\n"
      f"🔹 ربع سکه : {get_price('coin-quarter')}\n"
      f"🔹 سکه گرمی : {get_price('coin-gram')}\n\n"
      f"📅 تاریخ : {date_str}\n"
      f"🌐 منبع نرخ‌ها: [نرخ‌ارا](https://nerkhara.com)\n"
      f"🤖 کانال رسمی نساج‌یار"
  )
  return msg


def send_to_bale():
  if not BALE_TOKEN or not CHAT_ID:
    print("خطا: توکن یا شناسه کانال بله تنظیم نشده است!")
    return

  raw_data = fetch_live_rates()
  if not raw_data:
    return

  text = format_custom_message(raw_data)
  url = f"https://tapi.bale.ai/bot{BALE_TOKEN}/sendMessage"

  reply_markup = {
      "inline_keyboard": [
          [{"text": "🔄 بروزرسانی و دریافت نرخ جدید", "callback_data": "refresh_rates"}]
      ]
  }

  payload = {
      "chat_id": CHAT_ID,
      "text": text,
      "parse_mode": "Markdown",
      "reply_markup": reply_markup,
  }

  try:
    response = requests.post(url, json=payload, timeout=15)
    res_json = response.json()
    if res_json.get("ok"):
      print("✅ نرخ‌ها با موفقیت در بله منتشر شد.")
    else:
      print(f"❌ خطا از سمت سرور بله: {res_json}")
  except Exception as e:
    print(f"❌ خطا در ارسال به بله: {e}")


if __name__ == "__main__":
  send_to_bale()
