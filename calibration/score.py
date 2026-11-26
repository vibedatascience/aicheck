import json, re, sys, os
os.environ["AICHECK_BACKEND"]="onnx"
sys.path.insert(0,"/home/claude/aicheck"); import aicheck
sc=aicheck.OnnxScorer(); rows=[]
for f,lab in [("human_wiki.json",0),("human_gutenberg.json",0)]:
    for r in json.load(open(f)): rows.append({"label":lab,"group":r["source"],"title":r["title"],"text":r["text"]})
for f in ["ai_wiki.txt","ai_other.txt"]:
    for blk in open(f).read().split("=== ")[1:]:
        head,_,body=blk.partition("\n"); style,_,topic=head.partition(" | ")
        rows.append({"label":1,"group":"ai_"+style.strip(),"title":topic.strip(),"text":body.strip()})
for i,f in enumerate(["r0","r1","r2","r3"]):
    rows.append({"label":1,"group":"ai_claude_reply","title":f,"text":open(f"{f}.txt" if f=="r0" else f"/tmp/mine/{f}.txt").read()})
for r in rows:
    r["words"]=aicheck.count_words(aicheck.clean_text(r["text"])); r["score"]=round(sc._score(r["text"])[0],4)
json.dump(rows,open("scored.json","w"),indent=1); print(len(rows))
