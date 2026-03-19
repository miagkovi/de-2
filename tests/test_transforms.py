import duckdb

from amazon_elt.db import (
    create_schemas,
    create_raw_tables,
    create_stage_tables,
    create_final_tables,
)
from amazon_elt.transforms import (
    load_stage_products,
    load_stage_reviews,
    load_stage_users,
    load_final,
)


def test_transform_flow():
    con = duckdb.connect(":memory:")
    con.execute("INSTALL json;")
    con.execute("LOAD json;")

    create_schemas(con)
    create_raw_tables(con)
    create_stage_tables(con)
    create_final_tables(con)

    con.execute("""
        INSERT INTO raw.products_raw (source_file, payload)
        VALUES ('products.json', '{"product_id":"p1","title":"Phone","category":"Electronics","price":"199.9","brand":"Acme"}'::JSON)
    """)
    con.execute("""
        INSERT INTO raw.users_raw (source_file, payload)
        VALUES ('users.json', '{"user_id":"u1","user_name":"Eugene","location":"Dnipro"}'::JSON)
    """)
    con.execute("""
        INSERT INTO raw.reviews_raw (source_file, payload)
        VALUES ('reviews.json', '{"review_id":"r1","product_id":"p1","user_id":"u1","rating":"5","review_text":"Great","review_time":"2024-01-01 10:00:00"}'::JSON)
    """)

    load_stage_products(con)
    load_stage_reviews(con)
    load_stage_users(con)
    load_final(con)

    row = con.execute("""
        SELECT review_id, product_title, user_name, rating
        FROM final.fact_amazon_reviews
    """).fetchone()

    assert row == ("r1", "Phone", "Eugene", 5)