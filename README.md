# Udora Figma Copy Agent

Командный агент в Cursor: вычитывает копирайт в макетах Figma по Tone of Voice и глоссарию, предлагает правки и по подтверждению записывает их в файл.

Работает через MCP **TalkToFigma**: Cursor читает выделенные фреймы и меняет текстовые слои. Репозиторий общий — не личный skill на одной машине.

## Что нужно каждому в команде

1. Cursor, [Bun](https://bun.sh) и этот репозиторий.
2. Плагин Figma [Cursor Talk to Figma MCP](https://www.figma.com/community/plugin/1485687494525374295/cursor-talk-to-figma-mcp).
3. MCP `TalkToFigma` в Cursor Settings → MCP.
4. Локальный WebSocket на порту **3055** — без него плагин показывает Disconnected:

```bash
bun scripts/figma_socket.ts
```

## Google Docs

Вставьте ссылки в `brand/sources.yaml`:

```yaml
tov: "https://docs.google.com/document/d/.../edit"
glossary: "https://docs.google.com/document/d/.../edit"
```

Каждый документ: **Share → Anyone with the link → Viewer**. Подойдут и Google Sheets.

Агент при каждом прогоне забирает свежую версию (`python3 scripts/fetch_brand.py`). Кэш лежит в `brand/cache/` и в git не коммитится.

## Как вызывать

1. Откройте макет в Figma, выделите фреймы.
2. Запустите плагин **Cursor Talk to Figma MCP** и скопируйте имя канала.
3. В Cursor, в этом репозитории, напишите например:
   - «Вычитай копирайт в выделенных макетах»
   - «Проверь TOV и глоссарий, покажи правки»
   - «Примени must-fix в макет»
4. Если агент не видит Figma — пришлите имя канала, он сделает `join_channel`.

По умолчанию агент **только рекомендует**. В макет пишет после «примени» / списка номеров / «только must-fix».

## Поток

```
Figma selection → scan text → TOV + glossary → таблица правок → apply в текстовые слои
```
