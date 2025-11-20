import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import os, base64
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
from db.session import SessionLocal
from db.models import User, Plan, Order
from sqlalchemy import select
from api.payments import create_pix_charge
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
PLANS_BOOTSTRAP = [
    {"name": "Teste 7 dias", "price_cents": 900, "duration_days": 7},
    {"name": "Mensal 30 dias", "price_cents": 2990, "duration_days": 30},
]
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    db = SessionLocal()
    try:
        chat_id = update.effective_chat.id
        u = db.execute(select(User).where(User.telegram_chat_id == chat_id)).scalar_one_or_none()
        if not u:
            u = User(telegram_chat_id=chat_id); db.add(u); db.commit()
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("📦 Planos", callback_data="plans")],
            [InlineKeyboardButton("🛒 Comprar", callback_data="buy")],
            [InlineKeyboardButton("🧾 Status do pedido", callback_data="status")]
        ])
        if update.message:
            await update.message.reply_text("Bem-vindo! Escolha uma opção:", reply_markup=kb)
        else:
            await update.callback_query.message.reply_text("Bem-vindo! Escolha uma opção:", reply_markup=kb)
    finally: db.close()
async def cb_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    db = SessionLocal()
    try:
        if q.data == "plans":
            txt = "🧾 *Planos*\n\n"
            for i, p in enumerate(PLANS_BOOTSTRAP, 1):
                txt += f"{i}) {p['name']} — R$ {p['price_cents']/100:.2f}\n"
            await q.message.reply_text(txt, parse_mode="Markdown")
        elif q.data == "buy":
            for p in PLANS_BOOTSTRAP:
                exist = db.execute(select(Plan).where(Plan.name == p["name"])).scalar_one_or_none()
                if not exist: db.add(Plan(**p))
            db.commit()
            rows = [[InlineKeyboardButton(f"Comprar {p.name} — R$ {p.price_cents/100:.2f}", callback_data=f"buy:{p.id}")] for p in db.execute(select(Plan)).scalars().all()]
            await q.message.reply_text("Escolha um plano:", reply_markup=InlineKeyboardMarkup(rows))
        elif q.data.startswith("buy:"):
            plan_id = int(q.data.split(":")[1])
            chat_id = q.message.chat.id
            user = db.execute(select(User).where(User.telegram_chat_id == chat_id)).scalar_one()
            plan = db.get(Plan, plan_id)
            order = Order(user_id=user.id, plan_id=plan.id, status="pending", gateway="mercadopago")
            db.add(order); db.commit()
            pay = create_pix_charge(order.id, f"Plano {plan.name}", plan.price_cents/100.0)
            order.gateway_invoice_id = str(pay["payment_id"]); order.qr_code = pay["qr_code"]; order.qr_code_base64 = pay["qr_code_base64"]; db.commit()
            img_bytes = base64.b64decode(order.qr_code_base64)
            await q.message.reply_photo(photo=img_bytes, caption=(
                "🧾 *PIX Gerado*\n\n"
                f"Plano: {plan.name}\nValor: R$ {plan.price_cents/100:.2f}\n\n"
                "💡 Pague escaneando o QR ou copie e cole o código abaixo.\n\n"
                f"`{order.qr_code}`"
            ), parse_mode="Markdown")
            await q.message.reply_text("Assim que o pagamento compensar você receberá seu link 😊")
        elif q.data == "status":
            chat_id = q.message.chat.id
            user = db.execute(select(User).where(User.telegram_chat_id == chat_id)).scalar_one()
            orders = db.execute(select(Order).where(Order.user_id == user.id).order_by(Order.id.desc()).limit(5)).scalars().all()
            if not orders: await q.message.reply_text("Você ainda não possui pedidos.")
            else:
                txt = "📦 *Seus últimos pedidos*\n\n"
                for o in orders:
                    plan = db.get(Plan, o.plan_id)
                    txt += f"#{o.id} — {o.status.upper()} — R$ {plan.price_cents/100:.2f}\n"
                await q.message.reply_text(txt, parse_mode="Markdown")
    finally: db.close()
import asyncio

async def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN não configurado no .env")

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(cb_handler))

    print("🤖 Bot IPTV rodando e aguardando mensagens...")
    await app.run_polling(allowed_updates=Update.ALL_TYPES)

import asyncio

async def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN não configurado no .env")

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(cb_handler))

    print("🤖 Bot IPTV rodando e aguardando mensagens...")
    await app.initialize()
    await app.start()
    try:
        await app.updater.start_polling()
        await asyncio.Event().wait()  # mantém o bot rodando
    finally:
        await app.updater.stop()
        await app.stop()
        await app.shutdown()

if __name__ == "__main__":
    asyncio.run(main())


