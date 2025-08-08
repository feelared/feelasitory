from telegram.ext import ApplicationBuilder, MessageHandler, filters
from agenda_manager import handle_message, ensure_initial_agenda
from scheduler import setup_scheduler
import config

def main():
    app = ApplicationBuilder().token(config.BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))

    # Автозапуск создания первой повестки
    app.post_init = ensure_initial_agenda

    setup_scheduler(app)
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()