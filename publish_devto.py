import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

DEVTO_API_URL = "https://dev.to/api/articles"
GEMINI_MODELS = [
    os.environ.get("GEMINI_MODEL", "").strip() or "gemini-3.8-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
]
POSTS_DIR = Path("posts")
LOG_FILE = Path("published_log.json")
IST = timezone(timedelta(hours=5, minutes=30))

# Fresh start schedule: Day 2 (2026-12-25) through Day 30 (2027-01-22)
TOPIC_SCHEDULE = [
    ("2026-12-25", "day-02", "Subnetting Without the Headache: A Practical /24 to /30 Guide"),
    ("2026-12-26", "day-03", "Default Gateway vs. DNS Server: Why One Fails Differently"),
    ("2026-12-27", "day-04", "TCP vs. UDP: Why Ping Works While VoIP or Video Stutters"),
    ("2026-12-28", "day-05", "Static IP vs. DHCP vs. DHCP Reservation"),
    ("2026-12-29", "day-06", "ARP Explained: How Devices Actually Find Each Other on a LAN"),
    ("2026-12-30", "day-07", "Ports Every IT Admin Should Know by Heart"),
    ("2026-12-31", "day-08", "CGNAT Explained: Why Your Public IP Might Not Be Public"),
    ("2027-01-01", "day-09", "IKEv1 vs. IKEv2: What Changes When You Upgrade a Tunnel"),
    ("2027-01-02", "day-10", "How to Read NO_PROPOSAL_CHOSEN in 60 Seconds"),
    ("2027-01-03", "day-11", "Phase 1 vs. Phase 2 in IPsec VPNs (With the Rekey Trap)"),
    ("2027-01-04", "day-12", "Perfect Forward Secrecy (PFS): Why One Checkbox Breaks Rekeys"),
    ("2027-01-05", "day-13", "Hairpin NAT & Loopback: Why You Can't Always Ping Your Own Public IP"),
    ("2027-01-06", "day-14", "Policy-Based vs. Route-Based VPNs: Which One Scales Better?"),
    ("2027-01-07", "day-15", "The 5-Step Escalation Ladder When a Branch Goes Offline"),
    ("2027-01-08", "day-16", "Why ping 8.8.8.8 Fails Even When the Internet Works"),
    ("2027-01-09", "day-17", "Gateway Pings Fine, Internet Is Dead: What to Check Next"),
    ("2027-01-10", "day-18", "Decoding High Latency Spikes: LAN Wi-Fi vs. ISP Routing"),
    ("2027-01-11", "day-19", "DNS Caching Bugs: When flushdns Fixes It (and When It Doesn't)"),
    ("2027-01-12", "day-20", "Dual-WAN Failover Without Breaking Active Directory or VPNs"),
    ("2027-01-13", "day-21", "MTU & MSS Clamping: The Silent Killer of Slow Web Portals"),
    ("2027-01-14", "day-22", "7 PowerShell One-Liners Every IT Support Tech Should Save"),
    ("2027-01-15", "day-23", "Building a Simple Multi-Branch Connectivity Monitor From Scratch"),
    ("2027-01-16", "day-24", "ICMP vs. TCP Port Checks: Designing Smarter Uptime Alerts"),
    ("2027-01-17", "day-25", "Documenting Branch Networks So Future-You Doesn't Panic"),
    ("2027-01-18", "day-26", "Secure Remote Support: Public RDP vs. SSL VPN + LAN IP"),
    ("2027-01-19", "day-27", "How to Write an ISP Escalation Email That Gets Fixed Faster"),
    ("2027-01-20", "day-28", "PPPoE vs. Static IP Lines for Small Offices"),
    ("2027-01-21", "day-29", "Building a Morning Network Health Checklist (Takes 5 Minutes)"),
    ("2027-01-22", "day-30", "What 30 Days of Writing About Networking Taught Me"),
]


def clean_tags(raw_tags):
    if isinstance(raw_tags, str):
        raw_tags = raw_tags.split(",")
    cleaned = []
    for t in raw_tags:
        tag = re.sub(r"[^a-z0-9]", "", str(t).lower())
        if tag and tag not in cleaned:
            cleaned.append(tag)
        if len(cleaned) == 4:
            break
    return cleaned or ["networking", "itsupport", "sysadmin"]


def parse_frontmatter(raw_text):
    if not raw_text.startswith("---"):
        return {}, raw_text.strip()
    parts = raw_text.split("---", 2)
    if len(parts) < 3:
        return {}, raw_text.strip()
    meta = {}
    for line in parts[1].strip().splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if k == "tags":
            meta[k] = clean_tags(v)
        elif k == "published":
            meta[k] = v.lower() == "true"
        else:
            meta[k] = v
    return meta, parts[2].strip()


def load_log():
    if LOG_FILE.exists():
        return json.loads(LOG_FILE.read_text(encoding="utf-8"))
    return {}


def save_log(log):
    LOG_FILE.write_text(json.dumps(log, indent=2) + "\n", encoding="utf-8")


def generate_post_with_gemini(gemini_key, topic_title):
    prompt = (
        f'Write a concise, practical DEV.to blog post (500 to 700 words) titled: "{topic_title}". '
        "Audience: IT support engineers, beginners, and sysadmins. "
        "Strict privacy rules: NEVER invent or mention real company names, real ISP names, or real public IPs. "
        "Use ONLY generic RFC example data: example.com, 203.0.113.x, 198.51.100.x, 192.0.2.x, 10.0.x.x, Branch A, Branch B. "
        "Include clear Markdown subheadings, at least one short practical comparison table or bullet list, and one useful PowerShell/CLI snippet. "
        "Return ONLY valid JSON with keys: "
        '"title" (string), '
        '"description" (string under 140 chars), '
        '"tags" (array of 4 lowercase alphanumeric strings with no spaces or hyphens), '
        '"body_markdown" (string containing the Markdown article without the title heading or frontmatter).'
    )

    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "temperature": 0.6,
        },
    }).encode("utf-8")

    last_error = None
    for model in GEMINI_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={gemini_key}"
        req = urllib.request.Request(
            url,
            data=payload,
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            parsed = json.loads(text)
            parsed["tags"] = clean_tags(parsed.get("tags", []))
            return parsed
        except urllib.error.HTTPError as err:
            last_error = f"{model} HTTP {err.code}: {err.read().decode('utf-8', errors='replace')}"
            print(f"Model fallback from {last_error}", file=sys.stderr)
        except Exception as err:
            last_error = f"{model} error: {err}"
            print(f"Model fallback from {last_error}", file=sys.stderr)

    raise RuntimeError(f"All Gemini models failed: {last_error}")


def publish_to_devto(devto_key, meta, body):
    article = {
        "title": meta["title"],
        "published": meta.get("published", True),
        "body_markdown": body,
        "description": meta.get("description", ""),
        "tags": clean_tags(meta.get("tags", [])),
    }
    if meta.get("series"):
        article["series"] = meta["series"]
    if meta.get("cover_image"):
        article["main_image"] = meta["cover_image"]

    req = urllib.request.Request(
        DEVTO_API_URL,
        data=json.dumps({"article": article}).encode("utf-8"),
        method="POST",
        headers={
            "Content-Type": "application/json",
            "api-key": devto_key,
            "User-Agent": "devto-auto-publisher/2.1",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def save_generated_markdown(path, meta, body):
    POSTS_DIR.mkdir(parents=True, exist_ok=True)
    tags_str = ", ".join(meta["tags"])
    cover_line = f'cover_image: "{meta["cover_image"]}"\n' if meta.get("cover_image") else ""
    md = (
        f'---\n'
        f'title: "{meta["title"].replace(chr(34), chr(39))}"\n'
        f'published: true\n'
        f'description: "{meta["description"].replace(chr(34), chr(39))}"\n'
        f'tags: {tags_str}\n'
        f'series: "{meta["series"]}"\n'
        f'publish_date: "{meta["publish_date"]}"\n'
        f'{cover_line}'
        f'---\n\n'
        f'{body.strip()}\n'
    )
    path.write_text(md, encoding="utf-8")


def main():
    devto_key = os.environ.get("DEVTO_API_KEY", "").strip()
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not devto_key:
        print("Missing DEVTO_API_KEY secret.", file=sys.stderr)
        return 1

    today_ist = datetime.now(IST).strftime("%Y-%m-%d")
    log = load_log()

    # 1. First, publish any pre-written due .md file in posts/
    if POSTS_DIR.exists():
        for md_file in sorted(POSTS_DIR.glob("*.md")):
            if md_file.name in log:
                continue
            meta, body = parse_frontmatter(md_file.read_text(encoding="utf-8"))
            if not meta.get("title"):
                continue
            if meta.get("publish_date", "") > today_ist:
                continue
            print(f"Publishing existing file {md_file.name}: {meta['title']}")
            res = publish_to_devto(devto_key, meta, body)
            log[md_file.name] = {
                "id": res.get("id"),
                "url": res.get("url"),
                "published_at": datetime.now(IST).isoformat(),
            }
            save_log(log)
            print("Published:", res.get("url"))
            return 0

    # 2. Otherwise, auto-generate the next unpublished scheduled topic via Gemini API
    if not gemini_key:
        print("No due .md files and GEMINI_API_KEY secret is missing.", file=sys.stderr)
        return 1

    for sched_date, slug, title in TOPIC_SCHEDULE:
        fname = f"{slug}.md"
        if fname in log:
            continue
        if sched_date > today_ist:
            print(f"Next topic {fname} is scheduled for {sched_date} (today IST is {today_ist}).")
            return 0

        print(f"Generating {fname} with Gemini API: {title}")
        generated = generate_post_with_gemini(gemini_key, title)
        meta = {
            "title": generated.get("title", title),
            "published": True,
            "description": generated.get("description", ""),
            "tags": generated["tags"],
            "series": "30 Days of Practical Networking",
            "publish_date": sched_date,
        }
        body = generated["body_markdown"].strip()

        # Automatically attach matching cover image from images/day-XX.png
        for ext in ("png", "jpg", "jpeg", "webp"):
            img_path = Path("images") / f"{slug}.{ext}"
            if img_path.exists():
                repo = os.environ.get("GITHUB_REPOSITORY", "")
                if repo:
                    meta["cover_image"] = f"https://raw.githubusercontent.com/{repo}/main/images/{slug}.{ext}"
                break

        save_generated_markdown(POSTS_DIR / fname, meta, body)
        res = publish_to_devto(devto_key, meta, body)
        log[fname] = {
            "id": res.get("id"),
            "url": res.get("url"),
            "published_at": datetime.now(IST).isoformat(),
            "auto_generated": True,
        }
        save_log(log)
        print("Auto-generated and published:", res.get("url"))
        return 0

    print("All scheduled topics are complete!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
