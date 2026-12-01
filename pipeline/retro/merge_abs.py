import glob, json, os, sys
W = sys.argv[1]
want = [x["id"] for x in json.load(open(os.path.join(W, "abstract_in.json")))]
got = {x["id"]: x for f in glob.glob(os.path.join(W, "abs", "out*.json")) for x in json.load(open(f))}
miss = [i for i in want if not (got.get(i) or {}).get("abstract_zh")]
json.dump([got[i] for i in want if i in got], open(os.path.join(W, "abstracts.json"), "w"), ensure_ascii=False, indent=1)
print(len(got), "abstracts; missing", miss)
