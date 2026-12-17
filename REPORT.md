# Analysis and inference report

The library has 15,000 valid loans. 61.7% of returned books come back late, 4% of loans end in a lost book, and fines total ₹3,96,645.

The queries were run in MongoDB Compass on Atlas with all four cleaned files (members, books, loans and rejected loans) imported into one collection, `Library`. The screenshots therefore include 3,950 documents that are not valid loans. Each section gives the value on screen and the value for valid loans only.

## 1. Size of the collection

```javascript
[ { $count: "count" } ]
```

![Document count of 18,950 in MongoDB Compass](screenshots/01-document-count.png)

**Analysis:** The collection holds 18,950 documents: 2,000 members, 1,500 books, 15,000 valid loans and 450 rejected loans.

**Inference:** The count reconciles with the cleaned files, so the import is complete. Loan questions need to be restricted to the 15,000 valid loans.

## 2. Late returns

```javascript
{
  status: "returned",
  $expr: { $gt: ["$return_date", "$due_date"] }
}
```

![7,453 late returns in MongoDB Compass](screenshots/02-late-returns.png)

**Analysis:** The query matches 7,453 documents, which includes late loans from the rejected set. Among valid loans, 7,246 of 11,740 returns were late (61.7%).

**Inference:** Late return is the normal case. A reminder before the due date, or a 21-day loan period, would be worth testing.

## 3. Most borrowed books

```javascript
[
  { $group: { _id: "$book_id", times_borrowed: { $sum: 1 } } },
  { $sort: { times_borrowed: -1, _id: 1 } },
  { $limit: 5 }
]
```

![Books grouped and sorted by times borrowed in MongoDB Compass](screenshots/03-most-borrowed-books.png)

**Analysis:** The first group is `null` with 2,000 documents: these are the members, which have no `book_id`. B0327 shows 22 because its own book document and rejected loans are counted too. On valid loans, the top five are:

| Book ID | Title | Times borrowed |
| --- | --- | ---: |
| B0327 | First Treaties | 21 |
| B1199 | Western Planets | 21 |
| B0299 | Early Kingdoms | 20 |
| B0524 | Silent Ideas | 20 |
| B0248 | Bright Ideas | 19 |

**Inference:** These titles are the first candidates for extra copies. Demand is spread thin, as even the top title accounts for only 0.14% of loans.

## 4. Total fines

```javascript
[
  { $group: { _id: null, total_fines_charged: { $sum: "$fine_inr" } } },
  { $project: { _id: 0, total_fines_charged: 1 } }
]
```

![Total fines of 399,350 in MongoDB Compass](screenshots/04-total-fines.png)

**Analysis:** The pipeline returns ₹3,99,350, which includes fines on rejected loans (some of them negative). Valid loans total ₹3,96,645.

**Inference:** Fines are a meaningful income line, so a longer loan period should be weighed against the fines it would remove. The ₹2,705 gap shows that invalid records change financial totals if they are not excluded.

## 5. Reconciliation

| Metric | All documents (screenshots) | Valid loans only | Difference |
| --- | ---: | ---: | ---: |
| Documents | 18,950 | 15,000 | 3,950 |
| Late returns | 7,453 | 7,246 | 207 |
| Times B0327 borrowed | 22 | 21 | 1 |
| Total fines (₹) | 3,99,350 | 3,96,645 | 2,705 |

To get the valid-loan values from the single collection, add this as the first pipeline stage, or merge its conditions into a Find filter:

```javascript
{ $match: { loan_id: { $exists: true }, reject_reason: { $exists: false } } }
```

## 6. Conclusions and limitations

- Returns behaviour is the main operational issue: 61.7% of returns are late and 604 loans (4.0%) are marked lost.
- Acquisition decisions can start from the most borrowed titles.
- Analysis should run on validated records only. Mixing entity types or keeping rejected rows changed every loan metric tested.
- The data is synthetic. Rates such as the late share follow from the generation rules (return after 2–35 days, chosen at random), so these results demonstrate the method and are not findings about a real library.
