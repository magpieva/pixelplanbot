import logging

import httpx

logger = logging.getLogger(__name__)

URL = "https://wttr.in/Mogilev?0T&lang=ru&m"


async def fetch_weather() -> str:
    async with httpx.AsyncClient() as client:
        resp = await client.get(URL, timeout=15)
        resp.raise_for_status()
        return resp.text.strip()
