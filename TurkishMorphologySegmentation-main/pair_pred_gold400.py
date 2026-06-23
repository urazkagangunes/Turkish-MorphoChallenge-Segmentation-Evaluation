surfs = [s.rstrip("\n") for s in open("gold_surfaces_400.txt", encoding="utf8")]
segs  = [s.rstrip("\n") for s in open("pred_on_gold_400.txt", encoding="utf8") if s.strip()]
n = min(len(surfs), len(segs))
with open("pred_on_gold_400.tab.txt","w",encoding="utf8") as out:
    for i in range(n):
        out.write(f"{surfs[i]}\t{segs[i]}\n")
print(f"paired {n} lines -> pred_on_gold_400.tab.txt")
