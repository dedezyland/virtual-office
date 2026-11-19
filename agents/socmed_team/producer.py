import sys
import json
import subprocess

def execute_production(topic, context_str):
    print(f"Producer: Initiating video production for '{topic}'...")
    
    script_content = json.loads(context_str).get('script_content', {})
    
    # Path to reels_renderer.py
    renderer_script_path = "D:/virtual-office/agents/socmed_team/reels_renderer.py" 
    
    render_command = [
        sys.executable, renderer_script_path,
        json.dumps(script_content)
    ]
    
    print(f"Producer: Running rendering command...")
    try:
        result = subprocess.run(render_command, capture_output=True, text=True, check=True)
        render_output = json.loads(result.stdout)
        
        if render_output.get("status") == "completed":
            print(f"Producer: Video asset created: {render_output.get('video_path')}")
            return json.dumps({"topic": topic, "video_path": render_output.get("video_path"), "status": "completed"})
        else:
            return json.dumps({"topic": topic, "status": "error", "message": render_output.get("message")})
    except Exception as e:
        return json.dumps({"topic": topic, "status": "error", "message": str(e)})

if __name__ == "__main__":
    if len(sys.argv) > 1:
        topic_arg = sys.argv[1]
        context_str_arg = sys.argv[2]
        print(execute_production(topic_arg, context_str_arg))
    else:
        print("Usage: python producer.py \"Your Reels Topic\" \"{ \"script_content\": {...} }\"")

