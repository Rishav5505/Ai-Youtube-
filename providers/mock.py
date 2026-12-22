"""Offline providers. No network or credential handling."""
import subprocess
import wave
from pathlib import Path

from PIL import Image


def authorize(provider="mock", cost=0, action="generate"):
    if provider != "mock" or cost != 0 or action != "generate":
        raise PermissionError("Only free mock generation is authorized")


def generate(kind, directory, seconds=1, **request):
    authorize(**request)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    if kind == "story":
        return "A little fox finds a lantern that shines when shared."
    if kind == "image":
        target = directory / "image.png"
        Image.new("RGB", (640, 360), "#11264d").save(target)
    elif kind == "video":
        target = directory / "clip.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-y",
                "-f",
                "lavfi",
                "-i",
                f"color=black:s=640x360:d={seconds}",
                "-c:v",
                "libx264",
                str(target),
            ],
            check=True,
        )
    elif kind == "speech":
        target = directory / "speech.wav"
        with wave.open(str(target), "wb") as audio:
            audio.setparams((1, 2, 16000, 0, "NONE", "none"))
            audio.writeframes(bytes(32000 * seconds))
    else:
        raise ValueError(kind)
    return target
