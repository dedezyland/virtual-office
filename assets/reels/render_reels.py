"""Render TerraBrew Direct Trade reels video using FFmpeg with explicit font."""
import subprocess, json, os, sys

SCRIPT_PATH = "D:/virtual-office/assets/reels/script.json"
OUTPUT_PATH = "D:/virtual-office/assets/reels/terrabrew_direct_trade.mp4"
WIDTH, HEIGHT = 1080, 1920

with open(SCRIPT_PATH) as f:
    data = json.load(f)

scenes = data["script_content"]["scenes"]
voiceovers = data["script_content"]["voiceovers"]
cta = data["script_content"]["cta"]

segments = []
t = 0
for i, scene in enumerate(scenes):
    dur = scene["duration_s"]
    vo = voiceovers[i] if i < len(voiceovers) else ""
    segments.append((t, t + dur, scene["scene_description"], vo))
    t += dur
total_dur = t

def esc(s):
    return s.replace("\\", "\\\\").replace("'", "'\\''").replace(":", "\\:").replace("%", "\\%")

# Explicit font path for Windows FFmpeg
FONT = "fontfile='C\\:/Windows/Fonts/arial.ttf'"

vf_parts = []
for idx, (start, end, desc, vo) in enumerate(segments):
    desc_clean = esc(desc[:70])
    vf_parts.append(
        f"drawtext={FONT}:text='{desc_clean}':"
        f"fontsize=32:fontcolor=white:borderw=3:bordercolor=black:"
        f"x=(w-text_w)/2:y=h*0.12:"
        f"enable='between(t,{start},{end})'"
    )
    if vo:
        vo_clean = esc(vo[:70])
        vf_parts.append(
            f"drawtext={FONT}:text='{vo_clean}':"
            f"fontsize=26:fontcolor=gold:borderw=2:bordercolor=black:"
            f"x=(w-text_w)/2:y=h*0.78:"
            f"enable='between(t,{start},{end})'"
        )

# CTA
cta_text = esc(cta["text"][:60])
cta_tags = esc(cta["hashtags"][:60])
vf_parts.append(
    f"drawtext={FONT}:text='{cta_text}':"
    f"fontsize=42:fontcolor=orange:borderw=3:bordercolor=white:"
    f"x=(w-text_w)/2:y=h*0.45:"
    f"enable='between(t,{total_dur-3},{total_dur})'"
)
vf_parts.append(
    f"drawtext={FONT}:text='{cta_tags}':"
    f"fontsize=24:fontcolor=white:borderw=2:bordercolor=black:"
    f"x=(w-text_w)/2:y=h*0.52:"
    f"enable='between(t,{total_dur-3},{total_dur})'"
)

vf_string = ",".join(vf_parts)

cmd = [
    "ffmpeg", "-y",
    "-f", "lavfi", "-i", f"color=c=#1a0a00:s={WIDTH}x{HEIGHT}:d={total_dur}:r=30",
    "-vf", vf_string,
    "-t", str(total_dur),
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-crf", "23",
    "-pix_fmt", "yuv420p",
    OUTPUT_PATH
]

print(f"Rendering {total_dur}s video to {OUTPUT_PATH}...")
result = subprocess.run(cmd, capture_output=True, text=True)
if result.returncode == 0:
    size_mb = os.path.getsize(OUTPUT_PATH) / (1024*1024)
    print(f"SUCCESS: {OUTPUT_PATH} ({size_mb:.1f} MB)")
else:
    print(f"FFmpeg error (code {result.returncode}):")
    print(result.stderr[-2000:])
    sys.exit(1)
