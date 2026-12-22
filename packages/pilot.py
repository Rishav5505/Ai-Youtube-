"""ToonNova's articulated 2D rig and local film renderer."""
import subprocess as sp
import math
from math import sin, cos, pi
import numpy as np
import cv2 as cv
from packages.pilot_audio import OUT, LINES, DURATION, build
from packages.story import CAST


def rgb(code):
    return tuple(bytes.fromhex(code.strip("#"))[::-1])


def oval(im, x, y, w, h, c, a=0):
    cv.ellipse(im, (round(x), round(y)), (round(w), round(h)), a, 0, 360, rgb(c), -1, cv.LINE_AA)


def label(im, text, x, y, size, color="FFF2DA"):
    font = cv.FONT_HERSHEY_DUPLEX
    w = cv.getTextSize(text, font, size, 1)[0][0]
    cv.putText(im, text, (int(x - w / 2), int(y)), font, size, rgb(color), 1, cv.LINE_AA)


def actor(im, name, x, y, s, t, face=1, walk=0, mouth=0, pose=0):
    ink = "241D38"
    cream = "FFF1CE"
    color = CAST[name][1]
    dark = {"Finn": "BA452A", "Luna": "6752AB", "Milo": "268A99"}[name]
    beat = sin(2 * pi * t * 1.6)
    y -= abs(beat) * walk * 8

    def xy(a, b):
        return (round(x + a * s * face), round(y + b * s))

    def e(a, b, w, h, c, r=0):
        oval(im, *xy(a, b), w * s, h * s, c, r * face)

    def poly(points, c):
        cv.fillPoly(im, [np.array([xy(*p) for p in points])], rgb(c), cv.LINE_AA)

    if name == "Finn":
        r = sin(t * 4) * 14
        e(-64, -55 + r, 65, 26, dark, 25 - r)
        e(-71, -60 + r, 59, 23, color, 25 - r)
        e(-110, -78 + r * 1.6, 22, 17, cream, 25 - r)
    for side in (-1, 1):
        a = side * (20 + beat * walk * 22)
        b = -10 - max(0, side * cos(t * 3.2 * pi)) * walk * 15
        e(a, b - 10, 11, 22, dark, side * beat * walk * 28)
        e(a + 4, b, 17, 9, ink)
    e(0, -63, 46, 54, color)
    e(5, -57, 30, 38, cream)
    for side in (-1, 1):
        if name == "Luna":
            angle = sin(t * 9) * 0.85
            e(side * (45 + 18 * cos(angle)), -73 + 32 * sin(angle), 53, 17, dark, side * angle * 57)
        else:
            r = side * beat * walk * 0.7 + (pose if side == 1 else 0)
            e(side * (39 + 19 * sin(r)), -85 + 25 * cos(r), 14, 30, dark, -side * r * 57)
            e(side * (39 + 42 * sin(r)), -85 + 46 * cos(r), 12, 12, ink)
    poly([(-20, -99), (-87, -92 + 8 * beat), (-60, -82), (-83, -70), (-15, -78)], "EC445C")
    e(0, -99, 48, 14, "FFCF51")
    y += s * 3 * sin(t * 4)
    for side in (-1, 1):
        if name == "Milo":
            e(side * 54, -193, 34, 35, color)
            e(side * 54, -193, 22, 23, "FFAAA4")
        else:
            poly([(side * 67, -159), (side * 61, -236), (side * 9, -187)], color)
            poly([(side * 55, -181), (side * 54, -215), (side * 30, -186)], dark)
    e(0, -156, 74, 60, color)
    for side in (-1, 1):
        e(side * 29, -143, 37, 34, cream)
        a = side * 29 + 9
        h = 2 if (t + 0.2 * len(name)) % 3.1 < 0.13 else 17
        e(a, -156, 12, h, ink)
        if h > 2:
            e(a + 3, -163, 4, 4, "FFFFFF")
        e(side * 50, -134, 9, 4, "FFA18D")
    if name == "Luna":
        poly([(-6, -146), (20, -146), (7, -129)], "F6A435")
    else:
        e(8, -143, 10, 7, ink)
    e(8, -126, 9, 2 + min(9, mouth * 115), ink)
    if mouth > 0.035:
        e(9, -122, 5, 3, "F47C83")


def sheets():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (kind, color) in CAST.items():
        im = np.full((720, 1280, 3), rgb("F8EED7"), np.uint8)
        label(im, "TOONNOVA    /    CHARACTER STUDIES", 640, 76, 0.7, "61516B")
        label(im, name + "   -   " + kind, 640, 148, 1.5, "211B39")
        for i, (f, w, m, p) in enumerate([(1, 0, 0, 0), (-1, 1, 0.06, 0), (1, 0, 0.1, 1.9)]):
            actor(im, name, 235 + 400 * i, 525, 1.28, 0.17, f, w, m, p)
            label(im, ["Rest", "Motion", "Call"][i], 235 + 400 * i, 582, 0.7, "413558")
        for i, c in enumerate([color, "FFF1CE", "FFCF51", "EC445C", "241D38"]):
            oval(im, 443 + i * 98, 647, 24, 24, c)
        cv.imwrite(str(OUT / (name + ".png")), im)


def forest():
    im = np.zeros((720, 1280, 3), np.uint8)
    im[:] = np.linspace(rgb("171337"), rgb("AA5B8B"), 720)[:, None, :]
    rng = np.random.default_rng(342)
    for _ in range(130):
        oval(im, rng.integers(1280), rng.integers(370), 1, 1, "FFF7C7")
    oval(im, 878, 165, 85, 85, "FFEABC")
    for layer, col in enumerate(["544475", "353559", "192C48"]):
        for x in range(-100, 1450, 55 + layer * 24):
            h = int(rng.integers(135, 370)) + layer * 80
            for k in range(4):
                a = h + k * 55
                w = 55 + k * 13
                cv.fillConvexPoly(
                    im, np.array([(x, a), (x - w, a + 145), (x + w, a + 145)]), rgb(col), cv.LINE_AA
                )
    im[455:] = np.linspace(rgb("567CA0"), rgb("182842"), 265)[:, None, :]
    return im


def ease(t):
    v = max(0, min(1, t))
    return v * v * (3 - 2 * v)


def frame(base, t, level, cue_ends):
    im = base.copy()
    for i in range(90):
        x = (i * 97 + 20 * sin(t * 2 + i)) % 1280
        oval(im, x, 467 + i * 47 % 245, 7 + i % 32, 1, "7395AE")
    for x in [80, 1210]:
        oval(im, x, 620, 410, 94, "103640")
        oval(im, x, 585, 400, 49, "276357")
        for j in range(25):
            oval(im, x - 350 + j * 29, 568 + sin(j) * 8, 4, 15, "43927B", sin(t + j) * 26)
    if t < 18 or t >= 24:
        x = 335 if t >= 6 else 84 + 251 * ease(t / 5)
        actor(im, "Finn", x, 576, 1.23, t, 1, int(t < 5), level if 24 < t < 30 else 0, 1.72)
        shake = sin(t * 14) * 23 if 6.7 < t < 7.4 or 7.8 < t < 8.5 else 0
        glow = t < 8.1 or t > 24.5
        lx = x + 113 + shake
        ly = 457 - 20 * ease((t - 24) / 2) + 6 * sin(t * 4)
        if glow:
            for r in [110, 83, 58]:
                overlay = im.copy()
                oval(overlay, lx, ly, r, r, "FFBE41")
                cv.addWeighted(overlay, 0.12, im, 0.88, 0, im)
        oval(im, lx, ly - 38, 19, 23, "AD612D")
        oval(im, lx, ly, 34, 47, "C97937")
        oval(im, lx, ly, 26, 37, "FFCF55" if glow else "51446D")
        oval(im, lx, ly, 17, 19, "FFFBD2" if glow else "7E6F98")
    if 12 <= t < 18 or t >= 30:
        actor(
            im,
            "Luna",
            657 + 90 * cos(t * 1.4),
            270 + 42 * sin(t * 2),
            0.82,
            t,
            -1,
            0,
            level if t < 18 else 0,
        )
    if t >= 30:
        for j in range(int(64 * ease((t - 30) / 5))):
            x = 445 + j * 10
            oval(im, x, 564 - 39 * sin(pi * j / 64) + 4 * sin(j + t * 5), 15, 6, "FFCB50")
            oval(im, x, 543 - 35 * sin(pi * j / 64) + 19 * sin(j + 3 * t), 3, 3, "FFF8B9")
    if t >= 18:
        x = 1040 - 550 * ease((t - 36) / 4.5)
        actor(
            im,
            "Milo",
            x,
            575 - 39 * sin(pi * (1040 - x) / 640),
            0.89,
            t,
            -1,
            int(36 < t < 40.5),
            level if t < 24 else 0,
            1.3 + sin(t * 5),
        )
    for j in range(37):
        oval(im, (j * 113 + t * 13) % 1280, 340 + j * 41 % 266 + 26 * sin(j + t), 2, 2, "FFE297")
    # Cut between wides and moving close shots.
    shot = int(t // 6)
    zoom = [1, 1.52, 1.27, 1.7, 1.48, 1, 1][shot] + 0.06 * (t % 6) / 6
    w, h = int(1280 / zoom), int(720 / zoom)
    left = max(0, min(1280 - w, [0, 395, 475, 990, 420, 640, 640][shot] - w // 2))
    top = max(0, min(720 - h, (420 if shot != 2 else 258) - h // 2))
    im = cv.resize(im[top : top + h, left : left + w], (1280, 720))
    label(im, "T O O N N O V A     /     MOON LANTERN", 228, 39, 0.52)
    if 0.38 < t % 6 < cue_ends[shot]:
        line = LINES[shot]
        cv.rectangle(im, (0, 647), (1279, 719), rgb("13182D"), -1)
        label(im, line, 640, 692, 0.86)
    return im


def film():
    cue_ends = [
        float(line.split("--> 00:00:")[1].replace(",", ".")) % 6
        for line in (OUT / "English.srt").read_text().splitlines()
        if "-->" in line
    ]
    sheets()
    levels = np.load(OUT / "levels.npy")
    base = forest()
    hw = (
        sp.run(
            "ffmpeg -loglevel error -f lavfi -i color=s=1280x720 -frames:v 1 -c:v h264_nvenc -f null -".split()
        ).returncode
        == 0
    )
    args = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-s",
        "1280x720",
        "-r",
        "25",
        "-i",
        "-",
        "-i",
        str(OUT / "mix.wav"),
        "-i",
        str(OUT / "English.srt"),
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-map",
        "2:s",
        "-c:v",
        "h264_nvenc" if hw else "libx264",
        "-b:v",
        "4M",
        "-pix_fmt",
        "yuv420p",
        "-af",
        "loudnorm=I=-16:TP=-1.5:LRA=8",
        "-ar",
        "48000",
        "-c:a",
        "aac",
        "-c:s",
        "mov_text",
        "-metadata:s:s:0",
        "language=eng",
        "-movflags",
        "+faststart",
        str(OUT / "pilot.mp4"),
    ]
    with sp.Popen(args, stdin=sp.PIPE) as p:
        for i, level in enumerate(levels):
            p.stdin.write(frame(base, i / 25, level, cue_ends).tobytes())
        p.stdin.close()
        if p.wait():
            raise RuntimeError("Encoding failed")


if __name__ == "__main__":
    from packages.register_pilot import register

    build()
    film()
    register()
