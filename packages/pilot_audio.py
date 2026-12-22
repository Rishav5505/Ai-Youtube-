"""Original score and Foley synthesized from oscillators and filtered noise."""
from pathlib import Path
import wave
import numpy as np
from piper_tts import PiperVoice
import cv2

OUT = Path("output/lantern-flight")
LINES = [
    "One evening, Finn found a lantern with a tiny moon inside.",
    "He shook it twice. The little moon went dark.",
    "From the branches, Luna whispered, Listen. Someone needs us.",
    "Across the river, Milo called, I can't find the bridge!",
    "Finn lifted the lantern. Take my light, little friend!",
    "A golden trail curled across the water, all the way to Milo.",
    "Milo ran home. And the moon? It shone in all three hearts.",
]
RATE = 44100
DURATION = 42


def write(name, x):
    with wave.open(str(OUT / name), "wb") as f:
        f.setparams((1, 2, RATE, 0, "NONE", "none"))
        f.writeframes((np.clip(x, -1, 1) * 32000).astype("<i2").tobytes())


def stamp(t):
    return f"00:00:{int(t):02},{int(t*1000)%1000:03}"


def build():
    OUT.mkdir(exist_ok=True, parents=True)
    voice = PiperVoice.load("data/voices/en_US-ljspeech-medium.onnx")
    speech, music, fx = np.zeros((3, RATE * DURATION))
    subs = []
    for i, line in enumerate(LINES):
        y = np.concatenate([c.audio_float_array for c in voice.synthesize(line)])
        n = min(int(5.25 * RATE), round(len(y) * RATE / voice.config.sample_rate))
        start = i * 6 + 0.38
        a = int(start * RATE)
        speech[a : a + n] = (
            cv2.resize(y.reshape(1, -1), (n, 1), interpolation=cv2.INTER_LINEAR)[0] * 0.72
        )
        subs.append(f"{i+1}\n{stamp(start)} --> {stamp(start+n/RATE)}\n{line}\n\n")
    (OUT / "English.srt").write_text("".join(subs))
    (OUT / "English.vtt").write_text("WEBVTT\n\n" + "".join(s.replace(",", ".", 2) for s in subs))

    def bell(track, t, note, gain, length):
        a = int(RATE * t)
        v = track[a : a + int(RATE * length)]
        x = np.arange(len(v)) / RATE
        ph = 2 * np.pi * 440 * 2 ** ((note - 69) / 12) * x
        v += (
            gain
            * (np.sin(ph) + 0.23 * np.sin(2.003 * ph) + 0.08 * np.sin(3 * ph))
            * np.exp(-4 * x / length)
            * np.minimum(1, x * 80)
            * np.minimum(1, (length - x) * 40)
        )

    for bar, root in enumerate([50, 57, 47, 43, 50, 45, 47, 43, 50, 55, 47, 45, 43, 50]):
        third = 3 if root == 47 else 4
        bell(music, bar * 3, root - 12, 0.05, 2.96)
        for j, step in enumerate(
            [0, 7, 12, third + 12, 7, 12] if bar % 2 else [12, 7, third, 7, 14, 12]
        ):
            bell(music, bar * 3 + j * 0.5, root + step, 0.041, 1.15)
    for t in [7, 8, 24.5, 25, 30, 31, 32, 33, 34, 38, 39, 40]:
        for j, n in enumerate([81, 86, 90]):
            bell(fx, t + 0.09 * j, n, 0.043, 0.8)
    rng = np.random.default_rng(22)
    for t in [*np.arange(0.2, 5, 0.36), *np.arange(36, 39, 0.24), 13, 13.6, 14.2]:
        a = int(t * RATE)
        x = np.arange(8500) / RATE
        fx[a : a + len(x)] += (
            np.convolve(rng.normal(size=len(x)), np.ones(24) / 24, "same") * 0.26 * np.exp(-20 * x)
        )
    for name, track in [("score.wav", music), ("effects.wav", fx), ("narration.wav", speech)]:
        write(name, track)
    write("mix.wav", speech + music + fx)
    np.save(OUT / "levels.npy", np.abs(speech.reshape(DURATION * 25, -1)).mean(axis=1))


if __name__ == "__main__":
    build()
