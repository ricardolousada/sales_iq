
import json
import re
from pathlib import Path
from datetime import datetime, timezone
from services.portfolio_ingestion import ingest_document
from services.vector_store import delete_document_chunks


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "data"
PORTFOLIO_REGISTRY_PATH = DATA_PATH / "portfolios.json"


def load_portfolios() -> dict:
    """
    Load the portfolio registry from disk.
    If the file does not exist, return an empty registry.
    """

    DATA_PATH.mkdir(parents=True, exist_ok=True)

    if not PORTFOLIO_REGISTRY_PATH.exists():
        return {"companies": []}

    with open(PORTFOLIO_REGISTRY_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def save_portfolios(data: dict) -> None:
    """
    Save the portfolio registry to disk.
    """

    DATA_PATH.mkdir(parents=True, exist_ok=True)

    with open(PORTFOLIO_REGISTRY_PATH, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def generate_company_id(company_name: str) -> str:
    """
    Generate a stable company ID from its name.

    Example:
    IT-4-ALL -> it_4_all
    """

    company_id = company_name.strip().lower()

    # Replace non-alphanumeric characters with underscores
    company_id = re.sub(r"[^a-z0-9]+", "_", company_id)

    # Remove leading and trailing underscores
    company_id = company_id.strip("_")

    return company_id


def register_company(company_name: str) -> dict:
    """
    Register a portfolio-owning company.
    If it already exists, return the existing record.
    """

    if not company_name or not company_name.strip():
        raise ValueError("Company name cannot be empty.")

    portfolios = load_portfolios()

    company_id = generate_company_id(company_name)

    # Check if company already exists
    for company in portfolios["companies"]:
        if company["company_id"] == company_id:
            return company

    new_company = {
        "company_id": company_id,
        "company_name": company_name.strip(),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "documents": []
    }

    portfolios["companies"].append(new_company)

    save_portfolios(portfolios)

    return new_company


def add_document_to_company(company_id: str, document_info: dict) -> dict:
    """
    Register an ingested document under its portfolio-owning company.
    """

    portfolios = load_portfolios()

    for company in portfolios["companies"]:
        if company["company_id"] == company_id:

            document_record = {
                "document_id": document_info["document_id"],
                "source_file": Path(document_info["source_file"]).name,
                "total_chunks": document_info["total_chunks"],
                "ingestion_date": datetime.now(timezone.utc).isoformat(),
                "status": document_info["status"]
            }

            # Avoid registering the same document twice
            for document in company["documents"]:
                if document["document_id"] == document_record["document_id"]:
                    return document

            company["documents"].append(document_record)

            save_portfolios(portfolios)

            return document_record

    raise ValueError(f"Company ID '{company_id}' not found.")


def get_company_documents(company_id: str) -> list:
    """
    Return all registered documents for a company.
    """

    portfolios = load_portfolios()

    for company in portfolios["companies"]:
        if company["company_id"] == company_id:
            return company["documents"]

    return []


def ingest_company_document(company_id: str, file_path: str) -> dict:
    """
    Ingest a document into ChromaDB and register it
    under the selected portfolio-owning company.
    """

    # Check that the company exists
    portfolios = load_portfolios()

    company_exists = any(
        company["company_id"] == company_id
        for company in portfolios["companies"]
    )

    if not company_exists:
        raise ValueError(f"Company ID '{company_id}' not found.")

    # Validate file type
    allowed_extensions = {".pdf", ".docx", ".txt"}
    file_extension = Path(file_path).suffix.lower()

    if file_extension not in allowed_extensions:
        raise ValueError(
            f"Unsupported file type: {file_extension}"
        )

    # Step 1: Ingest document into ChromaDB
    ingestion_result = ingest_document(
        file_path=file_path,
        company_id=company_id
    )

    # Step 2: Register document in portfolio registry
    document_record = add_document_to_company(
        company_id=company_id,
        document_info=ingestion_result
    )

    return document_record

def delete_company_document(company_id: str, document_id: str) -> bool:
    """
    Delete a document from ChromaDB and the portfolio registry.
    """

    portfolios = load_portfolios()

    for company in portfolios["companies"]:

        if company["company_id"] == company_id:

            document_exists = any(
                document["document_id"] == document_id
                for document in company["documents"]
            )

            if not document_exists:
                return False

            # Delete document chunks from ChromaDB
            delete_document_chunks(document_id)

            # Remove document from registry
            company["documents"] = [
                document for document in company["documents"]
                if document["document_id"] != document_id
            ]

            save_portfolios(portfolios)

            return True

    return False


def get_all_companies() -> list:
    """
    Return all registered portfolio-owning companies.
    """

    portfolios = load_portfolios()

    return portfolios["companies"]
