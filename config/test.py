import requests
import time

TOKEN = "8666614056:AAFjobTWbfaGEXQcEpD4zRiGUejaWDuP6-Q"  # O‘z tokeningizni yozing
URL = f"https://api.telegram.org/bot{TOKEN}"


def send_message(chat_id, text):
    """Foydalanuvchiga xabar yuborish"""
    payload = {"chat_id": chat_id, "text": text}
    response = requests.post(f"{URL}/sendMessage", json=payload)
    if not response.json().get("ok"):
        print(f"Xatolik: {response.json()}")


def handle_update(update):
    """Bitta update (xabar) ni qayta ishlash"""
    if "message" in update and "text" in update["message"]:
        chat_id = update["message"]["chat"]["id"]
        text = update["message"]["text"].strip()
        print(f"Xabar keldi: {text} (chat_id={chat_id})")

        if text == "/start":
            send_message(chat_id, "Assalomu alaykum! Bot ishga tushdi. Menga xabar yuboring.")
        else:
            send_message(chat_id, f"Siz yozdingiz: {text}")


# Long polling asosiy sikli
last_update_id = 0
print("Bot ishga tushdi. /start yozing...")

while True:
    try:
        params = {"offset": last_update_id + 1, "timeout": 30}
        response = requests.get(f"{URL}/getUpdates", params=params)
        data = response.json()

        if data.get("ok") and data["result"]:
            for update in data["result"]:
                last_update_id = update["update_id"]
                handle_update(update)
    except Exception as e:
        print(f"Xatolik yuz berdi: {e}")
        time.sleep(5)

