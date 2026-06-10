import hashlib
import logging
from datetime import datetime

from dateutil.tz import gettz
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import CallbackContext

from config import ICS_URL, NOTIFICATION_MINUTES
from utils.google_calendar import _to_datetime, get_events_in_range, get_today_events
from utils.storage import load_completed, mark_completed
from utils.weather import fetch_weather

logger = logging.getLogger(__name__)

TZ_MSK = gettz("Europe/Moscow")


def format_event(event):
    dtstart = event.get("DTSTART").dt
    dtend = event.get("DTEND").dt
    summary = str(event.get("SUMMARY", "Без названия"))
    location = str(event.get("LOCATION", ""))
    description = str(event.get("DESCRIPTION", ""))

    if isinstance(dtstart, datetime):
        start_str = dtstart.astimezone(TZ_MSK).strftime("%d.%m %H:%M")
        end_str = dtend.astimezone(TZ_MSK).strftime("%H:%M")
    else:
        start_str = dtstart.isoformat()
        end_str = dtend.isoformat()

    lines = [f"📌 *{summary}*"]
    lines.append(f"🕐 {start_str} — {end_str}")
    if location:
        lines.append(f"📍 {location}")
    if description:
        lines.append(f"📝 {description[:200]}")

    return "\n".join(lines)


async def list_events(context: CallbackContext, chat_id: int):
    if not ICS_URL:
        await context.bot.send_message(chat_id=chat_id, text="❌ ICS_URL не задан.")
        return

    try:
        events = get_events_in_range(ICS_URL, minutes_ahead=NOTIFICATION_MINUTES)
    except Exception as e:
        await context.bot.send_message(chat_id=chat_id, text=f"❌ Ошибка: {e}")
        return

    if not events:
        await context.bot.send_message(chat_id=chat_id, text="✅ В ближайшее время событий нет.")
        return

    completed = load_completed()
    sent = 0

    for vevent in events:
        uid = str(vevent.get("UID", ""))
        dtstart = _to_datetime(vevent.get("DTSTART").dt)
        dtstart_iso = dtstart.isoformat()
        key = f"{uid}|{dtstart_iso}"

        if key in completed:
            continue

        token = hashlib.md5(key.encode()).hexdigest()[:12]
        context.bot_data[f"_ev_{token}"] = key

        keyboard = [[
            InlineKeyboardButton("✅ Сделано", callback_data=f"d_{token}"),
            InlineKeyboardButton("⏳ Отложить", callback_data=f"s_{token}"),
        ]]

        await context.bot.send_message(
            chat_id=chat_id,
            text=format_event(vevent),
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )
        sent += 1

    if sent == 0:
        await context.bot.send_message(chat_id=chat_id, text="✅ Все события выполнены!")


async def send_morning_events(context: CallbackContext):
    if not ICS_URL:
        return

    chat_id = context.bot_data.get("chat_id")
    if not chat_id:
        return

    try:
        events = get_today_events(ICS_URL)
    except Exception as e:
        logger.error("Ошибка получения событий на сегодня: %s", e)
        return

    if not events:
        await context.bot.send_message(
            chat_id=chat_id,
            text="🌅 Доброе утро! На сегодня событий нет.",
        )
        return

    lines = ["🌅 *Доброе утро!* Сегодня в планах:\n"]
    for event in events:
        lines.append(format_event(event))
        lines.append("")

    await context.bot.send_message(
        chat_id=chat_id,
        text="\n".join(lines),
        parse_mode="Markdown",
    )


async def send_weather_to(bot, chat_id: int):
    try:
        weather = await fetch_weather()
    except Exception as e:
        logger.error("Ошибка получения погоды: %s", e)
        await bot.send_message(chat_id=chat_id, text="❌ Не удалось получить прогноз погоды.")
        return

    await bot.send_message(chat_id=chat_id, text=weather)


async def send_weather_report(context: CallbackContext):
    chat_id = context.bot_data.get("chat_id")
    if not chat_id:
        return
    await send_weather_to(context.bot, chat_id)
