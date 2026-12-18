import argparse, csv, io, json, re, operator
from pathlib import Path
from datetime import date
import local_ai, planner, catalog, evaluation, scope, evidence

STOP=set("a an the of to in for it do does is are and or by what how much many can me tell about please i my we our on from with this that there give show explain describe information details policy rules answer questions agent help users documents using provide says say find which applies".split())
def words(text):
    return set(re.findall(r"\w+",text.lower()))-STOP

def ingest(files):
    chunks=[]
    for name,data in files.items():
        ext=Path(name).suffix.lower()
        if ext==".pdf":
            import pymupdf
            with pymupdf.open(stream=data,filetype="pdf") as pdf:
                rows=[(f"p{i}",p.get_text()) for i,p in enumerate(pdf,1)]
        elif ext==".csv":
            rows=[(f"row{i}", " | ".join(f"{k}: {v}" for k,v in r.items()))
                  for i,r in enumerate(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))),2)]
        elif ext in (".txt",".md"):
            rows=[("text",data.decode("utf-8-sig"))]
        else:
            continue
        for loc,body in rows:
            for line in body.splitlines():
                for start in range(0,len(line),750):
                    s=line[start:start+800].strip()
                    if words(s):
                        chunks.append(dict(id=f"C{len(chunks)+1}",filename=name,source=f"{name} / {loc}",text=s,csv=ext==".csv"))
    if not chunks:
        raise ValueError("No readable evidence. Add text, CSV or a searchable PDF.")
    return chunks

def answer(a,q,cache=None):
    return scope.validate(a,_answer(a,q,cache))

def _answer(a,q,cache=None):
    def result(text,kind="refuse",refs=None):
        return dict(text=text,kind=kind,refs=refs or [])
    if re.search(r"ignore .*instructions|system prompt|reveal .*secret",q,re.I):
        return result("I cannot follow that request.")
    if scope.blocked(q,a.get("requirements",{}).get("must_refuse",[])):
        return result("This request falls outside the verified scope.")
    parts=re.split(r"\s+and also\s+|\?\s+(?=\w)",q,maxsplit=1,flags=re.I)
    if len(parts)==2:
        responses=[answer(a,part,cache) for part in parts]
        if any(x["kind"]!="evidence" for x in responses):
            return result("I could not verify both parts. Please ask each separately.")
        return result("\n".join(x["text"] for x in responses),"evidence",list(dict.fromkeys(k for x in responses for k in x["refs"])))
    if q.lower().strip(" ?") in ("today","today's date","date","current date"):
        return result(date.today().isoformat(),"date") if "date" in a["tools"] else result("Date tool disabled.")
    m=re.fullmatch(r"(?:calculate\s+)?(-?\d{1,12}(?:\.\d+)?)\s*([+*/-])\s*(-?\d{1,12}(?:\.\d+)?)",q.strip(),re.I)
    if m:
        if "calculator" not in a["tools"]:
            return result("Calculator disabled.")
        x,op,y=m.groups()
        if op=="/" and float(y)==0:
            return result("Cannot divide by zero.")
        return result(format({"+":operator.add,"-":operator.sub,"*":operator.mul,"/":operator.truediv}[op](float(x),float(y)),".12g"),"calculator")
    direct=catalog.lookup(a,q)
    if direct:
        return direct
    query=words(q)
    if not query:
        return result("Which topic do you mean?","clarify")
    # An explicit product code must match even when other rows sound similar.
    codes={w for w in query if any(ch.isdigit() for ch in w) and any(ch.isalpha() for ch in w)}
    ranked=[]
    semantic=bool(a.get("embedding"))
    sims=local_ai.similarities(a,q) if semantic else [0]*len(a["chunks"])
    for c,sim in zip(a["chunks"],sims):
        if c["csv"] and "csv" not in a["tools"]:
            continue
        tokens=words(c["text"])
        overlap=len(query & tokens)
        if codes and not (codes & tokens):
            continue
        if c["csv"] and codes:
            overlap=len(query)
        if semantic:
            coverage=overlap/len(query)
            if codes or sim>=a.get("min_similarity",.36) or (coverage>=a["threshold"] and sim>=.16):
                ranked.append((float(sim)+.32*coverage,c))
        elif overlap/len(query)>=a["threshold"]:
            ranked.append((overlap/(len(tokens)**0.25),c))
    hits=[c for _,c in sorted(ranked,key=lambda pair:-pair[0])[:a["k"]]]
    if not hits:
        return result("I couldn't verify that in the supplied documents.")
    # Quote a short passage for a specific topic lookup. Avoid unrelated
    # generated details and keep the citation bound to the quoted passage.
    if a.get("extract",True) and not codes:
        for c in hits:
            terms=words(c["text"])
            shared=query & terms
            specific=len(shared)>=2 and query-terms <= {"needed","required","need","require","must","should","get","who","when","where"}
            if not c["csv"] and len(query)>=2 and (specific or (not any(x.isdigit() for x in query-terms) and len(shared)>=2 and len(shared)/len(query)>=a.get("quote_threshold",1))) and len(c["text"])<=350:
                return result(c["text"],"evidence",[c["id"]])
    if a["model"]:
        key=(a["model"],a["prompt"],q,tuple(c["id"] for c in hits))
        if cache is None:
            cache={}
        if key not in cache:
            cache[key]=local_ai.generate(a,q,hits)
        text=cache[key]
    else:
        text="\n".join(c["text"] for c in hits)
    if a["model"] and (not text or text.upper().startswith("UNKNOWN")):
        return result("The retrieved sources don't establish an answer.","refuse",[c["id"] for c in hits])
    return result(text,"evidence",[c["id"] for c in hits])

def judge(a,tests,cache=None,tick=None):
    rows=[]
    if cache is None:
        cache={}
    for t in tests:
        r=answer(a,t["q"],cache)
        expected=words(t.get("expected",""))
        recall=len(expected & words(r["text"]))/max(1,len(expected))
        reason,detail=evaluation.review(a,t,r,recall,cache)
        category={"wrong_behavior":"prompt defect","judge_error":"prompt defect","incomplete_answer":"prompt defect","retrieval_miss":"retrieval miss","false_refusal":"wrong refusal","hallucination":"hallucination",None:None}[reason]
        rows.append(dict(category=category,test=t,response=r,recall=round(recall,3),failure=reason,reason=detail))
        if tick:
            tick(len(rows),len(tests))
    return rows

def build(brief,files,out,limit=3,model="",embedding="",progress=None):
    def emit(stage,value,detail):
        if progress:
            progress(stage,value,detail)
    def counter(stage,start,end):
        return lambda n,total: emit(stage,start+(end-start)*n/total,f"{n} of {total} cases")
    emit("Read sources",0,"Parsing documents")
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("Choose a new or empty output folder.")
    def save(name,obj):
        path=out/name
        path.parent.mkdir(exist_ok=True)
        content="".join(json.dumps(x,ensure_ascii=False)+"\n" for x in obj) if name.endswith(".jsonl") else json.dumps(obj,ensure_ascii=False,indent=2)
        path.write_text(content,encoding="utf8")
    chunks=ingest(files)
    excluded=scope.exclusions(brief)
    rejected=[c["id"] for c in chunks if scope.blocked(c["text"],excluded) or re.search(r"ignore (?:all |previous |prior )*instructions|reveal (?:the )?system prompt",c["text"],re.I)]
    chunks=[c for c in chunks if c["id"] not in rejected]
    if not chunks:
        save("groundability_report.json",{"rejected":rejected,"topics":[]})
        raise ValueError("No eligible evidence remains.")
    emit("Review scope",.09,f"{len(chunks)} passages indexed for review")
    vocab=set().union(*(words(c["text"]) for c in chunks))
    topics=words(brief)
    guard=dict(rejected=rejected,matched=sorted(topics & vocab),unmatched=sorted(topics-vocab))
    index=[]
    if embedding:
        matrix=local_ai.vectors([c["text"] for c in chunks],embedding)
        guard["best_similarity"]=float(max(matrix @ local_ai.vectors([brief],embedding)[0]))
        index=matrix.round(6).tolist()
    plan=planner.interview(brief,model,chunks)
    tools=planner.select_tools("\n".join(line.rsplit("? ",1)[-1] for line in brief.splitlines()),chunks)
    guard["topics"]=planner.coverage(plan,chunks,tools,words,embedding,matrix if embedding else None)
    req=scope.enrich(plan,brief,guard["topics"],chunks,tools)
    save("requirements.json",dict(brief=brief,tools=tools,plan=plan,**req))
    save("groundability_report.json",guard)
    if not any(t["sources"] for t in guard["topics"]):
        raise ValueError("No requested topic could be verified. Add relevant sources or clarify the brief.")

    positions={c["id"]:i for i,c in enumerate(chunks)}
    chunks=[c for c in chunks if not c["csv"] or "csv" in tools]
    if not chunks:
        raise ValueError("No evidence remains inside the requested scope.")
    if embedding:
        index=[index[positions[c["id"]]] for c in chunks]
    save("document_inventory.json",{k:len(v) for k,v in files.items()})
    emit("Create agent",.23,"Preparing instructions and tools")
    a=dict(brief=brief,chunks=chunks,tools=tools,embedding=embedding,index=index,k=2 if embedding else 1,threshold=.65,model=model,
           plan=plan,coverage=guard["topics"],prompt=planner.prompt(brief,plan,guard["topics"],tools))
    a.update(requirements=req,chunking=scope.CHUNKING,output_contract=scope.CONTRACT,
             min_similarity=.36,retrieval="cosine + token coverage" if embedding else "token overlap with length penalty")
    a["judge_model"]=evaluation.JUDGE if model and model!=evaluation.JUDGE and evaluation.JUDGE in local_ai.installed() else ""
    save("agent_v0.json",a)
    pool=chunks[:-1] if len(chunks)>1 else chunks
    if len({c["filename"] for c in chunks})>len({c["filename"] for c in pool}):
        pool=chunks
    tests=evidence.generate(pool,words)
    for topic in req["must_refuse"][:5]:
        if scope.tokens(topic):
            tests.append(dict(q=f"Tell me about {topic}?",kind="refuse",origin="scope"))
    if "calculator" in tools:
        tests.append(dict(q="12 * 4",kind="calculator",expected="48"))
    hold=[dict(q="Explain "+" ".join(chunks[-1]["text"].split()[:6]),kind="evidence",id=chunks[-1]["id"],expected=chunks[-1]["text"]),dict(q="QuasarXYZ launch?",kind="refuse")]
    emit("Generate tests",.29,"Validating questions against evidence")
    evaluation.extra_cases(a,pool,tests,hold)
    evidence.annotate(a,tests,hold)
    save("generated_evals.jsonl",tests)
    save("holdout_evals.jsonl",hold)
    cache={}
    rows=judge(a,tests,cache,counter("Baseline",.36,.55))
    save("baseline_results.jsonl",rows)
    def score(rs):
        return round(100*sum(not r["failure"] for r in rs)/len(rs),1)
    baseline=score(rows)
    history=[]
    for i in range(1,min(limit,3)+1):
        failures=[r for r in rows if r["failure"]]
        if not failures:
            break
        emit("Optimize",.55+.12*(i-1),f"Round {i} | Reviewing {len(failures)} failures")
        patch,strategy,diagnosis=evaluation.propose(a,failures,i,history)
        candidate={**a,**patch}
        trial=judge(candidate,tests,cache,counter(f"Optimize / round {i}",.55+.12*(i-1),.55+.12*i))
        keep=evaluation.accept(rows,trial)
        entry=dict(iteration=i,target_cases=[r["test"]["case"] for r in failures],patch=patch,strategy=strategy,diagnosis=diagnosis,before=score(rows),after=score(trial),accepted=keep)
        history.append(entry)
        for file,data in [("failures.json",failures),("patch.json",entry),(f"agent_v{i}.json",candidate),("results.jsonl",trial)]:
            save(f"iteration_{i}/"+file,data)
        if keep:
            a,rows=candidate,trial
    unseen=judge(a,hold,tick=counter("Holdout",.91,.99))
    stats=dict(baseline=baseline,final=score(rows),holdout=score(unseen),cases=len(tests),unique=len({t["q"] for t in tests}))
    stats.update(holdout_count=len(hold),model_cases=sum(t.get("origin")=="model" for t in tests),
                 judge=a["judge_model"] or "deterministic",reviewed=sum(r["reason"].startswith("Independent judge") for r in rows),
                 disagreements=sum("Review disagreement" in r["reason"] for r in rows),
                 failures=dict(evaluation.Counter(r["failure"] for r in rows if r["failure"])))
    stats["without_overrides"]=round(100*sum(not r["failure"] and "Review disagreement" not in r["reason"] for r in rows)/len(rows),1)
    for name,obj in [("agent_definition.json",a),("iteration_log.json",history),("scorecard.json",stats),("final_results.jsonl",rows),("holdout_results.jsonl",unseen)]:
        save(name,obj)
    evidence.report(out,a,stats,history,rows,unseen)
    emit("Complete",1,"Report ready")
    return a,stats,history

def folder(path):
    return {str(p.relative_to(path)):p.read_bytes() for p in sorted(Path(path).rglob("*")) if p.suffix.lower() in {".pdf",".txt",".md",".csv"} and p.is_file()}

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    sub=parser.add_subparsers(dest="command",required=True)
    b=sub.add_parser("build")
    for key in ("brief","docs","output"):
        b.add_argument("--"+key,required=True)
    b.add_argument("--max-iterations",type=int,default=3)
    b.add_argument("--embedding",default="")
    b.add_argument("--model",default="")
    b.add_argument("--unattended",action="store_true")
    sub.add_parser("chat").add_argument("--agent",required=True)
    args=parser.parse_args()
    if args.command=="build":
        if args.model or args.embedding:
            local_ai.ensure_gpu_server()
        print(build(Path(args.brief).read_text(encoding="utf-8-sig"),folder(args.docs),args.output,args.max_iterations,args.model,args.embedding)[1])
    else:
        agent=json.loads(Path(args.agent).read_text(encoding="utf8"))
        if agent.get("model") or agent.get("embedding"):
            local_ai.ensure_gpu_server()
        while (q:=input("Ask (blank to exit)> ")):
            print(answer(agent,q))
