"""Print TMDB IDs for collection folders: the networks behind a language's popular shows, and keywords.

    python tools/tmdb_lookup.py --language ko --pages 15 --keywords "romance,zombie,revenge"

Needs TMDB_API_KEY. Used once to find the IDs for the K-Drama pack; kept for the next pack.
"""
import argparse
import collections
import os
import sys

import requests

API = "https://api.themoviedb.org/3"


def get(path, **params):
    r = requests.get(f"{API}{path}", params={"api_key": os.environ["TMDB_API_KEY"], **params}, timeout=30)
    r.raise_for_status()
    return r.json()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--language", default="ko")
    ap.add_argument("--pages", type=int, default=10)
    ap.add_argument("--keywords", default="")
    a = ap.parse_args()

    nets = collections.Counter()
    names = {}
    for page in range(1, a.pages + 1):
        for show in get("/discover/tv", with_original_language=a.language, sort_by="popularity.desc",
                        page=page, **{"vote_count.gte": 20}).get("results", []):
            for n in get(f"/tv/{show['id']}").get("networks", []):
                nets[n["id"]] += 1
                names[n["id"]] = n["name"]
    print(f"== networks of the {a.pages * 20} most popular '{a.language}' shows")
    for nid, count in nets.most_common(40):
        print(f"{count:4}  {nid:6}  {names[nid]}")

    for kw in [k.strip() for k in a.keywords.split(",") if k.strip()]:
        hits = get("/search/keyword", query=kw).get("results", [])[:6]
        print(f"== keyword '{kw}': " + "; ".join(f"{h['id']} {h['name']}" for h in hits))
    sys.stdout.flush()


if __name__ == "__main__":
    main()
