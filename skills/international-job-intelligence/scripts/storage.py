"""Explicit opt-in local SQLite snapshots. No network, no writes outside specified DB."""
from pathlib import Path
import sqlite3,json,hashlib
from core import iso_date

def connect(path):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(p)
    db.execute('CREATE TABLE IF NOT EXISTS runs (run_id TEXT PRIMARY KEY, country TEXT NOT NULL, company TEXT, as_of TEXT NOT NULL, digest TEXT NOT NULL, payload TEXT NOT NULL)')
    db.execute('CREATE INDEX IF NOT EXISTS runs_scope ON runs(country,company,as_of)')
    db.execute('CREATE TABLE IF NOT EXISTS outreach (entity_id TEXT PRIMARY KEY, status TEXT NOT NULL, updated_on TEXT NOT NULL, note TEXT NOT NULL)')
    return db

def save(path,report):
    if not report['request'].get('persist'):raise ValueError('persistence requires request.persist=true')
    payload=json.dumps(report,sort_keys=True,ensure_ascii=False); digest=hashlib.sha256(payload.encode()).hexdigest();r=report['request']
    with connect(path) as db:
        prev=db.execute('SELECT digest FROM runs WHERE run_id=?',(report['run_id'],)).fetchone()
        if prev and prev[0]!=digest:raise ValueError('run_id collision; use a new run ID')
        db.execute('INSERT OR IGNORE INTO runs VALUES(?,?,?,?,?,?)',(report['run_id'],r['country'],r.get('company'),r['as_of'],digest,payload))
    return {'run_id':report['run_id'],'status':'already_saved' if prev else 'saved'}

def latest(path,country,company=None):
    if not Path(path).exists():return None
    with connect(path) as db:
        row=db.execute('SELECT payload FROM runs WHERE country=? AND company IS ? ORDER BY as_of DESC,rowid DESC LIMIT 1',(country,company)).fetchone()
    return json.loads(row[0]) if row else None

def freshness(report,as_of):
    days=(iso_date(as_of)-iso_date(report['request']['as_of'])).days
    return {'snapshot_age_days':days,'country_rules_revalidate':True,'register_revalidate':True,'jobs_revalidate':True,'contacts_stale':days<0 or days>30,'employer_policy_stale':days<0 or days>30,'note':'All cached findings are leads for the new run; re-open critical claims before marking verified.'}

def mark_outreach(path,id,status,updated_on,note):
    iso_date(updated_on)
    if status not in {'reviewed','contacted','replied','do_not_contact'}:raise ValueError('invalid outreach status')
    with connect(path) as db:db.execute('INSERT INTO outreach VALUES(?,?,?,?) ON CONFLICT(entity_id) DO UPDATE SET status=excluded.status,updated_on=excluded.updated_on,note=excluded.note',(id,status,updated_on,note))
