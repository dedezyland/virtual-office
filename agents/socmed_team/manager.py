import sys
import json
from hermes_tools import default_api

def generate_reels_workflow(topic):
    print(f"Manager: Starting Hermes-integrated reels workflow for topic: {topic}")

    # 1. Delegate to Research & Strategy Agent
    print("Manager: Delegating research task to Researcher Agent...")
    research_result_raw = default_api.delegate_task(tasks=[{
        "goal": f"Execute a research task for '{topic}' related reels. Return a JSON object with a 'research_findings' key.",
        "context": f"Topic: {topic}",
        "output_schema": default_api.DelegateTaskTasksOutputSchema(reason='Return JSON containing research_findings')
    }])
    research_summary = research_result_raw['results'][0]['summary']
    print(f"Manager: Research Agent finished. Summary: {research_summary}")
    
    research_findings = {}
    try:
        parsed_summary = json.loads(research_summary)
        research_findings = parsed_summary.get('research_findings', {})
    except (json.JSONDecodeError):
        print("Manager: Could not parse detailed research findings from summary.")

    # 2. Delegate to Creative Writer Agent
    print("Manager: Delegating script writing task to Writer Agent...")
    writer_result_raw = default_api.delegate_task(tasks=[{
        "goal": f"Write a compelling 30-second video script for '{topic}' based on provided research. Return a JSON object with a 'script_content' key.",
        "context": f"Topic: {topic}\nResearch Findings: {json.dumps(research_findings)}",
        "output_schema": default_api.DelegateTaskTasksOutputSchema(reason='Return JSON containing script_content')
    }])
    script_summary = writer_result_raw['results'][0]['summary']
    print(f"Manager: Writer Agent finished. Summary: {script_summary}")

    script_content = {}
    try:
        parsed_summary = json.loads(script_summary)
        script_content = parsed_summary.get('script_content', {})
    except (json.JSONDecodeError):
        print("Manager: Could not parse detailed script content from summary.")

    # 3. Delegate to Video Producer & QA Agent (who will call reels_renderer.py)
    print("Manager: Delegating video production task to Producer Agent...")
    producer_result_raw = default_api.delegate_task(tasks=[{
        "goal": f"Produce video for '{topic}' using the script and render it. Return a JSON object with a 'video_path' key.",
        "context": f"Topic: {topic}\nScript Content: {json.dumps(script_content)}",
        "output_schema": default_api.DelegateTaskTasksOutputSchema(reason='Return JSON containing video_path')
    }])
    producer_summary = producer_result_raw['results'][0]['summary']
    print(f"Manager: Producer Agent finished. Summary: {producer_summary}")

    video_path = "N/A"
    try:
        parsed_summary = json.loads(producer_summary)
        video_path = parsed_summary.get('video_path', "N/A")
        print(f"Manager: Video rendered successfully at: {video_path}")
    except (json.JSONDecodeError):
        print("Manager: Could not get video path from producer.")

    # 4. Delegate to Publisher Agent
    print("Manager: Delegating publishing task to Publisher Agent...")
    publisher_result_raw = default_api.delegate_task(tasks=[{
        "goal": f"Schedule publishing for '{topic}' reels using the rendered video. Return a JSON object with a 'publish_details' key.",
        "context": f"Topic: {topic}\nVideo Path: {video_path}",
        "output_schema": default_api.DelegateTaskTasksOutputSchema(reason='Return JSON containing publish_details')
    }])
    publish_summary = publisher_result_raw['results'][0]['summary']
    print(f"Manager: Publisher Agent finished. Summary: {publish_summary}")

    publish_details = {}
    try:
        parsed_summary = json.loads(publish_summary)
        publish_details = parsed_summary.get('publish_details', {})
    except (json.JSONDecodeError):
        print("Manager: Could not parse publish details from summary.")

    print(f"Manager: Full reels workflow for '{topic}' completed.")
    return {"status": "completed", "final_video_path": video_path, "publish_details": publish_details}


if __name__ == "__main__":
    if len(sys.argv) > 1:
        topic_arg = " ".join(sys.argv[1:])
        final_report = generate_reels_workflow(topic_arg)
        print(json.dumps(final_report))
    else:
        print("Usage: python manager.py \"Your Reels Topic\"")
