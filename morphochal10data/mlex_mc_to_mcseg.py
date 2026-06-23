import io

inp  = "mlex_mc_raw.tab"
outp = "mlex_mc.segmentation.tur"

with open(inp, encoding="utf8") as f_in, open(outp, "w", encoding="utf8") as f_out:
    for line in f_in:
        line = line.rstrip("\n")
        if not line:
            continue
        parts = line.split("\t", 1)
        if len(parts) != 2:
            continue
        w, seg = parts
        seg = seg.replace("+PUNC", "")
        seg = seg.replace("+", " ").strip()
        f_out.write(f"{w}\t{seg}\n")

print("wrote", outp)
