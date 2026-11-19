"""Render TerraBrew reels with multiple background images."""
import subprocess, json, os, sys, glob

SCRIPT_PATH = "D:/virtual-office/assets/reels/script.json"
BG_IMAGES_DIR = "D:/Downloads/terabrew/"
OUTPUT_PATH = "D:/virtual-office/assets/reels/terrabrew_visual_reels.mp4"
WIDTH, HEIGHT = 1080, 1920
FONT = "fontfile='C\\:/Windows/Fonts/arial.ttf'"

def esc(s):
    return s.replace("\\", "\\\\").replace("'", "'\\''").replace(":", "\\:").replace("%", "\\%")

# Get images from the directory
images = sorted(glob.glob(os.path.join(BG_IMAGES_DIR, "*.png")))
if not images:
    print(f"ERROR: No images found in {BG_IMAGES_DIR}")
    sys.exit(1)

with open(SCRIPT_PATH) as f:
    data = json.load(f)

scenes = data["script_content"]["scenes"]
voiceovers = data["script_content"]["voiceovers"]
cta = data["script_content"]["cta"]

# Calculate timing
segments = []
t = 0
for i, scene in enumerate(scenes):
    dur = scene["duration_s"]
    vo = voiceovers[i] if i < len(voiceovers) else ""
    segments.append((t, t + dur, scene["scene_description"], vo))
    t += dur
total_dur = t

# Prepare FFmpeg filters
num_images = len(images)
img_dur = total_dur / num_images

input_args = []
filter_parts = []
for i, img in enumerate(images):
    img_fixed = img.replace("\\", "/")
    input_args.extend(["-loop", "1", "-t", str(img_dur), "-i", img_fixed])
    filter_parts.append(f"[{i}:v]scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,crop={WIDTH}:{HEIGHT},setsar=1[v{i}]")

concat_str = "".join(f"[v{i}]" for i in range(num_images))
filter_parts.append(f"{concat_str}concat=n={num_images}:v=1:a=0[vbg]")

drawtext_chain = "[vbg]"
for idx, (start, end, desc, vo) in enumerate(segments):
    desc_clean = esc(desc[:70])
    out_tag = f"[vdt{idx}_1]"
    filter_parts.append(
        f"{drawtext_chain}drawtext={FONT}:text='{desc_clean}':"
        f"fontsize=36:fontcolor=white:borderw=4:bordercolor=black:"
        f"x=(w-text_w)/2:y=h*0.15:"
        f"enable='between(t,{start},{end})'{out_tag}"
    )
    drawtext_chain = out_tag
    
    if vo:
        vo_clean = esc(vo[:70])
        out_tag_vo = f"[vdt{idx}_2]"
        filter_parts.append(
            f"{drawtext_chain}drawtext={FONT}:text='{vo_clean}':"
            f"fontsize=30:fontcolor=gold:borderw=3:bordercolor=black:"
            f"x=(w-text_w)/2:y=h*0.75:"
            f"enable='between(t,{start},{end})'{out_tag_vo}"
        )
        drawtext_chain = out_tag_vo

cta_text = esc(cta["text"][:60])
filter_parts.append(
    f"{drawtext_chain}drawtext={FONT}:text='{cta_text}':"
    f"fontsize=48:fontcolor=orange:borderw=4:bordercolor=white:"
    f"x=(w-text_w)/2:y=h*0.45:"
    f"enable='between(t,{total_dur-3},{total_dur})'[vfinal]"
)

filter_complex = ";".join(filter_parts)

cmd = [
    "ffmpeg", "-y"
] + input_args + [
    "-filter_complex", filter_complex,
    "-map", "[vfinal]",
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-crf", "23",
    "-pix_fmt", "yuv420p",
    OUTPUT_PATH
]

print(f"Rendering multi-image reels to {OUTPUT_PATH}...")
result = subprocess.run(cmd, capture_output=True, text=True)
if result.returncode == 0:
    print(f"SUCCESS: {OUTPUT_PATH}")
else:
    print(f"ERROR: {result.stderr[-2000:]}")
