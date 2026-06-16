"""
generate_image.py
Генерирует изображение через Hugging Face Inference API (бесплатно).

Сервис: https://huggingface.co/
- Бесплатный токен (создаётся за 1 минуту)
- ~100 запросов в день бесплатно
- Модель: FLUX.1-schnell (быстрая и качественная)

Использование:
    python generate_image.py
    python generate_image.py --file "Posts/2026-06-06-juniper-whisk-image-prompts.md"
    python generate_image.py --prompt "A cat in a banya" --output "Posts/cat.png"

Настройка:
    1. Зарегистрируйся на https://huggingface.co/
    2. Зайди в Settings → Access Tokens
    3. Создай токен с правами "Inference Providers"
    4. Добавь в config.json: "hf_token": "hf_XXXXX..."
"""

import argparse
import json
import sys
import urllib.request
import urllib.parse
import urllib.error
import base64
from pathlib import Path

# Импортируем huggingface_hub
try:
    from huggingface_hub import InferenceClient
except ImportError:
    print("[ОШИБКА] Библиотека huggingface_hub не установлена")
    print("Установи: pip install huggingface_hub")
    sys.exit(1)


def load_config() -> dict:
    """Загружает config.json из той же папки, что и скрипт."""
    script_dir = Path(__file__).parent
    config_path = script_dir / "config.json"
    if not config_path.exists():
        print("[ОШИБКА] config.json не найден")
        sys.exit(1)
    return json.loads(config_path.read_text(encoding="utf-8"))


def fetch_image_huggingface(prompt: str, output_path: str, api_key: str, width: int = 1024, height: int = 1024) -> bool:
    """Генерирует изображение через Hugging Face Inference API.

    Args:
        prompt: Текст промпта (на английском для лучшего качества)
        output_path: Путь для сохранения изображения
        api_key: HF токен
        width: Ширина изображения (по умолчанию 1024)
        height: Высота изображения (по умолчанию 1024)

    Returns:
        True если успешно, False иначе
    """
    print(f"[Hugging Face] Генерация через FLUX.1-schnell...")
    print(f"[Hugging Face] Промпт: {prompt[:60]}...")
    print(f"[Hugging Face] Размер: {width}x{height}")

    try:
        client = InferenceClient(api_key=api_key)

        # Генерируем изображение
        image = client.text_to_image(
            prompt,
            model="black-forest-labs/FLUX.1-schnell",
            width=width,
            height=height
        )

        # Сохраняем
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        image.save(output_file)

        print(f"[Hugging Face] OK. Картинка сохранена: {output_path}")
        return True

    except Exception as e:
        error_msg = str(e)
        print(f"[Hugging Face] Ошибка: {error_msg}")

        if "Invalid credentials" in error_msg or "401" in error_msg:
            print("[Hugging Face] Неверный токен. Проверь hf_token в config.json")
        elif "quota" in error_msg.lower() or "429" in error_msg:
            print("[Hugging Face] Лимит исчерпан. Попробуй завтра или используй другой токен")
        elif "content" in error_msg.lower():
            print("[Hugging Face] Промпт содержит запрещённые слова. Попробуй упростить")

        return False


def fetch_image_pollinations(prompt: str, output_path: str, width: int = 1024, height: int = 1024, seed: int = None) -> bool:
    """Генерирует изображение через Pollinations AI (резервный вариант).

    Args:
        prompt: Текст промпта (на английском для лучшего качества)
        output_path: Путь для сохранения изображения
        width: Ширина изображения (по умолчанию 1024)
        height: Высота изображения (по умолчанию 1024)
        seed: Seed для воспроизводимости (случайный, если не указан)

    Returns:
        True если успешно, False иначе
    """
    import random
    if seed is None:
        seed = random.randint(1, 1000000)

    # Кодируем промпт для URL
    encoded_prompt = urllib.parse.quote(prompt)

    # Формируем URL с параметрами
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"
    params = {
        "width": width,
        "height": height,
        "seed": seed,
        "model": "flux",
        "nologo": "true"
    }
    query_string = urllib.parse.urlencode(params)
    full_url = f"{url}?{query_string}"

    print(f"[Pollinations AI] Генерация...")
    print(f"[Pollinations AI] Промпт: {prompt[:60]}...")
    print(f"[Pollinations AI] Размер: {width}x{height}, Seed: {seed}")

    try:
        req = urllib.request.Request(
            full_url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
        )

        with urllib.request.urlopen(req, timeout=120) as response:
            image_data = response.read()

        # Проверяем, что это действительно изображение (не ошибка)
        if len(image_data) < 1000:
            print(f"[Pollinations AI] Получен слишком маленький файл ({len(image_data)} байт)")
            print("Возможно, лимит исчерпан или промпт содержит запрещённые слова.")
            return False

        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_bytes(image_data)

        print(f"[Pollinations AI] OK. Картинка сохранена: {output_path} ({len(image_data)} байт)")
        return True

    except urllib.error.HTTPError as e:
        print(f"[Pollinations AI] HTTP {e.code}: {e.reason}")
        if e.code == 402:
            print("[Pollinations AI] Лимит исчерпан. Попробуй через несколько часов или завтра.")
        elif e.code == 429:
            print("[Pollinations AI] Слишком много запросов. Подожди 10-15 минут.")
        return False
    except urllib.error.URLError as e:
        print(f"[Pollinations AI] Ошибка соединения: {e.reason}")
        print("Проверь интернет-соединение.")
        return False
    except Exception as e:
        print(f"[Pollinations AI] Ошибка: {e}")
        return False


def read_prompt_from_file(file_path: str) -> str:
    """Ищет промпт на английском в markdown-файле.

    Поддерживает два формата:
    1. Старый: ## Промпт 1 / ## Промпт 2
    2. Новый: JSON внутри markdown (от image_prompt_writer)
    """
    content = Path(file_path).read_text(encoding="utf-8")

    # Сначала пробуем новый формат (JSON внутри markdown)
    if '"prompt_en":' in content:
        import re
        # Ищем все prompt_en в JSON
        prompts = re.findall(r'"prompt_en":\s*"([^"]+)"', content)
        if prompts:
            # Берём второй промпт (вариант 2 — термометр/деталь, safest choice)
            # Если есть только один — берём его
            prompt = prompts[1] if len(prompts) > 1 else prompts[0]
            # Очищаем от экранированных кавычек
            prompt = prompt.replace('\\"', '"')
            print(f"[INFO] Найден промпт в JSON-формате: {file_path}")
            print(f"[INFO] Используем вариант: {prompt[:60]}...")
            return prompt

    # Старый формат: Промпт 2 (Midjourney/Kandinsky)
    if "## Промпт 2" in content:
        parts = content.split("## Промпт 2")
        block = parts[1].split("##")[0]
        lines = block.splitlines()
        prompt_lines = []
        in_code = False
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("```"):
                if in_code:
                    break
                in_code = True
                continue
            if in_code:
                prompt_lines.append(line)
        prompt = "\n".join(prompt_lines).strip()
        if prompt:
            print(f"[INFO] Найден промпт в секции 'Промпт 2': {file_path}")
            return prompt

    # fallback: Промпт 1 (Bing)
    if "## Промпт 1" in content:
        parts = content.split("## Промпт 1")
        block = parts[1].split("##")[0]
        lines = block.splitlines()
        prompt_lines = []
        in_code = False
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("```"):
                if in_code:
                    break
                in_code = True
                continue
            if in_code:
                prompt_lines.append(line)
        prompt = "\n".join(prompt_lines).strip()
        if prompt:
            print(f"[INFO] Найден промпт в секции 'Промпт 1': {file_path}")
            return prompt

    print(f"[ОШИБКА] Не найден промпт в файле: {file_path}")
    return ""


def main():
    parser = argparse.ArgumentParser(
        description="Генерация изображений через Hugging Face API или Pollinations AI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры:
    python generate_image.py
    python generate_image.py --file "Posts/2026-06-06-juniper-whisk-image-prompts.md"
    python generate_image.py --prompt "A cat in a banya" --output "Posts/cat.png"
    python generate_image.py --prompt "Sunset" --width 1280 --height 720

Сервисы:
    --service auto        Hugging Face → Pollinations (по умолчанию)
    --service huggingface Только Hugging Face (нужен токен)
    --service pollinations Только Pollinations (без ключа, но есть лимит)
        """
    )
    parser.add_argument("--prompt", help="Текстовый промпт (на английском)")
    parser.add_argument("--file", help="Путь к .md файлу с промптами")
    parser.add_argument("--output", default="Posts/generated-image.png", help="Путь сохранения")
    parser.add_argument("--width", type=int, default=1024, help="Ширина (по умолчанию: 1024)")
    parser.add_argument("--height", type=int, default=1024, help="Высота (по умолчанию: 1024)")
    parser.add_argument("--seed", type=int, default=None, help="Seed для Pollinations")
    parser.add_argument(
        "--service",
        default="auto",
        choices=["auto", "huggingface", "pollinations"],
        help="Сервис для генерации"
    )

    args = parser.parse_args()
    config = load_config()

    # Определяем промпт
    if args.file:
        prompt = read_prompt_from_file(args.file)
        if not prompt:
            sys.exit(1)
    elif args.prompt:
        prompt = args.prompt
    else:
        prompt = (
            "Traditional Russian banya interior with wooden benches, gentle steam rising, "
            "warm golden light from a small window, birch whisk hanging on the wall, "
            "rustic log cabin atmosphere, documentary photography style, earthy tones, "
            "cozy and peaceful, no text, no logos, photorealistic"
        )
        print("[ИНФО] Используется тестовый промпт (интерьер русской бани)")

    # Определяем сервис
    service = args.service

    if service == "huggingface":
        # Только Hugging Face
        hf_token = config.get("hf_token")
        if not hf_token:
            print("[ОШИБКА] hf_token не найден в config.json")
            print("[ИНФО] Как получить токен:")
            print("  1. Зарегистрируйся на https://huggingface.co/")
            print("  2. Settings → Access Tokens")
            print("  3. Create new token с правами 'Inference Providers'")
            print("  4. Добавь в config.json: \"hf_token\": \"hf_...\"")
            sys.exit(1)

        success = fetch_image_huggingface(
            prompt=prompt,
            output_path=args.output,
            api_key=hf_token,
            width=args.width,
            height=args.height
        )
        sys.exit(0 if success else 1)

    elif service == "pollinations":
        # Только Pollinations
        success = fetch_image_pollinations(
            prompt=prompt,
            output_path=args.output,
            width=args.width,
            height=args.height,
            seed=args.seed
        )
        sys.exit(0 if success else 1)

    else:
        # Auto: Hugging Face → Pollinations
        print("[ИНФО] Пробуем Hugging Face (бесплатно, ~100/день)...")
        hf_token = config.get("hf_token")

        if hf_token:
            success = fetch_image_huggingface(
                prompt=prompt,
                output_path=args.output,
                api_key=hf_token,
                width=args.width,
                height=args.height
            )
            if success:
                sys.exit(0)
            print("[ИНФО] Hugging Face не сработал. Пробуем Pollinations AI...")
        else:
            print("[ИНФО] hf_token не найден. Используем Pollinations AI...")

        success = fetch_image_pollinations(
            prompt=prompt,
            output_path=args.output,
            width=args.width,
            height=args.height,
            seed=args.seed
        )
        sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
