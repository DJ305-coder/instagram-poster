"""Usage:  python main.py generate   -> makes image for next tip
         python main.py publish    -> posts it to Instagram (Graph API)
"""
import json, os, sys, time
from pathlib import Path
import requests
from generate_image import render

ROOT = Path(__file__).parent
GRAPH = "https://graph.facebook.com/v21.0"

def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))

def current():
    state, items = load("state.json"), load("content.json")
    idx = state["next"]
    if idx >= len(items):
        sys.exit("content.json is finished! Add more tips.")
    return idx, items[idx]

def generate():
    idx, item = current()
    render(item, ROOT / "images" / f"post_{idx:03d}.jpg")
    print(f"generated post_{idx:03d}.jpg")

def publish():
    idx, item = current()
    repo = os.environ["GITHUB_REPOSITORY"]
    branch = os.environ.get("GITHUB_REF_NAME", "main")
    url = f"https://raw.githubusercontent.com/{repo}/{branch}/images/post_{idx:03d}.jpg"
    ig_id, token = os.environ["IG_USER_ID"], os.environ["IG_ACCESS_TOKEN"]
    caption = f"{item['caption']}\n\n{item['hashtags']}"

    for _ in range(12):  # wait until image is reachable
        if requests.head(url).status_code == 200:
            break
        time.sleep(10)
    else:
        sys.exit(f"image not reachable: {url}")

    r = requests.post(f"{GRAPH}/{ig_id}/media",
                      data={"image_url": url, "caption": caption, "access_token": token})
    r.raise_for_status()
    cid = r.json()["id"]

    for _ in range(12):  # wait until container is ready
        s = requests.get(f"{GRAPH}/{cid}", params={"fields": "status_code", "access_token": token}).json()
        if s.get("status_code") == "FINISHED":
            break
        if s.get("status_code") == "ERROR":
            sys.exit(f"container error: {s}")
        time.sleep(5)

    r = requests.post(f"{GRAPH}/{ig_id}/media_publish",
                      data={"creation_id": cid, "access_token": token})
    r.raise_for_status()
    print("published:", r.json())

    (ROOT / "state.json").write_text(json.dumps({"next": idx + 1}))

if __name__ == "__main__":
    {"generate": generate, "publish": publish}[sys.argv[1]]()
