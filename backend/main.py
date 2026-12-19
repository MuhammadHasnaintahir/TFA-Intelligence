"""Read-only reporting demo. The model never generates or executes SQL."""
import os
import sqlite3
from pathlib import Path

import httpx
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
app = FastAPI(title="TFA Intelligence")


def report(filename):
    query = (ROOT / "database" / filename).read_text(encoding="utf-8")
    db = sqlite3.connect(":memory:")
    try:
        db.row_factory = sqlite3.Row
        db.execute("CREATE VIEW dual AS SELECT 1 AS dummy")
        return [dict(row) for row in db.execute(query)]
    finally:
        db.close()


@app.get("/api/dashboard")
def dashboard():
    items = report("demo.sql")
    vendors = report("purchases.sql")
    return dict(items=items, vendors=vendors,
                value=sum(i["stock_value"] for i in items),
                low=sum(i["shortage"] > 0 for i in items),
                spend=sum(v["spend"] for v in vendors),
                orders=sum(v["po_count"] for v in vendors))


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=400, pattern=r"\S")


def answer(q, data):
    q = q.casefold()
    roman = any(w in q.split() for w in ("hai", "kitna", "dikhao", "kam", "batao"))
    if any(w in q for w in ("vendor", "supplier", "purchase", "procurement", "khareed")):
        label = "Kul khareed" if roman else "Total purchases"
        return f"{label} PKR {data['spend']:,}. " + ", ".join(
            f"{v['vendor']} PKR {v['spend']:,}" for v in data["vendors"])
    if any(w in q for w in ("value", "qeemat", "worth")):
        label = "Stock ki qeemat" if roman else "Stock value"
        return f"{label} PKR {data['value']:,}."
    if any(w in q for w in ("stock", "inventory", "low", "reorder", "kam", "short")):
        label = "Minimum tak pohanchne ke liye chahiye" if roman else "Units needed to reach minimum"
        return label + " — " + ", ".join(
            f"{i['product']} +{i['shortage']}" for i in data["items"] if i["shortage"])
    if any(w in q for w in ("overview", "summary", "business")):
        return (f"Stock value PKR {data['value']:,}. {data['low']} items below minimum. "
                f"{data['orders']} purchase orders worth PKR {data['spend']:,}.")
    return "Try ‘Low stock’, ‘Stock value’, ‘Vendor spend’ or ‘Business overview’."


@app.post("/api/chat")
def chat(body: Question):
    fact = answer(body.question, dashboard())
    result = {"answer": fact, "mode": "Rules"}
    model = os.getenv("TFA_MODEL")
    if not model or fact.startswith("Try"):
        return result
    try:
        with httpx.Client(timeout=20, trust_env=False) as client:
            response = client.post("http://127.0.0.1:1234/v1/chat/completions", json={
                "model": model, "temperature": 0.1, "max_tokens": 120,
                "messages": [{"role": "user", "content":
                              "Give one practical follow-up action for this ERP report. "
                              "Avoid numbers or unsupported claims. " + fact}]})
            response.raise_for_status()
            note = response.json()["choices"][0]["message"]["content"]
            if isinstance(note, str) and note.strip():
                result.update(mode="Local AI", note=note.strip())
    except (httpx.HTTPError, KeyError, ValueError, IndexError, TypeError):
        result["mode"] = "Rules · model unavailable"
    return result


app.mount("/", StaticFiles(directory=ROOT / "frontend", html=True), name="web")
