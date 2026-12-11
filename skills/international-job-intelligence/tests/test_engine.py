"""Synthetic fixtures ONLY. No claims or URLs below represent real researched results."""
import unittest,sys,json,tempfile,copy,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from core import CONFIG,window,in_window,canonical_url,public_url,schema_errors,ROOT
from validation import validate
from ranking import rank_report,score,weights
from dedup import duplicate_candidates
from storage import save,latest,freshness,mark_outreach
D='2026-12-11';T=D+'T12:00:00+00:00'
# Real domains used solely for URL syntax in synthetic records; paths are invented test strings.
BASE='https://www.gov.uk/fixture-not-a-real-record/'
def factors(k):return {x:{'value':None,'reason':'Unknown in synthetic fixture','evidence_ids':[]} for x in CONFIG[k+'_weights']}
def fixture(mode='B',with_job=True,with_contact=True):
    candidate=copy.deepcopy(CONFIG['candidate']);candidate.update(years_experience=2,skills=['Python'],seniority='junior');candidate['provenance'].update(years_experience='synthetic',skills='synthetic')
    r=dict(run_id='synthetic-fixture-never-publish',request=dict(mode=mode,country='NL',company='Fixture company' if mode=='B' else None,as_of=D,timezone='UTC',candidate=candidate),country_assessment=[],evidence=[],employers=[],contacts=[],jobs=[],audit=dict(searches=[],coverage={},limitations=['Synthetic test only'],excluded_summary=[],stop_reason='fixture',second_pass='completed',live_research=True),next_actions=[])
    # live_research true in this in-memory fixture ONLY to exercise verified gates.
    def add(row,kind,cat='employer',url=None,pub=None,subject=None):
        eid=f'e{len(r["evidence"])}';r['evidence'].append(dict(id=eid,subject_id=subject or row['id'],country='NL',claim_kind=kind,claim='Synthetic claim',url=url or BASE+eid,title='Synthetic test',publisher='Synthetic',category=cat,excerpt='Synthetic evidence — not real',published_on=pub,effective_on=None,retrieved_at=T,access='direct',status='verified',confidence='High',origin_key=eid,contradictions=[]));row['evidence_refs'].setdefault(kind,[]).append(eid);return eid
    common=dict(country='NL',confidence='Medium',material_conflict=False,reason='synthetic')
    e=dict(**common,id='employer-1',evidence_refs={},name='Fixture',legal_name='Fixture BV',registration_id='12345',industry='Software',locations=['Amsterdam'],technical_roles=['SWE'],careers_url=BASE+'careers',route='HSM',route_eligibility='compatible',authorization='verified',history='recent',current_support='confirmed',candidate_fit='match',hiring_signals=['synthetic'],latest_evidence_date=D,tier='verified_compatible',next_action='synthetic',factors=factors('employer'))
    r['employers'].append(e)
    for k,cat,url,pub in [('entity','employer',None,None),('careers','employer',e['careers_url'],None),('route','government',None,None),('authorization','government',None,None),('history','employer',None,'2026-08-01'),('support','employer',None,D),('hiring','employer',None,D)]:add(e,k,cat,url,pub)
    if mode=='B' and with_contact:
        p=dict(**common,id='person-1',employer_id=e['id'],evidence_refs={},name='Synthetic Person',designation='Technical recruiter',team='Engineering recruiting',location='Amsterdam',category='technical_recruiter',profile_url=BASE+'professional',profile_access='direct',affiliation='current',last_verified=D,status='verified',outreach='Ask about role support',hiring_or_relocation_evidence=None,factors=factors('contact'));r['contacts'].append(p)
        for k in ['profile','affiliation','title','team','location']:add(p,k,'professional',p['profile_url'] if k=='profile' else None)
    if mode=='B' and with_job:
        j=dict(**common,id='job-1',employer_id=e['id'],evidence_refs={},title='Software Engineer',location='Amsterdam',req_id='REQ1',application_url=BASE+'job',original_date='2026-12-01',date_basis='original_employer',open_status='open',open_checked_at=T,experience_requirements='1–3 years',seniority='junior',technical_requirements=['Python'],other_requirements=[],salary=None,immigration='supported',candidate_match='match',match_rationale='synthetic supplied 2 years and Python',recruiter_id=None,status='verified');r['jobs'].append(j)
        for k in ['entity','location','open_status','application','original_date','requirements','support']:add(j,k,'employer',j['application_url'] if k=='application' else None,j['original_date'] if k=='original_date' else None)
    return r
class TestEngine(unittest.TestCase):
    def assertInvalid(self,r,fragment=None):
        errs=validate(r);self.assertTrue(errs)
        if fragment:self.assertTrue(any(fragment in x for x in errs),errs)
    def test_01_valid_register_country(self):self.assertEqual(validate(fixture('A')),[])
    def test_02_nonconventional_route(self):
        r=fixture('A');e=r['employers'][0];e['authorization']='not_required';e['route']='contract supported';self.assertEqual(validate(r),[])
    def test_03_historical_not_current(self):
        r=fixture('A');r['employers'][0]['current_support']='unknown';self.assertInvalid(r,'verified employer gate');r['employers'][0]['tier']='promising';self.assertEqual(validate(r),[])
    def test_04_negative_overrides_score(self):
        r=fixture('A');r['employers'][0]['route_eligibility']='incompatible';self.assertInvalid(r,'override tier')
    def test_05_wrong_country_subsidiary(self):
        r=fixture();r['jobs'][0]['country']='DE';self.assertInvalid(r,'country mismatch')
    def test_06_date_window_boundaries(self):
        self.assertEqual(tuple(x.isoformat() for x in window(D)),('2026-11-28',D));self.assertTrue(in_window('2026-11-28',D));self.assertFalse(in_window('2026-11-27',D));self.assertFalse(in_window('2026-12-12',D))
    def test_07_old_job(self):
        r=fixture();r['jobs'][0]['original_date']='2026-11-01';self.assertInvalid(r,'job hard gate')
    def test_08_repost(self):
        r=fixture();r['jobs'][0]['date_basis']='repost';self.assertInvalid(r,'job hard gate')
    def test_09_missing_date(self):
        r=fixture();r['jobs'][0]['original_date']=None;self.assertInvalid(r,'job hard gate')
    def test_10_closed_job(self):
        r=fixture();r['jobs'][0]['open_status']='closed';self.assertInvalid(r,'job hard gate')
    def test_11_experience_mismatch(self):
        r=fixture();r['jobs'][0]['candidate_match']='mismatch';self.assertInvalid(r,'job hard gate')
    def test_12_url_missing_identity_proof(self):
        r=fixture();r['contacts'][0]['profile_url']=BASE+'unverified';self.assertInvalid(r,'profile evidence')
    def test_13_former_employee(self):
        r=fixture();r['contacts'][0]['affiliation']='former';self.assertInvalid(r,'contact gate')
    def test_14_conflicting_immigration(self):
        r=fixture();r['employers'][0]['material_conflict']=True;self.assertInvalid(r,'verified employer gate')
    def test_15_duplicate_jobs(self):
        r=fixture();j=copy.deepcopy(r['jobs'][0]);j['id']='job-2';j['application_url']+='?utm_source=board';r['jobs'].append(j);self.assertInvalid(r,'duplicate requisition');self.assertTrue(duplicate_candidates(r))
    def test_16_duplicate_contacts(self):
        r=fixture();p=copy.deepcopy(r['contacts'][0]);p['id']='person-2';r['contacts'].append(p);self.assertInvalid(r,'duplicate profile')
    def test_17_missing_candidate(self):
        r=fixture();r['request']['candidate']['years_experience']=None;self.assertInvalid(r,'candidate experience/skills unknown')
    def test_18_contacts_without_jobs(self):self.assertEqual(validate(fixture(with_job=False)),[])
    def test_19_jobs_without_contacts(self):self.assertEqual(validate(fixture(with_contact=False)),[])
    def test_20_blocked_profile(self):
        r=fixture();r['contacts'][0]['profile_access']='index';self.assertInvalid(r,'contact gate')
    def test_21_unknown_score(self):
        w=CONFIG['employer_weights'];f=factors('employer');self.assertEqual(score(f,w),dict(observed=None,lower=0,upper=100,coverage=0));f['visa']['value']=4;self.assertEqual(score(f,w),dict(observed=100,lower=30,upper=100,coverage=30))
    def test_22_rank_deterministic(self):
        r=fixture();self.assertEqual(validate(rank_report(r)),[]);self.assertEqual(r['employers'][0]['rank'],1)
    def test_23_public_urls(self):
        self.assertFalse(public_url('http://127.0.0.1/test'));self.assertFalse(public_url('https://example.com/a'));self.assertFalse(public_url('javascript:alert(1)'));self.assertEqual(canonical_url(BASE+'job?utm_campaign=a&job=1'),BASE+'job?job=1')
    def test_24_missing_evidence(self):
        r=fixture();r['jobs'][0]['evidence_refs']['requirements']=['missing'];self.assertInvalid(r,'missing evidence')
    def test_25_not_live(self):
        r=fixture();r['audit']['live_research']=False;self.assertInvalid(r,'require live research')
    def test_26_stale_open(self):
        r=fixture();r['jobs'][0]['open_checked_at']='2026-12-10T12:00:00+00:00';self.assertInvalid(r,'job hard gate')
    def test_27_date_evidence_mismatch(self):
        r=fixture();r['jobs'][0]['original_date']='2026-12-10';self.assertInvalid(r,'original date evidence')
    def test_28_storage_opt_in_and_idempotence(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'db.sqlite';r=fixture()
            with self.assertRaises(ValueError):save(path,r)
            r['request']['persist']=True;self.assertEqual(save(path,r)['status'],'saved');self.assertEqual(save(path,r)['status'],'already_saved');self.assertEqual(latest(path,'NL','Fixture company')['run_id'],r['run_id']);self.assertTrue(freshness(r,'2027-02-01')['contacts_stale']);mark_outreach(path,'person-1','reviewed',D,'fixture')
    def test_29_unverified_evidence(self):
        r=fixture();r['evidence'][0]['access']='index';self.assertInvalid(r,'verified evidence requires direct')
    def test_30_missing_second_pass(self):
        r=fixture();r['audit']['second_pass']='partial';self.assertInvalid(r,'second pass')
    def test_31_unknown_work_rights(self):
        r=fixture();r['jobs'][0]['immigration']='independent_rights';r['request']['candidate']['work_authorization']={'NL':'unknown'};self.assertInvalid(r,'independent rights not provided')
    def test_32_no_req_id_duplicate_check(self):
        r=fixture();r['jobs'][0]['req_id']=None;self.assertEqual(duplicate_candidates(r),[])
    def test_33_invalid_request(self):
        r=fixture();r['request']['company']=None;self.assertInvalid(r,'company')
    def test_34_wrong_subject(self):
        r=fixture();r['jobs'][0]['evidence_refs']['entity']=r['employers'][0]['evidence_refs']['entity'];self.assertInvalid(r,'qualifying entity evidence')
    def test_35_unknown_support_not_confirmed(self):
        r=fixture();r['jobs'][0]['immigration']='not_excluded_unknown_support';self.assertEqual(validate(r),[])
    def test_36_explicit_exclusion(self):
        r=fixture();r['jobs'][0]['immigration']='incompatible';self.assertInvalid(r,'job hard gate')
    def test_37_duplicate_title_different_req_review_only(self):
        r=fixture();j=copy.deepcopy(r['jobs'][0]);j['id']='job-2';j['req_id']='REQ2';j['application_url']=BASE+'job2';r['jobs'].append(j);self.assertTrue(all(x['review_only'] for x in duplicate_candidates(r)))
    def test_38_source_registry(self):
        registry=json.loads((ROOT/'references/source-registry.json').read_text());ids=[x['id'] for x in registry['sources']];self.assertEqual(len(ids),len(set(ids)));self.assertTrue(all(public_url(x['url']) for x in registry['sources'] if x['url']));self.assertEqual(len(list((ROOT/'references/country-playbooks').glob('[a-z][a-z].md'))),25)
if __name__=='__main__':unittest.main()
