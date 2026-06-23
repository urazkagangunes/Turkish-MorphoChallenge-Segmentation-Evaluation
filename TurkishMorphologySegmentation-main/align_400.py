def load(path):
    d={}
    with open(path, encoding="utf8") as f:
        for line in f:
            line=line.rstrip("\n")
            if not line: continue
            w, seg = line.split("\t",1)
            d[w]=seg
    return d

pred = load(r".\data\data\Turkish\tr_mrfsr_output.txt")   # 400 satır
with open("pred.400.txt", "w", encoding="utf8") as p:
    for w, seg in pred.items():
        p.write(f"{w}\t{seg}\n")

gold = load(r".\data\data\Turkish\tr_gold.txt")           # 2000 satır

kept=0; missing=[]
with open("gold.400.txt", "w", encoding="utf8") as g:
    for w in pred:
        if w in gold:
            g.write(f"{w}\t{gold[w]}\n"); kept+=1
        else:
            missing.append(w)

print(f"Wrote gold.400.txt & pred.400.txt  | kept={kept}  missing_in_gold={len(missing)}")
if missing:
    open("missing_in_gold.txt","w",encoding="utf8").write("\n".join(missing))
