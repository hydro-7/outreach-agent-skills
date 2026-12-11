"""Deterministic, offline helpers. Evidence meaning is assessed by the agent, not this code."""
from datetime import date, datetime, timedelta
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
import json, re
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT/'assets/default-config.json').read_text())

def iso_date(s):
    if not isinstance(s,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',s): raise ValueError('expected ISO date YYYY-MM-DD')
    return date.fromisoformat(s)
def timestamp(s):
    if not isinstance(s,str): raise ValueError('expected timestamp')
    d=datetime.fromisoformat(s.replace('Z','+00:00'))
    if d.tzinfo is None: raise ValueError('timezone offset required')
    return d

def window(as_of):
    d=iso_date(as_of); return d-timedelta(days=13),d

def in_window(posted,as_of):
    try: a,b=window(as_of);return a<=iso_date(posted)<=b
    except (ValueError,TypeError):return False

def public_url(s):
    # Syntax only; never issues network requests. Block obvious unsafe/local/test links.
    try:
        import ipaddress
        u=urlsplit(s)
        if u.scheme not in ('http','https') or not u.hostname or u.username or u.password or any(c.isspace() for c in s):return False
        h=u.hostname.lower().rstrip('.')
        if '.' not in h or h.endswith(('.local','.localhost','.internal','.test','.invalid','.example')) or h in ('example.com','example.net','example.org'):return False
        try:
            if not ipaddress.ip_address(h).is_global:return False
        except ValueError:pass
        if u.port not in (None,80,443):return False
        return True
    except (ValueError,TypeError,AttributeError):return False

def canonical_url(s):
    if not public_url(s):return None
    u=urlsplit(s); q=[(k,v) for k,v in parse_qsl(u.query,keep_blank_values=True) if not(k.lower().startswith('utm_') or k.lower() in {'gclid','fbclid','msclkid','trk','trackingid','ref','source'})]
    return urlunsplit(('https',u.hostname.lower(),u.path.rstrip('/') or '/',urlencode(sorted(q)),''))

def normalize(s):return ' '.join(re.sub(r'[^\w]+',' ',str(s or '').casefold()).split())

def local_date(s,tz):return timestamp(s).astimezone(ZoneInfo(tz)).date()

def age(s,as_of,tz):return (iso_date(as_of)-local_date(s,tz)).days

def schema_errors(value,schema,path='$'):
    """Small validator for the subset used in the bundled JSON Schemas; not a general JSON Schema library."""
    if '$ref' in schema: return schema_errors(value,json.loads((ROOT/'schemas'/schema['$ref']).read_text()),path)
    errors=[]
    if 'enum' in schema and value not in schema['enum']: errors.append(f'{path}: invalid enum {value!r}')
    if 'const' in schema and value!=schema['const']:errors.append(f'{path}: expected {schema["const"]}')
    types={'object':lambda x:isinstance(x,dict),'array':lambda x:isinstance(x,list),'string':lambda x:isinstance(x,str),'integer':lambda x:type(x) is int,'number':lambda x:type(x) in (int,float),'null':lambda x:x is None,'boolean':lambda x:type(x) is bool}
    expected=schema.get('type'); expected=[expected] if isinstance(expected,str) else expected
    if expected and not any(types[t](value) for t in expected):return errors+[f'{path}: expected {expected}']
    if value is None:return errors
    if isinstance(value,dict):
        props=schema.get('properties',{}); required=schema.get('required',[])
        for k in required:
            if k not in value:errors.append(f'{path}.{k}: required')
        for k,v in value.items():
            if k in props:errors+=schema_errors(v,props[k],f'{path}.{k}')
            elif schema.get('additionalProperties') is False:errors.append(f'{path}.{k}: unexpected')
            elif isinstance(schema.get('additionalProperties'),dict):errors+=schema_errors(v,schema['additionalProperties'],f'{path}.{k}')
    if isinstance(value,list):
        if len(value)<schema.get('minItems',0):errors.append(f'{path}: too few items')
        if 'items' in schema:
            for i,v in enumerate(value):errors+=schema_errors(v,schema['items'],f'{path}[{i}]')
    if isinstance(value,str):
        if len(value)<schema.get('minLength',0):errors.append(f'{path}: empty string')
        if 'pattern' in schema and not re.search(schema['pattern'],value):errors.append(f'{path}: invalid pattern')
        try:
            if schema.get('format')=='date':iso_date(value)
            elif schema.get('format')=='date-time':timestamp(value)
            elif schema.get('format')=='uri' and not public_url(value):raise ValueError('not a public URL')
        except ValueError as exc:errors.append(f'{path}: {exc}')
    if type(value) in (int,float):
        import math
        if not math.isfinite(value):errors.append(f'{path}: nonfinite number')
        for k,bad in [('minimum',lambda a,b:a<b),('maximum',lambda a,b:a>b),('exclusiveMinimum',lambda a,b:a<=b)]:
            if k in schema and bad(value,schema[k]):errors.append(f'{path}: violates {k}')
    for rule in schema.get('allOf',[]):
        if 'if' in rule and not schema_errors(value,rule['if'],path):errors+=schema_errors(value,rule.get('then',{}),path)
    return errors
