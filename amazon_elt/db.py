from __future__ import annotations

from pathlib import Path
import duckdb


def get_connection(db_path: Path) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect(str(db_path))
    con.execute("INSTALL json;")
    con.execute("LOAD json;")
    return con


def create_schemas(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("CREATE SCHEMA IF NOT EXISTS raw;")
    con.execute("CREATE SCHEMA IF NOT EXISTS stage;")
    con.execute("CREATE SCHEMA IF NOT EXISTS final;")


def truncate_raw_tables(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("DELETE FROM raw.books_reviews_raw;")
    con.execute("DELETE FROM raw.cds_vinyl_reviews_raw;")
    con.execute("DELETE FROM raw.movies_tv_reviews_raw;")


def create_raw_tables(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("""
        CREATE TABLE IF NOT EXISTS raw.books_reviews_raw (
            raw_id BIGINT GENERATED ALWAYS AS IDENTITY,
            source_file VARCHAR NOT NULL,
            ingested_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            payload JSON NOT NULL
        );
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS raw.cds_vinyl_reviews_raw (
            raw_id BIGINT GENERATED ALWAYS AS IDENTITY,
            source_file VARCHAR NOT NULL,
            ingested_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            payload JSON NOT NULL
        );
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS raw.movies_tv_reviews_raw (
            raw_id BIGINT GENERATED ALWAYS AS IDENTITY,
            source_file VARCHAR NOT NULL,
            ingested_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            payload JSON NOT NULL
        );
    """)


def create_stage_tables(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("""
        CREATE TABLE IF NOT EXISTS stage.stg_books_reviews (
            review_id VARCHAR,
            reviewer_id VARCHAR,
            asin VARCHAR,
            reviewer_name VARCHAR,
            helpful_yes INTEGER,
            helpful_total INTEGER,
            review_text VARCHAR,
            rating DOUBLE,
            review_summary VARCHAR,
            unix_review_time BIGINT,
            review_date_text VARCHAR,
            review_ts TIMESTAMP,
            category VARCHAR,
            raw_id BIGINT,
            source_file VARCHAR,
            ingested_at TIMESTAMP
        );
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS stage.stg_cds_vinyl_reviews (
            review_id VARCHAR,
            reviewer_id VARCHAR,
            asin VARCHAR,
            reviewer_name VARCHAR,
            helpful_yes INTEGER,
            helpful_total INTEGER,
            review_text VARCHAR,
            rating DOUBLE,
            review_summary VARCHAR,
            unix_review_time BIGINT,
            review_date_text VARCHAR,
            review_ts TIMESTAMP,
            category VARCHAR,
            raw_id BIGINT,
            source_file VARCHAR,
            ingested_at TIMESTAMP
        );
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS stage.stg_movies_tv_reviews (
            review_id VARCHAR,
            reviewer_id VARCHAR,
            asin VARCHAR,
            reviewer_name VARCHAR,
            helpful_yes INTEGER,
            helpful_total INTEGER,
            review_text VARCHAR,
            rating DOUBLE,
            review_summary VARCHAR,
            unix_review_time BIGINT,
            review_date_text VARCHAR,
            review_ts TIMESTAMP,
            category VARCHAR,
            raw_id BIGINT,
            source_file VARCHAR,
            ingested_at TIMESTAMP
        );
    """)


def create_final_tables(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("""
        CREATE TABLE IF NOT EXISTS final.fact_amazon_reviews (
            review_id VARCHAR,
            reviewer_id VARCHAR,
            asin VARCHAR,
            reviewer_name VARCHAR,
            helpful_yes INTEGER,
            helpful_total INTEGER,
            helpful_ratio DOUBLE,
            review_text VARCHAR,
            rating DOUBLE,
            review_summary VARCHAR,
            unix_review_time BIGINT,
            review_date_text VARCHAR,
            review_ts TIMESTAMP,
            review_year INTEGER,
            category VARCHAR,
            source_file VARCHAR,
            ingested_at TIMESTAMP,
            loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)