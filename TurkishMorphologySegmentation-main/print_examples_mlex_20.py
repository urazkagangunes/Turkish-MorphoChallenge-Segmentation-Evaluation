gold = open("goldfile.txt", encoding="utf8").read().splitlines()
pred = open("testfile.txt", encoding="utf8").read().splitlines()

n = min(len(gold), len(pred))
gold = gold[:n]
pred = pred[:n]

correct_idxs = []
wrong_idxs   = []

for i, (g, p) in enumerate(zip(gold, pred)):
    if g == p:
        correct_idxs.append(i)
    else:
        wrong_idxs.append(i)

print("n =", n)
print("correct:", len(correct_idxs), ", wrong:", len(wrong_idxs))
print()

# Kaç tane göstereceğiz
K = 20

print("=== ÖRNEK DOĞRU EŞLEŞMELER ===")
for idx in correct_idxs[:K]:
    print(f"[{idx}] GOLD: {gold[idx]}")
    print(f"    PRED: {pred[idx]}")
    print()

print("\n=== ÖRNEK YANLIŞ EŞLEŞMELER ===")
for idx in wrong_idxs[:K]:
    print(f"[{idx}] GOLD: {gold[idx]}")
    print(f"    PRED: {pred[idx]}")
    print()
