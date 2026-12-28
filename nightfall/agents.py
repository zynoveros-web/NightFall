"""Specialist agents: non-invasive, evidence-backed checks only."""
import datetime as dt,json,socket,ssl,urllib.request,urllib.error,shutil,subprocess
from .scope import require_scope
AGENTS=[
 {"id":"coordinator","name":"Nightfall Coordinator","role":"Scope-aware workflow coordination"},
 {"id":"recon","name":"Recon Agent","role":"DNS resolution and endpoint metadata"},
 {"id":"web_audit","name":"Web Audit Agent","role":"Defensive HTTP response-header review"},
 {"id":"tls_audit","name":"TLS Audit Agent","role":"Certificate and TLS validation"},
 {"id":"blue_cell","name":"Blue Cell Agent","role":"Local Android, network, and Bluetooth posture"},
 {"id":"verifier","name":"Finding Verifier","role":"Checks evidence completeness and marks items for human review"},
 {"id":"reporter","name":"Report Agent","role":"Structured assessment reporting"}]
def finding(target,agent,title,severity,detail,evidence):
 return {"target":target,"agent":agent,"title":title,"severity":severity,"detail":detail,"evidence":evidence,"created_at":dt.datetime.now(dt.timezone.utc).isoformat()}
def verify_findings(items):
 required=("target","agent","title","severity","detail","evidence","created_at")
 for item in items:
  item["verification_status"]="evidence_complete" if all(str(item.get(k,"")).strip() for k in required) else "needs_human_review"
 return items
class _NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl): return None
def assess_target(target,allowed):
 host=require_scope(target,allowed); out=[]
 try:
  ips=sorted({x[4][0] for x in socket.getaddrinfo(host,None,proto=socket.IPPROTO_TCP)})
  out.append(finding(host,"recon","DNS records resolved","INFO",f"Resolved {len(ips)} address(es).",", ".join(ips)))
 except OSError as e: out.append(finding(host,"recon","DNS resolution failed","INFO",str(e),"Resolver error"))
 try:
  req=urllib.request.Request("https://"+host,headers={"User-Agent":"NIGHTFALL/2.0 defensive-audit"},method="GET")
  opener=urllib.request.build_opener(_NoRedirect)
  try: response=opener.open(req,timeout=8)
  except urllib.error.HTTPError as e: response=e
  with response:
   headers={k.lower():v for k,v in response.headers.items()}; status=getattr(response,"status",getattr(response,"code",None))
  out.append(finding(host,"web_audit",f"HTTPS endpoint responded (HTTP {status})","INFO","Redirects are not followed, keeping the request within the approved host.",json.dumps(headers,sort_keys=True)))
  checks={"strict-transport-security":("HSTS header absent","LOW"),"content-security-policy":("Content-Security-Policy header absent","LOW"),"x-content-type-options":("X-Content-Type-Options header absent","INFO"),"referrer-policy":("Referrer-Policy header absent","INFO")}
  for key,(label,severity) in checks.items():
   if key not in headers: out.append(finding(host,"web_audit",label,severity,"Header not observed; applicability depends on application architecture.",f"HTTP {status}; checked {key}"))
 except Exception as e: out.append(finding(host,"web_audit","HTTPS request unavailable","INFO","Could not establish HTTPS; this is not proof of a vulnerability.",str(e)))
 try:
  ctx=ssl.create_default_context()
  with socket.create_connection((host,443),timeout=8) as raw:
   with ctx.wrap_socket(raw,server_hostname=host) as conn:
    cert=conn.getpeercert(); proto=conn.version(); cipher=conn.cipher()
  evidence={"subject":cert.get("subject"),"issuer":cert.get("issuer"),"notAfter":cert.get("notAfter"),"tls":proto,"cipher":cipher[0] if cipher else None}
  out.append(finding(host,"tls_audit","TLS certificate verified","INFO",f"Negotiated {proto}.",json.dumps(evidence,default=str)))
 except Exception as e: out.append(finding(host,"tls_audit","TLS validation failed","MEDIUM","TLS verifier could not validate the connection. Confirm reachability and certificate chain.",str(e)))
 return out
def local_posture():
 import os,platform
 data={"platform":platform.platform(),"python":platform.python_version(),"termux":bool(os.environ.get("TERMUX_VERSION"))}
 try: data["routes"]=subprocess.run(["ip","route"],capture_output=True,text=True,timeout=3).stdout.strip()
 except Exception: data["routes"]="unavailable"
 return data
def network_posture():
 data={}
 for key,command in (("routes",["ip","route"]),("neighbor_cache",["ip","neigh"])):
  try: data[key]=subprocess.run(command,capture_output=True,text=True,timeout=4).stdout.strip() or "No entries"
  except Exception: data[key]="unavailable"
 return data
def bluetooth_scan():
 if not shutil.which("termux-bluetooth-scan"):
  return {"available":False,"message":"Install the Termux:API Android app, then run pkg install termux-api and grant nearby-device permissions."}
 try:
  result=subprocess.run(["termux-bluetooth-scan"],capture_output=True,text=True,timeout=30)
  return {"available":True,"output":result.stdout.strip() or result.stderr.strip() or "No scan results"}
 except subprocess.TimeoutExpired:
  return {"available":False,"message":"Bluetooth scan timed out."}
 except Exception as exc:
  return {"available":False,"message":str(exc)}
