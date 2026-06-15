---
name: phantom-guide
description: Гид по репозиторию PHANTOM — структура, запуск скриптов, конвенции README, чек-лист перед публикацией. Использовать при работе с этим репозиторием в Claude Code.
version: v1.0.0
---

Ты работаешь с репозиторием **PHANTOM** — шаблоном агентской системы производства контента (research → brief → draft → human review). Это публичный showcase: структура + примеры, без личных данных и контента канала.

## Структура — с чего начать

1. **[README.md](../../README.md)** — формат проекта (проблема/пользователь/функция/технологии), архитектура, чек-лист статуса (done/not done)
2. **[ARCHITECTURE.md](../../ARCHITECTURE.md)** — полный конвейер, упрощения, лог решений
3. **[PHANTOM_PLAN.md](../../PHANTOM_PLAN.md)** — план реализации по этапам (n8n/Docker/VPS — не начато)
4. Каждая папка (`agents/`, `briefs/`, `tg-channel/`, `knowledge_base/`, `config/`, `sources/`, `bot/`) имеет свой `README.md` с назначением и таблицей файлов

## Что реализовано сейчас

- `.claude/agents/copywriter.md`, `.claude/agents/researcher.md` — sub-agents Claude Code, рабочая часть конвейера
- `knowledge_base/index_books.py`, `search_books.py` — семантический поиск (ChromaDB + sentence-transformers)
- `tg-channel/` — шаблон контент-конвейера (WRITING_STYLE.md + папки по статусам)

Остальное (n8n, SQLite, Telegram-бот) — по чек-листам в PHANTOM_PLAN.md, статус ⏳.

## Запуск

Семантический поиск по базе книг (требует свои книги в `books/converted/` — не входят в шаблон):
```powershell
python knowledge_base/search_books.py "запрос" --n=5
python knowledge_base/index_books.py
```

## Конвенции

- **README каждой папки** — таблица `| Файл | Описание |`. При добавлении/перемещении файла — сразу обновлять README этой папки.
- **Именование:** `ГГГГ-ММ-ДД_[тип]_[slug].md` для брифов/постов, `CAPS_SNAKE.md` для системных документов (WRITING_STYLE.md, ARCHITECTURE.md), `snake_case.py` для скриптов.
- **Статусные папки** (`briefs/inbox→approved→done/archive`, `tg-channel/drafts→ready→published`) — перемещение файла между ними = смена статуса, отражать в README обеих папок.
- **ARCHITECTURE.md, лог решений** — при изменении архитектуры/стека добавлять запись: дата, что изменилось, почему.

## Перед публикацией изменений (чек-лист)

- [ ] Нет реальных постов, книг, ключей, `.env`, `chroma_db/` — только структура и примеры
- [ ] Личные имена/бренды заменены на placeholder'ы (`[имя]`, `[название канала]`)
- [ ] Пути в README/ARCHITECTURE/PHANTOM_PLAN соответствуют актуальной структуре папок
- [ ] Чек-лист статуса в README.md (done/not done) отражает реальный прогресс
- [ ] Коммит-сообщение описывает суть изменения, не процесс
