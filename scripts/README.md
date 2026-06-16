# Как настроить автопостинг в Telegram

## Шаг 1: Создать бота

1. Открой Telegram и найди бота **@BotFather**
2. Нажми `/start`, потом `/newbot`
3. Придумай имя и username для бота (например, `ParIPravdaBot`)
4. BotFather выдаст токен вида `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`
5. **Сохрани токен** — он нужен для `config.json`

---

## Шаг 2: Добавить бота в канал

1. Зайди в свой канал → **Управление каналом** → **Администраторы**
2. Добавь своего бота в администраторы
3. Разреши права: **«Публикация сообщений»** (минимум)

---

## Шаг 3: Узнать chat_id канала

**Способ 1 (через API):**
- Отправь любое сообщение в канал
- Открой в браузере:  
  `https://api.telegram.org/bot<ТВОЙ_ТОКЕН>/getUpdates`
- Найди `"chat":{"id":-1001234567890,...}` — это `chat_id`

**Способ 2 (через бота):**
- Добавь бота **@getidsbot** в канал — он скажет ID

> chat_id для каналов обычно начинается с `-100`.

---

## Шаг 4: Настроить config.json

Открой файл `config.json` в папке `scripts` и вставь:

```json
{
  "bot_token": "123456789:ABCdef...",
  "chat_id": "-1001234567890",
  "posts_folder": "../Posts"
}
```

---

## Шаг 5: Установить зависимость

Открой PowerShell / Командную строку и выполни:

```powershell
python -m pip install requests
```

Или, если `pip` не найден:

```powershell
py -m pip install requests
```

---

## Шаг 6: Запустить скрипт

```powershell
cd C:\Users\Dmitry\Bani_mira\scripts
python post_to_telegram.py
```

Если всё настроено правильно — пост появится в канале.

---

## Как это работает

- Скрипт берёт **самый свежий `.json` файл** из папки `Posts`
- Извлекает блок `platforms.telegram` (заголовки, текст, CTA, хэштеги)
- Ищет **самую свежую картинку** в той же папке (`.jpg`, `.png`, `.jfif` и др.)
- Если картинка есть — отправляет `sendPhoto` с текстом-подписью
- Если нет — отправляет просто текст (`sendMessage`)
- Форматирование: **жирный текст** для заголовков и подзаголовков, HTML-разметка

---

## Возможные ошибки

| Ошибка | Решение |
|--------|---------|
| `bot_token не указан` | Заполни `config.json` реальным токеном от @BotFather |
| `chat_id не указан` | Вставь реальный ID канала (с `-100`) |
| `в папке нет JSON-файлов` | Создай пост через скилл Bani_Mira или положи `.json` в папку `Posts` |
| `Ошибка Telegram API: 403` | Бот не добавлен администратором в канал |
| `Ошибка Telegram API: 400` | Неверный `chat_id` или слишком длинный текст |

---

---

## Управление с телефона через бота (PythonAnywhere)

Если хочешь публиковать посты с телефона — запусти бота на бесплатном сервере **PythonAnywhere**. Бот будет круглосуточно слушать твои команды в личку @BaniMiraBot.

### Шаг 1: Зарегистрироваться на PythonAnywhere

1. Открой [pythonanywhere.com](https://www.pythonanywhere.com)
2. Нажми **Sign up for free account** (бесплатно, не нужна карта)
3. Придумай username (например, `banimira`) и пароль
4. Подтверди email

### Шаг 2: Загрузить файлы проекта

**Способ A — через Git (рекомендуется):**

Если проект на GitHub:
```bash
# На PythonAnywhere (в Bash-консоли)
$ git clone https://github.com/твой_аккаунт/Bani_mira.git
```

Если проект не на GitHub — загрузи ZIP и распакуй:
```bash
$ wget "https://ваш_сервер/Bani_mira.zip" -O /tmp/banimira.zip
$ unzip /tmp/banimira.zip -d ~/Bani_mira/
```

**Способ B — через веб-интерфейс:**

1. В PythonAnywhere зайди в **Files** → **Upload a file**
2. Загрузи все файлы из папок:
   - `scripts/` (telegram_bot.py, post_to_telegram.py, config.json, generate_image.py)
   - `Posts/` (JSON-посты и картинки)

### Шаг 3: Установить зависимость

Открой **Bash-консоль** в PythonAnywhere и выполни:

```bash
pip3 install --user requests
```

### Шаг 4: Запустить бота

В той же Bash-консоли:

```bash
cd ~/Bani_mira/scripts
python3 telegram_bot.py
```

Если всё настроено правильно, увидишь:
```
==================================================
Telegram Bot «Пар и правда»
==================================================
Папка постов: /home/banimira/Bani_mira/Posts
Канал:      -1004243860323
==================================================
Запускаю polling... (Ctrl+C для остановки)
```

### Шаг 5: Проверить работу

Открой Telegram, найди бота **@BaniMiraBot** (или какой у тебя username) и напиши:

```
/start
/help
/status
```

Если бот отвечает — всё работает.

### Шаг 6: Оставить бота работать круглосуточно (бесплатно)

На бесплатном тарифе PythonAnywhere консоль "засыпает" при закрытии вкладки браузера. Чтобы бот работал 24/7:

**Вариант 1 — Screen (простой):**

```bash
cd ~/Bani_mira/scripts
screen -S banya-bot
python3 telegram_bot.py
# Нажми Ctrl+A, потом D (отключиться от screen, бот продолжит работать)
```

Чтобы вернуться к боту позже:
```bash
screen -r banya-bot
```

**Вариант 2 — Always-on task (платно, $5/месяц):**

1. В PythonAnywhere перейди в **Tasks** → **Always-on tasks**
2. Нажми **Create a new task**
3. Укажи:
   - Command: `python3 /home/banimira/Bani_mira/scripts/telegram_bot.py`
4. Сохрани

Бот теперь крутится на сервере даже когда браузер закрыт.

---

## Команды бота

| Команда | Что делает |
|---------|------------|
| `/start` | Приветствие |
| `/help` | Список команд |
| `/publish` | **Превью + кнопка подтверждения** — показывает пост, ты нажимаешь «✅ Опубликовать» |
| `/approve [файл]` | **Одобрить и опубликовать** — сразу публикует пост (можно указать имя файла) |
| `/list` | Показать список готовых постов |
| `/preview` | Показать текст последнего поста (без публикации) |
| `/status` | Проверить соединение с каналом |

### Пример workflow с телефона

**Вариант 1 — через превью (рекомендуется):**
1. Создал пост через Claude Code → файл `Posts/YYYY-MM-DD-slug-post.json`
2. Сгенерировал картинку: `python generate_image.py --file "..."`
3. Открыл Telegram, написал боту: `/publish`
4. Бот прислал превью (текст + картинка) с кнопкой «✅ Опубликовать»
5. Нажал кнопку → пост ушёл в канал

**Вариант 2 — сразу опубликовать:**
1. Создал пост + картинку
2. Написал боту: `/approve 2026-06-15-banya-post.json`
3. Пост сразу опубликован в канал

### Возможные ошибки

| Ошибка | Решение |
|--------|---------|
| Бот не отвечает | Проверь, запущен ли `telegram_bot.py` в консоли |
| `/status` говорит "нет доступа к каналу" | Бот не добавлен администратором в канал |
| `/publish` говорит "нет готовых постов" | В папке `Posts` нет JSON-файлов — создай пост через Claude Code |
| Кнопка не работает | Убедись, что картинка и JSON лежат в `Posts/` с одинаковым slug |
| PythonAnywhere: "No module named requests" | Выполни `pip3 install --user requests` |

---

*Если нужно отправить не последний файл, а конкретный — дай знать, добавлю параметр.*

---

## Генерация изображений для постов

Скрипт `generate_image.py` создаёт картинку по текстовому промпту через AI.

### Сервисы

| Сервис | Бесплатно | Регистрация | Лимит | Качество |
|--------|-----------|-------------|-------|----------|
| **Hugging Face** | ✅ Да | ✅ 1 минута | ~100/день | Отличное (FLUX.1-schnell) |
| **Pollinations AI** | ✅ Да | ❌ Не нужна | ~10-20/день | Хорошее (FLUX.1) |

**По умолчанию:** скрипт пробует Hugging Face → если ошибка, переключается на Pollinations AI.

> 💡 **Рекомендация:** Зарегистрируйся на Hugging Face — это надёжнее и лимит больше.

### Шаг 1: Настроить

**Для Hugging Face (рекомендуется):**
1. Зарегистрируйся на [huggingface.co](https://huggingface.co/) (1 минута)
2. Зайди в **Settings** → **Access Tokens**
3. Нажми **Create new token**
4. Дай имя (например, "BaniMira") и выбери права **"Inference Providers"**
5. Скопируй токен (начинается с `hf_`)
6. Добавь в `config.json`:
   ```json
   {
     "hf_token": "hf_XXXXX..."
   }
   ```

**Для Pollinations AI (резерв):**
Ничего не нужно — работает без ключа и регистрации.

### Шаг 2: Сгенерировать изображение

**Вариант 1 — Из готового файла с промптами:**
```powershell
python generate_image.py --file "../Posts/2026-06-06-juniper-whisk-image-prompts.md" --output "../Posts/2026-06-06-juniper-whisk.png"
```

**Вариант 2 — Свой промпт:**
```powershell
python generate_image.py --prompt "Russian banya with steam and birch whisk" --output "../Posts/banya.png"
```

**Вариант 3 — Тестовый промпт:**
```powershell
python generate_image.py
```

**Вариант 4 — Другой размер:**
```powershell
python generate_image.py --prompt "Cat" --width 1280 --height 720
```

**Вариант 5 — Принудительно Pollinations (без ключа):**
```powershell
python generate_image.py --prompt "Cat" --service pollinations
```

**Вариант 6 — Принудительно Hugging Face:**
```powershell
python generate_image.py --prompt "Cat" --service huggingface
```

### Как это работает

1. Скрипт читает промпт из `.md` файла (секции `## Промпт 1` или `## Промпт 2`)
2. Пробует **Hugging Face** (FLUX.1-schnell, ~100 генераций/день)
3. Если успех → сохраняет изображение
4. Если ошибка (нет токена, лимит) → пробует **Pollinations AI**
5. Если оба не сработали → показывает ошибку

### Советы по промптам

Для лучших результатов:
- Пиши на **английском**
- Добавляй **детали**: освещение, стиль, настроение
- Указывай **нет текста/логотипов**: `no text, no logos`
- Для фотореализма: `photorealistic, documentary photography style`

**Пример хорошего промпта:**
```
Traditional Russian banya interior, wooden benches, gentle steam rising,
warm golden afternoon light from small window, birch whisk on wall,
rustic log cabin, documentary photography, earthy tones, cozy atmosphere,
no text, no logos, photorealistic, 8k
```

### Возможные ошибки

| Ошибка | Решение |
|--------|---------|
| `hf_token не найден` | Добавь токен в config.json (см. Шаг 1) |
| `Invalid credentials (401)` | Неверный токен Hugging Face. Проверь hf_token |
| `quota exceeded` | Лимит Hugging Face исчерпан. Подожди до завтра |
| `HTTP 402` (Pollinations) | Лимит Pollinations исчерпан. Подожди несколько часов |
| `HTTP 429` (Pollinations) | Слишком много запросов. Подожди 10-15 минут |
| `Не найден промпт в файле` | Проверь, что в .md есть секции `## Промпт 1` или `## Промпт 2` |
| `Промпт содержит запрещённые слова` | Упрости промпт, убери спорные термины |
