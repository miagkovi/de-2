# Amazon Reviews ELT Pipeline (Python + DuckDB)

## Overview

This project implements a simple yet production-style **ELT pipeline** using:

* **Python**
* **DuckDB**
* **KaggleHub**

It processes Amazon review datasets (JSON Lines format) and organizes data into a layered architecture:

```
raw → stage → final
```

The pipeline:

1. Downloads dataset from Kaggle
2. Loads raw JSON data in batches
3. Transforms and cleans data
4. Builds a final analytics-ready table
5. Runs data quality checks
6. Includes validation and unit tests

---

## Dataset

Kaggle dataset:

```
ngugimacharia/amazon
```

Files used:

* `Books_5.json`
* `CDs_and_Vinyl_5.json`
* `Movies_and_TV_5.json`

Each file contains **JSON Lines (JSONL)**:

* One JSON object per line
* Each object represents a single review

### Example record

```json
{
  "reviewerID": "A10000012B7CGYKOMPQ4L",
  "asin": "000100039X",
  "reviewerName": "Adam",
  "helpful": [0, 0],
  "reviewText": "Spiritually and mentally inspiring!...",
  "overall": 5,
  "summary": "Wonderful!",
  "unixReviewTime": 1355616000,
  "reviewTime": "12 16, 2012"
}
```

---

## Architecture

### 1. Raw Layer (`raw` schema)

Stores **original JSON data unchanged**.

Tables:

* `raw.books_reviews_raw`
* `raw.cds_vinyl_reviews_raw`
* `raw.movies_tv_reviews_raw`

Structure:

| column      | description         |
| ----------- | ------------------- |
| raw_id      | surrogate key       |
| source_file | filename            |
| ingested_at | ingestion timestamp |
| payload     | full JSON object    |

---

### 2. Stage Layer (`stage` schema)

Cleans and normalizes data:

* Extracts JSON fields
* Casts types
* Trims strings
* Converts timestamps
* Adds derived fields

Tables:

* `stage.stg_books_reviews`
* `stage.stg_cds_vinyl_reviews`
* `stage.stg_movies_tv_reviews`

Key transformations:

| source field   | stage column   |
| -------------- | -------------- |
| reviewerID     | reviewer_id    |
| asin           | asin           |
| reviewerName   | reviewer_name  |
| helpful[0]     | helpful_yes    |
| helpful[1]     | helpful_total  |
| overall        | rating         |
| unixReviewTime | review_ts      |
| summary        | review_summary |

Also adds:

* `review_id` (deterministic hash)
* `category` (Books / CDs / Movies)

---

### 3. Final Layer (`final` schema)

Single denormalized table:

```
final.fact_amazon_reviews
```

Includes:

* cleaned fields
* derived metrics:

  * `helpful_ratio`
  * `review_year`

Designed for:

* analytics
* dashboards
* BI tools

---

## Project Structure

```
amazon_elt/
├── src/amazon_elt/
│   ├── cli.py
│   ├── config.py
│   ├── db.py
│   ├── downloader.py
│   ├── loaders.py
│   ├── transforms.py
│   ├── dq.py
│   ├── pipeline.py
│   └── utils.py
│
├── tests/
│   ├── test_config.py
│   ├── test_utils.py
│   ├── test_transforms.py
│   └── test_dq.py
│
├── pyproject.toml
└── README.md
```

---

## Installation

```bash
git clone <repo>
cd amazon_elt

pip install -e .
```

---

## Running the Pipeline

### Default run

```bash
python -m amazon_elt.cli
```

### With parameters

```bash
python -m amazon_elt.cli \
  --dataset-handle ngugimacharia/amazon \
  --database-path amazon.duckdb \
  --batch-size 100
```

---

## Batch Loading

Raw ingestion uses **batch size = 100**:

```python
for batch in chunked(records, 100):
    con.executemany(...)
```

Benefits:

* avoids memory spikes
* improves insert performance
* easier to debug

---

## Data Quality Checks

After loading `final` table, pipeline validates:

* `review_id` is not NULL
* `rating` is between 1 and 5
* no duplicate `review_id`
* valid joins (no missing product references)

Failures raise:

```
DataQualityError
```

---

## Argument Validation

Implemented with **Pydantic**:

Validates:

* dataset format (`owner/dataset`)
* batch size > 0
* `.duckdb` file extension

Example failure:

```
dataset_handle must look like 'owner/dataset'
```

---

## Unit Tests

Run:

```bash
pytest -q
```

Covers:

* config validation
* JSON parsing
* chunking logic
* transformations
* data quality rules

---

## Key Design Decisions

### 1. ELT (not ETL)

* Load raw data **as-is**
* Transform inside DuckDB

### 2. JSON-first raw layer

* Keeps full traceability
* Enables reprocessing

### 3. Deterministic `review_id`

Since dataset lacks a primary key:

```
md5(reviewerID + asin + unixReviewTime + summary)
```

### 4. Category as dimension

Derived from filename:

* Books
* CDs_and_Vinyl
* Movies_and_TV

---

## Example Query

```sql
SELECT
    category,
    review_year,
    AVG(rating) AS avg_rating,
    COUNT(*) AS reviews
FROM final.fact_amazon_reviews
GROUP BY category, review_year
ORDER BY review_year;
```
