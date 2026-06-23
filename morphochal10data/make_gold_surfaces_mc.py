import io

inp  = "goldstd_combined.segmentation.tur"
outp = "gold_surfaces_mc.txt"

with open(inp, encoding="utf8", errors="ignore") as f_in, open(outp, "w", encoding="utf8") as f_out:
    for line in f_in:
        line = line.rstrip("\n")
        if not line:
            continue
        parts = line.split("\t", 1)
        if len(parts) != 2:
            continue
        w, seg = parts
        f_out.write(w + "\n")

print("wrote", outp)
