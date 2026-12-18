"""Structured product lookup with exact identifiers and decimal arithmetic."""
import re
from decimal import Decimal

def fields(c):
    return {k.strip().lower():v.strip() for part in c["text"].split(" | ")
            for k,sep,v in [part.partition(":")] if sep}

def price(row):
    for key,val in row.items():
        if key in ("usd","eur","gbp","inr","price","unit price","unit_price","cost","unit cost"):
            if re.fullmatch(r"\d+(?:\.\d+)?",val):
                return Decimal(val),row.get("currency",key.upper() if len(key)==3 else "")
    return None

def lookup(agent,q):
    if "csv" not in agent["tools"]:
        return
    query=q.casefold()
    matches=[]
    for c in agent["chunks"]:
        if not c["csv"]:
            continue
        row=fields(c)
        for k,v in row.items():
            if k in ("sku","id","product id","item code","code","item","product","name","part number") and v:
                if re.search(r"(?<![\w-])"+re.escape(v.casefold())+r"(?![\w-])",query):
                    matches.append((c,row))
                    break
    if not matches:
        return
    def reply(text,kind="evidence"):
        return dict(text=text,kind=kind,refs=[c["id"] for c,_ in matches],tools=["csv"])
    identifiers=set(re.findall(r"\b(?=\w*\d)(?=\w*[a-z])\w+\b",query))
    if any(not any(code in [v.casefold() for v in row.values()] for _,row in matches) for code in identifiers):
        return reply("The requested code is not in the matching record.","refuse")
    if len(matches)!=1:
        return reply("Please specify a single unique product code.","clarify")
    c,row=matches[0]
    if re.search(r"\b(?:warranty|discount|tax|shipping cost|availability|stock)\b",query) and not any(
            x in row and x in query for x in ("warranty","discount","tax","shipping cost","availability","stock")):
        return reply("That field is missing from this record.","refuse")
    # Strip identifiers before interpreting quantities, including numeric SKUs.
    for key in ("sku","id","product id","item code","code","part number"):
        if row.get(key):
            query=re.sub(r"(?<![\w-])"+re.escape(row[key].casefold())+r"(?![\w-])"," ",query)
    nums=re.findall(r"(?<![\w.])[-+]?\d+(?:[.,]\d+)?(?!\w)",query)
    if nums and re.search(r"cost|total|price|much|units?|pieces?|approv|authori[sz]|\bx\b|\*",query):
        if len(nums)!=1 or not re.fullmatch(r"[1-9]\d{0,7}",nums[0]):
            return reply("Specify one positive whole quantity.","clarify")
        if "calculator" not in agent["tools"] or not price(row):
            return reply("No authorized calculation or verified unit price.","refuse")
        amount,currency=price(row)
        count=int(nums[0])
        r=reply(f"{row.get('sku',row.get('item','Item'))} · {count} × {amount} {currency} = {amount*count} {currency}".strip())
        r.update(tools=["csv","calculator"],total=str(amount*count))
        if re.search(r"approv|authori[sz]",query):
            policies=[]
            for source in agent["chunks"]:
                if source["csv"]:
                    continue
                rule=re.search(r"\b(above|over|at least|more than|exceeding)\s+([A-Z]{3})\s+(\d+(?:\.\d+)?)\s+require[s]?\s+([^.!?]*approval)",source["text"],re.I)
                if rule and rule[2].upper()==currency.upper():
                    policies.append((source,rule))
            if len(policies)==1:
                source,rule=policies[0]
                exceeds=amount*count>Decimal(rule[3]) or (rule[1].lower()=="at least" and amount*count==Decimal(rule[3]))
                r["text"]+=". "+("This order triggers the rule. " if exceeds else "This amount does not trigger this threshold. ")+source["text"]
                r["refs"].append(source["id"])
            else:
                r["text"]+=". I could not verify a unique approval rule."
        return r
    if re.search(r"\b(?:total|quantity)\b",query):
        return reply("How many units do you need?","clarify")
    if re.search(r"\b(price|cost|much)\b",query) and not price(row):
        return reply("No verified unit price.","refuse")
    return reply(c["text"])
