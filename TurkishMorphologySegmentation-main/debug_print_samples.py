gold = open("goldfile.txt", encoding="utf8").read().splitlines()
pred = open("testfile.txt", encoding="utf8").read().splitlines()

print("n_gold", len(gold), "n_pred", len(pred))
print("--- örnek 5 satır ---")
for i in range(5):
    print("G:", gold[i])
    print("P:", pred[i])
    print()
