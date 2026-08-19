---
name: figma-copy-review
description: Reviews and corrects UI copy in Figma mockups against Udora Tone of Voice and glossary, then applies approved text edits in the file. Use when the user asks to proofread, вычитать, вычитка, copy review, TOV, glossary, копирайт in Figma макетах, or to apply copy changes via TalkToFigma MCP.
---

# Figma copy review

Read this skill before touching Figma copy. Brand sources live in Google Docs; Figma edits go through TalkToFigma MCP.

## Tools

TalkToFigma: `join_channel`, `get_selection`, `read_my_design`, `scan_text_nodes`, `set_selections`, `set_text_content`, `set_multiple_text_contents`.

Brand fetch. Prefer the local script if this repo is open; otherwise download it:

```bash
if [ -f scripts/fetch_brand.py ]; then
  python3 scripts/fetch_brand.py
else
  curl -fsSL https://raw.githubusercontent.com/sirotap/udora-figma-copy-agent/main/scripts/fetch_brand.py -o /tmp/udora_fetch_brand.py
  python3 /tmp/udora_fetch_brand.py
fi
```

Then read the printed `tov.txt` / `glossary.txt` paths. Defaults are the Udora Google Doc and Sheet. If fetch fails but cache files exist, say so and continue on cache.

If port 3055 is not listening, start the Figma socket in the background:

```bash
if [ -f scripts/figma_socket.ts ]; then
  bun scripts/figma_socket.ts
else
  curl -fsSL https://raw.githubusercontent.com/sirotap/udora-figma-copy-agent/main/scripts/figma_socket.ts -o /tmp/udora_figma_socket.ts
  bun /tmp/udora_figma_socket.ts
fi
```

If `bun` is missing, tell the user to install it from https://bun.sh (one command) or click Connect only after the socket is up.

## Workflow

Copy this checklist:

```
Copy review:
- [ ] Brand guides loaded
- [ ] Figma channel connected
- [ ] Selection + text nodes scanned
- [ ] Recommendations shown
- [ ] User chose what to apply
- [ ] Edits written to Figma
```

### 1. Load brand

Run the brand fetch command above. Treat TOV + glossary as the only source of truth. Do not invent extra brand rules.

- `tov.txt` is Grammar and Style Guidelines Global (RU + EN). Use the language section that matches the mockup.
- `glossary.txt` is a multilingual table with sheets `b2b`, `b2c`, `common_terms`, `categories`, `subcategories`, `holidays`. Column `term` is the Russian source; pick `en` / `en_US` / `es` / `pt_BR` / `fr` / `tr` / `pl` / `de` / `hu` / `it` / `ua` / `ar` / `az` / `kk` from the screen locale.
- Detect locale from the selected copy first. Do not mix locales on one screen unless the file is explicitly multilingual.
- Addressing (ты / вы / tú / siz / você / vous) is defined in TOV per language. Follow that section, not a generic formal/informal guess.

### 2. Connect Figma

If `get_selection` fails, ask for the channel name from the Figma plugin **Cursor Talk to Figma MCP**, then `join_channel`.

### 3. Read copy

1. `get_selection` (or `read_my_design`).
2. For each selected frame/group, `scan_text_nodes` with that `nodeId`.
3. If nothing is selected, ask the user to select frames in Figma. Do not scan the whole page unless they explicitly ask.

Skip from review (still list in a short "ignored" note if many): empty strings, lone numbers, dates, version labels, component names that are not UI copy.

Group identical strings that should stay identical. One recommendation → many `nodeId`s.

### 4. Review

Check each string against, in this order:

1. **Glossary** — forbidden/wrong term, missing preferred term, inconsistent naming of the same concept on one screen
2. **TOV** — tone, address (ты/вы), formality, banned constructions
3. **Language mix** — unexpected English in RU UI or the reverse, unless the glossary allows it
4. **UX copy** — unclear CTA, truncated thought, placeholder/Lorem, double spaces, punctuation
5. **Meaning** — do not change product meaning, legal lines, or numbers unless the glossary says so

Every recommendation must cite the rule (glossary term or TOV line). If nothing is wrong, say the screen is clean. Do not rewrite healthy copy for style preference.

Severity:

- `must-fix` — glossary violation, typo, broken/placeholder copy
- `should-fix` — TOV mismatch, inconsistency
- `optional` — shorter/clearer without changing meaning

### 5. Show recommendations

Use this format (Russian):

```markdown
## Вычитка: <frame name>

N правок: X must-fix, Y should-fix, Z optional

| # | Где | Сейчас | Предлагаю | Почему | Тип |
|---|-----|--------|-----------|--------|-----|
| 1 | Button / Primary | Get started | Начать | Глоссарий: CTA на языке экрана | must-fix / glossary |
```

Keep `nodeId` in your notes, not in the table, unless the user asks. After the table, ask what to apply: all, must-fix only, or selected numbers.

**Do not write to Figma until the user confirms**, unless they already said «примени», «apply», or «исправь в макете».

### 6. Apply

1. `set_selections` on nodes being changed so the user sees them.
2. Prefer one `set_multiple_text_contents` per parent frame (`nodeId` = scanned frame, `text` = `[{nodeId, text}, ...]`).
3. If a batch fails, fall back to `set_text_content` per node.
4. Report what was applied vs skipped.

Do not change layout, colors, or non-text nodes.

## Modes

| User says | Action |
|-----------|--------|
| вычитай / review / TOV | Recommend only |
| примени / apply / исправь в макете | Review if needed, then write text |
| только must-fix | Apply that severity |
| 1, 3, 5 | Apply those rows |
