# Strategic Business Recommendations

## 1. Expand Multi-Season Franchise Retention (Address the 67% 1-Season Cliff)
- **Finding:** 67.02% of TV Shows sit at 1 Season, while long-running 4+ season anchor shows represent under 10% of series.
- **Action:** Prioritize multi-season greenlights for high-completion international dramas and crime thrillers (`TV Dramas` + `Crime TV Shows`), and clearly label limited series in UX metadata so viewers are not deterred by perceived cancellations.

## 2. Scale TV Series Production in Movie-Heavy High-Growth Markets (India & Latin America)
- **Finding:** India is Netflix's #2 market overall (1,045 titles) but is 91.96% Movies, whereas South Korea (73.59% TV Shows) drives sustained multi-week engagement.
- **Action:** Rebalance regional commissioning budgets in India, Mexico, and Brazil toward serialized local-language dramas and docuseries to capture recurring daily engagement rather than single-watch movie spikes.

## 3. Strengthen the Kids & Family Retention Moat
- **Finding:** Only 10.32% (908 titles) target Kids (`TV-Y`, `TV-Y7`, `G`, `TV-G`), creating vulnerability against Disney+ and family-focused competitors.
- **Action:** Co-produce animated series and family adventure films (leveraging proven high-output animation partners) timed for Q2/Q3 school-break release windows.

## 4. Double Down on Cross-Border Co-Productions & Niche Genre White Space
- **Finding:** `Dramas + International Movies` (1,481 titles) and `Comedies + International Movies` (802) are heavily saturated, while `Anime Series` (176) and `Docuseries` (395) show strong format pull with lower competition.
- **Action:** Increase co-production partnerships (currently 16.47% of known-country titles) across European, Japanese, and Korean studios to deliver distinctive genre crossovers (Sci-Fi Thrillers, True-Crime Docuseries, Adult Animation).

## 5. Optimize Release Calendar & Metadata Governance
- **Finding:** July and December drive peak upload volume, and raw catalog records still exhibited 2,632 missing directors, 830 missing countries, 7 semantic duplicates, and 3 shifted rating/duration fields.
- **Action:**
  1. Counter-program high-potential Originals in under-crowded months (**February** and **May**) to maximize share-of-voice.
  2. Enforce upstream ingestion schema validation (regex checks on `rating` vs. `duration`, mandatory normalized title deduplication, and complete country/director metadata) before catalog ingestion.
