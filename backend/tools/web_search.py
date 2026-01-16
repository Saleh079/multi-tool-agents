import sys
sys.path.append("..")
from langchain_core.tools import tool
from tavily import TavilyClient
from config import TAVILY_API_KEY
from datetime import datetime

tavily = TavilyClient(api_key=TAVILY_API_KEY)

@tool
def web_search(query: str, days_back: int = 90) -> str:
    """
    Search the web for current information.
    Use for news, facts, real-time data, recent events.
    
    Args:
        query: Search query
        days_back: How many days back to search (default: 90 days for recency)
    """
    try:
        # Detect if query needs very recent results (news, today, latest, etc.)
        urgent_keywords = ["latest", "today", "breaking", "just", "now"]
        time_keywords = ["recent", "current", "2025", "2026"]
        
        if any(k in query.lower() for k in urgent_keywords):
            days_back = 30  # Last month for urgent queries
        elif any(k in query.lower() for k in time_keywords):
            days_back = 90  # Last 3 months for time-sensitive queries
        
        # Auto-append current year for time-sensitive queries
        current_year = datetime.now().year
        if any(k in query.lower() for k in time_keywords + urgent_keywords):
            if str(current_year) not in query:  # Don't duplicate year
                query = f"{query} {current_year}"
        
        # Use Tavily's days parameter for speed
        results = tavily.search(
            query=query,
            max_results=5,
            search_depth="advanced",
            days=days_back,  # Filter results to recent content
            include_domains=[],
            exclude_domains=[]
        )
        
        if not results.get("results"):
            return f"No results found for '{query}' in the last {days_back} days."
        
        # Format results with dates if available
        output = []
        for r in results["results"]:
            title = r.get("title", "No title")
            content = r.get("content", "")[:250]
            url = r.get("url", "")
            published_date = r.get("published_date", "")  # Some results include this
            
            date_info = f" ({published_date})" if published_date else ""
            output.append(f"**{title}**{date_info}\n{content}...\nSource: {url}\n")
        
        return "\n".join(output)
    
    except Exception as e:
        return f"Search failed: {str(e)}"