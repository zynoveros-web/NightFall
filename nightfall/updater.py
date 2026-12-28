"""Safe fast-forward self-updater for Git-based Termux installs."""
import os, subprocess, sys
from pathlib import Path
REPO=Path(__file__).resolve().parent.parent
BRANCH="main"
def _git(*args):
    return subprocess.run(["git",*args],cwd=REPO,text=True,capture_output=True,timeout=45)
def update_available():
    if not (REPO/".git").exists(): return False,"This installation is not a Git clone."
    try:
        fetch=_git("fetch","--quiet","origin",BRANCH)
        if fetch.returncode: return False,fetch.stderr.strip() or "Git fetch failed."
        local=_git("rev-parse","HEAD"); remote=_git("rev-parse","refs/remotes/origin/"+BRANCH)
        if local.returncode or remote.returncode: return False,"Could not compare local and GitHub revisions."
        return local.stdout.strip()!=remote.stdout.strip(),remote.stdout.strip()
    except (OSError,subprocess.SubprocessError) as exc: return False,str(exc)
def apply_update():
    if not (REPO/".git").exists(): return False,"This installation is not a Git clone."
    try:
        status=_git("status","--porcelain")
        if status.returncode: return False,"Could not inspect local changes."
        if status.stdout.strip(): return False,"Local changes detected. Update stopped to protect your edits."
        pull=_git("pull","--ff-only","origin",BRANCH)
        if pull.returncode: return False,pull.stderr.strip() or "Fast-forward update failed."
        return True,pull.stdout.strip() or "Already up to date."
    except (OSError,subprocess.SubprocessError) as exc: return False,str(exc)
def maybe_auto_update(argv=None):
    if os.environ.get("NIGHTFALL_AUTO_UPDATE","1").lower() in ("0","false","no","off"): return
    if os.environ.get("NIGHTFALL_UPDATE_RESTARTED")=="1": return
    available,detail=update_available()
    if not available:
        if detail and os.environ.get("NIGHTFALL_DEBUG_UPDATES")=="1": print("[NIGHTFALL updater] "+detail,file=sys.stderr)
        return
    print("\n[NIGHTFALL] Update detected on GitHub.")
    print("[NIGHTFALL] The current CLI process will be replaced after the update.")
    ok,message=apply_update()
    if not ok:
        print("[NIGHTFALL] Automatic update paused: "+message,file=sys.stderr); return
    print("[NIGHTFALL] Updated: "+message)
    print("[NIGHTFALL] Restarting with the new version...")
    env=os.environ.copy(); env["NIGHTFALL_UPDATE_RESTARTED"]="1"
    os.execvpe(sys.executable,[sys.executable,"-m","nightfall.cli",*(argv if argv is not None else sys.argv[1:])],env)
def manual_update():
    available,detail=update_available()
    if not available: return False,detail or "Already up to date."
    return apply_update()
