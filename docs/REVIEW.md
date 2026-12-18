# Reviewer guide

The numbered checks below correspond to the nine mandatory requirements. Run **python -m unittest test_submission -v** for the evidence audit and **python -m unittest discover -v** for the complete suite. A passing audit verifies implementation and recorded artifacts. It cannot predict every result on an unfamiliar brief.

| # | Capability | How to inspect it |
|---|---|---|
| 1 | Interview | Builder reads files before Interview me. Inspect the inventory, proposed questions, audience, tone, scope, must_answer and must_refuse in [HR requirements](../runs/hr/requirements.json). The UI presents at most five optional questions. Unattended mode uses the plan directly. |
| 2 | Groundability | [Procurement coverage](../runs/procurement/groundability_report.json) links topics to evidence. test_02_guard covers partial support, total rejection, excluded salary requests and suspicious document instructions. |
| 3 | Agent generation | [Procurement definition](../runs/procurement/agent_definition.json) contains the prompt, chunking, index, retrieval thresholds, tool allowlist and output contract. Compare HR with no tools. See planner.select_tools, catalog.lookup and scope.validate. |
| 4 | Generated evaluations | [HR cases](../runs/hr/generated_evals.jsonl) and [procurement cases](../runs/procurement/generated_evals.jsonl) include source filenames, passage IDs and facts. D023 in each run spans two distinct documents. Ambiguity, refusal, catalog arithmetic and model questions are recorded by origin. [Prompt provenance](PROMPTS.md) identifies all generation code. |
| 5 | Judge | Each [result](../runs/procurement/final_results.jsonl) includes the response, evidence references, label and reason. Inspect the checks below. |
| 6 | Optimization | [Iteration log](../runs/procurement/iteration_log.json) links each candidate to failed case IDs, diagnosis, patch, scores and acceptance. Each iteration directory includes the attempted agent and per-case results. test_06_rollback reconstructs the retained version from the original definition. |
| 7 | Honest reports | [HR](../runs/hr/final_report.md) and [procurement](../runs/procurement/final_report.md) show limitations and disputed cases. The dashboard provides both score interpretations. The reports list any remaining failure IDs, categories and reasons. |
| 8 | Runnable product | Run python -m forgeai chat --agent runs/procurement/agent_definition.json with the models installed. For a no-model alternative build the offline example in the README and load its definition. |
| 9 | Two full runs | [HR sources](../demos/hr) and [procurement sources](../demos/procurement) map to [HR artifacts](../runs/hr) and [procurement artifacts](../runs/procurement). The runs include version zero, all attempted versions, test sets, logs, final definitions and scorecards. |

## Read the results critically

The deterministic checks cover citations, requested behavior, price presence, answer numbers, tool sequence, total and explicit cross-file facts. For free text, Llama 3.2 1B receives one response at a time with the question and reference. There is no A/B ordering, agent identity, score history or candidate position. Qwen and Llama are different model families. The instructions favor concise answers, and the rubric rewards supported facts. Longer answers can still distort recall.

Invalid judge JSON is scored as failure. A negative verdict can be overridden only for an exact single-source response that contains the validated reference and overlaps the question by at least two significant terms. The original reason remains visible. This can reward a copied passage that misses the intent. The strict score counts disputed answers as failures. All five independently reviewed procurement answers were disputed. Treat those as manual review items. Neither the automated score nor the more conservative calculation is a human accuracy measurement.

The critic selects from retrieval expansion, stricter matching, more precise instructions and quoting. The evaluator labels failures as retrieval miss, prompt defect, hallucination or wrong refusal. The finer failure codes and reasons distinguish problems such as invalid judge output. Holdout questions are evaluated only after selection. They are few and can reuse documents.

## Reproduce the demonstration

Use the README build command once per folder, with a new output directory each time. Inspect generated_evals.jsonl before comparing candidate results. Model-generated wording and scores can change. The source files and recorded artifacts provide the fixed comparison point.

In the app open Evaluations, choose the final dataset and filter Flagged. Compare the source text to the judge reason. Switch to Baseline to see prior failures. In Playground ask for the total for three B103 units, then ask about an unsupported warranty. In HR ask for the annual allowance and carryover in one question using "and also".

A separate smoke test used a new museum admission PDF and hours Markdown file. It answered a two-source question, declined unsupported parking and excluded tax advice, and got 29/30 generated development cases with one override. The temporary run was separate from the bundled demonstrations. test_08_new_domain is a repeatable smaller offline check with related synthetic files.
