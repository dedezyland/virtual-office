"""Render TerraBrew Cinematic Reels with Ken Burns Effect (Slow Zoom) & Elegant Captions."""
import subprocess, os, sys, glob

BG_IMAGES_DIR = "D:/Downloads/terabrew"
OUTPUT_PATH = "D:/virtual-office/assets/reels/terrabrew_cinematic_reels.mp4"
FONT = "fontfile='C\\:/Windows/Fonts/arial.ttf'"
WIDTH, HEIGHT = 1080, 1920

# Video Script (The Journey of Every Cup)
script_scenes = [
    {"time_start": 0, "time_end": 5, "desc": "Setiap cerita hebat, dimulai dari alam.", "vo": "THE JOURNEY OF EVERY CUP"},
    {"time_start": 5, "time_end": 10, "desc": "Dari buah pilihan, dengan perhatian di setiap proses.", "vo": "SELEKSI BUAH PILIHAN"},
    {"time_start": 10, "time_end": 15, "desc": "Diolah dengan cermat, untuk karakter yang istimewa.", "vo": "PROSES DENGAN CERMAT"},
    {"time_start": 15, "time_end": 20, "desc": "Hingga aroma dan rasa menyatu dalam setiap seduhan.", "vo": "AROMA & RASA MENYATU"},
    {"time_start": 20, "time_end": 25, "desc": "Nikmati momen, temukan cerita di dalamnya.", "vo": "NIKMATI CERITA DI DALAMNYA"},
    {"time_start": 25, "time_end": 30, "desc": "TerraBrew. Dari kebun untuk pecinta kopi sejati.", "vo": "TERRABREW DIRECT TRADE"}
]

images = sorted(glob.glob(os.path.join(BG_IMAGES_DIR, "*.png")) + glob.glob(os.path.join(BG_IMAGES_DIR, "*.jpg")))
if not images:
    print(f"ERROR: No images found in {BG_IMAGES_DIR}")
    sys.exit(1)

num_images = len(images)
total_dur = 30.0
img_dur = total_dur / num_images  # 7.5s per image

def esc(s):
    return s.replace("\\", "\\\\").replace("'", "'\\''").replace(":", "\\:").replace("%", "\\%")

filter_parts = []
input_args = []

# 1. Ken Burns Effect (Slow Zoom) for each image input
for i, img in enumerate(images):
    img_fixed = img.replace("\\", "/")
    input_args.extend(["-loop", "1", "-t", str(img_dur), "-i", img_fixed])
    
    # Zoompan filter: zoom slowly from 1.0 to 1.15 over the duration
    # Output rate 24fps
    frames = int(img_dur * 24)
    zoom_filter = (
        f"[{i}:v]zoompan=z='min(zoom+0.0015,1.15)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"d={frames}:s={WIDTH}x{HEIGHT}:fps=24[z{i}]"
    )
    filter_parts.append(zoom_filter)

# 2. Concat zoomed image streams
concat_inputs = "".join(f"[z{i}]" for i in range(num_images))
filter_parts.append(f"{concat_inputs}concat=n={num_images}:v=1:a=0[vbg]")

# 3. Text Overlays (Cinematic Subtitles & Scene Titles)
drawtext_chain = "[vbg]"
for idx, scene in enumerate(script_scenes):
    start = scene["time_start"]
    end = scene["time_end"]
    title = esc(scene["vo"])
    sub = esc(scene["desc"])
    
    out_tag = f"[vdt{idx}]"
    
    # Title (Top area, subtle gold font)
    # Subtitle (Bottom area, clean white font with dark shadow)
    filter_parts.append(
        f"{drawtext_chain}"
        f"drawtext={FONT}:text='{title}':fontsize=28:fontcolor=gold:borderw=2:bordercolor=black:"
        f"x=(w-text_w)/2:y=h*0.12:enable='between(t,{start},{end})'[t{idx}];"
        f"[t{idx}]drawtext={FONT}:text='{sub}':fontsize=36:fontcolor=white:borderw=3:bordercolor=black:"
        f"x=(w-text_w)/2:y=h*0.80:enable='between(t,{start},{end})'{out_tag}"
    )
    drawtext_chain = out_tag

filter_complex = ";".join(filter_parts)

cmd = [
    "ffmpeg", "-y"
] + input_args + [
    "-filter_complex", filter_complex,
    "-map", drawtext_chain,
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-crf", "23",
    "-pix_fmt", "yuv420p",
    OUTPUT_PATH
]

print("Rendering cinematic video with Ken Burns slow zoom...")
result = subprocess.run(cmd, capture_output=True, text=True)

if result.returncode == 0:
    size_mb = os.path.getsize(OUTPUT_PATH) / (1024 * 1024)
    print(f"SUCCESS: {OUTPUT_PATH} ({size_mb:.1f} MB)")
else:
    print(f"ERROR: {result.stderr[-2000:]}")
