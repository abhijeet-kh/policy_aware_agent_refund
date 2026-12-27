import agent as a

request = {"order_id": "A1", "message": "Unused, please refund"}

class BrokenModel:
    def invoke(self, prompt):
        raise RuntimeError("model down")

real_api, a.API = a.API, "http://127.0.0.1:9999"   # nothing listens here
out = a.agent.invoke(request)
print("API down:", out["outcome"], "|", out["decision"].reason)
assert out["outcome"] == "ask_human"

a.API, a.llm = real_api, BrokenModel()
out = a.agent.invoke(request)
print("Model down:", out["outcome"], "|", out["decision"].reason)
assert out["outcome"] == "ask_human"