# Udora Figma Copy Agent

Вычитка копирайта в Figma по [TOV](https://docs.google.com/document/d/1YkxQOot4A_4TzAAElOpsaoaOZItLHQika0a19WtMLZk/edit?usp=sharing) и [глоссарию](https://docs.google.com/spreadsheets/d/1bqgZnRqjzJdKg8t2j96A9n7Q5UFL8uW9mZrP5eT2vuc/edit?usp=sharing).

Коллегам **не нужно клонировать GitHub**. Плагин ставится внутри Cursor.

---

## Для коллег: подключить за 2 минуты

### 1. Поставьте плагин в Cursor

В любом чате агента вставьте:

```
/add-plugin https://github.com/sirotap/udora-figma-copy-agent
```

Нажмите **Add Plugin** и выберите установку **для пользователя** (User), не только для одного проекта. После этого skill и MCP TalkToFigma появятся во всех ваших чатах.

Если `/add-plugin` не сработает — откройте **Customize** в боковой панели Cursor → Plugins → вставьте ту же ссылку.

Запасной клик для MCP Figma: [установить TalkToFigma](cursor://anysphere.cursor-deeplink/mcp/install?name=TalkToFigma&config=eyJjb21tYW5kIjoibnB4IiwiYXJncyI6WyIteSIsImN1cnNvci10YWxrLXRvLWZpZ21hLW1jcEBsYXRlc3QiXX0=).

### 2. Один раз поставьте плагин в Figma

[Cursor Talk to Figma MCP](https://www.figma.com/community/plugin/1485687494525374295/cursor-talk-to-figma-mcp) → Open in Figma.

### 3. Вычитайте макет

1. В Figma выделите фреймы.
2. Запустите плагин, порт **3055**, **Connect**, скопируйте имя канала.
3. В Cursor напишите:

```
Канал: tf6bouxg
Вычитай копирайт
```

или команду `/review-copy`.

Агент сам подтянет TOV и глоссарий из Google Docs. В макет пишет только после «примени» / «только must-fix» / номеров строк.

Если плагин Figma красный (**Disconnected**), в том же чате напишите «подключи Figma» — агент поднимет мост на порту 3055. Для этого на компьютере нужен [Bun](https://bun.sh) (ставится один раз: `curl -fsSL https://bun.sh/install | bash`).

---

## Что проверяет агент

1. Глоссарий — чужой термин, разные названия одного понятия.
2. TOV — тон, ты/вы, регистр CTA, валюты, типографика.
3. Смешение языков на экране.
4. Плейсхолдеры, обрывы, опечатки.

| Метка | Когда |
|---|---|
| **must-fix** | Глоссарий, опечатка, битый текст, чужой язык |
| **should-fix** | TOV, рассинхрон |
| **optional** | Можно короче, смысл тот же |

---

## Если вы админ команды Cursor

Чтобы плагин появился у всех сам: **Dashboard → Plugins → Add Marketplace** → импортируйте `https://github.com/sirotap/udora-figma-copy-agent`. Режим установки **Default On** или **Required**. Тогда коллегам останется только Figma-плагин и Bun.

---

## Для разработки репозитория

Клон нужен только тем, кто меняет skill или скрипты.

```bash
git clone https://github.com/sirotap/udora-figma-copy-agent.git
cd udora-figma-copy-agent
./scripts/start_socket.sh
```

TOV и глоссарий задаются в `brand/sources.yaml`. Кэш в `brand/cache/` в git не попадает.
