import sys, unicodedata, re

def norm_surface_from_seg(seg: str) -> str:
    s = seg.replace(" ", "").replace("'", "")
    s = unicodedata.normalize("NFKC", s).casefold()
    # birleşik nokta vb. gibi kombine işaretleri temizle
    s = ''.join(ch for ch in unicodedata.normalize("NFD", s) if unicodedata.category(ch) != "Mn")
    # sadece harfleri bırak (Türkçe harfler dahil)
    s = re.sub(r"[^a-zçğıöşü]", "", s)
    return s

def parse_any(path: str):
    rows=[]
    with open(path, encoding="utf8") as f:
        for line in f:
            s=line.rstrip("\n")
            if not s: 
                continue
            if "\t" in s:
                _, seg = s.split("\t",1)
            else:
                seg = s
            surf = norm_surface_from_seg(seg)
            rows.append((surf, seg))
    return rows

pred_path = r".\data\data\Turkish\tr_mrfsr_output.txt"   # 400 satır (pred)
gold_path = r".\data\data\Turkish\tr_gold.txt"           # 2000 satır (gold)

pred_rows = parse_any(pred_path)
gold_rows = parse_any(gold_path)

gold_map = {}
for surf, seg in gold_rows:
    gold_map.setdefault(surf, seg)

matched = []
for surf, seg_pred in pred_rows:
    if surf in gold_map:
        matched.append((surf, seg_pred, gold_map[surf]))

print(f"pred rows: {len(pred_rows)} | gold rows: {len(gold_rows)} | matched: {len(matched)}")

with open("pred.match.txt","w",encoding="utf8") as p, open("gold.match.txt","w",encoding="utf8") as g:
    for surf, seg_pred, seg_gold in matched:
        p.write(f"{surf}\t{seg_pred}\n")
        g.write(f"{surf}\t{seg_gold}\n")
