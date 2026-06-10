import logging

from telegram import Update
from telegram.ext import Application

from config import BOT_TOKEN, LOG_LEVEL
from handlers import button_handler, echo_handler, events_handler, set_chat_handler, start_handler


def main() -> None:
    logging.basicConfig(
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        level=LOG_LEVEL,
    )

    if not BOT_TOKEN:
        logging.error("BOT_TOKEN не задан. Скопируй .env.example → .env и укажи токен.")
        return

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(start_handler)
    app.add_handler(events_handler)
    app.add_handler(set_chat_handler)
    app.add_handler(button_handler)
    app.add_handler(echo_handler)

    logging.info("Бот запущен...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
