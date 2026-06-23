# sample_gold_noise_audit.py

from pathlib import Path
import random
import csv

BASE_DIR = Path(__file__).resolve().parent

SURFACES_PATH = BASE_DIR / "mc_gold_surfaces.txt"
GOLD_SEG_PATH = BASE_DIR / "mc_gold_segmentation.txt"

OUT_PATH = BASE_DIR / "gold_noise_audit_100.csv"

SEED = 42
N = 100


def read_lines(path):
    with open(path, encoding="utf8", errors="ignore") as f:
        return [line.strip() for line in f if line.strip()]


def main():
    surfaces = read_lines(SURFACES_PATH)
    segs = read_lines(GOLD_SEG_PATH)

    if len(surfaces) != len(segs):
        raise ValueError(f"Line mismatch: surfaces={len(surfaces)}, segs={len(segs)}")

    rows = list(zip(range(1, len(surfaces) + 1), surfaces, segs))

    random.seed(SEED)
    sample = random.sample(rows, N)

    with open(OUT_PATH, "w", encoding="utf8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "id",
            "word",
            "gold_segmentation",
            "label_OK_QUESTIONABLE_NOISY",
            "noise_type",
            "comment"
        ])

        for idx, word, seg in sample:
            writer.writerow([idx, word, seg, "", "", ""])

    print(f"Wrote {N} sampled entries to: {OUT_PATH}")


if __name__ == "__main__":
    main()