import os

gold_path = r"data\data\Turkish\tr_gold.txt"
pred_path = r"data\data\Turkish\mlex_trgold.norm.segmentation.tur"

gold_segs = []
pred_segs = []

with open(gold_path, encoding="utf8", errors="ignore") as fg, \
     open(pred_path, encoding="utf8", errors="ignore") as fp:
    for gl, pr in zip(fg, fp):
        gl = gl.rstrip("\n")
        pr = pr.rstrip("\n")
        if not gl or not pr:
            continue

        parts = pr.split("\t", 1)
        if len(parts) == 2:
            _, pseg = parts
        else:
            pseg = pr

        gold_segs.append(gl)
        pred_segs.append(pseg.strip())

n = min(len(gold_segs), len(pred_segs))

with open("goldfile.txt", "w", encoding="utf8") as fg_out:
    fg_out.write("\n".join(gold_segs[:n]) + "\n")

with open("testfile.txt", "w", encoding="utf8") as fp_out:
    fp_out.write("\n".join(pred_segs[:n]) + "\n")

print("TR-GOLD 1-BEST NORM: goldfile.txt & testfile.txt hazır | n=", n)
