import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env")

RUTA_LOGS = BASE_DIR / "logs" / "log_realm.txt"
RUTA_LOG_ENLACES = BASE_DIR / "logs" / "log_enlaces.txt"

TOKEN = os.getenv("TOKEN")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
MODELO_IA = os.getenv("MODELO_IA", "deepseek-flash")
