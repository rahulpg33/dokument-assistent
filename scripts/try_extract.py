"""Lesson 0.13: the LLM fills in a fixed form."""

import json
import time
from datetime import datetime
from pathlib import Path

import ollama
from pydantic import BaseModel


class Invoice(BaseModel):
    invoice_number: str
    invoice_date: str
    supplier: str
    net: float
    vat: float
    gross: float
    due_date: str


def to_iso(german_date: str) -> str:
    return datetime.strptime(german_date, "%d.%m.%Y").date().isoformat()


text = Path("samples/rechnung_01.txt").read_text(encoding="utf-8")
prompt = "Lies diese Rechnung und fülle das Formular aus. Schreibe jedes Datum genau so, wie es im Dokument steht."

start = time.perf_counter()
response = ollama.chat(
    model="qwen3.5:4b",
    messages=[{"role": "user", "content": f"{prompt}\n\n{text}"}],
    format=Invoice.model_json_schema(),
    think=False,
    options={"temperature": 0},
)
seconds = time.perf_counter() - start

invoice = Invoice.model_validate_json(response.message.content)
print(invoice.model_dump_json(indent=2))
print(f"Time: {seconds:.1f} s")

expected = json.loads(Path("samples/rechnung_01.json").read_text(encoding="utf-8"))
actual = invoice.model_dump(mode="json")
actual["invoice_date"] = to_iso(actual["invoice_date"])
actual["due_date"] = to_iso(actual["due_date"])

correct = 0
for field, right_value in expected.items():
    if actual[field] == right_value:
        correct += 1
        print("OK   ", field)
    else:
        print("WRONG", field, "| model:", actual[field], "| correct:", right_value)

print(f"{correct}/{len(expected)} fields correct")
