from core import ROOT, schema_errors, in_window, age, iso_date, canonical_url, normalize
from ranking import weights, score
from zoneinfo import ZoneInfo
import json

PRIMARY={'government','employer','authorized_ats','professional'}
EMP={'employer','authorized_ats'}

def validate(report):
    errors=schema_errors(report,json.loads((ROOT/'schemas/report.schema.json').read_text()))
    if errors:return errors
    req=report['request']; d=req['as_of']; tz=req['timezone']; c=req['country']
    try:ZoneInfo(tz); ew=weights(req,'employer');cw=weights(req,'contact')
    except Exception as e:return [f'request: {e}']
    if req['mode']=='A' and (report['contacts'] or report['jobs']):errors.append('Mode A should not include Mode B records')
    evid={}; entities={}; people={}; jobs={}
    for section,target in [('evidence',evid),('employers',entities),('contacts',people),('jobs',jobs)]:
        for r in report[section]:
            if r['id'] in target:errors.append(f'{section}: duplicate id {r["id"]}')
            target[r['id']]=r
            if r['country']!=c:errors.append(f'{r["id"]}: country mismatch')
    all_ids=set(entities)|set(people)|set(jobs)
    if len(all_ids)!=len(entities)+len(people)+len(jobs):errors.append('entity/contact/job IDs must be distinct')
    for e in evid.values():
        id=e['id']
        if e['subject_id'] not in all_ids and e['subject_id']!='country:'+c:errors.append(f'{id}: unresolved subject')
        if age(e['retrieved_at'],d,tz)<0:errors.append(f'{id}: future retrieval')
        for k in ('published_on','effective_on'):
            if k=='published_on' and e[k] and iso_date(e[k])>iso_date(d):errors.append(f'{id}: future publication')
        if e['status']=='verified' and e['access']!='direct':errors.append(f'{id}: verified evidence requires direct access')
        if e['access']=='blocked' and e['status']!='lead':errors.append(f'{id}: blocked evidence cannot be verified/contradicted')
        if e['confidence']=='High' and (e['access']!='direct' or e['status']!='verified'):errors.append(f'{id}: high confidence requires direct verified evidence')
        for x in e['contradictions']:
            if x==id or x not in evid:errors.append(f'{id}: invalid contradiction {x}')
    def check_ids(ids,who):
        for x in ids:
            if x not in evid:errors.append(f'{who}: missing evidence {x}')
    def good(r,kind,cats=None,days=None,link=None,subjects=None):
        allowed=set(subjects or [r['id']]); ids=r['evidence_refs'].get(kind,[])
        for x in ids:
            e=evid.get(x)
            if not e or e['claim_kind']!=kind or e['subject_id'] not in allowed or e['country']!=c or e['access']!='direct' or e['status']!='verified' or e['confidence'] in ('Low','Unverified'):continue
            if cats and e['category'] not in cats:continue
            if days is not None and not 0<=age(e['retrieved_at'],d,tz)<=days:continue
            if link and canonical_url(e['url'])!=canonical_url(link):continue
            return True
        return False
    def need(r,kind,cats=None,days=None,link=None,subjects=None):
        if not good(r,kind,cats,days,link,subjects):errors.append(f'{r["id"]}: missing qualifying {kind} evidence')
    def basic(r):
        for k,ids in r['evidence_refs'].items():
            check_ids(ids,r['id']+'.'+k)
            for x in ids:
                if x in evid and evid[x]['claim_kind']!=k:errors.append(f'{r["id"]}: wrong evidence kind for {k}: {x}')
                if x in evid and evid[x]['subject_id'] not in {r['id'],r.get('employer_id'),'country:'+c}:errors.append(f'{r["id"]}: evidence for unrelated subject {x}')
    def factors(r,w):
        if set(r['factors'])!=set(w):errors.append(f'{r["id"]}: factor keys must match weights')
        for k,f in r['factors'].items():
            check_ids(f['evidence_ids'],r['id']+'.factor.'+k)
            if f['value'] is not None and not f['evidence_ids']:errors.append(f'{r["id"]}: assessed factor {k} requires evidence')
            if f['value'] is not None and not any(evid.get(x,{}).get('status')=='verified' for x in f['evidence_ids']):errors.append(f'{r["id"]}: assessed factor {k} requires verified evidence')
            if any(evid[x]['subject_id'] not in {r['id'],r.get('employer_id'),'country:'+c} for x in f['evidence_ids'] if x in evid):errors.append(f'{r["id"]}: unrelated factor evidence')
        if 'score' in r and r['score']!=score(r['factors'],w):errors.append(f'{r["id"]}: stale or incorrect computed score')
    for route in report['country_assessment']:
        check_ids(route['evidence_ids'],'country assessment')
        if route['eligibility']!='unknown' and not any(evid.get(x,{}).get('category')=='government' and evid[x]['claim_kind']=='route' and evid[x]['subject_id']=='country:'+c and evid[x]['status']=='verified' and evid[x]['access']=='direct' and 0<=age(evid[x]['retrieved_at'],d,tz)<=7 for x in route['evidence_ids']):errors.append('country assessment: current government route evidence required')
    seen=set()
    for r in entities.values():
        basic(r);factors(r,ew)
        k=(c,normalize(r['registration_id'] or r['legal_name'] or r['name']))
        if k in seen:errors.append(f'{r["id"]}: duplicate employer identity; resolve before release')
        seen.add(k)
        negative=r['route_eligibility']=='incompatible' or r['authorization']=='incompatible' or r['current_support']=='negative' or r['candidate_fit']=='mismatch'
        if negative and r['tier']!='excluded':errors.append(f'{r["id"]}: incompatibility must override tier')
        if r['tier']!='excluded':need(r,'entity',{'government','employer'})
        if r['careers_url']:need(r,'careers',EMP,link=r['careers_url'])
        if r['route_eligibility']!='unknown':need(r,'route',{'government'},7,subjects=[r['id'],'country:'+c])
        if r['authorization'] in ('verified','not_required','incompatible'):need(r,'authorization',{'government'},7,subjects=[r['id'],'country:'+c] if r['authorization']=='not_required' else [r['id']])
        if r['current_support']=='confirmed':need(r,'support',EMP,30)
        if r['current_support']=='negative':need(r,'restriction',EMP,30)
        if r['history'] in ('recent','historical'):need(r,'history',PRIMARY|{'news'})
        if r['hiring_signals']:need(r,'hiring',PRIMARY|{'news'})
        if r['latest_evidence_date'] and iso_date(r['latest_evidence_date'])>iso_date(d):errors.append(f'{r["id"]}: future evidence date')
        if r['tier']=='verified_compatible':
            if not(r['legal_name'] and r['route'] and r['locations'] and r['technical_roles'] and r['careers_url'] and r['route_eligibility']=='compatible' and r['authorization'] in ('verified','not_required') and r['current_support'] in ('confirmed','independent_rights') and r['candidate_fit']=='match' and not r['material_conflict'] and r['confidence'] in ('High','Medium')):errors.append(f'{r["id"]}: verified employer gate failed')
            if req['candidate']['years_experience'] is None or not req['candidate']['skills']:errors.append(f'{r["id"]}: missing candidate profile for verified employer')
            if r['current_support']=='independent_rights' and (req['candidate'].get('work_authorization') or {}).get(c)!='confirmed':errors.append(f'{r["id"]}: independent rights not provided')
    seen=set()
    for r in people.values():
        basic(r);factors(r,cw)
        if r['employer_id'] not in entities:errors.append(f'{r["id"]}: unknown employer')
        u=canonical_url(r['profile_url'])
        if u and u in seen:errors.append(f'{r["id"]}: duplicate profile URL')
        if u:seen.add(u)
        if r['status']=='verified':
            if not(r['profile_url'] and r['designation'] and (r['team'] or r['location']) and r['profile_access']=='direct' and r['affiliation'] in ('current','external_link_verified') and r['last_verified'] and 0<=(iso_date(d)-iso_date(r['last_verified'])).days<=30 and not r['material_conflict'] and r['confidence'] in ('High','Medium')):errors.append(f'{r["id"]}: verified contact gate failed')
            need(r,'profile',{'professional','employer'},30,link=r['profile_url']);need(r,'affiliation',{'professional','employer','agency'},30);need(r,'title',{'professional','employer','agency'},30)
            if r['location']:need(r,'location',{'professional','employer','agency'},30)
            if r['team']:need(r,'team',{'professional','employer','agency'},30)
            if r['affiliation']=='external_link_verified' and r['category']!='external_consultant':errors.append(f'{r["id"]}: external affiliation requires consultant category')
    seen_req=set();seen_url=set()
    for r in jobs.values():
        basic(r)
        if r['employer_id'] not in entities:errors.append(f'{r["id"]}: unknown employer')
        key=(r['employer_id'],normalize(r['req_id']));u=canonical_url(r['application_url'])
        if r['req_id'] and key in seen_req:errors.append(f'{r["id"]}: duplicate requisition')
        if u and u in seen_url:errors.append(f'{r["id"]}: duplicate application URL')
        if r['req_id']:seen_req.add(key)
        if u:seen_url.add(u)
        if r['recruiter_id'] and (r['recruiter_id'] not in people or people[r['recruiter_id']]['employer_id']!=r['employer_id']):errors.append(f'{r["id"]}: invalid recruiter relation')
        if r['status']=='verified':
            if not(r['application_url'] and r['location'] and r['experience_requirements'] and r['seniority'] and r['technical_requirements'] and r['match_rationale'] and r['candidate_match']=='match' and r['open_status']=='open' and r['open_checked_at'] and age(r['open_checked_at'],d,tz)==0 and r['date_basis'] in ('original_employer','original_attributable_announcement') and in_window(r['original_date'],d) and r['immigration'] in ('supported','not_excluded_unknown_support','independent_rights') and not r['material_conflict'] and r['confidence'] in ('High','Medium')):errors.append(f'{r["id"]}: verified job hard gate failed')
            if req['candidate']['years_experience'] is None or not req['candidate']['skills']:errors.append(f'{r["id"]}: candidate experience/skills unknown')
            if r['immigration']=='independent_rights' and (req['candidate'].get('work_authorization') or {}).get(c)!='confirmed':errors.append(f'{r["id"]}: independent rights not provided')
            if r['immigration']=='supported':need(r,'support',EMP,0)
            need(r,'entity',EMP,0);need(r,'location',EMP,0);need(r,'open_status',EMP,0);need(r,'application',EMP,0,link=r['application_url']);need(r,'original_date',EMP|{'professional'},7);need(r,'requirements',EMP,0)
            date_sources=[evid[x] for x in r['evidence_refs'].get('original_date',[]) if x in evid and evid[x]['subject_id']==r['id'] and evid[x]['access']=='direct' and evid[x]['status']=='verified' and evid[x]['category'] in EMP|{'professional'}]
            originals={e['published_on'] for e in date_sources if e['published_on']}
            if originals!={r['original_date']}:errors.append(f'{r["id"]}: original date evidence missing or conflicting')
            if r['date_basis']=='original_employer' and not any(e['category'] in EMP and e['published_on']==r['original_date'] for e in date_sources):errors.append(f'{r["id"]}: original employer date requires employer/ATS evidence')
            if r['salary']:need(r,'salary',EMP,0)
            if r['recruiter_id']:need(r,'recruiter_link',EMP|{'professional'},30)
    if any(r['tier']=='verified_compatible' for r in entities.values()) or any(r['status']=='verified' for r in list(people.values())+list(jobs.values())):
        if report['audit']['second_pass']!='completed':errors.append('verified results require completed second pass')
        if not report['audit']['live_research']:errors.append('verified results require live research; fixtures are not publishable')
    return errors
