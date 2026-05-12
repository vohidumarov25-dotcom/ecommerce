import os
from django.core.management.base import BaseCommand
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from asgiref.sync import sync_to_async
from products.models import Product, Order


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Salom! Quyidagi buyruqlardan birini tanlang:\n"
        "/products - Mahsulotlar\n"
        "/orders - Buyurtmalar"
    )


async def products(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        # sync_to_async bilan ORM chaqiruvi
        get_products = sync_to_async(list, thread_sensitive=True)
        products_list = await get_products(Product.objects.all())

        if not products_list:
            await update.message.reply_text("Hozircha mahsulotlar mavjud emas.")
            return

        for product in products_list:
            stock_text = getattr(product, 'stock', "Noma'lum")
            text = f"📦 *{product.name}*\n💰 Narxi: {product.price} so'm\n📦 Qoldiq: {stock_text}"
            await update.message.reply_text(text, parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"Xatolik: {e}")


async def orders(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user_id = update.effective_user.id

        # Telegram ID orqali foydalanuvchini topish (agar CustomUser modelida telegram_id bo'lsa)
        from custom_auth.models import CustomUser
        get_user = sync_to_async(CustomUser.objects.filter(telegram_id=user_id).first)
        user = await get_user()

        if not user:
            await update.message.reply_text("Sizning profilingiz topilmadi. Iltimos, avval ro'yxatdan o'ting.")
            return

        # Order modelida `customer` foreign key orqali bog'liq
        get_orders = sync_to_async(list, thread_sensitive=True)
        orders_list = await get_orders(Order.objects.filter(customer=user))

        if not orders_list:
            await update.message.reply_text("Sizda hech qanday buyurtma yo'q.")
            return

        for order in orders_list:
            text = f"🆔 Buyurtma #{order.id}\n💰 Jami: {order.total_price} so'm\n📅 Sana: {order.created_at}\n✅ Holati: {order.status}"
            await update.message.reply_text(text)
    except Exception as e:
        await update.message.reply_text(f"Buyurtmalarni o'qishda xatolik: {e}")


class Command(BaseCommand):
    help = "Telegram bot polling rejimida ishga tushadi"

    def handle(self, *args, **options):
        token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not token:
            raise ValueError("❌ .env faylida TELEGRAM_BOT_TOKEN topilmadi!")

        self.stdout.write(self.style.SUCCESS("🤖 Bot polling rejimida ishga tushmoqda..."))

        app = ApplicationBuilder().token(token).build()
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("products", products))
        app.add_handler(CommandHandler("orders", orders))

        app.run_polling(drop_pending_updates=True)