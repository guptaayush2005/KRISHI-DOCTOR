"""Step 3: Leakage-free phash-grouped train/val/test split + held-out real-world field_test split.

Strictly enforces --commercial-only so research_only images can NEVER enter a commercial training split.
"""

import argparse
import csv
import json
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
    ap.add_argument("--commercial-only", action="store_true", help="Abort if any research_only row is encountered")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    rng = random.Random(args.seed)
    out_root = Path(args.out)
    groups = defaultdict(list)
    field_rows = []
    blocked_research = 0

    with open(args.manifest, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            is_comm = str(row.get("commercial_allowed", "true")).lower() == "true"
            if args.commercial_only and not is_comm:
                blocked_research += 1
                continue
            if row["source"] == args.field_source.lower():
                field_rows.append(row)
            else:
                groups[(row["class_name"], row["phash"])].append(row)

    if args.commercial_only and blocked_research > 0:
        raise SystemExit(
            f"LICENSE GATE BLOCKED: Found {blocked_research} research_only rows in manifest while --commercial-only is set."
        )

    by_class = defaultdict(list)
    for (cname, phash), items in groups.items():
        by_class[cname].append((phash, items))

    counts = {"train": 0, "val": 0, "test": 0, "field_test": 0}
    per_class_counts = {}
    for cname, group_list in sorted(by_class.items()):
        rng.shuffle(group_list)
        n = len(group_list)
        n_test = max(1, int(n * args.test_ratio)) if n >= 10 else 0
        n_val = max(1, int(n * args.val_ratio)) if n >= 5 else 0
        pc = {"train": 0, "val": 0, "test": 0}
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
                pc[split] += 1
        per_class_counts[cname] = pc

    for item in field_rows:
        dest_dir = out_root / "field_test" / item["class_name"]
        dest_dir.mkdir(parents=True, exist_ok=True)
        src = Path(item["path"])
        shutil.copy2(src, dest_dir / f"{item['sha256'][:12]}_{src.name}")
        counts["field_test"] += 1

    meta = {
        "commercial_only": args.commercial_only,
        "field_source": args.field_source,
        "seed": args.seed,
        "counts": counts,
        "per_class": per_class_counts,
    }
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / "split_summary.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("GROUPED SPLITS BUILT:", counts, "->", out_root)


if __name__ == "__main__":
    main()
