from pathlib import Path
from itertools import chain

BASE_DIR = Path(__file__).resolve().parent
MC_DIR = BASE_DIR

GOLD_SEG = MC_DIR / "mc_gold_segmentation.txt"

SYSTEMS = [
    ("BPE, 1-best", MC_DIR / "bpe_mc_tr.segmentation.tur"),
    ("BPE, +borrowed", MC_DIR / "bpe_mc_tr.borrowed.segmentation.tur"),

    ("S-BPE, 1-best", MC_DIR / "sbpe_mc_tr.segmentation.tur"),
    ("S-BPE, +borrowed", MC_DIR / "sbpe_mc_tr.borrowed.segmentation.tur"),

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


def safe_f1(p, r):
    if p + r == 0:
        return 0.0
    return 2 * p * r / (p + r)


def legacy_eval(gold_lines, pred_lines):
    # Eski kodda vocab = goldfile.txt, gold = testfile.txt idi.
    vocab = gold_lines
    gold = pred_lines

    n = min(len(vocab), len(gold))
    vocab = vocab[:n]
    gold = gold[:n]

    array2 = []
    array3 = []
    array4 = []
    array5 = []
    array6 = []
    a = []

    for i in range(len(vocab)):
        x = sum(c.isspace() for c in vocab[i])
        z = sum(c.isspace() for c in gold[i])

        array2.append(z + 2)
        array3.append(x + 2)

        array4.append(z + 1)
        array5.append(x + 1)

        if vocab[i] == gold[i]:
            array6.append(1)
            a.append(x + 2)
        else:
            array6.append(0)

    v = list(set(vocab).difference(set(gold)))
    g = list(set(gold).difference(set(vocab)))
    y = list(set(chain(*map(str.split, v))).intersection(chain(*map(str.split, g))))

    tp = sum(a) + len(y) + (len(v) * 2)

    recall_boundary = tp / sum(array2) if sum(array2) else 0.0
    precision_boundary = tp / sum(array3) if sum(array3) else 0.0
    f_boundary = safe_f1(precision_boundary, recall_boundary)

    recall_morpheme = len(y) / sum(array4) if sum(array4) else 0.0
    precision_morpheme = len(y) / sum(array5) if sum(array5) else 0.0
    f_morpheme = safe_f1(precision_morpheme, recall_morpheme)

    recall_segmentation = sum(array6) / len(gold) if gold else 0.0
    precision_segmentation = sum(array6) / len(vocab) if vocab else 0.0
    f_segmentation = safe_f1(precision_segmentation, recall_segmentation)

    return (
        precision_boundary, recall_boundary, f_boundary,
        precision_morpheme, recall_morpheme, f_morpheme,
        precision_segmentation, recall_segmentation, f_segmentation,
        n
    )


def main():
    gold = read_gold(GOLD_SEG)

    print("System\tB-P\tB-R\tB-F1\tM-P\tM-R\tM-F1\tS-P\tS-R\tS-F1\tN")

    for name, pred_path in SYSTEMS:
        if not pred_path.exists():
            print(f"SKIP: {name} -> missing {pred_path}")
            continue

        pred = read_pred(pred_path)
        bp, br, bf, mp, mr, mf, sp, sr, sf, n = legacy_eval(gold, pred)

        print(
            f"{name}\t"
            f"{bp:.3f}\t{br:.3f}\t{bf:.3f}\t"
            f"{mp:.3f}\t{mr:.3f}\t{mf:.3f}\t"
            f"{sp:.3f}\t{sr:.3f}\t{sf:.3f}\t"
            f"{n}"
        )


if __name__ == "__main__":
    main()