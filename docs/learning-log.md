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
- **Checked:** both files are complete and all values match.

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

**System design**
- ✅ **Pipeline**: fixed steps, predictable and easy to test.
- **Agent**: the model chooses the steps; better when they depend on the question.

---

## 5. Measurements

None yet. The first ones come from the model test in M0.

---

## 6. Problems I hit and how I fixed them

| Problem | Cause | Fix | Lesson |
|---|---|---|---|
| `uv run`: `TOML parse error at line 4, column 31` (16 Dec 2026) | I pasted the whole new line between the existing quotes, so it read `description = "description = "Local …""`. The second `"` closed the text too early | One key, one pair of quotes: `description = "Local assistant …"` | The error names the file, line and column; look there first. uv reads `pyproject.toml` before anything else, so nothing was created |
| The vector test from 0.8 was saved in `db/init/01_extensions.sql` (17 Dec 2026) | I typed the SQL into the file instead of the database prompt | `git restore db/init/01_extensions.sql`, then type it at `dokument=#` | Files in `db/init` are permanent setup and run only at the first start, so saving the test there does not run it. `git status` after a step shows unexpected changes |
| `samples/` was created inside `db/init/` (17 Dec 2026) | VS Code creates a new folder inside the folder that is selected at that moment | `move db\init\samples samples` | Click a file in the main folder (e.g. `README.md`) before creating a new folder |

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
| `git restore <file>` | Project folder | Undo changes since the last commit (cannot be brought back) |
| `git check-ignore -v <path>` | Project folder | Show which rule ignores a file |

---

## 8. Glossary

- **Chunk:** a small piece of a document, for example one paragraph.
- **Embedding:** a list of numbers that represents the meaning of a text; similar meanings get similar numbers.
- **Extension (PostgreSQL):** an add-on that gives the database new abilities, e.g. pgvector.
- **Ground truth (label):** the correct answer, written down by a person, used to score a model.
- **Human in the loop:** a person checks the AI's result before it counts.
- **Hybrid search:** combining search by meaning with search by keywords.
- **Pipeline:** a fixed series of steps, defined in code.
- **Port:** a numbered door on a computer; only one program can use each door at a time.
- **RAG (Retrieval-Augmented Generation):** first find matching text passages, then let the LLM answer from them.
- **Structured extraction:** turning free text into fixed fields.
- **Synthetic document:** an invented but realistic document without real personal or company data.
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
- **Why not show the LLM's own confidence?** A model's statement about its own certainty is unreliable, so I prefer checks
  that can be proven, such as net + VAT = gross.

---

## 10. Roadmap and status

| Milestone | Content | Status |
|---|---|---|
| **M0** | Repo, uv, Postgres + pgvector, first synthetic documents, LLM + embedding model chosen | In progress (0.11 done) |
| **M1** | Upload endpoint, PDF text extraction, documents in Postgres | Planned |
| **M2** | Document type detection, structured extraction, checks, source page per field | Planned |
| **M3** | ~30 labelled synthetic documents, accuracy per field | Planned |
| **M4** | Chunking, embeddings, pgvector search, answers with page + quote or "not found" | Planned |
| **M5** | ~25 test questions, hybrid search measured before/after | Planned |
| **M6** | Next.js + TypeScript: upload, review, chat with sources | Planned |
| **M7** | Login + roles, tests, ruff, CI, full stack in Docker Compose | Planned |
| **M8** | README, diagram, demo GIF, results, limits, CV/LinkedIn | Planned |
