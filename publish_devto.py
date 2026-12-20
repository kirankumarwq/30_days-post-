import json, os, sys, urllib.error, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

API_URL = "https://dev.to/api/articles"
POSTS_DIR = Path("posts")
LOG_FILE = Path("published_log.json")
IST = timezone(timedelta(hours=5, minutes=30))

def parse_frontmatter(raw):
    if not raw.startswith("---"):
        return {}, raw.strip()
    parts = raw.split("---", 2)
    if len(parts) < 3:
        return {}, raw.strip()
    meta = {}
    for line in parts[1].strip().splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if k == "tags":
            meta[k] = [t.strip().lower() for t in v.split(",") if t.strip()][:4]
        elif k == "published":
            meta[k] = v.lower() == "true"
        else:
            meta[k] = v
    return meta, parts[2].strip()

def main():
    api_key = os.environ.get("DEVTO_API_KEY", "").strip()
    if not api_key:
        print("Missing DEVTO_API_KEY", file=sys.stderr)
        return 1
    if not POSTS_DIR.exists():
        return 0
    today = datetime.now(IST).strftime("%Y-%m-%d")
    log = json.loads(LOG_FILE.read_text()) if LOG_FILE.exists() else {}
    for f in sorted(POSTS_DIR.glob("*.md")):
        if f.name in log:
            continue
        meta, body = parse_frontmatter(f.read_text(encoding="utf-8"))
        if not meta.get("title"):
            continue
        if meta.get("publish_date", "") > today:
            continue
        article = {
            "title": meta["title"],
            "published": meta.get("published", True),
            "body_markdown": body,
            "description": meta.get("description", ""),
            "tags": meta.get("tags", []),
        }
        if meta.get("series"):
            article["series"] = meta["series"]
        if meta.get("cover_image"):
            article["main_image"] = meta["cover_image"]
        req = urllib.request.Request(
            API_URL,
            data=json.dumps({"article": article}).encode(),
            method="POST",
            headers={"Content-Type": "application/json", "api-key": api_key, "User-Agent": "devto-bot/1.0"},
        )
        res = json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
        log[f.name] = {"id": res.get("id"), "url": res.get("url"), "published_at": datetime.now(IST).isoformat()}
        LOG_FILE.write_text(json.dumps(log, indent=2) + "\n")
        print("Published:", res.get("url"))
        break
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
