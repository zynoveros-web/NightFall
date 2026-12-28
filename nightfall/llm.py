"""Optional OpenAI-compatible report explanation. Never executes actions."""
import json,os,urllib.request,urllib.error

def model_status():
    base=os.environ.get("NIGHTFALL_LLM_BASE_URL","https://api.openai.com/v1").rstrip("/")
    model=os.environ.get("NIGHTFALL_LLM_MODEL","")
    key=os.environ.get("NIGHTFALL_LLM_API_KEY","")
    configured=bool(model and (key or "localhost" in base or "127.0.0.1" in base))
    return {"base_url":base,"model":model or None,"api_key_present":bool(key),"configured":configured}

def explain_findings(findings):
    status=model_status()
    if not status["configured"]:
        raise RuntimeError("Optional AI is not configured. Set NIGHTFALL_LLM_MODEL and NIGHTFALL_LLM_API_KEY (or a local endpoint) first.")
    base=status["base_url"]
    endpoint=base if base.endswith("/chat/completions") else base+"/chat/completions"
    compact=[{"target":x["target"],"severity":x["severity"],"title":x["title"],"detail":x["detail"]} for x in findings]
    payload={"model":status["model"],"temperature":0.2,"messages":[
      {"role":"system","content":"You are NIGHTFALL's defensive security report analyst. Explain only the supplied observations. Distinguish confirmed facts from hypotheses. Give practical defensive remediation. Never suggest exploitation, credential attacks, stealth, persistence, or unauthorized access."},
      {"role":"user","content":"Analyze these assessment observations and provide a concise prioritized defensive summary:\n"+json.dumps(compact,ensure_ascii=False)}
    ]}
    headers={"Content-Type":"application/json"}
    key=os.environ.get("NIGHTFALL_LLM_API_KEY")
    if key: headers["Authorization"]="Bearer "+key
    request=urllib.request.Request(endpoint,data=json.dumps(payload).encode(),headers=headers,method="POST")
    try:
        with urllib.request.urlopen(request,timeout=45) as response:
            result=json.loads(response.read().decode())
        return result["choices"][0]["message"]["content"]
    except (urllib.error.URLError,KeyError,IndexError,ValueError) as exc:
        raise RuntimeError(f"AI provider request failed: {exc}") from exc
