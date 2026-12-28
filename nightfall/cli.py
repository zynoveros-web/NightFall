"""NIGHTFALL command line interface."""
import argparse,datetime as dt,json,sys,os
from . import __version__
from .store import connect,data_dir
from .scope import normalize_target,normalize_scope_entry,require_scope
from .agents import AGENTS,assess_target,local_posture,verify_findings,network_posture,bluetooth_scan
from .report import save_report
from .plugins import list_plugins
from .llm import model_status,explain_findings
from .agent_runtime import run_agent
from .updater import maybe_auto_update, manual_update
RED="\033[91m"; WHITE="\033[97m"; GRAY="\033[90m"; RESET="\033[0m"; BOLD="\033[1m"
def banner():
 print(f"""{RED}{BOLD}
 _   _ ___ ____ _   _ _____ _____ ____  _    _     _
| \\ | |_ _/ ___| | | |_   _|  ___/ ___|| |  | |   | |
|  \\| || | |  _| |_| | | | | |_  \\___ \\| |  | |   | |
| |\\  || | |_| |  _  | | | |  _|  ___) | |__| |___| |
|_| \\_|___\\____|_| |_| |_| |_|   |____/|____|_____/_|
{RESET}{WHITE} DEFENSIVE SECURITY OPERATIONS PLATFORM{RESET}
{GRAY} v{__version__} • OverStudio • Termux-first{RESET}""")
def init_db():
 db=connect(); db.close(); print(f"Workspace initialized: {data_dir()}")
def create_engagement(name):
 db=connect(); cur=db.execute("INSERT INTO engagements(name,created_at) VALUES(?,?)",(name,dt.datetime.now(dt.timezone.utc).isoformat())); db.commit(); print(f"Created engagement #{cur.lastrowid}: {name}"); db.close()
def add_scope(eid,target):
 target=normalize_scope_entry(target); db=connect()
 if not db.execute("SELECT id FROM engagements WHERE id=?",(eid,)).fetchone(): db.close(); raise ValueError(f"Engagement #{eid} does not exist.")
 db.execute("INSERT OR IGNORE INTO scope(engagement_id,target,added_at) VALUES(?,?,?)",(eid,target,dt.datetime.now(dt.timezone.utc).isoformat())); db.commit(); db.close(); print(f"Approved scope added: {target}")
def assess(eid,target):
 db=connect(); e=db.execute("SELECT * FROM engagements WHERE id=?",(eid,)).fetchone()
 if not e: db.close(); raise ValueError(f"Engagement #{eid} does not exist.")
 allowed=[r["target"] for r in db.execute("SELECT target FROM scope WHERE engagement_id=?",(eid,))]
 if not allowed: db.close(); raise PermissionError("No approved scope. Add an exact authorized target first.")
 target=require_scope(target,allowed); print(f"{RED}Assessing {target} with non-invasive checks{RESET}")
 results=verify_findings(assess_target(target,allowed))
 for x in results:
  db.execute("INSERT INTO findings(engagement_id,target,agent,title,severity,detail,evidence,created_at,verification_status) VALUES(?,?,?,?,?,?,?,?,?)",(eid,x["target"],x["agent"],x["title"],x["severity"],x["detail"],x["evidence"],x["created_at"],x["verification_status"]))
  print(f" [{x['severity']}] {x['title']} ({x['agent']}) — {x['verification_status']}")
 db.commit(); db.close(); print(f"Stored {len(results)} evidence-reviewed result(s).")
def status(eid=None):
 db=connect()
 if eid:
  e=db.execute("SELECT * FROM engagements WHERE id=?",(eid,)).fetchone()
  if not e: db.close(); raise ValueError("Engagement not found.")
  print(f"Engagement #{e['id']} — {e['name']} [{e['status']}]")
  for x in db.execute("SELECT target FROM scope WHERE engagement_id=?",(eid,)): print("  scope:",x["target"])
  n=db.execute("SELECT COUNT(*) n FROM findings WHERE engagement_id=?",(eid,)).fetchone()["n"]; print("  findings:",n)
 else:
  for e in db.execute("SELECT * FROM engagements ORDER BY id DESC"):
   n=db.execute("SELECT COUNT(*) n FROM findings WHERE engagement_id=?",(e["id"],)).fetchone()["n"]; print(f"#{e['id']} {e['name']} [{e['status']}] {n} findings")
 db.close()
def report(eid):
 db=connect(); e=db.execute("SELECT * FROM engagements WHERE id=?",(eid,)).fetchone()
 if not e: db.close(); raise ValueError("Engagement not found.")
 engagement=dict(e); scope=[dict(x) for x in db.execute("SELECT target FROM scope WHERE engagement_id=?",(eid,))]
 findings=[dict(x) for x in db.execute("SELECT * FROM findings WHERE engagement_id=? ORDER BY id",(eid,))]
 db.close(); print("Report written:",save_report(engagement,scope,findings))
def plan(eid):
 db=connect(); e=db.execute("SELECT * FROM engagements WHERE id=?",(eid,)).fetchone()
 if not e: db.close(); raise ValueError("Engagement not found.")
 targets=[x["target"] for x in db.execute("SELECT target FROM scope WHERE engagement_id=?",(eid,))]; db.close()
 print(f"Assessment plan for #{eid}: {e['name']}")
 if not targets: print(" BLOCKED: add explicitly authorized targets first."); return
 print(" 1. Verify operator-approved scope")
 for target in targets:
  print(f" 2. DNS metadata for {target}")
  print(f" 3. HTTPS response-header review for {target} (no redirects followed)")
  print(f" 4. TLS certificate validation for {target}")
 print(" 5. Review evidence completeness and generate report")
def explain(eid,send):
 db=connect(); e=db.execute("SELECT id,name FROM engagements WHERE id=?",(eid,)).fetchone()
 if not e: db.close(); raise ValueError("Engagement not found.")
 findings=[dict(x) for x in db.execute("SELECT target,severity,title,detail FROM findings WHERE engagement_id=? ORDER BY id",(eid,))]; db.close()
 if not findings: print("No findings to explain yet."); return
 state=model_status(); print("Configured model:",state["model"] or "not set"); print("Provider:",state["base_url"]); print(f"Finding records selected: {len(findings)}")
 if not send:
  print("Preview only. No data was sent. Add --send to transmit finding metadata to your configured provider.")
  print("See docs/MODELS.md for configuration and privacy details."); return
 print("Sending finding titles and descriptions to the configured model provider...")
 print(explain_findings(findings))
def agent_command(eid,task,approved):
 print(f"{RED}NIGHTFALL AI coordinator — engagement #{eid}{RESET}")
 print("Target-facing checks approved for this run:", "YES" if approved else "NO")
 for item in run_agent(eid,task,approved):
  if item["type"]=="tool":
   print(f"\\n[{item['name']}]")
   print(json.dumps(item["output"],indent=2,ensure_ascii=False,default=str))
  else:
   print(f"\\n{item['type'].upper()}:")
   print(item["content"])
def menu():
 while True:
  banner(); print("[1] Initialize workspace  [2] Specialist agents  [3] Device posture  [4] Engagements  [5] Network  [6] Bluetooth  [0] Exit")
  try: choice=input(f"{RED}nightfall>{RESET} ").strip()
  except (EOFError,KeyboardInterrupt): print(); return
  if choice=="0": return
  if choice=="1": init_db()
  elif choice=="2":
   for a in AGENTS: print(f" {a['id']:14} {a['name']} — {a['role']}")
  elif choice=="3": print(json.dumps(local_posture(),indent=2))
  elif choice=="4": status()
  elif choice=="5": print(json.dumps(network_posture(),indent=2))
  elif choice=="6": print(json.dumps(bluetooth_scan(),indent=2))
  else: print("Use 'nightfall --help' for commands.")
  input("Press Enter to continue...")
def main(argv=None):
 argv = list(sys.argv[1:] if argv is None else argv)
 maybe_auto_update(argv)
 p=argparse.ArgumentParser(prog="nightfall",description="NIGHTFALL defensive security operations platform")
 p.add_argument("--version",action="version",version=f"NIGHTFALL {__version__}")
 sub=p.add_subparsers(dest="command")
 sub.add_parser("init"); sub.add_parser("agents"); sub.add_parser("update",help="check GitHub and apply a safe update"); sub.add_parser("doctor"); sub.add_parser("network"); sub.add_parser("bluetooth"); sub.add_parser("plugins"); sub.add_parser("models")
 en=sub.add_parser("engage"); ens=en.add_subparsers(dest="action"); cr=ens.add_parser("create"); cr.add_argument("--name",required=True)
 sc=sub.add_parser("scope"); scs=sc.add_subparsers(dest="action"); ad=scs.add_parser("add"); ad.add_argument("--engagement",type=int,required=True); ad.add_argument("--target",required=True)
 a=sub.add_parser("assess"); a.add_argument("--engagement",type=int,required=True); a.add_argument("--target",required=True)
 pl=sub.add_parser("plan"); pl.add_argument("--engagement",type=int,required=True)
 ex=sub.add_parser("explain"); ex.add_argument("--engagement",type=int,required=True); ex.add_argument("--send",action="store_true",help="send finding titles and descriptions to configured model provider")
 ag=sub.add_parser("agent",help="run the bounded AI security coordinator"); ag.add_argument("--engagement",type=int,required=True); ag.add_argument("--task",required=True); ag.add_argument("--approve",action="store_true",help="allow in-scope non-invasive target checks for this run")
 st=sub.add_parser("status"); st.add_argument("--engagement",type=int)
 rp=sub.add_parser("report"); rp.add_argument("--engagement",type=int,required=True)
 args=p.parse_args(argv)
 try:
  if not args.command: menu()
  elif args.command=="init": init_db()
  elif args.command=="update":
   ok,message=manual_update(); print(message); return 0 if ok or "up to date" in message.lower() else 1
  elif args.command=="agents":
   for x in AGENTS: print(f"{x['id']:14} {x['name']} — {x['role']}")
  elif args.command=="doctor": print(json.dumps({"python":sys.version,"workspace":str(data_dir()),"termux":bool(os.environ.get("TERMUX_VERSION")),"posture":local_posture()},indent=2))
  elif args.command=="network": print(json.dumps(network_posture(),indent=2))
  elif args.command=="bluetooth": print(json.dumps(bluetooth_scan(),indent=2))
  elif args.command=="plugins":
   items=list_plugins(); print(json.dumps(items,indent=2) if items else "No plugins installed. See docs/PLUGIN_API.md.")
  elif args.command=="models": print(json.dumps(model_status(),indent=2)); print("See docs/MODELS.md.")
  elif args.command=="engage" and args.action=="create": create_engagement(args.name)
  elif args.command=="scope" and args.action=="add": add_scope(args.engagement,args.target)
  elif args.command=="assess": assess(args.engagement,args.target)
  elif args.command=="plan": plan(args.engagement)
  elif args.command=="explain": explain(args.engagement,args.send)
  elif args.command=="agent": agent_command(args.engagement,args.task,args.approve)
  elif args.command=="status": status(args.engagement)
  elif args.command=="report": report(args.engagement)
  else: p.print_help()
 except (ValueError,PermissionError,OSError,RuntimeError) as exc: print(f"{RED}Error: {exc}{RESET}",file=sys.stderr); return 2
 return 0
if __name__=="__main__": raise SystemExit(main())
