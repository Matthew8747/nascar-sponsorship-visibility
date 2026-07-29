"""Assemble the three submission CSVs with the EXACT column schemas required by
the Step 2 deliverable, then run the final validation report.

Sources (working files produced by the three collection notebooks):
  reddit  -> data/processed/reddit_mentions_2024.csv
  youtube -> data/processed/youtube_engagement_2024.csv
  news    -> data/processed/news_mentions_2024.csv

Outputs (exact submission names):
  data/processed/reddit_mentions.csv
  data/processed/youtube_engagement.csv
  data/processed/news_mentions.csv
"""
import pandas as pd

PROC = "data/processed"

REDDIT_COLS = ["sponsor", "race_name", "race_number", "mention_count",
               "total_score", "avg_score", "total_comments", "engagement_per_mention"]
YT_COLS = ["sponsor", "race_name", "race_number", "total_race_views",
           "sponsor_video_count", "sponsor_video_views", "sponsor_video_likes", "view_share"]
NEWS_COLS = ["sponsor", "race_name", "race_number",
             "total_mentions", "primary_mentions", "weighted_mentions"]


def conform(path, cols, name):
    df = pd.read_csv(path)
    for col in cols:
        if col not in df.columns:
            df[col] = pd.NA
    df = df[cols]
    print(f"{name}: {len(df)} rows -> {cols}")
    return df


reddit = conform(f"{PROC}/reddit_mentions_2024.csv", REDDIT_COLS, "reddit")
youtube = conform(f"{PROC}/youtube_engagement_2024.csv", YT_COLS, "youtube")
news = conform(f"{PROC}/news_mentions_2024.csv", NEWS_COLS, "news")

reddit.to_csv(f"{PROC}/reddit_mentions.csv", index=False)
youtube.to_csv(f"{PROC}/youtube_engagement.csv", index=False)
news.to_csv(f"{PROC}/news_mentions.csv", index=False)
print("\nWrote reddit_mentions.csv, youtube_engagement.csv, news_mentions.csv\n")

# ---------------- Final validation report ----------------
print("=== Exposure Data Validation ===\n")
target_sponsors = ["FedEx", "NAPA", "McDonald's", "Ally", "Busch Light"]

print("Sponsor Coverage (rows per sponsor):")
for sp in target_sponsors:
    print(f"  {sp}: Reddit={len(reddit[reddit['sponsor']==sp])}, "
          f"YouTube={len(youtube[youtube['sponsor']==sp])}, "
          f"News={len(news[news['sponsor']==sp])}")

print("\nRace Coverage:")
print(f"  Reddit:  {reddit['race_number'].nunique()}/36 races")
print(f"  YouTube: {youtube['race_number'].nunique()}/36 races")
print(f"  News:    {news['race_number'].nunique()}/36 races")

print("\nMissing values (all three files should be 0):")
print(f"  Reddit:  {int(reddit.isnull().sum().sum())}")
print(f"  YouTube: {int(youtube.isnull().sum().sum())}")
print(f"  News:    {int(news.isnull().sum().sum())}")

print("\n=== Summary Statistics ===")
print(f"Reddit:  total mentions tracked: {int(reddit['mention_count'].fillna(0).sum()):,}")
print(f"Reddit:  total archived score: {int(reddit['total_score'].fillna(0).sum()):,} "
      f"(lower bound - PullPush captures score at crawl time; see notebook)")
# total_race_views repeats once per sponsor, so the raw column sum counts every
# race 5 times. De-duplicate on race_number before summing.
season_views = int(youtube.drop_duplicates('race_number')['total_race_views'].fillna(0).sum())
print(f"YouTube: total race views (de-duplicated): {season_views:,}")
print(f"YouTube: sponsor-relevant views: {int(youtube['sponsor_video_views'].fillna(0).sum()):,}")
print(f"News:    total mentions: {int(news['total_mentions'].fillna(0).sum())}, "
      f"primary: {int(news['primary_mentions'].fillna(0).sum())}")
