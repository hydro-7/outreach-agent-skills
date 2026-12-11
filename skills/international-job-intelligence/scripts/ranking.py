from core import CONFIG

TIERS={'verified_compatible':0,'promising':1,'investigate':2,'excluded':3,'verified':0,'uncertain':1}
CONF={'High':0,'Medium':1,'Low':2,'Unverified':3}

def weights(request,kind):
    key=kind+'_weights'; default=CONFIG[key]; w=request.get(key,default)
    if set(w)!=set(default) or any(type(x) not in (int,float) or x<=0 for x in w.values()) or abs(sum(w.values())-100)>1e-8:raise ValueError(f'invalid {key}: use all expected positive weights totaling 100')
    return w

def score(factors,w):
    known=0; total=0
    for k,weight in w.items():
        v=factors.get(k,{}).get('value')
        if v is not None:
            if type(v) is not int or not 0<=v<=4:raise ValueError(f'invalid factor {k}')
            known+=weight;total+=weight*v/4
    return dict(observed=round(100*total/known,2) if known else None,lower=round(total,2),upper=round(total+100-known,2),coverage=round(known,2))

def rank_report(report):
    for section,kind in [('employers','employer'),('contacts','contact')]:
        w=weights(report['request'],kind)
        for r in report[section]:r['score']=score(r['factors'],w)
        report[section].sort(key=lambda r:(TIERS[r.get('tier',r.get('status'))],-r['score']['lower'],-(r['score']['observed'] if r['score']['observed'] is not None else -1),CONF[r['confidence']],-r['score']['coverage'],r['id']))
        for i,r in enumerate(report[section],1):r['rank']=i
    return report
