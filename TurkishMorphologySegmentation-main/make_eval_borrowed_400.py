# borrowed varyantını evaluation.py’ye ver
g = [line.rstrip("\n").split("\t",1)[1] for i,line in enumerate(open(r".\data\data\Turkish\tr_gold.txt",encoding="utf8")) if i<400]
p = [line.rstrip("\n").split("\t",1)[1] for line in open("pred_on_gold_400.borrowed.tab.txt",encoding="utf8")]
n=min(len(g),len(p))
open("goldfile.txt","w",encoding="utf8").write("\n".join(g[:n])+"\n")
open("testfile.txt","w",encoding="utf8").write("\n".join(p[:n])+"\n")
