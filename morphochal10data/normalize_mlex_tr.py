inp  = "mlex_mc_tr.segmentation.tur"
outp = "mlex_mc_tr.norm.segmentation.tur"

mapping = str.maketrans({
    "C": "ç",
    "G": "ğ",
    "I": "ı",
    "O": "ö",
    "S": "ş",
    "U": "ü",

    # archi-vocal → yaklaşık yüzey
    "A": "a",
    "H": "ı",

    # güvenlik için bazı büyük harf konsonlar
    "Y": "y",
    "D": "d",
    "M": "m",
    "N": "n",
})

def normalize_seg(seg: str) -> str:
    return seg.translate(mapping)

with open(inp, encoding="utf8") as f_in, open(outp, "w", encoding="utf8") as f_out:
    for line in f_in:
        line = line.rstrip("\n")
        if not line:
            continue
        parts = line.split("\t", 1)
        if len(parts) != 2:
            continue
        w, seg = parts
        seg_norm = normalize_seg(seg)
        f_out.write(f"{w}\t{seg_norm}\n")

print("wrote", outp)
