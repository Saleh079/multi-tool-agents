import re
from langchain_core.tools import tool
from collections import Counter
import math

@tool
def check_content_quality(text: str) -> str:
    """
    Analyze text for AI-like patterns and suggest improvements.
    Returns quality scores and specific improvement suggestions.
    """
    
    results = {
        "scores": {},
        "issues": [],
        "suggestions": []
    }
    
    text_lower = text.lower()
    words = re.findall(r'\b[a-zA-Z]+\b', text_lower)
    word_count = len(words)
    
    # ---------------------------------------------------------
    # 1. CLICHE DETECTION
    # ---------------------------------------------------------
    ai_cliches = [
        "here's why this matters",
        "let that sink in", 
        "game-changer",
        "revolutionary",
        "at the end of the day",
        "it's worth noting",
        "in today's world",
        "the question isn't whether",
        "but here's the thing",
        "here's what caught my attention",
        "fascinating",
        "groundbreaking",
        "paradigm shift",
        "leverage",
        "synergy",
        "deep dive",
        "unpack",
        "double down",
        "move the needle",
        "game changer",
        "next level",
    ]
    
    found_cliches = [c for c in ai_cliches if c in text_lower]
    cliche_score = max(0, 100 - (len(found_cliches) * 15))
    results["scores"]["cliche_free"] = cliche_score
    
    if found_cliches:
        results["issues"].append(f"AI clichés detected: {', '.join(found_cliches)}")
        results["suggestions"].append("Replace generic phrases with specific observations")
    
    # ---------------------------------------------------------
    # 2. SENTENCE VARIATION (Burstiness)
    # ---------------------------------------------------------
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    if len(sentences) >= 3:
        lengths = [len(s.split()) for s in sentences]
        avg_len = sum(lengths) / len(lengths)
        variance = sum((l - avg_len) ** 2 for l in lengths) / len(lengths)
        
        burstiness_score = min(100, int(variance * 2))
        results["scores"]["sentence_variation"] = burstiness_score
        
        if burstiness_score < 40:
            results["issues"].append("Sentences too uniform in length (AI pattern)")
            results["suggestions"].append("Mix short punchy sentences with longer detailed ones")
    else:
        results["scores"]["sentence_variation"] = 50
    
    # ---------------------------------------------------------
    # 3. VOCABULARY DIVERSITY
    # ---------------------------------------------------------
    if word_count > 20:
        unique_ratio = len(set(words)) / word_count
        vocab_score = int(unique_ratio * 100)
        results["scores"]["vocabulary_diversity"] = vocab_score
        
        if vocab_score < 50:
            results["issues"].append("Limited vocabulary diversity")
            results["suggestions"].append("Use more varied word choices")
    else:
        results["scores"]["vocabulary_diversity"] = 70
    
    # ---------------------------------------------------------
    # 4. PERSONAL VOICE INDICATORS
    # ---------------------------------------------------------
    personal_markers = [
        r"\bI\b", r"\bmy\b", r"\bI've\b", r"\bI'm\b",
        r"\bwe\b", r"\bour\b", r"\bwe've\b"
    ]
    personal_count = sum(len(re.findall(p, text, re.IGNORECASE)) for p in personal_markers)
    
    personal_ratio = (personal_count / max(word_count, 1)) * 100
    personal_score = min(100, int(personal_ratio * 10))
    results["scores"]["personal_voice"] = personal_score
    
    if personal_score < 20:
        results["issues"].append("Text lacks personal voice")
        results["suggestions"].append("Add first-person observations: 'I noticed...', 'In my experience...'")
    
    # ---------------------------------------------------------
    # 5. SPECIFICITY CHECK
    # ---------------------------------------------------------
    vague_words = ["things", "stuff", "aspects", "various", "numerous", "significant", "important"]
    specific_patterns = [r'\d+%', r'\d+x', r'\$\d+', r'\d+ (hours|days|months|years)']
    
    vague_count = sum(text_lower.count(w) for w in vague_words)
    specific_count = sum(len(re.findall(p, text)) for p in specific_patterns)
    
    specificity_score = max(0, min(100, 70 - (vague_count * 10) + (specific_count * 15)))
    results["scores"]["specificity"] = specificity_score
    
    if vague_count > 2:
        results["issues"].append("Vague language: overuse of generic terms")
        results["suggestions"].append("Replace vague words with specific numbers or examples")
    
    # ---------------------------------------------------------
    # 6. ENGAGEMENT BAIT CHECK
    # ---------------------------------------------------------
    engagement_bait = [
        r"what do you think\?",
        r"agree\?",
        r"thoughts\?",
        r"am i right\?",
        r"who else",
        r"drop a comment",
        r"let me know in the comments"
    ]
    
    bait_found = [b for b in engagement_bait if re.search(b, text_lower)]
    bait_score = max(0, 100 - (len(bait_found) * 25))
    results["scores"]["authentic_ending"] = bait_score
    
    if bait_found:
        results["issues"].append("Engagement bait detected")
        results["suggestions"].append("End with insight or offer to share more, not generic questions")
    
    # ---------------------------------------------------------
    # 7. AI FORMATTING ARTIFACTS (Em Dashes & Colons)
    # ---------------------------------------------------------
    em_dash_count = text.count("—") + text.count("–") + text.count("--") 
    colon_count = text.count(":")
    
    dash_density = (em_dash_count / max(word_count, 1)) * 100
    
    formatting_score = 100
    
    if dash_density > 2.0:
        formatting_score -= 30
        results["issues"].append(f"Excessive em-dashes ({em_dash_count}) detected")
        results["suggestions"].append("Replace dashes with periods or conjunctions")
        
    if colon_count > 2 and len(re.findall(r'^\s*[\w\s]+:', text, re.MULTILINE)) > 1:
        formatting_score -= 20
        results["issues"].append("'Label: Description' list format detected")
        results["suggestions"].append("Weave lists into narrative paragraphs")

    results["scores"]["natural_formatting"] = max(0, formatting_score)
    
    # ---------------------------------------------------------
    # 8. RHETORICAL FORMULA DETECTION
    # ---------------------------------------------------------
    formulaic_patterns = [
        (r"the real (challenge|opportunity|problem|issue|question) (isn't|is not) .{5,50}, it'?s", "Contrarian Template"),
        (r"it'?s not about .{5,40}, it'?s about", "Redefinition Template"),
        (r"while .{5,50} may seem .{5,30}, the reality is", "'Actually' Template"),
        (r"we'?re moving from .{5,30} to", "Shift Template"),
        (r"what'?s (really |actually )?(interesting|fascinating) is", "Insight Marker"),
        (r"here'?s (the thing|what i'?ve learned|what struck me)", "Setup Template"),
        (r"for (us|those of us|people|anyone) (building|working|doing|in)", "In-Group Template"),
        (r"the (real|bigger|larger) (picture|story|question) (here )?is", "Big Picture Template"),
        (r"this is (huge|massive|big) because", "Significance Template"),
    ]
    
    detected_formulas = []
    for pattern, name in formulaic_patterns:
        if re.search(pattern, text_lower):
            detected_formulas.append(name)
    
    formula_score = max(0, 100 - (len(detected_formulas) * 25))
    results["scores"]["originality"] = formula_score
    
    if detected_formulas:
        results["issues"].append(f"Rhetorical formulas: {', '.join(detected_formulas)}")
        results["suggestions"].append("State insights directly without setup phrases like 'The real X isn't Y, it's Z'")
    
    # ---------------------------------------------------------
    # 9. SENTENCE STARTER VARIETY
    # ---------------------------------------------------------
    if len(sentences) >= 4:
        starters = [s.split()[0].lower() if s.split() else "" for s in sentences]
        starter_counts = Counter(starters)
        most_common_starter, most_common_count = starter_counts.most_common(1)[0]
        
        repetition_ratio = most_common_count / len(sentences)
        starter_score = max(0, int((1 - repetition_ratio) * 100))
        results["scores"]["starter_variety"] = starter_score
        
        if repetition_ratio > 0.4:
            results["issues"].append(f"Repetitive sentence starters: '{most_common_starter}' used {most_common_count}x")
            results["suggestions"].append("Vary how sentences begin - not all with 'The', 'I', 'This'")
    else:
        results["scores"]["starter_variety"] = 70
    
    # ---------------------------------------------------------
    # AGGREGATE SCORES
    # ---------------------------------------------------------
    all_scores = list(results["scores"].values())
    overall = int(sum(all_scores) / len(all_scores)) if all_scores else 0
    results["scores"]["overall"] = overall
    
    # ---------------------------------------------------------
    # FORMAT OUTPUT
    # ---------------------------------------------------------
    output = "## Content Quality Analysis\n\n"
    output += f"### Overall Score: {overall}/100\n\n"
    
    output += "### Metric Breakdown\n"
    score_order = ["overall", "cliche_free", "originality", "sentence_variation", 
                   "starter_variety", "vocabulary_diversity", "personal_voice", 
                   "specificity", "authentic_ending", "natural_formatting"]
    
    for metric in score_order:
        if metric in results["scores"]:
            score = results["scores"][metric]
            indicator = "PASS" if score >= 70 else "WARN" if score >= 50 else "FAIL"
            output += f"- **{metric.replace('_', ' ').title()}**: {score}/100 [{indicator}]\n"
    
    if results["issues"]:
        output += "\n### Issues Found\n"
        for issue in results["issues"]:
            output += f"- {issue}\n"
    
    if results["suggestions"]:
        output += "\n### Suggestions\n"
        for suggestion in results["suggestions"]:
            output += f"- {suggestion}\n"
    
    # Overall assessment
    if overall >= 80:
        output += "\n**Assessment**: Content appears authentic and well-written."
    elif overall >= 60:
        output += "\n**Assessment**: Content has some AI-like patterns. Consider revisions."
    else:
        output += "\n**Assessment**: Content shows strong AI patterns. Significant rewrite recommended."
    
    return output