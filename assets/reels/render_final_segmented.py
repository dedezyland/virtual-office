"""Render Cinematic Reels Segment by Segment, then Concatenate and Add Audio."""
import subprocess, os, sys, glob

BG_IMAGES_DIR = "D:/Downloads/terabrew"
AUDIO_PATH = "D:/virtual-office/assets/reels/narasi_lengkap.mp3"
OUTPUT_PATH = "D:/virtual-office/assets/reels/terrabrew_final_reels.mp4"
TEMP_DIR = "D:/virtual-office/assets/reels/temp_segments"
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

os.makedirs(TEMP_DIR, exist_ok=True)

segment_files = []
current_time = 0.0

# Group script scenes by image segment
# There are 6 script_scenes (5s each) and 4 images (7.5s each).
# We'll map scenes to images, repeating images as needed.

for img_idx in range(num_images):
    img_path = images[img_idx].replace("\\", "/")
    segment_output_file = os.path.join(TEMP_DIR, f"segment_{img_idx:02d}.mp4").replace("\\", "/")
    segment_files.append(segment_output_file)

    # Collect all script scenes that fall within this image's duration
    scenes_for_segment = []
    for scene in script_scenes:
        # Check if scene overlaps with current image segment (img_idx * img_dur to (img_idx+1) * img_dur)
        scene_start_relative = max(0.0, scene["time_start"] - (img_idx * img_dur))
        scene_end_relative = min(img_dur, scene["time_end"] - (img_idx * img_dur))
        
        if scene_end_relative > scene_start_relative:
            scenes_for_segment.append({
                "start": scene_start_relative,
                "end": scene_end_relative,
                "vo": esc(scene["vo"]),
                "desc": esc(scene["desc"])
            })

    # Build filter_complex for this segment
    filter_parts = [f"[0:v]scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,crop={WIDTH}:{HEIGHT},setsar=1[vbg]"]
    drawtext_chain = "[vbg]"

    for s_idx, scene_data in enumerate(scenes_for_segment):
        start = scene_data["start"]
        end = scene_data["end"]
        title = scene_data["vo"]
        sub = scene_data["desc"]
        out_tag = f"[vdt{s_idx}]"

        # Apply text wrapping and centering with a subtle box to prevent edge clipping
        filter_parts.append(
            f"{drawtext_chain}"
            f"drawtext={FONT}:text='{title}':fontsize=32:fontcolor=gold:borderw=2:bordercolor=black:"
            f"x=(w-text_w)/2:y=h*0.12:enable='between(t,{start},{end})'[t{s_idx}];"
            f"[t{s_idx}]drawtext={FONT}:text='{sub}':fontsize=48:fontcolor=white:borderw=3:bordercolor=black:"
            f"x=(w-text_w)/2:y=h*0.80:enable='between(t,{start},{end})':"
            f"box=1:boxcolor=black@0.4:boxborderw=10{out_tag}"
        )
        drawtext_chain = out_tag

    filter_complex = ";".join(filter_parts)

    cmd_segment = [
        "ffmpeg", "-y",
        "-loop", "1", "-t", str(img_dur), "-i", img_path,
        "-filter_complex", filter_complex,
        "-map", drawtext_chain,
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "23",
        "-pix_fmt", "yuv420p",
        segment_output_file
    ]
    print(f"Rendering segment {img_idx+1}/{num_images} to {segment_output_file}...")
    result = subprocess.run(cmd_segment, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"ERROR rendering segment {img_idx+1}:\n{result.stderr[-1000:]}")
        sys.exit(1)

# 2. Concatenate segments
concat_list_path = os.path.join(TEMP_DIR, "concat_list.txt").replace("\\", "/")
with open(concat_list_path, "w") as f:
    for f_path in segment_files:
        f.write(f"file '{f_path}'\n")

concatenated_video_path = os.path.join(TEMP_DIR, "concatenated.mp4").replace("\\", "/")
cmd_concat = [
    "ffmpeg", "-y",
    "-f", "concat",
    "-safe", "0",
    "-i", concat_list_path,
    "-c", "copy",
    concatenated_video_path
]
print(f"Concatenating {num_images} segments to {concatenated_video_path}...")
result = subprocess.run(cmd_concat, capture_output=True, text=True)
if result.returncode != 0:
    print(f"ERROR concatenating segments:\n{result.stderr[-1000:]}")
    sys.exit(1)

# 3. Add audio to concatenated video
cmd_final = [
    "ffmpeg", "-y",
    "-i", concatenated_video_path,
    "-i", AUDIO_PATH,
    "-c:v", "copy",
    "-c:a", "aac",
    "-shortest",
    OUTPUT_PATH
]
print(f"Adding audio to final video and saving to {OUTPUT_PATH}...")
result = subprocess.run(cmd_final, capture_output=True, text=True)
if result.returncode == 0:
    print(f"SUCCESS: Final video with audio: {OUTPUT_PATH}")
else:
    print(f"ERROR adding audio:\n{result.stderr[-1000:]}")
    sys.exit(1)

print("Cleaning up temporary files...")
subprocess.run(["rm", "-rf", TEMP_DIR], capture_output=True)
