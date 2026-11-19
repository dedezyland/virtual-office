import sys
import json

def execute_research(topic, context_str):
    print(f"Researcher: Executing research for reels on '{topic}'...")
    
    # Parse context, if any.
    context = json.loads(context_str) if context_str else {}
    
    # Simulate research findings based on topic and context
    # ponytail: In a real system, this would involve web_search/external APIs.
    trends = {
        "popular_sounds": ["terrabrew_jingle", "ethicalsip_tune"],
        "visual_styles": ["clean_minimal", "vibrant_natural"],
        "hashtags": [f"#{topic.replace(' ', '')}", "#TerraBrew", "#DirectTradeCoffee", "#EthicalSip"],
        "competitor_examples": ["competitor_reel_url_a", "competitor_reel_url_b"]
    }
    
    # Incorporate context if relevant
    if "previous_feedback" in context:
        print(f"Researcher: Considering previous feedback: {context['previous_feedback']}")
        # Adjust findings based on feedback
    
    result = {"topic": topic, "research_findings": trends, "status": "completed"}
    print(f"Researcher: Research complete for '{topic}'.")
    return json.dumps(result)

if __name__ == "__main__":
    if len(sys.argv) > 2:
        topic_arg = sys.argv[1]
        context_str_arg = sys.argv[2]
        print(execute_research(topic_arg, context_str_arg))
    elif len(sys.argv) > 1:
        topic_arg = sys.argv[1]
        print(execute_research(topic_arg, "{}")) # No context
    else:
        print("Usage: python researcher.py \"Your Reels Topic\" \"{\"context_key\": \"value\"}\"")

