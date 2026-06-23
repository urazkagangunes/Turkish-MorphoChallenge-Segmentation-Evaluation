# gold -> gold_surfaces.txt (kelime yüzeyi, seg boşlukları kaldırılarak)
with open(r".\data\data\Turkish\tr_gold.txt",encoding="utf8") as f, \
     open("gold_surfaces.txt","w",encoding="utf8") as out:
    for line in f:
        line=line.rstrip("\n")
        if not line: continue
        if "\t" in line:
            _, seg = line.split("\t",1)
        else:
            seg = line
        surface = seg.replace(" ","").replace("'","")
        out.write(surface+"\n")
print("wrote gold_surfaces.txt")
