import os, unicodedata

MC_DIR   = r"C:\Users\Asus\Desktop\Enhancing Turkish Word Segmentation A Focus on Borrowed Words and Invalid Morpheme\morphochal10data"
TSEG_DIR = r"C:\Users\Asus\Desktop\Enhancing Turkish Word Segmentation A Focus on Borrowed Words and Invalid Morpheme\TurkishMorphologySegmentation-main"

seg_in  = os.path.join(MC_DIR, "mlex_mc_tr.segmentation.tur")
seg_out = os.path.join(MC_DIR, "mlex_mc_tr.borrowed.segmentation.tur")
loan_path = os.path.join(TSEG_DIR, r"data\data\Turkish\tr_loanwords.txt")

def norm(s):
    return unicodedata.normalize("NFKC", s).lower().strip()

loan = set()
with open(loan_path, encoding="utf8") as f:
    for w in f:
        w = w.strip()
        if w:
            loan.add(norm(w))

changed = 0
total = 0

with open(seg_in, encoding="utf8") as fin, open(seg_out, "w", encoding="utf8") as fout:
    for line in fin:
        line = line.rstrip("\n")
        if not line:
            continue
        total += 1
        parts = line.split("\t", 1)
        if len(parts) != 2:
            continue
        w, seg = parts
        if norm(w) in loan:
            # borrowed kelime: segmentasyonu tek parça (kelimenin kendisi)
            fout.write(f"{w}\t{w}\n")
            changed += 1
        else:
            fout.write(line + "\n")

print(f"TR-borrowed: {changed}/{total} satır değişti -> {seg_out}")
