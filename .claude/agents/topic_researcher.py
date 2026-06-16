"""
Topic Researcher Agent for Пар и Правда project.

Generates and suggests fresh topics for Telegram channel posts about Russian banya culture.

Usage:
    python topic_researcher.py              # Show 5 fresh topics
    python topic_researcher.py --all          # Show all topics
    python topic_researcher.py --category health --count 3
    python topic_researcher.py --save         # Save suggestions to topics_suggestions.json
"""

import json
import argparse
import random
from pathlib import Path
from datetime import datetime


TOPICS_DB = [
    # Traditions & Culture
    {"slug": "banya-etiquette", "title": "Банный этикет: что можно и нельзя в парной", "category": "culture"},
    {"slug": "banya-wedding", "title": "Свадебная баня: почему молодых парили перед венцом", "category": "culture"},
    {"slug": "banya-childbirth", "title": "Родильная баня: как рожали в старину", "category": "culture"},
    {"slug": "banya-healer", "title": "Банщик как знахарь: лечение травами и паром", "category": "culture"},
    {"slug": "banya-sunday", "title": "Банный день: почему в России парились по субботам", "category": "culture"},
    {"slug": "banya-ryazan", "title": "Рязанская баня: особенности центральной России", "category": "culture"},
    {"slug": "banya-siberia", "title": "Сибирская баня: черные бани и морозы", "category": "culture"},
    {"slug": "banya-north", "title": "Северная баня: как парятся за Полярным кругом", "category": "culture"},
    {"slug": "banya-Finnish", "title": "Русская баня vs финская сауна: главные отличия", "category": "culture"},
    {"slug": "banya-Turkish", "title": "Русская баня vs турецкий хаммам: что выбрать", "category": "culture"},
    {"slug": "banya-Japanese", "title": "Русская баня vs японская сэнто: два мира парения", "category": "culture"},

    # Health & Wellness
    {"slug": "banya-breathing", "title": "Как баня лечит простуду и бронхит", "category": "health"},
    {"slug": "banya-joints", "title": "Баня для суставов: помогает ли при артрозе", "category": "health"},
    {"slug": "banya-skin", "title": "Кожа после бани: почему она сияет", "category": "health"},
    {"slug": "banya-stress", "title": "Баня против стресса: как пар снимает тревожность", "category": "health"},
    {"slug": "banya-sleep", "title": "Почему после бани спится как младенцу", "category": "health"},
    {"slug": "banya-detox", "title": "Баня как детокс: выводим токсины правильно", "category": "health"},
    {"slug": "banya-pressure", "title": "Баня при повышенном давлении: можно или нельзя", "category": "health"},
    {"slug": "banya-heart", "title": "Влияние бани на сердце: мифы и правда", "category": "health"},
    {"slug": "banya-weight", "title": "Помогает ли баня похудеть: честный ответ", "category": "health"},
    {"slug": "banya-immunity", "title": "Баня и иммунитет: закаляемся по-русски", "category": "health"},
    {"slug": "banya-massage", "title": "Банный массаж: техники и польза", "category": "health"},

    # Building & Equipment
    {"slug": "banya-stove", "title": "Как выбрать печь для бани: каменка на дровах", "category": "building"},
    {"slug": "banya-wood", "title": "Из какого дерева строить баню: липа, осина, кедр", "category": "building"},
    {"slug": "banya-ventilation", "title": "Вентиляция в бане: почему без неё никак", "category": "building"},
    {"slug": "banya-size", "title": "Оптимальный размер бани: для семьи и для себя", "category": "building"},
    {"slug": "banya-bathhouse", "title": "Баня на даче своими руками: пошаговый гид", "category": "building"},
    {"slug": "banya-mobile", "title": "Мобильная баня-бочка: стоит ли покупать", "category": "building"},
    {"slug": "banya-lighting", "title": "Освещение в бане: создаём атмосферу", "category": "building"},
    {"slug": "banya-door", "title": "Банная дверь: стекло или дерево", "category": "building"},

    # Procedures & Rituals
    {"slug": "banya-venik-making", "title": "Как запарить веник правильно: пошагово", "category": "rituals"},
    {"slug": "banya-oak-venik", "title": "Дубовый веник: когда и для кого", "category": "rituals"},
    {"slug": "banya-birch-venik", "title": "Берёзовый веник: мягкость и лечение", "category": "rituals"},
    {"slug": "banya-fir-venik", "title": "Пихтовый веник: дыхательные пути скажут спасибо", "category": "rituals"},
    {"slug": "banya-juniper", "title": "Можжевеловый веник: ароматерапия в парной", "category": "rituals"},
    {"slug": "banya-soap", "title": "Банное мыло и мочалка: натуральный уход", "category": "rituals"},
    {"slug": "banya-honey", "title": "Мёд в бане: маски и обёртывания", "category": "rituals"},
    {"slug": "banya-salt", "title": "Соляной скраб в бане: омоложение кожи", "category": "rituals"},
    {"slug": "banya-oil", "title": "Эфирные масла в парной: какие и сколько", "category": "rituals"},
    {"slug": "banya-plunge", "title": "Купель vs обливочка vs снег: что эффективнее", "category": "rituals"},
    {"slug": "banya-rest", "title": "Сколько отдыхать между заходами в парную", "category": "rituals"},
    {"slug": "banya-beginner", "title": "Первый раз в бане: гид для новичка", "category": "rituals"},
    {"slug": "banya-children", "title": "Можно ли водить детей в баню: с какого возраста", "category": "rituals"},
    {"slug": "banya-elderly", "title": "Баня для пожилых: польза и осторожность", "category": "rituals"},
    {"slug": "banya-women", "title": "Женская баня: особенности и традиции", "category": "rituals"},
]


def get_existing_slugs(posts_folder: Path) -> set:
    """Собирает slug'и уже опубликованных постов."""
    slugs = set()
    if not posts_folder.exists():
        return slugs
    for f in posts_folder.iterdir():
        if f.is_file() and f.suffix.lower() == '.json':
            try:
                with open(f, 'r', encoding='utf-8') as fh:
                    data = json.load(fh)
                slug = data.get('slug')
                if slug:
                    slugs.add(slug)
            except Exception:
                continue
    return slugs


def get_suggestions(posts_folder: Path, category: str = None, count: int = 5) -> list:
    """Возвращает свежие идеи, исключая уже использованные."""
    existing = get_existing_slugs(posts_folder)
    available = [t for t in TOPICS_DB if t['slug'] not in existing]
    if category:
        available = [t for t in available if t['category'] == category]
    random.shuffle(available)
    return available[:count]


def save_suggestions(suggestions: list, output_path: Path):
    """Сохраняет идеи в JSON для дальнейшей работы."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump({
            "generated_at": datetime.now().isoformat(),
            "count": len(suggestions),
            "suggestions": suggestions
        }, f, ensure_ascii=False, indent=2)
    print(f"[СОХРАНЕНО] {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Topic Researcher Agent for Пар и Правда")
    parser.add_argument("--all", action="store_true", help="Показать все доступные темы")
    parser.add_argument("--category", type=str, help="Фильтр по категории: culture, health, building, rituals")
    parser.add_argument("--count", type=int, default=5, help="Сколько тем предложить (по умолчанию 5)")
    parser.add_argument("--save", action="store_true", help="Сохранить результат в topics_suggestions.json")
    args = parser.parse_args()

    # Определяем папку Posts относительно этого скрипта
    script_dir = Path(__file__).resolve().parent
    posts_folder = (script_dir / "../Posts").resolve()

    if args.all:
        existing = get_existing_slugs(posts_folder)
        available = [t for t in TOPICS_DB if t['slug'] not in existing]
        if args.category:
            available = [t for t in available if t['category'] == args.category]
        suggestions = available
    else:
        suggestions = get_suggestions(posts_folder, category=args.category, count=args.count)

    if not suggestions:
        print("[ИНФО] Нет доступных тем. Все идеи из базы уже использованы!")
        print("        Добавьте новые темы в TOPICS_DB внутри topic_researcher.py")
        return

    print(f"\n{'='*60}")
    print(f"  Агент поиска тем | Пар и Правда")
    print(f"{'='*60}")

    if not args.all:
        print(f"\n  Свежие идеи (уже использовано: {len(TOPICS_DB) - len(suggestions) - len(get_existing_slugs(posts_folder))} тем):")
        print(f"{'-'*60}")

    for i, s in enumerate(suggestions, 1):
        status = "[НОВАЯ]"
        print(f"  {i}. {status} {s['title']}")
        print(f"     Категория: {s['category']} | Slug: {s['slug']}")
        print()

    if args.save:
        out = script_dir / "topics_suggestions.json"
        save_suggestions(suggestions, out)

    print(f"{'='*60}")
    print(f"  Всего тем в базе: {len(TOPICS_DB)}")
    print(f"  Уже опубликовано: {len(get_existing_slugs(posts_folder))}")
    print(f"  Доступно сейчас:  {len([t for t in TOPICS_DB if t['slug'] not in get_existing_slugs(posts_folder)])}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
