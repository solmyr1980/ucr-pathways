"""Read-only pilot access and flat record helpers."""
from pathlib import Path
import csv, json, hashlib, openpyxl
HERE = Path(__file__).resolve().parent
P = HERE.parent
DB = P
XLS = DB/'master_admission_requirements.xlsx'
TEST = P/'Admissions-Test.xlsx'
DATE = '2026-12-14'
def read_sheet(path, sheet=None):
    wb=openpyxl.load_workbook(path,read_only=True)
    s=wb[sheet] if sheet else wb.active
    data=list(s.values)
    wb.close()
    assert len(set(data[0]))==len(data[0]) and all(data[0])
    return [dict(zip(data[0],r)) for r in data[1:]]
def csvread(path):
    with open(path,encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def csvwrite(path,rows):
    with open(path,'w',encoding='utf-8',newline='') as f:
        out=csv.DictWriter(f,fieldnames=rows[0].keys());out.writeheader();out.writerows(rows)
def dump(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def key(r):
    return '/'.join(str(r[k]) for k in ('programme_id','route_id','intake','condition_id'))
def rid(r):return key(r)+'@'+str(r['revision'])
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def extract(r):
    return digest(json.dumps(r,sort_keys=True,ensure_ascii=False,separators=(',',':')))
def live(rows):return [r for r in rows if r['row_state']=='candidate']
def fresh(pid,route,cid,rows):
    matches=[r for r in live(rows) if (r['programme_id'],r['route_id'],r['condition_id'])==(pid,route,cid)]
    assert len(matches)==1,(pid,route,cid,len(matches))
    return matches[0]
