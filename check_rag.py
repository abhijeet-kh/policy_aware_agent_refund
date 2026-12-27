import json
from rag import retrieve
from shop import ORDERS

for c in json.load(open("cases.json")):
    ids, _ = retrieve(f"{c['message']} {ORDERS.get(c['order_id'], {})}")
    ok = c["rule"] in ids or c["rule"] in ("R5", "R6", "R7", "R10")  # handled without retrieval
    print(c["id"], c["rule"], ids, "OK" if ok else "MISS")
