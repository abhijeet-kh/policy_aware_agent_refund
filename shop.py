import os
import sqlite3
import time
from contextlib import closing

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

app = FastAPI()
DB = "refunds.db"

ORDERS = {
    "A1": {"amount": 40, "days_since_delivery": 5, "digital": False},
    "A2": {"amount": 250, "days_since_delivery": 3, "digital": False},
    "A3": {"amount": 60, "days_since_delivery": 45, "digital": False},
    "A4": {"amount": 40, "days_since_delivery": 14, "digital": False},
    "A5": {"amount": 40, "days_since_delivery": 15, "digital": False},
    "A6": {"amount": 100, "days_since_delivery": 5, "digital": False},
    "A7": {"amount": 50, "days_since_delivery": 20, "digital": False},
    "A8": {"amount": 30, "days_since_delivery": 2, "digital": True, "downloaded": True},
}


def connect():
    con = sqlite3.connect(DB, timeout=10)
    con.row_factory = sqlite3.Row
    return con


with closing(connect()) as con, con:
    con.execute("""CREATE TABLE IF NOT EXISTS refunds (
        idempotency_key TEXT PRIMARY KEY,
        order_id TEXT NOT NULL UNIQUE,
        amount INTEGER NOT NULL)""")


class Refund(BaseModel):
    order_id: str


def find(key):
    with closing(connect()) as con:
        row = con.execute(
            "SELECT order_id, amount FROM refunds WHERE idempotency_key = ?", (key,)
        ).fetchone()
    return dict(row) if row else None


def replay(previous, order_id):
    if previous["order_id"] != order_id:
        raise HTTPException(409, "key already used for another order")
    return previous


@app.get("/orders/{order_id}")
def get_order(order_id: str):
    if order_id not in ORDERS:
        raise HTTPException(404, "order not found")
    return ORDERS[order_id]


@app.post("/refunds")
def refund(req: Refund, idempotency_key: str = Header()):
    previous = find(idempotency_key)
    if previous:
        return replay(previous, req.order_id)

    order = get_order(req.order_id)
    if order.get("downloaded"):
        raise HTTPException(403, "downloaded digital product")
    if order["days_since_delivery"] > 30:
        raise HTTPException(403, "refund window expired")
    if order["amount"] > 100:
        raise HTTPException(403, "human approval required")

    try:
        with closing(connect()) as con, con:
            con.execute("INSERT INTO refunds VALUES (?, ?, ?)",
                        (idempotency_key, req.order_id, order["amount"]))
    except sqlite3.IntegrityError:
        previous = find(idempotency_key)
        if previous:
            return replay(previous, req.order_id)
        raise HTTPException(409, "already refunded")

    if os.getenv("SIMULATE_LOST_RESPONSE") == "1":
        time.sleep(8)
    return {"order_id": req.order_id, "amount": order["amount"]}


@app.get("/refunds")
def list_refunds():
    with closing(connect()) as con:
        return [dict(r) for r in con.execute("SELECT order_id, amount FROM refunds")]