"""Loads notebook 09 (with the helper cells it runs from 04 and 07) as a Python namespace,
the same way the Lambda image does, so local scripts use exactly the deployed code."""
import json
import os
from pathlib import Path


def load_api(notebooks, database):
    os.environ["MATCHPOINT_MODE"] = "lambda"  # no examples, no test server
    os.environ["MATCHPOINT_CODE"] = str(Path(notebooks).resolve())
    os.environ["MATCHPOINT_DATABASE"] = str(database)
    cells = json.loads((Path(notebooks) / "09_matching_api.ipynb").read_text(encoding="utf-8"))["cells"]
    code = "\n".join("".join(c["source"]) for c in cells if c["cell_type"] == "code")
    api = {"__name__": "matching_api"}
    exec(compile(code, "09_matching_api.ipynb", "exec"), api)
    return api


def okc_answers(row):
    """One row of data/processed/okc_essays.parquet as the request's answers."""
    return {f"essay{i}": row[f"essay{i}"] for i in range(10)
            if isinstance(row[f"essay{i}"], str) and row[f"essay{i}"].strip()}
