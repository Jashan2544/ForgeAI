import tempfile
from html import escape
from pathlib import Path
import streamlit as st
import local_ai, planner, studio
from forgeai import build, answer, folder, ingest

st.set_page_config(page_title="ForgeAI | Agent studio",page_icon=":material/layers:",layout="wide")
st.html("<style>"+(studio.ROOT/"studio.css").read_text()+"</style>")
s=st.session_state
demos={"procurement":"Procurement","hr":"Human resources"}
pages={"Overview":"space_dashboard","Builder":"construction","Playground":"forum","Evaluations":"analytics","Library":"folder_open"}

def go(page):
    s.page=page

def activate(key,name,run,page="Overview"):
    s.active=key
    s.name=name
    s.run=run
    s.messages=[]
    go(page)

def load(key):
    if key in demos:
        activate(key,demos[key],studio.unpack(studio.pack(studio.ROOT/"runs"/key)))
    else:
        activate(key,studio.library()[key]["name"],studio.unpack((studio.LIB/(key+".zip")).read_bytes()))

def nav(label,page,icon,primary=False):
    st.button(label,icon=f":material/{icon}:",on_click=go,args=(page,),type="primary" if primary else "secondary",width="stretch")

def label(text,side=False):
    st.html(f'<div class="over {"side" if side else ""}">{escape(text)}</div>')

def line(title,value,muted=False):
    st.html(f'<div class="rowline"><span>{escape(title)}</span><span class="badge {"muted" if muted else ""}">{escape(value)}</span></div>')

def card(title,value,note,lead=False):
    st.html(f'<div class="kpi {"lead" if lead else ""}"><strong>{escape(title)}</strong><b>{escape(value)}</b><div class="small">{escape(note)}</div></div>')

def chart(stats,history):
    values=[stats["baseline"]]+[h["after"] for h in history]
    labels=["Baseline"]+[f"Round {i}" for i in range(1,len(values))]
    low=max(0,int(min(values)//10)*10-10)
    def y(v): return 165-138*(v-low)/(100-low)
    xs=[54+i*434/max(len(values)-1,1) for i in range(len(values))]
    svg='<svg font-family="Segoe UI,Arial,sans-serif" viewBox="0 0 540 210" style="display:block;width:100%;max-height:255px" role="img" aria-label="Candidate scores by optimization round"><defs><linearGradient id="fill" x2="0" y2="1"><stop stop-color="#43d1ae" stop-opacity=".30"/><stop offset="1" stop-color="#43d1ae" stop-opacity=".01"/></linearGradient></defs>'
    for i in range(4):
        v=low+(100-low)*i/3
        svg+=f'<path d="M44 {y(v)} H510" stroke="#dce6e9" stroke-dasharray="4 4"/><text x="1" y="{y(v)+4}" fill="#728596" font-size="11">{v:.0f}%</text>'
    points=" ".join(f"{x},{y(v)}" for x,v in zip(xs,values))
    svg+=f'<polygon points="54,165 {points} {xs[-1]},165" fill="url(#fill)"/><polyline points="{points}" stroke="#07816b" stroke-width="3" fill="none"/>'
    for i,(x,v) in enumerate(zip(xs,values)):
        color="#07816b" if not i or history[i-1]["accepted"] else "#889aaf"
        svg+=f'<circle cx="{x}" cy="{y(v)}" r="6" fill="{color}" stroke="white" stroke-width="2"/><text x="{x}" y="{y(v)-12}" font-size="13" font-weight="650" fill="#213b4a" text-anchor="middle">{v:g}%</text><text x="{x}" y="191" text-anchor="middle" font-size="12" fill="#52697b">{labels[i]}</text>'
    st.image(svg.replace("<svg ",'<svg xmlns="http://www.w3.org/2000/svg" ')+"</svg>",width="stretch")

if "run" not in s:
    load("procurement")
agent,stats,history,data=s.run
if "available" not in s:
    s.available=local_ai.installed()
with st.sidebar:
    st.html('''<div class="brand"><span class="mark"><i></i><i></i><i></i></span>ForgeAI</div>''')
    label("Workspace",True)
    for page,icon in pages.items():
        nav(page,page,icon,s.page==page)
    label("Demo agents",True)
    for key,name in demos.items():
        st.button(name,key=key,icon=":material/inventory_2:" if key=="procurement" else ":material/groups:",width="stretch",on_click=load,args=(key,),disabled=s.active=="draft")
    if s.active=="draft":
        st.caption("Save your build in Library before switching agents.")
    label("Local runtime",True)
    st.html('<div style="font-size:14px;padding-left:9px"><span class="dot"></span>'+("Ollama connected" if s.available else "Offline mode")+"</div>")
    with st.expander("Model status"):
        if st.button("Connect to Ollama"):
            local_ai.ensure_gpu_server()
            s.available=local_ai.installed()
            st.rerun()
        placed=local_ai.placement()
        for m in s.available:
            st.caption(f"{m}  /  "+(f"{placed[m]}% GPU" if m in placed else "Idle"))
label("Agent studio   /   "+s.page)
left,right=st.columns([3,1],vertical_alignment="center")
with left:
    st.title(s.name if s.page=="Overview" else s.page)
    st.caption(agent["brief"].splitlines()[0] if s.page=="Overview" else ("Start from your own documents or a demo." if s.page=="Builder" else "Active agent  /  "+s.name))
with right:
    if s.page!="Builder":
        nav("Build agent","Builder","add",True)
    else:
        nav("Back to overview","Overview","arrow_back")
if s.page in ("Overview","Evaluations"):
    rows=studio.results(data,"final")
    hold=studio.results(data,"holdout")
    passed=lambda rs:sum(not x["failure"] for x in rs)
    with st.container(key="scores"):
        cols=st.columns(4)
    with cols[0]:card("Final score",f"{stats['final']:g}%",f"{passed(rows)} of {len(rows)} checks passed",True)
    with cols[1]:card("Improvement",f"{stats['final']-stats['baseline']:+.1f} pp",f"From {stats['baseline']:g}% baseline")
    with cols[2]:card("Holdout",f"{passed(hold)} / {len(hold)}","Kept out of optimization")
    with cols[3]:card("Reviewer flags",str(stats["disagreements"]),f"{stats['without_overrides']:g}% without overrides")
    if stats["disagreements"]:
        st.html(f'<div class="notice"><b>Review recommended</b> &nbsp; Exact source matches overrode {stats["disagreements"]} reviewer decisions. Inspect the flagged answers in Evaluations.</div>')
if s.page=="Overview":
    a,b=st.columns([1.7,1])
    with a:
        with st.container(border=True,key="trajectory"):
            st.subheader("Optimization history")
            st.caption("Candidate scores   /   Gray markers show rejected changes.")
            chart(stats,history)
            nav("Explore evaluations","Evaluations","analytics")
    with b:
        with st.container(border=True,key="profile"):
            st.subheader("Agent profile")
            st.caption("Bundled demo" if s.active in demos else ("Session build" if s.active=="draft" else "Saved locally"))
            line("Generation",agent["model"] or "Excerpts")
            line("Retrieval","Hybrid" if agent["embedding"] else "Keywords")
            line("Knowledge",f"{len(agent['chunks'])} passages",True)
            line("Tools",", ".join(agent["tools"]) or "None",True)
            nav("Open playground","Playground","forum")
    with st.expander("Instructions and evidence"):
        st.code(agent["prompt"],language=None,wrap_lines=True)
        st.dataframe(agent["coverage"],hide_index=True)
        st.dataframe(agent["chunks"],hide_index=True)
    st.download_button("Export agent and reports",data,"forgeai-run.zip","application/zip",icon=":material/download:")
    st.caption("Exports include source text. Scores describe this test set only.")
elif s.page=="Evaluations":
    with st.container(border=True):
        st.subheader("Case explorer")
        c,d,e=st.columns([1,1,1.6])
        part=c.selectbox("Dataset",["Final","Baseline","Holdout"]+[f"Round {i+1}" for i in range(len(history))])
        status=d.selectbox("Show",["All cases","Flagged","Failed","Passed"])
        search=e.text_input("Search",placeholder="Question or answer").casefold()
        partkey="iteration_"+part.split()[-1]+"/results" if part.startswith("Round") else part.lower()+"_results"
        import io,zipfile,json
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            cases=[json.loads(x) for x in z.read(partkey+".jsonl").splitlines()]
        shown=0
        for r in cases:
            flag="Review disagreement" in r["reason"]
            state="Failed" if r["failure"] else "Flagged" if flag else "Passed"
            q=r["test"]["q"]
            if status not in ("All cases",state) or search not in (q+" "+r["response"]["text"]).casefold():
                continue
            shown+=1
            with st.expander(state+"   /   "+q):
                st.text(r["response"]["text"])
                st.caption(r["reason"])
                st.write("Expected",r["test"].get("expected",r["test"]["kind"]))
                for chunk in agent["chunks"]:
                    if chunk["id"] in r["response"]["refs"]:
                        st.text(f"{chunk['id']}  {chunk['source']}  {chunk['text']}")
        if not shown:
            st.caption("No cases match these filters.")
    for h in history:
        with st.expander(f"Round {h['iteration']}  /  {h['strategy']}  /  "+("Accepted" if h["accepted"] else "Rejected")):
            st.write(h["diagnosis"])
            st.json(h["patch"])
elif s.page=="Playground":
    if st.button("Clear conversation",icon=":material/restart_alt:"):
        s.messages=[]
    if not s.messages:
        st.info("Ask a question about the sources. Each message is answered independently.")
    for role,msg,refs in s.messages:
        with st.chat_message(role):
            st.text(msg)
            if refs:
                with st.expander("Sources reviewed"):
                    for c in agent["chunks"]:
                        if c["id"] in refs:
                            st.text(f"{c['id']}  {c['source']}\n{c['text']}")
    if q:=st.chat_input("Ask "+s.name):
        try:
            if agent["model"] or agent["embedding"]:
                local_ai.ensure_gpu_server()
                s.available=local_ai.installed()
            with st.spinner("Checking evidence…"):
                r=answer(agent,q)
            s.messages.extend([("user",q,[]),("assistant",r["text"],r["refs"])])
            st.rerun()
        except Exception as exc:
            st.error(str(exc))
elif s.page=="Builder":
    if s.active=="draft":
        st.warning("Save your current build in Library before replacing it, or discard the session copy.")
        nav("Save in library","Library","folder_open")
        if st.button("Discard unsaved build"):
            load("procurement")
            go("Builder")
            st.rerun()
        st.stop()
    if "builder_connected" not in s:
        local_ai.ensure_gpu_server()
        s.available=local_ai.installed()
        s.builder_connected=True
    with st.container(border=True):
        one,two=st.columns([1.6,1])
        with one:
            st.subheader("01   Brief and knowledge")
            key=st.selectbox("Starting point",["custom",*demos],format_func=lambda k:demos.get(k,"New agent"))
            demo=studio.ROOT/"demos"/key
            title=st.text_input("Agent name",demos.get(key,""),key="title"+key,max_chars=48)
            brief=st.text_area("What should the agent do?",(demo/"brief.txt").read_text().strip() if key in demos else "",key="brief"+key)
            if key=="custom":
                files={f.name:f.getvalue() for f in st.file_uploader("Knowledge files",type=["txt","csv","md","pdf"],accept_multiple_files=True)}
            else:
                files=folder(demo/"docs")
                st.caption("Sources   /   "+", ".join(files))
        with two:
            st.subheader("02   Runtime")
            modes=["Offline"]
            if local_ai.EMBED in s.available:
                modes.insert(0,"Semantic search")
                if local_ai.CHAT in s.available:
                    modes.insert(0,"Local AI")
            mode=st.selectbox("Answer mode",modes)
            model=local_ai.CHAT if mode=="Local AI" else ""
            embedding=local_ai.EMBED if mode!="Offline" else ""
            limit=st.slider("Optimization rounds",0,3,3)
            st.caption("Qwen + MiniLM" if model else "MiniLM excerpts" if embedding else "Keyword excerpts")
            if st.button("Interview me",disabled=not (brief.strip() and files)):
                try:
                    s.interview=(brief,model,planner.interview(brief,model,ingest(files)))
                except Exception as exc:
                    st.error(str(exc))
    spec=brief
    if "interview" in s and s.interview[:2]==(brief,model):
        draft=s.interview[2]
        st.subheader("Clarify requirements")
        st.caption(", ".join(draft["topics"]))
        for i,q in enumerate(draft["questions"]):
            value=st.text_input(q,key=f"{key}-{i}-{q}")
            if value.strip():
                spec+="\n"+q+" "+value
    if st.button("Build and evaluate",type="primary",icon=":material/play_arrow:",disabled=not (title.strip() and brief.strip() and files)):
        meter=st.progress(0)
        steps=st.empty()
        stages=[]
        def progress(stage,fraction,detail):
            if not stages or stages[-1]!=stage:
                stages.append(stage)
            meter.progress(float(fraction),text=f"{stage}   /   {detail}")
            steps.caption("   →   ".join(stages))
        try:
            with tempfile.TemporaryDirectory() as tmp:
                new=build(spec,files,tmp,limit,model,embedding,progress=progress)
                activate("draft",title.strip(),(*new,studio.pack(Path(tmp))))
            st.rerun()
        except Exception as exc:
            st.error(str(exc))
elif s.page=="Library":
    with st.container(border=True):
        st.subheader("Save a local copy")
        st.caption("Saved agents include document text and reports. They stay in the saved_agents folder on this computer.")
        title=st.text_input("Name",s.name,key="save"+s.active,max_chars=48)
        if st.button("Save agent",type="primary",disabled=not title.strip()):
            key=studio.save(title.strip(),data)
            load(key)
            go("Library")
            st.rerun()
    show=st.checkbox("Show archived agents")
    entries={key:m for key,m in studio.library().items() if m["archived"]==show}
    if not entries:
        st.caption("No agents in this view yet.")
    for key,meta in entries.items():
        with st.container(border=True):
            c,d,e=st.columns([3,1,1],vertical_alignment="center")
            c.subheader(meta["name"])
            c.caption(meta["created"])
            d.button("Open",key="open"+key,on_click=load,args=(key,),disabled=s.active=="draft")
            if e.button("Restore" if show else "Archive",key="archive"+key):
                studio.update(key,dict(meta,archived=not show))
                st.rerun()
            with st.expander("Rename"):
                title=st.text_input("Display name",meta["name"],key="name"+key,max_chars=48)
                if st.button("Rename agent",key="rename"+key,disabled=not title.strip()):
                    studio.update(key,dict(meta,name=title.strip()))
                    if s.active==key:
                        s.name=title.strip()
                    st.rerun()
