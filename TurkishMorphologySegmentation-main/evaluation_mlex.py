import io
from collections import Counter

def load_lines(path):
    with open(path, encoding="utf8") as f:
        return [line.rstrip("\n") for line in f if line.rstrip("\n")]

def boundary_positions(seg_line):
    """
    Segmentation string -> internal boundary positions (char index).
    Örnek: "çal ış acak lar" için tok uzunlukları üzerinden
    sınırlar: len("çal"), len("çal")+len("ış"), ...
    """
    tokens = seg_line.split()
    pos = 0
    boundaries = set()
    for tok in tokens[:-1]:
        pos += len(tok)
        boundaries.add(pos)
    return boundaries

def f1(p, r):
    if p + r == 0.0:
        return 0.0
    return 2 * p * r / (p + r)

def main():
    # goldfile.txt = altın standart, testfile.txt = MorphoLex çıktısı
    gold = load_lines("goldfile.txt")
    pred = load_lines("testfile.txt")

    n = min(len(gold), len(pred))
    gold = gold[:n]
    pred = pred[:n]

    # boundary istatistikleri
    tp_b = 0
    tot_gold_b = 0
    tot_pred_b = 0

    # morfem istatistikleri
    gold_morph_counter = Counter()
    pred_morph_counter = Counter()

    # tam segmentation eşleşmesi (accuracy)
    correct_seg = 0

    for g_line, p_line in zip(gold, pred):
        # --- boundaries ---
        g_b = boundary_positions(g_line)
        p_b = boundary_positions(p_line)
        tp_b += len(g_b & p_b)
        tot_gold_b += len(g_b)
        tot_pred_b += len(p_b)

        # --- morpheme counts (global bag-of-morphemes) ---
        g_tokens = g_line.split()
        p_tokens = p_line.split()
        gold_morph_counter.update(g_tokens)
        pred_morph_counter.update(p_tokens)

        # --- segmentation exact match ---
        if g_line.strip() == p_line.strip():
            correct_seg += 1

    # ---- boundary metrics ----
    recall_b = tp_b / tot_gold_b if tot_gold_b > 0 else 0.0
    precision_b = tp_b / tot_pred_b if tot_pred_b > 0 else 0.0
    f_b = f1(precision_b, recall_b)

    # ---- morpheme metrics (global intersection) ----
    tp_m = 0
    all_morphs = set(list(gold_morph_counter.keys()) + list(pred_morph_counter.keys()))
    for m in all_morphs:
        tp_m += min(gold_morph_counter[m], pred_morph_counter[m])

    tot_gold_m = sum(gold_morph_counter.values())
    tot_pred_m = sum(pred_morph_counter.values())

    recall_m = tp_m / tot_gold_m if tot_gold_m > 0 else 0.0
    precision_m = tp_m / tot_pred_m if tot_pred_m > 0 else 0.0
    f_m = f1(precision_m, recall_m)

    # ---- segmentation (exact match) ----
    total_lines = n
    recall_s = correct_seg / total_lines if total_lines > 0 else 0.0
    precision_s = recall_s  # accuracy aynı
    f_s = f1(precision_s, recall_s)

    print("-----------------boundary evaluation---------------")
    print(f"recall of boundary= {tp_b} / {tot_gold_b} = {recall_b}")
    print(f"precision of boundary= {tp_b} / {tot_pred_b} = {precision_b}")
    print(f"F-measure of boundary= {f_b}")

    print("\n-----------------morpheme evaluation---------------")
    print(f"recall of morpheme= {tp_m} / {tot_gold_m} = {recall_m}")
    print(f"precision of morpheme= {tp_m} / {tot_pred_m} = {precision_m}")
    print(f"F-measure of morpheme= {f_m}")

    print("\n-----------------segmentation evaluation---------------")
    print(f"recall of segment= {correct_seg} / {total_lines} = {recall_s}")
    print(f"precision of segment= {correct_seg} / {total_lines} = {precision_s}")
    print(f"F-measure of segment= {f_s}")

if __name__ == "__main__":
    main()
