import unicodedata, re

def norm(s):
    s = unicodedata.normalize("NFKC", s).casefold()
    s = ''.join(ch for ch in unicodedata.normalize("NFD", s) if unicodedata.category(ch)!="Mn")
    s = re.sub(r"[^a-zçğıöşü]", "", s)
    return s

loan=set()
with open(r".\data\data\Turkish\tr_loanwords.txt", encoding="utf8") as f:
    for w in f:
        w=w.strip()
        if w: loan.add(norm(w))

changed=0; total=0
with open("pred.match.txt","r",encoding="utf8") as inp, open("pred.borrowed.match.txt","w",encoding="utf8") as out:
    for line in inp:
        w, seg = line.rstrip("\n").split("\t",1)
        total+=1
        if norm(w) in loan:
            out.write(f"{w}\t{w}\n"); changed+=1   # borrowed ise tek morfem
        else:
            out.write(line)
print(f"borrowed changed {changed}/{total}")
