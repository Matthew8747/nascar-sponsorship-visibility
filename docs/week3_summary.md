# Week 3 / Step 2 - Media Exposure Dataset: revision summary

One-page revision sheet for the Step 2 deliverable (Reddit + YouTube + News exposure
data). Covers what was built, every deviation from the brief and why, what the numbers
actually are, and what is weak enough that you should say it out loud rather than be
caught by it.

---

## 1. What the deliverable is

Three CSVs, one row per sponsor x race, that quantify how much media visibility each
target sponsor got across the 2024 NASCAR Cup Series season. They merge with the Step 1
race-performance data to build the visibility scoring model.

| File | Source | What one row means |
| --- | --- | --- |
| `reddit_mentions.csv` | PullPush Reddit archive | posts in r/NASCAR mentioning that sponsor, in that race's period |
| `youtube_engagement.csv` | YouTube Data API v3 | views on that race's videos, and the share of them whose metadata references that sponsor's car |
| `news_mentions.csv` | Google News RSS | news articles about that sponsor/driver in the week after that race |

All three live in `code/data/processed/`. Regenerate with
`python assemble_deliverables.py` from inside `code/`.

**Five target sponsors and their cars:**

| Sponsor | Driver | Car |
| --- | --- | --- |
| FedEx | Denny Hamlin | #11 |
| NAPA | Chase Elliott | #9 |
| McDonald's | Bubba Wallace | #23 |
| Ally | Alex Bowman | #48 |
| Busch Light | Ross Chastain | #1 |

**Season window:** 2024-02-18 (Daytona 500) to 2024-11-10 (Championship), 36 races.

---

## 2. The three deviations from the brief (know these cold)

The brief prescribed PRAW, a title-only YouTube tagger, and 180 manual Google searches.
All three were changed. Each deviation is documented in the header of the script that
implements it and in the first markdown cell of the matching notebook - if you are asked
"how did you get these numbers?", that is the answer trail.

### 2a. Reddit: PRAW -> RSS -> PullPush

| Attempt | What happened | Verdict |
| --- | --- | --- |
| 1. PRAW / official API | 403/429 on unauthenticated historical search (Reddit's 2023-2025 API changes) | dead end |
| 2. `r/NASCAR/search.rss` | reachable, but Atom exposes **no score / upvote / comment data** and caps ~25 results/query. Needed `t=all` not `t=year` (running in 2026, a "year" window excludes all of 2024). Yielded 43 in-window mentions over 22/36 races, every engagement column `NaN` | insufficient - the deliverable requires four engagement columns |
| 3. **PullPush** (`api.pullpush.io`) | Pushshift successor. Takes exact `after`/`before` epochs, returns `score` and `num_comments`. **96 validated mentions, 30/36 races, an engagement value on every row** | shipped |

Evidence for attempts 1-2 is kept in the repo: `collect_reddit.py` and
`data/raw/reddit_mentions_2024_raw_rss_attempt2.csv`.

**Precision control:** PullPush matches substrings, so a query for `Ally` also returns
"fin**ally**", "re**ally**", "actu**ally**". Every hit is re-validated against a
word-boundary regex over title + selftext. **103 false positives were rejected** and
that count is reported, not silently dropped.

### 2b. YouTube: two data-quality bugs found and fixed after collection

**Bug 1 - off-year videos counted as 2024 exposure.** YouTube's ranking ignores the year
in the query. The raw pull contained a **2019** Daytona 500 reel (12.3M views), plus
videos from 2009, 2013, 2020-2023, and **83 from 2025-2026** - published *after* the
season being measured. 178 of 354 videos were off-window; the 2019 reel alone inflated
Daytona's total by ~50%.
*Fix:* keep only videos published in **[race date - 1 day, race date + 30 days]**. A
*per-race* window, not just "year 2024" - a February video cannot cover a November race.
176 of 354 kept, still 36/36 races. **Season view total fell from 90.1M to 18.1M** -
i.e. 80% of the "2024 exposure" in the first pass was not 2024 exposure.

**Bug 2 - the tagger was far too narrow.** The brief matched driver surnames against the
**title only**. Highlight titles are generic ("2024 Daytona 500 Highlights | NASCAR on
FOX"), so only 17 of 354 videos got tagged and 164 of 180 rows were literal zeros.
*Fix:* match **title AND description** on three signals - brand, driver, car number.
The car number is the strongest signal because NASCAR channels write "#11 Denny Hamlin"
in descriptions even when the title is generic. Car **#1 is deliberately excluded** for
Busch Light: it collides with "#1 moment" / "top 1".
Result: **62 videos tagged, 55 of 180 rows non-zero** (was 17 and 16).

### 2c. News: manual searching -> scripted Google News RSS

The brief's protocol is kept **exactly** - same query template, same race-week + 7 days
window, same first-10-results rule, same Primary/Secondary/Passing classes, same
Tier 1-4 weights (1.0 / 0.8 / 0.6 / 0.4, unknown publishers default to Tier 3). Only the
execution changed: `collect_news_gnews.py` drives Google News' public RSS endpoint.

Why: the success criteria demand a "methodology reproducible by another analyst" - a
hand-typed search cannot be re-run or audited, and 180 manual searches spread over days
drift in ordering and judgement. The RSS endpoint returns the same result set with no
personalisation, which is what the brief's "use an incognito window" instruction was
for. The manual scaffolding stays in the repo as evidence:
`data/raw/news_search_guide.csv` (all 180 queries) and
`data/raw/news_mentions_tracking.csv` (the logging template).

**Two queries per sponsor x race**, brand and driver, pooled and de-duplicated on
(sponsor, URL). A brand-only first pass returned only 80 countable mentions over 27/36
races, because sports desks write "Hamlin wins at Richmond", not "FedEx's Hamlin wins at
Richmond" - so most Secondary-class coverage never surfaced. Adding the driver query
took it to 1,794 articles logged.

**Brand-name collisions - found by spot-checking, then fixed.** A manual read of the
classified output showed that **29 of 37 "Primary" mentions were not sponsor-on-car
exposure at all**:

* **"Ally 400"** (11 of 37) - Ally title-sponsors the Nashville race, so every preview,
  betting line and paint-scheme story about that race matched the brand regex. That is
  race branding, not exposure for Bowman's #48.
* **"Busch Light Pole (Award)"** (18 of 37) - Busch Light sponsors the series-wide
  qualifying award, so every pole story matched regardless of who won it ("Ryan Blaney
  charges to Busch Light Pole at Bristol"). Not exposure for Chastain's #1.

Both phrases are now scrubbed from the headline before the brand regex runs; headlines
that still name the driver fall through to Secondary, the rest become Passing. Original
headline text is never modified, so every decision stays reviewable. Primary dropped
from 37 to **8** - which is the honest number: sports desks almost never put a sponsor
brand in a headline.

Final: **213 countable mentions over 31/36 races** (1,794 logged; 1,581 Passing,
205 Secondary, 8 Primary).

---

## 2d. The numbers, as submitted

| | Reddit | YouTube | News |
| --- | --- | --- | --- |
| Rows | 63 | 180 | 83 |
| Race coverage | 30/36 | 36/36 | 31/36 |
| Missing values | 0 | 0 | 0 |
| Headline totals | 96 mentions, 1,146 archived score | 18,055,482 race views; 8,378,399 sponsor-relevant | 213 mentions (8 Primary, 205 Secondary) |

Races covered per sponsor:

| Sponsor | Reddit | YouTube | News |
| --- | --- | --- | --- |
| FedEx | 6 | 36 | 26 |
| NAPA | 15 | 36 | 17 |
| McDonald's | 13 | 36 | 17 |
| Ally | 17 | 36 | 11 |
| Busch Light | 12 | 36 | 12 |

Two things to be ready to explain:

* **YouTube is 180 rows because the grid is complete by construction** - every race has
  videos, so all 36 x 5 combinations exist and a sponsor with no tagged video that race
  is a genuine zero. Reddit and News only carry rows where a mention was actually found;
  absence of a row means zero found, not missing data. If a reviewer wants all three
  padded to 180 rows, reindex on the full sponsor x race grid and fill with 0.
* **FedEx is thin on Reddit** (6 races, 7 mentions) despite being strong on News (26
  races). Not a bug: r/NASCAR posts about the #11 mostly say "Hamlin", and a mention
  only counts when the *brand* passes word-boundary validation. It is the same rule for
  all five sponsors, but it means Reddit under-counts sponsors whose driver is more
  famous than the livery.

---

## 3. Limitations to state before you are asked

These are the three things a sharp reviewer will find. Say them first.

1. **Reddit engagement is a floor, not a total.** PullPush archives a post's score at
   crawl time, usually minutes after posting - so **85 of 96 posts carry `score = 1`**
   and 75 carry `num_comments = 0`. Only ~15 posts the crawler revisited show real
   engagement (max 393 score / 201 comments, the FedEx-Joe Gibbs Racing sponsorship-exit
   story). Live refresh via `reddit.com/api/info.json` returns **403** for both browser
   and custom user-agents, so there is no unauthenticated repair path.
   **Therefore: `mention_count` is the primary Reddit signal.** The engagement columns
   are real values, useful for spotting viral outliers, but weighting them heavily in
   the visibility score would mostly re-measure post volume.

2. **YouTube exposure is a metadata proxy, not screen time.** `sponsor_video_views` =
   views on videos whose *title or description* references that sponsor's car. It does
   not measure seconds of car-on-screen. That needs computer vision on video frames -
   out of scope. Say "metadata-referenced exposure", never "screen time".

3. **News "Secondary" is a headline inference.** Google News RSS gives headline,
   publisher, date and link - **not body text**, and fetching 1,000+ articles would hit
   paywalls and bot-blocking. So the operational rule is: Primary = sponsor brand in
   headline; Secondary = sponsor's driver in headline, brand absent; Passing = neither
   (logged raw, excluded from the summary per the brief). Secondary is therefore
   inferred, not verified. It is applied identically to all five sponsors, so
   cross-sponsor comparison stays fair - but do not imply the article bodies were read.
   Note also that **Primary is only 8 mentions season-wide**: brands almost never make
   the headline. `weighted_mentions` (tier-weighted Primary + Secondary) is the usable
   news signal; `primary_mentions` alone is too sparse to rank sponsors on.

Two smaller ones worth having ready:

* **Reddit race attribution is by post date**, not post content - a mention is credited
  to the most recent race on or before its date, so a post previewing an upcoming race
  is credited to the previous one.
* **Race name collisions**: 2024 has two "Cook Out 400" events (Martinsville and
  Richmond). All aggregation groups on `race_number`, never `race_name`; the YouTube
  race list appends the track to disambiguate.

---

## 4. Column reference

**`reddit_mentions.csv`** - `sponsor, race_name, race_number, mention_count,
total_score, avg_score, total_comments, engagement_per_mention`
where `engagement_per_mention = (total_score + total_comments) / mention_count`.

**`youtube_engagement.csv`** - `sponsor, race_name, race_number, total_race_views,
sponsor_video_count, sponsor_video_views, sponsor_video_likes, view_share`
where `view_share = sponsor_video_views / total_race_views * 100`.

**`news_mentions.csv`** - `sponsor, race_name, race_number, total_mentions,
primary_mentions, weighted_mentions`
where `weighted_mentions = sum of source tier weights` over Primary + Secondary only.

---

## 5. Where everything lives

| Path | What |
| --- | --- |
| `code/collect_reddit_pullpush.py` | Reddit collector (attempt 3, shipped) |
| `code/collect_reddit.py` | Reddit RSS collector (attempt 2, kept as audit trail) |
| `code/reddit_data_collection.ipynb` | Reddit aggregation + full methodology note |
| `code/youtube_data_collection.ipynb` | YouTube collection, date filter, tagging, aggregation |
| `code/rebuild_youtube.py` | Re-derives YouTube outputs without spending search quota |
| `code/collect_news_gnews.py` | News collector (Google News RSS, 2 queries per sponsor x race) |
| `code/news_data_collection.ipynb` | News QC, tier weighting, aggregation |
| `code/assemble_deliverables.py` | Conforms all three to the exact submission schema + validation report |
| `code/data/raw/` | every raw pull, including the rows the filters excluded |
| `code/data/processed/*_metadata.json` | machine-readable methodology + limitations per source |

**Quota note:** re-running `youtube_data_collection.ipynb` reuses the saved raw file by
default (`FORCE_RECOLLECT = False`) so it does not silently re-spend 3,600 search units.
