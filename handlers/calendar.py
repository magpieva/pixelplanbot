from telegram import Update
from telegram.ext import CallbackQueryHandler, CommandHandler, ContextTypes

from config import ADMIN_ID
from utils.notifier import list_events, send_weather_to
from utils.storage import mark_completed


async def events(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ Нет доступа.")
        return
    await list_events(context, update.effective_chat.id)


async def set_chat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ Нет доступа.")
        return
    context.bot_data["chat_id"] = update.effective_chat.id
    await update.message.reply_text("✅ Этот чат установлен для уведомлений.")


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    if query.from_user.id != ADMIN_ID:
        return

    data = query.data

    if data == "events":
        await list_events(context, query.message.chat_id)
    elif data == "weather":
        await query.edit_message_text("⏳ Получаю погоду...")
        await send_weather_to(context.bot, query.message.chat_id)
    elif data == "set_chat":
        context.bot_data["chat_id"] = query.message.chat_id
        await query.edit_message_text("✅ Этот чат установлен для уведомлений.")
    elif data.startswith("d_") or data.startswith("s_"):
        token = data[2:]
        key = context.bot_data.pop(f"_ev_{token}", None)

        if not key:
            await query.edit_message_text("❌ Событие устарело. Запроси заново.")
            return

        if data.startswith("d_"):
            uid, dtstart_iso = key.split("|", 1)
            mark_completed(uid, dtstart_iso)
            await query.edit_message_text("✅ Отмечено как сделанное!")
        else:
            await query.edit_message_text("⏳ Отложено до следующего запроса.")


events_handler = CommandHandler("events", events)
set_chat_handler = CommandHandler("set_chat", set_chat)
button_handler = CallbackQueryHandler(button_callback)
