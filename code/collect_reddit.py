"""
Robust Reddit RSS collector for 2024 NASCAR sponsor mentions.

Background
----------
Reddit's unauthenticated JSON endpoints return 403/429 in 2026, so this uses the
public RSS/Atom search feed (r/NASCAR/search.rss). Two important corrections vs.
the original notebook:

  * t='all' (not 'year') -- in 2026, 'year' excludes all of 2024. 'all' lets the
    feed reach back into 2024.
  * sort over ['new', 'relevance'] -- 'new' surfaces the most 2024 posts; adding
    'relevance' broadens coverage. Results are de-duplicated by post id.

Limitation (documented): RSS provides NO engagement metrics (score / comments).
Those columns are emitted as NaN. We collect raw mentions; aggregation + the
deliverable file are produced in reddit_data_collection.ipynb.

Output: data/raw/reddit_mentions_2024_raw.csv  (saved incrementally)
"""
import time
import xml.etree.ElementTree as ET
from datetime import datetime

import pandas as pd
import requests

HEADERS = {
    "User-Agent": "NASCAR-Sponsorship-Analysis/1.0 (Educational Project; matthew164798@gmail.com)"
}
SEARCH_URL = "https://www.reddit.com/r/NASCAR/search.rss"
NS = {"a": "http://www.w3.org/2005/Atom"}

# 2024 Cup Series window: Daytona 500 -> Championship
START_DATE = datetime(2024, 2, 18)
END_DATE = datetime(2024, 11, 10)

TARGET_SPONSORS = {
    "FedEx": ["FedEx", "FedEx Hamlin", "Denny Hamlin FedEx"],
    "NAPA": ["NAPA", "NAPA Elliott", "Chase Elliott NAPA"],
    "McDonald's": ["McDonald's", "McDonalds Wallace", "Bubba Wallace McDonald"],
    "Ally": ["Ally Bowman", "Alex Bowman Ally", "Ally Racing"],
    "Busch Light": ["Busch Light", "Busch Light Chastain", "Ross Chastain Busch"],
}
SORTS = ["new", "relevance"]

RAW_OUT = "data/raw/reddit_mentions_2024_raw.csv"


def fetch(query, sort, max_tries=5):
    """GET the RSS feed with exponential backoff on 429/5xx. Returns bytes or None."""
    for attempt in range(max_tries):
        try:
            r = requests.get(
                SEARCH_URL,
                headers=HEADERS,
                params={"q": query, "restrict_sr": "on", "sort": sort, "t": "all"},
                timeout=30,
            )
        except requests.RequestException as e:
            print(f"      network error: {e}")
            time.sleep(20)
            continue
        if r.status_code == 200:
            return r.content
        wait = 20 * (attempt + 1)
        print(f"      {r.status_code} on '{query}'/{sort} -> wait {wait}s")
        time.sleep(wait)
    return None


def parse_entries(content, sponsor, term, sort):
    """Parse Atom entries into mention dicts (engagement metrics unavailable via RSS)."""
    out = []
    try:
        root = ET.fromstring(content)
    except ET.ParseError:
        return out
    for post in root.findall("a:entry", NS):
        pid = post.find("a:id", NS)
        post_id = pid.text if pid is not None else None
        title_el = post.find("a:title", NS)
        link_el = post.find("a:link", NS)
        pub_el = post.find("a:published", NS)
        auth_el = post.find("a:author/a:name", NS)
        created = None
        if pub_el is not None:
            try:
                created = datetime.fromisoformat(
                    pub_el.text.replace("Z", "+00:00")
                ).replace(tzinfo=None)
            except ValueError:
                created = None
        out.append(
            {
                "post_id": post_id,
                "sponsor": sponsor,
                "search_term": term,
                "sort": sort,
                "title": title_el.text if title_el is not None else "",
                "score": None,         # RSS limitation
                "upvote_ratio": None,  # RSS limitation
                "num_comments": None,  # RSS limitation
                "created_date": created,
                "url": link_el.attrib["href"] if link_el is not None else "",
                "author": auth_el.text if auth_el is not None else "[deleted]",
            }
        )
    return out


def main():
    rows = []
    seen = set()
    n_req = 0
    for sponsor, terms in TARGET_SPONSORS.items():
        print(f"\n[{sponsor}]")
        for term in terms:
            for sort in SORTS:
                n_req += 1
                content = fetch(term, sort)
                if content is None:
                    print(f"   '{term}'/{sort}: FAILED (gave up)")
                    continue
                entries = parse_entries(content, sponsor, term, sort)
                added = 0
                for e in entries:
                    if e["post_id"] and e["post_id"] not in seen:
                        seen.add(e["post_id"])
                        rows.append(e)
                        added += 1
                print(f"   '{term}'/{sort}: {len(entries)} entries, +{added} new")
                # incremental save so a late 429 never loses progress
                pd.DataFrame(rows).to_csv(RAW_OUT, index=False)
                time.sleep(18)  # polite base spacing

    df = pd.DataFrame(rows)
    print(f"\n=== Collected {len(df)} unique mentions across {n_req} requests ===")
    if not df.empty:
        df["created_date"] = pd.to_datetime(df["created_date"], errors="coerce")
        in_2024 = df[
            (df["created_date"] >= START_DATE) & (df["created_date"] <= END_DATE)
        ]
        print(f"Mentions within 2024 season window: {len(in_2024)}")
        print("By sponsor (2024 window):")
        print(in_2024["sponsor"].value_counts().to_string())
    df.to_csv(RAW_OUT, index=False)
    print(f"\nSaved -> {RAW_OUT}")


if __name__ == "__main__":
    main()
