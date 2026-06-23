import os, unicodedata

root_turkseg = r"C:\Users\Asus\Desktop\Enhancing Turkish Word Segmentation A Focus on Borrowed Words and Invalid Morpheme\TurkishMorphologySegmentation-main"

seg_in  = "mlex_wordlist.segmentation.tur"
seg_out = "mlex_wordlist.borrowed.segmentation.tur"
loan_path = os.path.join(root_turkseg, r"data\data\Turkish\tr_loanwords.txt")

def norm(s):
    return unicodedata.normalize("NFKC", s).lower().strip()

loan = set()
with open(loan_path, encoding="utf8") as f:
    for w in f:
        w = w.strip()
        if w:
            loan.add(norm(w))

changed = 0
out_lines = []

with open(seg_in, encoding="utf8") as f:
    for line in f:
        line = line.rstrip("\n")
        if not line:
            continue
        w, seg = line.split("\t", 1)
        if norm(w) in loan:
            out_lines.append(f"{w}\t{w}")
            changed += 1
        else:
            out_lines.append(line)

with open(seg_out, "w", encoding="utf8") as f:
    f.write("\n".join(out_lines) + "\n")

print(f"Borrowed changed {changed}/{len(out_lines)} satır -> {seg_out}")
