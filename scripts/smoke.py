"""Read-only checks against the local Compose demo. Run after the first mock render."""
import hashlib
import concurrent.futures
from time import perf_counter
import requests

BASE = "http://127.0.0.1:8000/api/"


def get(path):
    res = requests.get(BASE + path, timeout=15)
    res.raise_for_status()
    return res


def main():
    assert get("health").json()["status"] == "ok"
    assert all(get("services").json().values())
    episode = next(e for e in get("episodes").json() if e["id"] == "moon-lantern")
    assert episode["cost"] == 0 and episode["status"] == "REVIEW_PENDING"
    url = "episodes/moon-lantern/"
    story = get(url + "story.json").json()
    assert len(story["scenes"]) == 15
    assert len(story["report"]["candidates"]) == 10
    assert get(url + "captions.srt").text.count("-->") == 15
    assert get(url + "captions.vtt").text.startswith("WEBVTT")
    assert get(url + "cover-0.png").content.startswith(b"\x89PNG")
    quality = get(url + "quality.json").json()
    for name in ["preview.mp4", "short-1.mp4", "short-2.mp4"]:
        assert hashlib.sha256(get(url + name).content).hexdigest() == quality[name]["sha256"]
    assert requests.get(BASE + url + "events.jsonl", timeout=5).status_code == 404
    start = perf_counter()
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        assert all(r.ok for r in pool.map(get, ["health", "episodes"] * 25))
    print(f"Demo checks passed. 50 local reads with 8 clients in {perf_counter()-start:.2f}s")


if __name__ == "__main__":
    main()
