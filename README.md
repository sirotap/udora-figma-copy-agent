# Udora Figma Copy Agent

Публичный агент Cursor для вычитки копирайта в макетах Figma.

Он читает тексты с выделенных фреймов, сверяет их с [Tone of Voice](https://docs.google.com/document/d/1YkxQOot4A_4TzAAElOpsaoaOZItLHQika0a19WtMLZk/edit?usp=sharing) и [глоссарием](https://docs.google.com/spreadsheets/d/1bqgZnRqjzJdKg8t2j96A9n7Q5UFL8uW9mZrP5eT2vuc/edit?usp=sharing) и предлагает правки. В макет пишет только после вашего подтверждения.

```
Figma (выделение) → тексты по MCP → TOV + глоссарий → таблица правок → Apply в слои
```

---

## Что нужно один раз

| Инструмент | Зачем |
|---|---|
| [Cursor](https://cursor.com) | Здесь живёт агент |
| [Bun](https://bun.sh) | Локальный мост к Figma на порту 3055 |
| Python 3 | Скачивает TOV и глоссарий из Google |
| Плагин [Cursor Talk to Figma MCP](https://www.figma.com/community/plugin/1485687494525374295/cursor-talk-to-figma-mcp) | Читает и меняет текст в файле |

### 1. Клонируйте репозиторий и откройте его в Cursor

```bash
git clone https://github.com/sirotap/udora-figma-copy-agent.git
cd udora-figma-copy-agent
```

В Cursor: **File → Open Folder** → эта папка. Не открывайте отдельный файл — skill и MCP подхватываются из корня проекта.

### 2. Установите Bun

```bash
curl -fsSL https://bun.sh/install | bash
```

Перезапустите терминал и проверьте: `bun --version`.

### 3. Включите MCP TalkToFigma

1. Cursor **Settings → MCP**.
2. В списке должен появиться сервер **TalkToFigma** из файла `.cursor/mcp.json`.
3. Включите его. Если Cursor просит разрешить `npx` — согласитесь.

Нужны Node.js / npm: MCP стартует командой `npx -y cursor-talk-to-figma-mcp@latest`.

### 4. Поставьте плагин в Figma

Откройте [Cursor Talk to Figma MCP](https://www.figma.com/community/plugin/1485687494525374295/cursor-talk-to-figma-mcp) → **Try it out** / **Open in Figma**. Дальше плагин запускается из меню **Plugins** в любом файле.

---

## Как пользоваться каждый раз

Делайте шаги **по порядку**. Если пропустить сокет, плагин останется красным: `Disconnected from server`.

### 1. Запустите мост

В корне репозитория:

```bash
./scripts/start_socket.sh
```

или:

```bash
bun scripts/figma_socket.ts
```

В терминале должно быть: `WebSocket server running on port 3055`. Окно **не закрывайте**, пока идёт вычитка.

### 2. Подключите макет

1. Откройте файл в Figma и выделите фреймы — не весь файл, а экраны к проверке.
2. **Plugins → Cursor Talk to Figma MCP**.
3. Порт `3055` → **Connect**.
4. Когда статус станет Connected, скопируйте **имя канала** (например `tf6bouxg`).

### 3. Попросите вычитку в Cursor

Откройте чат агента **в этом репозитории** и напишите канал плюс задачу:

```
Канал: tf6bouxg
Вычитай копирайт в выделенных макетах
```

Другие формулировки:

- «Проверь TOV и глоссарий, покажи правки»
- «Примени must-fix в макет»
- «Примени 1, 4, 7»
- «Примени все»

### 4. Подтвердите правки

По умолчанию агент **только показывает таблицу**. В Figma он пишет текст после:

- «примени»
- «только must-fix»
- списка номеров: «1, 3, 5»

Макет не перекладывается: меняются только текстовые слои.

---

## Что агент проверяет

1. Глоссарий — запрещённый или чужой термин, разные названия одного понятия на экране.
2. TOV — тон, ты/вы, регистр заголовков и CTA, валюты, типографика.
3. Смешение языков на одном экране.
4. UX-копирайт — плейсхолдеры, обрыв фразы, опечатки.

Язык макета определяется по тексту. Для EN берётся колонка `en` / `en_US`, для остальных — `es`, `pt_BR`, `fr`, `tr`, `pl`, `de`, `hu`, `it`, `ua`, `ar`, `az`, `kk`.

Серьёзность в таблице:

| Метка | Когда |
|---|---|
| **must-fix** | Глоссарий, опечатка, битый текст, чужой язык |
| **should-fix** | TOV, рассинхрон формулировок |
| **optional** | Можно короче, смысл тот же |

Агент не выдумывает правила сверх TOV и глоссария и не переписывает здоровый текст «для красоты».

---

## Бренд-материалы

Ссылки уже прописаны в `brand/sources.yaml`. Перед каждой вычиткой агент заново скачивает документы.

| Файл | Источник |
|---|---|
| TOV | [Grammar and Style Guidelines Global](https://docs.google.com/document/d/1YkxQOot4A_4TzAAElOpsaoaOZItLHQika0a19WtMLZk/edit?usp=sharing) |
| Глоссарий | [glossary_jul_26](https://docs.google.com/spreadsheets/d/1bqgZnRqjzJdKg8t2j96A9n7Q5UFL8uW9mZrP5eT2vuc/edit?usp=sharing) — листы b2b, b2c, common_terms, categories, subcategories, holidays |

Документы должны оставаться **Share → Anyone with the link → Viewer**. Иначе скрипт `python3 scripts/fetch_brand.py` получит страницу логина.

Кэш лежит в `brand/cache/` и в git не попадает.

---

## Если что-то не работает

**Плагин: Disconnected from server**  
Не запущен `./scripts/start_socket.sh`. Порт 3055 должен слушаться на этой же машине, не в VPN-изоляции.

**Агент не видит файл / Not connected to Figma**  
Пришлите в чат имя канала из плагина. Плагин и Cursor должны быть на одном канале.

**Канал есть, текстов нет**  
Выделите фреймы в Figma и оставьте плагин открытым. Без выделения агент не сканирует всю страницу.

**Google вернул login page**  
Документ закрыт. Откройте доступ по ссылке или попросите владельца TOV/глоссария.

**MCP TalkToFigma серый в Settings**  
Включите тумблер. Проверьте, что открыта папка репозитория, а не родительский диск.

**Правки применились не туда**  
Агент трогает только выбранные фреймы. Проверьте выделение до «примени».

---

## Для команды

Репозиторий публичный: любой коллега с Cursor клонирует и работает локально. TOV и глоссарий общие, правки в Figma идут в тот файл, который открыт у человека.

Обновить skill или инструкцию — через pull request в этот репозиторий. Менять формулировки бренда — в Google Doc / Sheet, не в коде.
