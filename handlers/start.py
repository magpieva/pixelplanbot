from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import CommandHandler, ContextTypes


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    keyboard = [
        [InlineKeyboardButton("📅 Ближайшие события", callback_data="events")],
        [InlineKeyboardButton("🌤 Погода в Могилёве", callback_data="weather")],
        [InlineKeyboardButton("📍 Этот чат для уведомлений", callback_data="set_chat")],
    ]
    await update.message.reply_text(
        f"Привет, {user.first_name}!\n\n"
        "Я бот для уведомлений из Google Календаря.\n"
        "Я буду присылать сюда напоминания о ближайших событиях.\n\n"
        "Кнопки ниже:",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


start_handler = CommandHandler("start", start)
