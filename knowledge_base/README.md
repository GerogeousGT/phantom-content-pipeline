# knowledge_base

База знаний PHANTOM — семантический поиск по книгам для агента-копирайтера.

## Что сюда кладём

Скрипты индексации и поиска + векторная БД ChromaDB. Исходники книг (в `.gitignore`, не публикуются) — в `../../books/`.

## Файлы

| Файл | Описание |
|---|---|
| [search_books.py](search_books.py) | Семантический поиск по базе — вызывается агентом-копирайтером |
| [index_books.py](index_books.py) | Нарезает тексты на чанки, создаёт эмбеддинги, загружает в ChromaDB |
| chroma_db/ | Векторная БД (генерируется локально, не публикуется) |

## Использование

Поиск по базе знаний:
```powershell
python phantom/knowledge_base/search_books.py "тревога и страх смерти"
python phantom/knowledge_base/search_books.py "незавершённый гештальт" --n=3
```

Пересобрать индекс (после добавления книг):
```powershell
python books/convert_books.py
python phantom/knowledge_base/index_books.py
```
