# MongoDB basics and data preparation: library loans

A synthetic library dataset (15,000 valid loans, 2,000 members, 1,500 books) generated with Python, cleaned and validated in MongoDB, and analysed with queries and aggregation pipelines.

- [One-page summary](SUMMARY.md)
- [Analysis and inference report, with Compass screenshots](REPORT.md)

## Files

| Path | Contents |
| --- | --- |
| `generate_data.py` | Creates the raw data with deliberate errors (seed 42) |
| `01_create_insert.js` | Creates `library_a1` and inserts the raw data |
| `02_clean_validate.js` | Cleaning log, quarantine of invalid loans, validation checks, unique indexes |
| `03_queries.js` | Nine queries: counts, filters, projection, sorting, date range, `$lookup` |
| `data/*_raw.json` | Raw data |
| `data/clean/*.json` | Cleaned collections and rejected loans |
| `screenshots/` | Queries run in MongoDB Compass |

## Run

With MongoDB and `mongosh` installed, from this folder:

```bash
mongosh --file 01_create_insert.js
mongosh --file 02_clean_validate.js
mongosh --file 03_queries.js
```

For Atlas, add your connection string straight after `mongosh`. Do not commit it.

## Data model

| Collection | Key | Fields | Links |
| --- | --- | --- | --- |
| `members` | `member_id` | name, email (nullable), membership_type, join_date, embedded `address {city, pincode}` | One member has many loans |
| `books` | `book_id` | title, genre, authors (array), published_year (nullable), price_inr, embedded `location {floor, shelf}` | One book has many loans |
| `loans` | `loan_id` | member_id, book_id, issue_date, due_date, return_date (null if active or lost), status, fine_inr | References `members.member_id` and `books.book_id` |

Allowed values: `membership_type` is Student, Faculty or Public. `genre` is Fiction, Science, History, Technology or Business. `status` is returned, active or lost. Dates are BSON Dates (UTC), money is in INR.

## Note on the data

All data is synthetic. No real people or records are used.
