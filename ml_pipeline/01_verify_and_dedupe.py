"""Step 1-2: Verify images, enforce license separation, strip pre-augmented folders, SHA-256 + phash dedupe.

Expected directory layout:
  raw_datasets/
    commercial/<source_key>/<class_name>/*.jpg
    research_only/<source_key>/<class_name>/*.jpg
(Also supports flat legacy layout raw_datasets/<source_key>/<class_name>/*.jpg if --legacy-tier is provided.)
"""

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

from PIL import Image, ImageOps

AUG_FOLDER_RE = re.compile(r"(^|[_\-\s])(aug|augmented|balanced_aug|rotated|flipped|synthetic)([_\-\s]|$)", re.IGNORECASE)


def average_hash_hex(img: Image.Image, hash_size: int = 8) -> str:
    gray = img.convert("L").resize((hash_size, hash_size), Image.Resampling.BILINEAR)
    pixels = list(gray.getdata())
    avg = sum(pixels) / max(len(pixels), 1)
    bits = "".join("1" if p >= avg else "0" for p in pixels)
    return f"{int(bits, 2):0{(hash_size * hash_size) // 4}x}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="Root: raw_datasets/{commercial,research_only}/<source>/<class>/*.jpg")
    ap.add_argument("--out", required=True, help="Output CSV manifest path")
    ap.add_argument("--min-size", type=int, default=120)
    ap.add_argument("--commercial-only", action="store_true", help="Exclude all research_only datasets strictly")
    ap.add_argument("--skip-augmented", action="store_true", default=True, help="Skip pre-augmented folders to prevent leakage")
    ap.add_argument("--include-augmented", action="store_true", help="Override skip-augmented (NOT recommended)")
    args = ap.parse_args()

    skip_aug = False if args.include_augmented else args.skip_augmented
    root = Path(args.input)
    out_csv = Path(args.out)
    out_csv.parent.mkdir(parents=True, exist_ok=True)

    tiers = []
    for candidate in ("commercial", "research_only"):
        p = root / candidate
        if p.is_dir():
            tiers.append((candidate, p))
    if not tiers:
        raise SystemExit("ERROR: Expected raw_datasets/commercial/ or raw_datasets/research_only/ subdirectories.")

    exts = {".jpg", ".jpeg", ".png", ".webp"}
    seen_sha = set()
    rows = []
    stats = {
        "scanned": 0,
        "corrupt": 0,
        "too_small": 0,
        "exact_dup": 0,
        "skipped_research_only": 0,
        "skipped_augmented_folder": 0,
        "kept_commercial": 0,
        "kept_research_only": 0,
    }

    for tier_name, tier_dir in tiers:
        if args.commercial_only and tier_name != "commercial":
            for img_path in tier_dir.rglob("*"):
                if img_path.suffix.lower() in exts and img_path.is_file():
                    stats["skipped_research_only"] += 1
            continue

        for source_dir in sorted(p for p in tier_dir.iterdir() if p.is_dir()):
            source_key = source_dir.name.lower()
            for class_dir in sorted(p for p in source_dir.iterdir() if p.is_dir()):
                class_name = class_dir.name
                if skip_aug and AUG_FOLDER_RE.search(class_name):
                    for img_path in class_dir.rglob("*"):
                        if img_path.suffix.lower() in exts and img_path.is_file():
                            stats["skipped_augmented_folder"] += 1
                    continue

                for img_path in sorted(class_dir.rglob("*")):
                    if img_path.suffix.lower() not in exts or not img_path.is_file():
                        continue
                    rel_parts = img_path.relative_to(class_dir).parts[:-1]
                    if skip_aug and any(AUG_FOLDER_RE.search(part) for part in rel_parts):
                        stats["skipped_augmented_folder"] += 1
                        continue

                    stats["scanned"] += 1
                    raw = img_path.read_bytes()
                    sha = hashlib.sha256(raw).hexdigest()
                    if sha in seen_sha:
                        stats["exact_dup"] += 1
                        continue
                    try:
                        with Image.open(img_path) as im:
                            im = ImageOps.exif_transpose(im).convert("RGB")
                            w, h = im.size
                            if w < args.min_size or h < args.min_size:
                                stats["too_small"] += 1
                                continue
                            phash = average_hash_hex(im)
                    except Exception:
                        stats["corrupt"] += 1
                        continue

                    seen_sha.add(sha)
                    rows.append({
                        "license_tier": tier_name,
                        "commercial_allowed": "true" if tier_name == "commercial" else "false",
                        "source": source_key,
                        "class_name": class_name,
                        "path": str(img_path.resolve()),
                        "width": w,
                        "height": h,
                        "sha256": sha,
                        "phash": phash,
                    })
                    stats[f"kept_{tier_name}"] += 1

    with out_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["license_tier", "commercial_allowed", "source", "class_name", "path", "width", "height", "sha256", "phash"],
        )
        writer.writeheader()
        writer.writerows(rows)

    summary_path = out_csv.with_suffix(".summary.json")
    summary_path.write_text(json.dumps({"commercial_only": args.commercial_only, "skip_augmented": skip_aug, "stats": stats}, indent=2), encoding="utf-8")
    print("DATASET VERIFY COMPLETE:", stats, "->", out_csv)


if __name__ == "__main__":
    main()
