"""Step 3: Leakage-free phash-grouped train/val/test split + held-out real-world field_test split."""

import argparse
import csv
import random
import shutil
from collections import defaultdict
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--field-source", default="plantdoc", help="Dataset key reserved for independent field_test")
    ap.add_argument("--val-ratio", type=float, default=0.15)
    ap.add_argument("--test-ratio", type=float, default=0.10)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    rng = random.Random(args.seed)
    out_root = Path(args.out)
    groups = defaultdict(list)
    field_rows = []

    with open(args.manifest, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["source"] == args.field_source.lower():
                field_rows.append(row)
            else:
                # Group identical perceptual hashes so near-duplicates NEVER leak across splits
                groups[(row["class_name"], row["phash"])].append(row)

    by_class = defaultdict(list)
    for (cname, phash), items in groups.items():
        by_class[cname].append((phash, items))

    counts = {"train": 0, "val": 0, "test": 0, "field_test": 0}
    for cname, group_list in sorted(by_class.items()):
        rng.shuffle(group_list)
        n = len(group_list)
        n_test = max(1, int(n * args.test_ratio)) if n >= 10 else 0
        n_val = max(1, int(n * args.val_ratio)) if n >= 5 else 0
        for idx, (_ph, items) in enumerate(group_list):
            if idx < n_test:
                split = "test"
            elif idx < n_test + n_val:
                split = "val"
            else:
                split = "train"
            dest_dir = out_root / split / cname
            dest_dir.mkdir(parents=True, exist_ok=True)
            for item in items:
                src = Path(item["path"])
                shutil.copy2(src, dest_dir / f"{item['sha256'][:12]}_{src.name}")
                counts[split] += 1

    for item in field_rows:
        dest_dir = out_root / "field_test" / item["class_name"]
        dest_dir.mkdir(parents=True, exist_ok=True)
        src = Path(item["path"])
        shutil.copy2(src, dest_dir / f"{item['sha256'][:12]}_{src.name}")
        counts["field_test"] += 1

    print("GROUPED SPLITS BUILT:", counts, "->", out_root)


if __name__ == "__main__":
    main()
