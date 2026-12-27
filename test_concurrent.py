from concurrent.futures import ThreadPoolExecutor
import requests
import os

API = os.getenv("API_URL", "http://127.0.0.1:8000")

def send(key):
    return requests.post(f"{API}/refunds", json={"order_id": "A1"},
                         headers={"Idempotency-Key": key}, timeout=15).status_code

with ThreadPoolExecutor(2) as pool:
    codes = sorted(pool.map(send, ["first", "second"]))

paid = [r for r in requests.get(f"{API}/refunds").json() if r["order_id"] == "A1"]
print("status codes:", codes, "| refunds for A1:", len(paid))
assert codes == [200, 409] and len(paid) == 1