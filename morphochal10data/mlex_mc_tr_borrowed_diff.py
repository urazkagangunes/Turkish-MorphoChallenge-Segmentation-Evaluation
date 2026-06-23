import os

MC_DIR = r"C:\Users\Asus\Desktop\Enhancing Turkish Word Segmentation A Focus on Borrowed Words and Invalid Morpheme\morphochal10data"

old_path  = os.path.join(MC_DIR, "mlex_mc_tr.norm.segmentation.tur")
new_path  = os.path.join(MC_DIR, "mlex_mc_tr.norm.borrowed.segmentation.tur")
gold_path = os.path.join(MC_DIR, "mc_gold_segmentation.txt")

# Gold yüzey morfem segmentasyonları (MC'den türettiğimiz)
with open(gold_path, encoding="utf8", errors="ignore") as fg:
    gold_segs = [line.rstrip("\n") for line in fg if line.strip()]

changed = []

with open(old_path, encoding="utf8") as f_old, \
     open(new_path, encoding="utf8") as f_new:

    for idx, (lo, ln) in enumerate(zip(f_old, f_new)):
        lo = lo.rstrip("\n")
        ln = ln.rstrip("\n")
        if not lo or not ln:
            continue

        parts_old = lo.split("\t", 1)
        parts_new = ln.split("\t", 1)
        if len(parts_old) != 2 or len(parts_new) != 2:
            continue

        w_old, seg_old = parts_old
        w_new, seg_new = parts_new

        # Güvenlik: kelime yüzeyleri aynı olmalı
        if w_old != w_new:
            continue

        # Borrowed heuristic ile değişen satırlar
        if seg_old != seg_new:
            gold_seg = gold_segs[idx] if idx < len(gold_segs) else ""
            changed.append((idx, w_old, gold_seg, seg_old, seg_new))

print(f"Toplam değişen (borrowed) satır: {len(changed)}")

print("\n=== DEĞİŞEN ÖRNEKLER (ilk 20) ===")
for i, (idx, w, gold_seg, seg_old, seg_new) in enumerate(changed[:20]):
    print(f"[{idx}] WORD: {w}")
    print(f"  GOLD:   {gold_seg}")
    print(f"  BEFORE: {seg_old}")
    print(f"  AFTER:  {seg_new}")
    print()
