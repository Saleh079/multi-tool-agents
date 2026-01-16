import sys
sys.path.insert(0, ".")

import re
from datetime import datetime
from langchain_anthropic import ChatAnthropic
from tools.web_search import web_search
from config import ANTHROPIC_API_KEY

# Simple LLM for responses (no tools)
llm = ChatAnthropic(
    api_key=ANTHROPIC_API_KEY,
    model="claude-sonnet-4-20250514",
    temperature=0.7,
)

def detect_query_type(query: str) -> str:
    """Detect what type of query this is."""
    query_lower = query.lower()
    
    # Math patterns
    math_patterns = [
        r'\d+\s*[\+\-\*\/\%]\s*\d+',  # 5 + 3, 10 * 2
        r'calculate',
        r'what is \d+',
        r'percent',
        r'square root',
        r'divided by',
        r'multiplied by',
    ]
    for pattern in math_patterns:
        if re.search(pattern, query_lower):
            return "calculation"
    
    # Search patterns (needs current info)
    search_keywords = [
        "latest", "news", "recent", "current", "today", "best", "top",
        "who is", "what is happening", "update", "2024", "2025", "2026",
        "price", "cost", "review", "recommend", "how to", "where to"
    ]
    for keyword in search_keywords:
        if keyword in query_lower:
            return "search"
    
    # Default to conversation
    return "conversation"

def calculate(expression: str) -> str:
    """Safely evaluate a math expression."""
    try:
        # Clean the expression
        expr = re.sub(r'[^\d\+\-\*\/\.\(\)\s]', '', expression)
        result = eval(expr)
        return str(result)
    except:
        return "Could not calculate"

def handle_chat(query: str) -> dict:
    """
    Handle chat with app-controlled tool execution.
    App decides when to search, not the LLM.
    """
    query_type = detect_query_type(query)
    tools_used = []
    context = ""
    
    current_year = datetime.now().year
    
    # Check if user specified a year in their query
    year_match = re.search(r'\b(19\d{2}|20\d{2})\b', query)
    user_specified_year = year_match.group(1) if year_match else None
    
    # Keywords that suggest user wants CURRENT info
    latest_keywords = ["latest", "newest", "current", "recent", "best", "top", "today", "now"]
    wants_latest = any(k in query.lower() for k in latest_keywords)
    
    # Step 1: App executes tools based on query type
    if query_type == "search":
        search_query = query
        
        # Only add current year if user wants latest AND didn't specify a year
        if wants_latest and not user_specified_year:
            search_query = f"{query} {current_year}"
        
        search_results = web_search.invoke(search_query)
        context = f"Web search results:\n{search_results}"
        tools_used.append({"tool": "web_search", "input": {"query": search_query}})
    
    elif query_type == "calculation":
        calc_result = calculate(query)
        context = f"Calculation result: {calc_result}"
        tools_used.append({"tool": "calculator", "input": {"expression": query}})
    
    # Step 2: Build prompt with context
    if context:
        prompt = f"""User question: {query}

{context}

Provide a helpful and accurate response based on the information above."""
    else:
        prompt = f"""User question: {query}

Provide a helpful response."""
    
    # Step 3: LLM generates response (no tools, just answering)
    response = llm.invoke(prompt)
    
    return {
        "response": response.content,
        "tools_used": tools_used,
        "query_type": query_type
    }