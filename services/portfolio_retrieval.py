
from services.embedding_service import generate_embedding
from services.vector_store import get_portfolio_collection


def search_portfolio(
    query: str,
    company_id: str,
    n_results: int = 5
) -> list[dict]:
    """
    Search the portfolio using semantic similarity.
    """

    # Step 1: Generate embedding for the search query
    query_embedding = generate_embedding(query)

    # Step 2: Connect to ChromaDB
    collection = get_portfolio_collection()

    # Step 3: Search the collection
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        where={"company_id": company_id}
    )

    # Step 4: Format the results
    retrieved_chunks = []

    for index, document in enumerate(results["documents"][0]):

        retrieved_chunks.append({
            "content": document,
            "metadata": results["metadatas"][0][index],
            "distance": results["distances"][0][index]
        })

    return retrieved_chunks


def format_portfolio_context(results: list[dict]) -> str:
    """
    Format retrieved portfolio chunks into readable context
    for an AI agent.

    Args:
        results: List of retrieved chunks from search_portfolio().

    Returns:
        A formatted string containing the relevant portfolio information.
    """

    if not results:
        return "No relevant services found in the portfolio."

    context_parts = []

    context_parts.append("RELEVANT SERVICES FROM THE PORTFOLIO\n")

    for index, result in enumerate(results, start=1):

        content = result["content"]
        metadata = result["metadata"]

        source_file = metadata.get("source_file", "Unknown")
        chunk_index = metadata.get("chunk_index", "Unknown")

        section = (
            f"\nService information {index}\n"
            f"Source: {source_file}\n"
            f"Chunk: {chunk_index}\n\n"
            f"{content}\n"
            f"\n{'-' * 50}\n"
        )

        context_parts.append(section)

    return "\n".join(context_parts)

def retrieve_portfolio_context(
    query: str,
    company_id: str,
    n_results: int = 5
) -> str:
    """
    Retrieve and format relevant portfolio information
    for an AI agent.
    """

    results = search_portfolio(
        query=query,
        company_id=company_id,
        n_results=n_results
    )

    context = format_portfolio_context(results)

    return context
