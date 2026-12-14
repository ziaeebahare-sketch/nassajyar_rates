import time
import requests
from datetime import datetime

# تنظیمات ربات بله
BALE_TOKEN = "775783904:s_kPvYukwsNe_jShjjZbjglIKHisXRoMusE"
CHAT_ID = "4923957333"  # شناسه کانال یا چت‌روم شما

# آدرس API رسمی سایت نرخ‌آرا
API_URL = "https://nerkhara.com/api/v1/latest.json"

# تنظیم ساعات ارسال خودکار (به ساعت محلی سیستم - فرمت 24 ساعته)
# مثلاً ساعت‌های 9 صبح، 14 ظهر و 19 عصر
SCHEDULE_HOURS = ["09:00", "14:00", "19:00"]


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

    # تاریخ روز به صورت خودکار (میلادی) یا می‌توانید تاریخ شمسی خود را قرار دهید
    today_str = datetime.now().strftime("%Y/%m/%d")

    # ساخت پیام مطابق با الگوی درخواستی شما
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
        f"📅 تاریخ : {today_str}\n"
        f"🤖 کانال رسمی نساج‌یار"
    )
    
    return msg


def send_to_bale(chat_id=CHAT_ID):
    """ارسال پیام به همراه دکمه شیشه‌ای بروزرسانی قیمت"""
    raw_data = fetch_live_rates()
    text = format_custom_message(raw_data)
    
    url = f"https://tapi.bale.ai/bot{BALE_TOKEN}/sendMessage"
    
    # تعریف دکمه شیشه‌ای (Inline Keyboard) برای درخواست مجدد قیمت
    reply_markup = {
        "inline_keyboard": [
            [
                {
                    "text": "🔄 بروزرسانی و دریافت نرخ جدید",
                    "callback_data": "refresh_rates"
                }
            ]
        ]
    }
    
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "Markdown",
        "reply_markup": reply_markup
    }
    
    try:
        print(f"[{datetime.now()}] در حال ارسال نرخ‌ها به بله...")
        response = requests.post(url, json=payload, timeout=15)
        res_json = response.json()
        
        if res_json.get("ok"):
            print("✅ نرخ‌ها با موفقیت در بله منتشر شد.")
        else:
            print(f"❌ خطا از سمت سرور بله: {res_json}")
    except Exception as e:
        print(f"❌ خطا در ارسال به بله: {e}")


def check_updates_and_callbacks():
    """بررسی تعاملات کاربر (کلیک روی دکمه‌ها یا دستورات)"""
    offset = 0
    url = f"https://tapi.bale.ai/bot{BALE_TOKEN}/getUpdates"
    
    while True:
        try:
            response = requests.get(url, params={"offset": offset, "timeout": 10}, timeout=15)
            data = response.json()
            
            if data.get("ok"):
                for update in data.get("result", []):
                    offset = update["update_id"] + 1
                    
                    # اگر کاربر روی دکمه شیشه‌ای کلیک کرد
                    if "callback_query" in update:
                        callback = update["callback_query"]
                        callback_id = callback["id"]
                        chat_id = callback["message"]["chat"]["id"]
                        
                        print(f"🔄 درخواست بروزرسانی دستی از کاربر دریافت شد.")
                        
                        # ارسال نرخ‌های جدید
                        raw_data = fetch_live_rates()
                        new_text = format_custom_message(raw_data)
                        
                        # ویرایش پیام قبلی یا ارسال پیام جدید
                        send_to_bale(chat_id)
                        
                        # تایید کلیک به سرور بله (برای حذف حالت لودینگ دکمه)
                        requests.post(
                            f"https://tapi.bale.ai/bot{BALE_TOKEN}/answerCallbackQuery",
                            json={"callback_query_id": callback_id, "text": "نرخ‌ها بروزرسانی شدند!"}
                        )
                        
        except Exception as e:
            # مدیریت خطای موقت شبکه
            time.sleep(2)


def run_scheduler():
    """مدیریت زمان‌بندی ارسال خودکار در ساعات مشخص‌شده"""
    print(f"⏰ سیستم زمان‌بندی فعال شد. ساعات تنظیم‌شده: {SCHEDULE_HOURS}")
    
    last_sent_minute = ""
    
    while True:
        now_str = datetime.now().strftime("%H:%M")
        
        # اگر ساعت فعلی مطابق با یکی از ساعات تنظیم‌شده بود و در آن دقیقه هنوز ارسال نکرده بودیم
        if now_str in SCHEDULE_HOURS and now_str != last_sent_minute:
            print(f"⏰ زمان ارسال خودکار فرا رسید: {now_str}")
            send_to_bale(CHAT_ID)
            last_sent_minute = now_str
            
        time.sleep(30)  # هر ۳۰ ثانیه چک می‌کند


if __name__ == "__main__":
    print("🤖 ربات هوشمند نساج‌یار شروع به کار کرد...")
    
    # ارسال اولیه هنگام استارت (اختیاری)
    send_to_bale(CHAT_ID)
    
    # اجرای همزمان بخش زمان‌بندی و گوش دادن به دکمه‌ها در پس‌زمینه
    import threading
    
    scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()
    
    # حلقه اصلی برای دریافت کلیک دکمه‌ها
    check_updates_and_callbacks()
