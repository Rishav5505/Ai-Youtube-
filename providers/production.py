"""Native-only adapters. No API route unlocks remote spend or upload."""
import base64
import os
import time
from pathlib import Path
import requests


def require_approval(action, quantity):
    # Deliberately no environment, CLI, model output or dashboard override.
    raise PermissionError(f"{action} ({quantity}) requires explicit user approval")


def local_script(prompt, schema=None):
    # Fixed local tag. Never pull models or fall back to a hosted model.
    with requests.Session() as client:
        client.trust_env = False
        response = client.post(
            "http://127.0.0.1:11434/api/generate",
            json={
                "model": "qwen2.5:1.5b",
                "prompt": prompt,
                "stream": False,
                **({"format": schema} if schema else {}),
                "keep_alive": 0,
                "options": {"num_ctx": 4096, "num_predict": 1600 if schema else 240},
            },
            timeout=180,
            allow_redirects=False,
        )
        response.raise_for_status()
        return response.json()["response"]


def cloud_speech(text):
    if not 0 < len(text.encode()) <= 5000:
        raise ValueError("Use 1 to 5000 UTF-8 bytes per synthesis")
    require_approval("Google Cloud TTS", len(text))
    res = requests.post(
        "https://texttospeech.googleapis.com/v1/text:synthesize",
        headers={"Authorization": "Bearer " + os.environ["GOOGLE_ACCESS_TOKEN"]},
        json={
            "input": {"text": text},
            "voice": {"languageCode": "en-US", "name": "en-US-Standard-C"},
            "audioConfig": {"audioEncoding": "LINEAR16"},
        },
        timeout=90,
        allow_redirects=False,
    )
    res.raise_for_status()
    return base64.b64decode(res.json()["audioContent"], validate=True)


def runway(prompt, reference=None, animate=False):
    """Return a temporary output URL. Poll one task without resubmitting it."""
    if not prompt.strip() or len(prompt) > 1000 or (animate and not reference):
        raise ValueError("Provide a prompt and a PNG start frame for animation")
    require_approval("Runway credits", 25 if animate else 5)
    headers = {
        "X-Runway-Version": "2024-11-06",
        "Authorization": "Bearer " + os.environ["RUNWAYML_API_SECRET"],
    }
    url = "https://api.dev.runwayml.com/v1/"
    payload = {"promptText": prompt, "ratio": "1280:720", "model": "gen4_image"}
    if reference:
        data = Path(reference).read_bytes()
        if not data.startswith(b"\x89PNG\r\n\x1a\n") or len(data) > 3700000:
            raise ValueError("Expected a PNG under 3.7 MB")
        uri = "data:image/png;base64," + base64.b64encode(data).decode()
        if animate:
            payload.update(model="gen4_turbo", promptImage=uri, duration=5)
        else:
            payload["referenceImages"] = [{"uri": uri, "tag": "cast"}]
    res = requests.post(
        url + ("image_to_video" if animate else "text_to_image"),
        headers=headers,
        json=payload,
        timeout=60,
        allow_redirects=False,
    )
    res.raise_for_status()
    task = res.json()["id"]
    for _ in range(120):
        time.sleep(5)
        res = requests.get(
            url + "tasks/" + task, headers=headers, timeout=30, allow_redirects=False
        )
        res.raise_for_status()
        state = res.json()
        if state["status"] == "SUCCEEDED":
            return state["output"][0]
        if state["status"] in ("FAILED", "CANCELED", "CANCELLED"):
            raise RuntimeError(f"Runway task {task} stopped")
    raise TimeoutError(f"Check task {task} before retrying")


def youtube_client(client_secrets):
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    require_approval("YouTube OAuth", 1)
    flow = InstalledAppFlow.from_client_secrets_file(
        str(client_secrets), scopes=["https://www.googleapis.com/auth/youtube.upload"]
    )
    credentials = flow.run_local_server(host="127.0.0.1", port=0, access_type="online")
    return build("youtube", "v3", credentials=credentials, cache_discovery=False)


def upload_private(db, key, client):
    """Only reviewed, unchanged made-for-kids content. No publish or schedule call."""
    from apps.api.models import Episode, YouTubeUpload
    from googleapiclient.http import MediaFileUpload
    from hashlib import sha256
    from apps.api.models import GenerationJob

    episode = db.query(Episode).filter_by(episode_id=key).one()
    if episode.status != "APPROVED" or episode.made_for_kids is not True:
        raise PermissionError("Review required")
    path = Path(episode.video_file_path)
    job = db.query(GenerationJob).filter_by(job_id=key).one()
    if (
        job.provider == "mock"
        or sha256(path.read_bytes()).hexdigest() != job.output[path.name]["sha256"]
    ):
        raise PermissionError("Unverified or mock video")
    require_approval("YouTube private upload", key)
    row = YouTubeUpload(
        upload_id="private-" + key,
        episode=episode,
        channel=episode.channel,
        made_for_kids=True,
        privacy_status="private",
        status="UPLOADING",
    )
    db.add(row)
    db.commit()  # Unique reservation survives interrupted transfers. Reconcile before retry.
    request = client.videos().insert(
        part="snippet,status",
        notifySubscribers=False,
        body={
            "snippet": {
                "title": episode.title,
                "description": "Original animation with AI narration.",
            },
            "status": {
                "privacyStatus": "private",
                "selfDeclaredMadeForKids": True,
                "containsSyntheticMedia": True,
            },
        },
        media_body=MediaFileUpload(
            str(path), mimetype="video/mp4", chunksize=8388608, resumable=True
        ),
    )
    result = None
    while result is None:
        _, result = request.next_chunk(num_retries=3)
    row.youtube_video_id = result["id"]
    row.status = "PRIVATE_UPLOADED"
    db.commit()
    return row.youtube_video_id
