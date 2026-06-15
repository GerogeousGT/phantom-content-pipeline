import os
import re
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer

CONVERTED_DIR = Path(__file__).parent.parent.parent / "books" / "converted"
CHROMA_DIR = Path(__file__).parent / "chroma_db"
CHUNK_SIZE = 600      # слов
CHUNK_OVERLAP = 100   # слов

MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"


def split_into_chunks(text: str, chunk_size: int, overlap: int) -> list[str]:
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        if chunk.strip():
            chunks.append(chunk)
        start += chunk_size - overlap
    return chunks


def parse_filename(stem: str) -> tuple[str, str]:
    """Возвращает (автор, название) из имени файла."""
    parts = stem.split(" ", 1)
    if len(parts) == 2:
        return parts[0].strip(), parts[1].strip()
    return "", stem.strip()


def main():
    print("Загружаю модель эмбеддингов...")
    model = SentenceTransformer(MODEL_NAME)

    client = chromadb.PersistentClient(path=str(CHROMA_DIR))

    # Удаляем коллекцию если уже есть — чистая индексация
    try:
        client.delete_collection("psychology_books")
    except Exception:
        pass
    collection = client.create_collection(
        name="psychology_books",
        metadata={"hnsw:space": "cosine"}
    )

    total_chunks = 0

    for txt_file in sorted(CONVERTED_DIR.rglob("*.txt")):
        category = txt_file.parent.name  # Гештальт или Экзистенционализм
        author, title = parse_filename(txt_file.stem)

        text = txt_file.read_text(encoding="utf-8")
        text = re.sub(r'\s+', ' ', text).strip()

        chunks = split_into_chunks(text, CHUNK_SIZE, CHUNK_OVERLAP)
        if not chunks:
            print(f"  SKIP {txt_file.name} — пустой файл")
            continue

        print(f"  Индексирую: {txt_file.stem[:60]} ({len(chunks)} чанков)...")

        embeddings = model.encode(chunks, show_progress_bar=False).tolist()

        ids = [f"{txt_file.stem}_{i}" for i in range(len(chunks))]
        metadatas = [
            {
                "source": txt_file.stem,
                "author": author,
                "title": title,
                "category": category,
                "chunk_index": i,
            }
            for i in range(len(chunks))
        ]

        # Загружаем батчами по 100
        batch_size = 100
        for b in range(0, len(chunks), batch_size):
            collection.add(
                ids=ids[b:b+batch_size],
                embeddings=embeddings[b:b+batch_size],
                documents=chunks[b:b+batch_size],
                metadatas=metadatas[b:b+batch_size],
            )

        total_chunks += len(chunks)

    print(f"\n--- Готово ---")
    print(f"Всего чанков в базе: {total_chunks}")
    print(f"База сохранена: {CHROMA_DIR}")


if __name__ == "__main__":
    main()
