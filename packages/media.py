"""Render offline, labelled storyboard previews. No remote media."""
import json
import hashlib
import subprocess
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from providers.mock import authorize, generate
from packages.story import CAST


def ff(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", *map(str, args)], check=True)


def check(path, duration, width):
    info = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path]
        )
    )
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    if (
        abs(float(info["format"]["duration"]) - duration) > 0.25
        or video["width"] != width
        or video["height"] != (540 if width == 960 else 960)
        or not any(s["codec_type"] == "audio" for s in info["streams"])
    ):
        raise ValueError("Unexpected media format")
    return dict(
        seconds=duration,
        width=width,
        height=video["height"],
        bytes=path.stat().st_size,
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
    )


def card(path, scene, title=None):
    i, name = scene["number"], scene["speaker"]
    color = CAST[name][1]
    im = Image.new("RGB", (960, 540), ["#122447", "#29224f", "#124047"][(i - 1) // 5])
    d = ImageDraw.Draw(im)

    def label(x, y, text, size, fill="white"):
        d.text(
            (x, y),
            text,
            font=ImageFont.load_default(size=size),
            fill=fill,
            anchor="mm",
            align="center",
        )

    for k in range(48):
        x, y = (k * 223 + i * 9) % 960, (k * k * 11) % 280
        d.ellipse((x, y, x + 3, y + 3), fill="#f6dd96")
    d.ellipse((693, 83, 797, 187), fill="#ffe4a0")
    for x in range(0, 1020, 60):
        h = 150 + (x * 13 + i * 5) % 140
        d.polygon([(x - 85, 390), (x, h), (x + 85, 390)], fill="#0b1933")
    for x in (412, 548):
        if name == "Milo":
            d.ellipse((x - 42, 117, x + 42, 201), fill=color)
        else:
            d.polygon([(x - 30, 211), (x, 99), (x + 46, 192)], fill=color)
    d.ellipse((374, 141, 586, 333), fill=color)
    for x in (440, 520):
        d.ellipse((x - 29, 185, x + 29, 251), fill="ivory")
        d.ellipse((x - 10, 205, x + 12, 237), fill="#122447")
    d.polygon([(465, 251), (495, 251), (480, 269)], fill="#feac41" if name == "Luna" else "#122447")
    d.rounded_rectangle((60, 353, 900, 516), radius=30, fill="#070f25")
    label(480, 39, f"MOCK   /   {scene['location'].upper()}   /   {i:02d}", 20)
    label(480, 385, name.upper(), 22, color)
    label(480, 451, textwrap.fill(title or scene["text"], 46), 30)
    im.save(path)


def stamp(seconds):
    return f"00:{seconds//60:02}:{seconds%60:02},000"


def render(episode, folder):
    authorize()
    folder.mkdir(exist_ok=True, parents=True)
    board = [
        dict(number=s.sequence_number, location=s.location, **s.dialogue[0])
        for s in sorted(episode.scenes, key=lambda s: s.sequence_number)
    ]
    if len(board) != 15 or any(s["speaker"] not in CAST for s in board):
        raise ValueError("Invalid storyboard")
    (folder / "story.json").write_text(
        json.dumps(
            dict(
                title=episode.title,
                scenes=board,
                report=episode.metadata_json,
                script=episode.script,
            ),
            indent=2,
        )
    )
    captions, clips = [], []
    for i, s in enumerate(board):
        image = folder / f"scene-{i:02}.png"
        card(image, s)
        ref = folder / (s["speaker"] + ".png")
        if not ref.exists():
            card(ref, s, CAST[s["speaker"]][0].title())
        if i < 3:
            card(folder / f"cover-{i}.png", s, episode.title)
        captions.append(
            f"{i+1}\n{stamp(i*20)} --> {stamp(i*20+20)}\n{s['speaker']}: {s['text']}\n\n"
        )
        clip = folder / (hashlib.sha256(image.read_bytes()).hexdigest()[:20] + ".mp4")
        if not clip.exists():
            temp = folder / "partial.mp4"
            ff(
                "-loop",
                1,
                "-framerate",
                5,
                "-i",
                image,
                "-t",
                20,
                "-c:v",
                "libx264",
                "-threads",
                2,
                "-preset",
                "veryfast",
                "-pix_fmt",
                "yuv420p",
                temp,
            )
            temp.replace(clip)
        clips.append(f"file '{clip.name}'\n")
    (folder / "captions.srt").write_text("".join(captions))
    (folder / "captions.vtt").write_text(
        "WEBVTT\n\n" + "".join(c.replace(",", ".", 2) for c in captions)
    )
    manifest = folder / "clips.txt"
    manifest.write_text("".join(clips))
    audio = generate("speech", folder, 300)
    full = folder / "preview.mp4"
    ff(
        "-f",
        "concat",
        "-safe",
        1,
        "-i",
        manifest,
        "-i",
        audio,
        "-f",
        "lavfi",
        "-i",
        "sine=frequency=330:duration=300",
        "-filter_complex",
        "[2:a]volume='0.1*exp(-3*mod(t,5))':eval=frame[t];[1:a][t]amix=inputs=2,loudnorm=I=-20:TP=-2:LRA=7",
        "-ar",
        44100,
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-movflags",
        "+faststart",
        full,
    )
    report = {full.name: check(full, 300, 960)}
    for n, start in enumerate([0, 240], 1):
        short = folder / f"short-{n}.mp4"
        ff(
            "-ss",
            start,
            "-i",
            full,
            "-t",
            60,
            "-vf",
            "scale=540:304,pad=540:960:0:328:color=0x101934",
            "-threads",
            2,
            "-c:v",
            "libx264",
            "-c:a",
            "aac",
            short,
        )
        report[short.name] = check(short, 60, 540)
    (folder / "quality.json").write_text(json.dumps(report, indent=2))
    return report
