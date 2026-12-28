import os
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

tavily_client = TavilyClient(
    api_key=os.getenv("TAVILY_API_KEY")
)

def search_company_information(query: str):

    results = tavily_client.search(
        query=query,
        search_depth="advanced",
        max_results=5
        )
    return results