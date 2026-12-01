# Security policy

This project runs 100% locally (llama.cpp, llama-swap and Neo4j listen only on `127.0.0.1`) and has no production deployment. Even so, reports are welcome.

## How to report

Use GitHub's private reporting: **Security** tab → **Report a vulnerability**. Do not open a public issue with details of a flaw, and never paste keys, passwords or excerpts of confidential documents into issues.

## What the repository never contains

- `.env`, keys, tokens and passwords (`.gitignore` blocks them; `.env.example` has only dummy values);
- models (`.gguf`, `.safetensors`) and the `data/` folder, which holds the processed document and the graph;
- excerpts of the source document beyond what is needed (see ADR-009).
