import random

gold = open("goldfile.txt", encoding="utf8").read().splitlines()
pred = open("testfile.txt", encoding="utf8").read().splitlines()

assert len(gold) == len(pred)
n = len(gold)
print("n =", n)

correct_idxs = [i for i in range(n) if gold[i] == pred[i]]
wrong_idxs   = [i for i in range(n) if gold[i] != pred[i]]

print(f"correct: {len(correct_idxs)}, wrong: {len(wrong_idxs)}")

# Birkaç örnek seç (örn. 5 doğru, 5 yanlış)
print("\n=== ÖRNEK DOĞRU EŞLEŞMELER ===")
for i in correct_idxs[:5]:
    print(f"[{i}] GOLD: {gold[i]}")
    print(f"    PRED: {pred[i]}")
    print()

print("\n=== ÖRNEK YANLIŞ EŞLEŞMELER ===")
for i in wrong_idxs[:5]:
    print(f"[{i}] GOLD: {gold[i]}")
    print(f"    PRED: {pred[i]}")
    print()
