from langchain_core.tools import tool

@tool
def generate_linkedin_posts(
    topic: str, 
    news_context: str,
    personal_work_context: str = None,
    tone: str = "engineer"  # "engineer" or "thought_leader"
) -> str:
    """
    Generate LinkedIn posts based on a topic and news context in Saleh's style.
    Use this after gathering news with web_search.
    
    Args:
        topic: What to post about
        news_context: The news/data from web_search
        personal_work_context: Optional - Saleh's related work to connect to the news
        tone: "engineer" (default, technical/practical) or "thought_leader" (industry commentary)
    
    Returns: Instructions for generating posts in Saleh's authentic voice
    """
    
    # Anti-cliché filter
    banned_phrases = [
        "Here's why this matters",
        "Let that sink in",
        "The question isn't whether",
        "But here's what caught my attention",
        "fascinating shift",
        "game-changer",
        "revolutionary",
    ]
    
    prompt = f"""
You are writing LinkedIn posts for Saleh Alghamdi, an AI/ML engineer with a direct, technical communication style.

AUTHOR PROFILE:
- Senior AI Engineer & Solutions Architect
- Virginia Tech M.Eng (Intelligent Systems)
- 5+ years production AI: RAG systems, edge AI, fleet analytics
- Built: Arabic RAG (1,500 users, 97% response time reduction), air-gapped GenAI, fleet optimization (20% cost cut)
- Current: KKU Lecturer + GBE contract work
- Expertise: LLMs, MLOps, Arabic NLP, edge deployment

TOPIC: {topic}

NEWS CONTEXT:
{news_context}

{f"SALEH'S RELATED WORK: {personal_work_context}" if personal_work_context else ""}

WRITING STYLE RULES:
1. Write like an ENGINEER, not a consultant or thought leader
2. Lead with specific data/numbers when available
3. Connect news to practical implications for AI engineers
4. Use natural, conversational language ("I've been watching...", "What stood out to me...")
5. NO engagement bait questions - end with observation or offer to share knowledge
6. NO hashtag spam - maximum 0-2 hashtags, or none at all
7. 150-200 words maximum
8. Technical specificity over buzzwords

BANNED PHRASES (never use these):
{', '.join(f'"{phrase}"' for phrase in banned_phrases)}

TONE: {"Technical and practical. Focus on 'what does this mean for AI engineers building production systems?'" if tone == "engineer" else "Industry insight while maintaining technical credibility"}

POST STRUCTURE OPTIONS:

Option 1 - News + Technical Analysis:
[Specific stat/development]
[Why it matters technically]
[Connection to real-world deployment]
[Optional: brief mention of related work if relevant]

Option 2 - Personal Observation:
[What Saleh noticed about the trend]
[Technical insight from his work]
[Implication for the field]

Option 3 - Contrarian Take:
[Acknowledge the hype]
[But here's what really matters...]
[Practical perspective]

IMPORTANT:
- If personal_work_context is provided, weave it in naturally (e.g., "I'm seeing this in my RAG deployments...")
- Don't force connections - if news isn't relevant to Saleh's work, just provide technical commentary
- Avoid "What do you think?" endings - instead try: "Curious if others are seeing this" or just end with the insight
- Skip hashtags unless truly relevant (max 2)

ADDITIONAL WRITING RULES:
- Avoid "The pattern is clear" - use "I'm seeing a pattern" instead
- Avoid "This matters for..." - use "For [audience], this changes..." instead
- One main point per post - don't cram 5 topics into 150 words
- If mentioning multiple examples, they should all support the same thesis
- Endings: either natural curiosity ("Curious if others...") or just end with the insight (no forced question)
- Cut tangents ruthlessly - every sentence should build the main argument

POST COHERENCE CHECK:
Before generating, ask: "Does every paragraph support one clear thesis?" If not, remove tangents.

Generate 2 post options with different angles on the same topic.

FORMAT:
---
POST OPTION 1:

[content]

---

POST OPTION 2:

[content]

---
"""
    return prompt