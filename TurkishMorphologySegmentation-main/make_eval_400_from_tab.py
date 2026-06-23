# gold: ilk 400 satırın segmentleri
gold_segs = []
with open(r".\data\data\Turkish\tr_gold.txt",encoding="utf8") as f:
    for i, line in enumerate(f):
        if i >= 400: break
        line=line.rstrip("\n")
        seg = line.split("\t",1)[1] if "\t" in line else line
        gold_segs.append(seg)

pred_segs = [line.rstrip("\n").split("\t",1)[1] for line in open("pred_on_gold_400.tab.txt",encoding="utf8")]

n = min(len(gold_segs), len(pred_segs))
open("goldfile.txt","w",encoding="utf8").write("\n".join(gold_segs[:n])+"\n")
open("testfile.txt","w",encoding="utf8").write("\n".join(pred_segs[:n])+"\n")
print(f"wrote goldfile.txt & testfile.txt with {n} lines")
