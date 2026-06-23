import io

# MorphoChallenge harf → Türkçe yüzey harf
mapping = str.maketrans({
    "C": "ç",
    "G": "ğ",
    "I": "ı",
    "O": "ö",
    "S": "ş",
    "U": "ü",
})

def mc2tr(s: str) -> str:
    return s.translate(mapping)

inp  = "goldstd_combined.segmentation.tur"
out_surf = "mc_gold_surfaces.txt"      # MorphoLex girdi (kelime listesi)
out_seg  = "mc_gold_segmentation.txt"  # gold yüzey morfem segmentasyonu (space-separated)

n = 0
with open(inp, encoding="utf8", errors="ignore") as f_in, \
     open(out_surf, "w", encoding="utf8") as f_surf, \
     open(out_seg,  "w", encoding="utf8") as f_seg:

    for line in f_in:
        line = line.rstrip("\n")
        if not line:
            continue
        parts = line.split("\t", 1)
        if len(parts) != 2:
            continue

        w_mc, seg_mc = parts

        # Yüzey kelimeyi TR’ye çevir
        w_tr = mc2tr(w_mc)

        # Yalnızca ilk analiz (ilk virgüle kadar) → 1-best gold
        seg_first = seg_mc.split(",", 1)[0]

        # Örn: "CIk:CIk amIyor:+NEG_yama_TNS_YOR um:+PER1S"
        tokens = [t for t in seg_first.split() if t]

        surfaces = []
        for t in tokens:
            stem = t.split(":", 1)[0]  # "CIk:CIk" → "CIk"
            surfaces.append(mc2tr(stem))

        if not surfaces:
            surfaces = [w_tr]

        f_surf.write(w_tr + "\n")
        f_seg.write(" ".join(surfaces) + "\n")
        n += 1

print("wrote", out_surf, "ve", out_seg, "satır sayısı:", n)
