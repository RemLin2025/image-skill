"""Generate images with a paid model through OpenRouter's Images API. Prints the real cost of each call.

  python3 generate.py "prompt" -o out/coffee --model google/gemini-nano-banana-2.1 --aspect 1:1 -n 2
  python3 generate.py "edit: make the cup matte black" --ref out/coffee-1.png -o out/coffee-edit
  python3 generate.py --list            # current image models + pricing

Needs OPENROUTER_API_KEY in the environment or a .env file (searched upward from the current folder).
"""
import argparse, base64, json, mimetypes, os, sys, urllib.request
from pathlib import Path

API = os.environ.get("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
DEFAULT_MODEL = "google/gemini-nano-banana-2.1"
EXT = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp", "image/svg+xml": ".svg"}


def load_key():
    if os.environ.get("OPENROUTER_API_KEY"):
        return os.environ["OPENROUTER_API_KEY"]
    for d in [Path.cwd(), *Path.cwd().parents]:
        env = d / ".env"
        if env.is_file():
            for line in env.read_text().splitlines():
                k, _, v = line.partition("=")
                if k.strip() == "OPENROUTER_API_KEY" and v.strip():
                    return v.strip().strip('"').strip("'")
    sys.exit("Missing OPENROUTER_API_KEY: add it to .env (see .env.example). Get one at https://openrouter.ai/keys")


def call(path, key, body=None):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"OpenRouter HTTP {e.code}: {e.read().decode(errors='replace')[:2000]}")


def data_url(path):
    mime = mimetypes.guess_type(path)[0] or "image/png"
    return f"data:{mime};base64," + base64.b64encode(Path(path).read_bytes()).decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt", nargs="?")
    ap.add_argument("-o", "--out", default="outputs/image", help="output path stem; files become <stem>-1.png, ...")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--aspect", help="e.g. 1:1, 16:9, 9:16, 4:5")
    ap.add_argument("-n", type=int, default=1, help="images to generate (each one is billed)")
    ap.add_argument("--ref", action="append", default=[], help="reference/input image to edit or match (repeatable)")
    ap.add_argument("--extra", default="{}", help='model-specific JSON merged into the request, e.g. \'{"quality":"high"}\'')
    ap.add_argument("--list", action="store_true", help="list image-output models and their pricing")
    a = ap.parse_args()
    key = load_key()

    if a.list:
        for m in call("/models", key)["data"]:
            if "image" in (m.get("architecture", {}).get("output_modalities") or []):
                p = {k: v for k, v in (m.get("pricing") or {}).items() if v not in ("0", 0, None)}
                print(f"{m['id']:<48} {json.dumps(p)}")
        return
    if not a.prompt:
        ap.error("prompt is required")
    if not 1 <= a.n <= 8:
        ap.error("-n must be 1–8")

    body = {"model": a.model, "prompt": a.prompt, "n": a.n, **json.loads(a.extra)}
    if a.aspect:
        body["aspect_ratio"] = a.aspect
    if a.ref:
        body["input_references"] = [{"type": "image_url", "image_url": {"url": data_url(r)}} for r in a.ref]

    res = call("/images", key, body)
    imgs = res.get("data") or []
    if not imgs:
        sys.exit(f"No image returned: {json.dumps(res)[:2000]}")
    stem = Path(a.out); stem.parent.mkdir(parents=True, exist_ok=True)
    for i, img in enumerate(imgs, 1):
        out = stem.parent / f"{stem.name}-{i}{EXT.get(img.get('media_type'), '.png')}"
        out.write_bytes(base64.b64decode(img["b64_json"]))
        print(f"Saved {out}")
    cost = (res.get("usage") or {}).get("cost")
    print(f"Model {a.model}  |  cost: " + (f"${cost:.4f}" if isinstance(cost, (int, float)) else "not reported"))


if __name__ == "__main__":
    main()
