"""Build the ChromaDB vector store from data/filings/*.md.

Run once before starting the server in real (non-mock) mode:
    python scripts/ingest_filings.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.tools.filing_retriever import build_store

if __name__ == "__main__":
    print("Building Chroma vector store from filings...")
    build_store()
    print("Done. You can now run the server with real LLM mode.")
