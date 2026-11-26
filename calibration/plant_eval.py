import json, os, random, sys, time, numpy as np
sys.path.insert(0, "/home/claude/aicheck"); import aicheck
random.seed(11)
sc = aicheck.OnnxScorer()
d = json.load(open("/home/claude/calib/scored.json")); fill = json.load(open("/home/claude/calib/fillers.json"))
pool = {"wiki": [r for r in d if r["group"] == "wikipedia_2022" and r["score"] < 0.05],
        "story": [r for r in d if r["group"] == "gutenberg" and r["score"] < 0.05]}
res = []; t0 = time.time()
for kind in ["wiki", "story"]:
    rows = [r for r in pool[kind] if len(aicheck.split_sentences(r["text"])) >= 5][:20]
    for r, f in zip(rows, fill[kind]):
        paras = r["text"].split("\n\n"); flat = []
        for pi, p in enumerate(paras):
            for s in aicheck.split_sentences(p): flat.append((pi, s))
        k = random.randint(1, len(flat) - 1)
        flat.insert(k, (flat[k - 1][0], f))
        text = "\n\n".join(" ".join(s for pi, s in flat if pi == q) for q in range(len(paras)))
        for m in ["loo", "window"]:
            out = sc.sentences(text, m)["sentences"]
            hit = [o for o in out if o["text"].strip() == f]
            if not hit: print("split mismatch", r["title"]); continue
            res.append({"kind": kind, "method": m, "n": len(out), "rank": hit[0]["rank"]})
print("sec", round(time.time() - t0))
json.dump(res, open("/home/claude/calib/plant_res.json","w"))
import pandas as pd
x = pd.DataFrame(res); x["top1"] = x["rank"] == 1; x["top3"] = x["rank"] <= 3
x["pct"] = 1 - (x["rank"] - 1) / (x["n"] - 1)
x["rand_top1"] = 1 / x["n"]; x["rand_top3"] = (3 / x["n"]).clip(upper=1)
print(x.groupby(["method", "kind"])[["n", "top1", "rand_top1", "top3", "rand_top3", "pct"]].mean().round(2))
print(x.groupby("method")[["top1", "rand_top1", "top3", "rand_top3", "pct"]].mean().round(2))
x.to_csv("/home/claude/calib/plant_eval.csv", index=False)
