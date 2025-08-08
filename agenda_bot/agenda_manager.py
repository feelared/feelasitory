from telegram import Message
from telegram.ext import ContextTypes
from datetime import datetime, timedelta
import json
import config

STORAGE_FILE = "agenda_bot/storage.json"
FIXED_TOPICS = ["Инциденты", "Бэклог"]

def load_data():
    try:
        with open(STORAGE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"today": [], "tomorrow": [], "pinned_message_id": None}

def save_data(data):
    with open(STORAGE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_target_list():
    now = datetime.now()
    if now.hour < 12:
        return "today"
    else:
        return "tomorrow"

async def build_agenda_text():
    data = load_data()
    agenda = data["tomorrow"]
    date_str = (datetime.now() + timedelta(days=1)).strftime("%d.%m.%Y")
    text = f"📝 Повестка встречи на {date_str} (12:00 МСК)\n\n"
    for item in agenda:
        text += f"• {item['text']} (от {item['author']})\n"
    text += "\nПостоянные пункты:\n"
    for item in FIXED_TOPICS:
        text += f"• {item}\n"
    return text, data

async def update_pinned_message(context: ContextTypes.DEFAULT_TYPE):
    text, data = await build_agenda_text()
    chat_id = config.CHAT_ID

    if data["pinned_message_id"]:
        try:
            await context.bot.edit_message_text(
                chat_id=chat_id,
                message_id=data["pinned_message_id"],
                text=text
            )
        except:
            msg = await context.bot.send_message(chat_id=chat_id, text=text)
            await context.bot.pin_chat_message(chat_id=chat_id, message_id=msg.message_id, disable_notification=True)
            data["pinned_message_id"] = msg.message_id
    else:
        msg = await context.bot.send_message(chat_id=chat_id, text=text)
        await context.bot.pin_chat_message(chat_id=chat_id, message_id=msg.message_id, disable_notification=True)
        data["pinned_message_id"] = msg.message_id

    save_data(data)

async def handle_message(update: Message, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return
    text = update.message.text.lower()
    if "повестка" not in text:
        return

    original_text = update.message.text
    parts = original_text.split("повестка", 1)
    if len(parts) < 2 or not parts[1].strip():
        return  # нет содержимого

    point_text = parts[1].strip()
    author = f"@{update.effective_user.username}" if update.effective_user.username else update.effective_user.first_name

    data = load_data()
    target = get_target_list()
    data[target].append({"text": point_text, "author": author})
    save_data(data)

    await update_pinned_message(context)

async def unpin_old_message(context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    if data["pinned_message_id"]:
        try:
            await context.bot.unpin_chat_message(config.CHAT_ID, data["pinned_message_id"])
            data["pinned_message_id"] = None
            save_data(data)
        except:
            pass

async def rollover_agenda(context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    data["today"] = data["tomorrow"]
    data["tomorrow"] = []
    save_data(data)

async def ensure_initial_agenda(app):
    data = load_data()
    if not data["tomorrow"]:
        for topic in FIXED_TOPICS:
            data["tomorrow"].append({"text": topic, "author": "система"})
        save_data(data)
    async with app.bot:
        await update_pinned_message(app)