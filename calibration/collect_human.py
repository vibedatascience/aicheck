import json, random, re, pyarrow.parquet as pq
from huggingface_hub import hf_hub_download
random.seed(7)
def passage(paras, lo=120, hi=300):
    text=""
    for p in paras:
        if len((text+" "+p).split())>hi: break
        text=(text+"\n\n"+p).strip()
    return text if len(text.split())>=lo else None
# Wikipedia 2022-03-01 dump
f=hf_hub_download("legacy-datasets/wikipedia","data/20220301.en/train-00030-of-00041.parquet",repo_type="dataset")
pf=pq.ParquetFile(f); rg=pf.read_row_groups(random.sample(range(pf.num_row_groups),min(4,pf.num_row_groups)),columns=["title","text"]).to_pylist()
random.shuffle(rg); wiki=[]
for r in rg:
    paras=[p.strip() for p in r["text"].split("\n") if len(p.split())>25]
    t=passage(paras)
    if t and not r["title"].startswith("List of"): wiki.append({"source":"wikipedia_2022","title":r["title"],"text":t})
    if len(wiki)>=60: break
# Gutenberg
f=hf_hub_download("manu/project_gutenberg","data/en-00000-of-00052-7cda8f63c262acf8.parquet",repo_type="dataset")
pf=pq.ParquetFile(f); print(pf.schema_arrow.names)
books=pf.read(columns=["id","text"]).to_pylist(); random.shuffle(books); gut=[]
for b in books:
    txt=b["text"]
    m=re.search(r"\*\*\* ?START OF.*?\*\*\*",txt); e=re.search(r"\*\*\* ?END OF",txt)
    body=txt[m.end() if m else 0: e.start() if e else len(txt)]
    paras=[re.sub(r"\s+"," ",p).strip() for p in re.split(r"\n\s*\n",body)]
    paras=[p for p in paras if len(p.split())>30 and not p.isupper() and "gutenberg" not in p.lower()]
    if len(paras)<20: continue
    start=random.randint(len(paras)//5, len(paras)*4//5-1)
    t=passage(paras[start:start+6], 150, 300)
    if t: gut.append({"source":"gutenberg","title":str(b["id"]),"text":t})
    if len(gut)>=60: break
json.dump(wiki,open("human_wiki.json","w"),indent=1); json.dump(gut,open("human_gutenberg.json","w"),indent=1)
print(len(wiki),len(gut)); print([w["title"] for w in wiki][:60])
print(gut[0]["text"][:400]); print(gut[1]["text"][:300])
