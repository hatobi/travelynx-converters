#!/usr/bin/env python3
import json
import argparse
from collections import Counter

def extract_train_types(json_path):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    journeys = data.get("journeys", [])
    types = [j.get("train_type") for j in journeys if j.get("train_type")]

    counter = Counter(types)
    print(f"Found {len(counter)} unique train types in {len(types)} journeys:\n")
    for t, count in sorted(counter.items()):
        print(f"{t:10s}  {count:>5d}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract all unique train_type values from Travelynx JSON.")
    parser.add_argument("--json", required=True, help="Path to Travelynx JSON file.")
    args = parser.parse_args()
    extract_train_types(args.json)
