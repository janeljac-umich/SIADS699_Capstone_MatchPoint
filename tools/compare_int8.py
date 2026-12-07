"""Checks that int8 DeBERTa gives the same matches as full-precision float32, and how much faster it is.
It runs the same test people twice on the CPU (int8, then float32) against the real pool,
with save=False, so nothing is written. Run from the repo root:

    python tools/compare_int8.py --database s3://umich-siads699-capstone-matchpoint/matchpoint_app --people 10

Takes roughly 10-20 minutes on a laptop CPU. Test people are OkCupid profiles that are NOT in the pool.
Rule of thumb: keep int8 if the average top-5 overlap is about 0.8 or higher (for comparison,
notebook 07 found 0.79 between shortlist 30 and 90). To switch Lambda to float32 without a rebuild,
set its environment variable MATCHPOINT_NLI_DTYPE=float32.
"""
import argparse
import json
import os
import subprocess
import sys
import time

import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("--database", required=True)
parser.add_argument("--people", type=int, default=10)
parser.add_argument("--shortlist", default="30", help="same as the Lambda's MATCHPOINT_SHORTLIST")
parser.add_argument("--seed", type=int, default=2026)
parser.add_argument("--notebooks", default="notebooks")
parser.add_argument("--essays", default="data/processed/okc_essays.parquet")
parser.add_argument("--run", help=argparse.SUPPRESS)  # internal: one pass, results to this file
args = parser.parse_args()


def one_pass(out):
    from matchpoint_local import load_api, okc_answers
    api = load_api(args.notebooks, args.database)
    in_pool = {name[:-5] for name in api["list_people"]()}
    tests, results = [], []
    for _, row in pd.read_parquet(args.essays).sample(frac=1, random_state=args.seed).iterrows():
        if f"okc_{row.profile_id}" in in_pool:
            continue
        person = api["prepare_person"](okc_answers(row))
        if not person["claims"].empty and not person["evidence"].empty:
            tests.append(row)
        if len(tests) >= args.people:
            break
    for row in tests:
        started = time.perf_counter()
        status, reply = api["handle_request"]({"answers": okc_answers(row), "save": False, "top_k": 5})
        results.append({"profile_id": int(row.profile_id), "seconds": round(time.perf_counter() - started, 2),
                        "pairs_checked": reply.get("pairs_checked"),
                        "top5": [m["person_id"] for m in reply.get("matches", [])],
                        "scores": {m["person_id"]: m["match_score"] for m in reply.get("matches", [])}})
        print(f"  {row.profile_id}: {results[-1]['seconds']} s, {results[-1]['pairs_checked']} DeBERTa pairs", flush=True)
    json.dump({"dtype": api["NLI_DTYPE"], "results": results}, open(out, "w"), indent=1)


if args.run:
    one_pass(args.run)
    sys.exit()

passes = {}
for setting in ["int8", "float32"]:
    out = f"compare_{setting}.json"
    print(f"Pass with MATCHPOINT_NLI_DTYPE={setting} ...", flush=True)
    env = {**os.environ, "MATCHPOINT_NLI_DTYPE": setting, "MATCHPOINT_DEVICE": "cpu", "MATCHPOINT_SHORTLIST": args.shortlist}
    subprocess.run([sys.executable, __file__, "--run", out] + sys.argv[1:], env=env, check=True)
    passes[setting] = json.load(open(out))

on, off = passes["int8"]["results"], passes["float32"]["results"]
if passes["int8"]["dtype"] != "int8":
    print("Note: int8 could not be used with this PyTorch, so both passes used float32.")
rows = []
for a, b in zip(on, off):
    shared = set(a["top5"]) & set(b["top5"])
    rows.append({"profile_id": a["profile_id"], "top5_overlap": len(shared) / max(len(b["top5"]), 1),
                 "same_order": a["top5"] == b["top5"],
                 "max_score_change": max([abs(a["scores"][p] - b["scores"][p]) for p in shared], default=0.0),
                 "seconds_int8": a["seconds"], "seconds_float32": b["seconds"]})
table = pd.DataFrame(rows)
print(table.to_string(index=False))
print(f"\nAverage top-5 overlap: {table.top5_overlap.mean():.2f} | same order: {table.same_order.sum()} of {len(table)} | "
      f"speed-up: {table.seconds_float32.sum() / max(table.seconds_int8.sum(), 1e-9):.2f}x")
