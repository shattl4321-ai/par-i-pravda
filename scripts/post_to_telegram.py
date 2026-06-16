import json
import os
import sys
from pathlib import Path
import requests


EXCLUDED_JSON_PATTERNS = ('config.json', 'prompts', 'suggestions')


def get_latest_json(folder: Path):
    """Возвращает самый свежий JSON-файл в папке (исключая конфиги и промпты)."""
    json_files = [
        f for f in folder.iterdir()
        if f.is_file()
        and f.suffix.lower() == '.json'
        and not any(p in f.name.lower() for p in EXCLUDED_JSON_PATTERNS)
    ]
    if not json_files:
        return None
    return max(json_files, key=lambda f: f.stat().st_mtime)


def get_latest_image(folder: Path):
    """Возвращает самую свежую картинку в папке."""
    exts = {'.jpg', '.jpeg', '.png', '.jfif', '.gif', '.webp', '.bmp'}
    images = [
        f for f in folder.iterdir()
        if f.is_file() and f.suffix.lower() in exts
    ]
    if not images:
        return None
    return max(images, key=lambda f: f.stat().st_mtime)


def markdown_to_html(md_text: str) -> str:
    """Конвертирует Markdown-разметку в HTML для Telegram."""
    import re
    html = md_text
    # Жирный: **текст** → <b>текст</b>
    html = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', html)
    # Курсив: *текст* → <i>текст</i> (но не внутри **)
    html = re.sub(r'(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)', r'<i>\1</i>', html)
    return html


def build_text(data: dict) -> str:
    """Собирает текст поста из JSON для Telegram (HTML-разметка)."""
    title = data.get('title', 'Без названия')
    lines = []
    lines.append(f"<b>{title}</b>\n")

    # Формат 1: content (массив блоков)
    content_blocks = data.get('content', [])
    if content_blocks:
        for block in content_blocks:
            block_type = block.get('type', 'text')
            block_content = block.get('content', '')
            if block_content:
                html_content = markdown_to_html(block_content)
                lines.append(html_content)
                lines.append("")
        # Хештеги из последнего блока
        last_block = content_blocks[-1] if content_blocks else {}
        last_content = last_block.get('content', '')
        if '#' in last_content:
            import re
            hashtags = re.findall(r'#\w+', last_content)
            if hashtags:
                lines.append(' '.join(hashtags))
        return '\n'.join(lines)

    # Формат 2: platforms.telegram.sections
    tg = data.get('platforms', {}).get('telegram', {})
    hashtags = tg.get('hashtags', [])
    sections = tg.get('sections', [])
    cta = tg.get('cta', '')

    for sec in sections:
        sec_type = sec.get('type', 'text')
        content = sec.get('content', '')
        items = sec.get('items', [])

        if sec_type == 'text' and content:
            lines.append(content)
            lines.append("")
        elif sec_type == 'bullet_list' and items:
            for item in items:
                lines.append(f"• {item}")
            lines.append("")
        elif sec_type == 'numbered_list' and items:
            for i, item in enumerate(items, 1):
                lines.append(f"{i}. {item}")
            lines.append("")
        else:
            heading = sec.get('heading', '')
            body = sec.get('body', '')
            if heading:
                lines.append(f"<b>{heading}</b>")
            if body:
                lines.append(body)
            lines.append("")

    if cta:
        lines.append(f"<i>{cta}</i>\n")

    if hashtags:
        tag_line = ' '.join(hashtags)
        lines.append(tag_line)

    return '\n'.join(lines)


def send_message(token: str, chat_id: str, text: str):
    """Отправляет текстовое сообщение через Telegram Bot API."""
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML"
    }
    return requests.post(url, json=payload, timeout=30)


def send_photo(token: str, chat_id: str, photo_path: Path, caption: str = ""):
    """Отправляет фото с подписью через Telegram Bot API."""
    url = f"https://api.telegram.org/bot{token}/sendPhoto"
    with open(photo_path, 'rb') as f:
        files = {'photo': f}
        data = {
            "chat_id": chat_id,
            "parse_mode": "HTML"
        }
        if caption:
            data["caption"] = caption
        return requests.post(url, files=files, data=data, timeout=30)


def main():
    script_dir = Path(__file__).resolve().parent
    config_path = script_dir / "config.json"

    if not config_path.exists():
        print(f"[ОШИБКА] Не найден config.json по пути {config_path}")
        print("Создайте его по шаблону из README.md")
        sys.exit(1)

    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)

    token = config.get('bot_token', '').strip()
    chat_id = config.get('chat_id', '').strip()

    if not token or token == 'ВАШ_ТОКЕН_ЗДЕСЬ':
        print("[ОШИБКА] bot_token не указан в config.json")
        sys.exit(1)
    if not chat_id or chat_id == 'ВАШ_CHAT_ID_ЗДЕСЬ':
        print("[ОШИБКА] chat_id не указан в config.json")
        sys.exit(1)

    # Определяем папку с постами
    posts_folder_raw = config.get('posts_folder', '../Posts')
    posts_folder = (script_dir / posts_folder_raw).resolve()

    if not posts_folder.exists():
        print(f"[ОШИБКА] Папка постов не найдена: {posts_folder}")
        sys.exit(1)

    latest_json = get_latest_json(posts_folder)
    if not latest_json:
        print(f"[ОШИБКА] В папке {posts_folder} нет JSON-файлов")
        sys.exit(1)

    print(f"[ФАЙЛ] Берём файл: {latest_json.name}")

    with open(latest_json, 'r', encoding='utf-8') as f:
        data = json.load(f)

    text = build_text(data)
    latest_image = get_latest_image(posts_folder)

    if latest_image:
        print(f"[ФОТО] Найдена картинка: {latest_image.name}")

        if len(text) > 1024:
            # Длинный текст: фото с короткой подписью + текст отдельно
            short_caption = f"<b>{data.get('title', 'Без названия')}</b>"
            print("[ИНФО] Текст длинный (>1024). Отправляем фото + отдельное сообщение.")
            r1 = send_photo(token, chat_id, latest_image, short_caption)
            if r1.status_code != 200:
                print(f"[ОШИБКА] Не удалось отправить фото: {r1.status_code}")
                try:
                    print(r1.json())
                except Exception:
                    print(r1.text)
                sys.exit(1)
            r = send_message(token, chat_id, text)
        else:
            # Короткий текст: фото с полным текстом в caption
            print("[ИНФО] Текст короткий. Отправляем фото с подписью.")
            r = send_photo(token, chat_id, latest_image, text)
    else:
        print("[ТЕКСТ] Картинка не найдена, отправляем только текст")
        r = send_message(token, chat_id, text)

    if r.status_code == 200:
        print("[УСПЕХ] Пост успешно отправлен в Telegram!")
    else:
        print(f"[ОШИБКА] Telegram API вернул код: {r.status_code}")
        try:
            err = r.json()
            print(err)
        except Exception:
            print(r.text)
        sys.exit(1)


if __name__ == "__main__":
    main()
