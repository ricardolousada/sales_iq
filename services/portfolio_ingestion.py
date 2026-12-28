
from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone
from services.embedding_service import generate_embeddings
from services.vector_store import get_portfolio_collection

from services.document_processor import (
    extract_text_from_file,
    split_text_into_chunks
)


def prepare_document_chunks(
    file_path: str,
    company_id: str
) -> dict:
    """
    Extract a document, split it into chunks
    and generate technical metadata.
    """

    path = Path(file_path)

    # Generate a unique ID for this document
    document_id = str(uuid4())

    # Extract document text
    text = extract_text_from_file(str(path))

    # Split text into chunks
    chunks = split_text_into_chunks(
        text,
        chunk_size=1000,
        overlap=150
    )

    # Generate technical metadata
    ingestion_date = datetime.now(
        timezone.utc
    ).isoformat()

    metadatas = []
    ids = []

    for index, chunk in enumerate(chunks):

        ids.append(f"{document_id}_{index}")

        metadatas.append({
            "document_id": document_id,
            "company_id": company_id,
            "source_file": path.name,
            "file_type": path.suffix.lower(),
            "chunk_index": index,
            "ingestion_date": ingestion_date
        })

    return {
        "document_id": document_id,
        "chunks": chunks,
        "metadatas": metadatas,
        "ids": ids
    }


def ingest_document(file_path: str, company_id: str) -> dict:
    """
    Prepare, embed and store a document in ChromaDB.
    """

    # Step 1: Prepare document
    prepared = prepare_document_chunks(
        file_path=file_path,
        company_id=company_id
    )

    chunks = prepared["chunks"]

    # Step 2: Generate embeddings
    embeddings = generate_embeddings(chunks)

    # Step 3: Get ChromaDB collection
    collection = get_portfolio_collection()

    # Step 4: Store everything
    collection.add(
        ids=prepared["ids"],
        documents=chunks,
        embeddings=embeddings,
        metadatas=prepared["metadatas"]
    )

    return {
        "document_id": prepared["document_id"],
        "source_file": file_path,
        "total_chunks": len(chunks),
        "status": "success"
    }
