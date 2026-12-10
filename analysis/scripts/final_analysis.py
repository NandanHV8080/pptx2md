"""Run static-analysis experiments or classify archived outputs; never run pptx2md."""
import argparse
import collections
import csv
import json
import pathlib
import re
import subprocess
import sys
import datetime
import platform

ROOT = pathlib.Path(__file__).resolve().parents[2]
RAW = ROOT / 'analysis' / 'raw'
REPORTS = ROOT / 'reports'
AREAS = ('lint', 'types-security', 'complexity')
PIN = {'pylint':'4.1.3','flake8':'7.5.0','mypy':'2.4.1','bandit':'1.9.4','radon':'6.0.1'}


def run(cmd):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace')


def read(path):
    return path.read_text(encoding='utf-8-sig', errors='replace')


def save(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


def verify_baseline():
    p = run(['git','ls-tree','-r','--name-only','aef7428e','--','pptx2md','pyproject.toml','poetry.lock','README.md','LICENSE'])
    if p.returncode or not p.stdout.strip():
        raise SystemExit('Baseline commit unavailable: '+p.stderr)
    files=p.stdout.splitlines()
    for name in files:
        obj=subprocess.run(['git','show',f'aef7428e:{name}'],cwd=ROOT,capture_output=True)
        path=ROOT/name
        if obj.returncode or not path.is_file() or obj.stdout.replace(b'\r\n',b'\n') != path.read_bytes().replace(b'\r\n',b'\n'):
            raise SystemExit('Baseline mismatch: '+name)
    actual={x.relative_to(ROOT).as_posix() for x in (ROOT/'pptx2md').rglob('*.py')}
    expected={x for x in files if x.endswith('.py') and x.startswith('pptx2md/')}
    if actual != expected:
        raise SystemExit('Unexpected or missing Python source: '+str(actual^expected))


def configurations(area, variant):
    if area == 'lint':
        if variant == 'wand':
            return [('pylint-wand','pylint',['--reports=y','--persistent=n','pptx2md'])]
        return [
            ('pylint-default','pylint',['--reports=y','--persistent=n','pptx2md']),
            ('pylint-120','pylint',['--reports=y','--persistent=n','--max-line-length=120','pptx2md']),
            ('pylint-focused','pylint',['--persistent=n','--disable=all','--enable=E,W,F','pptx2md']),
            ('flake8-default','flake8',['--count','--statistics','pptx2md']),
            ('flake8-120','flake8',['--count','--statistics','--max-line-length=120','pptx2md']),
            ('flake8-focused','flake8',['--count','--statistics','--select=E722,E731,E9,F','pptx2md']),
        ]
    if area == 'types-security':
        return [
            ('mypy-default','mypy',['--no-incremental','--show-error-codes','pptx2md']),
            ('mypy-strict','mypy',['--no-incremental','--show-error-codes','--strict','pptx2md']),
            ('mypy-strict-filtered','mypy',['--no-incremental','--show-error-codes','--strict','--disable-error-code=import-untyped','--disable-error-code=import-not-found','pptx2md']),
            ('bandit-default','bandit',['-r','pptx2md','-f','json']),
            ('bandit-focused','bandit',['-r','pptx2md','-ll','-iii','-f','json']),
        ]
    return [
        ('radon-cc','radon',['cc','-s','-a','pptx2md']),
        ('radon-cc-b','radon',['cc','-s','-n','B','pptx2md']),
        ('radon-cc-c','radon',['cc','-s','-n','C','pptx2md']),
        ('radon-mi','radon',['mi','-s','pptx2md']),
        ('radon-raw','radon',['raw','-s','pptx2md']),
        ('duplicates-4','pylint',['--persistent=n','--disable=all','--enable=duplicate-code','--min-similarity-lines=4','pptx2md']),
        ('duplicates-3','pylint',['--persistent=n','--disable=all','--enable=duplicate-code','--min-similarity-lines=3','pptx2md']),
    ]


def execute(area, variant):
    verify_baseline()
    dest=RAW/area/'final'
    dest.mkdir(parents=True,exist_ok=True)
    tag='wand' if variant=='wand' else 'main'
    cmds=configurations(area,variant)
    meta={'date':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python':sys.version,'platform':platform.platform(),'commit':run(['git','rev-parse','HEAD']).stdout.strip(),'source_commit':run(['git','rev-parse','aef7428e']).stdout.strip(),'runs':[]}
    for tool in sorted(set(c[1] for c in cmds)):
        p=run([sys.executable,'-m','pip','show',tool])
        version=re.search(r'^Version: (.+)$',p.stdout,re.M)
        if not version: raise SystemExit(f'{tool} is not installed; install analysis/requirements.txt')
        meta.setdefault('versions',{})[tool]=version[1]
        if version[1]!=PIN[tool]: print(f'WARNING: {tool} {version[1]} differs from historical {PIN[tool]}')
    p=run([sys.executable,'-m','pip','list','--format=freeze'])
    if p.returncode: raise SystemExit(p.stderr)
    save(dest/f'packages-{tag}.txt',p.stdout)
    for name, tool, args in cmds:
        cmd=[sys.executable,'-m',tool,*args]
        p=run(cmd)
        suffix='.json' if tool=='bandit' else '.txt'
        save(dest/(name+suffix),p.stdout)
        save(dest/(name+'.stderr.txt'),p.stderr)
        # Diagnostic exit codes are expected. Fatal/usage errors are not.
        valid=(p.returncode>=0 and not(p.returncode & (1|32)) and p.returncode<64) if tool=='pylint' else p.returncode in ((0,) if tool=='radon' else (0,1))
        if tool=='bandit':
            try:
                data=json.loads(p.stdout); valid=valid and 'results' in data and not data.get('errors')
            except ValueError: valid=False
        if tool=='mypy': valid=valid and bool(re.search(r'Found \d+ errors? in|Success: no issues found',p.stdout))
        if tool=='pylint': valid=valid and ('rated at' in p.stdout or bool(re.search(r'\.py:\d+:\d+: [A-Z]\d{4}:',p.stdout)))
        if tool=='flake8' and p.stderr.strip(): valid=False
        if tool=='radon' and ('ERROR' in p.stdout or not p.stdout.strip()): valid=False
        meta['runs'].append({'name':name,'command':cmd,'exit_code':p.returncode,'usable':bool(valid)})
        save(dest/f'run-{tag}.json',json.dumps(meta,indent=2))
        print(f'{name}: exit {p.returncode}, usable={valid}')
        if not valid: raise SystemExit(f'Inspect {name}.stderr.txt and raw output; do not treat as zero findings.')
    verify_baseline()


def classify(tool, file, line, code, message):
    """Proposed triage; specific baseline cases source-reviewed, others rule-level."""
    f=pathlib.PurePosixPath(file.replace('\\','/')).name
    line=int(line)
    if tool=='pylint':
        if code=='E0601' and f=='parser.py' and line==173: return 'High','Confirmed-static','PIL Image shadowed by local Wand import; alias the two names.'
        if code=='E0702' and f=='multi_column.py': return 'Medium','Confirmed-static','Tuple is not an exception; normal caller restricts column counts; latent defect.'
        if code=='E1111' and f=='outputter.py' and line in (107,110,112,114,116): return 'Info','False-positive (concrete formatters)','All four selected concrete classes override this method with string return; base contract still weak.'
        if code=='E0401' and 'wand' in message: return 'Info','Environment-dependent','Optional Wand not available; real import failure if fallback used. Rerun after installing Wand.'
        if code=='W0718' and f=='log.py' and line==28: return 'Info','Accepted-pattern','Logging handler forwards exceptions to handleError; intentional boundary handling.'
        if code in ('W0702','W0718','W1514','W0707','W0621','W0404','W0603','R1732'): return 'Medium','Review-rule','Review exception handling, encoding, shadowing, global state or resource lifetime at this location.'
        if code.startswith(('E','F')): return 'High','Needs-review','Manually verify new error before accepting severity.'
        if code=='C0301': return 'Low','Policy-dependent','Compare with project formatting limit of 120; not a runtime defect.'
        if code=='R0801': return 'Low','Confirmed-static','Shared shape-ungrouping code; inspect ranges in raw output.'
        return 'Low','Rule-level','Style, documentation, refactoring or unused symbol; sample against source.'
    if tool=='flake8':
        if code=='E501': return 'Low','Policy-dependent','Compare with 120-character YAPF policy; archive remains intact.'
        if code=='E722': return 'Medium','Confirmed-static','Bare except catches BaseException; narrow and document recovery.'
        if code.startswith(('E9','F')): return 'High','Needs-review','Verify possible syntax/name/import issue.'
        return 'Low','Rule-level','Formatting or style; inspect source sample.'
    if tool=='mypy':
        if code in ('import-untyped','import-not-found'): return 'Info','Environment-dependent','External stub/import limitation; missing optional runtime dependency is separately reviewed.'
        if code=='valid-type' and 'Presentation' in message: return 'Medium','Confirmed-static','Factory is used as type; use pptx.presentation.Presentation.'
        if code=='attr-defined' and 'Presentation?' in message: return 'Info','Cascade','Incorrect Presentation annotation produces downstream attribute diagnostic.'
        if f=='outputter.py' and line==353 and code=='arg-type': return 'High','Confirmed-static','Columns declared flat but consumed as nested lists; independent callback defect may mask this.'
        if f=='parser.py' and line in (156,157,159,160) and ('None' in message or code=='operator'): return 'Medium','Confirmed-static','Optional image_dir used without None guard; library call can fail.'
        if f=='parser.py' and line==160 and code=='list-item': return 'Info','Likely typing-only','Path itself is accepted by os.path.commonpath; None is the real issue.'
        if f=='entry.py' and line==29 and code=='arg-type': return 'High','Confirmed-static','Path reaches string slicing in utils.fix_null_rels on corrupted-link recovery.'
        if f=='entry.py' and line in (44,46,48) and code=='assignment': return 'Medium','Confirmed-static','Variable inferred as WikiFormatter; annotate Formatter base type.'
        if f=='parser.py' and line in (143,144,216,221,227,234,238,266) and code in ('arg-type','return-value','assignment'): return 'Medium','Confirmed-static','List/slide variable inferred too narrowly; annotate intended union.'
        if f=='outputter.py' and (code=='union-attr' or code=='arg-type'):
            return 'Medium','Narrowing / verify invariant','Default enum tags are not Literal or enforced; ordinary matching may be safe, but do not blanket-dismiss.'
        if code in ('no-untyped-def','no-untyped-call','no-any-return','type-arg','var-annotated','no-untyped-decorator','redundant-cast','unused-ignore'):
            return 'Medium','Rule-level','Strict typing/annotation issue; review contract and impact.'
        return 'Medium','Needs-review','Investigate code and distinguish root defect from typing-only consequence.'
    return 'Medium','Needs-review','Inspect reported location.'


PATTERNS={
'pylint': re.compile(r'^(.+?\.py):(\d+):(\d+): ([A-Z]\d{4}): (.*)$',re.M),
'flake8': re.compile(r'^(.+?\.py):(\d+):(\d+): ([A-Z]\d{3}) (.*)$',re.M),
'mypy': re.compile(r'^(.+?\.py):(\d+)(?::(\d+))?: error: (.*?)\s+\[([^]]+)\]\s*$',re.M),
}


def parse_rows(tool,path,run_name):
    result=[]
    if tool=='bandit':
        if path.suffix=='.json':
            data=json.loads(read(path))
            for i in data['results']:
                result.append((i['filename'],i['line_number'],i.get('col_offset',0),i['test_id'],i['issue_text'],i['issue_severity'],i['issue_confidence']))
        else:
            for m in re.finditer(r'>> Issue: \[(B\d+):[^]]+\] (.*?)\n\s*Severity: (\w+)\s+Confidence: (\w+).*?Location: (.+?\.py):(\d+):(\d+)',read(path),re.S):
                code,msg,sev,conf,f,l,c=m.groups(); result.append((f,l,c,code,msg,sev,conf))
    else:
        t=read(path)
        for m in PATTERNS[tool].finditer(t):
            if tool=='mypy': f,l,c,msg,code=m.groups()
            else: f,l,c,code,msg=m.groups()
            result.append((f,l,c or '',code,msg,'',''))
        if tool=='mypy':
            n=re.search(r'Found (\d+) errors?',t)
            if n and int(n[1])!=len(result): raise ValueError(f'Unparsed mypy diagnostics in {path}: {n[1]} vs {len(result)}')
    rows=[]
    for idx,(f,l,c,code,msg,rawsev,conf) in enumerate(result,1):
        if tool=='bandit':
            sev,status,reason=('Medium','Confirmed-static','B110 hides all errors at parser placeholder fallback; tool Low, project robustness Medium.') if code=='B110' and 'parser.py' in f else (rawsev.title(),'Needs-review','Verify security context and confidence.')
        else: sev,status,reason=classify(tool,f,l,code,msg)
        rows.append(dict(id=f'{run_name}-{idx:03}',run=run_name,tool=tool,file=f.replace('\\','/'),line=l,column=c,rule=code,message=msg,tool_severity=rawsev,confidence=conf,severity=sev,disposition=status,rationale=reason,human_review='',reviewer=''))
    return rows


def ledger(area, historical=False):
    base=RAW/area
    if historical:
        mapping={'lint':[('pylint','pylint.txt'),('flake8','flake8.txt')],'types-security':[('mypy','mypy-default.txt'),('bandit','bandit.txt')],'complexity':[('pylint','duplicates.txt')]}
        sources=[(tool,base/name,'baseline-'+pathlib.Path(name).stem) for tool,name in mapping[area]]
    else:
        base=base/'final'; sources=[]
        for manifest in sorted(base.glob('run-*.json')):
            for r in json.loads(read(manifest))['runs']:
                if not r['usable']: continue
                name=r['name']; tool=r['command'][2]
                if tool in ('pylint','flake8','mypy','bandit'):
                    sources.append((tool,base/(name+('.json' if tool=='bandit' else '.txt')),name))
        if not sources: raise SystemExit('No completed analysis runs available.')
    rows=[]; summary=[]
    for tool,path,name in sources:
        parsed=parse_rows(tool,path,name); rows+=parsed
        counts=collections.Counter(r['severity'] for r in parsed)
        rules=collections.Counter(r['rule'] for r in parsed)
        summary.append((name,len(parsed),counts,rules))
    dest=REPORTS/area/('baseline-triage.csv' if historical else 'final-triage.generated.csv')
    fields=list(rows[0]) if rows else ['id','run','tool','file','line','column','rule','message','tool_severity','confidence','severity','disposition','rationale','human_review','reviewer']
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    out=['# '+('Archived baseline' if historical else 'Final configuration')+' diagnostic counts','','Each run is counted separately; do not add them as unique defects. Severity is proposed until human review.','', '| Run | Total | Critical | High | Medium | Low | Info |','|---|---:|---:|---:|---:|---:|---:|']
    for name,n,c,r in summary: out.append('| '+name+' | '+str(n)+' | '+' | '.join(str(c[s]) for s in ('Critical','High','Medium','Low','Info'))+' |')
    for name,n,c,r in summary:
        out+=['',f'## {name}: rules','','| Rule | Count |','|---|---:|']+[f'| {k} | {v} |' for k,v in sorted(r.items())]
    if area=='complexity' and not historical:
        out+=['','## Radon block counts (text output)','']
        for name in ['radon-cc','radon-cc-b','radon-cc-c']:
            path=base/(name+'.txt')
            if path.exists():
                ranks=collections.Counter(re.findall(r' - ([A-F]) \(\d+\)',read(path)))
                out.append(f'- {name}: {dict(sorted(ranks.items()))} (total {sum(ranks.values())})')
    save(dest.with_suffix('.md'),'\n'.join(out)+'\n')
    print('Wrote',dest)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=['run','summarize','baseline'])
    ap.add_argument('area',choices=AREAS)
    ap.add_argument('--variant',choices=['main','wand'],default='main')
    args=ap.parse_args()
    if args.variant=='wand' and args.area!='lint': ap.error('wand variant is for lint only')
    if args.action=='run': execute(args.area,args.variant)
    ledger(args.area,args.action=='baseline')

if __name__=='__main__': main()
