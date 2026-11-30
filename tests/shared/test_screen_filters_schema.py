import json
from pathlib import Path

import jsonschema

SHARED = Path(__file__).resolve().parents[2] / "shared"


def test_screen_filters_match_schema():
    data = json.loads((SHARED / "screen-filters.json").read_text())
    schema = json.loads((SHARED / "screen-filters.schema.json").read_text())
    jsonschema.validate(data, schema)
    ids = [f["id"] for f in data["filters"]]
    assert len(ids) == len(set(ids)) and data["default"] in ids
