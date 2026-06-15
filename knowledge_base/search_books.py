from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer

CHROMA_DIR = Path(__file__).parent / "chroma_db"
MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

_model = None
_collection = None


def _get_collection():
    global _model, _collection
    if _collection is None:
        _model = SentenceTransformer(MODEL_NAME)
        client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        _collection = client.get_collection("psychology_books")
    return _collection, _model


def search_knowledge_base(query: str, n_results: int = 5, category: str = None) -> list[dict]:
    """
    Ищет релевантные отрывки в базе знаний по книгам.

    query      — поисковый запрос на русском
    n_results  — сколько отрывков вернуть
    category   — фильтр: "Гештальт" или "Экзистенционализм" (опционально)

    Возвращает список словарей:
      text, source, author, title, category, score
    """
    collection, model = _get_collection()

    embedding = model.encode([query]).tolist()

    where = {"category": category} if category else None

    results = collection.query(
        query_embeddings=embedding,
        n_results=n_results,
        where=where,
        include=["documents", "metadatas", "distances"],
    )

    output = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        output.append({
            "text": doc,
            "source": meta["source"],
            "author": meta["author"],
            "title": meta["title"],
            "category": meta["category"],
            "score": round(1 - dist, 3),  # cosine similarity
        })

    return output


if __name__ == "__main__":
    import sys
    args = sys.argv[1:]
    n = 5
    query_parts = []
    for arg in args:
        if arg.startswith("--n="):
            n = int(arg.split("=")[1])
        else:
            query_parts.append(arg)

    query = " ".join(query_parts) if query_parts else "тревога и экзистенциальный страх смерти"
    print(f"Запрос: «{query}» | результатов: {n}\n")
    print("=" * 60)

    results = search_knowledge_base(query, n_results=n)
    for i, r in enumerate(results, 1):
        print(f"\n[{i}] {r['author']} — {r['title']}")
        print(f"    Категория: {r['category']} | Релевантность: {r['score']}")
        print(f"\n{r['text'][:500]}")
        if len(r['text']) > 500:
            print("    ...")
        print("\n" + "-" * 60)
