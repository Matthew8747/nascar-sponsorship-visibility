"""
Reddit mention collector (v2) - PullPush archive API.

=============================================================================
WHY THIS FILE EXISTS / WHY WE DEVIATED FROM THE ASSIGNMENT INSTRUCTIONS
=============================================================================
The Section 2 brief told us to collect Reddit data with PRAW against Reddit's
official API. That path failed, twice, for reasons outside our control:

  1. PRAW / official API - Reddit's 2023-2025 API changes mean an app-only
     script credential is required, and the free tier now rate-limits and
     403s unauthenticated `search.json` / `.json` endpoints. Our registered
     script credentials could not complete a season-wide historical search.

  2. RSS/Atom fallback (see `collect_reddit.py`, kept in the repo as the audit
     trail of attempt #2) - `r/NASCAR/search.rss` IS reachable without auth,
     so it proved the search terms worked. But the Atom feed exposes only
     title / author / date / link. It returns NO score, NO upvote ratio and
     NO comment count, and it caps at ~25 results per query. That run produced
     425 raw posts of which only 43 fell inside the 2024 season, covering
     22 of 36 races, with every engagement column NaN. The deliverable spec
     requires total_score / avg_score / total_comments /
     engagement_per_mention, so RSS alone cannot satisfy it.

  3. THIS FILE - PullPush (https://api.pullpush.io) is the community-run
     successor to Pushshift: a public read-only archive of Reddit submissions
     and comments. It supports exact epoch date windows (`after` / `before`),
     which is what we actually need for a fixed historical season, and it
     returns `score` and `num_comments` per submission. That restores every
     required deliverable column with real values.

CAVEAT TO CARRY INTO THE WRITE-UP (be honest about this in the presentation):
PullPush stores the score/comment counts captured when its crawler ingested
the post, usually within hours-to-days of posting. Reddit scores keep drifting
upward for a while after that, so these figures are a LOWER BOUND on final
engagement. They are consistent across all five sponsors and all 36 races, so
relative comparison between sponsors - which is the whole point of the
visibility model - remains valid. Absolute totals should not be quoted as
"final Reddit engagement".

=============================================================================
METHOD
=============================================================================
* Scope        : r/NASCAR submissions only (same subreddit as attempts 1 & 2,
                 so the three methods stay comparable).
* Window       : 2024-02-18 (Daytona 500) -> 2024-11-10 (Championship),
                 sent to the API as unix epochs, so no post-hoc date filtering
                 is needed and no off-season posts can leak in.
* Queries      : several term variants per sponsor (brand, brand+driver,
                 driver surname + brand) to widen recall.
* Paging       : PullPush caps at 100 rows per call. We page backwards by
                 moving `before` to the oldest `created_utc` seen, until a
                 page returns nothing or we pass `after`.
* De-dup       : by submission id, across every query/sponsor combination.
* Precision    : PullPush does substring matching, so "Ally" matches "finally",
                 "really", "actually". Every hit is re-validated against a
                 word-boundary regex over title + selftext before it is kept.
                 Rejected hits are counted and reported, not silently dropped.

Output: data/raw/reddit_mentions_2024_raw.csv   (saved incrementally)
"""
import re
import time
from datetime import datetime

import pandas as pd
import requests

API = "https://api.pullpush.io/reddit/search/submission/"
HEADERS = {
    "User-Agent": "NASCAR-Sponsorship-Analysis/2.0 (Educational Project; matthew164798@gmail.com)"
}

# 2024 Cup Series window: Daytona 500 -> Championship race at Phoenix.
START_DATE = datetime(2024, 2, 18)
END_DATE = datetime(2024, 11, 10)
AFTER = int(START_DATE.timestamp())
BEFORE = int(END_DATE.timestamp())

SUBREDDIT = "NASCAR"
PAGE_SIZE = 100
SLEEP = 1.5          # polite spacing between calls
MAX_PAGES = 12       # 1,200 posts per query is far more than any term returns

# Search terms per sponsor. Broad first (catches the most), then narrower
# combinations that pick up posts where the brand is written oddly.
TARGET_SPONSORS = {
    "FedEx":       ["FedEx", "Hamlin FedEx", "Denny Hamlin FedEx"],
    "NAPA":        ["NAPA", "NAPA Elliott", "Chase Elliott NAPA"],
    "McDonald's":  ["McDonalds", "McDonald's", "Bubba Wallace McDonalds"],
    "Ally":        ["Ally", "Ally Racing", "Alex Bowman Ally"],
    "Busch Light": ["Busch Light", "Busch Chastain", "Ross Chastain Busch"],
}

# Word-boundary validation patterns. These are what actually decide whether a
# PullPush substring hit counts as a real sponsor mention.
#   - "Ally" must be a standalone word (kills "finally"/"really"/"actually").
#   - "Busch" alone is ambiguous (Busch Light vs. the Busch Series vs. Kyle
#     Busch), so we require the word "light" nearby OR the explicit brand.
SPONSOR_PATTERNS = {
    "FedEx":       re.compile(r"\bfed\s?ex\b", re.I),
    "NAPA":        re.compile(r"\bnapa\b", re.I),
    "McDonald's":  re.compile(r"\bmc\s?donald'?s?\b", re.I),
    "Ally":        re.compile(r"\bally\b", re.I),
    "Busch Light": re.compile(r"\bbusch\s+light\b|\bbusch\b.{0,30}\blight\b", re.I),
}

RAW_OUT = "data/raw/reddit_mentions_2024_raw.csv"


def fetch_page(query, before, max_tries=4):
    """One PullPush page. Returns list of submission dicts (possibly empty)."""
    params = {
        "q": query,
        "subreddit": SUBREDDIT,
        "after": AFTER,
        "before": before,
        "size": PAGE_SIZE,
        "sort": "desc",
        "sort_type": "created_utc",
    }
    for attempt in range(max_tries):
        try:
            r = requests.get(API, params=params, headers=HEADERS, timeout=60)
        except requests.RequestException as e:
            print(f"      network error: {e}")
            time.sleep(10 * (attempt + 1))
            continue
        if r.status_code == 200:
            try:
                return r.json().get("data", [])
            except ValueError:
                print("      bad JSON, retrying")
                time.sleep(10)
                continue
        print(f"      HTTP {r.status_code} -> backoff")
        time.sleep(10 * (attempt + 1))
    return []


def main():
    rows = []
    seen = set()          # submission ids already kept
    rejected = 0          # substring hits that failed word-boundary validation

    for sponsor, terms in TARGET_SPONSORS.items():
        pattern = SPONSOR_PATTERNS[sponsor]
        print(f"\n[{sponsor}]")
        for term in terms:
            before = BEFORE
            kept_for_term = 0
            for page in range(MAX_PAGES):
                data = fetch_page(term, before)
                if not data:
                    break
                for post in data:
                    created = post.get("created_utc")
                    if created is None:
                        continue
                    pid = post.get("id")
                    title = post.get("title") or ""
                    selftext = post.get("selftext") or ""
                    # Re-validate: PullPush matched a substring, we require a word.
                    if not pattern.search(f"{title} {selftext}"):
                        rejected += 1
                        continue
                    if not pid or pid in seen:
                        continue
                    seen.add(pid)
                    kept_for_term += 1
                    rows.append({
                        "post_id": pid,
                        "sponsor": sponsor,
                        "search_term": term,
                        "title": title,
                        "score": post.get("score"),
                        "upvote_ratio": post.get("upvote_ratio"),
                        "num_comments": post.get("num_comments"),
                        "created_date": datetime.utcfromtimestamp(created),
                        "url": f"https://reddit.com{post.get('permalink', '')}",
                        "author": post.get("author", "[deleted]"),
                    })
                oldest = min(p["created_utc"] for p in data if p.get("created_utc"))
                if oldest <= AFTER or len(data) < PAGE_SIZE:
                    break
                before = int(oldest)      # page backwards
                time.sleep(SLEEP)
            print(f"   '{term}': +{kept_for_term} new valid mentions")
            # incremental save so a mid-run failure never loses progress
            pd.DataFrame(rows).to_csv(RAW_OUT, index=False)
            time.sleep(SLEEP)

    df = pd.DataFrame(rows)
    print(f"\n=== {len(df)} unique validated mentions in the 2024 season window ===")
    print(f"(rejected {rejected} substring false-positives, e.g. 'finally' matching 'Ally')")
    if not df.empty:
        print("\nBy sponsor:")
        print(df["sponsor"].value_counts().to_string())
        print(f"\nEngagement present: score on {df['score'].notna().sum()}/{len(df)}, "
              f"comments on {df['num_comments'].notna().sum()}/{len(df)}")
    df.to_csv(RAW_OUT, index=False)
    print(f"\nSaved -> {RAW_OUT}")


if __name__ == "__main__":
    main()
