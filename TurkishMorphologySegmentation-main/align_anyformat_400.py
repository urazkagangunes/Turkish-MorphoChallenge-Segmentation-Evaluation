from pathlib import Path

def read_any(path):
    rows=[]
    with open(path, encoding="utf8") as f:
        for line in f:
            s=line.rstrip("\n")
            if not s: 
                continue
            if "\t" in s:
                w, seg = s.split("\t",1)
            else:
                # tab yoksa: tüm satır segmentasyon; "kelime"yi segm'siz yüzey olarak üret
                seg = s
                w = seg.replace(" ", "").replace("'", "")
            rows.append((w, seg))
    return rows

pred_rows = read_any(r".\data\data\Turkish\tr_mrfsr_output.txt")   # 400 satır
gold_rows = read_any(r".\data\data\Turkish\tr_gold.txt")           # 2000 satır

N = len(pred_rows)
if len(gold_rows) < N:
    raise SystemExit(f"Gold ({len(gold_rows)}) < Pred ({N})! Gold yetmiyor.")

# Basit yaklaşım: gold'un ilk N satırıyla eşle (makaledeki 400 liste bizde yok)
gold_rows_N = gold_rows[:N]

with open("pred.400.txt", "w", encoding="utf8") as p, \
     open("gold.400.txt", "w", encoding="utf8") as g:
    for (w_pred, seg_pred), (w_gold, seg_gold) in zip(pred_rows, gold_rows_N):
        p.write(f"{w_pred}\t{seg_pred}\n")
        g.write(f"{w_gold}\t{seg_gold}\n")

print(f"Wrote pred.400.txt ({N}) and gold.400.txt ({N}).")
