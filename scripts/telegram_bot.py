"""
telegram_bot.py
Telegram-бот для управления каналом «Пар и правда».
Работает через long-polling (getUpdates).

Команды:
    /start     — приветствие
    /help      — список команд
    /publish   — превью последнего поста + кнопка подтверждения публикации
    /approve   — одобрить пост по имени (например, /approve 2026-06-15-banya-post.json)
    /list      — список готовых постов
    /status    — проверка соединения с каналом
    /preview   — показать текст последнего поста (без публикации)

Workflow:
    1. /publish → бот присылает превью + кнопка "✅ Опубликовать"
    2. Нажимаешь кнопку → пост уходит в канал

Использование:
    python telegram_bot.py

Для PythonAnywhere:
    1. Загрузить файлы проекта
    2. Установить зависимость: pip install requests
    3. Запустить: python telegram_bot.py
    4. (Опционально) настроить Always-on task
"""

import json
import os
import sys
import time
import re
from pathlib import Path

import requests


# ─── Конфигурация ──────────────────────────────────────────────────────────

SCRIPT_DIR = Path(__file__).resolve().parent
CONFIG_PATH = SCRIPT_DIR / "config.json"
POSTS_FOLDER = (SCRIPT_DIR / ".." / "Posts").resolve()

EXCLUDED_JSON = ('config.json', 'prompts', 'suggestions', 'review')


def load_config() -> dict:
    """Загружает config.json."""
    if not CONFIG_PATH.exists():
        print(f"[ERROR] config.json не найден: {CONFIG_PATH}")
        sys.exit(1)
    with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


config = load_config()
BOT_TOKEN = config.get('bot_token', '').strip()
CHAT_ID = config.get('chat_id', '').strip()

if not BOT_TOKEN or BOT_TOKEN == 'ВАШ_ТОКЕН_ЗДЕСЬ':
    print("[ERROR] bot_token не указан в config.json")
    sys.exit(1)
if not CHAT_ID or CHAT_ID == 'ВАШ_CHAT_ID_ЗДЕСЬ':
    print("[ERROR] chat_id не указан в config.json")
    sys.exit(1)

API_BASE = f"https://api.telegram.org/bot{BOT_TOKEN}"

# Хранилище состояний: user_id -> pending_post_data
PENDING_POSTS = {}


# ─── Утилиты для работы с постами ──────────────────────────────────────────

def get_latest_json(folder: Path):
    """Самый свежий JSON (исключая конфиги и промпты)."""
    files = [
        f for f in folder.iterdir()
        if f.is_file() and f.suffix.lower() == '.json'
        and not any(p in f.name.lower() for p in EXCLUDED_JSON)
    ]
    return max(files, key=lambda f: f.stat().st_mtime) if files else None


def get_latest_image(folder: Path):
    """Самая свежая картинка."""
    exts = {'.jpg', '.jpeg', '.png', '.jfif', '.gif', '.webp', '.bmp'}
    images = [f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in exts]
    return max(images, key=lambda f: f.stat().st_mtime) if images else None


def build_tg_text(data: dict) -> str:
    """Собирает текст поста из JSON для Telegram (HTML)."""
    tg = data.get('platforms', {}).get('telegram', {})
    title = data.get('title', 'Без названия')
    hashtags = data.get('hashtags', [])
    sections = tg.get('sections', [])
    cta = tg.get('cta', '')

    lines = [f"<b>{title}</b>\n"]
    for sec in sections:
        h = sec.get('heading', '')
        b = sec.get('body', '')
        if h:
            lines.append(f"<b>{h}</b>")
        if b:
            lines.append(b)
        lines.append("")
    if cta:
        lines.append(f"<i>{cta}</i>\n")
    if hashtags:
        lines.append(' '.join(f'#{tag}' for tag in hashtags))
    return '\n'.join(lines)


def list_posts() -> list:
    """Список готовых постов (JSON-файлов)."""
    if not POSTS_FOLDER.exists():
        return []
    files = [
        f for f in POSTS_FOLDER.iterdir()
        if f.is_file() and f.suffix.lower() == '.json'
        and not any(p in f.name.lower() for p in EXCLUDED_JSON)
    ]
    files.sort(key=lambda f: f.stat().st_mtime, reverse=True)
    return files


# ─── Отправка в Telegram ────────────────────────────────────────────────────

def tg_api(method: str, payload: dict = None, files: dict = None, timeout: int = 60):
    """Универсальный вызов Telegram Bot API."""
    url = f"{API_BASE}/{method}"
    try:
        if files:
            r = requests.post(url, data=payload, files=files, timeout=timeout)
        else:
            r = requests.post(url, json=payload, timeout=timeout)
        return r.json()
    except Exception as e:
        return {"ok": False, "description": str(e)}


def send_message(chat_id: str, text: str, parse_mode: str = "HTML"):
    return tg_api("sendMessage", {"chat_id": chat_id, "text": text, "parse_mode": parse_mode})


def send_photo(chat_id: str, photo_path: Path, caption: str = ""):
    url = f"{API_BASE}/sendPhoto"
    with open(photo_path, 'rb') as f:
        files = {'photo': f}
        data = {"chat_id": chat_id, "parse_mode": "HTML"}
        if caption:
            data["caption"] = caption
        try:
            r = requests.post(url, files=files, data=data, timeout=60)
            return r.json()
        except Exception as e:
            return {"ok": False, "description": str(e)}


def send_photo_with_keyboard(chat_id: str, photo_path: Path, caption: str, callback_data: str):
    """Отправляет фото с inline-кнопкой."""
    url = f"{API_BASE}/sendPhoto"

    keyboard = {
        "inline_keyboard": [
            [{"text": "✅ Опубликовать", "callback_data": callback_data}]
        ]
    }

    with open(photo_path, 'rb') as f:
        files = {'photo': f}
        data = {
            "chat_id": chat_id,
            "parse_mode": "HTML",
            "caption": caption,
            "reply_markup": json.dumps(keyboard)
        }
        try:
            r = requests.post(url, files=files, data=data, timeout=60)
            return r.json()
        except Exception as e:
            return {"ok": False, "description": str(e)}


def send_message_with_keyboard(chat_id: str, text: str, callback_data: str):
    """Отправляет сообщение с inline-кнопкой."""
    keyboard = {
        "inline_keyboard": [
            [{"text": "✅ Опубликовать", "callback_data": callback_data}]
        ]
    }

    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "reply_markup": json.dumps(keyboard)
    }
    return tg_api("sendMessage", payload)


# ─── Команды бота ────────────────────────────────────────────────────────────

def cmd_publish(chat_id: str, auto_approve: bool = False) -> str:
    """Показать превью последнего поста + кнопка подтверждения (или сразу опубликовать).

    Args:
        chat_id: ID чата пользователя
        auto_approve: Если True — сразу публикует (для команды /approve)
    """
    latest_json = get_latest_json(POSTS_FOLDER)
    if not latest_json:
        return "❌ В папке Posts нет готовых постов (JSON-файлов)."

    with open(latest_json, 'r', encoding='utf-8') as f:
        data = json.load(f)

    text = build_tg_text(data)
    latest_image = get_latest_image(POSTS_FOLDER)
    title = data.get('title', 'Без названия')

    # Callback data для кнопки (максимум 64 байта!)
    # Используем сокращённый slug вместо полного имени
    slug = latest_json.stem.replace('-post', '')
    callback_data = f"pub:{slug}"  # pub:2026-06-15-ne-srochno...

    if auto_approve:
        # Сразу публикуем (для /approve)
        return do_publish(chat_id, latest_json, latest_image, text, title)

    # Показываем превью с кнопкой
    preview_text = f"👁️ <b>Превью поста</b>\n📄 {latest_json.name}\n\n{text[:800]}{'...' if len(text) > 800 else ''}"

    if latest_image:
        # Отправляем картинку с кнопкой
        result = send_photo_with_keyboard(chat_id, latest_image, preview_text, callback_data)
        if result.get('ok'):
            # Сохраняем ожидающий пост
            PENDING_POSTS[chat_id] = {
                'json_file': latest_json,
                'image_file': latest_image,
                'text': text,
                'title': title
            }
            return f"📬 Превью отправлено! Нажми '✅ Опубликовать', чтобы опубликовать в канал."
        else:
            return f"❌ Ошибка отправки превью: {result.get('description', 'unknown')}"
    else:
        # Картинки нет — отправляем текст с кнопкой
        result = send_message_with_keyboard(chat_id, preview_text, callback_data)
        if result.get('ok'):
            PENDING_POSTS[chat_id] = {
                'json_file': latest_json,
                'image_file': None,
                'text': text,
                'title': title
            }
            return f"📬 Превью отправлено! Нажми '✅ Опубликовать', чтобы опубликовать в канал."
        else:
            return f"❌ Ошибка отправки превью: {result.get('description', 'unknown')}"


def do_publish(chat_id: str, json_file: Path, image_file: Path, text: str, title: str) -> str:
    """Фактическая публикация поста в канал (используется внутри cmd_publish и cmd_approve)."""
    # Логирование для отладки
    log_msg = f"[do_publish] Длина текста: {len(text)}, caption: {min(len(text), 1024)} символов"
    print(log_msg)

    if image_file:
        # Проверяем длину caption (лимит Telegram — 1024 символа)
        caption = text if len(text) <= 1024 else f"<b>{title}</b>"
        print(f"[do_publish] Отправляю фото с caption (длина: {len(caption)})")

        r1 = send_photo(CHAT_ID, image_file, caption)
        print(f"[do_publish] Результат: {r1}")
        if not r1.get('ok'):
            return f"❌ Ошибка отправки фото: {r1.get('description', 'unknown')}"

        # Если текст длинный — отправляем отдельным сообщением
        if len(text) > 1024:
            r2 = send_message(CHAT_ID, text)
            if not r2.get('ok'):
                return f"⚠️ Фото отправлено, но текст не удалось: {r2.get('description', 'unknown')}"

        return f"✅ Пост опубликован!\n📄 {json_file.name}\n🖼️ {image_file.name}"
    else:
        r = send_message(CHAT_ID, text)
        if not r.get('ok'):
            return f"❌ Ошибка публикации: {r.get('description', 'unknown')}"
        return f"✅ Пост опубликован (без картинки)!\n📄 {json_file.name}"


def cmd_approve(chat_id: str, filename: str = None) -> str:
    """Одобрить и опубликовать пост по имени файла.

    Args:
        chat_id: ID чата пользователя
        filename: Имя файла поста (опционально, если нет — берётся последний)
    """
    if filename:
        # Ищем конкретный файл
        json_file = POSTS_FOLDER / filename
        if not json_file.exists():
            return f"❌ Файл {filename} не найден в папке Posts."

        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Ищем картинку с тем же slug
        slug = json_file.stem.replace('-post', '').replace('-json', '')
        image_file = None
        for ext in ['.jpg', '.jpeg', '.png', '.jfif', '.webp']:
            candidate = POSTS_FOLDER / f"{slug}{ext}"
            if candidate.exists():
                image_file = candidate
                break

        text = build_tg_text(data)
        title = data.get('title', 'Без названия')
        return do_publish(chat_id, json_file, image_file, text, title)
    else:
        # Публикуем последний пост
        return cmd_publish(chat_id, auto_approve=True)


def cmd_list() -> str:
    """Список готовых постов."""
    posts = list_posts()
    if not posts:
        return "❌ В папке Posts нет готовых постов."

    lines = ["📋 <b>Готовые посты</b> (свежие сверху):\n"]
    for i, f in enumerate(posts[:10], 1):
        # Пытаемся прочитать заголовок
        try:
            with open(f, 'r', encoding='utf-8') as fh:
                d = json.load(fh)
            title = d.get('title', 'Без названия')
        except Exception:
            title = 'Ошибка чтения'
        lines.append(f"{i}. <code>{f.name}</code>\n   {title}")
    return '\n'.join(lines)


def cmd_preview() -> str:
    """Показать текст последнего поста (без публикации)."""
    latest_json = get_latest_json(POSTS_FOLDER)
    if not latest_json:
        return "❌ В папке Posts нет готовых постов."

    with open(latest_json, 'r', encoding='utf-8') as f:
        data = json.load(f)

    text = build_tg_text(data)
    title = data.get('title', 'Без названия')
    return f"👁️ <b>Превью последнего поста</b>\n📄 {latest_json.name}\n\n{text[:800]}..."


def cmd_status() -> str:
    """Проверка соединения."""
    me = tg_api("getMe")
    if not me.get('ok'):
        return f"❌ Бот не может подключиться к Telegram API: {me.get('description', 'unknown')}"

    bot_name = me['result'].get('username', 'unknown')

    # Проверяем, можем ли отправить в канал
    test = send_message(CHAT_ID, "🔧 Тестовое сообщение — проверка соединения")
    if test.get('ok'):
        # Удаляем тестовое сообщение
        msg_id = test['result'].get('message_id')
        if msg_id:
            tg_api("deleteMessage", {"chat_id": CHAT_ID, "message_id": msg_id})
        return f"✅ Всё работает!\n🤖 Бот: @{bot_name}\n📢 Канал: {CHAT_ID}\n📁 Постов: {len(list_posts())}"
    else:
        return f"⚠️ Бот работает (@{bot_name}), но нет доступа к каналу:\n{test.get('description', 'unknown')}\n\nУбедись, что бот добавлен администратором в канал."


# ─── Главный цикл (polling) ────────────────────────────────────────────────

def process_callback(update: dict):
    """Обрабатывает нажатие inline-кнопки (callback_query)."""
    callback = update.get('callback_query', {})
    if not callback:
        return

    callback_id = callback.get('id')
    chat_id = str(callback.get('from', {}).get('id', ''))
    data = callback.get('data', '')
    message = callback.get('message', {})
    msg_chat_id = str(message.get('chat', {}).get('id', ''))

    # callback_data вида "pub:slug" (сокращено до 64 байт)
    if data.startswith('pub:'):
        slug = data.replace('pub:', '')
        # Восстанавливаем полное имя файла
        filename = f"{slug}-post.json"
        json_file = POSTS_FOLDER / filename

        if not json_file.exists():
            answer = {"callback_query_id": callback_id, "text": "❌ Файл поста не найден", "show_alert": True}
            tg_api("answerCallbackQuery", answer)
            return

        # Загружаем пост
        with open(json_file, 'r', encoding='utf-8') as f:
            post_data = json.load(f)

        # Ищем картинку
        slug = json_file.stem.replace('-post', '').replace('-json', '')
        image_file = None
        for ext in ['.jpg', '.jpeg', '.png', '.jfif', '.webp']:
            candidate = POSTS_FOLDER / f"{slug}{ext}"
            if candidate.exists():
                image_file = candidate
                break

        text = build_tg_text(post_data)
        title = post_data.get('title', 'Без названия')

        # Публикуем
        result = do_publish(chat_id, json_file, image_file, text, title)

        # Отвечаем на callback
        answer = {"callback_query_id": callback_id, "text": result.split('\n')[0], "show_alert": False}
        tg_api("answerCallbackQuery", answer)

        # Редактируем сообщение с кнопкой (убираем кнопку, добавляем статус)
        if result.startswith('✅'):
            edit_text = f"✅ Опубликовано!\n📄 {filename}"
        else:
            edit_text = f"❌ Ошибка: {result}"

        tg_api("editMessageText", {
            "chat_id": msg_chat_id,
            "message_id": message.get('message_id'),
            "text": edit_text
        })


def process_update(update: dict):
    """Обрабатывает одно обновление от Telegram."""
    # Сначала проверяем callback_query (нажатие кнопок)
    if 'callback_query' in update:
        process_callback(update)
        return

    message = update.get('message', {})
    if not message:
        return

    chat = message.get('chat', {})
    chat_id = str(chat.get('id', ''))
    text = message.get('text', '') or ''
    user = message.get('from', {}).get('first_name', 'Друг')

    # Отвечаем только на команды
    if not text.startswith('/'):
        return

    cmd = text.split()[0].lower()
    args = text.split()[1:] if len(text.split()) > 1 else []

    if cmd == '/start':
        send_message(chat_id,
            f"👋 Привет, {user}!\n\n"
            f"Я бот канала «Пар и правда».\n"
            f"Пиши /help чтобы узнать, что я умею.")

    elif cmd == '/help':
        send_message(chat_id,
            "📖 <b>Команды</b>\n\n"
            "<code>/publish</code> — превью + кнопка подтверждения\n"
            "<code>/approve [файл]</code> — одобрить и опубликовать пост\n"
            "<code>/list</code> — список готовых постов\n"
            "<code>/preview</code> — посмотреть текст последнего поста\n"
            "<code>/status</code> — проверить соединение\n"
            "<code>/help</code> — эта справка\n\n"
            "💡 Совет: /publish показывает превью, а /approve сразу публикует.")

    elif cmd == '/publish':
        result = cmd_publish(chat_id)
        send_message(chat_id, result)

    elif cmd == '/approve':
        filename = args[0] if args else None
        result = cmd_approve(chat_id, filename)
        send_message(chat_id, result)

    elif cmd == '/list':
        result = cmd_list()
        send_message(chat_id, result)

    elif cmd == '/preview':
        result = cmd_preview()
        send_message(chat_id, result)

    elif cmd == '/status':
        result = cmd_status()
        send_message(chat_id, result)

    else:
        send_message(chat_id, f"❓ Неизвестная команда: {cmd}\nПиши /help для списка команд.")


def main():
    print("=" * 50)
    print("Telegram Bot «Пар и правда»")
    print("=" * 50)
    print(f"Папка постов: {POSTS_FOLDER}")
    print(f"Канал:      {CHAT_ID}")
    print("=" * 50)
    print("Запускаю polling... (Ctrl+C для остановки)")
    print("")

    offset = 0
    while True:
        try:
            url = f"{API_BASE}/getUpdates"
            payload = {"offset": offset, "limit": 10, "timeout": 30}
            r = requests.post(url, json=payload, timeout=35)
            data = r.json()

            if not data.get('ok'):
                print(f"[ERROR] getUpdates: {data}")
                time.sleep(5)
                continue

            updates = data.get('result', [])
            for update in updates:
                offset = max(offset, update['update_id'] + 1)
                process_update(update)

        except KeyboardInterrupt:
            print("\n[STOP] Бот остановлен пользователем.")
            break
        except Exception as e:
            print(f"[ERROR] {e}")
            time.sleep(5)


if __name__ == "__main__":
    main()
