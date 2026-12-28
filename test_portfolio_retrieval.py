from services.portfolio_retrieval import retrieve_portfolio_context

company_id = "it_4_all"
query = "AI, data analytics and digital transformation services"

results = retrieve_portfolio_context(
    query=query,
    company_id=company_id,
    n_results=5
)

print("\n--- RETRIEVED PORTFOLIO CONTEXT ---\n")
print(results)