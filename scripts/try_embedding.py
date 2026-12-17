"""Lesson 0.18: turn real German sentences into vectors and compare them."""

import ollama

MODEL = "qwen3-embedding:0.6b"

question = "Wie kann ich den Vertrag beenden?"
texts = [
    "Wir liefern das Druckerpapier am Montag.",
    "Die Kündigungsfrist beträgt drei Monate.",
    "Die Rechnung ist bis zum 17.12.2026 zu zahlen.",
]


def distance(a: list[float], b: list[float]) -> float:
    return 1 - sum(x * y for x, y in zip(a, b, strict=True))


print("Model:", MODEL)
response = ollama.embed(model=MODEL, input=[question] + texts)
question_vector = response.embeddings[0]
text_vectors = response.embeddings[1:]

print("Numbers per vector:", len(question_vector))
print("The first 5:", [round(x, 3) for x in question_vector[:5]])
print("Question:", question)

results = [(distance(question_vector, v), t) for v, t in zip(text_vectors, texts, strict=True)]
for d, t in sorted(results):
    print(round(d, 3), t)
