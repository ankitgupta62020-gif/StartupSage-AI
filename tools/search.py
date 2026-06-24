from duckduckgo_search import DDGS
from typing import List, Dict, Any
from utils.logger import setup_logger

logger = setup_logger("tools.search")

def web_search(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
    """Performs a web search using DuckDuckGo Search.
    
    Returns a list of dicts with keys: 'title', 'href', 'body'.
    """
    logger.info(f"Performing search for query: '{query}'")
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
            logger.info(f"Successfully retrieved {len(results)} search results.")
            return [
                {
                    "title": r.get("title", ""),
                    "href": r.get("href", ""),
                    "body": r.get("body", "")
                }
                for r in results
            ]
    except Exception as e:
        logger.error(f"Error during DuckDuckGo search: {e}. Returning empty list.")
        return []

def search_market_trends(industry: str, market: str) -> str:
    """Searches for market demand, sizes, and trends, and returns a compiled summary."""
    queries = [
        f"{industry} market size growth trends {market}",
        f"{industry} industry outlook statistics {market}"
    ]
    
    summary = []
    for query in queries:
        results = web_search(query, max_results=3)
        if results:
            summary.append(f"--- Search Results for '{query}' ---")
            for idx, r in enumerate(results):
                summary.append(f"[{idx+1}] {r['title']}\nURL: {r['href']}\nSnippet: {r['body']}\n")
                
    if not summary:
        return "No real-time market search results found. Proceeding with AI internal knowledge base."
        
    return "\n".join(summary)

def search_competitors(idea: str, industry: str, market: str) -> str:
    """Searches for existing competitors, sites, or solutions in the space."""
    queries = [
        f"top competitors in {industry} {market}",
        f"companies doing {idea} in {market}"
    ]
    
    summary = []
    for query in queries:
        results = web_search(query, max_results=3)
        if results:
            summary.append(f"--- Search Results for '{query}' ---")
            for idx, r in enumerate(results):
                summary.append(f"[{idx+1}] {r['title']}\nURL: {r['href']}\nSnippet: {r['body']}\n")
                
    if not summary:
        return "No competitor search results found. Proceeding with AI internal knowledge base."
        
    return "\n".join(summary)
