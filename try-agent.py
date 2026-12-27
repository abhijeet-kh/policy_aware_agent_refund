from agent import agent

out = agent.invoke({"order_id": "A1", "message": "I have not used it, please refund"})
print(out["decision"])
print(out["outcome"])
