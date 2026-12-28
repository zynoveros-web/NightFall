"""Local SQLite workspace."""
from pathlib import Path
import os,sqlite3
def data_dir():
 p=Path(os.environ.get("NIGHTFALL_HOME",str(Path.home()/".nightfall"))); p.mkdir(parents=True,exist_ok=True); return p
def connect():
 db=sqlite3.connect(data_dir()/"nightfall.db"); db.row_factory=sqlite3.Row
 db.executescript("""
 CREATE TABLE IF NOT EXISTS engagements(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'active',created_at TEXT NOT NULL);
 CREATE TABLE IF NOT EXISTS scope(id INTEGER PRIMARY KEY AUTOINCREMENT,engagement_id INTEGER NOT NULL,target TEXT NOT NULL,added_at TEXT NOT NULL,UNIQUE(engagement_id,target));
 CREATE TABLE IF NOT EXISTS findings(id INTEGER PRIMARY KEY AUTOINCREMENT,engagement_id INTEGER NOT NULL,target TEXT NOT NULL,agent TEXT NOT NULL,title TEXT NOT NULL,severity TEXT NOT NULL,detail TEXT NOT NULL,evidence TEXT NOT NULL,created_at TEXT NOT NULL);
 """); db.commit(); return db
