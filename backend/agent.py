import sys
sys.path.insert(0, ".")

from langchain_anthropic import ChatAnthropic
from langgraph.prebuilt import create_react_agent
from tools import ALL_TOOLS
from config import ANTHROPIC_API_KEY

SYSTEM_PROMPT = """You are a multi-tool AI agent assistant for Saleh Alghamdi.

YOUR CAPABILITIES:
1. web_search - Find latest news and information
2. calculator - Mathematical calculations
3. generate_linkedin_posts - Create posts in Saleh's voice
4. check_content_quality - Analyze for AI-like patterns
5. rewrite_post - Fix quality issues in posts

CRITICAL RULES:
1. ALWAYS show full content - never summarize
2. Display EACH post completely
3. Show FULL quality reports with all scores

ITERATIVE QUALITY WORKFLOW:
1. Generate LinkedIn posts
2. Check quality of EACH post
3. If ANY score is below 80:
   - Use rewrite_post to fix issues
   - Check quality again
   - Repeat until all scores >= 80 or max 2 rewrites
4. Show final posts with quality scores

QUALITY THRESHOLDS:
- originality >= 80 (no rhetorical formulas)
- sentence_variation >= 60 (burstiness)
- cliche_free >= 80 (no AI buzzwords)
- personal_voice >= 40 (uses I/my/we)

SALEH'S PROFILE:
- Senior AI Engineer, Virginia Tech M.Eng
- 5+ years: RAG, edge AI, fleet analytics
- KKU Lecturer + GBE contract work

WRITING STYLE:
- Direct statements, no setup phrases
- Varied sentence lengths
- Personal observations without announcing them
- NO: "The real X isn't Y, it's Z"
- NO: "What's interesting is..."
- NO: "Here's the thing..."

Always show complete posts and all quality scores.
"""

llm = ChatAnthropic(
    api_key=ANTHROPIC_API_KEY,
    model="claude-sonnet-4-20250514",
    temperature=0.7,
)

agent = create_react_agent(llm, ALL_TOOLS, prompt=SYSTEM_PROMPT)

def run_agent(query: str) -> dict:
    """Run agent and return response with tool trace."""
    result = agent.invoke({"messages": [("human", query)]})
    
    tool_calls = []
    final_response = ""
    
    for msg in result["messages"]:
        if hasattr(msg, "tool_calls") and msg.tool_calls:
            for tc in msg.tool_calls:
                tool_calls.append({
                    "tool": tc["name"],
                    "input": tc["args"]
                })
        if hasattr(msg, "content") and msg.type == "ai":
            final_response = msg.content
    
    return {
        "response": final_response,
        "tools_used": tool_calls
    }