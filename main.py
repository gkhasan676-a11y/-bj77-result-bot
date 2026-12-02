
import os
import sqlite3
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN = os.environ["9104846941:AAE9BHkQgr7UxLdmpfVfmc6lzQWD0qe717U"]
ADMIN_ID = 9104846941
DB = os.getenv("DB_PATH", "bot.db")

def setup():
    with sqlite3.connect(DB) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                value TEXT
            )
        """)
        con.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY
            )
        """)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    with sqlite3.connect(DB) as con:
        con.execute("INSERT OR IGNORE INTO users VALUES (?)", (uid,))
    await update.message.reply_text(
        "🤖 Welcome to BJ77 RESULT BOT!\n"
        "রেজাল্ট দেখতে /result লিখুন।"
    )

async def result(update: Update, context: ContextTypes.DEFAULT_TYPE):
    with sqlite3.connect(DB) as con:
        row = con.execute(
            "SELECT value FROM results ORDER BY id DESC LIMIT 1"
        ).fetchone()

    value = row[0] if row else "এখনো কোনো রেজাল্ট নেই।"
    await update.message.reply_text(f"📊 Latest Result:\n{value}")

async def setresult(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ Admin permission required.")
        return

    if not context.args:
        await update.message.reply_text(
            "ব্যবহার: /setresult 12345"
        )
        return

    value = " ".join(context.args)

    with sqlite3.connect(DB) as con:
        con.execute("INSERT INTO results(value) VALUES (?)", (value,))
        users = con.execute("SELECT id FROM users").fetchall()

    await update.message.reply_text("✅ Result updated!")

    for (uid,) in users:
        try:
            await context.bot.send_message(
                chat_id=uid,
                text=f"📢 BJ77 New Result:\n{value}"
            )
        except Exception:
            pass

def main():
    setup()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("result", result))
    app.add_handler(CommandHandler("setresult", setresult))
    app.run_polling()

if __name__ == "__main__":
    main()
