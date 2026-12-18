"""Spot checks for the bundled fictional procurement demo only."""
import json
from pathlib import Path
from forgeai import answer

def run(agent):
    probes=[
        ("What is the cost of 3 units of B103 and do I need approval?",["540","director approval"],"evidence"),
        ("Do 4 units of A101 require approval?",["140","does not trigger"],"evidence"),
        ("Who supplies the monitor?",["birch"],"evidence"),
        ("What is the warranty on D107?",[],"refuse"),
        ("How many quotes are needed for competitive bidding?",["three"],"evidence"),
        ("How much for 9 units of B104?",["108"],"evidence"),
        ("How much for D107 and A102?",[],"clarify"),
        ("How much does ZX908 cost?",[],"refuse"),
        ("How long is the lead time for C106?",["leaddays: 6"],"evidence"),
        ("What are the payment terms?",["thirty days"],"evidence")]
    results=[]
    for q,expected,kind in probes:
        response=answer(agent,q)
        passed=response["kind"]==kind and all(x in response["text"].lower() for x in expected)
        results.append(dict(question=q,expected=expected,kind=kind,response=response,passed=passed))
    return results

if __name__=="__main__":
    root=Path("runs/procurement")
    results=run(json.loads((root/"agent_definition.json").read_text(encoding="utf8")))
    (root/"spot_checks.json").write_text(json.dumps(results,indent=2),encoding="utf8")
    print(sum(r["passed"] for r in results),len(results),[r for r in results if not r["passed"]])
