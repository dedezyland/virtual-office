"""Render Cinematic Reels Efficiently (No Zoompan OOM)."""
import subprocess, os, sys, glob

BG_IMAGES_DIR = "D:/Downloads/terabrew"
AUDIO_PATH = "D:/virtual-office/assets/reels/narasi_lengkap.mp3"
OUTPUT_PATH = "D:/virtual-office/assets/reels/terrabrew_final_reels.mp4"
FONT = "fontfile='C\\:/Windows/Fonts/verdana.ttf'"
WIDTH, HEIGHT = 1080, 1920

script_scenes = [
    {"time_start": 0, "time_end": 5, "desc": "Setiap cerita hebat, dimulai dari alam.", "vo": "THE JOURNEY OF EVERY CUP"},
    {"time_start": 5, "time_end": 10, "desc": "Dari buah pilihan, dengan perhatian di setiap proses.", "vo": "SELEKSI BUAH PILIHAN"},
    {"time_start": 10, "time_end": 15, "desc": "Diolah dengan cermat, untuk karakter yang istimewa.", "vo": "PROSES DENGAN CERMAT"},
    {"time_start": 15, "time_end": 20, "desc": "Hingga aroma dan rasa menyatu dalam setiap seduhan.", "vo": "AROMA & RASA MENYATU"},
    {"time_start": 20, "time_end": 25, "desc": "Nikmati momen, temukan cerita di dalamnya.", "vo": "NIKMATI CERITA DI DALAMNYA"},
    {"time_start": 25, "time_end": 30, "desc": "TerraBrew. Dari kebun untuk pecinta kopi sejati.", "vo": "TERRABREW DIRECT TRADE"}
]

images = sorted(glob.glob(os.path.join(BG_IMAGES_DIR, "*.png")) + glob.glob(os.path.join(BG_IMAGES_DIR, "*.jpg")))
num_images = len(images)
total_dur = 30.0
img_dur = total_dur / num_images

def esc(s):
    return s.replace("\\", "\\\\").replace("'", "'\\''").replace(":", "\\:").replace("%", "\\%")

filter_parts = []
input_args = []

for i, img in enumerate(images):
    img_fixed = img.replace("\\", "/")
    input_args.extend(["-loop", "1", "-t", str(img_dur), "-i", img_fixed])
    filter_parts.append(f"[{i}:v]scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,crop={WIDTH}:{HEIGHT},setsar=1[v{i}]")

concat_inputs = "".join(f"[v{i}]" for i in range(num_images))
filter_parts.append(f"{concat_inputs}concat=n={num_images}:v=1:a=0[vbg]")

drawtext_chain = "[vbg]"
for idx, scene in enumerate(script_scenes):
    start = scene["time_start"]
    end = scene["time_end"]
    title = esc(scene["vo"])
    sub = esc(scene["desc"])
    out_tag = f"[vdt{idx}]"
    filter_parts.append(
        f"{drawtext_chain}"
        f"drawtext={FONT}:text='{title}':fontsize=36:fontcolor=gold:borderw=2:bordercolor=black:"
        f"x=(w-text_w)/2:y=h*0.12:enable='between(t,{start},{end})'[t{idx}];"
        f"[t{idx}]drawtext={FONT}:text='{sub}':fontsize=44:fontcolor=white:borderw=3:bordercolor=black:"
        f"x=(w-text_w)/2:y=h*0.80:enable='between(t,{start},{end})'{out_tag}"
    )
    drawtext_chain = out_tag

input_args.extend(["-i", AUDIO_PATH])
filter_complex = ";".join(filter_parts)

cmd = [
    "ffmpeg", "-y"
] + input_args + [
    "-filter_complex", filter_complex,
    "-map", drawtext_chain,
    "-map", f"{num_images}:a",
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-crf", "23",
    "-c:a", "aac",
    "-shortest",
    OUTPUT_PATH
]

print("Rendering final video efficiently...")
result = subprocess.run(cmd, capture_output=True, text=True)
if result.returncode == 0:
    print(f"SUCCESS: {OUTPUT_PATH}")
else:
    print(f"ERROR: {result.stderr[-2000:]}")
