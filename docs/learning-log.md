# dokument-assistent: Learning Log

A running record of what I built, why, what went wrong and what I measured.
Updated after every step. Every number in here comes from a run I actually did; estimates are labelled as estimates.

**Author:** Rahul Girijan · **Started:** 16 Dec 2026 · **Last updated:** 16 Dec 2026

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

---

## 4. Tool choices: why this tool and not another?

One sentence per alternative. ✅ = what I use here.

**Starting a repo**
- ✅ **Create on GitHub, then clone**: simplest for a new project, `origin` is set automatically.
- **`git init` + `git remote add`**: better when the code already exists on my PC.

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

---

## 7. Command cheat sheet

| Command | Where | What it does |
|---|---|---|
| `git clone <address> .` | Empty project folder | Clone into this folder |
| `dir -Force` | PowerShell | List files, including hidden ones |
| `git status` · `git remote -v` | Project folder | Current state · where `origin` points |

---

## 8. Glossary

- **Chunk:** a small piece of a document, for example one paragraph.
- **Embedding:** a list of numbers that represents the meaning of a text; similar meanings get similar numbers.
- **Human in the loop:** a person checks the AI's result before it counts.
- **Hybrid search:** combining search by meaning with search by keywords.
- **Pipeline:** a fixed series of steps, defined in code.
- **RAG (Retrieval-Augmented Generation):** first find matching text passages, then let the LLM answer from them.
- **Structured extraction:** turning free text into fixed fields.

---

## 9. Interview talking points

- **Why is this a pipeline and not an agent?** The steps are the same for every document, so I fix them in code. That is more
  predictable and easier to test. My shopfloor-agent is an agent because there the right tool depends on the question.
- **Why a local model?** Invoices and contracts contain confidential data. Running locally means no document leaves the company.
- **Why not show the LLM's own confidence?** A model's statement about its own certainty is unreliable, so I prefer checks
  that can be proven, such as net + VAT = gross.

---

## 10. Roadmap and status

| Milestone | Content | Status |
|---|---|---|
| **M0** | Repo, uv, Postgres + pgvector, first synthetic documents, LLM + embedding model chosen | In progress (0.1 done) |
| **M1** | Upload endpoint, PDF text extraction, documents in Postgres | Planned |
| **M2** | Document type detection, structured extraction, checks, source page per field | Planned |
| **M3** | ~30 labelled synthetic documents, accuracy per field | Planned |
| **M4** | Chunking, embeddings, pgvector search, answers with page + quote or "not found" | Planned |
| **M5** | ~25 test questions, hybrid search measured before/after | Planned |
| **M6** | Next.js + TypeScript: upload, review, chat with sources | Planned |
| **M7** | Login + roles, tests, ruff, CI, full stack in Docker Compose | Planned |
| **M8** | README, diagram, demo GIF, results, limits, CV/LinkedIn | Planned |
