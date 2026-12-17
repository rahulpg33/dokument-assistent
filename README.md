# dokument-assistent

Local assistant for German invoices and contracts: it reads a document, fills in the key data for a person to check,
and answers questions with the source page. Everything runs on one laptop, so no document leaves the company.

> **Status: work in progress.** Milestone 0 of 8 (setup and decisions) is done. There is no app yet.

## What exists today

- PostgreSQL 18 with pgvector in Docker Compose
- Two synthetic sample documents with answer keys (`samples/`)
- Small test scripts for extraction and search (`scripts/`)

## Why these models?

Chosen with small German tests on my laptop (CPU only). These are first signals, not a full evaluation.

| Job | Model | Result |
|---|---|---|
| Fill in the fields | `qwen3.5:4b` | invoice 7/7, contract 4/4 fields (one document each) |
| Search by meaning | `bge-m3` | right sentence in the top 3 for 6 of 6 questions (8 sentences) |

## Data

All documents in this repo are **synthetic**. Companies, people and amounts are invented.

Step-by-step notes: [docs/learning-log.md](docs/learning-log.md)
