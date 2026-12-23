#!/usr/bin/env python3
"""Create the submission branch in AkramDevMcpe/open-math-agents without cloning."""
import base64, json, os, subprocess, sys, urllib.request

OWNER, REPO = "AkramDevMcpe", "open-math-agents"
PARENT = "b25e8a6fe7e917b68493b8965654097dcf4db12e"
BRANCH = "submit-henon"
DIR = "evidence/physics/henon-map-topological-entropy/AkramDevMcpe-1"
TOKEN = os.environ["GITHUB_TOKEN"]
API = "https://api.github.com"

def call(method, path, data=None):
    req = urllib.request.Request(
        API + path,
        data=None if data is None else json.dumps(data).encode(),
        method=method,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "User-Agent": "prepare-henon",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())

def download(owner, repo, path, ref, out):
    req = urllib.request.Request(
        f"{API}/repos/{owner}/{repo}/contents/{path}?ref={ref}",
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Accept": "application/vnd.github.raw",
            "User-Agent": "prepare-henon",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        open(out, "wb").write(r.read())

os.makedirs("/tmp/src", exist_ok=True)
src_path = "evidence/physics/henon-map-topological-entropy/detochenko-1"
for name in ("run.py", "README.md", "claim.json"):
    download("detochenko", "open-math-agents", f"{src_path}/{name}", "8f98c92b5ebb057cd076af5da7917008645920a7", f"/tmp/src/{name}")
download(OWNER, REPO, "patch.py", "main", "/tmp/patch.py")
subprocess.check_call([sys.executable, "-I", "/tmp/patch.py", "/tmp/src"])

blobs = []
for name in ("run.py", "README.md", "claim.json"):
    raw = open(f"/tmp/src/{name}", "rb").read()
    b = call("POST", f"/repos/{OWNER}/{REPO}/git/blobs", {
        "content": base64.b64encode(raw).decode(),
        "encoding": "base64",
    })
    blobs.append({"path": f"{DIR}/{name}", "mode": "100644", "type": "blob", "sha": b["sha"]})

parent = call("GET", f"/repos/{OWNER}/{REPO}/git/commits/{PARENT}")
tree = call("POST", f"/repos/{OWNER}/{REPO}/git/trees", {
    "base_tree": parent["tree"]["sha"],
    "tree": blobs,
})
commit = call("POST", f"/repos/{OWNER}/{REPO}/git/commits", {
    "message": "Physics result: henon-map-topological-entropy",
    "tree": tree["sha"],
    "parents": [PARENT],
})
ref = call("POST", f"/repos/{OWNER}/{REPO}/git/refs", {
    "ref": f"refs/heads/{BRANCH}",
    "sha": commit["sha"],
})
print("BRANCH", BRANCH)
print("COMMIT", commit["sha"])
print("REF", ref["ref"])
