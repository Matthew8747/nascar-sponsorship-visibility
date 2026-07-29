# NASCAR Sponsorship Visibility Analysis

A data project that ranks NASCAR Cup Series sponsors by the visibility they deliver, adjusts for
cost to find the best value, and turns the result into a recommendation. Built end to end: data
collection, a custom scoring model, validation, sensitivity analysis, a written report, and an
executive presentation.

> **The question:** Which sponsors deliver the best visibility per dollar invested, and which
> should the team prioritize?

## Headline result

Across **5 primary sponsors and 36 races** of the 2024 season (180 sponsor-race records):

| Rank | Sponsor | Total visibility | Cost (est.) | Efficiency (pts/$M) |
|------|---------|-----------------:|------------:|--------------------:|
| 1 | FedEx | 1,211 | $18.5M | 65.4 |
| 2 | NAPA | 1,045 | $21.5M | 48.6 |
| 3 | Ally | 915 | $16.0M | 57.2 |
| 4 | McDonald's | 902 | $14.0M | 64.5 |
| 5 | Busch Light | 884 | $11.5M | **76.9** |

**FedEx** wins on raw exposure. **Busch Light** wins on value once cost is factored in. Recommendation:
FedEx as the best all-round deal (top three on both exposure and value), Busch Light as the value play.

![Visibility vs cost](code/outputs/project4/efficiency_scatter.png)

## How it works

A composite **0 to 100 visibility score** per sponsor-race, combining four categories:

| Category | Weight | Variables |
|----------|--------|-----------|
| Race performance | 40% | Finish position (28%), laps led (12%) |
| Media coverage | 30% | Weighted news mentions (30%) |
| Social engagement | 20% | Reddit mentions (10%), YouTube views (10%) |
| Special events | 10% | Wins (6%), playoff races (4%) |

- Variables are min-max normalized to 0 to 100. Finish position is inverted (1st = 100); YouTube
  views are log-transformed to tame outliers; win/playoff flags map to 0 or 100.
- Season total = sum of weekly scores. Efficiency = season total / estimated cost.
- Weights are set by transparent expert judgment (not regression), because the per-race
  correlations were weak. The choice is then stress tested.

**Validation and robustness:** directional checks at the season level (better finish, more wins,
more laps led all track higher visibility, r = 0.53 to 0.94); the ranking held its exact order
under four different weightings; efficiency moved at most one position across a low-to-high cost
range.

![Sensitivity](code/outputs/project4/sensitivity_analysis.png)

## Repository structure

```
code/
  EDA.ipynb                       # variable selection and scoring design
  visibility_scoring_model.ipynb  # scoring implementation and validation
  cost_estimates.ipynb            # cost, efficiency, sensitivity analysis
  reccomendations_1.ipynb         # sponsor selection, briefs, scenarios
  summary.ipynb                   # final report builder
  presentation.ipynb              # 10-slide deck builder (python-pptx)
  collect_reddit*.py              # Reddit collectors (RSS + PullPush)
  collect_news_gnews.py           # News collector (Google News RSS)
  rebuild_youtube.py              # YouTube collection with date/tag fixes
  data/processed/                 # cleaned, analysis-ready CSVs
  outputs/project4/               # scores, rankings, charts, methodology docs
  outputs/project5/               # recommendations, report, deck, revision guide
docs/                             # data dictionary, quality report, summaries
```

## Key deliverables

- **Final report:** `code/outputs/project5/NASCAR_Sponsorship_Analysis_Final_Report.docx`
- **Presentation:** `code/outputs/project5/NASCAR_Sponsorship_Presentation.pptx`
- **Methodology:** `code/outputs/project5/methodology.md`
- **Rankings data:** `code/outputs/project4/rankings.csv`, `efficiency_rankings.csv`

## Running it

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Then run the notebooks in `code/` top to bottom. The analysis notebooks (EDA → scoring → cost →
recommendations → summary → presentation) read from `code/data/processed/` and write to
`code/outputs/`. To re-run data collection you need a YouTube Data API key: copy
`config.example.py` to `config.py` and add your key (`config.py` is gitignored).

## Data sources

- **Race results:** Kaggle NASCAR dataset (2024 season). The full raw dump is gitignored for size;
  the cleaned `code/data/processed/` files are included.
- **Reddit:** PullPush archive API (`api.pullpush.io`). The official API and RSS fallback were
  tried first; the audit trail is documented in the collector scripts.
- **YouTube:** YouTube Data API v3, filtered to a per-race publish window to exclude off-year videos.
- **News:** Google News RSS, a scripted version of the brief's manual search protocol with
  source-tier weighting.

## Limitations

Sponsorship costs are **estimates** from industry reporting, not confidential contract values.
Visibility is measured through proxies (mentions, views, positions). Analysis covers a single
season. See the report's methodology section for the full discussion.

---

*Completed as the capstone of a data analytics externship. The scenario ("NY Racing") is the
externship framing; all data, code, and analysis are original work.*
