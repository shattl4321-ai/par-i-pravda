# Рецензия image-prompt-critic: можжевеловый веник

**Пост:** Можжевеловый веник: почему в июне его собирают, зная, что он ядовит  
**Дата проверки:** 2026-06-06  
**Проверяемый файл:** `Posts/2026-06-06-juniper-whisk-summer-poison-image-prompts.md`

---

## Вердикт

```
VERDICT: REVISE

TOTAL_SCORE: 72/100

IDEA_MATCH: 6/10
ORIGINALITY: 7/10
SCROLL_STOP_POWER: 7/10
REALISM: 7/10
CHANNEL_FIT: 9/10
NARRATIVE_SCORE: 6/10
CONTEXT_ANCHORS: 4/10

СИЛЬНЫЕ СТОРОНЫ:
* Деталь расколотой ягоды с ядовитым соком — сильный визуальный якорь опасности
* Контраст освещения (тёплый огонь снизу / холодный синий сверху) создаёт драматизм
* Документальный стиль без спа-глянца полностью соответствует тону канала
* Мозолистая / weathered рука передаёт опыт и аутентичность, а не модельную эстетику

ПРОБЛЕМЫ:
* В английских промптах слово "sauna stones" — прямой якорь финской сауны, рискуем получить финские стены, электрокаменку или термометр
* В русском промпте "веник" без уточнения "банный" — нейросеть может нарисовать метлу для пола
* Картинка не передаёт главную идею поста: контраст "яд для скота, но лекарство в бане"
* Нет визуального указания на ритуал "запаривания над паром, а не в кипятке" и "использовать в конце парения"
* "Toxic juice seeping" — нейросеть может не понять ядовитость и нарисовать обычную влагу

ВИЗУАЛЬНЫЕ ШТАМПЫ:
* Рука с веником над каменкой — классический банный штамп, встречается в каждом втором посте о бане
* "Secret healing ritual with an edge of danger" — клише из рекламы элитных СПА
* Раздавленная ягода на камне — без чёткого фокуса превратится в случайный мусор

ПОЧЕМУ ЧИТАТЕЛЬ МОЖЕТ ПРОЙТИ МИМО:
* Картинка выглядит как "очередная красивая банная атмосфера", без интриги и вопроса
* Непонятно, о чём пост — можжевельник визуально неотличим от других хвойных веток
* Нет лица, нет эмоции, нет конфликта — просто натюрморт, который не цепляет ленту

ГЛАВНЫЙ ТЕСТ (без текста поста):
Можно ли понять тему по картинке: Частично
Почему: Можно догадаться, что речь о банном инструменте и можжевельнике, но не ясно, почему это важно и в чём интрига ("ядовит — но полезен"). Картинка передаёт атмосферу, но не суть истории.

ПРОВЕРКА ЯКОРЕЙ (удали слова banya/Russian/баня/русская):
Промпт 1: Нет. Почему: "sauna stones" прямо указывает на сауну; "whisk" без контекста — веник для взбивания или метла; "log" — просто сруб. Остаются только можжевельник и рука — недостаточно для однозначной идентификации.
Промпт 2: Нет. Почему: То же самое, что промпт 1. Параметры --ar 16:9 и --style raw не исправляют ошибку в семантике промпта.
Промпт 3: Частично. Почему: "веник" в русском чаще ассоциируется с баней, чем "whisk" в английском, но всё ещё может быть метлой. "Каменки" и "пар" — сильные якоря. "Бревенчатая" без "баня" — просто изба. При удалении "банщик" превращается в просто "руку с мозолями".

КАК УСИЛИТЬ ИДЕЮ:
* Заменить "sauna stones" на "stove stones / heater stones" и явно указать "(not a sauna)"
* Добавить деталь "подсохшие иголки от предыдущего запаривания" — визуально покажет, что веник уже использовался и это конец процедуры
* Добавить берёстяную верёвку как незаменимый якорь русской бани
* Добавить отрицательные промпты: "no electric heater, no glass door, no thermometer, no eucalyptus, no Finnish benches"
* Заставить картинку задавать вопрос: "яд или лекарство?" — интрига без прочтения текста

УЛУЧШЕННЫЙ ПРОМП (Bing / Midjourney / универсальный):
```
Extreme close-up: a weathered worker's hand with calluses grips a thick juniper whisk (venik) — a bundle of fresh June juniper twigs with sharp bright-green needles and plump dark-blue berries, bound tightly at the base with rough birch-bark twine, fanning out at the top. The hand holds it directly above blackened stove stones inside a dark log-walled steam room (not a sauna). Thick white steam rises, but golden amber resin vapor glows where the hot needles meet the heat. On the charred stone surface in the foreground: one crushed dark-blue berry oozing toxic sap, plus a few dried juniper needles already browned from previous steaming — visual proof this is the final stage of bathing, not the beginning. Rough-hewn timber walls fade into steam behind. Split lighting: warm fire-glow from the stone stove below, cold blue shadow from above. The hand is tense, fingers press hard into the twigs — caution, respect, ritual. Documentary photography, shallow depth of field, raw wood textures, charred stone, ash on walls. No electric heaters, no glass doors, no thermometers, no spa towels, no eucalyptus, no Finnish sauna benches, no warm filters, no cozy aesthetics. Color palette: toxic dark-blue, fresh green, amber resin, charred brown, wet grey stone, white steam with gold edges. No text, no logos. The image asks: poison or medicine? Depends on the ritual.
```

Для Midjourney добавить в конец: `--ar 16:9 --style raw --v 6`

---

## Краткое объяснение правок

| Что исправлено | Зачем |
|----------------|-------|
| `sauna stones` → `stove stones` + `(not a sauna)` | Убирает финский якорь, который гарантированно портил картинку |
| Добавлена `birch-bark twine` (берёстяная верёвка) | Русский банный якорь, работает даже без слова "Russian" |
| Добавлены `dried needles already browned from previous steaming` | Передаёт идею поста: веник используется в конце парения, не в начале |
| Добавлены отрицательные якоря `no electric heater, no glass doors, no Finnish benches` | Защита от скандинавской / спа-эстетики, которую нейросети любят навязывать |
| Финальная фраза `poison or medicine?` | Создаёт интригу: картинка теперь задаёт вопрос, а не просто красива |

---

*Проверено агентом image-prompt-critic. Рекомендуется перегенерировать промпты с учётом правок перед созданием финального поста.*
