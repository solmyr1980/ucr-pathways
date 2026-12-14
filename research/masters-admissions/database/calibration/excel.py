"""Generate or check the flat MA-46 review workbook using the repository exporter."""
from pathlib import Path
import sys,csv
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from population.build import export,verify_file
from calibration.rebuild import HERE,verify
def tables():
    t={}
    for n in ('rules','applicability','routes','questions','crosswalk'):
        with (HERE/(n+'.csv')).open(newline='',encoding='utf-8') as f:
            data=list(csv.reader(f))
        if n=='rules':
            col=data[0].index('value')
            for row in data[1:]:
                if row[col]:row[col]=float(row[col])
        t[n]=data
    return t
def check_book():
    verify_file(HERE/'Maastricht-replay.xlsx',tables())
if __name__=='__main__':
    verify()
    if sys.argv[1:]==['--build']:export(tables(),HERE/'Maastricht-replay.xlsx')
    check_book()
