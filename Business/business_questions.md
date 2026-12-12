# Key Business Questions

This project investigates **20 core analytical questions** grounded directly in the Netflix catalog schema (`show_id`, `type`, `title`, `director`, `cast`, `country`, `date_added`, `release_year`, `rating`, `duration`, `listed_in`, `description`).

---

## Theme A: Catalog Composition, Format & Talent
1. **Q1:** What is the total number of Movies and TV Shows in the cleaned Netflix catalog?
2. **Q2:** Which content type dominates Netflix, and how has the Movie vs. TV Show share evolved across addition years?
3. **Q3:** Which directors have contributed the most titles to Netflix?
4. **Q4:** Which actors/cast members appear most frequently in the dataset?

## Theme B: Geographic Footprint & Production Structure
5. **Q5:** Which countries contribute the most content to Netflix?
6. **Q6:** How concentrated is the catalog among the top 3 primary producing countries?
7. **Q7:** How does the Movie-to-TV Show preference vary across leading markets (e.g., United States, India, United Kingdom, Japan, South Korea)?
8. **Q8:** What proportion of titles are single-country productions versus international multi-country co-productions?

## Theme C: Genre & Content Positioning
9. **Q9:** What are the most common genres (`listed_in`) on Netflix overall?
10. **Q10:** How does the distribution of genres differ between Movies and TV Shows?
11. **Q11:** How frequently are titles assigned multiple genres (`genre_count`), and which genre pairs co-occur most often?

## Theme D: Audience & Maturity Rating Profile
12. **Q12:** What are the most common content maturity ratings (`rating`) on Netflix?
13. **Q13:** How do maturity ratings group into broad audience segments (Kids, Teens & Family, Adults & Mature), and do Movies and TV Shows target different segments?

## Theme E: Duration & Series Depth
14. **Q14:** What is the average (and median/IQR) duration of Movies on Netflix, and how do runtimes distribute across Short, Standard, and Long buckets?
15. **Q15:** How have average and median Movie runtimes changed across release decades?
16. **Q16:** How are TV Shows distributed by the number of seasons (`1 Season`, `2 Seasons`, `3 Seasons`, `4+ Seasons`)?

## Theme F: Temporal Trends, Seasonality & Availability Lag
17. **Q17:** How has Netflix content production (`release_year`) changed over the years, and which release year has the highest number of titles?
18. **Q18:** In which years was the most content added (`date_added`) to Netflix, and when did annual growth peak or slow down?
19. **Q19:** Which months and quarters experience the highest volume of content additions on Netflix?
20. **Q20:** What is the relationship between `release_year` and content availability on Netflix (`date_added`), and what share of titles are fresh releases (added within 0–1 year of release) vs. licensed back-catalog?
