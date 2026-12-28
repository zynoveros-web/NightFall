"""Plugin inventory. Plugin code is never auto-executed."""
import json
from .store import data_dir
def list_plugins():
 root=data_dir()/"plugins"; root.mkdir(parents=True,exist_ok=True); found=[]
 for manifest in sorted(root.glob("*/plugin.json")):
  try:
   item=json.loads(manifest.read_text(encoding="utf-8")); found.append({"name":item.get("name",manifest.parent.name),"version":item.get("version","unknown"),"description":item.get("description","")})
  except (OSError,json.JSONDecodeError): found.append({"name":manifest.parent.name,"error":"Invalid manifest"})
 return found
