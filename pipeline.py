from __future__ import annotations

from config import Settings
from amazon_elt.db import (
    get_connection,
    create_schemas,
    create_raw_tables,
    create_stage_tables,
    create_final_tables,
)
from amazon_elt.downloader import download_dataset
from amazon_elt.loaders import load_all_raw_tables
from amazon_elt.transforms import (
    truncate_stage_and_final,
    load_stage_books,
    load_stage_cds_vinyl,
    load_stage_movies_tv,
    load_final,
)
from amazon_elt.dq import run_dq_checks


def truncate_raw_tables(con) -> None:
    con.execute("DELETE FROM raw.books_reviews_raw;")
    con.execute("DELETE FROM raw.cds_vinyl_reviews_raw;")
    con.execute("DELETE FROM raw.movies_tv_reviews_raw;")


def run_pipeline(settings: Settings) -> None:
    dataset_dir = settings.data_dir or download_dataset(settings.dataset_handle)

    con = get_connection(settings.database_path)
    try:
        create_schemas(con)
        create_raw_tables(con)
        create_stage_tables(con)
        create_final_tables(con)

        # for local/dev reruns
        truncate_raw_tables(con)
        truncate_stage_and_final(con)

        inserted_counts = load_all_raw_tables(
            con=con,
            dataset_dir=dataset_dir,
            batch_size=settings.batch_size,
        )

        load_stage_books(con)
        load_stage_cds_vinyl(con)
        load_stage_movies_tv(con)

        load_final(con)

        run_dq_checks(con)

        print("Pipeline completed successfully.")
        print(f"Dataset directory: {dataset_dir}")
        print(f"Raw rows inserted: {inserted_counts}")

        final_count = con.execute(
            "SELECT COUNT(*) FROM final.fact_amazon_reviews"
        ).fetchone()[0]
        print(f"Final row count: {final_count}")

    finally:
        con.close()