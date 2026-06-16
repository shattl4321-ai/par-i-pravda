"""Инструменты и команды демо-скилла."""

import random

CITIES = {
    "москва": "+18°C, облачно",
    "петербург": "+12°C, дождь",
    "новосибирск": "+22°C, солнечно",
}

def hello_command():
    """Команда /hello — просто приветствие."""
    return "Привет из настоящего Claude Code skill! 🎉"

async def get_weather(city: str) -> dict:
    """Инструмент: возвращает погоду по названию города.

    Args:
        city: Название города на русском или английском.

    Returns:
        dict: {"city": ..., "temperature": ..., "condition": ...}
    """
    normalized = city.lower().strip()
    weather = CITIES.get(normalized, f"+{random.randint(10, 25)}°C, переменная облачность")

    return {
        "city": city,
        "temperature": weather.split(",")[0].strip(),
        "condition": weather.split(",")[1].strip() if "," in weather else "неизвестно",
    }
