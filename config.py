import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
ADMIN_ID: int = int(os.getenv("ADMIN_ID", "0"))
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

ICS_URL: str = os.getenv("ICS_URL", "")
NOTIFICATION_MINUTES: int = int(os.getenv("NOTIFICATION_MINUTES", "30"))
CHECK_INTERVAL: int = int(os.getenv("CHECK_INTERVAL", "300"))
