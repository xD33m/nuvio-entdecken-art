"""The K-Drama pack, defined once: writes K-Drama-Collections.json (for Nuvio) and the
K-Drama cover folders at the end of collections.yaml.

Most folders ask TMDB directly from Nuvio (Nuvio TV 1.2 "tmdb" sources, Nuvio's own TMDB key), so
the K-Drama profile needs no extra AIOMetadata catalogs. The covers use the same TMDB query.
Two folders need rolling dates, which Nuvio's TMDB sources can't do: they use rows of the main
AIOMetadata config instead.  Run:  python tools/kdrama_pack.py
IDs found with the "TMDB lookup" workflow (2026-12-06).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ART = "https://raw.githubusercontent.com/xD33m/nuvio-entdecken-art/art/art"
KO = {"with_original_language": "ko"}

# name -> TMDB network id (from the 300 most popular Korean shows)
NETWORKS = [
    ("tvn", "tvN", 866), ("jtbc", "JTBC", 885), ("sbs", "SBS", 156), ("mbc", "MBC", 97),
    ("kbs2", "KBS2", 342), ("ena", "ENA", 5841), ("ocn", "OCN", 627), ("netflix", "Netflix", 213),
    ("disney-plus", "Disney+", 2739), ("tving", "TVING", 3897), ("coupang-play", "Coupang Play", 5169),
    ("wavve", "wavve", 3357),
]

# no variety, talk or news shows, no kids' shows or cartoons (KBS2 showed "The Return of Superman")
NOT_DRAMA = {"without_genres": "10764|10767|10763|10762|16"}


def tmdb(params, sort="popularity.desc", media="tv"):
    return {"kind": "tmdb", "params": {**KO, **(NOT_DRAMA if media == "tv" else {}), **params}, "sort": sort,
            "media": media}

def addon(type_, catalog, cover):
    return {"kind": "addon", "type": type_, "catalog": catalog, "cover": cover}

PACK = [
    ("discover", "Discover", "LANDSCAPE", "fan", [
        ("popular", "Popular", tmdb({"vote_count.gte": 50})),
        ("new", "New", addon("series", "tmdb.discover.series.k_dramas_neu.mwv4253f",
                             {"media": "tv", "language": "ko", "recent_days": 365, "min_votes": 30})),
        ("top-rated", "Top Rated", tmdb({"vote_count.gte": 500}, sort="vote_average.desc")),
        ("movies", "Movies", addon("movie", "tmdb.discover.movie.koreanische_filme.mwv46jhi",
                                   {"media": "movie", "language": "ko", "min_votes": 800})),
    ]),
    ("networks", "Networks", "LANDSCAPE", "logo", [
        (slug, title, tmdb({"with_networks": str(nid), "vote_count.gte": 10})) for slug, title, nid in NETWORKS
    ]),
    ("genres", "Genres", "POSTER", "backdrop", [
        ("romance", "Romance", tmdb({"with_keywords": "9840", "vote_count.gte": 50})),
        ("rom-com", "Rom-Com", tmdb({"with_genres": "35", "with_keywords": "9840", "vote_count.gte": 30})),
        ("melodrama", "Melodrama", tmdb({"with_keywords": "293016", "vote_count.gte": 10})),
        ("thriller", "Thriller", tmdb({"with_keywords": "316362|12565", "vote_count.gte": 30})),
        ("crime", "Crime", tmdb({"with_genres": "80", "vote_count.gte": 50})),
        ("mystery", "Mystery", tmdb({"with_genres": "9648", "vote_count.gte": 50})),
        ("fantasy", "Fantasy", tmdb({"with_genres": "10765", "vote_count.gte": 50})),
        ("action", "Action", tmdb({"with_genres": "10759", "vote_count.gte": 50})),
        ("comedy", "Comedy", tmdb({"with_genres": "35", "vote_count.gte": 50})),
        ("horror", "Horror & Zombies", tmdb({"with_keywords": "12377|186565|315058", "vote_count.gte": 10})),
    ]),
    ("themes", "Themes", "POSTER", "backdrop", [
        ("historical", "Historical", tmdb({"with_keywords": "192772|232421|276158", "vote_count.gte": 20})),
        ("medical", "Medical", tmdb({"with_keywords": "208788|11612|13005", "vote_count.gte": 20})),
        ("legal", "Legal", tmdb({"with_keywords": "222517|10909|49950", "vote_count.gte": 20})),
        ("revenge", "Revenge", tmdb({"with_keywords": "9748", "vote_count.gte": 20})),
        ("office", "Office", tmdb({"with_keywords": "6282|212796|1438", "vote_count.gte": 20})),
        ("school", "School & Youth", tmdb({"with_keywords": "6270|10683|10873", "vote_count.gte": 20})),
        ("family", "Family", tmdb({"with_keywords": "12279|10235", "vote_count.gte": 20})),
        ("time-travel", "Time Travel", tmdb({"with_keywords": "4379", "vote_count.gte": 10})),
        ("chaebol", "Chaebol", tmdb({"with_keywords": "318482", "vote_count.gte": 10})),
        ("webtoon", "Based on a Webtoon", tmdb({"with_keywords": "288474", "vote_count.gte": 30})),
    ]),
    ("decades", "Decades", "LANDSCAPE", "mosaic", [
        (f"{y}s", f"{y}s", tmdb({"first_air_date.gte": f"{y}-01-01", "first_air_date.lte": f"{y + 9}-12-31",
                                 "vote_count.gte": 100})) for y in (2020, 2010, 2000)
    ]),
]

# TMDB discover parameter -> Nuvio filter field
NUVIO_FILTER = {"with_original_language": "withOriginalLanguage", "with_genres": "withGenres",
                "with_keywords": "withKeywords", "with_networks": "withNetworks", "vote_count.gte": "voteCountGte",
                "first_air_date.gte": "releaseDateGte", "first_air_date.lte": "releaseDateLte",
                "without_genres": "withoutGenres"}


def nuvio_source(title, s):
    if s["kind"] == "addon":
        return {"provider": "addon", "addonId": "aio-metadata", "type": s["type"], "catalogId": s["catalog"]}
    filters = {NUVIO_FILTER[k]: (int(v) if k == "vote_count.gte" else v) for k, v in s["params"].items()}
    return {"provider": "tmdb", "tmdbSourceType": "DISCOVER", "title": title, "mediaType": s["media"].upper(),
            "sortBy": s["sort"], "filters": filters}


def cover_source(s):
    if s["kind"] == "addon":
        return s["cover"]
    src = {"media": s["media"], "min_votes": 1, "filters": dict(s["params"])}
    if s["sort"] == "vote_average.desc":
        src["sort"] = "rating"
    return src


def main():
    collections, yaml_lines = [], []
    for cat, label, shape, design, folders in PACK:
        art_cat = f"kdrama-{cat}"
        yaml_lines += [f"  - name: {art_cat}", f"    label: K-Drama {label}", f"    design: {design}",
                       f"    designs: [{design}]", "    extras: true", "    folders:"]
        nfolders = []
        for slug, title, s in folders:
            src = cover_source(s)
            extra = ""
            if cat == "networks":  # the network's logo on the cover and as the big title
                nid = s["params"]["with_networks"]
                src = {"media": "tv", "min_votes": 1, "networks": [int(nid)],
                       "filters": {k: v for k, v in s["params"].items() if k != "with_networks"}}
            yaml_lines.append(f"      - {{ slug: {slug}, title: {json.dumps(title)}{extra}, source: {json.dumps(src)} }}")
            base = f"{ART}/{art_cat}/{slug}"
            nfolders.append({
                "id": f"kdrama.{cat}.{slug}", "title": title, "tileShape": shape, "hideTitle": True,
                "focusGifEnabled": False, "sources": [nuvio_source(title, s)],
                "coverImageUrl": f"{base}/{'cover' if shape == 'POSTER' else 'wide'}.jpg",
                "titleLogoUrl": f"{base}/title.png", "heroBackdropUrl": f"{base}/hero.jpg",
            })
        collections.append({"id": f"kdrama.{cat}", "title": label, "showAllTab": True, "viewMode": "FOLLOW_LAYOUT",
                            "pinToTop": True, "focusGlowEnabled": True, "folders": nfolders})
    (ROOT / "K-Drama-Collections.json").write_text(json.dumps(collections, indent=2, ensure_ascii=False) + "\n",
                                                  encoding="utf-8", newline="\n")
    cfg = (ROOT / "collections.yaml").read_text(encoding="utf-8")
    start, end = "  # >>> K-Drama (written by tools/kdrama_pack.py, don't edit here)\n", "  # <<< K-Drama\n"
    block = start + "\n".join(yaml_lines) + "\n" + end
    if start in cfg:
        cfg = cfg[:cfg.index(start)] + block + cfg[cfg.index(end) + len(end):]
    else:
        cfg = cfg.rstrip("\n") + "\n\n" + block
    (ROOT / "collections.yaml").write_text(cfg, encoding="utf-8", newline="\n")
    print(f"{sum(len(c['folders']) for c in collections)} folders in {len(collections)} collections")


if __name__ == "__main__":
    main()
