# Section 2: Methodology

## 2.1 Data Sources

The analysis draws on four data categories for the 2024 NASCAR Cup Series season.

### Race Performance

| Source | Data | Collection |
|--------|------|-----------|
| Kaggle NASCAR dataset | Race results | Direct download |
| Racing Reference | Validation | Cross-check |

Fields: race name, date, driver, team, finish position, laps led. The dataset was checked against
Racing Reference, had no missing races for the tracked sponsors, and sponsor identity was assigned
from each car's primary livery.

### Social Media

| Source | Data | Tool |
|--------|------|------|
| Reddit r/NASCAR | Post mentions | PRAW API |
| YouTube | Video views and likes | YouTube Data API |

### News Coverage

News mentions were counted and weighted by source quality: tier 1 outlets such as ESPN and
NASCAR.com count for more than regional blogs. This gives the `news_weighted_mentions` variable.

### Cost Estimates

| Source | Data | Reliability |
|--------|------|-------------|
| Forbes NASCAR coverage | Sponsorship valuations | Medium-high |
| Sports Business Journal | Deal reporting | High |
| Team and sponsor releases | Partnership context | Medium |

Exact costs are confidential, so every cost figure is an estimate with a stated confidence level.

## 2.2 Sponsor Selection

Five primary sponsors were analyzed, chosen for full-season primary status, clear livery for
attribution, and a mix of team tiers.

| Sponsor | Team | Driver | Team tier |
|---------|------|--------|-----------|
| FedEx | Joe Gibbs Racing | Denny Hamlin | Top |
| NAPA | Hendrick Motorsports | Chase Elliott | Top |
| Ally | Hendrick Motorsports | Alex Bowman | Top |
| McDonald's | 23XI Racing | Bubba Wallace | Mid to top |
| Busch Light | Trackhouse Racing | Ross Chastain | Mid |
