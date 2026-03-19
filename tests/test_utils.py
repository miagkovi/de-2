from pathlib import Path

from amazon_elt.utils import chunked, iter_json_objects


def test_chunked():
    result = list(chunked([1, 2, 3, 4, 5], 2))
    assert result == [[1, 2], [3, 4], [5]]


def test_iter_json_objects_jsonl(tmp_path: Path):
    f = tmp_path / "data.json"
    f.write_text('{"a":1}\n{"a":2}\n', encoding="utf-8")

    rows = list(iter_json_objects(f))
    assert rows == [{"a": 1}, {"a": 2}]