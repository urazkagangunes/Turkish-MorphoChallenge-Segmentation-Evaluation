# prep_eval_mlex_mc_borrowed_fixed.py
import os

MC_DIR  = r"C:\Users\Asus\Desktop\Enhancing Turkish Word Segmentation A Focus on Borrowed Words and Invalid Morpheme\morphochal10data"

gold_mc = os.path.join(MC_DIR, "goldstd_combined.segmentation.tur")
pred_mc = os.path.join(MC_DIR, "mlex_mc.borrowed.segmentation.tur")

gold_segs = []
pred_segs = []

with open(gold_mc, encoding="utf8", errors="ignore") as fg, \
     open(pred_mc, encoding="utf8", errors="ignore") as fp:
    for gl, pr in zip(fg, fp):
        gl = gl.rstrip("\n")
        pr = pr.rstrip("\n")
        if not gl or not pr:
            continue
        gparts = gl.split("\t", 1)
        pparts = pr.split("\t", 1)
        if len(gparts) != 2 or len(pparts) != 2:
            continue
        gw, gseg = gparts
        pw, pseg = pparts
        # istersek gw != pw ise loglayabiliriz
        gold_segs.append(gseg)
        pred_segs.append(pseg.strip())

n = min(len(gold_segs), len(pred_segs))
with open("goldfile.txt", "w", encoding="utf8") as fg_out:
    fg_out.write("\n".join(gold_segs[:n]) + "\n")
with open("testfile.txt", "w", encoding="utf8") as fp_out:
    fp_out.write("\n".join(pred_segs[:n]) + "\n")

print(f"BORROWED-FIXED: goldfile.txt & testfile.txt hazır | n={n}")
