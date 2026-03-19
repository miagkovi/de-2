from __future__ import annotations

import duckdb


def truncate_stage_and_final(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("DELETE FROM stage.stg_books_reviews;")
    con.execute("DELETE FROM stage.stg_cds_vinyl_reviews;")
    con.execute("DELETE FROM stage.stg_movies_tv_reviews;")
    con.execute("DELETE FROM final.fact_amazon_reviews;")


def load_stage_books(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("""
        INSERT INTO stage.stg_books_reviews (
            review_id,
            reviewer_id,
            asin,
            reviewer_name,
            helpful_yes,
            helpful_total,
            review_text,
            rating,
            review_summary,
            unix_review_time,
            review_date_text,
            review_ts,
            category,
            raw_id,
            source_file,
            ingested_at
        )
        SELECT
            md5(
                COALESCE(payload->>'reviewerID', '') || '|' ||
                COALESCE(payload->>'asin', '') || '|' ||
                COALESCE(payload->>'unixReviewTime', '') || '|' ||
                COALESCE(payload->>'summary', '')
            ) AS review_id,
            NULLIF(TRIM(payload->>'reviewerID'), '') AS reviewer_id,
            NULLIF(TRIM(payload->>'asin'), '') AS asin,
            NULLIF(TRIM(payload->>'reviewerName'), '') AS reviewer_name,
            TRY_CAST(payload->'helpful'->>0 AS INTEGER) AS helpful_yes,
            TRY_CAST(payload->'helpful'->>1 AS INTEGER) AS helpful_total,
            NULLIF(TRIM(payload->>'reviewText'), '') AS review_text,
            TRY_CAST(payload->>'overall' AS DOUBLE) AS rating,
            NULLIF(TRIM(payload->>'summary'), '') AS review_summary,
            TRY_CAST(payload->>'unixReviewTime' AS BIGINT) AS unix_review_time,
            NULLIF(TRIM(payload->>'reviewTime'), '') AS review_date_text,
            to_timestamp(TRY_CAST(payload->>'unixReviewTime' AS BIGINT)) AS review_ts,
            'Books' AS category,
            raw_id,
            source_file,
            ingested_at
        FROM raw.books_reviews_raw;
    """)


def load_stage_cds_vinyl(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("""
        INSERT INTO stage.stg_cds_vinyl_reviews (
            review_id,
            reviewer_id,
            asin,
            reviewer_name,
            helpful_yes,
            helpful_total,
            review_text,
            rating,
            review_summary,
            unix_review_time,
            review_date_text,
            review_ts,
            category,
            raw_id,
            source_file,
            ingested_at
        )
        SELECT
            md5(
                COALESCE(payload->>'reviewerID', '') || '|' ||
                COALESCE(payload->>'asin', '') || '|' ||
                COALESCE(payload->>'unixReviewTime', '') || '|' ||
                COALESCE(payload->>'summary', '')
            ) AS review_id,
            NULLIF(TRIM(payload->>'reviewerID'), '') AS reviewer_id,
            NULLIF(TRIM(payload->>'asin'), '') AS asin,
            NULLIF(TRIM(payload->>'reviewerName'), '') AS reviewer_name,
            TRY_CAST(payload->'helpful'->>0 AS INTEGER) AS helpful_yes,
            TRY_CAST(payload->'helpful'->>1 AS INTEGER) AS helpful_total,
            NULLIF(TRIM(payload->>'reviewText'), '') AS review_text,
            TRY_CAST(payload->>'overall' AS DOUBLE) AS rating,
            NULLIF(TRIM(payload->>'summary'), '') AS review_summary,
            TRY_CAST(payload->>'unixReviewTime' AS BIGINT) AS unix_review_time,
            NULLIF(TRIM(payload->>'reviewTime'), '') AS review_date_text,
            to_timestamp(TRY_CAST(payload->>'unixReviewTime' AS BIGINT)) AS review_ts,
            'CDs_and_Vinyl' AS category,
            raw_id,
            source_file,
            ingested_at
        FROM raw.cds_vinyl_reviews_raw;
    """)


def load_stage_movies_tv(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("""
        INSERT INTO stage.stg_movies_tv_reviews (
            review_id,
            reviewer_id,
            asin,
            reviewer_name,
            helpful_yes,
            helpful_total,
            review_text,
            rating,
            review_summary,
            unix_review_time,
            review_date_text,
            review_ts,
            category,
            raw_id,
            source_file,
            ingested_at
        )
        SELECT
            md5(
                COALESCE(payload->>'reviewerID', '') || '|' ||
                COALESCE(payload->>'asin', '') || '|' ||
                COALESCE(payload->>'unixReviewTime', '') || '|' ||
                COALESCE(payload->>'summary', '')
            ) AS review_id,
            NULLIF(TRIM(payload->>'reviewerID'), '') AS reviewer_id,
            NULLIF(TRIM(payload->>'asin'), '') AS asin,
            NULLIF(TRIM(payload->>'reviewerName'), '') AS reviewer_name,
            TRY_CAST(payload->'helpful'->>0 AS INTEGER) AS helpful_yes,
            TRY_CAST(payload->'helpful'->>1 AS INTEGER) AS helpful_total,
            NULLIF(TRIM(payload->>'reviewText'), '') AS review_text,
            TRY_CAST(payload->>'overall' AS DOUBLE) AS rating,
            NULLIF(TRIM(payload->>'summary'), '') AS review_summary,
            TRY_CAST(payload->>'unixReviewTime' AS BIGINT) AS unix_review_time,
            NULLIF(TRIM(payload->>'reviewTime'), '') AS review_date_text,
            to_timestamp(TRY_CAST(payload->>'unixReviewTime' AS BIGINT)) AS review_ts,
            'Movies_and_TV' AS category,
            raw_id,
            source_file,
            ingested_at
        FROM raw.movies_tv_reviews_raw;
    """)


def load_final(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("""
        INSERT INTO final.fact_amazon_reviews (
            review_id,
            reviewer_id,
            asin,
            reviewer_name,
            helpful_yes,
            helpful_total,
            helpful_ratio,
            review_text,
            rating,
            review_summary,
            unix_review_time,
            review_date_text,
            review_ts,
            review_year,
            category,
            source_file,
            ingested_at
        )
        SELECT
            review_id,
            reviewer_id,
            asin,
            reviewer_name,
            helpful_yes,
            helpful_total,
            CASE
                WHEN helpful_total IS NULL OR helpful_total = 0 THEN NULL
                ELSE CAST(helpful_yes AS DOUBLE) / helpful_total
            END AS helpful_ratio,
            review_text,
            rating,
            review_summary,
            unix_review_time,
            review_date_text,
            review_ts,
            EXTRACT(YEAR FROM review_ts) AS review_year,
            category,
            source_file,
            ingested_at
        FROM stage.stg_books_reviews

        UNION ALL

        SELECT
            review_id,
            reviewer_id,
            asin,
            reviewer_name,
            helpful_yes,
            helpful_total,
            CASE
                WHEN helpful_total IS NULL OR helpful_total = 0 THEN NULL
                ELSE CAST(helpful_yes AS DOUBLE) / helpful_total
            END AS helpful_ratio,
            review_text,
            rating,
            review_summary,
            unix_review_time,
            review_date_text,
            review_ts,
            EXTRACT(YEAR FROM review_ts) AS review_year,
            category,
            source_file,
            ingested_at
        FROM stage.stg_cds_vinyl_reviews

        UNION ALL

        SELECT
            review_id,
            reviewer_id,
            asin,
            reviewer_name,
            helpful_yes,
            helpful_total,
            CASE
                WHEN helpful_total IS NULL OR helpful_total = 0 THEN NULL
                ELSE CAST(helpful_yes AS DOUBLE) / helpful_total
            END AS helpful_ratio,
            review_text,
            rating,
            review_summary,
            unix_review_time,
            review_date_text,
            review_ts,
            EXTRACT(YEAR FROM review_ts) AS review_year,
            category,
            source_file,
            ingested_at
        FROM stage.stg_movies_tv_reviews;
    """)