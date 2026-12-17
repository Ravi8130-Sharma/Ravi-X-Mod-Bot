
import os
import logging
import sqlite3
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes
)

TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = int(os.getenv("OWNER_ID", "0"))

logging.basicConfig(level=logging.INFO)

db = sqlite3.connect("shop.db", check_same_thread=False)
db.execute("""
CREATE TABLE IF NOT EXISTS products (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 name TEXT,
 price REAL,
 description TEXT
)
""")
db.commit()

def menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🛒 Shop", callback_data="shop"),
         InlineKeyboardButton("👤 My Profile", callback_data="profile")],
        [InlineKeyboardButton("💰 Add Balance", callback_data="balance"),
         InlineKeyboardButton("🎧 Support", callback_data="support")],
        [InlineKeyboardButton("👑 Admin Panel", callback_data="admin")]
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome to Ravi_X_Mod Panel Shop!",
        reply_markup=menu()
    )

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id

    if q.data == "shop":
        products = db.execute(
            "SELECT id,name,price,description FROM products"
        ).fetchall()
        if not products:
            await q.message.reply_text("📦 No products available yet.")
        for pid, name, price, desc in products:
            await q.message.reply_text(
                f"📦 {name}\n💰 ₹{price}\n{desc}",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton(
                        "🛒 Order",
                        callback_data=f"order_{pid}"
                    )
                ]])
            )

    elif q.data == "profile":
        await q.message.reply_text(
            f"👤 Your Telegram ID: {uid}\n"
            "💰 Balance: Contact support"
        )

    elif q.data == "balance":
        await q.message.reply_text(
            "💰 For balance recharge, contact the owner."
        )

    elif q.data == "support":
        await q.message.reply_text("🎧 Contact the shop owner for support.")

    elif q.data == "admin":
        if uid != OWNER_ID or OWNER_ID == 0:
            await q.message.reply_text("⛔ Access denied.")
            return
        await q.message.reply_text(
            "👑 Admin Panel\n"
            "/addproduct Name | Price | Description\n"
            "/products"
        )

    elif q.data.startswith("order_"):
        await q.message.reply_text(
            "📝 Order request received. Contact owner to complete it."
        )

async def addproduct(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID or OWNER_ID == 0:
        return
    try:
        raw = update.message.text.replace("/addproduct", "", 1).strip()
        name, price, description = [x.strip() for x in raw.split("|", 2)]
        db.execute(
            "INSERT INTO products(name,price,description) VALUES(?,?,?)",
            (name, float(price), description)
        )
        db.commit()
        await update.message.reply_text("✅ Product added successfully!")
    except Exception:
        await update.message.reply_text(
            "Format:\n/addproduct Name | Price | Description"
        )

async def products(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID or OWNER_ID == 0:
        return
    rows = db.execute("SELECT id,name,price FROM products").fetchall()
    if not rows:
        await update.message.reply_text("No products found.")
        return
    text = "\n".join(
        f"ID: {p[0]} | {p[1]} | ₹{p[2]}" for p in rows
    )
    await update.message.reply_text(text)

def main():
    if not TOKEN or not OWNER_ID:
        raise RuntimeError("Set BOT_TOKEN and OWNER_ID first.")

    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("addproduct", addproduct))
    app.add_handler(CommandHandler("products", products))
    app.add_handler(CallbackQueryHandler(buttons))
    app.run_polling()

if __name__ == "__main__":
    main()
