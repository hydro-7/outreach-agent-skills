"""Conservative duplicate detection. Do not merge uncertain identities or erase contradictions."""
from core import canonical_url, normalize

def duplicate_candidates(report):
    out=[]
    for section in ('employers','contacts','jobs'):
        seen={}
        for r in report[section]:
            if section=='employers':keys=[('entity',r['country'],normalize(r['registration_id'] or r['legal_name'] or r['name']))]
            elif section=='contacts':keys=[('profile',canonical_url(r['profile_url'])),('possible_name',r['employer_id'],normalize(r['name']),normalize(r['location']))]
            else:keys=[('req',r['employer_id'],normalize(r['req_id']) if r['req_id'] else None),('url',canonical_url(r['application_url'])),('possible_title',r['employer_id'],normalize(r['title']),normalize(r['location']))]
            for k in keys:
                if not k or not k[-1]:continue
                if k in seen and seen[k]!=r['id']:out.append({'section':section,'ids':[seen[k],r['id']],'key':list(k),'review_only':k[0].startswith('possible_'),'action':'Resolve source identity; preserve earliest credible original date and all contradictory evidence; do not merge distinct IDs without proof.'})
                else:seen[k]=r['id']
    return out
