import sys

def extract_seg(path):
    segs=[]
    with open(path, encoding="utf8") as f:
        for line in f:
            s=line.rstrip("\n")
            if not s: continue
            segs.append(s.split("\t",1)[1] if "\t" in s else s)
    return segs

g = extract_seg("gold.match.txt")
p = extract_seg("pred.match.txt")

n = min(len(g), len(p))
open("goldfile.txt","w",encoding="utf8").write("\n".join(g[:n])+"\n")
open("testfile.txt","w",encoding="utf8").write("\n".join(p[:n])+"\n")
print(f"wrote goldfile.txt & testfile.txt with {n} lines")
