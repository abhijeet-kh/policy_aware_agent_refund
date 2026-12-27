import requests
from agent import API, Decision, act

decision = Decision(action="refund", rule="R1", reason="test", claims_damage=False)
out = act({"order_id": "A1", "decision": decision})
paid = [r for r in requests.get(f"{API}/refunds").json() if r["order_id"] == "A1"]

print("outcome:", out["outcome"], "| refunds for A1:", len(paid))
assert out["outcome"] == "refund" and len(paid) == 1