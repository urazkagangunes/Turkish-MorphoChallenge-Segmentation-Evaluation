from pathlib import Path
from collections import Counter

BASE_DIR = Path(__file__).resolve().parent
MC_DIR = BASE_DIR

GOLD_SEG = MC_DIR / "mc_gold_segmentation.txt"

SYSTEMS = [
    ("BPE, 1-best", MC_DIR / "bpe_tren_mc.segmentation.tur"),
    ("BPE, +borrowed", MC_DIR / "bpe_tren_mc.borrowed.segmentation.tur"),

    ("S-BPE, 1-best", MC_DIR / "sbpe_tren_mc.segmentation.tur"),
    ("S-BPE, +borrowed", MC_DIR / "sbpe_tren_mc.borrowed.segmentation.tur"),

    ("RandomSegmenter, 1-best", MC_DIR / "rand_mc_tr.segmentation.tur"),
    ("RandomSegmenter, +borrowed", MC_DIR / "rand_mc_tr.borrowed.segmentation.tur"),

    ("MorphoLex-TR, 1-best", MC_DIR / "mlex_mc_tr.norm.segmentation.tur"),
    ("MorphoLex-TR, +borrowed", MC_DIR / "mlex_mc_tr.norm.borrowed.segmentation.tur"),
]


def read_gold(path):
    with open(path, encoding="utf8", errors="ignore") as f:
        return [line.rstrip("\n") for line in f if line.strip()]


def read_pred(path):
    rows = []
    with open(path, encoding="utf8", errors="ignore") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            if "\t" in line:
                _, seg = line.split("\t", 1)
            else:
                seg = line
            rows.append(seg.strip())
    return rows


def boundary_positions(seg_line):
    tokens = seg_line.split()
    pos = 0
    boundaries = set()

    for tok in tokens[:-1]:
        pos += len(tok)
        boundaries.add(pos)

    return boundaries


def f1(p, r):
    return 0.0 if p + r == 0 else 2 * p * r / (p + r)


def evaluate(gold_lines, pred_lines):
    n = min(len(gold_lines), len(pred_lines))
    gold_lines = gold_lines[:n]
    pred_lines = pred_lines[:n]

    b_tp = 0
    b_gold_total = 0
    b_pred_total = 0

    gold_morphs = Counter()
    pred_morphs = Counter()

    exact = 0

    for g, p in zip(gold_lines, pred_lines):
        gb = boundary_positions(g)
        pb = boundary_positions(p)

        b_tp += len(gb & pb)
        b_gold_total += len(gb)
        b_pred_total += len(pb)

        gold_morphs.update(g.split())
        pred_morphs.update(p.split())

        if g.strip() == p.strip():
            exact += 1

    bp = b_tp / b_pred_total if b_pred_total else 0.0
    br = b_tp / b_gold_total if b_gold_total else 0.0
    bf = f1(bp, br)

    m_tp = 0
    for m in set(gold_morphs) | set(pred_morphs):
        m_tp += min(gold_morphs[m], pred_morphs[m])

    m_gold_total = sum(gold_morphs.values())
    m_pred_total = sum(pred_morphs.values())

    mp = m_tp / m_pred_total if m_pred_total else 0.0
    mr = m_tp / m_gold_total if m_gold_total else 0.0
    mf = f1(mp, mr)

    sp = exact / n if n else 0.0
    sr = exact / n if n else 0.0
    sf = f1(sp, sr)

    return bp, br, bf, mp, mr, mf, sp, sr, sf, n


def main():
    gold = read_gold(GOLD_SEG)

    print("System\tB-P\tB-R\tB-F1\tM-P\tM-R\tM-F1\tS-P\tS-R\tS-F1\tN")

    for name, pred_path in SYSTEMS:
        if not pred_path.exists():
            print(f"SKIP: {name} -> missing {pred_path}")
            continue

        pred = read_pred(pred_path)
        bp, br, bf, mp, mr, mf, sp, sr, sf, n = evaluate(gold, pred)

        print(
            f"{name}\t"
            f"{bp:.3f}\t{br:.3f}\t{bf:.3f}\t"
            f"{mp:.3f}\t{mr:.3f}\t{mf:.3f}\t"
            f"{sp:.3f}\t{sr:.3f}\t{sf:.3f}\t"
            f"{n}"
        )


if __name__ == "__main__":
    main()