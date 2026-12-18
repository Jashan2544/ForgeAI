import io, json, zipfile, uuid
from datetime import datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parent
LIB=ROOT/"saved_agents"

def pack(path):
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
        for p in path.rglob("*"):
            if p.is_file():
                z.write(p,p.relative_to(path))
    return buf.getvalue()

def unpack(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        agent,stats,history=[json.loads(z.read(n+".json")) for n in ("agent_definition","scorecard","iteration_log")]
    return agent,stats,history,data

def results(data,part):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return [json.loads(line) for line in z.read(part+"_results.jsonl").splitlines()]

def library():
    agents={}
    for file in sorted(LIB.glob("*.json"),key=lambda f:f.stat().st_mtime,reverse=True):
        if file.with_suffix(".zip").is_file():
            agents[file.stem]=json.loads(file.read_text(encoding="utf8"))
    return agents

def save(name,data):
    LIB.mkdir(exist_ok=True)
    key=uuid.uuid4().hex
    (LIB/(key+".zip")).write_bytes(data)
    update(key,dict(name=name,created=datetime.now().strftime("%d %b %Y %H:%M"),archived=False))
    return key

def update(key,meta):
    if uuid.UUID(key).hex!=key:
        raise ValueError("Invalid agent ID")
    (LIB/(key+".json")).write_text(json.dumps(meta),encoding="utf8")
