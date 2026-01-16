from langchain_core.tools import tool

@tool
def rewrite_post(original_post: str, issues: str) -> str:
    """
    Rewrite a LinkedIn post to fix identified quality issues.
    Use this after check_content_quality finds problems.
    
    Args:
        original_post: The post that needs improvement
        issues: The issues identified by the quality checker
    
    Returns: Instructions for rewriting
    """
    
    prompt = f"""
REWRITE TASK:

The following LinkedIn post has quality issues that make it sound AI-generated:

ORIGINAL POST:
{original_post}

ISSUES TO FIX:
{issues}

REWRITE RULES:
1. Remove ALL rhetorical formulas:
   - BAD: "The real challenge isn't X, it's Y" 
   - GOOD: "Y matters more than X because..."
   
   - BAD: "It's not about X, it's about Y"
   - GOOD: Just state Y directly
   
   - BAD: "What's interesting is..."
   - GOOD: Just state the interesting thing

2. Vary sentence structure:
   - Mix short sentences (5-8 words) with medium (12-18 words)
   - Start sentences differently (not all with "The" or "I")
   
3. Be direct:
   - Remove setup phrases, get to the point
   - State observations without announcing them
   
4. Keep the same core insight, just express it more naturally

REWRITE THE POST NOW:
"""
    return prompt