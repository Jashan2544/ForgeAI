"""Scope checks and runtime contracts shared by CLI and Studio."""
import re
from collections import Counter

CONTRACT={"type":"object","required":["text","kind","refs"],
          "properties":{"text":{"type":"string","minLength":1},
          "kind":{"enum":["evidence","refuse","clarify","date","calculator"]},
          "refs":{"type":"array","items":{"type":"string"}},
          "tools":{"type":"array","items":{"type":"string"}},"total":{"type":"string"}}}
CHUNKING={"unit":"line or CSV record","max_chars":800,"overlap_chars":50,
          "pdf":"text layer by page","encoding":"utf-8-sig"}
EXCLUDE=re.compile(r"\b(?:do not|don't|never|avoid|exclude|must refuse|refuse|without)\s+([^.;?!\n]+)",re.I)
GENERIC=set("answers assistant answer agent need want tell questions information build please users provide help ask about handle explain topics documents requested should scope advice give provide requested lookup must discuss avoid related policies questions covering include using enquiries queries respond only like lookup support professional friendly concise tone would".split())

def describe(chunks):
    groups=Counter(c["filename"] for c in chunks)
    return [{"file":name,"passages":n,"sample":next(c["text"][:120] for c in chunks if c["filename"]==name)}
            for name,n in list(groups.items())[:10]]

def exclusions(brief):
    out=[]
    for part in EXCLUDE.findall(brief):
        part=re.sub(r"^(?:(?:answer|handle|give|provide|respond to|discuss|include|use|questions|about|regarding|on|any)\s+)+","",part,flags=re.I)
        for item in re.split(r"\s+(?:or|and)\s+|,",part):
            item=re.sub(r"\s+(advice|questions|information)$","",item.strip(),flags=re.I)
            if item:
                out.append(item)
    return out

def tokens(text):
    def norm(w):
        if w.endswith("ies"):return w[:-3]+"y"
        return w[:-1] if w.endswith("s") and len(w)>4 else w
    return {norm(w) for w in re.findall(r"\w+",text.lower()) if len(w)>2 and w not in GENERIC and w not in {"the","and","are","what","from","with","for","how","can","that","this","your","our","which","does","their","have","you","all"}}

def blocked(query,topics):
    q=tokens(query)
    return any(tokens(t) and tokens(t)<=q for t in topics)

def enrich(plan,brief,review,chunks,tools):
    denied=exclusions(brief)
    supported=[]
    gaps=[]
    for entry in review:
        topic=entry["topic"]
        if "calculator" in tools and re.search("total|calculat|arithmetic",topic,re.I) and not blocked(topic,denied):
            refs=[c["id"] for c in chunks if c["csv"] and re.search(r"(?:USD|EUR|INR|GBP|price|cost):\s*\d+",c["text"],re.I)]
            if refs or not re.search("price|order|cost",topic,re.I):
                entry.update(status="tool supported",sources=refs[:3])
                supported.append(topic)
            else:
                entry.update(status="unverified",sources=[])
                gaps.append(topic)
        elif blocked(topic,denied):
            entry.update(status="excluded",sources=[])
        elif entry["sources"]:
            supported.append(topic)
        elif ("calculator" in tools and re.search("total|calculat|arithmetic",topic,re.I)) or ("date" in tools and re.search("today|current date",topic,re.I)):
            entry["status"]="tool supported"
        else:
            gaps.append(topic)
    return dict(scope=brief,audience=plan["audience"],tone=plan["style"],must_answer=supported,
                must_refuse=list(dict.fromkeys(denied+gaps)),excluded=denied,unsupported=gaps,
                refusal_policy="Decline excluded, unsupported and unverified requests. Clarify incomplete questions.",
                assumptions=["Supplied files are authoritative.","Prices exclude unlisted fees." ] if "csv" in tools else ["Supplied files are authoritative."],
                inventory=describe(chunks))

def validate(a,r):
    if not isinstance(r.get("text"),str) or not r["text"].strip() or r.get("kind") not in CONTRACT["properties"]["kind"]["enum"]:
        raise ValueError("Invalid answer contract")
    valid={c["id"] for c in a["chunks"]}
    if not isinstance(r.get("refs"),list) or set(r["refs"])-valid or (r["kind"]=="evidence" and not r["refs"]):
        raise ValueError("Invalid evidence references")
    if set(r.get("tools",[]))-set(a["tools"]):
        raise ValueError("Tool outside the agent allowlist")
    return r

def reconcile(brief,plan):
    """Preserve explicit user constraints even if a small model omits them."""
    text=EXCLUDE.sub("",brief)
    audience=re.search(r"\bhelp\s+([^.,;!?]{1,55}?)\s+(?:understand|look up|find|check|learn|track|compare|calculate|answer)\b",text,re.I)
    tone=re.search(r"\b(?:use|adopt) (?:a |an )?([^.,;!?]{1,60}?) tone",text,re.I)
    if tone:
        plan["style"]=tone[1]
    if audience:
        plan["audience"]=audience[1]
        text=text[audience.end():].split(".")[0]
        plan["topics"]=[t.strip() for t in re.split(r",|\band\b",text,flags=re.I) if t.strip()][:12] or plan["topics"]
    else:
        for topic in re.split(r"[,;]|\band\b",text.split(".")[0],flags=re.I):
            if 0<len(topic.split())<=4 and tokens(topic) and not any(tokens(topic)<=tokens(t) for t in plan["topics"]):
                plan["topics"].append(topic.strip())
    return plan
