#!/usr/bin/env python3
"""Offline CLI. Exits nonzero on validation failures. Does not search the web."""
import argparse,json,sys
from pathlib import Path
from core import window,iso_date
from validation import validate
from ranking import rank_report
from dedup import duplicate_candidates
from storage import save,latest,freshness,mark_outreach

def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def emit(obj,out=None):
    s=json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
    if out:Path(out).write_text(s,encoding='utf-8')
    else:print(s,end='')
def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='cmd',required=True)
    w=s.add_parser('window');w.add_argument('--as-of',required=True)
    for cmd in ('validate','rank','duplicates','save'):
        q=s.add_parser(cmd);q.add_argument('report')
        if cmd=='rank':q.add_argument('--out')
        if cmd=='save':q.add_argument('--db',required=True)
    q=s.add_parser('latest');q.add_argument('--db',required=True);q.add_argument('--country',required=True);q.add_argument('--company');q.add_argument('--as-of',required=True);q.add_argument('--out')
    q=s.add_parser('mark-outreach');q.add_argument('--db',required=True);q.add_argument('--id',required=True);q.add_argument('--status',required=True);q.add_argument('--as-of',required=True);q.add_argument('--note',required=True)
    a=p.parse_args()
    try:
        if a.cmd=='window':lo,hi=window(a.as_of);emit({'from':lo.isoformat(),'through':hi.isoformat(),'calendar_dates':14});return 0
        if a.cmd=='latest':
            iso_date(a.as_of);r=latest(a.db,a.country,a.company);emit({'report':r,'freshness':freshness(r,a.as_of) if r else None},a.out);return 0
        if a.cmd=='mark-outreach':mark_outreach(a.db,a.id,a.status,a.as_of,a.note);emit({'status':'recorded locally; no outreach sent'});return 0
        r=read(a.report)
        if a.cmd=='duplicates':emit(duplicate_candidates(r));return 0
        errs=validate(r)
        if errs:emit({'valid':False,'errors':errs});return 1
        if a.cmd=='validate':emit({'valid':True,'warning':'Structural/evidence-reference checks only; source truth and link access require live audit.'})
        elif a.cmd=='rank':
            ranked=rank_report(r);errs=validate(ranked)
            if errs:emit({'valid':False,'errors':errs});return 1
            emit(ranked,a.out)
        elif a.cmd=='save':emit(save(a.db,r))
        return 0
    except (OSError,ValueError,TypeError,KeyError,AttributeError) as e:emit({'error':str(e)});return 2
if __name__=='__main__':sys.exit(main())
