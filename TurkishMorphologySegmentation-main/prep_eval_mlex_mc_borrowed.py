# prep_eval_mlex_mc_borrowed.py
import os

MC_DIR = r"C:\Users\Asus\Desktop\Enhancing Turkish Word Segmentation A Focus on Borrowed Words and Invalid Morpheme\morphochal10data"

gold_mc  = os.path.join(MC_DIR, "goldstd_combined.segmentation.tur")
pred_mc  = os.path.join(MC_DIR, "mlex_wordlist.borrowed.segmentation.tur")

pred = {}
with open(pred_mc, encoding="utf8") as f:
    for line in f:
        line = line.rstrip("\n")
        if not line:
            continue
        parts = line.split("\t", 1)
        if len(parts) != 2:
            continue
        w, seg = parts
        pred[w] = seg

gold_segs = []
pred_segs = []
missing = 0

with open(gold_mc, encoding="utf8", errors="ignore") as f:
    for line in f:
        line = line.rstrip("\n")
        if not line:
            continue
        parts = line.split("\t", 1)
        if len(parts) != 2:
            continue
        w, gold_seg = parts
        gold_segs.append(gold_seg)
        if w in pred:
            pred_segs.append(pred[w].strip())
        else:
            pred_segs.append(w)
            missing += 1

n = min(len(gold_segs), len(pred_segs))
open("goldfile.txt","w",encoding="utf8").write("\n".join(gold_segs[:n]) + "\n")
open("testfile.txt","w",encoding="utf8").write("\n".join(pred_segs[:n]) + "\n")

print(f"BORROWED: goldfile.txt & testfile.txt  | n={n}  missing={missing}")
