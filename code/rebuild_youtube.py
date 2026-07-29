"""
YouTube data rebuild - date filtering + wider sponsor tagging.

=============================================================================
WHY THIS FILE EXISTS / WHAT WAS WRONG WITH THE FIRST PASS
=============================================================================
`youtube_data_collection.ipynb` searched YouTube per race and saved 354 videos.
A post-collection audit found two data-quality problems that would have
silently corrupted the visibility model:

  PROBLEM 1 - off-year videos counted as 2024 exposure.
    YouTube's relevance ranking does not respect the year in the query. The
    raw file contained a 2019 Daytona 500 highlight reel (12.3M views), plus
    videos published in 2009, 2013, 2020-2023, and 68 from 2025 and 15 from
    2026 - i.e. AFTER the season we are measuring. 139 of 354 videos were
    published outside 2024. Those views are not 2024 sponsor exposure, and the
    2019 reel alone was inflating Daytona's `total_race_views` by ~50%.

    FIX: keep a video only if it was published between (race date - 1 day) and
    (race date + 30 days). This is a *per-race* window, not just "year 2024" -
    a February video cannot be coverage of a November race. Result: 176 of 354
    videos kept, still covering all 36 races.

  PROBLEM 2 - sponsor tagging was far too narrow.
    The brief's `identify_sponsor_videos()` matched driver surnames against the
    video TITLE only. Official highlight titles are almost always generic
    ("2024 Daytona 500 Highlights | NASCAR on FOX"), so only 17 of 354 videos
    got tagged and 164 of 180 sponsor x race rows came out as literal zeros.

    FIX: match against title AND description, and match three signal types per
    sponsor - the brand name, the driver name, and the car number. The car
    number is the strongest signal in this data because NASCAR channels write
    "#11 Denny Hamlin" in descriptions even when the title is generic.

CAVEAT TO CARRY INTO THE WRITE-UP:
This is still *proxy* visibility. It measures whether a video's metadata
mentions the sponsor/driver, not how many seconds the car was on screen.
Genuine screen-time measurement needs computer vision on the video frames,
which is out of scope. Stated plainly: `sponsor_video_views` = views on videos
whose metadata references that sponsor's car.

API cost: re-fetching descriptions for 354 known video IDs costs 8 units
(videos.list, batched 50 at a time). No new search.list calls (100 units each)
are made, so this rebuild is essentially free against the 10,000/day quota.

Outputs:
  data/raw/youtube_videos_2024_raw.csv        (rebuilt: +description, +kept flag)
  data/processed/youtube_engagement_2024.csv  (36 races x 5 sponsors = 180 rows)
  data/processed/youtube_collection_metadata.json
"""
import json
import re
from datetime import datetime

import pandas as pd
from googleapiclient.discovery import build

from config import YOUTUBE_API_KEY

RAW = "data/raw/youtube_videos_2024_raw.csv"
OUT = "data/processed/youtube_engagement_2024.csv"
META = "data/processed/youtube_collection_metadata.json"

# Per-race publication window (days relative to race date).
LAG_LO, LAG_HI = -1, 30

# Sponsor -> (brand terms, driver terms, car number). All matched with word
# boundaries against title + description, case-insensitively.
SPONSOR_SIGNALS = {
    "FedEx":       (r"fed\s?ex",        r"hamlin",   r"11"),
    "NAPA":        (r"napa",            r"elliott",  r"9"),
    "McDonald's":  (r"mc\s?donald'?s?", r"wallace",  r"23"),
    "Ally":        (r"ally",            r"bowman",   r"48"),
    # Car #1 is deliberately NOT used for Busch Light: "#1" collides with
    # "#1 moment", "top 1", etc. in video metadata. Brand + driver only.
    "Busch Light": (r"busch\s+light",   r"chastain", None),
}


def sponsor_pattern(brand, driver, car):
    """Compile one regex that fires on brand OR driver OR '#<car>'."""
    parts = [brand, driver]
    if car:
        parts.append(rf"#\s?{car}\b")
    return re.compile("|".join(rf"(?:\b{p})" if not p.startswith("#") else p
                              for p in parts), re.I)


def fetch_descriptions(video_ids):
    """videos.list(part=snippet) for known IDs - 1 unit per batch of 50."""
    yt = build("youtube", "v3", developerKey=YOUTUBE_API_KEY)
    desc = {}
    for i in range(0, len(video_ids), 50):
        batch = video_ids[i:i + 50]
        resp = yt.videos().list(part="snippet", id=",".join(batch)).execute()
        for item in resp.get("items", []):
            desc[item["id"]] = item["snippet"].get("description", "")
        print(f"  descriptions {min(i + 50, len(video_ids))}/{len(video_ids)}")
    return desc


def main():
    df = pd.read_csv(RAW)
    print(f"Loaded {len(df)} raw videos across {df.race_number.nunique()} races")

    # --- 1. descriptions -----------------------------------------------------
    if "description" not in df.columns or df.get("description", pd.Series()).isna().all():
        ids = df.video_id.dropna().unique().tolist()
        desc = fetch_descriptions(ids)
        df["description"] = df.video_id.map(desc).fillna("")
    else:
        df["description"] = df["description"].fillna("")

    # --- 2. per-race publication window --------------------------------------
    pub = pd.to_datetime(df.publish_date).dt.tz_localize(None)
    race = pd.to_datetime(df.race_date)
    df["publish_lag_days"] = (pub - race).dt.days
    df["in_race_window"] = df.publish_lag_days.between(LAG_LO, LAG_HI)
    dropped = int((~df.in_race_window).sum())
    print(f"Date filter [{LAG_LO},{LAG_HI}] days: kept {int(df.in_race_window.sum())}, "
          f"dropped {dropped} off-window videos")

    kept = df[df.in_race_window].copy()
    print(f"Races still covered: {kept.race_number.nunique()}/36")

    # --- 3. sponsor tagging (title + description, 3 signal types) ------------
    blob = (kept.video_title.fillna("") + " || " + kept.description).str.replace(
        r"\s+", " ", regex=True)
    for sponsor, (brand, driver, car) in SPONSOR_SIGNALS.items():
        pat = sponsor_pattern(brand, driver, car)
        kept[f"features_{sponsor}"] = blob.str.contains(pat, na=False)
        print(f"  {sponsor}: {int(kept[f'features_{sponsor}'].sum())} videos tagged")

    # --- 4. aggregate to the deliverable schema ------------------------------
    # Full 36 x 5 grid: a race where a sponsor's car was never mentioned is a
    # real observation (zero exposure), not a missing value.
    rows = []
    for race_num, g in kept.groupby("race_number"):
        total_views = int(g.view_count.fillna(0).sum())
        for sponsor in SPONSOR_SIGNALS:
            sv = g[g[f"features_{sponsor}"]]
            views = int(sv.view_count.fillna(0).sum())
            rows.append({
                "sponsor": sponsor,
                "race_name": g.race_name.iloc[0],
                "race_number": int(race_num),
                "total_race_views": total_views,
                "sponsor_video_count": int(len(sv)),
                "sponsor_video_views": views,
                "sponsor_video_likes": int(sv.like_count.fillna(0).sum()),
                "view_share": round(views / total_views * 100, 4) if total_views else 0.0,
            })
    summary = pd.DataFrame(rows).sort_values(["race_number", "sponsor"])
    summary.to_csv(OUT, index=False)
    print(f"\nSaved -> {OUT} ({len(summary)} rows, "
          f"{int((summary.sponsor_video_count > 0).sum())} non-zero sponsor rows)")

    # rewrite raw with the audit columns so the filtering is reproducible
    df.to_csv(RAW, index=False)

    meta = {
        "collection_date": datetime.now().isoformat(),
        "rebuild_note": "date-filtered + widened sponsor tagging; see rebuild_youtube.py header",
        "videos_searched": int(len(df)),
        "videos_kept_in_race_window": int(df.in_race_window.sum()),
        "videos_dropped_off_window": dropped,
        "publication_window_days": [LAG_LO, LAG_HI],
        "total_views_kept": int(kept.view_count.fillna(0).sum()),
        "races_covered": int(kept.race_number.nunique()),
        "sponsors_tracked": list(SPONSOR_SIGNALS),
        "tagging_signals": "brand name OR driver name OR car number, over title + description",
        "limitation": "metadata-based proxy for on-screen exposure; no computer vision applied",
    }
    with open(META, "w") as f:
        json.dump(meta, f, indent=2)
    print(f"Saved -> {META}")


if __name__ == "__main__":
    main()
