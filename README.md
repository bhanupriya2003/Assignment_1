<div align="center">

# 📚 Library Loans: MongoDB Basics and Data Preparation

**A synthetic library database, cleaned and validated in MongoDB, and analysed with queries and aggregation pipelines.**

![MongoDB](https://img.shields.io/badge/MongoDB-Atlas%20%2B%20Compass-47A248?logo=mongodb&logoColor=white)
![mongosh](https://img.shields.io/badge/mongosh-scripts-13AA52?logo=mongodb&logoColor=white)
![Python](https://img.shields.io/badge/Python-data%20generator-3776AB?logo=python&logoColor=white)
![Data](https://img.shields.io/badge/data-synthetic-orange)

| | |
| :-- | :-- |
| **Name** | Bhanu Priya |
| **Roll Number** | 065019 |
| **Assignment** | Assignment 1: MongoDB basics and data preparation |

[One-page summary](SUMMARY.md) · [Full analysis and inference report](REPORT.md) · [Run it yourself](#-how-to-run)

</div>

---

## 📖 Project description

A library lends books to members and needs to know how its loans behave: how many come back late, which titles are in demand and how much is collected in fines. To practise this end to end, I generated a **synthetic** library dataset with Python and deliberately planted errors in it (duplicates, spelling variants, mixed date formats, numbers stored as text, missing values and broken references).

The raw data was loaded into MongoDB, cleaned and validated with `mongosh` scripts, and then analysed with find queries and aggregation pipelines. Records that could not be repaired were not deleted silently. They were moved to a `loans_rejected` collection with a reason, so every number in the report can be traced.

| 🧑 Members | 📖 Books | 🔁 Valid loans | 🚫 Rejected loans |
| :---: | :---: | :---: | :---: |
| **2,000** | **1,500** | **15,000** | **450** |

## 💡 Inference in brief

1. **Late returns are the norm:** 61.7% of returned books come back late, so returns behaviour is the main issue. A due-date reminder or a 21-day loan period is worth testing.
2. **Demand is spread thin:** the most borrowed title has only 21 loans (about 0.14% of all loans). Add extra copies of the top titles, but expect small gains per title.
3. **Fines are real income:** ₹3,96,645 was collected, and every member type pays about the same (₹26 to ₹27 per loan), so lateness is library-wide.
4. **4.0% of loans end in a lost book** (604 loans), which should be tracked as its own cost.
5. **Clean before you count:** rejected records shifted the fine total by ₹2,705, so reports must use valid loans only.

Full analysis, queries and screenshots are further down and in [REPORT.md](REPORT.md).

## 🔄 Workflow

```mermaid
flowchart LR
    A[generate_data.py<br/>raw data with errors] --> B[01_create_insert.js<br/>load into library_a1]
    B --> C[02_clean_validate.js<br/>clean, quarantine, index]
    C --> D[03_queries.js<br/>queries and pipelines]
    C --> E[(loans_rejected<br/>450 invalid loans)]
    D --> F[REPORT.md<br/>analysis and inference]
```

## 🧹 Data cleaning at a glance

Raw data held **19,350 documents** (2,000 members, 1,500 books and 15,000 loans, plus the planted errors). After cleaning, every validation check returns 0.

| Problem | Records | Treatment |
| --- | ---: | --- |
| Duplicate IDs | 400 | Deleted (first kept), unique indexes added |
| Category and spelling variants | 870 | Standardised to allowed values |
| Mixed date formats | 700 | Converted to BSON Date |
| Numbers stored as text | 500 | Converted to numbers |
| Missing emails | 120 | Set to `null`, record kept |
| Impossible publication years | 40 | Set to `null` |
| Broken references, impossible dates, negative fines | 450 | Moved to `loans_rejected` |

## 📊 Key results (valid loans only)

| Metric | Result |
| --- | --- |
| Loan status | 11,740 returned · 2,656 active · 604 lost (4.0%) |
| Late returns | **7,246 of 11,740 returns (61.7%)** |
| Total fines | **₹3,96,645** (every fine comes from a late return, average ₹55) |
| Most borrowed titles | First Treaties and Western Planets, 21 loans each |
| Loans per genre | Science 3,087 · Business 3,013 · Technology 2,990 · History 2,963 · Fiction 2,947 |

## 🔎 Analysis and inference

Full working, queries and Compass screenshots are in [REPORT.md](REPORT.md).

### Query screenshots (MongoDB Compass)

| Collection size | Late returns |
| :---: | :---: |
| ![Document count](screenshots/01-document-count.png) | ![Late returns](screenshots/02-late-returns.png) |
| **Most borrowed books** | **Total fines** |
| ![Most borrowed books](screenshots/03-most-borrowed-books.png) | ![Total fines](screenshots/04-total-fines.png) |

### What the data shows, and what it means

| # | Analysis | Inference |
| :-: | --- | --- |
| 1 | **Late returns are the norm.** 61.7% of returned books come back after the due date. | Returns behaviour is the main operational issue. A reminder before the due date, or a 21-day loan period, is worth testing. |
| 2 | **Demand is spread thin.** The top title has only 21 loans, which is about 0.14% of all loans, and the five genres are within 5% of each other. | There is no single blockbuster title or genre. Extra copies of the top-borrowed titles are the first candidates, but the gain per title is small. |
| 3 | **Fines are a real income line.** ₹3,96,645 is collected across 7,246 late returns. Student, Faculty and Public members pay almost the same average fine per loan (about ₹26 to ₹27). | Lateness is a library-wide habit, not a problem of one member group. A longer loan period should be weighed against the fine income it would remove. |
| 4 | **Lost books are 4.0% of loans** (604 loans). | Replacement cost is small next to fines but should be tracked as a separate line. |
| 5 | **Invalid records change the answers.** Including rejected loans moved the fine total by ₹2,705 and the late count by 207. | Always filter to valid loans before reporting. The cleaning step matters more than the query. |

> **Limitation.** The data is synthetic. Rates such as the late share follow from the generation rules (return after 2 to 35 days, chosen at random), so the results demonstrate the method and are not findings about a real library.

## 🗂️ Repository structure

| Path | Contents |
| --- | --- |
| `generate_data.py` | Creates the raw data with deliberate errors (seed 42) |
| `01_create_insert.js` | Creates `library_a1` and inserts the raw data |
| `02_clean_validate.js` | Cleaning log, quarantine of invalid loans, validation checks, unique indexes |
| `03_queries.js` | Nine queries: counts, filters, projection, sorting, date range, `$lookup` |
| `data/*_raw.json` | Raw data |
| `data/clean/*.json` | Cleaned collections and rejected loans |
| `screenshots/` | Queries run in MongoDB Compass |
| `REPORT.md` / `SUMMARY.md` | Full analysis report and one-page summary |
| `F1_Performance_Analytics/` | Separate group project, not part of this assignment |

## 🧩 Data model

| Collection | Key | Fields | Links |
| --- | --- | --- | --- |
| `members` | `member_id` | name, email (nullable), membership_type, join_date, embedded `address {city, pincode}` | One member has many loans |
| `books` | `book_id` | title, genre, authors (array), published_year (nullable), price_inr, embedded `location {floor, shelf}` | One book has many loans |
| `loans` | `loan_id` | member_id, book_id, issue_date, due_date, return_date (null if active or lost), status, fine_inr | References `members.member_id` and `books.book_id` |

Loans **reference** members and books by ID because both have many loans. Addresses, authors and shelf locations are **embedded** because they are small and always read with their parent document.

Allowed values: `membership_type` is Student, Faculty or Public. `genre` is Fiction, Science, History, Technology or Business. `status` is returned, active or lost. Dates are BSON Dates (UTC), money is in INR.

## ▶️ How to run

With MongoDB and `mongosh` installed, from this folder:

```bash
mongosh --file 01_create_insert.js
mongosh --file 02_clean_validate.js
mongosh --file 03_queries.js
```

For Atlas, add your connection string straight after `mongosh`. Do not commit it.

To regenerate the raw data: `python3 generate_data.py`

## 🛠️ MongoDB skills shown

Insertion, filters, projections, sorting, limits, counts, embedded-field queries, date ranges, `$group`, `$expr`, `$lookup`, unique indexes and data validation.

## ℹ️ Note on the data

All data is synthetic. No real people or records are used.

---

<div align="center">
<sub>Prepared by <b>Bhanu Priya</b> · Roll No. <b>065019</b></sub>
</div>
