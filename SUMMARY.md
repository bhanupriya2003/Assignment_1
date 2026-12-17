# Assignment 1: one-page summary

I built a synthetic library database in MongoDB, cleaned it from 19,350 raw documents to 15,000 valid loans with 2,000 members and 1,500 books, and analysed borrowing behaviour with queries and aggregation pipelines.

**Data model.** Three collections: `members`, `books` and `loans`. Loans reference members and books by ID, because both have many loans. Addresses, authors and shelf locations are embedded, because they are small and read with their parent document.

**Cleaning**

| Problem | Records | Treatment |
| --- | ---: | --- |
| Duplicate IDs | 400 | Deleted |
| Category and spelling variants | 870 | Standardised |
| Mixed date formats | 700 | Converted to BSON Date |
| Numbers stored as text | 500 | Converted to numbers |
| Missing emails | 120 | Set to null |
| Impossible publication years | 40 | Set to null |
| Broken references, impossible dates, negative fines | 450 | Moved to `loans_rejected` |

**MongoDB skills shown.** Insertion, filters, projections, sorting, limits, counts, embedded-field queries, date ranges, `$group`, `$expr` and `$lookup`.

**Key results (valid loans)**

| Question | Answer |
| --- | --- |
| Loan status | 11,740 returned, 2,656 active, 604 lost |
| Late returns | 7,246 (61.7% of returns) |
| Total fines | ₹3,96,645 |
| Most borrowed titles | First Treaties and Western Planets, 21 loans each |

**Recommendations.** Test due-date reminders or a 21-day loan period, add copies of the most borrowed titles, and keep rejected records out of reporting.

**Limitation.** The data is synthetic, so the results demonstrate the method and do not describe a real library.
