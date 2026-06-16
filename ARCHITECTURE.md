# 🏗️ Архитектура проекта «Пар и Правда»

Автоматизированный конвейер создания и публикации постов в Telegram-канал о русской банной культуре.

---

## 📁 Структура проекта

```
Bani_mira/
├── Posts/                          # Готовые посты (JSON) + картинки
│   ├── YYYY-MM-DD-slug-post.json   # Текст поста в формате JSON
│   ├── YYYY-MM-DD-slug.png         # Сгенерированная картинка
│   └── YYYY-MM-DD-slug-image-prompts.md  # Промпты для генерации
│
├── scripts/                        # Исполняемые скрипты
│   ├── telegram_bot.py             # Бот для управления с телефона
│   ├── generate_image.py           # Генерация картинок по промптам
│   ├── post_to_telegram.py         # Прямая публикация (альтернатива боту)
│   └── config.json                 # Токены и настройки
│
├── .claude/                        # Конфигурация Claude Code
│   ├── CLAUDE.md                   # Правила проекта
│   └── agents/                     # Агенты Claude Code
│       ├── topic_creator.md        # Генерация креативных тем
│       ├── topic_researcher.py     # Поиск тем в базе (исключение дублей)
│       ├── post-writer.md          # Написание текста поста
│       ├── writer-critic.md        # Проверка стиля и тона
│       ├── image-prompt-writer.md  # Промпты для картинок
│       ├── post-critic.md          # Финальная проверка фактов
│       └── post-orchestrator.md    # Управление workflow
│
└── Skills/Bani_Mira/               # Настройки скилла
    └── settings.json
```

---

## 🤖 Агенты Claude Code

| Агент | Файл | Запуск | Что делает |
|-------|------|--------|------------|
| **Topic Creator** | `.claude/agents/topic_creator.md` | Через Agent tool | Генерирует 5 креативных тем с хуками |
| **Topic Researcher** | `.claude/agents/topic_researcher.py` | `python .claude/agents/topic_researcher.py` | Сканирует базу из 45 тем, исключает использованные |
| **Post Writer** | `.claude/agents/post-writer.md` | Через Agent tool | Пишет текст поста в brand voice |
| **Writer Critic** | `.claude/agents/writer-critic.md` | Через Agent tool | Проверяет стиль, тон, клише, Telegram-формат |
| **Image Prompt Writer** | `.claude/agents/image-prompt-writer.md` | Через Agent tool | Создаёт 3 промпта для ИИ-картинок |
| **Post Critic** | `.claude/agents/post-critic.md` | Через Agent tool | Финальная проверка фактов и логики |
| **Post Orchestrator** | `.claude/agents/post-orchestrator.md` | Через Agent tool | Управляет всем workflow |

---

## 🔄 Полный workflow создания поста

```
┌─────────────────────────────────────────────────────────────────────────┐
│  1. Topic Creator генерирует 5 тем с хуками                             │
│     ↓                                                                     │
│  2. Пользователь выбирает тему (1 из 5)                                 │
│     ↓                                                                     │
│  3. Post Writer создаёт JSON-пост (~800-1000 символов)                  │
│     ↓                                                                     │
│  4. Writer Critic проверяет стиль                                       │
│     ├─ PASS → дальше                                                    │
│     └─ REVISE → правки → повторная проверка                             │
│     ↓                                                                     │
│  5. Image Prompt Writer создаёт 3 промпта (JSON в markdown)             │
│     ↓                                                                     │
│  6. Post Critic проверяет факты (TRUTH_INDEX ≥ 7)                       │
│     ├─ PASS → дальше                                                    │
│     └─ REVISE/FAIL → правки или новая тема                              │
│     ↓                                                                     │
│  7. generate_image.py автоматически генерирует картинку                 │
│     ├─ Читает промпты из markdown                                       │
│     ├─ Выбирает вариант 2 (деталь/крупный план)                         │
│     └─ Генерирует через Hugging Face API (FLUX.1-schnell)               │
│     ↓                                                                     │
│  8. Бот /publish отправляет превью в Telegram                           │
│     ├─ Картинка + превью текста                                         │
│     └─ Кнопка "✅ Опубликовать"                                         │
│     ↓                                                                     │
│  9. Пользователь нажимает кнопку → пост в канале                        │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 📜 Скрипты

### `scripts/telegram_bot.py`

**Назначение:** Бот для управления публикацией с телефона.

**Команды:**
- `/start` — приветствие
- `/publish` — показать превью последнего поста + кнопка публикации
- `/approve <filename>` — опубликовать конкретный пост без превью
- `/list` — список готовых постов
- `/check` — проверка соединения с каналом

**Как работает:**
1. Сканирует `Posts/` на наличие JSON-файлов
2. Находит последнюю картинку (по имени поста)
3. Отправляет превью в бот с inline-кнопкой
4. При нажатии кнопки публикует в канал

**Важно:**
- Таймаут отправки фото: 60 секунд
- Caption обрезается до 1024 символов (лимит Telegram)
- Если текст длиннее — фото с заголовком + текст отдельно

---

### `scripts/generate_image.py`

**Назначение:** Генерация картинок по промптам.

**Источники:**
1. **Hugging Face API** (основной) — FLUX.1-schnell, ~100 изображений/день бесплатно
2. **Pollinations AI** (резерв) — без ключа, ~10-20 изображений/день

**Как работает:**
1. Читает промпты из markdown-файла (JSON внутри)
2. Автоматически выбирает вариант 2 (деталь/крупный план)
3. Отправляет запрос на Hugging Face API
4. Сохраняет изображение в `Posts/`

**Использование:**
```bash
python scripts/generate_image.py --file "Posts/YYYY-MM-DD-slug-image-prompts.md" --output "Posts/YYYY-MM-DD-slug.png"
```

---

### `scripts/post_to_telegram.py`

**Назначение:** Прямая публикация без бота (альтернатива).

**Использование:**
```bash
cd scripts
python post_to_telegram.py
```

---

### `scripts/config.json`

**Настройки:**
```json
{
  "bot_token": "<токен бота>",
  "chat_id": "<ID канала>",
  "posts_folder": "../Posts",
  "hf_token": "<токен Hugging Face>"
}
```

---

## 📦 Формат поста (JSON)

```json
{
  "title": "Заголовок поста",
  "slug": "unique-slug",
  "category": "health|culture|building|rituals",
  "platforms": {
    "telegram": {
      "sections": [
        {
          "type": "text|bullet_list",
          "heading": "Подзаголовок",
          "body": "Текст раздела",
          "items": ["пункт 1", "пункт 2"]
        }
      ],
      "cta": "Призыв к действию",
      "hashtags": ["#баня", "#здоровье"]
    }
  },
  "hashtags": ["#баня", "#здоровье"],
  "created_at": "2026-06-15",
  "status": "draft|published"
}
```

**Имя файла:** `YYYY-MM-DD-slug-post.json`

---

## 🎨 Генерация изображений

### Промпты (формат)

```json
{
  "topic": "Тема поста",
  "prompts": [
    {
      "variant": 1,
      "description": "Общий план / атмосфера",
      "prompt_en": "Photorealistic...",
      "style": "фотореализм",
      "recommended_tool": "Leonardo / Bing"
    },
    {
      "variant": 2,
      "description": "Деталь / крупный план",
      "prompt_en": "...",
      "style": "...",
      "recommended_tool": "..."
    },
    {
      "variant": 3,
      "description": "Действие / человек в кадре",
      "prompt_en": "...",
      "style": "...",
      "recommended_tool": "..."
    }
  ],
  "negative_prompt": "cartoon, anime, drawing, ugly, deformed, blurry, low quality, spa, wellness",
  "tips": ["...", "..."]
}
```

**Важно:**
- Промпты на английском
- Якоря контекста: `Russian banya`, `venik`, `hot stones`
- **Нельзя:** `sauna` (ассоциируется с финской сауной)

---

## 🏷️ Категории постов

| Категория | Описание | Примеры тем |
|-----------|----------|-------------|
| `culture` | Традиции, история, обряды | Веники, парение, банные ритуалы |
| `health` | Здоровье, противопоказания | Польза бани, когда нельзя париться |
| `building` | Строительство, материалы | Печь, полок, вентиляция |
| `rituals` | Ритуалы, приметы, обычаи | Первый пар, банный день |

---

## 🔧 Настройка и запуск

### 1. Установка зависимостей

```bash
cd scripts
pip install requests python-dotenv
```

### 2. Настройка config.json

```json
{
  "bot_token": "получить у @BotFather",
  "chat_id": "ID канала (отрицательное число)",
  "posts_folder": "../Posts",
  "hf_token": "получить на huggingface.co/settings/tokens"
}
```

### 3. Запуск бота

```bash
cd scripts
python telegram_bot.py
```

### 4. Проверка соединения

В Telegram: `/check`

---

## 📊 Метрики качества

### Writer Critic оценивает:
- **HOOK** — цепляет ли начало
- **BRAND_VOICE** — соответствие тону канала
- **READABILITY** — читаемость
- **CLICHE** — отсутствие клише
- **TG_FORMAT** — формат Telegram (2-4 строки абзац)
- **WATER** — отсутствие воды
- **LIVENESS_INDEX** — живость текста

**Вердикт:** PASS / REVISE / FAIL

### Post Critic оценивает:
- **FACTS** — точность фактов (0-10)
- **TRUTH_INDEX** — общая достоверность (0-10)
- **FRESHNESS_SCORE** — свежесть подачи (0-10)
- **BANALITY_SCORE** — отсутствие банальностей (0-10)
- **LOGIC** — логичность изложения (0-10)

**Вердикт:** PASS (>80, TRUTH_INDEX ≥ 7) / REVISE / FAIL

---

## 🚨 Обработка ошибок

### BUTTON_DATA_INVALID
**Проблема:** callback_data > 64 байт  
**Решение:** Используется сокращённый slug: `pub:2026-06-15-topic`

### Timeout при отправке фото
**Проблема:** Telegram не отвечает за 30 секунд  
**Решение:** Таймаут увеличен до 60 секунд

### Caption обрезается
**Проблема:** Текст > 1024 символов  
**Решение:** Если текст длиннее — фото с заголовком + текст отдельно

---

## 📝 Правила именования файлов

**Формула:** `YYYY-MM-DD-slug-type.ext`

**Примеры:**
- `2026-06-15-banya-for-sick-post.json` — пост
- `2026-06-15-banya-for-sick.png` — картинка
- `2026-06-15-banya-for-sick-image-prompts.md` — промпты

---

## 🔐 Безопасность

- **Токен бота** — не публиковать, не коммитить в git
- **Hugging Face токен** — только права Inference API
- **Chat ID канала** — отрицательное число (начинается с `-100`)

---

## 📈 Расширение

### Добавить новую платформу:
1. Создать секцию в JSON: `"vkontakte": { ... }`
2. Добавить агента-писателя под платформу
3. Добавить критика под платформу

### Добавить нового агента:
1. Создать файл `.claude/agents/<name>.md`
2. Описать роль, задачи, формат вывода
3. Добавить в orchestrator

---

## 🎯 Текущий статус

- ✅ 8+ постов опубликовано
- ✅ 45 тем в базе
- ✅ Автогенерация картинок работает
- ✅ Бот одобряет и публикует
- ✅ Полный workflow автоматизирован

---

**Дата обновления:** 2026-06-15  
**Версия:** 1.0
