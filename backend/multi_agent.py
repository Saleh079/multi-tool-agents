from langchain_anthropic import ChatAnthropic
from tools.content_checker import check_content_quality
from config import ANTHROPIC_API_KEY
import re

# Three separate agents with different settings
writer_agent = ChatAnthropic(
    api_key=ANTHROPIC_API_KEY,
    model="claude-sonnet-4-20250514",
    temperature=0.8,  # Creative
)

critic_agent = ChatAnthropic(
    api_key=ANTHROPIC_API_KEY,
    model="claude-sonnet-4-20250514",
    temperature=0.0,  # Deterministic
)

editor_agent = ChatAnthropic(
    api_key=ANTHROPIC_API_KEY,
    model="claude-sonnet-4-20250514",
    temperature=0.6,  # Balanced
)

WRITER_PROMPT = """You are writing a LinkedIn post for {author_name}.

{author_name}'S PROFILE:
{author_background}

PERSONAL CONTEXT:
{personal_context}

TOPIC: {topic}

NEWS CONTEXT:
{news}

RULES:
- Write like an engineer, not a marketer
- 150-200 words
- Direct statements, no setup phrases
- Vary sentence lengths
- Personal observations welcome
- 0-2 hashtags max
- NO: "Here's why this matters", "The real X isn't Y"

Write ONE post now:"""

EDITOR_PROMPT = """Rewrite this LinkedIn post to fix the issues below.

ORIGINAL POST:
{post}

ISSUES TO FIX:
{issues}

RULES FOR REWRITE:
1. Remove ALL rhetorical formulas ("The real X isn't Y, it's Z")
2. State insights directly without setup phrases
3. Vary sentence structure (mix short and long)
4. Keep the core message, just express it naturally
5. Maintain technical credibility

Write the improved post now:"""


def extract_score(quality_report: str) -> int:
    """Extract overall score from quality report."""
    match = re.search(r'Overall Score: (\d+)/100', quality_report)
    return int(match.group(1)) if match else 0


def extract_issues(quality_report: str) -> str:
    """Extract issues from quality report."""
    if "### Issues Found" in quality_report:
        issues_section = quality_report.split("### Issues Found")[1]
        if "### Suggestions" in issues_section:
            issues_section = issues_section.split("### Suggestions")[0]
        return issues_section.strip()
    return "No specific issues found"


def generate_quality_post(topic: str, news_context: str,
                          author_name: str = "Author",
                          author_background: str = "",
                          personal_context: str = "",
                          min_score: int = 75, 
                          max_iterations: int = 3) -> dict:
    """
    Multi-agent loop: Write → Critique → Edit → Critique until quality passes.
    """
    
    results = {
        "iterations": [],
        "final_post": "",
        "final_score": 0,
        "passed": False
    }
    
    # Step 1: Writer generates initial post
    writer_message = WRITER_PROMPT.format(topic=topic, news=news_context,
                                          author_name=author_name,
                                          author_background=author_background,
                                          personal_context=personal_context)
    
    response = writer_agent.invoke(writer_message)
    current_post = response.content
    
    try:
        for i in range(max_iterations):
            iteration = {"attempt": i + 1}
            
            # Step 2: Critic evaluates (deterministic, no context of writer)
            quality_report = check_content_quality.invoke(current_post)
            score = extract_score(quality_report)
            
            iteration["post"] = current_post
            iteration["score"] = score
            iteration["report"] = quality_report
            
            results["iterations"].append(iteration)
            
            # Check if passed
            if score >= min_score:
                results["final_post"] = current_post
                results["final_score"] = score
                results["passed"] = True
                break
            
            # Step 3: Editor rewrites (fresh agent, only sees post + issues)
            issues = extract_issues(quality_report)
            editor_message = EDITOR_PROMPT.format(post=current_post, issues=issues)
            
            response = editor_agent.invoke(editor_message)
            current_post = response.content

    except Exception as e:
        return {
            "error": str(e),
            "final_post": "",
            "final_score": 0,
            "iterations": [],
            "passed": False
        }
        
    
    # If we exhausted iterations
    if not results["passed"]:
        results["final_post"] = current_post
        results["final_score"] = score
    
    return results