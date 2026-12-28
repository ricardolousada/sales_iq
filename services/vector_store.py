
import chromadb
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CHROMA_PATH = PROJECT_ROOT / "chroma_db"


def get_chroma_client():
    return chromadb.PersistentClient(path=str(CHROMA_PATH))


def get_portfolio_collection():
    client = get_chroma_client()

    collection = client.get_or_create_collection(
        name="salesiq_portfolio",
        metadata={
            "description": "IT service portfolio knowledge base",
            "hnsw:space": "cosine"
        }
    )

    return collection


def delete_document_chunks(document_id: str) -> int:
    """
    Delete all ChromaDB chunks belonging to a document.
    Returns the number of deleted chunks.
    """

    collection = get_portfolio_collection()

    results = collection.get(
        where={"document_id": document_id},
        include=[]
    )

    ids = results["ids"]

    if ids:
        collection.delete(ids=ids)

    return len(ids)
