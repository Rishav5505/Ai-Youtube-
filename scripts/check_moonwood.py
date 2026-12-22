"""Read-only QA on the rendered local sample and dashboard copies."""
import json
import hashlib
from pathlib import Path
import subprocess
import cv2
import requests

root = Path("output/moonwood")
base = "http://127.0.0.1:3000/moonwood/"
for name in ["Finn.png", "Luna.png", "Milo.png", "Finn.mp4"]:
    response = requests.get(base + name, timeout=10)
    response.raise_for_status()
    assert response.content == (root / name).read_bytes()
    if name.endswith("png"):
        assert cv2.imread(str(root / name)).shape[:2] == (1152, 2688)
clip = root / "Finn.mp4"
info = json.loads(
    subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", clip])
)
video, audio = info["streams"]
assert video["width"] == 1920 and video["height"] == 1080
assert video["r_frame_rate"] == "24/1" and audio["codec_name"] == "aac"
decoder = cv2.VideoCapture(str(clip))
frames = set()
while True:
    ok, frame = decoder.read()
    if not ok:
        break
    frames.add(hashlib.sha256(frame).digest())
decoder.release()
assert len(frames) == 72
print("Three sheets and 72 distinct decoded Full HD frames verified.")
