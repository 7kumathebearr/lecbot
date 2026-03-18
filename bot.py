import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters

TOKEN = "8284477039:AAFxSlsIQf4ghrMyww6lGvN1PVVGJJGzP34"
ADMIN_ID = 917269984  # put your Telegram ID

DATA_FILE = "data.json"

# Load data
def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)

data = load_data()

# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = []
    for prof in data:
        keyboard.append([InlineKeyboardButton(prof, callback_data=prof)])

    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("Choose a professor:", reply_markup=reply_markup)

# When user clicks professor
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    prof = query.data

    if prof in data:
        files = data[prof]
        if not files:
            await query.message.reply_text("No files yet.")
            return

        for file_id in files:
            await context.bot.send_document(chat_id=query.message.chat_id, document=file_id)

# Admin: add professor
async def add_prof(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return

    prof_name = " ".join(context.args)
    if prof_name:
        data[prof_name] = []
        save_data(data)
        await update.message.reply_text(f"Professor '{prof_name}' added.")

# Admin: upload file
async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return

    if not context.user_data.get("current_prof"):
        await update.message.reply_text("Set professor first using /setprof")
        return

    file_id = update.message.document.file_id
    prof = context.user_data["current_prof"]

    data[prof].append(file_id)
    save_data(data)

    await update.message.reply_text("File saved.")

# Admin: select professor to upload to
async def set_prof(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return

    prof = " ".join(context.args)

    if prof in data:
        context.user_data["current_prof"] = prof
        await update.message.reply_text(f"Uploading to {prof}")
    else:
        await update.message.reply_text("Professor not found.")

# Run bot
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("addprof", add_prof))
app.add_handler(CommandHandler("setprof", set_prof))
app.add_handler(CallbackQueryHandler(button))
app.add_handler(MessageHandler(filters.Document.ALL, handle_file))

app.run_polling()