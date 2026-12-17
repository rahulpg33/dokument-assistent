# dokument-assistent: Learning Log

A running record of what I built, why, what went wrong and what I measured.
Updated after every step. Every number in here comes from a run I actually did; estimates are labelled as estimates.

**Author:** Rahul Girijan · **Started:** 16 Dec 2026 · **Last updated:** 17 Dec 2026

Basics I already learned (WSL2, Docker, Ollama, uv, Git, FastAPI, JWT, CI, evals) are explained in the
[shopfloor-agent learning log](https://github.com/rahulpg33/shopfloor-agent/blob/main/docs/learning-log.md).
Here they only get a short reminder.

---

## Contents

1. [The project in one page](#1-the-project-in-one-page)
2. [My machine](#2-my-machine)
3. [M0: Setup and decisions](#3-m0-setup-and-decisions)
   - [0.0 What are we building?](#00-what-are-we-building-16-dec-2026)
   - [Decision: comparing my plan with a ChatGPT review](#decision-comparing-my-plan-with-a-chatgpt-review-16-dec-2026)
   - [0.1 GitHub repo and clone](#01-github-repo-and-clone-16-dec-2026)
   - [0.2 Python project with uv](#02-python-project-with-uv-16-dec-2026)
   - [0.3 One line in .gitignore](#03-one-line-in-gitignore-17-dec-2026)
   - [0.4 What is pgvector?](#04-what-is-pgvector-17-dec-2026)
   - [0.5 The settings file .env](#05-the-settings-file-env-17-dec-2026)
   - [0.6 The Docker Compose file](#06-the-docker-compose-file-17-dec-2026)
   - [0.7 Turn on pgvector and start the database](#07-turn-on-pgvector-and-start-the-database-17-dec-2026)
   - [0.8 First search with vectors](#08-first-search-with-vectors-17-dec-2026)
   - [0.9 The first synthetic invoice](#09-the-first-synthetic-invoice-17-dec-2026)
   - [0.10 The answer key](#010-the-answer-key-17-dec-2026)
   - [0.11 The first contract](#011-the-first-contract-17-dec-2026)
   - [0.12 Ask the LLM by hand](#012-ask-the-llm-by-hand-17-dec-2026)
   - [0.13 The LLM fills in a fixed form](#013-the-llm-fills-in-a-fixed-form-17-dec-2026)
   - [0.14 Compare with the answer key in code](#014-compare-with-the-answer-key-in-code-17-dec-2026)
   - [0.15 Fix the dates](#015-fix-the-dates-17-dec-2026)
   - [0.16 The same test with the contract](#016-the-same-test-with-the-contract-17-dec-2026)
   - [0.17 Choose the LLM](#017-choose-the-llm-17-dec-2026)
   - [0.18 Real vectors from an embedding model](#018-real-vectors-from-an-embedding-model-17-dec-2026)
   - [0.19 Compare two embedding models](#019-compare-two-embedding-models-17-dec-2026)
   - [0.20 Top 3 and choosing the embedding model](#020-top-3-and-choosing-the-embedding-model-17-dec-2026)
4. [Tool choices](#4-tool-choices-why-this-tool-and-not-another)
5. [Measurements](#5-measurements)
6. [Problems I hit and how I fixed them](#6-problems-i-hit-and-how-i-fixed-them)
7. [Command cheat sheet](#7-command-cheat-sheet)
8. [Glossary](#8-glossary)
9. [Interview talking points](#9-interview-talking-points)
10. [Roadmap and status](#10-roadmap-and-status)

---

## 1. The project in one page

**Problem:** small German offices receive many invoices (Rechnungen) and contracts (Verträge). People type the key data in
by hand and search through folders when a question comes up ("Wann kann ich den Wartungsvertrag kündigen?").

**What the tool should do (planned):** two jobs, running fully on my laptop so that no document leaves the company.

```
                  PDF
                   │  read the text
                   ▼
        ┌──────────┴──────────┐
   JOB 1: EXTRACT        JOB 2: ASK (RAG)
   LLM fills a form      cut text into chunks
        │                     │
   automatic checks      turn chunks into vectors
        │                     │
   a person corrects     find the matching chunks
        │                     │
   saved as data         answer + page + quote
```

**Core idea:** the LLM reads, the code checks, the person decides.

**Data rule:** only synthetic documents that we create ourselves. The repo is public, so a real invoice or contract
never goes into this folder.

---

## 2. My machine

Dell laptop, Intel i5-11320H, 16 GB RAM, no GPU, Windows 11; WSL2/Docker limited to 5 GB RAM + 4 GB swap.
From shopfloor-agent I know that `qwen3.5:4b` writes about 8–9.5 tokens/s here, so short LLM outputs matter.

---

## 3. M0: Setup and decisions

**Goal of M0:** repo, Python project, Postgres + pgvector, and an LLM + embedding model chosen by my own small German test.
**Status:** in progress.

### 0.0 What are we building? (16 Dec 2026)

**Which job for which question?**

| Question | Job | Why |
|---|---|---|
| "How much did we spend in March?" | 1: Extract | Needs exact numbers from a table |
| "What does the contract say about notice?" | 2: RAG | Needs a passage of text |

Rule to remember: **exact numbers → database; meaning of text → RAG.**

**Why code checks the sums:** 1.000 + 190 = 1.190 is exact maths. Code gets it right every time; an LLM can make mistakes.

**Pipeline, not agent:** in shopfloor-agent the model decides which tool to call. Here the steps are always the same and
fixed in my code, which makes them easier to test and more predictable. Same steps every time → pipeline;
steps depend on the question → agent.

### Decision: comparing my plan with a ChatGPT review (16 Dec 2026)

I asked ChatGPT to review the idea and compared its answer with my plan. Both recommend the same project.

| Topic | Decision | Reason |
|---|---|---|
| LLM | Stay local (Ollama), not OpenAI API | No cost, and documents stay in the company (DSGVO) |
| Frontend | Next.js + TypeScript, not Streamlit | TypeScript/React is a gap I want to close |
| RAG framework | Build it myself, no LangChain/LlamaIndex | I learn every part and can explain it |
| Document types | Invoices and contracts only | A third type is more work but teaches little new |

**Added to the plan** (estimated 8–10 extra hours):
1. Detect the document type automatically (M2)
2. Show the source page for every extracted field (M2, M6)
3. Say "not found in the documents" instead of inventing an answer (M4, M5)
4. Hybrid search = meaning + keywords, measured before/after (M5); first to drop if time gets short

**Not taken:** a "confidence 99 %" per field that the LLM gives itself. That number is unreliable. I show things that can be
checked instead: sum correct, field missing, value found on page X.

**Other plan changes:** the first 3–4 synthetic documents are already made in M0 (the model test needs them), and this
project's database will use port **5433**, because `shopfloor-db` uses 5432.

### 0.1 GitHub repo and clone (16 Dec 2026)

- Created the public repo `rahulpg33/dokument-assistent` on GitHub with a README, the Python `.gitignore` and the MIT license.
- Cloned it into the existing empty folder with `git clone <address> .`. The dot means "here"; without it, Git would create a
  second folder inside the first. It only works if the folder is empty.
- **Checked:** branch `main`, working tree clean, `origin` points to GitHub, first commit `30db2b6`.

### 0.2 Python project with uv (16 Dec 2026)

- `uv init --package --python 3.12` created `pyproject.toml`, `.python-version` and `src/dokument_assistent/`.
- `uv run dokument-assistent` created `.venv` and `uv.lock` and printed `Hello from dokument-assistent!` (uv 0.13.9, Python 3.12.16).
- `.gitignore`: added `last-output.txt`; `.venv`, `.env` and `last-output.txt` are confirmed as ignored.
- **The `lib/` trap:** GitHub's Python template ignores every folder called `lib`, which would also hide a Next.js `lib` folder
  in M6. `/lib/` with a leading slash only matches the main folder. This change was still missing after commit `1f4ff2a`
  and moved to step 0.3.
- **Checked:** commit `1f4ff2a` is on GitHub, working tree clean.

### 0.3 One line in .gitignore (17 Dec 2026)

- Changed line 17 from `lib/` to `/lib/`. A slash at the start means "only in the main folder".
- **Proof:** `git check-ignore -v frontend/lib/test.ts` shows no rule any more, while `.venv`, `.env` and `last-output.txt` are
  still ignored. No output from this command = the file is not ignored.

### 0.4 What is pgvector? (17 Dec 2026)

- **Problem:** normal search compares letters. "Wie kann ich den Vertrag beenden?" shares no important word with
  "Die Kündigungsfrist beträgt drei Monate", although it has the answer.
- **Embedding model:** turns a text into a list of numbers (a vector). Similar meaning → similar numbers.
- **pgvector:** an extension that teaches PostgreSQL to store vectors and find the nearest ones.
- **Who does what:** the embedding model creates the numbers, pgvector stores and compares them, the LLM writes the answer.
- **Distance:** small = similar meaning, large = different meaning.

### 0.5 The settings file .env (17 Dec 2026)

- `.env.example` shows which settings are needed (password = `change_me`) and goes to GitHub.
  `.env` has the real password and is never committed.
- **Port 5433** instead of 5432, because `shopfloor-db` already uses 5432. One port = one program.
- **Checked:** `.env.example` still has the placeholder, `.env` has its own password and is ignored by Git
  (the password was not displayed during the check).

### 0.6 The Docker Compose file (17 Dec 2026)

- `docker-compose.yml` describes one service, `db`. Same structure as in shopfloor-agent, with two real differences:
  - **Image** `pgvector/pgvector:0.8.7-pg18`: PostgreSQL 18 with pgvector already inside. The exact version is written down,
    so the project works the same way later.
  - **Port** `127.0.0.1:${POSTGRES_PORT}:5432`: ports are `my PC : container`; 5433 comes from `.env`, only my PC can connect.
- `docker compose config --quiet` checks the file without starting anything; no output = correct.
  Without `--quiet` it prints the whole configuration **including the real password**.
- **Checked:** the file is valid YAML and all settings are in the right place. The database is not started yet.

### 0.7 Turn on pgvector and start the database (17 Dec 2026)

- pgvector is inside the image but not switched on. `db/init/01_extensions.sql` does that with
  `CREATE EXTENSION IF NOT EXISTS vector;` (inside the database the extension is called `vector`).
- Files in `db/init` run **once, at the first start** of an empty database, so I wrote the file before starting.
- `docker compose up -d` downloaded the image and started the container.
- **Checked:** `dokument-db` is `healthy` on `127.0.0.1:5433`; `\dx` shows `vector` version **0.8.7**.
- Commit `65dbdc4` "Add PostgreSQL 18 with pgvector via Docker Compose" pushed; it contains no real password.

### 0.8 First search with vectors (17 Dec 2026)

- A `TEMP` table with made-up vectors of 2 numbers, typed at the database prompt (`dokument=#`). It disappears when I leave.
- `vector(2)` is a column type from pgvector; `<=>` is the cosine distance.

```sql
SELECT content, round((embedding <=> '[0.9, 0.1]')::numeric, 3) AS distance
FROM demo ORDER BY distance LIMIT 2;
```

- **Expected (calculated):** "Vertrag beenden" 0.009, "Rechnung bezahlen" 0.219, "Druckerpapier" 0.780 (left out by `LIMIT 2`).
- **Vector search = sort by distance and take the first few.** This is the "R" (retrieval) in RAG.

### 0.9 The first synthetic invoice (17 Dec 2026)

**Checked:** `samples/rechnung_01.txt` is complete, saved as UTF-8, and 463.00 + 87.97 = 550.97.

- **Why synthetic:** real invoices contain private data and the repo is public. With invented documents I also know the right answers.
- **Why a text file first:** the LLM only sees the text anyway; real PDFs come in M1.
- **Traps built into the invoice:**
  - three dates (invoice, delivery, due date) that must not be mixed up
  - two companies: the supplier is the sender, not the receiver
  - German numbers: `1.190,00` in German is `1190.00` for a computer; read the wrong way, 1.190 € becomes 1.19 €

### 0.10 The answer key (17 Dec 2026)

- `samples/rechnung_01.json` holds the correct values of the invoice: the **ground truth**, written by a person **before** the LLM
  is asked. Without it I could not score a model. A wrong answer key would give wrong scores.
- **Dates** as `YYYY-MM-DD` (nobody confuses day and month), **amounts** with a point and without the € sign (a computer can calculate).
- **JSON instead of YAML:** the LLM will answer in JSON, so the same format is easier to compare.
- **Checked:** valid JSON, all 7 values match the invoice, net + VAT = gross.

### 0.11 The first contract (17 Dec 2026)

- `samples/vertrag_01.txt` (a synthetic Wartungsvertrag) and its answer key `samples/vertrag_01.json`.
- **Contracts are harder than invoices:** an invoice has labels and numbers, a contract hides the facts in sentences.
- **Traps:** two dates (signed 15.12.2025, starts 01.01.2026), three durations (24-month term, 12-month renewal, 3-month notice),
  and a number written as a word ("drei").
- **Last day to cancel, worked out by hand:** start 01.01.2026 + 24 months → ends 31.12.2027; minus 3 months → notice must arrive
  by **30.09.2027**. Later the LLM reads the facts and the code does this calculation.
- **Checked:** both files are complete and all values match. Commit `16075bd` pushed.

### 0.12 Ask the LLM by hand (17 Dec 2026)

- `ollama run qwen3.5:4b --think=false --verbose`, then the invoice pasted between `"""` (several lines as one message), `/bye` to leave.
- **Why:** try it by hand first, then write the code. What to look at: are the values right, how are dates and amounts written,
  is there extra text around the JSON, how long does it take?
- I ran it, but did not write the result down, so there is **no measurement** here. From 0.13 on, a script saves the output.

### 0.13 The LLM fills in a fixed form (17 Dec 2026)

- `uv add ollama pydantic` (ollama 0.6.5, pydantic 2.14.4) and `scripts/try_extract.py`.
- **The form** is a Pydantic class with 7 typed fields. `format=Invoice.model_json_schema()` gives it to Ollama, `temperature: 0` makes
  the answer as consistent as possible, `model_validate_json` checks the types.
- **Result (one run, `qwen3.5:4b`, 30.3 s): 5 of 7 fields correct.** Number, supplier and all three amounts are right,
  **both dates are wrong**:

| Field | In the invoice | Model |
|---|---|---|
| `invoice_date` | 03.12.2026 | `0312-02-20` |
| `due_date` | 17.12.2026 | `1712-02-20` |

- **Likely cause (my reading, not proven):** the model starts with the German order (03, 12, ...), but the form forces
  `YYYY-MM-DD`, so the digits land in the wrong places.
- **The important lesson:** Pydantic accepted both dates, because the year 312 is a valid date. **Right shape ≠ right values.**

### 0.14 Compare with the answer key in code (17 Dec 2026)

- `scripts/try_extract.py` now loads `samples/rechnung_01.json` and compares field by field, instead of me comparing by eye.
- **Result (second run): 5/7 again, with exactly the same two wrong dates, 17.5 s** (first run: 30.3 s). The error repeats, so it
  is not bad luck. The second run was faster for one or both of these reasons (not measured separately):
  the model was already loaded, and Ollama can reuse its work when exactly the same prompt comes again. So 17.5 s is not a fair speed.
- **Measure first, then fix.** Otherwise I cannot tell whether a fix helped.
- `OK supplier` also proves that the `ü` is correct inside Python; only the PowerShell display is wrong (see Problems).

### 0.15 Fix the dates (17 Dec 2026)

**Result: 5/7 → 7/7 fields correct** (one run, 28.5 s). The code change was written by Claude at my request; I ran it.

- **Idea:** the model copies, the code converts. Before, the model had to find the date **and** rewrite it.
- The two date fields in the form are now text (`str`), and the prompt asks for dates exactly as written in the document.
- `to_iso()` turns `03.12.2026` into `2026-12-03` with `strptime(..., "%d.%m.%Y")`. A date that does not exist, like 31.02.2026,
  gives an error instead of being accepted quietly.
- **Honest limits:** one document and one run. I changed the field type and the prompt together, so I don't know which of the two
  helped more. The converter only understands `DD.MM.YYYY`; a date like "3. Dezember 2026" would still fail.
- Commit `d32ac17` pushed.

### 0.16 The same test with the contract (17 Dec 2026)

- `scripts/try_contract.py`: the same steps with a different form (`parties`, `start_date`, `term_months`, `notice_period_months`).
  New document type = new form; the rest stays the same.
- New types: `list[str]` (a list of texts) and `int` (a whole number, so "drei" must become 3).
- **Result (one run, `qwen3.5:4b`, 29.2 s): 4/4 fields correct.** It took the start date and not the signing date, the 3-month notice
  and not the 12-month renewal, and only the names of the parties without addresses.
- The two test scripts are almost the same code. That is fine for a test; M2 gets one clean version.

### 0.17 Choose the LLM (17 Dec 2026)

**Decision: `qwen3.5:4b` is our LLM for now.** The comparison with a second model moves to M3 (about 30 documents).

- **Reason:** it got all 11 fields right (invoice 7/7, contract 4/4), runs on my laptop and I know it from shopfloor-agent.
- **Why not compare now:** two documents are too few. If two models both get everything right, I learn almost nothing.
  Only compare models when the test is hard enough to show a difference.
- **Honest limit:** no other model has been measured yet, so I cannot say that Qwen is the best one.

**What I tried first:**

- Compare models on my own task, not by internet rankings. Planned challenger for M3: `ministral-3:3b` (Mistral, 3.0 GB, German on its
  official language list, Apache 2.0). Gemma 4 was left out because even its small version is bigger (from 4.6 GB).
- **Fair speed test:** run the invoice first (includes loading the model), then the contract. Only the contract time counts.
- **The test measured the wrong model:** the scripts still had `model="qwen3.5:4b"` fixed in the code, so the name I typed after the
  script was ignored without an error (see Problems). The results are valid for `qwen3.5:4b`: invoice 7/7 (31.5 s with loading),
  contract 4/4 (**14.0 s**).
- Commit `870124a` pushed.

### 0.18 Real vectors from an embedding model (17 Dec 2026)

- **Two models, two jobs:** the LLM writes text, the embedding model turns text into numbers.
- `ollama.embed(...)` gives one vector per sentence. Ollama returns vectors of length 1, so distance = 1 − (sum of the products);
  this is the same cosine distance as `<=>` in pgvector.
- **Result** (`qwen3-embedding:0.6b`, **1024 numbers** per vector), question "Wie kann ich den Vertrag beenden?":

| Distance | Sentence |
|---|---|
| 0.664 | Die Kündigungsfrist beträgt drei Monate. |
| 0.685 | Die Rechnung ist bis zum 17.12.2026 zu zahlen. |
| 0.861 | Wir liefern das Druckerpapier am Montag. |

- The right sentence came first although it does not contain the word "beenden". In search, the order counts, not the exact number.
- **But it was close:** only 0.021 between place 1 and place 2. One question is not enough to trust a model.

### 0.19 Compare two embedding models (17 Dec 2026)

- `scripts/compare_embeddings.py`: 8 German sentences, 6 questions with known answers, hard on purpose (often no shared word).
- **Result** (one run; "correct" = the right sentence is in first place):

| Model | Correct | Time |
|---|---|---|
| `qwen3-embedding:0.6b` | 3/6 | 1.9 s |
| `bge-m3` | **4/6** | 3.9 s |

- Both vectors have 1024 numbers. The times include loading the models, so they are no fair speed test.
- **The difference:** only `bge-m3` connected "Wie komme ich aus dem Vertrag raus?" with the Kündigungsfrist.
- **Both failed on the same two questions,** but found a related sentence each time: "wenn ich nicht kündige" → Kündigungsfrist
  instead of Verlängerung, "Was kostet die Wartung im Jahr?" → the sentence about yearly maintenance instead of the price.
- **Honest limits:** 6 questions, and the models differ in only one. `qwen3-embedding` also supports special instructions for
  questions, which I did not use.

### 0.20 Top 3 and choosing the embedding model (17 Dec 2026)

- **Idea:** RAG gives the LLM the best 3 to 5 texts, not only one. So the right text must be among the first few, not in place 1.
  This measure is called **hit rate at 3 (hit@3)**.
- **Result** (same 6 questions, one run):

| Model | In first place | In the top 3 | Worst place |
|---|---|---|---|
| `qwen3-embedding:0.6b` | 3/6 | 6/6 | 2 |
| `bge-m3` | **4/6** | 6/6 | 2 |

- **Decision: `bge-m3`.** It was at least as good on every question and better on one. The price: it is bigger (1.2 GB instead of 639 MB).
- **Honest limits:** 6 questions, 8 sentences. Top 3 out of 8 is easy; with hundreds of chunks it gets harder. I measure again in M5.

---

## 4. Tool choices: why this tool and not another?

One sentence per alternative. ✅ = what I use here.

**Starting a repo**
- ✅ **Create on GitHub, then clone**: simplest for a new project, `origin` is set automatically.
- **`git init` + `git remote add`**: better when the code already exists on my PC.

**Storing and searching vectors**
- ✅ **pgvector**: vectors live in the same PostgreSQL as the invoice data, so one database and normal SQL do both.
- **ChromaDB**: very quick to start in Python; better for prototypes without other data.
- **Qdrant**: a separate database built only for vectors; better for very large collections.

**Embedding models (local)**
- ✅ **`bge-m3`**: 4/6 in first place and 6/6 in the top 3 in my small German test; 1.2 GB.
- **`qwen3-embedding:0.6b`**: half the size, 3/6 and 6/6 in the same test; better when memory is very tight.
- **Cloud embeddings (e.g. OpenAI)**: no load on my laptop, but the document texts would leave the company.

**System design**
- ✅ **Pipeline**: fixed steps, predictable and easy to test.
- **Agent**: the model chooses the steps; better when they depend on the question.

---

## 5. Measurements

| Date | What | Result |
|---|---|---|
| 17 Dec 2026 | `qwen3.5:4b` fills the form for `rechnung_01` (one run, first version of the prompt) | 5/7 fields, both dates wrong, 30.3 s |
| 17 Dec 2026 | Same test, second run | 5/7 fields, same two errors, 17.5 s |
| 17 Dec 2026 | Dates copied as text by the model, converted by code (one run) | **7/7 fields**, 28.5 s |
| 17 Dec 2026 | `qwen3.5:4b` fills the contract form for `vertrag_01` (one run) | **4/4 fields**, 29.2 s |
| 17 Dec 2026 | `qwen3.5:4b`, invoice then contract (one run each) | 7/7 in 31.5 s (with loading) · 4/4 in **14.0 s** |
| 17 Dec 2026 | `qwen3-embedding:0.6b`, 1 question, 3 sentences | right sentence first, 0.664 vs. 0.685 |
| 17 Dec 2026 | 6 questions, 8 sentences, right one in first place | `qwen3-embedding:0.6b` 3/6 · `bge-m3` **4/6** |
| 17 Dec 2026 | Same test, right one in the top 3 | both 6/6 |

---

## 6. Problems I hit and how I fixed them

| Problem | Cause | Fix | Lesson |
|---|---|---|---|
| `uv run`: `TOML parse error at line 4, column 31` (16 Dec 2026) | I pasted the whole new line between the existing quotes, so it read `description = "description = "Local …""`. The second `"` closed the text too early | One key, one pair of quotes: `description = "Local assistant …"` | The error names the file, line and column; look there first. uv reads `pyproject.toml` before anything else, so nothing was created |
| The vector test from 0.8 was saved in `db/init/01_extensions.sql` (17 Dec 2026) | I typed the SQL into the file instead of the database prompt | `git restore db/init/01_extensions.sql`, then type it at `dokument=#` | Files in `db/init` are permanent setup and run only at the first start, so saving the test there does not run it. `git status` after a step shows unexpected changes |
| `samples/` was created inside `db/init/` (17 Dec 2026) | VS Code creates a new folder inside the folder that is selected at that moment | `move db\init\samples samples` | Click a file in the main folder (e.g. `README.md`) before creating a new folder |
| `Bürobedarf` shown as `Bⁿrobedarf` in PowerShell and `last-output.txt` (17 Dec 2026) | Encoding: Python writes `ü` as byte 252 (Windows-1252), PowerShell reads byte 252 with an old table (code page 437) where it means `ⁿ` | Display only, can be ignored. For this window: `$env:PYTHONUTF8 = "1"` and `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8` | Writer and reader must use the same encoding; always name it in code: `encoding="utf-8"` |
| Typed `ministral-3:3b` after the script, but `qwen3.5:4b` ran (17 Dec 2026) | The change with `sys.argv` was not in the saved files, and Python ignores extra words without a warning | Not fixed yet, because the comparison moved to M3; then the model name becomes a real setting | Let every test print which model it used, otherwise I could save a wrong result |

---

## 7. Command cheat sheet

| Command | Where | What it does |
|---|---|---|
| `git clone <address> .` | Empty project folder | Clone into this folder |
| `dir -Force` | PowerShell | List files, including hidden ones |
| `git status` · `git remote -v` | Project folder | Current state · where `origin` points |
| `uv init --package --python 3.12` | Project folder | Create a Python project with the code in `src/` |
| `uv run dokument-assistent` | Project folder | Run my package in its own environment |
| `docker compose config --quiet` | Project folder | Check the Compose file (always with `--quiet`, or it prints the password) |
| `docker compose up -d` · `docker compose ps` | Project folder | Start the database · show its status (look for `healthy`) |
| `docker compose exec -T db psql -U dokument -d dokument -c "\dx"` | Project folder | List the extensions that are switched on |
| `docker compose exec db psql -U dokument -d dokument` · `\q` | Project folder | Open the database prompt · leave it |
| `uv run python -m json.tool <file>` | Project folder | Check whether a JSON file is valid |
| `move <from> <to>` | PowerShell | Move a file or folder |
| `ollama run qwen3.5:4b --think=false --verbose` · `/bye` | PowerShell | Talk to the model, with time and speed · leave |
| `uv add <package>` | Project folder | Add a package to the project |
| `ollama pull <model>` · `ollama stop <model>` | PowerShell | Download a model · take it out of RAM |
| `git restore <file>` | Project folder | Undo changes since the last commit (cannot be brought back) |
| `git check-ignore -v <path>` | Project folder | Show which rule ignores a file |

---

## 8. Glossary

- **Chunk:** a small piece of a document, for example one paragraph.
- **Dimensions:** how many numbers a vector has, e.g. 1024.
- **Embedding:** a list of numbers that represents the meaning of a text; similar meanings get similar numbers.
- **Encoding:** the table that says which number stands for which letter; UTF-8 is the standard today.
- **Extension (PostgreSQL):** an add-on that gives the database new abilities, e.g. pgvector.
- **Ground truth (label):** the correct answer, written down by a person, used to score a model.
- **Hit rate at 3 (hit@3):** how often the right text is among the first 3 search results.
- **Human in the loop:** a person checks the AI's result before it counts.
- **Hybrid search:** combining search by meaning with search by keywords.
- **Pipeline:** a fixed series of steps, defined in code.
- **Port:** a numbered door on a computer; only one program can use each door at a time.
- **Schema:** the description of a form: which fields exist and which type each one has.
- **RAG (Retrieval-Augmented Generation):** first find matching text passages, then let the LLM answer from them.
- **Structured extraction:** turning free text into fixed fields.
- **Synthetic document:** an invented but realistic document without real personal or company data.
- **Temperature:** how freely a model chooses its words; 0 = as consistent as possible.
- **Vector:** a list of numbers; an embedding is a vector that represents meaning.
- **Vector distance:** how far apart two vectors are; small = similar meaning.

---

## 9. Interview talking points

- **Why is this a pipeline and not an agent?** The steps are the same for every document, so I fix them in code. That is more
  predictable and easier to test. My shopfloor-agent is an agent because there the right tool depends on the question.
- **Why a local model?** Invoices and contracts contain confidential data. Running locally means no document leaves the company.
- **Why pgvector and not a separate vector database?** The invoice data already lives in PostgreSQL, so one database does both and I
  can combine vector search with normal SQL. For very large collections I would look at a specialised one such as Qdrant.
- **Why synthetic test data?** No private data in a public repo, and I know the correct values, so I can measure accuracy.
  The limit: invented documents are cleaner than real ones, so real accuracy may be lower.
- **Tell me about a bug you found in your extraction.** The model returned `0312-02-20` for 03.12.2026, and Pydantic accepted it, because
  the year 312 is a valid date. I only saw it because I compared with an answer key. Fix: the model copies the date exactly as
  written and my code converts it. On that test invoice the result went from 5/7 to 7/7 fields.
- **How did you choose your embedding model?** I wrote 6 hard German questions with known answers and compared two local models.
  In first place it was 4/6 against 3/6, in the top 3 both had 6/6. I chose `bge-m3`, and I say openly that 6 questions are only a
  first signal; the real retrieval evaluation comes in M5.
- **Why not show the LLM's own confidence?** A model's statement about its own certainty is unreliable, so I prefer checks
  that can be proven, such as net + VAT = gross.

---

## 10. Roadmap and status

| Milestone | Content | Status |
|---|---|---|
| **M0** | Repo, uv, Postgres + pgvector, first synthetic documents, LLM + embedding model chosen | In progress (0.20 done, both models chosen) |
| **M1** | Upload endpoint, PDF text extraction, documents in Postgres | Planned |
| **M2** | Document type detection, structured extraction, checks, source page per field | Planned |
| **M3** | ~30 labelled synthetic documents, accuracy per field, second LLM compared | Planned |
| **M4** | Chunking, embeddings, pgvector search, answers with page + quote or "not found" | Planned |
| **M5** | ~25 test questions, hybrid search measured before/after | Planned |
| **M6** | Next.js + TypeScript: upload, review, chat with sources | Planned |
| **M7** | Login + roles, tests, ruff, CI, full stack in Docker Compose | Planned |
| **M8** | README, diagram, demo GIF, results, limits, CV/LinkedIn | Planned |
