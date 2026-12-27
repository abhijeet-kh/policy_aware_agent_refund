import chromadb

col = chromadb.Client().create_collection("policy")
rules = [l.strip() for l in open("policy.md") if l.strip()]
col.add(ids=[r.split(":")[0] for r in rules], documents=rules)

def retrieve(query, k=4):
    res = col.query(query_texts=[query], n_results=k)
    return res["ids"][0], res["documents"][0]
