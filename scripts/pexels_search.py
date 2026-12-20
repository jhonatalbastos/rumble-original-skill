#!/usr/bin/env python3
"""Search Pexels photos or videos through the registered custom.pexels credential.

The API key never appears here. dynamic_credentials places a surrogate in the
Authorization header and Muse swaps in the real key only for api.pexels.com.
"""
import argparse
import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def fetch(url):
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) MoneyPrinterTurbo-Pexels/1.0",
        },
    )
    add_surrogate_to_request(request, "custom.pexels", allowed_hosts=["api.pexels.com"])
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=90) as response:
            return read_json_response(response)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:500]
        raise SystemExit(f"Pexels API HTTP {exc.code}: {body}") from exc


def best_video_file(video, orientation="portrait"):
    files = [f for f in video.get("video_files", []) if f.get("link")]
    if not files:
        return None
    if orientation == "landscape":
        pool = [f for f in files if (f.get("width") or 0) >= (f.get("height") or 0)]
        target_width = 1280
    elif orientation == "square":
        pool = files
        target_width = 1080
    else:
        pool = [f for f in files if (f.get("height") or 0) >= (f.get("width") or 0)]
        target_width = 720
    pool = pool or files
    # Prefer a file near the target width: sharp enough, not huge.
    return min(pool, key=lambda f: abs((f.get("width") or 0) - target_width))


def main():
    parser = argparse.ArgumentParser(description="Search Pexels stock photos or videos")
    parser.add_argument("query")
    parser.add_argument("--type", choices=["videos", "photos"], default="videos")
    parser.add_argument("--orientation", choices=["portrait", "landscape", "square"], default="portrait")
    parser.add_argument("--per-page", type=int, default=5)
    args = parser.parse_args()

    params = urllib.parse.urlencode(
        {"query": args.query, "orientation": args.orientation, "per_page": args.per_page}
    )
    if args.type == "videos":
        data = fetch(f"https://api.pexels.com/v1/videos/search?{params}")
        results = []
        for video in data.get("videos", []):
            chosen = best_video_file(video, args.orientation)
            results.append(
                {
                    "id": video.get("id"),
                    "page_url": video.get("url"),
                    "duration_seconds": video.get("duration"),
                    "width": video.get("width"),
                    "height": video.get("height"),
                    "creator": (video.get("user") or {}).get("name"),
                    "file_url": chosen.get("link") if chosen else None,
                    "file_width": chosen.get("width") if chosen else None,
                    "file_height": chosen.get("height") if chosen else None,
                    "preview_image": video.get("image"),
                }
            )
    else:
        data = fetch(f"https://api.pexels.com/v1/search?{params}")
        results = []
        for photo in data.get("photos", []):
            src = photo.get("src") or {}
            results.append(
                {
                    "id": photo.get("id"),
                    "page_url": photo.get("url"),
                    "width": photo.get("width"),
                    "height": photo.get("height"),
                    "creator": photo.get("photographer"),
                    "file_url": src.get(args.orientation) or src.get("large") or src.get("original"),
                    "alt": photo.get("alt"),
                }
            )
    print(json.dumps({"query": args.query, "type": args.type, "results": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
