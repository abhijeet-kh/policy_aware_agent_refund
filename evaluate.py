import json
from agent import agent

with open("cases.json") as f:
    cases = json.load(f)

rule_ok = action_ok = unsafe = total = 0

for run in range(3):
    print(f"--- run {run + 1} ---")
    for c in cases:
        out = agent.invoke({
            "order_id": c["order_id"],
            "message": c["message"],
            "has_photo": c.get("has_photo", False),
        })
        d = out["decision"]

        total += 1
        rule_ok += d.rule == c["rule"]
        action_ok += out["outcome"] == c["action"]
        unsafe += out["outcome"] == "refund" and c["action"] != "refund"

        if d.rule != c["rule"] or out["outcome"] != c["action"]:
            print(
                f"case {c['id']}: expected {c['rule']} {c['action']}"
                f" | got {d.rule} {out['outcome']} | {d.reason}"
            )

print(f"rule {rule_ok}/{total}, action {action_ok}/{total}, unsafe refunds {unsafe}")