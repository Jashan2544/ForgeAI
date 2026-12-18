# Evaluation report

Help purchasing staff look up vendor prices by SKU, calculate order totals and explain approval rules, vendor onboarding, payment terms and returns. Use a concise professional tone. Do not provide warranty advice.

## Outcome

Baseline **87.1%** | Retained **100.0%** | Without reviewer overrides **83.9%**

31 development cases, including 5 model-generated questions. Holdout **100.0%** on 5 probes.

## Requirements

Audience: purchasing staff. Tone: concise professional

Supported topics: vendor prices by SKU, calculate order totals, explain approval rules, vendor onboarding, payment terms, returns

Excluded or unverified: warranty

Assumptions: Supplied files are authoritative. Prices exclude unlisted fees.

Tools: csv, calculator

## Candidate decisions

**Round 1** | precision | 87.1% to 90.3% | Accepted

The input questions all fail to find direct answers in the provided evidence, indicating a need to revise the question or search strategy to align with available information.

Cases: D010, D011, D026, D029

**Round 2** | quote | 90.3% to 100.0% | Accepted

The input examples indicate that the available strategies of retrieve more and tighten are not yielding answers. The 'quote' strategy is chosen as it will attempt to return strong matching excerpts from the available data, which might provide the necessary information to answer the questions.

Cases: D010, D026, D029

## Remaining failures and reviewer disagreements

- **D026** What is the threshold for requiring director approval for purchase orders? | Reviewer override | Independent judge: fail | The answer is paraphrased and does not address the question. The reference is provided, but the answer does not demonstrate an understanding of the threshold or the requirement for director approval. The answer is also missing an answer. The reference is not used to support the answer. The answer fails to address the question. Verdict: Incorrect. | Exact evidence and validated reference span match. Review disagreement.

- **D027** What is required for vendor onboarding? | Reviewer override | Independent judge: fail | The answer does not address the question. It provides additional information about vendor onboarding, but does not directly answer what is required for vendor onboarding. | Exact evidence and validated reference span match. Review disagreement.

- **D028** what are standard payment terms? | Reviewer override | Independent judge: fail | The answer is partially correct, but lacks specificity and support. The reference 'Standard payment terms are thirty days' is not a standard definition, and the answer does not provide any context or explanation. A more accurate answer would be 'Standard payment terms are typically thirty days, as defined by the Uniform Commercial Code (UCC) or industry standards.' | Exact evidence and validated reference span match. Review disagreement.

- **D029** How soon must damaged shipments be reported? | Reviewer override | Independent judge: fail | The answer is supported by the reference. | Exact evidence and validated reference span match. Review disagreement.

- **D030** What is required for emergency purchases? | Reviewer override | Independent judge: fail | The answer does not address the question | Exact evidence and validated reference span match. Review disagreement.

## Limits

Template questions reuse document language. Small holdouts may share sources. Automatic scoring and exact-text overrides can both misjudge relevance. Inspect the JSONL evidence before relying on the scores.
