import sys
import json

def execute_writing(topic, context_str):
    print(f"Writer: Drafting script for reels on '{topic}'...")
    
    research_findings = json.loads(context_str).get('research_findings', {})
    
    # Simulate script generation based on research
    script_template = {
        "duration": "0:30",
        "scene_1": "Dynamic shot of TerraBrew coffee beans being roasted (fast cut)",
        "scene_2": "Hands pouring hot water over coffee grounds in a pour-over (cinematic slow-mo)",
        "voiceover_1": f"Discover the true taste of coffee. At TerraBrew, every bean tells a story.",
        "voiceover_2": f"Experience Direct Trade: ethical sourcing, premium quality, direct from farm to your cup. #{research_findings.get('hashtags', ['TerraBrew'])[0]}",
        "cta": "Link in bio to learn more about Direct Trade!"
    }
    result = {"topic": topic, "script_content": script_template, "status": "completed"}
    print(f"Writer: Script complete for '{topic}'.")
    return json.dumps(result)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        topic_arg = sys.argv[1]
        context_str_arg = sys.argv[2]
        print(execute_writing(topic_arg, context_str_arg))
    else:
        print("Usage: python writer.py \"Your Reels Topic\" \"{ \"research_findings\": {...} }\"")

