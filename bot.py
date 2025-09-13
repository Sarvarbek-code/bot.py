import sqlite3
from telegram import Update, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

# ==================== DATABASE ====================
def init_db():
    conn = sqlite3.connect("shop.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE,
            name TEXT,
            price REAL,
            image TEXT
        )
    """)

    # Agar mahsulotlar bo'sh bo'lsa, qo'shamiz
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        products = [
            ("P001", "Telefon", 2500000, "https://picsum.photos/id/1/400/300"),
            ("P002", "Noutbuk", 7500000, "https://picsum.photos/id/2/400/300"),
            ("P003", "Soat", 350000, "https://picsum.photos/id/3/400/300"),
            ("P004", "Quloqchin", 150000, "https://picsum.photos/id/4/400/300"),
        ]
        cursor.executemany("INSERT INTO products (code, name, price, image) VALUES (?, ?, ?, ?)", products)

    conn.commit()
    conn.close()

def get_all_products():
    conn = sqlite3.connect("shop.db")
    cursor = conn.cursor()
    cursor.execute("SELECT code, name, price, image FROM products")
    products = cursor.fetchall()
    conn.close()
    return products

def get_product_by_code(code):
    conn = sqlite3.connect("shop.db")
    cursor = conn.cursor()
    cursor.execute("SELECT code, name, price, image FROM products WHERE code=?", (code,))
    product = cursor.fetchone()
    conn.close()
    return product


# ==================== BOT ====================
cart = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [KeyboardButton("🛒 Shop"), KeyboardButton("📦 Savatcha")],
        [KeyboardButton("💳 To‘lov"), KeyboardButton("🚚 Yetkazib berish")]
    ]
    await update.message.reply_text(
        "Assalomu alaykum! Botga xush kelibsiz 👋",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )

async def shop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    products = get_all_products()
    for code, name, price, image in products:
        caption = f"📦 {name}\n💵 Narx: {price} so'm\n🔢 Kod: {code}"
        await update.message.reply_photo(photo=image, caption=caption)

    await update.message.reply_text("Kerakli mahsulot kodini yuboring (masalan: P001)")

async def handle_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    code = update.message.text.strip().upper()
    product = get_product_by_code(code)

    if not product:
        return  # agar mahsulot bo'lmasa, jim turamiz (Naqd/Karta yozilganda xato chiqmasligi uchun)

    if user_id not in cart:
        cart[user_id] = []
    cart[user_id].append(product)

    await update.message.reply_text(f"✅ {product[1]} savatchaga qo‘shildi.")

async def cart_view(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in cart or len(cart[user_id]) == 0:
        await update.message.reply_text("🛒 Savatchangiz bo‘sh.")
        return

    total = 0
    text = "🛍 Sizning savatchangiz:\n\n"
    for p in cart[user_id]:
        text += f"{p[1]} - {p[2]} so'm\n"
        total += p[2]
    text += f"\n💵 Umumiy: {total} so'm"
    await update.message.reply_text(text)

async def payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in cart or len(cart[user_id]) == 0:
        await update.message.reply_text("🛒 Avval savatchaga mahsulot qo‘shing.")
        return

    # Savatcha ichidagi mahsulotlar va umumiy summa
    total = 0
    text = "🛍 Sizning buyurtmangiz:\n\n"
    for p in cart[user_id]:
        text += f"{p[1]} - {p[2]} so'm\n"
        total += p[2]
    text += f"\n💵 Umumiy summa: {total} so'm\n\n"
    text += "To‘lov turini tanlang 👇"

    keyboard = [
        [KeyboardButton("💵 Naqd"), KeyboardButton("💳 Karta")]
    ]
    await update.message.reply_text(
        text,
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )

async def pay_cash(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "💵 Siz *Naqd* to‘lovni tanladingiz.\n\n"
        "Do‘kon manzili: Toshkent, Chilonzor, 5-mavze 🏪\n\n"
        "Xaridni olib ketishingiz mumkin ✅",
        parse_mode="Markdown"
    )

async def pay_card(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "💳 Siz *Karta* to‘lovni tanladingiz.\n\n"
        "To‘lov uchun karta raqami:\n\n"
        "👤 Madiyarov Sarvarbek\n"
        "💳 8600 0610 7666 9471\n\n"
        "✅ To‘lovni amalga oshirgandan so‘ng adminga chek yuboring.",
        parse_mode="Markdown"
    )

async def delivery(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🚚 Yetkazib berish uchun quyidagi ma'lumotlarni yuboring:\n\n"
        "1️⃣ Mahsulot nomi yoki kodi\n"
        "2️⃣ Manzil\n"
        "3️⃣ Sana/vaqt\n"
        "4️⃣ Yetkazib berish narxi kelishiladi ✅"
    )


# ==================== RUN ====================
def main():
    init_db()

    app = Application.builder().token("8298024773:AAEryAfdtd-SWdpCAXJG97cv1gX6aNncic8").build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Regex("^(🛒 Shop)$"), shop))
    app.add_handler(MessageHandler(filters.Regex("^(📦 Savatcha)$"), cart_view))
    app.add_handler(MessageHandler(filters.Regex("^(💳 To‘lov)$"), payment))
    app.add_handler(MessageHandler(filters.Regex("^(🚚 Yetkazib berish)$"), delivery))
    app.add_handler(MessageHandler(filters.Regex("^(💵 Naqd)$"), pay_cash))
    app.add_handler(MessageHandler(filters.Regex("^(💳 Karta)$"), pay_card))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_code))

    print("🤖 Bot ishga tushdi...")
    app.run_polling()

if __name__ == "__main__":
    main()
