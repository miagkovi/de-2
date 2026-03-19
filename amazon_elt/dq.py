from __future__ import annotations

import duckdb


class DataQualityError(Exception):
    pass


def assert_zero(con: duckdb.DuckDBPyConnection, query: str, message: str) -> None:
    count = con.execute(query).fetchone()[0]
    if count != 0:
        raise DataQualityError(f"{message}. Failing rows: {count}")


def run_dq_checks(con: duckdb.DuckDBPyConnection) -> None:
    # final.review_id should not be null
    assert_zero(
        con,
        """
        SELECT COUNT(*)
        FROM final.fact_amazon_reviews
        WHERE review_id IS NULL
        """,
        "DQ failed: review_id contains nulls",
    )

    # ratings should be in expected range
    assert_zero(
        con,
        """
        SELECT COUNT(*)
        FROM final.fact_amazon_reviews
        WHERE rating IS NOT NULL AND (rating < 1 OR rating > 5)
        """,
        "DQ failed: rating out of range 1..5",
    )

    # no duplicate review IDs in final
    assert_zero(
        con,
        """
        SELECT COUNT(*)
        FROM (
            SELECT review_id
            FROM final.fact_amazon_reviews
            WHERE review_id IS NOT NULL
            GROUP BY review_id
            HAVING COUNT(*) > 1
        ) t
        """,
        "DQ failed: duplicate review_id in final",
    )

    # product_id should usually resolve
    # this can be warning-only in some datasets; here kept strict as an example
    assert_zero(
        con,
        """
        SELECT COUNT(*)
        FROM final.fact_amazon_reviews
        WHERE product_id IS NOT NULL AND product_title IS NULL
        """,
        "DQ failed: unresolved product dimension",
    )