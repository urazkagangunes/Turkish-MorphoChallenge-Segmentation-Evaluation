import unicodedata
def norm(s): return unicodedata.normalize("NFKC", s).lower().strip()

loan=set()
with open(r".\data\data\Turkish\tr_loanwords.txt",encoding="utf8") as f:
    for w in f:
        w=w.strip()
        if w: loan.add(norm(w))

changed=0; out=[]
for line in open("pred_on_gold_400.tab.txt",encoding="utf8"):
    w, seg = line.rstrip("\n").split("\t",1)
    if norm(w) in loan:
        out.append(f"{w}\t{w}")
        changed+=1
    else:
        out.append(f"{w}\t{seg}")
open("pred_on_gold_400.borrowed.tab.txt","w",encoding="utf8").write("\n".join(out)+"\n")
print(f"borrowed changed {changed}/{len(out)}")
