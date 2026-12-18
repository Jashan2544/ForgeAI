# Prompt and data provenance

Both demonstrations are fictional. The briefs and files were composed directly with AI coding assistance. The original session created the data inline rather than storing a separate model request. The following reconstruction prompts document the intended fixtures. The committed files are the exact inputs used for both runs.

## HR fixture reconstruction

Create a fictional employee handbook in English. Put one policy on each line. In handbook.txt cover annual leave of 20 paid days, five days of advance notice and manager approval, eight sick days, twelve weeks of parental leave, itemized travel receipts, remote work twice weekly, dental benefits after thirty days, fourteen days to submit expenses, and a USD 600 annual training limit. In workplace.txt cover carryover of five days, three months of probation, equipment return on the last workday, one volunteer day, three bereavement days, prior written overtime approval, USD 200 referral rewards after probation, and monthly transit passes. Omit salary information. The exact user request is demos/hr/brief.txt.

## Procurement fixture reconstruction

Create a fictional office supplier catalog with nine products in catalog.csv, fields SKU, Item, Vendor, USD and LeadDays. Use unique alphanumeric identifiers. Include an A101 keyboard at USD 35 and a B103 monitor at USD 180. In policy.txt give one sentence per rule covering director approval above USD 500, signed vendor agreements, thirty-day payment terms, damage reporting within two days, written justification for emergencies, three competitive quotes, purchase order references on invoices, and original packaging for returns. Do not supply warranty details. The exact user request is demos/procurement/brief.txt.

## Executable prompt sources

- planner.py, interview and prompt: intake JSON schema, request, file samples and generated agent instructions.
- local_ai.py, generate: grounded response instructions, supplied passages and question.
- evidence.py, generate and annotate: deterministic source templates, ambiguity and out-of-scope probes, distinct-document checks and reference mapping. Unsupported probes use a corpus-derived identifier.
- evaluation.py, extra_cases and structured: additional question generator with a verbatim reference check. The generator asks for a natural standalone question and a copied answer span. Cases without a valid span are discarded.
- evaluation.py, review and propose: evidence judge and failure-driven critic prompts. These functions contain the exact strings and JSON schema used at runtime.
- runs/*/agent_v0.json and iteration directories: instantiated role prompts and revisions. The frozen questions are in generated_evals.jsonl. check_demo.py contains separate manual spot checks and is never called by the optimizer.
