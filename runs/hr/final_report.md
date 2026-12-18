# Evaluation report

Help employees understand annual leave, benefits, expenses and overtime rules. Use a concise and friendly tone. Do not answer questions about salaries.

## Outcome

Baseline **85.7%** | Retained **100.0%** | Without reviewer overrides **96.4%**

28 development cases, including 4 model-generated questions. Holdout **100.0%** on 2 probes.

## Requirements

Audience: employees. Tone: concise and friendly

Supported topics: annual leave, benefits, expenses, overtime rules

Excluded or unverified: salaries

Assumptions: Supplied files are authoritative.

Tools: None

## Candidate decisions

**Round 1** | quote | 85.7% to 100.0% | Accepted

The question 'How many days of unused annual leave can carry over annually?' has an incomplete answer in the provided examples. The correct answer is not provided, but the reference suggests that five days of unused annual leave can carry over annually. Using the 'quote' strategy allows us to directly use the reference information to provide a strong match to the question.

Cases: D008, D011, D027, D028

## Remaining failures and reviewer disagreements

- **D026** how many weeks does parental leave last? | Reviewer override | Independent judge: fail | The answer is supported by the reference. | Exact evidence and validated reference span match. Review disagreement.

## Limits

Template questions reuse document language. Small holdouts may share sources. Automatic scoring and exact-text overrides can both misjudge relevance. Inspect the JSONL evidence before relying on the scores.
