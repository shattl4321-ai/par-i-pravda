"""
Скрипт для очистки сгенерированного изображения банного веника.
Убирает огонь/пламя из нижней части картинки, заменяя текстурой камней.

Использование:
    python scripts/fix_banya_image.py

Результат сохраняется в Posts/ с суффиксом _cleaned
"""

from PIL import Image, ImageFilter, ImageEnhance
import random
import os


def add_noise_band(pixels, width, y_start, y_end, intensity=15):
    """Добавляет шум к полосе пикселей для имитации каменной текстуры."""
    for y in range(y_start, y_end):
        for x in range(width):
            r, g, b = pixels[x, y]
            noise = random.randint(-intensity, intensity)
            pixels[x, y] = (
                max(0, min(255, r + noise)),
                max(0, min(255, g + noise)),
                max(0, min(255, b + noise))
            )


def clone_texture(image, src_y_start, src_y_end, dst_y_start, dst_y_end):
    """
    Копирует текстуру из src-области в dst-область.
    Для вертикального сдвига с небольшим случайным смещением по X,
    чтобы избежать повторяющегося паттерна.
    """
    pixels = image.load()
    width, height = image.size

    src_height = src_y_end - src_y_start
    dst_height = dst_y_end - dst_y_start

    for y in range(dst_height):
        src_y = src_y_start + (y % src_height)
        dst_y = dst_y_start + y

        if dst_y >= height:
            break

        # Случайное смещение по X для каждой строки (до 10% ширины)
        x_shift = random.randint(-width // 10, width // 10)

        for x in range(width):
            src_x = (x + x_shift) % width
            try:
                pixels[x, dst_y] = pixels[src_x, src_y]
            except IndexError:
                pass

    return image


def smooth_edges(image, y_start, y_end, radius=3):
    """Слегка размывает границу между клонированной областью и оригиналом."""
    # Выделяем полосу для размытия
    crop = image.crop((0, max(0, y_start - 5), image.width, min(image.height, y_end + 5)))
    blurred = crop.filter(ImageFilter.GaussianBlur(radius=radius))
    image.paste(blurred, (0, max(0, y_start - 5)))
    return image


def main():
    # Пути
    input_path = r"C:\Users\Dmitry\Downloads\lucid-origin_Documentary_photography_a_thick_handmade_Russian_banya_venik_lies_horizontally_o-0.jpg"
    output_dir = r"C:\Users\Dmitry\Bani_mira\Posts"
    output_name = "2026-06-06-juniper-whisk-final-cleaned.png"
    output_path = os.path.join(output_dir, output_name)

    if not os.path.exists(input_path):
        print(f"ERROR: File not found: {input_path}")
        print("Check filename in Downloads folder and update input_path in script.")
        return

    print(f"Opening {input_path}...")
    img = Image.open(input_path).convert("RGB")
    width, height = img.size
    print(f"Размер: {width}x{height}")

    # Определяем области (в процентах от высоты)
    # Огонь примерно в нижней части, от 78% до 100%
    src_y_start = int(height * 0.60)   # берём текстуру камней выше огня
    src_y_end = int(height * 0.75)       # конец источника текстуры
    dst_y_start = int(height * 0.75)     # начало области с огнём
    dst_y_end = height                   # до самого низа

    print(f"Replacing fire (Y:{dst_y_start}-{dst_y_end}) with stone texture (Y:{src_y_start}-{src_y_end})...")

    # Шаг 1: клонируем текстуру
    img = clone_texture(img, src_y_start, src_y_end, dst_y_start, dst_y_end)

    # Шаг 2: добавляем шум для имитации камня
    pixels = img.load()
    add_noise_band(pixels, width, dst_y_start, dst_y_end, intensity=20)

    # Шаг 3: слегка размываем границу, чтобы не было резкого шва
    img = smooth_edges(img, dst_y_start, dst_y_end, radius=2)

    # Шаг 4: затемняем нижнюю часть, чтобы убрать остаточное свечение
    enhancer = ImageEnhance.Brightness(img)
    mask = Image.new("L", img.size, 0)
    mask_pixels = mask.load()
    for y in range(dst_y_start, height):
        for x in range(width):
            # чем ниже, тем сильнее затемнение (0.5x к низу)
            factor = int(255 * (0.6 + 0.4 * (y - dst_y_start) / (height - dst_y_start)))
            mask_pixels[x, y] = factor

    # Применяем затемнение через blend
    dark = ImageEnhance.Brightness(img).enhance(0.5)
    img = Image.composite(img, dark, mask)

    # Сохраняем
    img.save(output_path, quality=95)
    print(f"SAVED: {output_path}")
    print("Ready to use for the post.")


if __name__ == "__main__":
    main()
