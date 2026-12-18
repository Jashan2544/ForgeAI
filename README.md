# ForgeAI

A local agent factory for a short brief and a folder of reference files. It produces a runnable JSON definition, a frozen evaluation set, per-case judgments and an optimization history. The two included runs use fictional HR and procurement data.

**Start reviewing** with the [nine requirement checks](docs/REVIEW.md), [HR report](runs/hr/final_report.md) and [procurement report](runs/procurement/final_report.md). The reports open without installing any dependencies.

## Run on Windows

Extract the entire archive. Open PowerShell inside the folder containing this file. Python 3.13 was used for verification. On a fresh machine, install Python first and enable it on PATH.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -v
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
~~~

The default page is http://127.0.0.1:8501. To use the same virtual environment for the commands below, replace python with .\.venv\Scripts\python.exe. Alternatively, Start.bat uses Python on PATH and installs missing packages. The interface starts on the recorded procurement run.

### Local AI

Run SetupAI.bat once on a Windows machine without the models. It installs Ollama through WinGet if needed and pulls qwen2.5:3b, all-minilm and llama3.2:1b. Allow several GB of disk space and time for first startup. No API key is needed. Weights are separate from this repository. ForgeAI starts a loopback Ollama server on port 11439 when needed, requesting CUDA device 0. Model placement depends on available hardware. The recorded runs used an RTX 3060 Laptop GPU with 6 GB VRAM. The original Ollama service on 11434 can remain running.

For other systems, install the same models and run OLLAMA_HOST=127.0.0.1:11439 ollama serve in a separate terminal. The UI and CLI expect that endpoint. To run without models, select Builder, choose a demo or upload files, select Offline and build. The included GPU definitions require Ollama for model-based questions. Semantic search needs MiniLM. Local AI uses Qwen and MiniLM, plus Llama for independent review when available. The dashboard identifies the active reviewer.

### Live unattended review

Use an empty output directory each time. The input folder can contain searchable PDFs, UTF-8 text, Markdown and CSV with headers. Put the brief outside that folder. Use a new output path outside the document folder.

~~~powershell
python -m forgeai build --brief demos/procurement/brief.txt --docs demos/procurement/docs --output scratch/live --unattended --max-iterations 3 --model qwen2.5:3b --embedding all-minilm:latest
python -m forgeai chat --agent scratch/live/agent_definition.json
~~~

Replace the brief and document paths for an unseen assignment. Enter an empty line to exit chat. The CLI always runs unattended. The Builder offers an optional interview after files are loaded. A fully unsupported brief stops the build and records a guard report. A partially supported brief records gaps and refuses matching unsupported requests.

Quick offline smoke test, including a reload from disk:

~~~powershell
python -m forgeai build --brief demos/hr/brief.txt --docs demos/hr/docs --output scratch/offline --unattended
python -m forgeai chat --agent scratch/offline/agent_definition.json
~~~

Ask "Annual leave allowance and also unused annual leave?" to see evidence from two documents. For the procurement example ask "What is the cost of 3 units of B103 and do I need approval?" The expected total is USD 540, above the USD 500 threshold.

## Recorded results

| Run | Baseline | Retained | Without overrides | Holdout | Reviewer disagreements |
|---|---:|---:|---:|---:|---:|
| HR | 24/28 | 28/28 | 27/28 | 2/2 | 1 |
| Procurement | 27/31 | 31/31 | 26/31 | 5/5 | 5 |

These are scores on generated cases. They do not establish general accuracy. Procurement has five disputed outcomes among five independent reviews. Read the raw verdicts in final_results.jsonl and the [review notes](docs/REVIEW.md). Additional procurement checks are in runs/procurement/spot_checks.json. They were written separately for the demo and excluded from optimization. Model outputs may vary across runs.

## Architecture

1. forgeai.py reads files and preserves filenames, page or row locations and passage IDs. scope.py and planner.py combine inventory samples with the brief, extract requirements, flag evidence gaps and select from CSV lookup, calculator and current date.
2. The definition includes text passages, optional normalized vectors, retrieval settings, instructions, an output contract and allowed tools. Offline retrieval uses token overlap. Semantic mode blends cosine similarity with query coverage. catalog.py supports exact product lookup and single-item arithmetic with decimal prices.
3. evidence.py generates source-linked cases. evaluation.py validates additional Qwen questions, checks references and evaluates responses. The critic proposes a bounded change. Frozen cases run again. A candidate must increase passes without losing a previous pass. A maximum of three candidates is tested. The retained agent runs on the holdout.
4. app.py and studio.py provide the dashboard, case explorer, chat and local library. Session builds disappear when the session ends unless saved or downloaded. Saved agents and exports contain source text.

## Boundaries

Use trusted documents on a local machine. No OCR, hosted service, authentication or comprehensive prompt-injection defense is included. Coverage and refusal matching are heuristic. Ambiguous conflicts, paraphrases, long tables, multiple products and complex pricing can fail. A cross-document case checks two related lookups and citations, not arbitrary multi-hop inference. The small holdout may share sources with development cases. Keep reviewer materials private.
