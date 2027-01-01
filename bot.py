import os, json, time
from collections import defaultdict
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ["BOT_TOKEN"]
CONFIG_FILE = "config.json"

# تحميل الإعدادات
def load_config():
    if os.path.exists(CONFIG_FILE):
        return json.load(open(CONFIG_FILE, encoding="utf-8"))
    return {"welcome": "Welcome {name}! Please read the rules.", "keywords": {}, "flood_limit": 5, "flood_window": 10}

config = load_config()

# تتبع الرسائل لمنع السبام
user_msgs = defaultdict(list)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Bot is running ✅")

async def reload_cfg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global config
    config = load_config()
    await update.message.reply_text("Config reloaded ✅")

async def welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for member in update.message.new_chat_members:
        text = config["welcome"].replace("{name}", member.full_name)
        await update.message.reply_text(text)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return
    text = update.message.text.lower()
    uid = update.effective_user.id
    now = time.time()

    # مكافحة السبام
    user_msgs[uid] = [t for t in user_msgs[uid] if now - t < config["flood_window"]]
    user_msgs[uid].append(now)
    if len(user_msgs[uid]) > config["flood_limit"]:
        try:
            await update.message.delete()
            await update.message.reply_text(f"⚠️ {update.effective_user.first_name} please slow down.")
        except Exception:
            pass
        return

    # الرد التلقائي على الكلمات المفتاحية
    for kw, reply in config["keywords"].items():
        if kw.lower() in text:
            await update.message.reply_text(reply)
            return

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("reload", reload_cfg))
app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

print("Bot started...")
app.run_polling()

