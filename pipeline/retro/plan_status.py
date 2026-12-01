# plan_status.py <status> <key> [<topic>]   sets data/retro_plan.json status for the issues of batch <key> (optionally only <topic>)
import json, os, sys
st, key, *topic = sys.argv[1:]
f = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data/retro_plan.json")
d = json.load(open(f))
order = {"todo": 0, "pool": 1, "done": 2}
n = 0
for i in d["issues"]:
    if i["key"] == key and (not topic or i["topic"] == topic[0]) and order[i["status"]] < order[st]:
        i["status"] = st; n += 1
open(f, "w").write(json.dumps(d, ensure_ascii=False, indent=1))
print(f"retro_plan: {n} issue(s) of {key} -> {st}")
