"""RAG retriever over filing excerpts using ChromaDB.

Lazy-imports chromadb so the app boots in mock mode without it installed.
Call build_store() once (via scripts/ingest_filings.py) before querying.
"""
from pathlib import Path
from backend.config import settings


def build_store() -> None:
    """Ingest all filings into the Chroma vector store."""
    import chromadb
    from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

    client = chromadb.PersistentClient(path=str(settings.chroma_dir))
    ef = DefaultEmbeddingFunction()
    collection = client.get_or_create_collection("filings", embedding_function=ef)

    for filing_path in settings.filings_dir.glob("*.md"):
        ticker = filing_path.stem
        text = filing_path.read_text()
        chunks = _chunk(text, size=400, overlap=50)
        ids = [f"{ticker}_chunk_{i}" for i in range(len(chunks))]
        metadatas = [{"ticker": ticker}] * len(chunks)
        collection.upsert(documents=chunks, ids=ids, metadatas=metadatas)

    print(f"Ingested {collection.count()} chunks into Chroma.")


def retrieve(ticker: str, query: str, k: int = 5) -> list[str]:
    """Return the top-k most relevant excerpts for a ticker and query."""
    try:
        import chromadb
        from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

        client = chromadb.PersistentClient(path=str(settings.chroma_dir))
        ef = DefaultEmbeddingFunction()
        collection = client.get_collection("filings", embedding_function=ef)

        results = collection.query(
            query_texts=[query],
            n_results=min(k, collection.count()),
            where={"ticker": ticker},
        )
        return results["documents"][0] if results["documents"] else []
    except Exception:
        # Fall back to returning the full filing text if Chroma is unavailable
        path = settings.filings_dir / f"{ticker}.md"
        if path.exists():
            text = path.read_text()
            return [text[:2000]]
        return []


def _chunk(text: str, size: int = 400, overlap: int = 50) -> list[str]:
    words = text.split()
    chunks, i = [], 0
    while i < len(words):
        chunk = " ".join(words[i : i + size])
        chunks.append(chunk)
        i += size - overlap
    return chunks
