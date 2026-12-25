"""Step 1-2: Verify images, remove corrupt files, compute SHA-256 & perceptual hashes (no leakage)."""

import argparse
import csv
import hashlib
from pathlib import Path

from PIL import Image, ImageOps


def average_hash_hex(img: Image.Image, hash_size: int = 8) -> str:
    gray = img.convert("L").resize((hash_size, hash_size), Image.Resampling.BILINEAR)
    pixels = list(gray.getdata())
    avg = sum(pixels) / max(len(pixels), 1)
    bits = "".join("1" if p >= avg else "0" for p in pixels)
    return f"{int(bits, 2):0{(hash_size * hash_size) // 4}x}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="Root: raw_datasets/<source>/<class_name>/*.jpg")
    ap.add_argument("--out", required=True, help="Output CSV manifest path")
    ap.add_argument("--min-size", type=int, default=120)
    args = ap.parse_args()

    root = Path(args.input)
    out_csv = Path(args.out)
    out_csv.parent.mkdir(parents=True, exist_ok=True)

    exts = {".jpg", ".jpeg", ".png", ".webp"}
    seen_sha = set()
    rows = []
    stats = {"scanned": 0, "corrupt": 0, "too_small": 0, "exact_dup": 0, "kept": 0}

    for source_dir in sorted(p for p in root.iterdir() if p.is_dir()):
        source_key = source_dir.name.lower()
        for class_dir in sorted(p for p in source_dir.iterdir() if p.is_dir()):
            class_name = class_dir.name
            for img_path in sorted(class_dir.rglob("*")):
                if img_path.suffix.lower() not in exts or not img_path.is_file():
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
                    "source": source_key,
                    "class_name": class_name,
                    "path": str(img_path.resolve()),
                    "width": w,
                    "height": h,
                    "sha256": sha,
                    "phash": phash,
                })
                stats["kept"] += 1

    with out_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["source", "class_name", "path", "width", "height", "sha256", "phash"])
        writer.writeheader()
        writer.writerows(rows)

    print("DATASET VERIFY COMPLETE:", stats, "->", out_csv)


if __name__ == "__main__":
    main()
