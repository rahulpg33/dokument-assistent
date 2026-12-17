"""Lesson 0.19: which embedding model finds the right German sentence more often?"""

import time

import ollama

MODELS = ["qwen3-embedding:0.6b", "bge-m3"]

texts = [
    "Die Kündigungsfrist beträgt drei Monate zum Ende der Laufzeit.",
    "Der Vertrag beginnt am 01.01.2026.",
    "Der Vertrag verlängert sich jeweils um 12 Monate.",
    "Die jährliche Pauschale beträgt 480,00 € zzgl. MwSt.",
    "Die Heizungsanlage wird einmal pro Jahr gewartet.",
    "Zahlbar bis 17.12.2026 ohne Abzug.",
    "Zwei Stück Toner schwarz zu je 89,00 €.",
    "Der Gesamtbetrag der Rechnung ist 550,97 €.",
]

# question -> number of the right sentence (the first one is 0)
questions = {
    "Wie komme ich aus dem Vertrag raus?": 0,
    "Was passiert, wenn ich nicht kündige?": 2,
    "Was kostet die Wartung im Jahr?": 3,
    "Wie oft kommt der Techniker?": 4,
    "Bis wann muss ich das Geld überweisen?": 5,
    "Wie viel muss ich für die Rechnung insgesamt bezahlen?": 7,
}


def distance(a: list[float], b: list[float]) -> float:
    return 1 - sum(x * y for x, y in zip(a, b, strict=True))


for model in MODELS:
    print("\nModel:", model)
    start = time.perf_counter()
    text_vectors = ollama.embed(model=model, input=texts).embeddings
    question_vectors = ollama.embed(model=model, input=list(questions)).embeddings
    seconds = time.perf_counter() - start

    places = []
    for (question, right), q in zip(questions.items(), question_vectors, strict=True):
        distances = [distance(q, t) for t in text_vectors]
        place = sorted(distances).index(distances[right]) + 1
        places.append(place)
        print("Place", place, "|", question)

    first = sum(p == 1 for p in places)
    top3 = sum(p <= 3 for p in places)
    print(f"First: {first}/{len(places)}, in the top 3: {top3}/{len(places)}, {seconds:.1f} s")
