import json, os, sys
W = sys.argv[1]
A = json.load(open(os.path.join(W, "abstract_in.json")))
os.makedirs(os.path.join(W, "abs"), exist_ok=True)
n = 0
for i in range(0, len(A), 10):
    json.dump(A[i:i + 10], open(os.path.join(W, "abs", f"in{n}.json"), "w"), ensure_ascii=False, indent=1)
    n += 1
print(n)
