import threading, time, json, tempfile, pathlib
from datetime import timedelta
import uvicorn
from playwright.sync_api import sync_playwright
from interactive_docs import storage
from interactive_docs.app import app
OUT=pathlib.Path("/Users/maciej.jaskowski/Projects/coop-worktrees/hand-over-thread-to-a-fresh-agent/tasks/review/hand-over-thread-to-a-fresh-agent/screenshots-ui2"); OUT.mkdir(parents=True,exist_ok=True)
storage.DATA_DIR=pathlib.Path(tempfile.mkdtemp()).resolve(); storage.SENSITIVE=False
offset=[0]; real=storage.utc_now
storage.utc_now=lambda: real()+timedelta(seconds=offset[0])
srv=uvicorn.Server(uvicorn.Config(app,host="127.0.0.1",port=0,log_level="warning"))
threading.Thread(target=srv.run,daemon=True).start()
while not srv.started: time.sleep(.05)
base=f"http://127.0.0.1:{srv.servers[0].sockets[0].getsockname()[1]}"
A="agent-old"; B="agent-two"
M="""()=>{const out={overflow:document.documentElement.scrollWidth-window.innerWidth};
 out.items=[...document.querySelectorAll('#hand-over button,#copy-onboarding')].filter(e=>e.offsetParent).map(e=>({t:e.textContent.slice(0,45),h:Math.round(e.getBoundingClientRect().height),w:Math.round(e.getBoundingClientRect().width)}));
 const s=document.getElementById('hand-over-status');out.status=[s.textContent,s.className,s.getAttribute('role')];
 const c=document.getElementById('onboarding-command');out.cmd=[c.clientHeight,c.scrollHeight];
 return out}"""
def mk(ctx,agents=(A,)):
    slug=ctx.request.post(f"{base}/api/docs",data={"title":"Hand-over demo"}).json()["slug"]
    for a in agents: ctx.request.post(f"{base}/api/listen",data={"doc":slug,"agent_id":a})
    ctx.request.put(f"{base}/api/shared-note",data={"doc":slug,"text":"Old note."})
    return slug
res={}
with sync_playwright() as p:
    try: b=p.chromium.launch()
    except Exception: b=p.chromium.launch(channel="chrome")
    for lang in ("en","pl"):
      for w in (1440,768,375):
        key=f"{lang}-{w}"; r=res[key]={}
        ctx=b.new_context(viewport={"width":w,"height":900}); ctx.grant_permissions(["clipboard-read","clipboard-write"],origin=base)
        errs=[]; pg=ctx.new_page()
        pg.on("console",lambda m:errs.append(m.text) if m.type=="error" else None); pg.on("pageerror",lambda e:errs.append(str(e)))
        offset[0]=0; slug=mk(ctx)
        pg.goto(f"{base}/{slug}/doc.html"); pg.evaluate(f"localStorage.setItem('interactive-doc-lang','{lang}')"); pg.reload()
        pg.wait_for_selector("[data-hand-over-start]")
        def snap(n):
            pg.wait_for_timeout(400); pg.screenshot(path=str(OUT/f"{n}-{lang}-{w}.png")); r[n]=pg.evaluate(M)
        r["help"]=pg.inner_text("#hand-over-help")
        snap("idle")
        pg.click("#start-fresh-agent"); pg.wait_for_function("document.querySelector('#onboarding-command').value!==''")
        pg.click("#copy-onboarding")
        r["copy_label"]=pg.inner_text("#copy-onboarding"); r["copy_status"]=pg.inner_text("#copy-status")
        r["sel"]=pg.evaluate("[window.getSelection().toString().length, document.activeElement.id]")
        snap("onboarding")
        r["paste_hint"]=pg.inner_text("#onboarding-box p")
        pg.wait_for_timeout(1800); r["copy_status_after"]=pg.inner_text("#copy-status")
        pg.click("#start-fresh-agent")
        pg.click("[data-hand-over-start]"); pg.wait_for_selector("#hand-over-status[data-hand-over-state=pending]")
        snap("pending")
        pg.click("[data-hand-over-stop]"); pg.wait_for_timeout(300)
        r["armed_label"]=pg.inner_text("[data-hand-over-stop]")
        r["still_listening"]=ctx.request.get(f"{base}/api/state?doc={slug}").json()["listeners"].__len__()
        r["armed_focus"]=pg.evaluate("document.activeElement.hasAttribute('data-hand-over-stop')")
        snap("armed")
        pg.wait_for_timeout(5500); r["disarmed_label"]=pg.inner_text("[data-hand-over-stop]")
        # done
        st=ctx.request.get(f"{base}/api/state?doc={slug}").json()
        ctx.request.post(f"{base}/api/shared-note/propose",data={"doc":slug,"text":"Fresh note."})
        ctx.request.post(f"{base}/api/hand-over/answer",data={"doc":slug,"hand_over_id":st["hand_over"]["id"],"agent_id":A})
        pg.wait_for_selector("#hand-over-status[data-hand-over-state=done]"); snap("done")
        pg.click("[data-hand-over-review]"); pg.wait_for_timeout(700)
        pg.screenshot(path=str(OUT/f"review-{lang}-{w}.png"))
        r["banner"]=pg.evaluate("(()=>{const e=[...document.querySelectorAll('.text-amber-800')].find(x=>/Claude/.test(x.textContent));return e&&e.textContent})()")
        # timed out + retry
        slug2=mk(ctx); pg.goto(f"{base}/{slug2}/doc.html"); pg.wait_for_selector("[data-hand-over-start]")
        pg.click("[data-hand-over-start]"); pg.wait_for_selector("#hand-over-status[data-hand-over-state=pending]")
        offset[0]=400; pg.wait_for_selector("#hand-over-status[data-hand-over-state=timed_out]",timeout=15000)
        snap("timedout")
        r["to_buttons"]=pg.evaluate("[...document.querySelectorAll('#hand-over-actions button')].map(b=>b.textContent)")
        offset[0]=0
        pg.click("[data-hand-over-start]"); pg.wait_for_selector("#hand-over-status[data-hand-over-state=pending]",timeout=15000)
        r["retry_pending"]=True; snap("retry-pending")
        # two listeners
        slug3=mk(ctx,(A,B)); pg.goto(f"{base}/{slug3}/doc.html"); pg.wait_for_selector("[data-hand-over-start]")
        snap("two-idle")
        pg.click(f"[data-hand-over-start][data-agent='{A}']"); pg.wait_for_selector("#hand-over-status[data-hand-over-state=pending]")
        snap("two-pending")
        r["two_buttons"]=pg.evaluate("[...document.querySelectorAll('#hand-over-actions button')].map(b=>b.textContent+'|'+(b.dataset.agent))")
        # stop B (other) single click
        pg.click(f"[data-hand-over-stop][data-agent='{B}']"); pg.wait_for_timeout(1200)
        r["after_stop_B"]=[l["agent_id"] for l in ctx.request.get(f"{base}/api/state?doc={slug3}").json()["listeners"]]
        # confirm stop A with 2 clicks
        pg.click(f"[data-hand-over-stop][data-agent='{A}']"); pg.click(f"[data-hand-over-stop][data-agent='{A}']"); pg.wait_for_timeout(1200)
        r["after_stop_A"]=[l["agent_id"] for l in ctx.request.get(f"{base}/api/state?doc={slug3}").json()["listeners"]]
        r["errors"]=errs; ctx.close()
    b.close()
json.dump(res,open(OUT/"metrics.json","w"),ensure_ascii=False,indent=1); print("done")
