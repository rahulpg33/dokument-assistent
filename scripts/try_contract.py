"""Lesson 0.16: the LLM fills in the form for a contract."""

import json
import time
from datetime import datetime
from pathlib import Path

import ollama
from pydantic import BaseModel


class Contract(BaseModel):
    parties: list[str]
    start_date: str
    term_months: int
    notice_period_months: int


def to_iso(german_date: str) -> str:
    return datetime.strptime(german_date, "%d.%m.%Y").date().isoformat()


text = Path("samples/vertrag_01.txt").read_text(encoding="utf-8")
prompt = "Lies diesen Vertrag und fülle das Formular aus. Schreibe jedes Datum genau so, wie es im Dokument steht."

start = time.perf_counter()
response = ollama.chat(
    model="qwen3.5:4b",
    messages=[{"role": "user", "content": f"{prompt}\n\n{text}"}],
    format=Contract.model_json_schema(),
    think=False,
    options={"temperature": 0},
)
seconds = time.perf_counter() - start

contract = Contract.model_validate_json(response.message.content)
print(contract.model_dump_json(indent=2))
print(f"Time: {seconds:.1f} s")

expected = json.loads(Path("samples/vertrag_01.json").read_text(encoding="utf-8"))
actual = contract.model_dump(mode="json")
actual["start_date"] = to_iso(actual["start_date"])

correct = 0
for field, right_value in expected.items():
    if actual[field] == right_value:
        correct += 1
        print("OK   ", field)
    else:
        print("WRONG", field, "| model:", actual[field], "| correct:", right_value)

print(f"{correct}/{len(expected)} fields correct")
