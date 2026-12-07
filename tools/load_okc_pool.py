"""Adds real OkCupid profiles to the MatchPoint match pool, using notebook 09's own code
(prepare_person, make_record, write_person), so they are stored exactly like web sign-ups.

Run from the repo root. Try it on a local folder first:
    python tools/load_okc_pool.py --people 50 --database /tmp/okc_test
Then the real pool (needs AWS credentials that can write to matchpoint_app/):
    python tools/load_okc_pool.py --people 5000 --database s3://umich-siads699-capstone-matchpoint/matchpoint_app

- Only profiles the model can use are added: at least one preference in essay9 and at least one
  sentence in essays 0-8 (about 44% of profiles), the same rule the pool already uses.
- Each profile is saved as okc_<profile_id>, so running it again replaces the same people
  instead of adding copies. The same --seed always picks the same people.
- To remove them later, delete the okc_*.json files from the people/ folder.
"""
import argparse
import time
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from matchpoint_local import load_api, okc_answers

parser = argparse.ArgumentParser()
parser.add_argument("--people", type=int, required=True, help="how many profiles to add")
parser.add_argument("--database", required=True, help="s3://bucket/folder or a local folder")
parser.add_argument("--seed", type=int, default=699, help="which random profiles (same seed = same people)")
parser.add_argument("--notebooks", default="notebooks")
parser.add_argument("--essays", default="data/processed/okc_essays.parquet")
parser.add_argument("--name-prefix", default="OkCupid member", help="display name shown on match cards")
parser.add_argument("--threads", type=int, default=16, help="files uploaded at the same time")
args = parser.parse_args()

api = load_api(args.notebooks, args.database)
before = len(api["list_people"]())  # also creates the S3 client before the upload threads start
print(f"Pool before: {before} person files in {args.database}")

essays = pd.read_parquet(args.essays).sample(frac=1, random_state=args.seed)
records, tried, started = [], 0, time.perf_counter()
for _, row in essays.iterrows():
    tried += 1
    person = api["prepare_person"](okc_answers(row))
    if person["claims"].empty or person["evidence"].empty:
        continue  # the model can't match this profile
    records.append(api["make_record"](f"okc_{row.profile_id}", f"{args.name_prefix} {row.profile_id}", person))
    if len(records) % 250 == 0:
        print(f"  prepared {len(records):,} of {args.people:,} ({tried:,} profiles read, {time.perf_counter() - started:.0f} s)")
    if len(records) >= args.people:
        break

print(f"Saving {len(records):,} people ...")
with ThreadPoolExecutor(max_workers=args.threads) as workers:
    for done, _ in enumerate(workers.map(api["write_person"], records), start=1):
        if done % 500 == 0:
            print(f"  saved {done:,}")
after = len(api["list_people"]())
print(f"Done in {time.perf_counter() - started:.0f} s: {len(records):,} people saved from {tried:,} profiles read. "
      f"Pool now has {after:,} person files (was {before:,}).")
print("The Lambda picks them up on its next request (the warm-up ping usually does it within 5 minutes).")
